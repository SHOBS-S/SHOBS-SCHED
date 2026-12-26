"""SHOBS-SCHED 1.6.0: the fix list John started while planning the TOI-3711 nights (24 Dec 2026), items 1-9."""
from __future__ import annotations

import os
import sys
import unittest
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import nightplot  # noqa: E402
import planner  # noqa: E402
import settings  # noqa: E402
import sky  # noqa: E402
from models import Block, NightPlan, Optics, Site, Target, serious_caution  # noqa: E402

from tests.test_app import HAVE_TK, Base  # noqa: E402

TZ = "America/New_York"
MIN = 1 / 1440
SAT, MON, TUE = date(2026, 12, 26), date(2026, 12, 28), date(2026, 12, 29)


def site(**kw):
    kw = {"past_meridian_min": 5.0, "min_alt": 25.0, "max_airmass": 2.5, **kw}
    return Site(lat=35.3, lon=-81.9, tz=TZ, elevation_m=280, **kw)


OPT = Optics(aperture_mm=356, focal_mm=2900, pixel_um=3.76, camera="ASI2600MM", color_camera=False, e_per_adu=0.25,
             linear_limit_adu=45000)
OFF = {"moon_sep_mode": "off"}


def toi(**kw):
    return Target(id="toi", name="TOI-3711.01", kind="transit", mode="T", ra=77.6, dec=66.5, vmag=12.9,
                  exposure_s=60, exposure_mode="own", planet={"name": "TOI-3711.01", "period": 3.010635,
                                                              "t0": 2461395.60037, "t14": 2.19 / 24, "depth": 0.0071},
                  **kw)


def hd(**kw):
    kw = {"block_min": 180, "min_block_min": 150, **kw}
    return Target(id="hd", name="HD219134", kind="campaign", mode="V", ra=348.32, dec=57.17, vmag=5.57, exposure_s=1,
                  exposure_mode="own", **kw)


def build(d, targets, s=None, opts=None, **kw):
    return planner.build_night(d, s or site(), OPT, targets, {**OFF, **(opts or {})}, **kw)


def names(p):
    return [b.name for b in p.blocks_obj()]


def block(p, tid):
    return next(b for b in p.blocks_obj() if b.target_id == tid)


def why(p, tid):
    return next(d for d in p.didnt_fit if d["target_id"] == tid)


