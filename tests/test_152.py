"""SHOBS-SCHED 1.5.2: GitHub #12 (comps follow the star's position, not its name) and #13 (the peak learned from the
peaks SHOBS-P measured on the target's own frames)."""
from __future__ import annotations

import json
import os
import sys
import unittest
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import comps  # noqa: E402
import instrument  # noqa: E402
import peaks  # noqa: E402
import planner  # noqa: E402
import shobs_profile as sp  # noqa: E402
import snr  # noqa: E402
from models import Target  # noqa: E402

from tests.test_141_bounds import sched_home, variable, write_series  # noqa: E402
from tests.test_review140b import Home, optics  # noqa: E402

TODAY = date(2026, 12, 14)


def s033(name="2MASS J02481220+5052548", kind="variable", **kw):
    return Target(name=name, kind=kind, mode="V", ra=42.0508, dec=50.8819, vmag=13.6, **kw)


class SeriesFollowsPosition(unittest.TestCase):
    """#12"""

    def setUp(self):
        self.d = sched_home(self)
        self.series = write_series(self.d, [("TYC 3308-10-1", 11.2), ("TYC 3308-114-1", 11.1)], check_v=11.3)

    def test_new_name_at_the_same_place_takes_the_series(self):
        old = s033("GSC_03308-00462", shobs_p_series=self.series)
        new = s033()
        done = comps.carry_series([old, new])
        self.assertEqual([(t.name, o.name) for t, o in done], [(new.name, old.name)])
        self.assertEqual(new.shobs_p_series, self.series)
        self.assertEqual(new.series_from, "GSC_03308-00462")
        m = comps.measured_stars(new, optics())
        self.assertEqual(m["source"], "series")
        self.assertEqual({s["v"] for s in m["stars"]}, {11.2, 11.1, 11.3})

    def test_only_once_and_only_a_readable_series(self):
        old = s033("GSC_03308-00462", shobs_p_series=self.series)
        new = s033()
        comps.carry_series([old, new])
        new.shobs_p_series = ""                           # the user clears it: it stays cleared
        self.assertEqual(comps.carry_series([old, new]), [])
        self.assertEqual(new.shobs_p_series, "")
        gone = s033("GSC_03308-00462", shobs_p_series=os.path.join(self.d, "missing.cvseries"))
        other = s033()
        self.assertEqual(comps.carry_series([gone, other]), [])

    def test_another_place_is_another_star(self):
        old = s033("GSC_03308-00462", shobs_p_series=self.series)
        far = Target(name="Far", kind="variable", ra=42.0508 + 30 / 3600 / 0.63, dec=50.8819, vmag=13.6)
        self.assertEqual(comps.carry_series([old, far]), [])
        self.assertFalse(comps.same_star(old, old))
        self.assertEqual(comps.same_star_names(far, [old, far]), ["Far"])
        near = s033()
        self.assertEqual(comps.same_star_names(near, [old, near, far]), [near.name, "GSC_03308-00462"])

    def test_old_files_load(self):
        t = Target.from_dict({"name": "X", "ra": 1.0, "dec": 2.0})
        self.assertEqual(t.series_from, "")
        self.assertIn("series_from", t.to_dict())


def write_log(folder, target, night, stars, band="TG", exptime=60.0, airmass=1.1, n=8, extra=None, catalog_band="V",
              precal=False, gain=100, binning=1, focal=2900, fwhm_px=3.0, version=2):
    """An on-sky log as SHOBS-P writes it; stars = [(name, role, catalog_mag, peak_adu)]."""
    frames = []
    for k in range(n):
        frames.append({"file": f"f{k}.fit", "jd_mid": 2461380.5 + k / 1440, "airmass": airmass, "exptime_s": exptime,
                       "flag": "", "precalibrated": precal, "fwhm_px": fwhm_px,
                       "stars": {nm: {"flux": 1.0, "inst_mag": 0.0, "peak_adu": pk} for nm, _r, _m, pk in stars}})
    doc = {"format": sp.ONSKY_FORMAT, "format_version": version, "run_id": f"{target}{night}{band}{exptime}{fwhm_px}",
           "night": night, "measurement": {"raw_px_per_px": 2},
           "target": target, "band": band, "catalog_band": catalog_band, "precalibrated": precal,
           "setup": {"gain_setting": gain, "camera_binning": binning, "focal_header_mm": focal},
           "stars": [{"name": nm, "role": r, "catalog_mag": m} for nm, r, m, _p in stars], "frames": frames}
    doc.update(extra or {})
    os.makedirs(folder, exist_ok=True)
    p = os.path.join(folder, f"{night}__{sp.slug(target)}__{doc['run_id']}.json".replace(" ", "_"))
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(doc, fh)
    return p


