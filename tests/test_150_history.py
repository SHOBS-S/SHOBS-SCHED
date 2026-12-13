"""SHOBS-SCHED 1.5.0 part 2, GitHub #8 History (John's calls, 5 Dec 2026):
- a marked block records what happened (actual start/end, exposure, frames: read from the night's lights or typed)
  and a one-line note; old schedule files load unchanged;
- one history_record helper for every path into the history, so the fields can't drift;
- the History page: Replaced (a never-marked block overlapping a Done/Partial that night; old records by night only),
  sort by Night / Target / heading, summary, CSV on the site clock;
- the Lights folder pre-fill from SHOBS-DATA's library (shared shobs_data_link, 1.1.0 and later), else the last folder;
- Re-review asks about EVERY unmarked block on past nights."""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import actuals  # noqa: E402
import history as H  # noqa: E402
import planner  # noqa: E402
import shobs_data_link as link  # noqa: E402
import sky  # noqa: E402
from models import Block, NightPlan, Schedule  # noqa: E402

from tests.test_app import HAVE_TK, Base  # noqa: E402

TZ = "America/New_York"


def jd(y, mo, d, h, mi, s=0):
    return sky.jd_from_datetime(datetime(y, mo, d, h, mi, s, tzinfo=timezone.utc))


def fits(path, **cards):
    """A header-only FITS file with the given cards."""
    lines = ["SIMPLE  =                    T", "BITPIX  =                   16", "NAXIS   =                    0"]
    for k, v in cards.items():
        k = k.replace("_", "-")
        if isinstance(v, str):
            lines.append(f"{k:<8}= '{v}'")
        else:
            lines.append(f"{k:<8}= {v:>20}")
    lines.append("END")
    data = "".join(x.ljust(80) for x in lines).encode("ascii")
    data += b" " * (-len(data) % 2880)
    with open(path, "wb") as fh:
        fh.write(data)


class LinkCopy(unittest.TestCase):
    def test_shared_link_version(self):
        # the version SCHED's code was written against; the file's bytes are checked by shared_check (test_150_kit)
        self.assertEqual(link.SHOBS_DATA_LINK_VERSION, "1.2.1")


class OldFiles(unittest.TestCase):
    def test_old_block_and_history_load(self):
        old = {"target_id": "a", "name": "HD 219134", "start": 1.0, "end": 1.1, "status": "done"}
        b = Block.from_dict(old)
        self.assertIsNone(b.actual_start)
        self.assertEqual((b.note, b.actual_source, b.actual_lights), ("", "", ""))
        sch = Schedule.from_dict({"nights": [], "history": [
            {"date": "2026-10-22", "target_id": "h", "name": "HAT-P-32 b", "status": "done", "minutes": 325.0}]})
        rows = H.collect(sch, "2026-12-06")
        self.assertEqual(len(rows), 1)
        self.assertTrue(rows[0].old)
        self.assertEqual(H.cells(rows[0], TZ)["actual"], "as planned (not recorded)")
        self.assertEqual(H.cells(rows[0], TZ)["planned"], "325 min")


class OneRecordHelper(unittest.TestCase):
    def night(self):
        b = Block(target_id="a", name="HD 219134", mode="T", kind="campaign", start=jd(2026, 12, 5, 1, 10),
                  end=jd(2026, 12, 5, 7, 30), exposure_s=30.0, frames=700, status="done",
                  actual_start=jd(2026, 12, 5, 1, 14), actual_end=jd(2026, 12, 5, 7, 22), actual_exposure_s=30.0,
                  actual_frames=612, actual_source="frames", actual_lights="W:\\x\\Lights", note="autofocus late")
        return NightPlan(date="2026-12-04", blocks=[b.to_dict()])

    def test_every_path_same_fields(self):
        sch = Schedule(nights=[self.night().to_dict()])
        rolled = planner.roll_forward(sch, date(2026, 12, 6)).history[0]
        running = planner.running_records(sch.nights, "2026-12-06")[0]
        self.assertEqual(running.pop("scheduled"), True)
        self.assertIsInstance(rolled.pop("block"), dict)     # review R4-2: a filed record keeps its whole block
        self.assertEqual(rolled, running)
        for k in ("mode", "kind", "start", "end", "exposure_s", "frames", "actual_start", "actual_end",
                  "actual_exposure_s", "actual_frames", "actual_source", "actual_lights", "note"):
            self.assertIn(k, rolled)
        self.assertEqual(rolled["note"], "autofocus late")
        self.assertEqual(rolled["minutes"], round(Block.from_dict(self.night().blocks[0]).minutes(), 1))

    def test_build_keeps_marked_block_with_its_record(self):
        kept = planner._kept_blocks(self.night())
        self.assertEqual(kept[0].actual_frames, 612)
        self.assertEqual(kept[0].note, "autofocus late")