class PlanThisInstead(unittest.TestCase):
    """Items 1 and 2."""

    def test_setup_is_johns_case(self):
        p = build(SAT, [toi(), hd()])
        self.assertEqual(names(p), ["TOI-3711.01"])
        self.assertIn("no free stretch", why(p, "hd")["reason"])
        self.assertTrue(why(p, "hd")["pick"])

    def test_a_removed_target_stays_off(self):
        p = build(SAT, [toi(), hd()], removed=["toi"], prefer=["hd"])
        self.assertEqual(names(p), ["HD219134"])
        self.assertEqual((p.removed, p.picked), (["toi"], ["hd"]))
        self.assertEqual(p.didnt_fit, [], "it is the user's own choice, not something that didn't fit")

    def test_the_pick_beats_a_transit(self):
        p = build(SAT, [toi(), hd()], prefer=["hd"])
        self.assertIn("HD219134", names(p))
        self.assertTrue(any("you chose it for this night" in n for n in block(p, "hd").notes))
        d = why(p, "toi")
        self.assertIn("collides with HD219134", d["reason"])
        self.assertTrue(d["pick"], "and the transit can be picked back")
        back = build(SAT, [toi(), hd()], prefer=["toi", "hd"])
        self.assertEqual(names(back), ["TOI-3711.01"], "the newest pick wins")
        self.assertEqual(back.picked, ["toi"], "a pick that lost is forgotten")

    def test_a_pick_that_fits_beside_the_transit_keeps_it(self):
        short = hd(block_min=60, min_block_min=45)
        p = build(SAT, [toi(), short], prefer=["hd"])
        self.assertEqual(set(names(p)), {"TOI-3711.01", "HD219134"})

    def test_a_hopeless_pick_changes_nothing(self):
        south = Target(id="s", name="South", kind="campaign", ra=80, dec=-60, vmag=10)
        p = build(SAT, [toi(), hd(), south], prefer=["s"])
        self.assertEqual(names(p), ["TOI-3711.01"])
        self.assertEqual(p.picked, [])

    def test_no_button_when_only_your_own_blocks_are_in_the_way(self):
        p = build(SAT, [hd()])
        lo = Block(target_id="x", name="Mine", start=p.dusk, end=p.dawn, locked=True)
        q = build(SAT, [hd(), toi()], locked=[lo])
        for tid in ("hd", "toi"):
            self.assertIs(why(q, tid)["pick"], False, q.didnt_fit)
        self.assertIn("your own blocks leave it no room", why(q, "hd")["reason"])

    def test_choices_survive_a_build_and_a_rereview(self):
        t = [toi(), hd()]
        sch = planner.build_schedule(SAT, 2, site(), OPT, t, OFF)
        n = sch.nights_obj()[0]
        n.removed = ["toi"]
        sch.nights[0] = n.to_dict()
        for out in (planner.build_schedule(SAT, 2, site(), OPT, t, OFF, prior=sch),
                    planner.rereview(sch, SAT, site(), OPT, t, OFF)):
            self.assertEqual(names(out.nights_obj()[0]), ["HD219134"])
            self.assertEqual(out.nights[0]["removed"], ["toi"])
        n.removed, n.picked = [], ["hd"]
        sch.nights[0] = n.to_dict()
        out = planner.rereview(sch, SAT, site(), OPT, t, OFF)
        self.assertIn("HD219134", names(out.nights_obj()[0]))
        t[1].enabled = False                                    # an unticked pick is not planned
        out = planner.rereview(sch, SAT, site(), OPT, t, OFF)
        self.assertEqual(names(out.nights_obj()[0]), ["TOI-3711.01"])

    def test_removing_a_pick_forgets_the_choice(self):
        p = build(SAT, [toi(), hd()], prefer=["hd"])
        q = planner.without_block(p, block(p, "hd"), {}, OFF)
        self.assertEqual((q.picked, q.removed), ([], ["hd"]))
        d = why(q, "toi")
        self.assertTrue(d["reason"].startswith("no room before HD219134 left this night"), d)

    def test_only_what_the_block_was_in_the_way_of_changes(self):
        """Fable 8: another block still in the way keeps its reason."""
        p = build(SAT, [toi(), hd()])
        extra = Block(target_id="x", name="X", start=p.dawn - 20 * MIN, end=p.dawn - 5 * MIN)
        p.blocks.append(extra.to_dict())
        q = planner.without_block(p, extra, {}, OFF)
        big = max((z - a) * 1440 for a, z in q.free)
        self.assertGreater(big, 150, "there is a long gap after the transit")
        p.didnt_fit = [{"target_id": "hd", "name": "HD219134", "reason": "collides with TOI-3711.01", "pick": True,
                        "blocker": "toi", "windows": [(p.dusk, p.dawn)]}]
        q = planner.without_block(p, extra, {}, OFF)
        self.assertEqual(q.didnt_fit[0]["reason"], "collides with TOI-3711.01")

    def test_no_button_for_a_gap_when_the_target_is_down(self):
        """Fable R2-1: room opened after HD219134 has set (or beside another block you kept) is no room for it."""
        d0 = build(SAT, [hd()])
        mid = d0.dusk + 0.25
        early = Block(target_id="e", name="Early", start=d0.dusk, end=mid, locked=True)
        late = Block(target_id="l", name="Late", start=mid + 5 * MIN, end=d0.dawn, locked=True)
        p = build(SAT, [hd()], locked=[early, late])
        q = planner.without_block(p, block(p, "l"), {}, OFF)
        self.assertIs(why(q, "hd")["pick"], False)
        self.assertIn("your own blocks", why(q, "hd")["reason"])
        q = planner.without_block(p, block(p, "e"), {}, OFF)
        self.assertIs(why(q, "hd")["pick"], True)

    def test_a_gap_that_just_fits_gets_the_button(self):
        """Fable R3-1: the gap must hold the target with the slew beside a block, no more and no less."""
        t = Target(id="c", name="C", kind="campaign", ra=77.6, dec=66, vmag=11, block_min=60, min_block_min=60)
        dusk = build(TUE, [t]).dusk
        for room, fits in ((67, True), (64, False)):          # two slews of 3 min + 60
            a = Block(target_id="a", name="A", start=dusk, end=dusk + 0.1, locked=True)
            mid = Block(target_id="m", name="M", start=a.end + 1 * MIN, end=a.end + (room - 1) * MIN, locked=True)
            z = Block(target_id="z", name="Z", start=a.end + room * MIN, end=dusk + 0.46, locked=True)
            p = build(TUE, [t], locked=[a, mid, z])
            q = planner.without_block(p, block(p, "m"), {}, OFF)
            self.assertIs(why(q, "c")["pick"], fits, room)
            again = build(TUE, [t], locked=[a, z])
            self.assertEqual("C" in names(again), fits, "and the rebuild agrees")

    def test_a_transit_between_two_kept_blocks(self):
        t = toi()
        b = block(build(SAT, [t]), "toi")
        one = Block(target_id="e", name="Early", start=b.start, end=b.tc, locked=True)
        two = Block(target_id="l", name="Late", start=b.tc + 5 * MIN, end=b.end, locked=True)
        p = build(SAT, [t], locked=[one, two])
        q = planner.without_block(p, block(p, "e"), {}, OFF)
        self.assertIs(why(q, "toi")["pick"], False, why(q, "toi"))
        q = planner.without_block(q, block(q, "l"), {}, OFF)
        self.assertIs(why(q, "toi")["pick"], True, why(q, "toi"))

    def test_old_schedules_load(self):
        n = NightPlan.from_dict({"date": "2026-12-26", "blocks": [{"target_id": "a", "name": "A"}]})
        self.assertEqual((n.removed, n.picked), ([], []))
        self.assertIsNone(n.blocks_obj()[0].flip_time)


