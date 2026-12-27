"""SHOBS-SCHED 1.7.0: the full NINA sequence (GitHub #1), frame counts, field centers, NINA's position angle."""
from __future__ import annotations

import json
import os
import sys
import unittest
from datetime import date, datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import export  # noqa: E402
import nina_sequence as ns  # noqa: E402
import planner  # noqa: E402
import settings  # noqa: E402
import sky  # noqa: E402
from models import Block, NightPlan, Optics, Site, Target  # noqa: E402

from tests.test_app import HAVE_TK, Base  # noqa: E402

TZ = "America/New_York"
MIN = 1 / 1440
MON = date(2026, 12, 28)
FIXTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "nina_template.json")
OPT = Optics(aperture_mm=356, focal_mm=2900, pixel_um=3.76, camera="ASI2600MM", color_camera=False, e_per_adu=0.25,
             linear_limit_adu=45000, gain=100, camera_angle_deg=30, frame_overhead_s=2)
NINA = {"moon_sep_mode": "off", "nina_cool_c": -10.0, "nina_offset": 50, "nina_min_alt": 30.0,
        "nina_defocus_steps": 125}


def site(**kw):
    return Site(lat=35.3, lon=-81.9, tz=TZ, elevation_m=280, **{"min_alt": 15.0, "max_airmass": 4.0, **kw})


def at(hh, mm, d=MON):
    """A clock time of the night of d (hours before noon = the next morning)."""
    return sky.local_jd(d + timedelta(days=1) if hh < 12 else d, hh, mm, TZ)


HD = Target(id="hd", name="HD219134", kind="campaign", ra=348.32, dec=57.17, vmag=5.57, exposure_s=0.15,
            exposure_mode="own", cycle_s=32, frame_count=200, notes="defocus", center_ra=348.2208, center_dec=57.1036)
TOI = Target(id="toi", name="TOI-3711", kind="campaign", ra=77.6, dec=66.5, vmag=12.9, exposure_s=60,
             exposure_mode="own")


def blk(t, a, b, **kw):
    return Block(target_id=t.id, name=t.name, kind=t.kind, start=a, end=b, exposure_s=t.exposure_s, **kw)


def night(*blocks, d=MON):
    return NightPlan(date=d.isoformat(), blocks=[b.to_dict() for b in blocks])


def make(*blocks, targets=(HD, TOI), s=None, opts=None, optics=OPT):
    return ns.sequence(night(*blocks), {t.id: t for t in targets}, s or site(), optics, {**NINA, **(opts or {})})


def kind(o):
    return o["$type"].split(",")[0].split(".")[-1]


def dsos(root):
    return root["Items"]["$values"][1]["Items"]["$values"]


def kinds(c):
    return [kind(x) for x in c["Items"]["$values"]]


def find(c, k):
    return next(x for x in c["Items"]["$values"] if kind(x) == k)


def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