class LearnedPeak(unittest.TestCase):
    """#13"""

    def setUp(self):
        sched_home(self)
        self.h = Home(self)
        self.onsky = sp.onsky_dir()
        peaks._RESULTS.clear()
        self.op = optics()
        self.band = instrument.main_band(self.op)
        self.inp = instrument.inputs(self.op, {}, 280.0, self.band)
        self.dinp = instrument.inputs(self.op, {}, 280.0, self.band, defocused=True)
        self.assertIsNotNone(self.inp)
        peaks._FILES.clear()
        peaks._LIST.update(folder=None, at=0.0, names=())

    def model_peak(self, mag, t=60.0, x=1.1, k=1.0):
        bg = snr.peak_adu(self.inp, 40.0, t, x)
        return bg + k * (snr.peak_adu(self.inp, mag, t, x) - bg)

    def focus_px(self, defocused=False):
        i = self.dinp if defocused else self.inp
        return i.fwhm / (2 * self.op.pixel_scale())

    def comps_at(self, k, mags=(12.0, 12.3, 12.6)):
        return [(f"C{i}", "comp", m, self.model_peak(m, k=k)) for i, m in enumerate(mags, 1)]

    def ratio(self, t, names=None):
        peaks._LIST["at"] = 0.0                       # the tests write files between calls: list again
        return peaks.learned_ratio(names or comps.same_star_names(t, [t]), t.kind, self.band, self.inp, self.op,
                                   inp_defocused=self.dinp, today=TODAY)

    def test_ratio_from_the_comps_of_the_target_frames(self):
        t = s033()
        lim = self.inp.linear_adu
        k = 2.7
        mags = [m for m in (13.0, 13.3, 13.6, 14.0) if self.model_peak(m, k=k) < 0.9 * lim]
        self.assertGreaterEqual(len(mags), 1)
        for night in ("2026-12-02", "2026-12-07", "2026-12-08"):
            write_log(self.onsky, t.name, night, self.comps_at(k, mags) + [("T", "target", 13.6, 99.0)])
        r = self.ratio(t)
        self.assertIsNotNone(r)
        self.assertAlmostEqual(r["ratio"], k, places=3)
        self.assertEqual(r["nights"], 3)
        self.assertEqual(r["last_night"], "2026-12-08")
        self.assertIn("8 Dec 2026", r["words"])
        self.assertIn("×2.70", r["words"])

    def test_what_is_left_out(self):
        t = s033()
        lim = self.inp.linear_adu
        # saturated peaks, another band, an old night, pre-calibrated frames, another camera setup, a variable's
        # own target star: none count
        write_log(self.onsky, t.name, "2026-12-07", [("C1", "comp", 12.0, 0.95 * lim)])
        write_log(self.onsky, t.name, "2026-12-07", self.comps_at(2.0), band="TR")
        write_log(self.onsky, t.name, "2025-06-01", self.comps_at(2.0))
        write_log(self.onsky, t.name, "2026-12-05", self.comps_at(2.0), precal=True)
        write_log(self.onsky, t.name, "2026-12-04", self.comps_at(2.0), extra={"run_id": "g"}, gain=200)
        write_log(self.onsky, t.name, "2026-12-03", [("T", "target", 13.0, self.model_peak(13.0, k=3.0))])
        write_log(self.onsky, t.name, "2026-12-02", self.comps_at(2.0), version=3)   # a newer format
        write_log(self.onsky, t.name, "2026-12-01", self.comps_at(2.0), fwhm_px=0)    # no star size
        write_log(self.onsky, "Someone else", "2026-12-07", self.comps_at(2.0))
        self.assertIsNone(self.ratio(t))

    def test_a_transit_host_counts(self):
        t = Target(name="X b", kind="transit", mode="T", ra=10.0, dec=40.0, vmag=12.0)
        write_log(self.onsky, "X b", "2026-12-07", [("T", "target", 12.0, self.model_peak(12.0, k=1.5))], n=6)
        self.assertAlmostEqual(self.ratio(t)["ratio"], 1.5, places=3)

    def test_a_transit_is_logged_under_its_host(self):
        t = Target(name="HAT-P-32 b", kind="transit", mode="T", ra=31.04, dec=46.69, vmag=11.3)
        write_log(self.onsky, "HAT-P-32", "2026-10-18", self.comps_at(0.8))
        self.assertAlmostEqual(self.ratio(t)["ratio"], 0.8, places=3)
        v = Target(name="BL Lac", kind="variable", ra=330.7, dec=42.3, vmag=13.0)
        write_log(self.onsky, "BL La", "2026-10-18", self.comps_at(0.8))
        self.assertIsNone(self.ratio(v))

    def test_old_name_logs_count_through_the_same_position(self):
        old = s033("GSC_03308-00462")
        new = s033()
        write_log(self.onsky, "GSC 03308-00462", "2026-11-14", self.comps_at(2.5))
        r = self.ratio(new, comps.same_star_names(new, [old, new]))
        self.assertAlmostEqual(r["ratio"], 2.5, places=3)

    def test_a_campaign_s_own_star_does_not_count(self):
        t = s033(kind="campaign")
        write_log(self.onsky, t.name, "2026-12-07", [("T", "target", 13.0, self.model_peak(13.0, k=3.0))])
        self.assertIsNone(self.ratio(t))

    def test_84th_percentile(self):
        t = s033()
        for night, k in (("2026-12-06", 1.0), ("2026-12-07", 1.2), ("2026-12-08", 1.4)):
            write_log(self.onsky, t.name, night, self.comps_at(k))
        r = self.ratio(t)
        self.assertGreater(r["ratio"], 1.3)          # well above the median (1.2)
        self.assertLessEqual(r["ratio"], 1.4 + 1e-9)
        self.assertIn("84 % of them at or under this", r["words"])

    def test_defocused_frames_against_the_defocused_model(self):
        """Fable review S1: logs from in-focus frames do not cancel a target's defocus, and defocused frames are
        judged against the defocused model."""
        self.assertGreater(self.dinp.fwhm, self.inp.fwhm * 1.05)
        t = s033()
        write_log(self.onsky, t.name, "2026-12-07", self.comps_at(1.0), fwhm_px=self.focus_px())
        self.assertAlmostEqual(self.ratio(t)["ratio"], 1.0, places=3)
        bg = snr.peak_adu(self.dinp, 40.0, 60.0, 1.1)
        dstars = [(f"C{i}", "comp", m, bg + 1.0 * (snr.peak_adu(self.dinp, m, 60.0, 1.1) - bg))
                  for i, m in enumerate((12.0, 12.3, 12.6), 1)]
        write_log(self.onsky, t.name, "2026-12-08", dstars, fwhm_px=self.focus_px(True))
        self.assertAlmostEqual(self.ratio(t)["ratio"], 1.0, places=3)
        comps.set_targets([t])
        self.addCleanup(comps.set_targets, [])
        foc = planner.exposure_plan(s033(), self.op, {}, 1.1, 0.0, 280, mode="own", exposure_s=60.0)
        dfc = planner.exposure_plan(s033(notes="defocus"), self.op, {}, 1.1, 0.0, 280, mode="own", exposure_s=60.0)
        self.assertIsNotNone(dfc["peak_learned"])
        self.assertLess(dfc["model_peak_adu"], foc["model_peak_adu"] * 0.9)

    def test_a_changed_folder_is_read_again(self):
        t = s033()
        write_log(self.onsky, t.name, "2026-12-07", self.comps_at(1.5))
        self.assertAlmostEqual(self.ratio(t)["ratio"], 1.5, places=3)
        write_log(self.onsky, t.name, "2026-12-09", self.comps_at(2.5))
        self.assertGreater(self.ratio(t)["ratio"], 2.0)

    def test_a_log_s_own_night_decides_its_age(self):
        """Fable review R2-1: a log whose file name does not give its night is still judged by its own night."""
        t = s033()
        p = write_log(self.onsky, t.name, "2023-01-05", self.comps_at(2.0))
        os.rename(p, os.path.join(self.onsky, "old copy.json"))
        p = write_log(self.onsky, t.name, "2026-12-07", self.comps_at(2.0), extra={"night": None})
        os.rename(p, os.path.join(self.onsky, "night-unknown__x__y.json"))
        self.assertIsNone(self.ratio(t))

    def test_damaged_log_is_left_out(self):
        t = s033()
        os.makedirs(self.onsky, exist_ok=True)
        with open(os.path.join(self.onsky, "bad.json"), "w") as fh:
            fh.write("{not json")
        write_log(self.onsky, t.name, "2026-12-07", self.comps_at(1.8))
        self.assertAlmostEqual(self.ratio(t)["ratio"], 1.8, places=3)

    def test_the_plan_uses_it(self):
        """S033 (7 Dec): the model read ~2.7x low; with the frames' peaks the safe exposure comes down and says why."""
        t = s033(cycle_s=None)
        comps.set_targets([t])
        self.addCleanup(comps.set_targets, [])
        before = planner.exposure_plan(t, self.op, {}, 1.1, 0.0, 280, mode="safe")
        for night in ("2026-12-07", "2026-12-08"):
            write_log(self.onsky, t.name, night, self.comps_at(2.7))
        peaks._RESULTS.clear()
        peaks._LIST["at"] = 0.0
        after = planner.exposure_plan(t, self.op, {}, 1.1, 0.0, 280, mode="safe")
        self.assertIsNotNone(after["peak_learned"])
        self.assertLessEqual(after["exposure_s"], before["exposure_s"])
        self.assertGreater(after["model_peak_adu"] / max(1.0, after["exposure_s"]),
                           before["model_peak_adu"] / max(1.0, before["exposure_s"]) * 1.5)
        self.assertTrue(any("what your frames measured" in n for n in after["exposure_notes"]),
                        after["exposure_notes"])
        self.assertIsNone(before["peak_learned"])


