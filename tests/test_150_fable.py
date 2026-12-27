"""SHOBS-SCHED 1.5.0, the four-app Fable review's SCHED findings (John, 6-7 Dec 2026: every finding is fixed).

One class per finding (or group): SCHED-1..12, SCHEDb-1..12, and SCHED's shares of S-1/S-7/S-12 (gray buttons with
the reason on hover, plain notes), X-5 (self-test RESULT line), X-13/14/15 (button map, busy bars), X-17
(new-version switch on Credits), X-19 (CITATION), X-22 (shared words), D5/SCHED-7 (SHOBS-P settings format)."""
from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta, timezone

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

import events  # noqa: E402
import planner  # noqa: E402
import settings  # noqa: E402
import sky  # noqa: E402
from models import Block, NightPlan, Rule, Schedule, Site, caution_shown, serious_caution  # noqa: E402

from tests.test_app import HAVE_TK, Base  # noqa: E402

TZ = "America/New_York"
SITE = Site(lat=35.3, lon=-81.9, tz=TZ, elevation_m=280)


def jd_local(d: date, hh: int, mm: int) -> float:
    return sky.local_jd(d, hh, mm, TZ)


def night(iso: str, *blocks: Block) -> dict:
    return NightPlan(date=iso, blocks=[b.to_dict() for b in blocks]).to_dict()


def blk(tid: str, iso: str, hh: int, status: str = "planned", locked: bool = False) -> Block:
    d = date.fromisoformat(iso)
    s = jd_local(d, hh, 0)
    return Block(target_id=tid, name=tid, mode="V", kind="variable", start=s, end=s + 1 / 24, status=status,
                 locked=locked)


class RollForward(unittest.TestCase):
    """SCHED-1, SCHED-2: only nights that have happened are filed; a night filed again never doubles, marks kept."""

    def test_future_nights_never_filed(self):
        sch = Schedule(nights=[night("2026-12-06", blk("A", "2026-12-06", 20)),
                               night("2026-12-07", blk("A", "2026-12-07", 20)),
                               night("2026-12-08", blk("A", "2026-12-08", 20))])
        tonight = date(2026, 12, 6)
        out = planner.roll_forward(sch, min(date(2026, 12, 8), tonight))     # what Build does now
        self.assertEqual(out.history, [])
        self.assertEqual([n["date"] for n in out.nights], ["2026-12-06", "2026-12-07", "2026-12-08"])

    def test_night_filed_again_not_doubled_and_mark_kept(self):
        sch = Schedule(nights=[night("2026-12-01", blk("A", "2026-12-01", 20, "done"), blk("B", "2026-12-01", 22))])
        first = planner.roll_forward(sch, date(2026, 12, 6))
        self.assertEqual(len(first.history), 2)
        # the same night built again (a typed past first night), never marked this time, a slot moved
        again = Schedule(nights=[night("2026-12-01", blk("A", "2026-12-01", 20), blk("B", "2026-12-01", 23))],
                         history=first.history)
        out = planner.roll_forward(again, date(2026, 12, 6))
        by = {(r["target_id"], r["status"]) for r in out.history}
        self.assertEqual(len(out.history), 2, out.history)
        self.assertIn(("A", "done"), by, "the Done mark is never lost")
        self.assertIn(("B", "planned"), by)
        b = [r for r in out.history if r["target_id"] == "B"][0]
        self.assertAlmostEqual(b["start"], jd_local(date(2026, 12, 1), 23, 0), places=6, msg="the newer plan wins")

    def test_newer_mark_replaces_older_record(self):
        old = planner.roll_forward(Schedule(nights=[night("2026-12-01", blk("A", "2026-12-01", 20))]),
                                   date(2026, 12, 6))
        again = Schedule(nights=[night("2026-12-01", blk("A", "2026-12-01", 20, "partial"))], history=old.history)
        out = planner.roll_forward(again, date(2026, 12, 6))
        self.assertEqual([r["status"] for r in out.history], ["partial"])


class LeftOut(unittest.TestCase):
    """SCHED-3: kept blocks on nights a Build leaves out are found (the app asks Keep / Drop)."""

    def test_left_out_kept(self):
        sch = Schedule(nights=[night("2026-12-06", blk("A", "2026-12-06", 20)),
                               night("2026-12-07", blk("A", "2026-12-07", 20)),
                               night("2026-12-08", blk("B", "2026-12-08", 21, locked=True))])
        out = planner.left_out_kept(sch, date(2026, 12, 6), 1, date(2026, 12, 6))
        self.assertEqual([(d, b.target_id) for d, b in out], [("2026-12-08", "B")])
        self.assertEqual(planner.left_out_kept(sch, date(2026, 12, 6), 3, date(2026, 12, 6)), [])
        # a past night is the history's business, not a question
        self.assertEqual(planner.left_out_kept(sch, date(2026, 12, 9), 1, date(2026, 12, 9)), [])


class WeeklyPacing(unittest.TestCase):
    """SCHED-10: a one-night rebuild leaves out never-marked blocks of past nights, as Re-review does."""

    def test_running_records_skip_past_unmarked(self):
        nights = [night("2026-12-04", blk("A", "2026-12-04", 20)),
                  night("2026-12-05", blk("A", "2026-12-05", 20, "done")),
                  night("2026-12-06", blk("A", "2026-12-06", 20))]
        recs = planner.running_records(nights, "2026-12-07", "2026-12-06")
        self.assertEqual([(r["date"], r["status"]) for r in recs], [("2026-12-05", "done"), ("2026-12-06", "planned")])
        self.assertEqual(len(planner.running_records(nights, "2026-12-07")), 3, "without tonight: as before")


class PolarDark(unittest.TestCase):
    """SCHED-4: the longest dark stretch, not the first set after a short bright spell."""

    def test_alert_nights(self):
        s = Site(lat=82.5, lon=-62.3, tz="America/Toronto", sun_alt=-15)
        for d in (date(2026, 12, 4), date(2027, 1, 5)):
            w = sky.night_window(d, s)
            self.assertGreater((w[1] - w[0]) * 24, 20, d)
        s.sun_alt = -9
        w = sky.night_window(date(2027, 2, 2), s)
        self.assertGreater((w[1] - w[0]) * 24, 20)

    def test_ordinary_site_unchanged(self):
        w = sky.night_window(date(2026, 12, 7), Site(lat=35.4, lon=-81.9, tz=TZ, sun_alt=-18))
        self.assertTrue(10.5 < (w[1] - w[0]) * 24 < 12)
        self.assertEqual(sky.to_local(w[0], TZ).hour, 18)