class FakeNina:
    """Runs a sequence as NINA 3.2's SequentialStrategy does (see nina_sequence.py's notes): conditions of every
    container around an instruction, skipped containers, clock times rolling over at sunrise, no exposure that would
    end after the time. log = [(clock time, instruction, target)]."""
    TOOK = {"Center": 120, "RunAutofocus": 200, "StartGuiding": 20}

    def __init__(self, root, now: datetime, s: Site, download=2.0):
        self.now, self.site, self.download, self.log = now, s, download, []
        self.index = {o["$id"]: o for o in walk(root) if "$id" in o}
        self.loops, self.shots, self.target = {}, {}, ""
        self.run(root)

    def when(self, o):
        t = self.now.replace(hour=o["Hours"], minute=o["Minutes"], second=o["Seconds"], microsecond=0)
        rise = 7.6
        a, b = self.now.hour + self.now.minute / 60, o["Hours"] + o["Minutes"] / 60
        return t - timedelta(days=1) if a < rise <= b else t + timedelta(days=1) if a >= rise > b else t

    def secs(self, i):
        if kind(i) == "WaitForTime":
            return max(0.0, (self.when(i) - self.now).total_seconds())
        return float(i.get("ExposureTime", i.get("Time", 0)) or 0)

    def ok(self, c, nxt):
        while c:
            if not c["Conditions"]["$values"] and self.loops.get(c["$id"], 0) >= 1:
                return False
            for k in c["Conditions"]["$values"]:
                if kind(k) == "LoopCondition" and self.loops.get(c["$id"], 0) >= k["Iterations"]:
                    return False
                if kind(k) == "TimeCondition" and self.now + timedelta(seconds=self.secs(nxt)) > self.when(k):
                    return False
                if kind(k) == "AltitudeCondition":
                    p = k["Data"]["Coordinates"]
                    ra = 15 * (p["RAHours"] + p["RAMinutes"] / 60 + p["RASeconds"] / 3600)
                    dec = p["DecDegrees"] + (-1 if p["NegativeDec"] else 1) * (p["DecMinutes"] / 60
                                                                              + p["DecSeconds"] / 3600)
                    jd = sky.jd_from_datetime(self.now)
                    a, z = (float(sky.target_alt(ra, dec, self.site, x)) for x in (jd, jd + MIN))
                    if not (z > a or a >= k["Data"]["Offset"]):
                        return False
            c = self.index[c["Parent"]["$ref"]] if c["Parent"] else None
        return True

    def run(self, c):
        its = c["Items"]["$values"]
        if kind(c) == "DeepSkyObjectContainer":
            self.target = c["Name"]
        while its and self.ok(c, its[0]):
            for i in its:
                if not self.ok(c, i):
                    break
                if "Items" in i:
                    self.run(i)
                    continue
                self.now += timedelta(seconds=self.secs(i)) if kind(i) == "WaitForTime" else timedelta()
                self.log.append((self.now, kind(i), self.target))
                if kind(i) != "WaitForTime":
                    self.now += timedelta(seconds=self.secs(i) + self.TOOK.get(kind(i), 0)
                                          + (self.download if kind(i) == "TakeExposure" else 0))
            self.loops[c["$id"]] = self.loops.get(c["$id"], 0) + 1

    def frames(self, name):
        return [t for t, k, n in self.log if k == "TakeExposure" and n == name]


def clock(jd):
    """The site's clock, to the second (a JD carries it to about 10 µs)."""
    return (sky.to_local(jd, TZ) + timedelta(milliseconds=500)).replace(microsecond=0)


class TestFormat(unittest.TestCase):
    def test_every_object_has_the_fields_nina_wrote(self):
        """Each kind of object NINA itself saved has exactly the same fields, in the same order, in ours."""
        with open(FIXTURE, encoding="utf-8") as fh:
            theirs = {o["$type"]: list(o) for o in walk(json.load(fh)) if "$type" in o}
        root, _p = make(blk(HD, at(18, 40), at(20, 32), count=200), blk(TOI, at(21, 0), at(23, 59), flip_in_block=True))
        ours = {o["$type"]: list(o) for o in walk(root) if "$type" in o}
        for t, keys in ours.items():
            if t in theirs:
                self.assertEqual(keys, theirs[t], t)
        self.assertEqual({t.split(",")[0].split(".")[-1] for t in set(ours) - set(theirs)},
                         {"WaitForTime", "TimeProvider", "SetTracking"}, "what the template does not hold (checked in NINA's source)")

    def test_ids_and_references(self):
        root, _p = make(blk(HD, at(18, 40), at(20, 32), count=200), blk(TOI, at(21, 0), at(23, 59), flip_in_block=True))
        ids = [int(o["$id"]) for o in walk(root) if "$id" in o]
        self.assertEqual(ids, list(range(1, len(ids) + 1)), "numbered in the order written")
        by = {o["$id"]: o for o in walk(root) if "$id" in o}
        for o in list(by.values()):
            for c in ("Items", "Conditions", "Triggers"):
                for x in (o.get(c) or {}).get("$values", []) if c in o else []:
                    self.assertEqual(x["Parent"], {"$ref": o["$id"]})
        text = ns.text(root)
        self.assertEqual(json.loads(text), root)
        self.assertNotIn("\n", text.replace("\r\n", ""))

    def test_coordinates_carry_and_south(self):
        c = ns._coords(ns._Ids(), 15 * (5 + 59 / 60 + 59.97 / 3600), -(5 + 23 / 60 + 27.96 / 3600))
        self.assertEqual((c["RAHours"], c["RAMinutes"], c["RASeconds"]), (6, 0, 0.0))
        self.assertEqual((c["NegativeDec"], c["DecDegrees"], c["DecMinutes"], c["DecSeconds"]), (True, -5, 23, 28.0))
        c = ns._coords(ns._Ids(), 359.99999, -0.5)
        self.assertEqual((c["RAHours"], c["RAMinutes"], c["RASeconds"]), (0, 0, 0.0))
        self.assertEqual((c["NegativeDec"], c["DecDegrees"], c["DecMinutes"]), (True, 0, 30))