class LongestStretch(unittest.TestCase):
    """Item 4: 37 min in Didn't fit against 51 min in Free time: 5 min focus at dusk, 3 min slew, 5 min refocus after a
    defocused block. The reason says the number is what is left after them."""

    def test_the_reason_says_after_slewing(self):
        p = build(SAT, [toi(), hd()])
        dusk = p.dusk
        mine = Block(target_id="x", name="Mine", start=dusk + 51 * MIN, end=p.dawn, locked=True)
        q = build(SAT, [hd(min_block_min=45, block_min=60, notes="defocus")], locked=[mine])
        self.assertIn("longest 37 min, after slewing and focusing", why(q, "hd")["reason"])
        self.assertAlmostEqual((q.free[0][1] - q.free[0][0]) * 1440, 51, delta=0.1)


class ControlNight(unittest.TestCase):
    """Item 5 (planner side)."""

    def control(self, t, **kw):
        tue = build(TUE, [toi()])
        b = block(tue, "toi")
        c = Block(target_id="toi", name="TOI-3711.01 control", kind="transit", mode="T", start=b.start - 1,
                  end=b.end - 1, locked=True, set_by_user=True, control_for=TUE.isoformat(), control_exposure_s=45.0)
        return build(MON, [t], locked=[c], **kw), b

    def test_kept_with_its_exposure_and_no_verdict(self):
        t = toi()
        t.exposure_mode, t.exposure_s = "safe", None
        p, src = self.control(t)
        b = block(p, "toi")
        self.assertEqual(b.name, "TOI-3711.01 control")
        self.assertAlmostEqual(b.start, src.start - 1)
        self.assertEqual(b.exposure_s, 45.0)
        self.assertFalse(b.exposure_is_estimate)
        self.assertEqual((b.verdict, b.snr, b.t1), ("", None, None))
        self.assertTrue(b.notes[0].startswith("Control night: no transit; the hours and exposure planned for"), b.notes)
        self.assertFalse(any("Detectable" in n or "Marginal" in n or "Out of reach" in n for n in b.notes), b.notes)
        self.assertFalse(any("transit falls" in c for c in b.cautions))
        self.assertEqual(p.didnt_fit, [])

    def test_a_transit_in_it_is_said(self):
        t = toi()
        t.planet = dict(t.planet, t0=t.planet["t0"] - 1.0)          # a new ephemeris puts the dip on Monday
        p, _src = self.control(t)
        self.assertTrue(any(c.startswith("⚠ A transit falls in this control block") for c in block(p, "toi").cautions))

    def test_exported_under_the_stars_name(self):
        import export
        p, _src = self.control(toi())
        rows, _skipped = export.asiair_targets([p], {"toi": toi()})
        self.assertEqual([r["name"] for r in rows], ["TOI-3711.01"])