if __name__ == "__main__":
    unittest.main()


class CarryEdges(unittest.TestCase):
    """#12, Fable review 1.5.2 m9-m11"""

    def setUp(self):
        self.d = sched_home(self)
        self.a = write_series(self.d, [("TYC 1", 11.2)], name="a.cvseries")
        self.b = write_series(self.d, [("TYC 2", 11.4)], name="b.cvseries")

    def test_a_carried_series_that_moved_is_carried_again(self):
        old = s033("GSC_03308-00462", shobs_p_series=self.a)
        new = s033()
        comps.carry_series([old, new])
        self.assertEqual(new.series_carried, self.a)
        os.remove(self.a)                                  # moved; the old target is pointed at its new place
        comps._SERIES_CACHE.clear()
        old.shobs_p_series = self.b
        done = comps.carry_series([old, new])
        self.assertEqual(len(done), 1)
        self.assertEqual(new.shobs_p_series, self.b)

    def test_a_series_the_user_chose_is_left_alone(self):
        old = s033("GSC_03308-00462", shobs_p_series=self.a)
        new = s033()
        comps.carry_series([old, new])
        new.shobs_p_series = os.path.join(self.d, "mine.cvseries")   # chosen by the user (even unreadable)
        self.assertEqual(comps.carry_series([old, new]), [])
        self.assertNotEqual(new.shobs_p_series, new.series_carried)   # the Edit hint is not shown


try:
    from tests.test_app import HAVE_TK, Base   # noqa: E402
except Exception:  # pragma: no cover
    HAVE_TK, Base = False, unittest.TestCase


@unittest.skipUnless(HAVE_TK, "needs Tk")
class CarryOnLoad(Base):
    use_fakes = False

    def _targets(self):
        import settings
        series = write_series(self.tmp, [("TYC 1", 11.2)], name="a.cvseries")
        settings.save_targets([s033("GSC_03308-00462", shobs_p_series=series), s033()])
        return series

    def test_said_and_saved(self):
        import settings
        series = self._targets()
        app = self.open()
        self.assertIn("uses GSC_03308-00462's SHOBS-P series", app.status_var.get())
        saved = {t.name: t for t in settings.load_targets()}
        self.assertEqual(saved["2MASS J02481220+5052548"].shobs_p_series, series)

    def test_read_only_list_is_said(self):
        from unittest import mock
        import settings
        self._targets()
        with mock.patch.object(settings, "save_targets", return_value=False):
            app = self.open()
        self.assertTrue(app.status_var.get().startswith("✖ The target list could not be saved"))