class TestNight(unittest.TestCase):
    def test_john_s_two_targets(self):
        root, p = make(blk(HD, at(18, 40), at(20, 32), count=200), blk(TOI, at(20, 45), at(0, 15)))
        start, targets, end = root["Items"]["$values"]
        self.assertEqual(kinds(start), ["CoolCamera", "SetTracking", "WaitForTime", "UnparkScope"])
        self.assertEqual(start["Items"]["$values"][0]["Temperature"], -10.0)
        self.assertEqual(kinds(end), ["StopGuiding", "SetTracking", "ParkScope", "WarmCamera"])
        self.assertEqual(find(end, "ParkScope")["Attempts"], 3)
        hd, toi = dsos(root)
        self.assertEqual(kinds(hd), ["StopGuiding", "SetTracking", "WaitForTime", "SetTracking", "Center", "StartGuiding",
                                     "RunAutofocus", "MoveFocuserRelative", "WaitForTime", "SequentialContainer"])
        self.assertEqual([x["TrackingMode"] for x in hd["Items"]["$values"] if kind(x) == "SetTracking"], [5, 0])
        self.assertEqual(find(hd, "MoveFocuserRelative")["RelativePosition"], 125)
        self.assertEqual(hd["Target"]["PositionAngle"], 330.0)
        c = hd["Target"]["InputCoordinates"]
        self.assertEqual((c["RAHours"], c["RAMinutes"], c["RASeconds"]), (23, 12, 53.0), "the field center")
        loop = find(hd, "SequentialContainer")
        self.assertEqual(kinds(loop), ["TakeExposure", "WaitForTimeSpan"])
        shot = find(loop, "TakeExposure")
        self.assertEqual((shot["ExposureTime"], shot["Gain"], shot["Offset"]), (0.15, 100, 50))
        self.assertAlmostEqual(find(loop, "WaitForTimeSpan")["Time"], 32 - 0.15 - 2, delta=0.06)
        self.assertEqual([kind(x) for x in loop["Conditions"]["$values"]], ["AltitudeCondition", "LoopCondition"])
        self.assertEqual(loop["Conditions"]["$values"][1]["Iterations"], 200)
        self.assertNotIn("MoveFocuserRelative", kinds(toi))
        self.assertIn("RunAutofocus", kinds(toi), "a defocused run before it: always refocused")
        self.assertEqual(kinds(find(toi, "SequentialContainer")), ["TakeExposure"], "no wait without its own interval")
        self.assertNotIn("CenterAndRotate", json.dumps(root))

    def test_run_as_nina_would(self):
        s = site()
        root, _p = make(blk(HD, at(18, 40), at(20, 32), count=200), blk(TOI, at(20, 45), at(0, 15)))
        n = FakeNina(root, clock(at(15, 0)), s)
        hd, toi = n.frames("HD219134"), n.frames("TOI-3711")
        self.assertEqual(hd[0], clock(at(18, 40)), "the first frame lands on the planned start")
        self.assertEqual(len(hd), 200, "and the count ends it")
        self.assertLess(hd[-1], clock(at(20, 32)))
        self.assertEqual(toi[0], clock(at(20, 45)))
        self.assertLessEqual(toi[-1] + timedelta(seconds=60), clock(at(0, 15)), "no frame runs past the end")
        self.assertGreater(toi[-1], clock(at(0, 12)))
        un = next(t for t, k, _n in n.log if k == "UnparkScope")
        self.assertGreater(un, clock(at(18, 25)), "parked until its first target is near")
        self.assertEqual([k for _t, k, _n in n.log[-4:]], ["StopGuiding", "SetTracking", "ParkScope", "WarmCamera"])

    def test_restarted_at_midnight_goes_on_with_the_right_target(self):
        root, _p = make(blk(HD, at(18, 40), at(20, 32), count=200), blk(TOI, at(20, 45), at(2, 0)))
        n = FakeNina(root, clock(at(0, 10)), site())
        self.assertFalse(n.frames("HD219134"))
        self.assertNotIn(("Center", "HD219134"), [(k, x) for _t, k, x in n.log])
        self.assertTrue(n.frames("TOI-3711"))
        self.assertLessEqual(n.frames("TOI-3711")[-1], clock(at(2, 0)))

    def test_every_target_stands_on_its_own(self):
        """Fable 1: restarted in any block, the target is pointed at, and a defocused one focused then defocused."""
        b = Target.from_dict(dict(HD.to_dict(), id="hdb", name="HD-B", dec=59.0, center_ra=None, center_dec=None))
        for blocks, targets, now, name, need in (
                ((blk(TOI, at(20, 0), at(21, 0)), blk(TOI, at(21, 0), at(22, 0))), (TOI,), at(21, 10), "TOI-3711",
                 ["Center", "StartGuiding"]),
                ((blk(HD, at(19, 0), at(20, 0)), blk(b, at(20, 3), at(22, 0))), (HD, b), at(20, 1), "HD-B",
                 ["Center", "StartGuiding", "RunAutofocus", "MoveFocuserRelative"])):
            root, _p = make(*blocks, targets=targets)
            n = FakeNina(root, clock(now), site())
            did = [k for _t, k, x in n.log if x == name]
            self.assertEqual([k for k in did[:did.index("TakeExposure")] if k in need], need)

    def test_mount_rests_after_every_target(self):
        """Fable 2: a run that ends early (its count, or the plan's gap) is not tracked until the next one."""
        root, _p = make(blk(HD, at(18, 40), at(22, 0), count=20), blk(TOI, at(22, 20), at(23, 0)))
        n = FakeNina(root, clock(at(15, 0)), site())
        last = n.frames("HD219134")[-1]
        stop = next(t for t, k, x in n.log if k == "SetTracking" and x == "TOI-3711")
        self.assertLess((stop - last).total_seconds(), 60)
        self.assertGreater((n.frames("TOI-3711")[0] - stop).total_seconds(), 3 * 3600)

    def test_altitude_limit(self):
        s = site()
        rising = Target(id="r", name="Riser", kind="campaign", ra=170.0, dec=20.0, exposure_s=60, exposure_mode="own")
        root, p = make(blk(rising, at(22, 0), at(3, 0)), targets=(rising,), s=s)
        run = p["runs"][0]
        self.assertGreater(run["start"], at(22, 0))
        self.assertGreaterEqual(float(sky.target_alt(170.0, 20.0, s, run["start"])), 30.0)
        self.assertIn("when it reaches 30°", p["warn"][0])
        cross = run["start"]                                    # a cut of a few minutes is a plain note (Fable 6)
        _r, p = make(blk(rising, cross - 3 * MIN, at(3, 0)), targets=(rising,), s=s)
        self.assertEqual(p["warn"], [])
        self.assertIn("when it reaches 30°", p["notes"][0])
        n = FakeNina(root, clock(at(16, 0)), s)
        self.assertGreaterEqual(float(sky.target_alt(170.0, 20.0, s, sky.jd_from_datetime(n.frames("Riser")[0]))), 29.9)
        root, p = make(blk(HD, at(21, 0), at(2, 0)), s=s)
        self.assertIn("when it sinks to 30°", p["warn"][0])
        last = FakeNina(root, clock(at(16, 0)), s).frames("HD219134")[-1]
        self.assertAlmostEqual(float(sky.target_alt(HD.center_ra, HD.center_dec, s, sky.jd_from_datetime(last))), 30.0,
                               delta=0.3)
        root, p = make(blk(rising, at(18, 0), at(19, 0)), targets=(rising,), s=s)
        self.assertIsNone(root)
        self.assertIn("never above 30°", p["skipped"][0])

    def test_flip(self):
        s = site(past_meridian_min=70, flip_delay_min=20)
        root, p = make(blk(HD, at(18, 0), at(19, 0)), blk(TOI, at(19, 45), at(0, 15), flip_in_block=True), s=s)
        hd, toi = dsos(root)
        self.assertEqual(find(hd, "SequentialContainer")["Triggers"]["$values"], [])
        self.assertEqual([kind(x) for x in find(toi, "SequentialContainer")["Triggers"]["$values"]],
                         ["MeridianFlipTrigger"])
        self.assertEqual(toi["Triggers"]["$values"], [], "never judged while the mount is still at the last target")
        self.assertIn("Minutes after Meridian to 20", ns.flip_words(p, s))
        self.assertIn("at least 20", ns.flip_words(p, s))
        _r, p = make(blk(HD, at(18, 0), at(19, 0), flip_in_block=True), s=s)
        self.assertTrue(any("Auto Focus after Flip" in w for w in p["warn"]), "the flip's autofocus undoes a defocus")
        _r, p = make(blk(TOI, at(19, 45), at(0, 15), flip_in_block=True), s=site(mount="altaz"))
        self.assertFalse(p["runs"][0]["flip"])

    def test_back_to_back(self):
        a = Target(id="a", name="A", kind="variable", ra=60.0, dec=40.0, exposure_s=30, exposure_mode="own")
        blocks = (blk(a, at(20, 0), at(21, 0)), blk(TOI, at(21, 3), at(23, 0)))
        root, p = make(*blocks, targets=(a, TOI))
        self.assertNotIn("RunAutofocus", kinds(dsos(root)[1]))
        self.assertTrue(any("No autofocus before TOI-3711" in x for x in p["notes"]))
        self.assertEqual(p["warn"], [])
        self.assertEqual(FakeNina(root, clock(at(16, 0)), site()).frames("TOI-3711")[0], clock(at(21, 3)))
        _root, p = make(*blocks, targets=(a, TOI), opts={"focus_each_target": True})
        self.assertTrue(p["runs"][1]["autofocus"])
        self.assertTrue(any("first frame about 5 min after" in w for w in p["warn"]), p["warn"])

    def test_same_star_twice(self):
        root, p = make(blk(TOI, at(20, 0), at(21, 0)), blk(TOI, at(21, 0), at(22, 0)))
        self.assertEqual(kinds(dsos(root)[1]), ["StopGuiding", "SetTracking", "WaitForTime", "SetTracking", "Center", "StartGuiding",
                                                "WaitForTime", "SequentialContainer"])
        self.assertEqual(p["warn"], [])
        self.assertIn("then slew)", p["notes"][0])
        _r, p = make(blk(TOI, at(20, 0), at(21, 30)), blk(TOI, at(21, 0), at(22, 30)))
        n = planner._Night(MON, site(), OPT, [], NINA, (), None, [], ())
        self.assertAlmostEqual(n.gap(HD, HD) * 1440, 8, places=6)     # the same defocused star again: slew and focus
        self.assertEqual(n.gap(TOI, TOI), 0.0)
        self.assertIn("about 33 min after", p["warn"][0])       # overlapping: not a plain note (Fable N3)

    def test_plan_leaves_the_focus_before_a_defocused_run(self):
        """Fable N1: an ordinary night with a defocused target second needs no ⚠."""
        hd = Target.from_dict(dict(HD.to_dict(), ra=100.0, center_ra=None, center_dec=None, dec=50.0))
        a = Target(id="a", name="A", kind="campaign", ra=60.0, dec=45.0, exposure_s=30, exposure_mode="own")
        for end in (at(22, 38), at(22, 40), at(22, 43)):
            p = planner.build_night(MON, site(), OPT, [a, hd], NINA, locked=[blk(a, at(19, 0), end, locked=True)])
            bs = sorted(p.blocks_obj(), key=lambda b: b.start)
            self.assertEqual([b.name for b in bs], ["A", "HD219134"])
            self.assertGreaterEqual((bs[1].start - bs[0].end) * 1440, 8 - 0.01)
            _r, q = ns.sequence(p, {"a": a, "hd": hd}, site(), OPT, NINA)
            self.assertEqual(q["warn"], [])
        self.assertAlmostEqual((bs[1].start - bs[0].end) * 1440, 8, delta=0.1, msg="the last one is back to back")

    def test_no_time_left(self):
        root, p = make(blk(TOI, at(20, 0), at(23, 0)), blk(HD, at(21, 0), at(22, 0)))
        self.assertEqual([r["name"] for r in p["runs"]], ["TOI-3711"])
        self.assertIn("HD219134 (no time left after TOI-3711 ends at 23:00)", p["skipped"])
        self.assertEqual(len(dsos(root)), 1)

    def test_left_out_and_settings_missing(self):
        nopos = Target(id="n", name="Lost", exposure_s=10)
        root, p = make(blk(HD, at(18, 40), at(20, 0), status="done"), blk(nopos, at(20, 0), at(21, 0)),
                       blk(TOI, at(21, 30), at(23, 0)), targets=(HD, TOI, nopos),
                       opts={"nina_cool_c": None, "nina_offset": None, "nina_defocus_steps": None},
                       optics=Optics())
        self.assertEqual([r["name"] for r in p["runs"]], ["TOI-3711"])
        _what, warn, notes = ns.summary(p, site(), Optics(), {"nina_cool_c": None})
        self.assertIn("Lost (no coordinates)", warn[0])
        self.assertTrue(any("already marked: HD219134" in x for x in notes))
        self.assertTrue(any("No gain or offset" in x for x in notes))
        text = json.dumps(root)
        self.assertNotIn("CoolCamera", text)
        self.assertNotIn("WarmCamera", text)
        shot = find(find(dsos(root)[0], "SequentialContainer"), "TakeExposure")
        self.assertEqual((shot["Gain"], shot["Offset"]), (-1, -1))
        _r, p = make(blk(HD, at(18, 40), at(20, 0)), opts={"nina_defocus_steps": None})
        self.assertTrue(any("shot in focus" in w for w in p["warn"]))

    def test_clock_change(self):
        d = date(2026, 10, 31)                                  # the clocks go back at 02:00 on 1 Nov
        for (a, b), want in (((at(22, 0, d), at(3, 0, d)), True), ((at(21, 0, d), at(23, 0, d)), False)):
            _r, p = ns.sequence(night(blk(TOI, a, b), d=d), {"toi": TOI}, site(), OPT, NINA)
            self.assertEqual(any("clocks change" in w for w in p["warn"]), want)

    def test_control_block_goes_out_as_the_star(self):
        t = Target(id="toi", name="TOI-3711", kind="transit", mode="T", ra=77.6, dec=66.5)
        _r, p = make(Block(target_id="toi", name="TOI-3711 (control)", kind="transit", start=at(20, 0), end=at(22, 0),
                           exposure_s=60, control_for="2026-12-29"), targets=(t,))
        self.assertEqual(p["runs"][0]["name"], "TOI-3711")