class NightsRule(unittest.TestCase):
    """Item 6."""

    def test_only_on_its_nights(self):
        t = hd(rules=[{"kind": "nights", "value": "2026-12-28,2026-12-30"}])
        self.assertEqual(t.only_nights(), ["2026-12-28", "2026-12-30"])
        sch = planner.build_schedule(SAT, 5, site(), OPT, [t], OFF)
        self.assertEqual([bool(n["blocks"]) for n in sch.nights], [False, False, True, False, True])
        self.assertTrue(all(not n["didnt_fit"] for n in sch.nights), "a night it is not for is no failure")

    def test_next_chance_is_one_of_its_nights(self):
        t = toi(rules=[{"kind": "nights", "value": "2026-12-26,2027-01-01"}])
        self.assertEqual(planner._next_chance(t, SAT, site(), {}), date(2027, 1, 1))
        f = hd(rules=[{"kind": "nights", "value": "2026-12-30"}])
        self.assertEqual(planner._next_chance(f, SAT, site(), {}), date(2026, 12, 30))

    def test_no_rule_is_any_night(self):
        self.assertTrue(hd().for_night("2026-12-26"))


class LateFlip(unittest.TestCase):
    """Item 7: Tuesday's meridian is near 23:05, 4 min before egress; a flip 20 min later clears the transit."""

    def test_flip_after_egress(self):
        at = build(TUE, [toi()], site(past_meridian_min=20))
        b = block(at, "toi")
        self.assertTrue(b.flip_in_block)
        self.assertAlmostEqual(b.flip_time, b.meridian)
        self.assertTrue(any("flip during the transit" in c for c in b.cautions), b.cautions)
        late = block(build(TUE, [toi()], site(past_meridian_min=20, flip_delay_min=20)), "toi")
        self.assertAlmostEqual((late.flip_time - late.meridian) * 1440, 20, places=3)
        self.assertGreater(late.flip_time, late.t4)
        self.assertFalse(any("flip during the transit" in c for c in late.cautions), late.cautions)
        self.assertTrue(any("20 min after its meridian" in n for n in late.notes), late.notes)
        self.assertGreater(late.frames_in_transit, b.frames_in_transit)

    def test_flip_in_the_baseline_leaves_enough_after_it(self):
        """Fable 6: the meridian before ingress: what counts as baseline starts after the (late) flip."""
        t = toi()
        mer = sky.target_meridian(t.ra, t.dec, site(), block(build(TUE, [t]), "toi").tc)
        for late, start_before, warned in ((0, True, False), (20, None, True)):
            t = toi()
            ingress = mer + 40 * MIN                     # over 30 min after the meridian; the baseline needs 20 + 4 settle
            t.planet = dict(t.planet, t0=ingress + 2.19 / 48 - 0.0005)
            b = block(build(TUE, [t], site(past_meridian_min=20, flip_delay_min=late)), "toi")
            self.assertTrue(b.flip_in_block)
            self.assertAlmostEqual((b.flip_time - b.meridian) * 1440, late, places=3)
            near = [c for c in b.cautions if "before the event" in c]
            self.assertEqual(bool(near), warned, b.cautions)
            if start_before:
                self.assertAlmostEqual((b.meridian - b.start) * 1440, 12, delta=1.1)

    def test_flip_start_after_a_neighbor_counts_the_late_flip(self):
        """_flip_start: 12 min before the meridian only when a full baseline is left after the flip."""
        out = {}
        for late in (0, 20):
            s = site(past_meridian_min=20, flip_delay_min=late)
            n = planner._Night(TUE, s, OPT, [toi()], OFF, [], None, [], ())
            n.build()
            p = n.placed[0]
            m = n.meridian_near(p.tg, p.start)
            p.c_lo = m + 40 * MIN
            out[late] = (n._flip_start(p, m + 2 * MIN, n.base_lo) - m) * 1440
        self.assertAlmostEqual(out[0], -12, places=3)
        self.assertAlmostEqual(out[20], 2, places=3)      # 40 - 20 - 4 < 20: no place obeys the rule, left as it was

    def test_no_caution_when_there_is_no_flip(self):
        """A baseline that ends inside the tracking margin does not flip: nothing to warn about."""
        t = toi()
        mer = sky.target_meridian(t.ra, t.dec, site(), block(build(TUE, [t]), "toi").tc)
        t.planet = dict(t.planet, t0=mer + (10 + 2.19 * 30) * MIN)
        b = block(build(TUE, [t], site(past_meridian_min=170)), "toi")
        self.assertGreater(b.t1, b.meridian)
        self.assertLess(b.start, b.meridian)
        self.assertFalse(b.flip_in_block or [c for c in b.cautions if "Meridian flip" in c], b.cautions)

    def test_a_campaign_starts_nearer_its_meridian(self):
        """Fable 7: the frames before a late flip carry no weight, so few of them."""
        c = Target(id="c", name="C", kind="campaign", ra=77.6, dec=66, vmag=11, block_min=300, min_block_min=290)
        got = {}
        for late in (0, 20):
            b = block(build(TUE, [c], site(past_meridian_min=20, flip_delay_min=late, min_alt=20)), "c")
            got[late] = (b.meridian - b.start) * 1440
        self.assertAlmostEqual(got[0], 12, delta=1.1)
        self.assertAlmostEqual(got[20], 5, delta=1.1)

    def test_never_past_what_the_mount_tracks(self):
        self.assertEqual(site(past_meridian_min=5, flip_delay_min=20).flip_delay(), 5)
        self.assertEqual(site().flip_delay(), 0)

    def test_no_flip_when_it_can_track_through(self):
        b = block(build(TUE, [toi()], site(past_meridian_min=70, flip_delay_min=20)), "toi")
        self.assertFalse(b.flip_in_block)
        self.assertIsNone(b.flip_time)

    def test_drawn_when_it_happens(self):
        s = site(past_meridian_min=20, flip_delay_min=20)
        p = build(TUE, [toi()], s)
        b = block(p, "toi")
        from matplotlib.figure import Figure
        fig = Figure(figsize=(12, 7))
        plot = nightplot.NightPlot(p, s, {"toi": toi()}, None, dict(settings.DEFAULT_OPTIONS), figure=fig).draw()
        self.assertIn(f"flip {sky.hhmm(b.flip_time, TZ)}", [x[0].get_text() for x in plot.mer_texts])