class Replaced(unittest.TestCase):
    def rec(self, name, status, a=None, b=None, night="2026-11-08"):
        r = {"date": night, "target_id": name, "name": name, "status": status, "minutes": 60.0}
        if a is not None:
            r.update(start=a, end=b, mode="V", kind="variable")
        return r

    def test_timed_overlap(self):
        t0 = jd(2026, 11, 9, 1, 0)
        sch = Schedule(history=[self.rec("HD 219134", "done", t0, t0 + 0.1),
                                self.rec("MW Cam", "planned", t0 + 0.05, t0 + 0.15),
                                self.rec("BL Cam", "planned", t0 + 0.2, t0 + 0.25)])
        by = {r.name: r for r in H.collect(sch, "2026-12-06")}
        self.assertEqual(by["MW Cam"].word, H.REPLACED)
        self.assertEqual(by["BL Cam"].word, H.NOT_MARKED)          # later the same night: not replaced
        self.assertEqual(H.cells(by["MW Cam"], TZ)["actual"], "not counted")

    def test_replaced_by_recorded_times(self):
        t0 = jd(2026, 11, 9, 1, 0)
        done = self.rec("HD 219134", "done", t0 + 0.3, t0 + 0.4)
        done.update(actual_start=t0 + 0.01, actual_end=t0 + 0.09)          # observed early, in most of MW Cam's slot
        sch = Schedule(history=[done, self.rec("MW Cam", "planned", t0, t0 + 0.1)])
        self.assertEqual({r.name: r.word for r in H.collect(sch, "2026-12-06")}["MW Cam"], H.REPLACED)

    def test_running_long_replaces_nothing(self):
        """Fable re-check N1: a Done block whose frames run 5 min past its plan does not replace the next block."""
        t0 = jd(2026, 11, 9, 1, 0)
        done = self.rec("HD 219134", "done", t0, t0 + 120 / 1440)
        done.update(actual_start=t0, actual_end=t0 + 125 / 1440)
        nxt = self.rec("BL Cam", "planned", t0 + 123 / 1440, t0 + 243 / 1440)
        self.assertEqual({r.name: r.word for r in H.collect(Schedule(history=[done, nxt]), "2026-12-06")}["BL Cam"],
                         H.NOT_MARKED)

    def test_old_records_same_night(self):
        """John's 8 Nov night: HD 219134 Done; GSC 03308-00462 and MW Cam never marked (records from before 1.5.0,
        no times): both Replaced, not counted anywhere."""
        sch = Schedule(history=[self.rec("HD 219134", "done"), self.rec("GSC 03308-00462", "planned"),
                                self.rec("MW Cam", "planned"), self.rec("BL Cam", "planned", night="2026-11-07")])
        rows = H.collect(sch, "2026-12-06")
        by = {r.name: r for r in rows}
        self.assertTrue(by["GSC 03308-00462"].replaced and by["MW Cam"].replaced)
        self.assertFalse(by["BL Cam"].replaced)
        sm = H.summary(rows)
        self.assertEqual((sm["nights"], sm["clear"], sm["not_marked"], sm["replaced"]), (2, 1, 1, 2))