class TestDefocusWord(unittest.TestCase):
    def test_no_defocus_is_not_a_defocus_target(self):
        for notes, want in (("defocus", True), ("Defocused +125 steps", True), ("campaign; defocus", True),
                            ("do not defocus", False), ("Do NOT defocus!", False), ("no defocus", False),
                            ("don't defocus", False), ("never defocus", False), ("without any defocus", False),
                            ("not to be missed; defocus", True), ("no filter, defocus 125", True), ("no defocus in V; defocus in CV", True),
                            ("campaign; no defocus", False), ("Please do not defocus.", False), ("no defocus\n", False),
                            ("saturates without defocus; +125 steps", True), ("Saturates if no defocus", True),
                            ("Bright: never shoot without defocus", True), ("do not defocus less than 100 steps", True),
                            ("don't defocus too much (+125 max)", True), ("not defocused enough at +100, use +125", True),
                            ("Guiding: no\nDefocus: +125", True), ("Guiding no\nDefocus", True),
                            ("", False), (None, False)):
            t = Target(id="x", name="X", kind="campaign", ra=1.0, dec=2.0, notes=notes)
            self.assertIs(planner._defocused(t), want, notes)
        self.assertFalse(planner._defocused(None))


class TestAngleAndCenter(unittest.TestCase):
    def test_nina_angle(self):
        for asiair, nina in ((30, 330), (210, 150), (0, 0), (360, 0), (None, 0), (359.999, 0)):
            self.assertAlmostEqual(export.nina_angle(Optics(camera_angle_deg=asiair)), nina, places=1)
        self.assertEqual(export.nina_angle(OPT, {"nina_angle_deg": 12.5}), 12.5)
        self.assertEqual(export.nina_angle(OPT, {"nina_angle_deg": None}), 330.0)

    def test_comp_check_looks_around_the_field_center(self):
        import comps
        import targets as tg
        asked = []
        real = tg.saved_comp_stars, tg.comp_stars
        tg.saved_comp_stars = lambda ra, dec, *a: None
        tg.comp_stars = lambda ra, dec, *a, **k: asked.append((ra, dec))
        try:
            comps.prefetch([HD, TOI], OPT)
        finally:
            tg.saved_comp_stars, tg.comp_stars = real
        self.assertEqual(asked, [(HD.center_ra, HD.center_dec), (TOI.ra, TOI.dec)])
        text = tg.comp_check_text(9.0, 1.0, 2.0, {"rows": [], "radius_arcmin": 12}, "the field center")
        self.assertIn("12′ around the field center", text)

    def test_field_center_in_every_list(self):
        n, by = night(blk(HD, at(18, 40), at(20, 0))), {"hd": HD}
        for prog in ("asiair", "nina"):
            self.assertIn("23hr 12' 53\"", export.night_file_text(prog, n, by, site(), optics=OPT).replace('""', '"'))
        b = planner.build_night(MON, site(), OPT, [HD], NINA).blocks_obj()[0]
        self.assertTrue(any(x.startswith("Field center 23:12:53") for x in b.notes), b.notes)
        self.assertAlmostEqual(export.center_limit_arcmin(OPT), 9.3, delta=0.1)
        self.assertIsNone(export.center_limit_arcmin(Optics()))
        rows, _s = export.asiair_targets([n], {"hd": Target(id="hd", name="x", ra=1.0, dec=2.0)})
        self.assertEqual((rows[0]["ra"], rows[0]["dec"]), (1.0, 2.0))