class DateStyle(unittest.TestCase):
    """SCHED-8: one function for every day label, in Setup's Dates choice."""

    def test_styles(self):
        d = date(2026, 11, 4)
        self.assertEqual(sky.day_text(d, "dmy"), "Wed 04 Nov")
        self.assertEqual(sky.day_text(d, "mdy"), "Wed Nov 04")
        self.assertEqual(sky.day_text(d, "iso"), "Wed 2026-11-04")
        self.assertEqual(sky.day_text(d, "dmy", year=True), "Wed 04 Nov 2026")
        self.assertEqual(sky.day_text(d, "mdy", year=True), "Wed Nov 04, 2026")
        self.assertEqual(sky.day_text(d, "iso", year=True), "Wed 2026-11-04")
        # an older settings file kept a strftime pattern: the default style
        self.assertEqual(sky.date_style("%a %d %b"), "dmy")
        self.assertEqual(sky.date_style(Site(date_format="mdy")), "mdy")

    def test_short_day(self):
        d = date(2026, 11, 30)
        self.assertEqual([sky.short_day(d, st) for st in ("dmy", "mdy", "iso")], ["30 Nov", "Nov 30", "2026-11-30"])

    def test_everywhere(self):
        import history as H
        import targets as TG
        s = Site(lat=35.3, lon=-81.9, tz=TZ, date_format="iso")
        self.assertEqual(H.night_words("2026-12-04", s), "Fri 2026-12-04")
        self.assertEqual(TG._night_label(date(2026, 12, 4), s), "Fri 2026-12-04")
        self.assertEqual(planner._fmt_day(date(2026, 12, 4), s), "Fri 2026-12-04")


class DoubledHour(unittest.TestCase):
    """SCHED-9: on the fall-back night the doubled 01:30 is the one nearest the time the box held."""

    def test_nearest(self):
        d = date(2026, 11, 1)
        first = sky.local_jd(d, 1, 30, TZ)
        second = sky.local_jd_near(d, 1, 30, TZ, near=first + 0.05)
        self.assertAlmostEqual((second - first) * 24, 1.0, places=4)
        self.assertEqual(sky.local_jd_near(d, 1, 30, TZ, near=first - 0.01), first)
        # any other night: no doubled hour
        o = date(2026, 11, 2)
        self.assertEqual(sky.local_jd_near(o, 1, 30, TZ, near=0.0), sky.local_jd(o, 1, 30, TZ))

    def test_spring_forward_gap_unchanged(self):
        d = date(2026, 3, 8)                              # 02:30 does not exist: as local_jd, never an hour early
        self.assertEqual(sky.local_jd_near(d, 2, 30, TZ, near=sky.local_jd(d, 1, 50, TZ)), sky.local_jd(d, 2, 30, TZ))

    def test_held_value_kept_to_the_second(self):
        import sched_app as sa
        d = date(2026, 10, 31)
        held = sky.local_jd(date(2026, 11, 1), 1, 30, TZ) + 1 / 24 + 17 / 86400.0      # the second 01:30, +17 s
        self.assertEqual(sa.held_clock_jd(d, sky.hhmm(held, TZ), 1, 30, TZ, held), held)
        got = sa.held_clock_jd(d, "01:31", 1, 31, TZ, held)
        self.assertAlmostEqual((got - held) * 1440, 1.0 - 17 / 60.0, places=3, msg="the second 01:31")

    def test_only_between_widest(self):
        w = events.clock_window(Rule(kind="window", value="00:30-01:30"), date(2026, 10, 31), TZ)
        self.assertAlmostEqual((w[1] - w[0]) * 24, 2.0, places=4)


class InputWords(unittest.TestCase):
    """SCHEDb-1, SCHEDb-2."""

    def test_range_words(self):
        import sched_app as sa
        self.assertEqual(sa.range_words("Aperture", 0.001, None), "Aperture must be at least 0.001")
        self.assertEqual(sa.range_words("Longitude", -180, 180), "Longitude must be between −180 and 180")
        self.assertEqual(sa.range_words("X", None, 5), "X must be at most 5")

    def test_not_finite(self):
        import sched_app as sa
        for t in ("nan", "inf", "-inf", "NaN"):
            with self.assertRaises(ValueError):
                sa.finite_float(t)
        self.assertEqual(sa.finite_float("2.5"), 2.5)