class PageModel(unittest.TestCase):
    def rows(self):
        t = jd(2026, 12, 5, 1, 10)
        hist = [
            {"date": "2026-12-04", "target_id": "a", "name": "HD 219134", "status": "done", "minutes": 380.0,
             "mode": "T", "start": t, "end": t + 380 / 1440, "exposure_s": 30.0, "frames": 700,
             "actual_start": t + 4 / 1440, "actual_end": t + 372 / 1440, "actual_exposure_s": 30.0,
             "actual_frames": 612, "actual_source": "frames", "note": "autofocus late"},
            {"date": "2026-12-03", "target_id": "b", "name": "2MASS J02481220+5052548", "status": "partial",
             "minutes": 360.0, "mode": "V", "start": t - 1, "end": t - 1 + 0.25, "exposure_s": 60.0, "frames": 300,
             "note": "cirrus after 23:30"},
            {"date": "2026-12-02", "target_id": "a", "name": "HD 219134", "status": "clouded", "minutes": 380.0,
             "mode": "T", "start": t - 2, "end": t - 2 + 0.26},
        ]
        return H.collect(Schedule(history=hist), "2026-12-06")

    def test_cells_and_summary(self):
        rows = H.sort_rows(self.rows())
        self.assertEqual([r.night for r in rows], ["2026-12-04", "2026-12-03", "2026-12-02"])
        c = H.cells(rows[0], TZ)
        self.assertEqual((c["night"], c["planned"], c["actual"], c["exposure"], c["frames"]),
                         ("Fri 04 Dec 2026", "20:10–02:30", "20:14–02:22 (368 min)", "30 s", "612"))
        c = H.cells(rows[1], TZ)
        self.assertEqual((c["actual"], c["frames"]), ("as planned (360 min)", "300"))
        self.assertEqual(H.cells(rows[2], TZ)["actual"], "—")
        sm = H.summary(rows)
        self.assertEqual((sm["nights"], sm["clear"], sm["clear_pct"]), (3, 1, 33))
        self.assertAlmostEqual(sm["observed_h"], (368 + 360) / 60.0, places=3)
        self.assertEqual(sm["per_target"][0], ("HD 219134", "1 Done, 1 Clouded"))

    def test_sorting(self):
        rows = self.rows()
        self.assertEqual([r.name for r in H.sort_rows(rows, "target")][0], "2MASS J02481220+5052548")
        hd = [r.night for r in H.sort_rows(rows, "target") if r.name == "HD 219134"]
        self.assertEqual(hd, ["2026-12-04", "2026-12-02"])             # nights newest first within a target
        up = [r.night for r in H.sort_rows(rows, column="night")]
        self.assertEqual(up, sorted(up))
        self.assertEqual([r.night for r in H.sort_rows(rows, column="night", reverse=True)], sorted(up)[::-1])

    def test_csv(self):
        text = H.to_csv(H.sort_rows(self.rows()), TZ, "1.5.0")
        lines = text.splitlines()
        self.assertTrue(lines[0].startswith("# SHOBS-SCHED 1.5.0 history; times on the site clock (America/New_York)"))
        self.assertEqual(lines[1].split(","), list(H.CSV_COLUMNS))
        first = lines[2].split(",")
        self.assertEqual(first[:12], ["2026-12-04", "HD 219134", "T", "Done", "20:10", "02:30", "380", "20:14",
                                      "02:22", "368", "30", "612"])
        self.assertEqual(first[12:], ["frames", "autofocus late"])

    def test_past_nights_still_in_schedule(self):
        b = Block(target_id="x", name="BL Cam", start=jd(2026, 12, 5, 1, 0), end=jd(2026, 12, 5, 2, 0))
        m = Block(target_id="y", name="DY Peg", start=jd(2026, 12, 7, 1, 0), end=jd(2026, 12, 7, 2, 0),
                  status="clouded")
        f = Block(target_id="z", name="Algol", start=jd(2026, 12, 7, 3, 0), end=jd(2026, 12, 7, 4, 0))
        sch = Schedule(nights=[NightPlan(date="2026-12-04", blocks=[b.to_dict()]).to_dict(),
                               NightPlan(date="2026-12-06", blocks=[m.to_dict(), f.to_dict()]).to_dict()])
        names = {r.name for r in H.collect(sch, "2026-12-06")}
        self.assertEqual(names, {"BL Cam", "DY Peg"})                  # a past night, and a marked block tonight