class TestCount(unittest.TestCase):
    def test_free_time_after_a_removal_counts_the_focus(self):
        """Fable 11: with an autofocus before every target, a gap has 5 minutes less for the next one."""
        a = Target(id="a", name="A", kind="campaign", ra=50.0, dec=45.0, exposure_s=30, exposure_mode="own")
        z = Target(id="z", name="Z", kind="campaign", ra=60.0, dec=45.0, exposure_s=30, exposure_mode="own")
        for each, fits in ((False, True), (True, False)):
            n = night(blk(a, at(19, 0), at(20, 0), locked=True), blk(TOI, at(20, 10), at(21, 0)),
                      blk(z, at(21, 6), at(22, 0), locked=True))
            n.dusk, n.dawn = at(18, 54), at(6, 5)
            n.didnt_fit = [{"target_id": "x", "name": "X", "reason": "no free stretch", "pick": True, "need": 60,
                            "windows": [(at(20, 0), at(21, 6))]}]
            gone = next(b for b in n.blocks_obj() if b.target_id == "toi")
            out = planner.without_block(n, gone, {"a": a, "z": z, "toi": TOI}, {**NINA, "focus_each_target": each})
            self.assertEqual("no room before TOI-3711 left" in out.didnt_fit[0]["reason"], fits, each)

    def test_block_follows_the_count(self):
        self.assertEqual(planner.count_minutes(HD, OPT), 107 + 5)              # 200 × 32 s = 106.7 min
        p = planner.build_night(MON, site(), OPT, [HD], NINA)
        b = p.blocks_obj()[0]
        self.assertAlmostEqual(b.minutes(), 112, delta=0.6)
        self.assertEqual((b.frames, b.count), (200, 200), "the card's frames are the count")
        self.assertTrue(any("Stops at your 200 frames" in x for x in b.notes))
        root, _p = ns.sequence(p, {"hd": HD}, site(), OPT, NINA)
        self.assertEqual(len(FakeNina(root, clock(at(15, 0)), site()).frames("HD219134")), 200)

    def test_no_room_for_all(self):
        t = Target.from_dict(dict(HD.to_dict(), rules=[{"kind": "window", "value": "19:00-20:00"}]))
        b = planner.build_night(MON, site(), OPT, [t], NINA).blocks_obj()[0]
        self.assertLess(b.frames, 200)
        self.assertEqual(b.count, 200)
        self.assertTrue(any("of your 200 frames" in x for x in b.notes))

    def test_clock_ends_the_others(self):
        tr = Target(kind="transit", frame_count=50, exposure_s=60)
        self.assertIsNone(planner.frame_count(tr))
        self.assertIsNone(planner.count_minutes(Target(frame_count=50, exposure_mode="safe"), OPT),
                          "SCHED's own exposure: the length is not known beforehand")
        b = planner.build_night(MON, site(), OPT, [TOI], NINA).blocks_obj()[0]
        self.assertIsNone(b.count)

    def test_focus_each_target_leaves_room(self):
        a = Target(id="a", name="A", kind="campaign", ra=50.0, dec=45.0, exposure_s=30, exposure_mode="own",
                   block_min=600)
        for each, room in ((False, 3), (True, 8)):
            opts = {**NINA, "focus_each_target": each}
            p = planner.build_night(MON, site(), OPT, [a, TOI], opts)
            bs = sorted(p.blocks_obj(), key=lambda b: b.start)
            if len(bs) == 2:
                self.assertGreaterEqual((bs[1].start - bs[0].end) * 1440, room - 0.01)
                _r, q = ns.sequence(p, {"a": a, "toi": TOI}, site(), OPT, opts)
                self.assertFalse([w for w in q["warn"] if "first frame" in w], q["warn"])