class Dew(unittest.TestCase):
    """Item 8."""

    def wx(self, h, m):
        d = SAT if h >= 12 else SAT + timedelta(days=1)
        return {"hours": [], "dew_onset": sky.local_jd(d, h, m, TZ)}

    def test_early_dew_warns_instead_of_dropping(self):
        p = build(SAT, [hd()], weather=self.wx(18, 55))
        self.assertEqual(names(p), ["HD219134"], p.didnt_fit)
        dew = [c for c in block(p, "hd").cautions if "Dew expected from 18:55" in c]
        self.assertTrue(dew and serious_caution(dew[0]), block(p, "hd").cautions)

    def test_late_dew_still_ends_the_run(self):
        long = hd(block_min=300, min_block_min=60)
        w = self.wx(21, 30)
        b = block(build(SAT, [long], weather=w), "hd")
        self.assertLessEqual(b.end, w["dew_onset"] + 1e-6)
        self.assertTrue(any("the block ends there" in c for c in b.cautions))

    def test_room_only_after_the_dew(self):
        free = build(SAT, [hd()])
        w = self.wx(20, 0)
        first = Block(target_id="x", name="Mine", start=free.dusk, end=w["dew_onset"], locked=True)
        p = build(SAT, [hd(block_min=60, min_block_min=45)], locked=[first], weather=w)
        self.assertIn("HD219134", names(p), p.didnt_fit)

    def test_heaters_on_is_a_plain_note(self):
        p = build(SAT, [hd()], opts={"dew_sensitive_end": False}, weather=self.wx(18, 55))
        b = block(p, "hd")
        self.assertFalse(any("Dew" in c for c in b.cautions), b.cautions)
        self.assertIn("Dew expected from 18:55: heaters on", b.notes)