class Actuals(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_read(self):
        d = self.tmp
        t = datetime(2026, 12, 5, 1, 14, 0)
        for k in range(5):
            fits(os.path.join(d, f"Light_HD 219134_{k:03d}.fit"), IMAGETYP="Light", OBJECT="HD 219134",
                 EXPTIME=30.0, DATE_OBS=(t + timedelta(seconds=33 * k)).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3])
        # another name for the same field (an ASIAIR mislabel): matched by position (OBJCTRA/OBJCTDEC)
        fits(os.path.join(d, "Light_other_000.fit"), IMAGETYP="Light", OBJECT="Wrong name", EXPTIME=30.0,
             OBJCTRA="23 13 16.9", OBJCTDEC="+57 10 06", DATE_OBS="2026-12-05T01:20:00")
        # another target of the night, far away: skipped
        fits(os.path.join(d, "Light_BL Cam_000.fit"), IMAGETYP="Light", OBJECT="BL Cam", EXPTIME=10.0,
             RA=51.1, DEC=63.6, DATE_OBS="2026-12-05T03:00:00")
        fits(os.path.join(d, "Dark_30s.fit"), IMAGETYP="Dark", OBJECT="HD 219134", EXPTIME=30.0,
             DATE_OBS="2026-12-05T12:00:00")
        with open(os.path.join(d, "junk.fit"), "wb") as fh:
            fh.write(b"not fits")
        os.makedirs(os.path.join(d, "sub"))
        res = actuals.read_actuals(d, ["HD 219134 b"], 348.3206, 57.1685)
        self.assertEqual((res["frames"], res["skipped"], res["unreadable"]), (6, 2, 1))
        self.assertEqual(res["exposure_s"], 30.0)
        self.assertAlmostEqual(res["start"], jd(2026, 12, 5, 1, 14), places=6)
        self.assertAlmostEqual(res["end"], jd(2026, 12, 5, 1, 20, 30), places=6)
        w = actuals.words(res, "HD 219134 b")
        self.assertTrue(w.startswith("✔ 6 frames of HD 219134 b read (2 other frames skipped; 1 could not be read"))
        self.assertNotIn("⚠", w)

    def test_night_window_and_edge_headers(self):
        """Fable review 1.5.0: only the block's night counts; a missing EXPTIME never breaks the sort; DATE-OBS with
        an offset, a date with TIME-OBS, a leap second; RA/DEC as text; a twilight flat is not a light."""
        d = self.tmp
        fits(os.path.join(d, "a.fit"), IMAGETYP="Light", OBJECT="HD 219134", EXPTIME=30.0,
             DATE_OBS="2026-12-05T01:00:00+00:00")
        fits(os.path.join(d, "b.fit"), IMAGETYP="Light", OBJECT="HD 219134", DATE_OBS="2026-12-05T01:00:00")
        fits(os.path.join(d, "c.fit"), IMAGETYP="Light", OBJECT="HD 219134", EXPTIME=30.0,
             DATE_OBS="2026-12-05", TIME_OBS="02:00:00")
        fits(os.path.join(d, "d.fit"), IMAGETYP="Light", OBJECT="HD 219134", EXPTIME=30.0,
             DATE_OBS="2026-12-04T20:00:00-05:00")                            # = 01:00 UTC on the 5th
        fits(os.path.join(d, "e.fit"), IMAGETYP="Light", OBJECT="HD 219134", EXPTIME=30.0,
             DATE_OBS="2026-12-05T02:59:60")                                  # leap second = 03:00:00
        fits(os.path.join(d, "f.fit"), IMAGETYP="Light", OBJECT="other", EXPTIME=30.0, RA="23 13 16.9",
             DEC="+57 10 06", DATE_OBS="2026-12-05T01:30:00")                # RA as text = hours
        fits(os.path.join(d, "g.fit"), IMAGETYP="Twilight Flat", OBJECT="HD 219134", EXPTIME=1.0,
             DATE_OBS="2026-12-05T11:00:00")
        fits(os.path.join(d, "h.fit"), IMAGETYP="Light", OBJECT="HD 219134", EXPTIME=30.0,
             DATE_OBS="2026-12-02T01:00:00")                                  # another night
        night = (sky.local_noon_jd(date(2026, 12, 4), TZ), sky.local_noon_jd(date(2026, 12, 5), TZ))
        res = actuals.read_actuals(d, ["HD 219134"], 348.3206, 57.1685, night=night)
        self.assertEqual((res["frames"], res["other_nights"], res["skipped"], res["undated"]), (6, 1, 1, 0))
        self.assertAlmostEqual(res["start"], jd(2026, 12, 5, 1, 0), places=6)
        self.assertAlmostEqual(res["end"], jd(2026, 12, 5, 3, 0, 30), places=6)
        self.assertIn("1 frame of other nights skipped", actuals.words(res, "HD 219134"))
        self.assertEqual(actuals.read_actuals(d, ["HD 219134"], night=night)["frames"], 5)   # no position: by name
        self.assertAlmostEqual(actuals._pointing({"RA": "348.32", "DEC": "57.17"})[0], 348.32)
        lone = os.path.join(self.tmp, "lone")
        os.makedirs(lone)
        fits(os.path.join(lone, "x.fit"), IMAGETYP="Light", OBJECT="HD 219134", DATE_OBS="2026-12-05T01:00:00")
        res = actuals.read_actuals(lone, ["HD 219134"])
        self.assertEqual((res["frames"], res["start"], res["end"]), (1, res["start"], res["start"]))  # no length

    def test_none_of_ours(self):
        fits(os.path.join(self.tmp, "a.fit"), IMAGETYP="Light", OBJECT="BL Cam", EXPTIME=10.0,
             DATE_OBS="2026-12-05T03:00:00")
        res = actuals.read_actuals(self.tmp, ["HD 219134"])
        self.assertEqual(res["frames"], 0)
        self.assertTrue(actuals.words(res, "HD 219134").startswith("No frames of HD 219134 found"))

    def test_errors(self):
        with self.assertRaises(actuals.ActualsError):
            actuals.read_actuals(os.path.join(self.tmp, "nope"), ["x"])
        with self.assertRaises(actuals.ActualsError):
            actuals.read_actuals(self.tmp, ["x"])          # no FITS frames

    def test_prefill_library_then_last(self):
        home = os.path.join(self.tmp, "home")
        lib = os.path.join(self.tmp, "W")
        lights = os.path.join(lib, "Exoplanet", "HD 219134", "4Dec26", "Lights")
        os.makedirs(lights)
        os.makedirs(home)
        with open(os.path.join(home, "data_settings.json"), "w", encoding="utf-8") as fh:
            json.dump({"library": lib}, fh)
        old = os.environ.get("SHOBS_DATA_HOME")
        os.environ["SHOBS_DATA_HOME"] = home
        link.forget_library()
        try:
            b = Block(name="HD 219134 b")
            self.assertEqual(actuals.lights_for(b, "2026-12-04"), (lights, "library"))
            self.assertEqual(actuals.lights_for(b, "2026-12-05", last=self.tmp), (self.tmp, "last"))
            os.environ["SHOBS_DATA_HOME"] = os.path.join(self.tmp, "no_data")      # no SHOBS-DATA: stand-alone
            link.forget_library()
            self.assertEqual(actuals.lights_for(b, "2026-12-04", last=self.tmp), (self.tmp, "last"))
            self.assertEqual(actuals.lights_for(b, "2026-12-04", last=os.path.join(self.tmp, "gone")), ("", ""))
        finally:
            if old is None:
                os.environ.pop("SHOBS_DATA_HOME", None)
            else:
                os.environ["SHOBS_DATA_HOME"] = old
            link.forget_library()


    def _library(self):
        home = os.path.join(self.tmp, "home")
        lib = os.path.join(self.tmp, "W")
        os.makedirs(home)
        with open(os.path.join(home, "data_settings.json"), "w", encoding="utf-8") as fh:
            json.dump({"library": lib}, fh)
        old = os.environ.get("SHOBS_DATA_HOME")
        os.environ["SHOBS_DATA_HOME"] = home
        link.forget_library()

        def restore():
            if old is None:
                os.environ.pop("SHOBS_DATA_HOME", None)
            else:
                os.environ["SHOBS_DATA_HOME"] = old
            link.forget_library()
        self.addCleanup(restore)
        return lib

    def test_prefill_hand_named_folders_151(self):
        """1.5.1 (Fable S151-3): the manual's examples (ch 6) found through lights_for, not just the link's version."""
        lib = self._library()
        cases = [("Variables", "SZ Lyn", "29Nov2026", "SZ Lyn", "2026-11-29"),
                 ("Variables", "U Peg", "20261129", "U Peg", "2026-11-29"),
                 ("Variables", "AA LMi", "29Nov26_run2", "AA LMi", "2026-11-29"),
                 ("Exoplanet", "WASP-12", "2026-11-29", "WASP-12 b", "2026-11-29"),
                 ("Exoplanet", "55 Cnc", "4Dec26", "55 Cnc e", "2026-12-04"),
                 ("Exoplanet", "TOI-3462", "5Dec26", "TOI-3462.01", "2026-12-05"),
                 ("Exoplanet", "HD 189733", "6Dec26", "HD 189733 (b)", "2026-12-06")]
        for work, folder, night_dir, name, night in cases:
            with self.subTest(folder=folder, night=night_dir):
                lights = os.path.join(lib, work, folder, night_dir, "Lights")
                os.makedirs(lights)
                self.assertEqual(actuals.lights_for(Block(name=name), night), (lights, "library"))

    def test_prefill_skips_mobs_underscore_151(self):
        """kit 1.0.5 (Fable S151-4): 4Dec26_MOBS is someone else's frames, so the user's own night wins."""
        lib = self._library()
        for night_dir in ("4Dec26_MOBS", "4Dec26_my_long_name"):
            os.makedirs(os.path.join(lib, "Variables", "U Peg", night_dir, "Lights"))
        mine = os.path.join(lib, "Variables", "U Peg", "4Dec26_my_long_name", "Lights")
        self.assertEqual(actuals.lights_for(Block(name="U Peg"), "2026-12-04"), (mine, "library"))

    def test_read_by_name_55cnc_151(self):
        """Target 55 Cnc e, frames' OBJECT 55 Cnc (no position in the headers): matched by name."""
        d = self.tmp
        for k in range(3):
            fits(os.path.join(d, f"Light_55 Cnc_{k:03d}.fit"), IMAGETYP="Light", OBJECT="55 Cnc", EXPTIME=5.0,
                 DATE_OBS=f"2026-12-05T04:0{k}:00")
        res = actuals.read_actuals(d, ["55 Cnc e"])
        self.assertEqual((res["frames"], res["skipped"]), (3, 0))