@unittest.skipUnless(HAVE_TK, "needs a display")
class TestApp170(Base):
    def setUp(self):
        super().setUp()
        self.sa._MODULES.update(planner=planner, export=export)      # the real ones (Base puts them back)

    def build(self, start=date(2026, 10, 20), n=1):
        self.app.show_page(2)
        self.app.pages[2].build(start, n)
        self.pump()

    def test_edit_fields(self):
        self.golden_home()
        app = self.open()
        t = Target.from_dict(HD.to_dict())
        t.frame_count = t.center_ra = t.center_dec = None
        dlg = self.sa.EditTargetDialog(app, t, modal=False)
        self.assertEqual(dlg.count_var.get(), "")
        dlg.vars["frame_count"].set("200")
        self.assertIn("200 frames, one every 32 s: the block is 112 min, 5 of them to spare", dlg.count_var.get())
        app.gates.refresh()
        self.assertTrue(dlg.widgets["block_min"].instate(["disabled"]))
        dlg.vars["center_ra"].set("23:12:53")
        self.assertIn("type both", dlg.build()[1])
        dlg.vars["center_dec"].set("+27:06:13")
        self.assertIn("from the target", dlg.build()[1])
        app.settings["optics"].update(OPT.to_dict())
        dlg.vars["center_dec"].set("+58:06:13")                 # one degree: a slip the 14-inch frame shows up
        self.assertIn("beyond 9′", dlg.build()[1])
        dlg.vars["center_dec"].set("+57:06:13")
        got, err = dlg.build()
        self.assertEqual(err, "")
        self.assertEqual(got.frame_count, 200)
        self.assertAlmostEqual(got.center_ra, 348.2208, places=3)
        dlg.vars["cycle_s"].set("")
        dlg.how_var.set("safe")
        self.assertIn("needs the time per frame", dlg.build()[1])
        dlg.vars["frame_count"].set("")
        dlg.vars["center_ra"].set("")
        dlg.vars["center_dec"].set("")
        got, err = dlg.build()
        self.assertEqual((err, got.frame_count, got.center_ra), ("", None, None))
        dlg.win.destroy()

    def test_setup_and_button(self):
        self.golden_home()
        app = self.open()
        self.build(n=1)
        down = os.path.join(self.tmp, "Downloads")
        os.makedirs(down, exist_ok=True)
        real, settings.downloads_dir = settings.downloads_dir, lambda: down
        self.addCleanup(lambda: setattr(settings, "downloads_dir", real))
        app.show_page(0)
        su = app.pages[0]
        su.vars["options.nina_cool_c"].set("-10")
        su.vars["options.nina_offset"].set("50")
        su.vars["options.nina_defocus_steps"].set("12.5")
        self.assertFalse(su.save())
        self.assertIn("whole number", su.msg_var.get())
        su.vars["options.nina_defocus_steps"].set("125")
        self.assertTrue(su.save())
        o = settings.load_settings()["options"]
        self.assertEqual((o["nina_cool_c"], o["nina_offset"], o["nina_defocus_steps"], o["nina_min_alt"]),
                         (-10.0, 50, 125, 30.0))
        self.assertFalse(app.pages[2].setup_stale, "nothing the plan uses changed")
        app.show_page(3)
        page, iso = app.pages[3], "2026-10-20"
        page.nights_ui[iso]["buttons"]["sequence"].invoke()
        r = page.results[(iso, "sequence")]
        self.assertEqual(r["path"], os.path.join(down, "SHOBS-SCHED_NINA_sequence_2026-10-20.json"), r["msg"])
        with open(r["path"], encoding="utf-8") as fh:
            root = json.load(fh)
        self.assertTrue(dsos(root))
        self.assertIn("Runs ", r["msg"])
        app.show_page(0)
        su.vars["options.nina_offset"].set("60")
        self.assertTrue(su.save())
        self.assertNotIn((iso, "sequence"), page.results, "a file made with the old offset is not called saved")
        su.vars["options.focus_each_target"].set(True)
        self.assertTrue(su.save())
        self.assertTrue(app.pages[2].setup_stale, "this one changes the plan")

    def test_angle_hint(self):
        self.golden_home()
        app = self.open()
        app.show_page(0)
        su = app.pages[0]
        su.vars["optics.camera_angle_deg"].set("30")
        self.assertIn("Empty = 330°", su.nina_angle_hint.cget("text"))
        su.vars["options.nina_angle_deg"].set("12")
        self.assertNotIn("Empty =", su.nina_angle_hint.cget("text"))


if __name__ == "__main__":
    unittest.main()