class ShobsPSettings(unittest.TestCase):
    """SCHED-7 / D5 / X-9: SHOBS-P's settings file: format checked, never copied, plain note."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.path = os.path.join(self.tmp, "p.json")
        self._env = os.environ.get("SHOBS_P_SETTINGS")
        os.environ["SHOBS_P_SETTINGS"] = self.path

    def tearDown(self):
        if self._env is None:
            os.environ.pop("SHOBS_P_SETTINGS", None)
        else:
            os.environ["SHOBS_P_SETTINGS"] = self._env

    def write(self, data):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write(data if isinstance(data, str) else json.dumps(data))

    def test_formats(self):
        self.write({"format": "shobs-p-settings", "format_version": 1, "site_lat": 35.3, "site_lon": -81.9,
                    "site_tz": TZ})
        p = settings.read_shobs_p()
        self.assertEqual(p["site_lat"], 35.3)
        self.assertNotIn("format", p)
        self.assertEqual(settings.shobs_p_note, "")
        self.write({"site_lat": 35.3, "site_lon": -81.9, "site_tz": TZ})            # SHOBS-P before 2.4.0
        self.assertEqual(settings.read_shobs_p()["site_tz"], TZ)
        self.write({"format": "shobs-p-settings", "format_version": 2, "site_lat": 35.3})
        self.assertIsNone(settings.read_shobs_p())
        self.assertIn("newer SHOBS-P", settings.shobs_p_note)
        self.write({"format": "something-else", "format_version": 1})
        self.assertIsNone(settings.read_shobs_p())
        self.assertIn("not in a form", settings.shobs_p_note)

    def test_half_written_never_copied(self):
        self.write('{"site_lat": 35.3, "site_l')
        self.assertIsNone(settings.read_shobs_p())
        self.assertIn("could not be read", settings.shobs_p_note)
        self.assertFalse(os.path.exists(self.path + ".bad"), "never a file beside SHOBS-P's")

    def test_renamed_key_said(self):
        self.write({"site_latitude": 35.3, "site_lon": -81.9, "site_tz": TZ})
        settings.read_shobs_p()
        self.assertEqual(settings.shobs_p_missing, ["site_lat"])     # Setup says it when its own box is empty

    def test_unreadable_file_said(self):
        os.makedirs(self.path)                     # a folder where the file should be: open() fails, not "missing"
        self.assertIsNone(settings.read_shobs_p())
        self.assertIn("could not be opened", settings.shobs_p_note)

    def test_byte_order_mark(self):
        with open(self.path, "w", encoding="utf-8-sig") as fh:
            json.dump({"site_lat": 35.3}, fh)
        self.assertEqual(settings.read_shobs_p()["site_lat"], 35.3)

    def test_contract_keys(self):
        """The SHOBS-P keys SCHED reads (SHOBS-P 2.4.0 writes all of them; the dead "linear_limit" is gone)."""
        self.assertEqual(set(settings.SHOBS_P_FIELDS),
                         {"site_lat", "site_lon", "site_elevation", "aperture_mm", "focal_mm", "pixel_um",
                          "telescope_name", "linear_limit_adu", "site_tz"})


class Cautions(unittest.TestCase):
    """S-7: information cautions are plain; old saved ones lose their ⚠ when shown."""

    def test_shown(self):
        self.assertEqual(caution_shown("⚠ Baseline trimmed (next to X)"), "Baseline trimmed (next to X)")
        self.assertEqual(caution_shown("⚠ Meridian flip during the transit (22:10)"),
                         "⚠ Meridian flip during the transit (22:10)")
        self.assertFalse(serious_caution("Ephemeris uncertain: mid-time ± 14 min"))
        self.assertTrue(serious_caution("⚠ Mid-time uncertain by ± 40 min, longer than the 30 min baseline: …"))


class ReleaseFiles(unittest.TestCase):
    """X-5, X-19, X-22."""

    def test_selftest_result_line(self):
        with open(os.path.join(HERE, "selftest.py"), encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn('say("RESULT: " + ("ALL PASSED" if not FAILS else f"{len(FAILS)} FAILED: "', src)
        for f in ("run_linux.sh", "Run self-test.command"):
            with open(os.path.join(HERE, f), encoding="utf-8") as fh:
                self.assertIn("grep -m1 '^RESULT:'", fh.read(), f)
        with open(os.path.join(HERE, "setup_python.ps1"), "rb") as fh:
            ps = fh.read()
        self.assertIn(b"-Pattern '^RESULT: (\\d+)'", ps)
        self.assertIn(b"\r\n", ps, "the PowerShell installer keeps its Windows line ends")

    def test_citation(self):
        with open(os.path.join(HERE, "CITATION.cff"), encoding="utf-8") as fh:
            cff = fh.read()
        self.assertIn("given-names: John W.\n", cff)
        self.assertIn('repository-code: "https://github.com/SHOBS-S/SHOBS-SCHED"', cff)
        self.assertRegex(cff, r"\ndate-released: \d{4}-\d{2}-\d{2}\n")

    def test_shared_words_in_messages(self):
        """X-22: gray, color, catalog, center, status strip in what the user reads (comments and quoted outside
        text such as VizieR's acknowledgement and file headers aside)."""
        bad = re.compile(r"\b(grey\w*|colour\w*|centre\w*|status bar)\b", re.I)
        hits = []
        for name in os.listdir(HERE):
            if not name.endswith(".py") or name.startswith("shobs_"):
                continue
            with open(os.path.join(HERE, name), encoding="utf-8") as fh:
                for n, line in enumerate(fh, 1):
                    code = line.split("#", 1)[0]
                    for m in re.finditer(r'"([^"\\]|\\.)*"', code):
                        if bad.search(m.group(0)) and "Catalogue Entry" not in m.group(0):
                            hits.append(f"{name}:{n}: {m.group(0)[:60]}")
        self.assertEqual(hits, [])


@unittest.skipUnless(HAVE_TK, "needs Tk")
class Window(Base):
    def test_targets_buttons_gray_with_reasons(self):
        """S-1 / SCHEDb-6: gray until a fitting row is selected, the reason on hover; no ⚠ scold."""
        self.golden_home()
        app = self.open()
        app.show_page(1)
        page = app.pages[1]
        self.pump()
        for tbl in page.tables.values():
            if tbl.tree.selection():
                tbl.tree.selection_remove(*tbl.tree.selection())
        app.gates.refresh()
        texts = {}
        for w, why, tip in app.gates.items:
            try:
                texts[str(w.cget("text"))] = (w.instate(["disabled"]), tip.words())
            except Exception:
                pass
        self.assertTrue(texts["Edit…"][0])
        self.assertIn("Select one target", texts["Edit…"][1])
        self.assertTrue(texts["Remove"][0])
        page.add_var.set("")
        app.gates.refresh()
        self.assertTrue([w for w, _y, _t in app.gates.items if str(w.cget("text")) == "Add"][0].instate(["disabled"]))
        page.remove_selected()                                     # a keyboard path still says it plainly
        self.assertFalse(page.msg_var.get().startswith("⚠"))
        # one row selected: Edit and Remove come alive
        tbl = next(t for t in page.tables.values() if t.tree.get_children())
        tbl.tree.selection_set(tbl.tree.get_children()[0])
        self.pump()
        app.gates.refresh()
        edit = [w for w, _y, _t in app.gates.items if str(w.cget("text")) == "Edit…"][0]
        self.assertFalse(edit.instate(["disabled"]))

    def test_build_later_start_keeps_tonight_out_of_history(self):
        """SCHED-1 in the window: Build with a later first night files nothing that has not happened."""
        self.golden_home()
        app = self.open()
        self.fakes["planner"].roll_forward = planner.roll_forward
        self.fakes["planner"].left_out_kept = planner.left_out_kept
        page = app.pages[2]
        app.show_page(2)
        tonight = app.tonight()
        page.build(tonight, 3)
        self.pump()
        self.assertEqual(len(app.schedule.nights), 3)
        page.build(tonight + timedelta(days=2), 1)
        self.pump()
        self.assertEqual([r for r in app.schedule.history if r.get("date", "") >= tonight.isoformat()], [])
        self.assertEqual(app.schedule.nights[0]["date"], (tonight + timedelta(days=2)).isoformat())

    def test_left_out_locked_night_asked(self):
        """SCHED-3 in the window: a locked block on a night the new span leaves out is asked about."""
        self.golden_home()
        app = self.open()
        self.fakes["planner"].left_out_kept = planner.left_out_kept         # the real helpers, the fake planner
        self.fakes["planner"].roll_forward = planner.roll_forward
        page = app.pages[2]
        app.show_page(2)
        tonight = app.tonight()
        page.build(tonight, 3)
        self.pump()
        nd = NightPlan.from_dict(app.schedule.nights[2])
        if not nd.blocks:
            self.skipTest("no block on the third night of the golden targets")
        bl = nd.blocks_obj()
        bl[0].locked = True
        nd.blocks = [b.to_dict() for b in bl]
        app.schedule.nights[2] = nd.to_dict()
        app.auto_answers = ["first"]                                # Keep them: the span widens to 3 nights
        page.build(tonight, 1)
        self.pump()
        self.assertEqual(len(app.schedule.nights), 3)
        self.assertEqual(page.n_var.get(), "3")
        self.assertEqual(app.auto_answers, [], "asked once")
        nd = NightPlan.from_dict(app.schedule.nights[2])                # (the fake planner keeps no locks)
        bl = nd.blocks_obj()
        bl[0].locked = True
        nd.blocks = [b.to_dict() for b in bl]
        app.schedule.nights[2] = nd.to_dict()
        app.auto_answers = ["second"]                               # Drop them
        page.build(tonight, 1)
        self.pump()
        self.assertEqual(len(app.schedule.nights), 1)
        nd = NightPlan.from_dict(app.schedule.nights[0])
        bl = nd.blocks_obj()
        bl[0].locked = True
        nd.blocks = [b.to_dict() for b in bl]
        app.schedule.nights[0] = nd.to_dict()
        app.auto_answers = [None]                                   # Cancel: nothing built
        before = json.dumps(app.schedule.to_dict(), sort_keys=True)
        page.build(tonight + timedelta(days=4), 1)
        self.pump()
        self.assertEqual(json.dumps(app.schedule.to_dict(), sort_keys=True), before)

    def test_setup_dates_observer_and_empty_boxes(self):
        """SCHED-8 (Dates), SCHEDb-8 (Observer code), SCHEDb-4 (an emptied box shows its default after Save),
        SCHEDb-7 (unused Moon boxes gray), X-17 (no New versions group on Setup)."""
        self.golden_home()
        app = self.open()
        setup = app.pages[0]
        app.show_page(0)
        self.pump()
        setup.vars["site.date_format"].set("iso")
        setup.vars["observer_code"].set("jaba")
        setup.vars["site.max_airmass"].set("")
        self.assertTrue(setup.save())
        s = settings.load_settings()
        self.assertEqual(s["site"]["date_format"], "iso")
        self.assertEqual(s["observer_code"], "JABA")
        self.assertIn("observer_code", s["set_here"])
        self.assertEqual(setup.vars["site.max_airmass"].get(), "2", "the default is shown, not an empty box")
        self.assertEqual(sky.day_text(date(2026, 12, 4), app.site), "Fri 2026-12-04")
        setup.vars["options.moon_sep_mode"].set("phase")
        app.gates.refresh()
        fixed = [w for w, _y, _t in app.gates.items if "moon_sep_fixed" in str(w.cget("textvariable"))
                 or w.cget("textvariable") == str(setup.vars["options.moon_sep_fixed"])]
        self.assertTrue(fixed and fixed[0].instate(["disabled"]))
        setup.vars["options.moon_sep_mode"].set("fixed")
        app.gates.refresh()
        self.assertFalse(fixed[0].instate(["disabled"]))
        self.assertFalse(hasattr(setup, "check_updates_var"))
        self.assertTrue(hasattr(app.credits_page, "check_updates_var"))

    def test_mark_window_prefill_in_background(self):
        """Seen in passing: the Lights pre-fill runs off the main thread; a folder typed meanwhile is kept."""
        self.golden_home()
        app = self.open()
        import sched_app as sa
        page = app.pages[2]
        app.show_page(2)
        page.build(date(2026, 10, 20), 1)
        self.pump()
        nd = page.night(0)
        b = nd.blocks_obj()[0]
        app.settings["last_lights"] = self.tmp
        w = sa.MarkWindow(app, nd, b, "done", modal=False)
        self.assertEqual(w.folder_var.get(), "", "the window opens before the library is searched")
        t0 = datetime.now()
        while not w.folder_var.get() and (datetime.now() - t0).total_seconds() < 5:
            self.pump()
        self.assertEqual(w.folder_var.get(), self.tmp)
        self.assertIn("last folder", w.read_var.get())
        w.close()
        w2 = sa.MarkWindow(app, nd, b, "done", modal=False)
        w2.folder_var.set("D:/typed")
        t0 = datetime.now()
        while (datetime.now() - t0).total_seconds() < 1:
            self.pump()
        self.assertEqual(w2.folder_var.get(), "D:/typed")
        w2.close()

    def test_edit_refuses_a_second_target_of_one_name(self):
        """SCHEDb seen in passing: Edit checks for a second target of the same name, as Add does."""
        self.golden_home()
        app = self.open()
        app.show_page(1)
        a, b = [t for t in app.targets if not t.suggested][:2]
        dlg = self.sa.EditTargetDialog(app, a, modal=False)
        app.update()
        dlg.vars["name"].set(b.name.upper())
        t, err = dlg.build()
        self.assertIsNone(t)
        self.assertIn("is already in the list", err)
        dlg.win.destroy()

    def tick(self, seconds: float = 0.5):
        """Let the app's own gate ticker run (no hand refresh: review R1-5)."""
        t0 = datetime.now()
        while (datetime.now() - t0).total_seconds() < seconds:
            self.app.update()

    def gate(self, text):
        return [w for w, _y, _t in self.app.gates.items if str(w.cget("text")) == text][-1]

    def test_gates_follow_the_user_without_a_hand_refresh(self):
        """R1-1/R2-1: the ticker runs from the start: Add comes alive when a name is typed, Print plan card when
        a night is ticked, the Moon boxes follow the radio buttons, Build after a build."""
        self.golden_home()
        app = self.open()
        app.show_page(1)
        page = app.pages[1]
        page.add_var.set("")
        self.tick()
        self.assertTrue(self.gate("Add").instate(["disabled"]))
        page.add_var.set("DY Peg")
        self.tick()
        self.assertFalse(self.gate("Add").instate(["disabled"]))
        sch = app.pages[2]
        app.show_page(2)
        sch.build(date(2026, 10, 20), 2)
        self.pump()
        self.tick()
        self.assertFalse(sch.build_btn.instate(["disabled"]), "Build comes back after a build")
        app.show_page(1)
        tbl = next(t for t in page.tables.values() if t.tree.get_children())
        tbl.tree.selection_set(tbl.tree.get_children()[0])
        self.tick()
        self.assertFalse(self.gate("Edit…").instate(["disabled"]), "Edit… alive after a build and a selection")
        setup = app.pages[0]
        app.show_page(0)
        setup.vars["options.moon_sep_mode"].set("fixed")
        self.tick()
        fixed = [w for w, _y, _t in app.gates.items
                 if str(w.cget("textvariable")) == str(setup.vars["options.moon_sep_fixed"])][0]
        self.assertFalse(fixed.instate(["disabled"]))

    def test_build_remove_in_hand_set_question_honoured(self):
        """R2-3: answering Remove in "Blocks set by hand" during a Build removes the block."""
        self.golden_home()
        app = self.open()
        self.fakes["planner"].left_out_kept = planner.left_out_kept
        page = app.pages[2]
        app.show_page(2)
        tonight = app.tonight()
        page.build(tonight, 1)
        self.pump()
        nd = NightPlan.from_dict(app.schedule.nights[0])
        bl = nd.blocks_obj()
        if not bl:
            self.skipTest("no block tonight")
        bl[0].locked = True
        tid = bl[0].target_id
        nd.blocks = [b.to_dict() for b in bl]
        app.schedule.nights[0] = nd.to_dict()
        for t in app.targets:
            if t.id == tid:
                t.enabled = False
        seen = {}
        real = self.fakes["planner"].build_schedule

        def spy(start, n, site, optics, targets, options, prior=None, **kw):
            seen["prior"] = prior
            return real(start, n, site, optics, targets, options, prior=prior, **kw)
        self.fakes["planner"].build_schedule = spy
        app.auto_answers = [True]                                   # Remove
        page.build(tonight, 1)
        self.pump()
        kept = [b for n in seen["prior"].nights for b in n.get("blocks", []) if b.get("target_id") == tid
                and b.get("locked")]
        self.assertEqual(kept, [], "the block removed in the question does not come back from the copy")

    def test_past_first_night_files_later_past_nights(self):
        """R1-2/R2-2: a typed past first night never loses the other past nights' marks."""
        sch = Schedule(nights=[night("2026-12-04", blk("A", "2026-12-04", 20, "done")),
                               night("2026-12-05", blk("B", "2026-12-05", 20, "done")),
                               night("2026-12-07", blk("C", "2026-12-07", 20, "done")),
                               night("2026-12-08", blk("D", "2026-12-08", 20, locked=True))])
        out = planner.prepare_build(sch, date(2026, 12, 1), 1, date(2026, 12, 7))
        self.assertEqual(sorted((r["date"], r["status"]) for r in out.history),
                         [("2026-12-04", "done"), ("2026-12-05", "done"), ("2026-12-07", "done")])
        self.assertEqual(out.nights, [], "tonight and later left out: marks filed, the plan dropped")
        inside = planner.prepare_build(sch, date(2026, 12, 4), 2, date(2026, 12, 7))
        self.assertEqual([n["date"] for n in inside.nights], ["2026-12-04", "2026-12-05"])

    def test_history_shows_a_rebuilt_night_once(self):
        """R1-3: History collect leaves out older never-marked records of a night back in the schedule."""
        import history as H
        old = planner.roll_forward(Schedule(nights=[night("2026-12-02", blk("A", "2026-12-02", 20))]),
                                   date(2026, 12, 6))
        again = Schedule(nights=[night("2026-12-02", blk("A", "2026-12-02", 20))], history=old.history)
        rows = H.collect(again, "2026-12-06")
        self.assertEqual(len(rows), 1)

    def test_mark_window_lookup_on_its_own_bar(self):
        """R2-5: the Lights lookup shows on the mark window's own busy bar, with words in the window."""
        self.golden_home()
        app = self.open()
        import threading

        import actuals
        import sched_app as sa
        page = app.pages[2]
        app.show_page(2)
        page.build(date(2026, 10, 20), 1)
        self.pump()
        nd = page.night(0)
        b = nd.blocks_obj()[0]
        hold = threading.Event()
        real = actuals.lights_for

        def slow(*a, **k):
            hold.wait(3)
            return ("", "")
        actuals.lights_for = slow
        try:
            w = sa.MarkWindow(app, nd, b, "done", modal=False)
            self.tick(0.6)
            self.assertTrue(w.busy_bar.jobs, "the window's own bar")
            self.assertIn("Looking for this night's Lights folder", w.read_var.get())
            self.assertIn("Looking for", app.gates.reason(w.read_btn))
            hold.set()
            self.tick(0.6)
            w.close()
        finally:
            actuals.lights_for = real

    def test_edit_refuses_clearing_a_transit_ephemeris(self):
        """SCHEDb-3."""
        self.golden_home()
        app = self.open()
        app.show_page(1)
        t = next(x for x in app.targets if x.kind == "transit" and (x.planet or {}).get("period"))
        dlg = self.sa.EditTargetDialog(app, t, modal=False)
        app.update()
        dlg.vars["period"].set("")
        got, err = dlg.build()
        self.assertIsNone(got)
        self.assertIn("needs its period and Tc", err)
        dlg.win.destroy()

    def test_targets_box_lists_a_far_first_night(self):
        """SCHEDb-5."""
        self.golden_home()
        app = self.open()
        far = app.tonight() + timedelta(days=20)
        app.plan_start = far
        app.show_page(1)
        page = app.pages[1]
        page._fill_span()
        self.assertIn(far, page._span_dates)
        self.assertEqual(page.span_start.get().split(" (")[0], sky.day_text(far, app.site))

    def test_dialog_bar_green_and_spacer(self):
        """X-14, X-15."""
        import style
        from tkinter import ttk
        self.golden_home()
        app = self.open()
        self.assertEqual(ttk.Style().lookup("Card.Horizontal.TProgressbar", "background"), style.BUSY_GREEN)
        bar = style.BusyBar(app)
        self.assertTrue(bar._spacer.winfo_manager(), "the spacer always stays packed")
        tok = bar.begin("x")
        bar.end(tok)
        self.assertTrue(bar._spacer.winfo_manager())

    def test_open_as_text_label(self):
        """SCHEDb-9: no program named on the button."""
        import sched_app as sa
        import inspect
        src = inspect.getsource(sa)
        self.assertIn('text="Open as text"', src)
        self.assertNotIn('text="Open in Notepad"', src)

    def test_forecast_note_plain(self):
        """SCHED-5: a fresh saved forecast's age is a plain note after the ✔, never "Forecast: forecast"."""
        self.golden_home()
        app = self.open()
        page = app.pages[2]
        app.show_page(2)
        src = self.fakes["weather"].SOURCES["Open-Meteo"]
        real = src.fetch

        def aged(self_, site, start, n, options=None):
            out = real(self_, site, start, n, options)
            for v in out.values():
                v["note"] = "forecast from 2 h ago"
            return out
        src.fetch = aged
        try:
            page.build(date(2026, 10, 20), 1)
            self.pump()
        finally:
            src.fetch = real
        msg = page.msg_var.get()
        self.assertTrue(msg.startswith("✔ Built"), msg)
        self.assertIn("Forecast from 2 h ago.", msg)
        self.assertNotIn("Forecast: forecast", msg)


    def test_keep_it_drop_it_words_and_no_second_question(self):
        """R2-9 one block: "Keep it" / "Drop it"; R3-2: after Drop, the hand-set question is not asked again
        about the dropped night."""
        self.golden_home()
        app = self.open()
        self.fakes["planner"].left_out_kept = planner.left_out_kept
        page = app.pages[2]
        app.show_page(2)
        tonight = app.tonight()
        page.build(tonight, 2)
        self.pump()
        nd = NightPlan.from_dict(app.schedule.nights[1])
        bl = nd.blocks_obj()
        if not bl:
            self.skipTest("no block on night 2")
        bl[0].set_by_user = True
        tid = bl[0].target_id
        nd.blocks = [b.to_dict() for b in bl]
        app.schedule.nights[1] = nd.to_dict()
        for t in app.targets:
            if t.id == tid:
                t.enabled = False                       # also stale: the old flow asked about it a second time
        asked = []
        real = self.sa.ask_two

        def spy(app_, title, message, first, second):
            asked.append((first, second, message))
            return "second"
        self.sa.ask_two = spy
        n_yes = []
        real_yes = self.sa.ask_yes_no
        self.sa.ask_yes_no = lambda a, t, m, y="Continue": n_yes.append(m) or True
        try:
            page.build(tonight, 1)
            self.pump()
        finally:
            self.sa.ask_two = real
            self.sa.ask_yes_no = real_yes
        self.assertEqual([(a, b) for a, b, _m in asked], [("Keep it", "Drop it")])
        self.assertIn("Marked blocks are kept in History either way.", asked[0][2])
        self.assertEqual(n_yes, [], "no second question about the dropped night's block")

    def test_marks_come_back_to_a_rebuilt_night(self):
        """R3-1: a night built again gets its filed Done mark back on its tab."""
        sch = Schedule(nights=[night("2026-12-07", blk("A", "2026-12-07", 20, "done"))])
        later = planner.prepare_build(sch, date(2026, 12, 8), 1, date(2026, 12, 7))
        self.assertEqual([r["status"] for r in later.history], ["done"])
        back = planner.prepare_build(Schedule(nights=later.nights, history=later.history), date(2026, 12, 7), 1,
                                     date(2026, 12, 7))
        self.assertEqual(back.history, [])
        self.assertEqual([b["status"] for b in back.nights[0]["blocks"]], ["done"])

    def test_more_gates(self):
        """R2-6/R2-12: Find buttons need the site, Look up and add a name, History's Export CSV… a past night."""
        self.golden_home()
        app = self.open()
        self.tick()
        find = self.gate("Find suggested transits…")
        self.assertFalse(find.instate(["disabled"]))
        lat = app.settings["site"]["lat"]
        app.settings["site"]["lat"] = None
        self.tick()
        self.assertTrue(find.instate(["disabled"]))
        self.assertIn("Enter your site", app.gates.reason(find))
        app.settings["site"]["lat"] = lat
        app.show_history()
        self.tick()
        exp = app.history_page.export_btn
        if not app.history_page.rows:
            self.assertTrue(exp.instate(["disabled"]))
            self.assertIn("No past nights to export yet", app.gates.reason(exp))

    def test_observer_code_shown_in_capitals(self):
        """R2-11."""
        self.golden_home()
        app = self.open()
        setup = app.pages[0]
        app.show_page(0)
        setup.vars["observer_code"].set(" jaba ")
        self.assertTrue(setup.save())
        self.assertEqual(setup.vars["observer_code"].get(), "JABA")

    def test_first_night_box_follows_the_dates_choice(self):
        """R1-9."""
        self.golden_home()
        app = self.open()
        page = app.pages[2]
        app.show_page(2)
        page.start_var.set(page._label(app.tonight(), True))
        app.settings["site"]["date_format"] = "iso"
        page._fill_controls()
        self.assertTrue(page.start_var.get().startswith(sky.day_text(app.tonight(), "iso")), page.start_var.get())

    def test_plot_fault_said_with_a_warning(self):
        """R2-8/R3-9: a missing night plot is said on the plan card result line, with ⚠."""
        self.golden_home()
        app = self.open()
        sch = app.pages[2]
        app.show_page(2)
        sch.build(date(2026, 10, 20), 1)
        self.pump()
        ob = app.pages[3]
        app.show_page(3)
        self.pump()

        class Ex:
            @staticmethod
            def plan_card_html(*a, **k):
                return "<html></html>"
        ob._plot_faults = ["Tue 20 Oct (bad axis)"]
        ob._make_card(Ex, [sch.night(0)], None, False, " Without the plot for Tue 20 Oct (bad axis).")
        msg = ob.msg_var.get() if hasattr(ob, "msg_var") else ""
        self.assertIn("⚠ The plan card is open in your browser", msg)
        self.assertIn("Without the plot for Tue 20 Oct (bad axis).", msg)


    def test_done_mark_comes_back_in_the_window(self):
        """R3-1/R4-1 through the real Build (with _merge_live): mark tonight Done, build tomorrow only, build
        tonight again: the block is Done on its tab and History shows it once. Also from the state an earlier
        build left (mark in the history, never-marked copy still in the schedule)."""
        self.golden_home()
        app = self.open()
        for f in ("left_out_kept", "roll_forward", "prepare_build"):
            setattr(self.fakes["planner"], f, getattr(planner, f))
        page = app.pages[2]
        app.show_page(2)
        tonight = app.tonight()
        page.build(tonight, 1)
        self.pump()
        nd = NightPlan.from_dict(app.schedule.nights[0])
        bl = nd.blocks_obj()
        if not bl:
            self.skipTest("no block tonight")
        bl[0].status = "done"
        tid, st = bl[0].target_id, bl[0].start
        nd.blocks = [b.to_dict() for b in bl]
        app.schedule.nights[0] = nd.to_dict()
        page.build(tonight + timedelta(days=1), 1)
        self.pump()
        self.assertTrue(any(r.get("status") == "done" for r in app.schedule.history))
        page.build(tonight, 1)
        self.pump()
        night0 = [n for n in app.schedule.nights if n["date"] == tonight.isoformat()][0]
        got = [b for b in night0["blocks"] if b.get("target_id") == tid and abs(b.get("start", 0) - st) < 1e-6]
        self.assertEqual([b.get("status") for b in got], ["done"])
        import history as H
        rows = [r for r in H.collect(app.schedule, (tonight + timedelta(days=1)).isoformat())
                if r.night == tonight.isoformat() and r.name == got[0]["name"]]
        self.assertEqual(len(rows), 1)
        # R4-1: an earlier build's leftover: mark in the history, never-marked copy in the schedule
        rec = planner.history_record(tonight.isoformat(), Block.from_dict(got[0]))
        planned = dict(got[0], status="planned")
        app.schedule.nights = [dict(night0, blocks=[planned])]
        app.schedule.history = [rec]
        page.build(tonight, 1)
        self.pump()
        night0 = [n for n in app.schedule.nights if n["date"] == tonight.isoformat()][0]
        self.assertEqual([b.get("status") for b in night0["blocks"] if b.get("target_id") == tid], ["done"])

    def test_restored_transit_keeps_its_event(self):
        """R4-2: a Done transit filed and restored keeps ingress/mid/egress and its fixed time."""
        d = date(2026, 12, 7)
        s0 = jd_local(d, 21, 0)
        b = Block(target_id="T", name="WASP-12 b", mode="T", kind="transit", start=s0, end=s0 + 3 / 24,
                  status="done", fixed=True, t1=s0 + 0.5 / 24, tc=s0 + 1.5 / 24, t4=s0 + 2.5 / 24)
        sch = Schedule(nights=[NightPlan(date="2026-12-07", blocks=[b.to_dict()]).to_dict()])
        filed = planner.prepare_build(sch, date(2026, 12, 8), 1, d)
        back = planner.prepare_build(Schedule(nights=filed.nights, history=filed.history), d, 1, d)
        nb = Block.from_dict(back.nights[0]["blocks"][0])
        self.assertTrue(nb.fixed)
        self.assertAlmostEqual(nb.tc, s0 + 1.5 / 24, places=9)
        self.assertEqual(nb.status, "done")

    def test_damaged_records_stay_in_history(self):
        """R4-5: a record with a bad start, an unknown status or a padded date is never half restored."""
        recs = [{"date": "2026-12-07 ", "target_id": "A", "status": "done", "start": 2461382.5, "end": 2461382.6},
                {"date": "2026-12-07", "target_id": "B", "status": "done", "start": "x", "end": 2461382.6},
                {"date": "2026-12-07", "target_id": "C", "status": "weird", "start": 2461382.5,
                 "end": 2461382.6},
                {"date": "2026-12-07", "target_id": "D", "status": "done", "start": float("nan"),
                 "end": 2461382.6}]
        out = planner.prepare_build(Schedule(nights=[], history=recs), date(2026, 12, 7), 1, date(2026, 12, 7))
        self.assertEqual([b["target_id"] for n in out.nights for b in n["blocks"]], ["A"], "padded date restored")
        self.assertEqual(sorted(r["target_id"] for r in out.history), ["B", "C", "D"])

    def test_move_gray_for_a_marked_block(self):
        """R4 seen in passing: Move to night… on a Done block would drop its mark: gray with the reason."""
        self.golden_home()
        app = self.open()
        page = app.pages[2]
        app.show_page(2)
        page.build(date(2026, 10, 20), 2)
        self.pump()
        tab = page.tabs[0]
        tab.shown()
        nd = page.night(0)
        bl = nd.blocks_obj()
        bl[0].status = "done"
        nd.blocks = [b.to_dict() for b in bl]
        app.schedule.nights[0] = nd.to_dict()
        tab.fill()
        tab.select_block(0)
        self.tick()
        self.assertTrue(tab.move_btn.instate(["disabled"]))
        self.assertIn("is marked", app.gates.reason(tab.move_btn))
        self.assertFalse(tab.move_block(0, 1))

    def test_search_failed_words(self):
        """R3-9: the mark window says the search failed, in plain words (no raw [Errno …])."""
        self.golden_home()
        app = self.open()
        import actuals
        import sched_app as sa
        page = app.pages[2]
        app.show_page(2)
        page.build(date(2026, 10, 20), 1)
        self.pump()
        nd = page.night(0)
        real = actuals.lights_for

        def boom(*a, **k):
            raise PermissionError(13, "Permission denied", "W:/lib")
        actuals.lights_for = boom
        try:
            w = sa.MarkWindow(app, nd, nd.blocks_obj()[0], "done", modal=False)
            self.tick(0.8)
            self.assertEqual(w.read_var.get(), "The search for this night's Lights folder failed (Permission "
                                               "denied); Browse… to it, or type the values.")
            w.close()
        finally:
            actuals.lights_for = real

    def test_zone_note(self):
        """R3-4: SHOBS-P without a time zone and none here: check the guessed one."""
        p = os.path.join(self.tmp, "p.json")
        with open(p, "w", encoding="utf-8") as fh:
            json.dump({"site_lat": 35.3, "site_lon": -81.9}, fh)
        os.environ["SHOBS_P_SETTINGS"] = p
        self.golden_home()
        app = self.open()
        app.settings["site"]["tz"] = ""
        setup = app.pages[0]
        settings.read_shobs_p()
        setup._show_provenance()
        self.assertIn("SHOBS-P's settings have no time zone; check the one guessed here and Save.",
                      setup.prov_var.get())

    def test_old_dew_line_not_shown(self):
        """A night saved with the night-wide dew line shows its other lines, not that one (John 27 Dec 2026)."""
        self.golden_home()
        app = self.open()
        page = app.pages[2]
        app.show_page(2)
        page.build(date(2026, 10, 20), 1)
        self.pump()
        nd = page.night(0)
        nd.notes = list(nd.notes or []) + ["⚠ Dew expected from 01:00", "Dew expected from 01:00", "⚠ Something else"]
        app.schedule.nights[0] = nd.to_dict()
        tab = page.tabs[0]
        tab.shown()
        tab.fill()
        texts = [str(w.cget("text")) for w in tab.notes_box.winfo_children()]
        self.assertFalse([x for x in texts if "Dew expected" in x], texts)
        self.assertIn("⚠ Something else", texts)


class Tools(unittest.TestCase):
    """X-7 and S-12."""

    def test_release_zip_refusals(self):
        """X-7 / R1-11 in a throw-away repository: an untracked app file with a space in its name, run from
        tools/, an edited CITATION.cff."""
        import shutil
        import subprocess
        sys.path.insert(0, os.path.join(HERE, "tools"))
        import make_release_zip as m
        tmp = tempfile.mkdtemp()
        try:
            with open(os.path.join(HERE, "shared_manifest.json"), encoding="utf-8") as fh:
                carried = [r["file"] for r in json.load(fh)["files"]]
            for f in ["settings.py", "CITATION.cff", "shared_manifest.json"] + carried:
                shutil.copy(os.path.join(HERE, f), tmp)
            os.makedirs(os.path.join(tmp, "tools"))
            git = ["git", "-c", "user.name=t", "-c", "user.email=t@t"]
            subprocess.run(git + ["init", "-q"], cwd=tmp, check=True)
            subprocess.run(git + ["add", "-A"], cwd=tmp, check=True)
            subprocess.run(git + ["commit", "-qm", "x"], cwd=tmp, check=True)
            old = os.getcwd()
            os.chdir(os.path.join(tmp, "tools"))
            try:
                self.assertEqual(m.refuse_reasons(), [])
                with open(os.path.join(tmp, "new helper.py"), "w") as fh:
                    fh.write("x = 1\n")
                with open(os.path.join(tmp, "CITATION.cff"), "a") as fh:
                    fh.write("# edited\n")
                with open(os.path.join(tmp, "shared_manifest.json"), "a") as fh:
                    fh.write("\n")
                got = m.refuse_reasons()
                # a committed shared file that no longer matches the manifest is refused (shobs-build-kit gate)
                with open(os.path.join(tmp, "shobs_update.py"), "a") as fh:
                    fh.write("# a local edit\n")
                subprocess.run(git + ["commit", "-qam", "y"], cwd=tmp, check=True)
                got2 = m.refuse_reasons()
            finally:
                os.chdir(old)
            self.assertTrue(any("new helper.py" in r for r in got), got)
            self.assertTrue(any("not committed" in r and "CITATION.cff" in r for r in got), got)
            self.assertTrue(any("not committed" in r and "shared_manifest.json" in r for r in got), got)
            self.assertTrue(any(r.startswith("shobs_update.py differs from shared_manifest.json") for r in got2), got2)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_settings_writable(self):
        tmp = tempfile.mkdtemp()
        old = os.environ.get("SHOBS_SCHED_HOME")
        os.environ["SHOBS_SCHED_HOME"] = tmp
        try:
            self.assertTrue(settings.settings_writable())
            self.assertFalse(os.path.exists(os.path.join(tmp, ".shobs_sched_write_test.tmp")))
            missing = os.path.join(tmp, "not", "there")
            os.environ["SHOBS_SCHED_HOME"] = missing
            self.assertFalse(settings.settings_writable())
        finally:
            if old is None:
                os.environ.pop("SHOBS_SCHED_HOME", None)
            else:
                os.environ["SHOBS_SCHED_HOME"] = old

    def test_comp_note_on_the_result_line(self):
        import sched_app as sa

        class CM:
            @staticmethod
            def prefetch(targets, optics, step, tg=None):
                return {"asked": 2, "got": 0, "failed": 2, "names": ["HD 219134", "S033"]}
        saved = dict(sa._MODULES)
        try:
            sa._MODULES["comps"] = CM
            sa._MODULES["targets"] = object()
            note = sa.SchedulePage._prefetch_comps([], None, lambda *_a: None)
        finally:
            sa._MODULES.clear()
            sa._MODULES.update(saved)
        self.assertEqual(note, "Comp stars not checked for HD 219134 and S033 (APASS did not answer): their "
                               "exposures are judged on the target alone.")


@unittest.skipUnless(HAVE_TK, "needs Tk")
class ReshootNits(Base):
    """Nits found while reshooting the manual on the fixed build (7 Dec 2026)."""

    def test_removed_line_cleared_when_a_target_is_added(self):
        # "✔ Removed DY Peg." stayed under the lists after DY Peg was added back
        from models import Target
        self.golden_home()
        app = self.open()
        page = app.pages[1]
        t = Target(name="RR Testvar", kind="variable", mode="V", ra=347.21, dec=17.22, source="VSX")
        t.elements = {"vtype": "SXPHE", "any_time": True}
        page.accept(t)
        self.pump()
        page.select_target(t.id)
        self.pump()
        self.assertEqual([x.name for x in page.selected_targets()], ["RR Testvar"])
        from unittest import mock
        with mock.patch("sched_app.ask_yes_no", lambda *a, **k: True):
            page.remove_selected()
        self.assertTrue(page.msg_var.get().startswith("✔ Removed RR Testvar"), page.msg_var.get())
        t2 = Target(name="RR Testvar", kind="variable", mode="V", ra=347.21, dec=17.22, source="VSX")
        t2.elements = {"vtype": "SXPHE", "any_time": True}
        page.accept(t2)
        self.assertEqual(page.msg_var.get(), "")
        self.assertEqual(page.add_ind.var.get(), "✔ Added RR Testvar (VSX).")
        # found already in the list: the stale line goes too
        with mock.patch("sched_app.ask_yes_no", lambda *a, **k: True):
            page.select_target(t2.id)
            self.pump()
            page.remove_selected()
        self.assertTrue(page.msg_var.get().startswith("✔ Removed RR Testvar"))
        listed = next(x for x in app.targets if not x.suggested)
        page.accept(Target(name=listed.name, kind=listed.kind, mode=listed.mode, ra=listed.ra, dec=listed.dec,
                           source="VSX"))
        self.assertEqual(page.msg_var.get(), "")
        self.assertIn("already in the list", page.add_ind.var.get())

    def test_add_star_line_survives_the_clear(self):
        from models import Target  # noqa: F401
        self.golden_home()
        app = self.open()
        page = app.pages[1]
        page.add_star("RR Fieldtest", {"ra": 10.0, "dec": 20.0, "vmag": 9.0}, "What is it?", [],
                      pick="Campaign (a star you visit on many nights)")
        self.assertTrue(page.msg_var.get().startswith("✔ RR Fieldtest is a campaign"), page.msg_var.get())


if __name__ == "__main__":
    unittest.main()