@unittest.skipUnless(HAVE_TK, "needs Tk")
class InTheApp(Base):
    """The same, clicked (the real planner)."""

    def build(self, start, n):
        page = self.app.pages[2]
        self.app.show_page(2)
        page.build(start, n)
        self.pump()
        return page

    def start(self, targets, d=SAT, n=1):
        s = settings.default_settings()
        s["site"].update(site().to_dict())
        s["optics"].update(OPT.to_dict())
        s["options"].update(OFF)
        settings.save_settings(s)
        settings.save_targets(targets)
        self.sa._MODULES["planner"] = planner
        app = self.open()
        app.tonight = lambda: SAT
        page = self.build(d, n)
        return app, page

    def pick_row(self, tab, tid):
        tab.shown()
        tab.select_block(next(i for i, b in tab.blocks() if b.target_id == tid))

    def buttons(self, tab):
        out = {}
        for row in tab.nofit_box.winfo_children():
            for w in row.winfo_children():
                if "button" in str(w.winfo_class()).lower():
                    out[(row.winfo_children()[0].cget("text")).split(":")[0]] = w
        return out

    def test_johns_steps(self):
        """Remove TOI-3711, then Plan this instead for HD219134: TOI-3711 came back and HD219134 still didn't fit."""
        app, page = self.start([toi(), hd()])
        tab = page.tabs[0]
        self.pick_row(tab, "toi")
        tab.remove_selected()
        self.assertIn("It stays off when you rebuild", tab.act_var.get())
        self.assertGreater((page.night(0).free[0][1] - page.night(0).free[0][0]) * 1440, 600, "Free time follows")
        b = self.buttons(tab)
        self.assertEqual(b["HD219134"].cget("text"), "Plan this instead")
        n = page.night(0)
        self.assertEqual(n.didnt_fit[0]["reason"], "no room before TOI-3711.01 left this night; next chance Sun 27 Dec")
        self.assertEqual((n.flats, n.darks), ([], []), "nothing is planned, so nothing to shoot")
        b["HD219134"].invoke()
        self.pump()
        self.assertEqual(names(page.night(0)), ["HD219134"])
        self.assertTrue(tab.act_var.get().startswith("✔ Rebuilt with HD219134 first."), tab.act_var.get())
        self.assertEqual(self.buttons(tab)["TOI-3711.01"].cget("text"), "Put it back")
        page.rereview()
        self.pump()
        self.assertEqual(names(page.night(0)), ["HD219134"])
        tab = page.tabs[0]
        tab.put_back("toi", "TOI-3711.01")
        self.pump()
        self.assertEqual(page.night(0).removed, [])
        self.assertIn("HD219134", names(page.night(0)), "the earlier pick still holds")
        tab.plan_instead("toi", "TOI-3711.01")
        self.pump()
        self.assertEqual(names(page.night(0)), ["TOI-3711.01"])
        self.assertIn("No longer planned that night: HD219134.", tab.act_var.get())

    def test_removing_your_own_block_opens_the_room(self):
        """Fable 4: a locked block's removal left "your own blocks leave it no room" and no button."""
        app, page = self.start([toi(), hd()])
        tab = page.tabs[0]
        self.pick_row(tab, "toi")
        tab.lock_selected()
        page.rereview()
        self.pump()
        tab = page.tabs[0]
        self.assertIs(why(page.night(0), "hd")["pick"], False)
        self.pick_row(tab, "toi")
        tab.remove_selected()
        d = why(page.night(0), "hd")
        self.assertTrue(d["pick"])
        self.assertTrue(d["reason"].startswith("no room before TOI-3711.01 left this night; next chance"), d)
        self.buttons(tab)["HD219134"].invoke()
        self.pump()
        self.assertEqual(names(page.night(0)), ["HD219134"])

    def test_control_gray_when_no_night_suits(self):
        app, page = self.start([toi()], d=TUE, n=2)
        tab = page.tabs[0]
        self.pick_row(tab, "toi")
        self.assertEqual(tab._why_control(), "")
        n = page.night(1)
        n.blocks = [Block(target_id="m", name="Mine", start=n.dusk, end=n.dawn, locked=True).to_dict()]
        app.schedule.nights[1] = n.to_dict()
        self.assertEqual(tab._why_control(), tab.NO_CONTROL)

    def test_control_keeps_its_length_when_the_clocks_change(self):
        app, page = self.start([toi()], d=SAT, n=1)
        tab = page.tabs[0]
        for iso, src_iso in (("2026-10-31", "2026-10-29"), ("2027-03-13", "2027-03-11")):
            d = date.fromisoformat(src_iso)
            page.night_ = None
            n = page.night(0)
            n.date = src_iso
            app.schedule.nights[0] = n.to_dict()
            b = Block(target_id="toi", start=sky.local_jd(d, 23, 0, TZ),
                      end=sky.local_jd(d + timedelta(days=1), 3, 30, TZ))
            s, e = tab.same_clock(b, iso)
            self.assertEqual(sky.hhmm(s, TZ), "23:00")
            self.assertAlmostEqual((e - s) * 1440, 270, places=3)

    def test_moved_block_does_not_come_back(self):
        app, page = self.start([hd()], n=2)
        page.tabs[1].shown()
        page.tabs[0].shown()
        i = next(i for i, b in page.tabs[0].blocks() if b.target_id == "hd")
        page.tabs[0].move_block(i, 1)
        self.pump()
        self.assertEqual(names(page.night(0)), [])
        page.rereview()
        self.pump()
        self.assertEqual(names(page.night(0)), [])
        self.assertEqual(names(page.night(1)), ["HD219134"])

    def test_control_night(self):
        app, page = self.start([toi(), hd()], n=4)
        page.nb.select(3)
        tab = page.tabs[3]
        self.pick_row(tab, "toi")
        self.assertEqual(tab._why_control(), "")
        src = block(page.night(3), "toi")
        labels = [lab for _k, lab in tab.control_nights(src)]
        self.assertEqual(len(labels), 2, labels)                # Sun 27 and Mon 28: Sat 26 has a transit
        app.auto_answers[:] = [labels[-1]]
        tab.control_selected()
        self.pump()
        self.assertIn("Control night for TOI-3711.01 added on", tab.act_var.get())
        c = block(page.night(2), "toi")
        self.assertEqual((sky.hhmm(c.start, TZ), sky.hhmm(c.end, TZ)), (sky.hhmm(src.start, TZ), sky.hhmm(src.end, TZ)))
        self.assertEqual(c.exposure_s, src.exposure_s)
        page.rereview()
        self.pump()
        self.assertEqual(block(page.night(2), "toi").name, "TOI-3711.01 control")
        tab = page.tabs[2]
        page.nb.select(2)
        self.pick_row(tab, "toi")
        self.assertIn("already", tab._why_control())
        for gate in (tab._why_lock, tab._why_move, tab._why_times):
            self.assertIn("keeps the transit night's hours", gate())
        ci = next(i for i, b in tab.blocks() if b.target_id == "toi")
        self.assertFalse(tab.move_block(ci, 0))
        self.assertFalse(tab.set_times(ci, "01:00", "03:00"))
        self.assertAlmostEqual(block(page.night(2), "toi").start, c.start)
        tab.remove_selected()
        self.assertEqual(page.night(2).removed, [], "the star itself is not taken off")

    def test_only_on_nights_in_edit(self):
        app, page = self.start([hd()])
        saved = []
        dlg = self.sa.EditTargetDialog(app, app.targets[0], on_save=saved.append, modal=False)
        self.assertEqual(dlg.nights_var.get(), "any night")
        app.auto_answers[:] = [["2026-12-30", "2026-12-28"]]
        dlg.choose_nights()
        self.assertIn("28", dlg.nights_var.get())
        self.assertTrue(dlg.save(), dlg.msg_var.get())
        self.assertEqual(saved[0].only_nights(), ["2026-12-28", "2026-12-30"])
        self.assertIn("only on", self.sa.rules_summary(saved[0]))

    def test_typed_transit_opens_its_ephemeris(self):
        app, _page = self.start([hd()])
        tp = app.pages[1]
        opened = []
        real = self.sa.EditTargetDialog

        def spy(*a, **k):
            opened.append(real(*a, **k))
            return opened[-1]
        self.sa.EditTargetDialog = spy
        try:
            tp.add_star("TIC 1", {"ra": 77.6, "dec": 66.5, "vmag": 12.9}, "?", [],
                        pick="Transit target (you type its ephemeris)")
            app.update()
        finally:
            self.sa.EditTargetDialog = real
        self.assertEqual(len(opened), 1)
        dlg = opened[0]
        w = dlg.widgets["period"]
        top = w.winfo_rooty() - dlg.sb.canvas.winfo_rooty()
        self.assertTrue(0 <= top < dlg.sb.canvas.winfo_height(), (top, dlg.sb.canvas.winfo_height()))
        self.assertIn("Type the period, Tc and duration", dlg.msg_var.get())
        self.assertIn("has no ephemeris yet", tp.msg_var.get())
        for k, v in (("period", "3.010635"), ("t0", "2461395.60037"), ("t14", "2.19")):
            dlg.vars[k].set(v)
        self.assertTrue(dlg.save(), dlg.msg_var.get())
        self.assertTrue(next(t for t in app.targets if t.name == "TIC 1").planet_obj().ok())

    def test_setup_late_flip(self):
        app, _page = self.start([hd()])
        app.show_page(0)
        st = app.pages[0]
        st.vars["site.flip_delay_min"].set("20")
        _s, _o, _p, errors = st.collect()
        self.assertTrue(any("cannot be more than Tracks past the meridian" in e for e in errors), errors)
        st.vars["site.past_meridian_min"].set("30")
        st.save()
        self.assertEqual(app.site.flip_delay(), 20)
        self.assertEqual(settings.load_settings()["site"]["flip_delay_min"], 20)


if __name__ == "__main__":
    unittest.main()