@unittest.skipUnless(HAVE_TK, "needs a display: run under xvfb-run")
class Window(Base):
    def build(self, start, n=2):
        page = self.app.pages[2]
        self.app.show_page(2)
        page.build(start, n)
        self.pump()
        return page

    def test_mark_record_clear(self):
        self.golden_home()
        app = self.open()
        page = self.build(date(2026, 10, 20))
        tab = page.tabs[0]
        tab.shown()
        tab.select_block(0)
        b = page.night(0).blocks_obj()[0]
        app.auto_answers = [None]                                  # Cancel: no mark
        tab.set_status("done")
        self.assertEqual(page.night(0).blocks_obj()[0].status, "planned")
        a, e = b.start + 5 / 1440, b.end - 5 / 1440
        app.auto_answers = [{"actual_start": a, "actual_end": e, "actual_exposure_s": 30.0, "actual_frames": 80,
                             "actual_source": "form", "note": "dew at the end"}]
        tab.set_status("partial")
        nb = page.night(0).blocks_obj()[0]
        self.assertEqual((nb.status, nb.actual_frames, nb.actual_source, nb.note),
                         ("partial", 80, "form", "dew at the end"))
        self.assertIn("✔", tab.act_var.get())
        self.assertIn("Your note: dew at the end", tab.detail_var.get())
        self.assertIn("Recorded:", tab.detail_var.get())
        self.assertEqual(str(tab.mark_btn.instate(["disabled"])), "False")
        import settings
        with open(settings.schedule_path(), encoding="utf-8") as fh:
            saved = json.load(fh)
        self.assertEqual(saved["nights"][0]["blocks"][0]["note"], "dew at the end")
        tab.set_status("planned")                                  # the blank entry: mark and record go
        nb = page.night(0).blocks_obj()[0]
        self.assertEqual((nb.status, nb.actual_frames, nb.note), ("planned", None, ""))
        self.assertIn("recorded times and note went with it", tab.act_var.get())
        self.assertTrue(tab.mark_btn.instate(["disabled"]))

    def test_mark_window_itself(self):
        self.golden_home()
        app = self.open()
        page = self.build(date(2026, 10, 20))
        night = page.night(0)
        b = night.blocks_obj()[0]
        w = self.sa.MarkWindow(app, night, b, "done", modal=False)
        self.assertEqual(w.values()["actual_start"], None)          # Save as it is = as planned, nothing recorded
        w.got_frames({"folder": self.tmp, "frames": 40, "start": b.start + 0.001, "end": b.end - 0.001,
                      "exposure_s": 30.0, "skipped": 3})
        got = w.values()
        self.assertEqual((got["actual_frames"], got["actual_source"], got["lights"]), (40, "frames", self.tmp))
        self.assertAlmostEqual(got["actual_start"], b.start + 0.001, places=9)   # the frames' second, not the minute
        self.assertEqual(app.settings["last_lights"], self.tmp)
        self.assertIn("3 other frames skipped", w.read_var.get())
        w.vars["frames"].set("39")                                  # typed over: a typed record
        self.assertEqual(w.values()["actual_source"], "form")
        for bad in ("12.7", "inf", "1e400", "-3"):
            w.vars["frames"].set(bad)
            self.assertIsNone(w.values(), bad)
            self.assertTrue(w.msg_var.get().startswith("✖ Exposure is a number"), bad)
        for k, v in w.planned.items():                              # typed back to the plan: as planned
            w.vars[k].set(v)
        self.assertEqual(w.values()["actual_source"], "")
        w.vars["end"].set("bad")
        self.assertIsNone(w.values())
        self.assertTrue(w.msg_var.get().startswith("✖"))
        w.close()
        # re-opened on a saved frames mark: Save unchanged keeps the frames' record (to the second) and its folder
        fb = Block.from_dict(dict(b.to_dict(), status="done", actual_start=b.start + 0.0011,
                                  actual_end=b.end - 0.0011, actual_exposure_s=30.0, actual_frames=40,
                                  actual_source="frames", actual_lights=self.tmp))
        r = self.sa.MarkWindow(app, night, fb, "done", modal=False)
        self.assertEqual(r.folder_var.get(), self.tmp)
        got = r.values()
        self.assertEqual((got["actual_source"], got["lights"], got["actual_start"]),
                         ("frames", self.tmp, b.start + 0.0011))
        r.close()
        z = self.sa.MarkWindow(app, night, b, "done", modal=False)      # a lone frame with no EXPTIME: no length
        z.got_frames({"folder": self.tmp, "frames": 1, "start": b.start, "end": b.start, "exposure_s": None})
        self.assertIsNone(z.values())
        self.assertTrue(z.msg_var.get().startswith("✖ The end must come after the start"))
        z.close()
        c = self.sa.MarkWindow(app, night, b, "clouded", modal=False)
        c.note_var.set("  thick   cloud ")
        self.assertEqual(c.values()["note"], "thick cloud")
        self.assertIsNone(c.values()["actual_start"])
        c.close()

    def test_read_frames_button_for_real(self):
        """Fable review 1.5.0 (blocker): Read frames through the app's job runner, the dialog's busy bar, the
        night filter; then the window closed while a read runs."""
        self.golden_home()
        app = self.open()
        page = self.build(date(2026, 10, 20))
        night = page.night(0)
        b = night.blocks_obj()[0]
        folder = os.path.join(self.tmp, "lights")
        os.makedirs(folder)
        for k in range(3):
            t = sky.to_utc(b.start + k * 60 / 86400)
            fits(os.path.join(folder, f"L{k}.fit"), IMAGETYP="Light", OBJECT=b.name, EXPTIME=30.0,
                 DATE_OBS=t.strftime("%Y-%m-%dT%H:%M:%S"))
        fits(os.path.join(folder, "old.fit"), IMAGETYP="Light", OBJECT=b.name, EXPTIME=30.0,
             DATE_OBS=sky.to_utc(b.start - 3).strftime("%Y-%m-%dT%H:%M:%S"))
        w = self.sa.MarkWindow(app, night, b, "done", self.app.targets_by_id().get(b.target_id), modal=False)
        w.folder_var.set(folder)
        w.read_frames()
        self.assertTrue(app.jobs.wait(60))
        self.assertTrue(w.read_btn.instate(["!disabled"]))
        self.assertIn("✔ 3 frames of", w.read_var.get())
        self.assertIn("1 frame of other nights skipped", w.read_var.get())
        self.assertEqual(w.values()["actual_frames"], 3)
        w.read_frames()
        w.close()                                                   # closed mid-read: nothing breaks
        self.assertTrue(app.jobs.wait(60))
        self.assertEqual(app.jobs.active, 0)

    def test_rereview_asks_about_every_unmarked_block(self):
        self.golden_home()
        app = self.open()
        tonight = app.tonight()
        page = self.build(tonight - timedelta(days=2), 3)
        n_past = sum(len(page.night(k).blocks) for k in (0, 1))
        self.assertGreater(n_past, 0)
        asked = []
        real = self.sa.ask_two

        def spy(app_, title, message, first, second):
            asked.append(message)
            return None
        self.sa.ask_two = spy
        try:
            page.rereview()
        finally:
            self.sa.ask_two = real
        self.assertTrue(asked and asked[0].startswith(f"{n_past} blocks on past nights were never marked"),
                        asked)
        self.assertEqual(app.schedule.nights[0]["date"], (tonight - timedelta(days=2)).isoformat())

    def test_history_page(self):
        self.golden_home()
        app = self.open()
        tonight = app.tonight()
        page = self.build(tonight - timedelta(days=1), 2)
        tab = page.tabs[0]
        tab.shown()
        tab.select_block(0)
        app.auto_answers = [{"note": "fine night"}]
        tab.set_status("done")
        app.show_history()
        hp = app.history_page
        self.assertTrue(app.on_history)
        self.assertEqual(app.title_var.get(), "History")
        self.assertEqual(len(hp.tree.get_children()), len(page.night(0).blocks))
        vals = hp.tree.item("0", "values")
        self.assertIn(vals[3], ("Done", "Not marked"))
        self.assertIn("Nights planned 1", hp.sum_var.get())
        path = hp.export_csv(os.path.join(self.tmp, "h.csv"))
        with open(path, encoding="utf-8") as fh:
            self.assertIn("fine night", fh.read())
        hp._sort_col("target")
        self.assertEqual(hp.column, "target")
        hp._sort_col("target")
        self.assertTrue(hp.reverse)
        hp.back()
        self.assertFalse(app.on_history)


if __name__ == "__main__":
    unittest.main()
