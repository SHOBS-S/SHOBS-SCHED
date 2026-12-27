"""1.7.0, GitHub #19: Setup's camera box shows the SHOBS-FLUX values in use, and never saves them as the user's own."""
from __future__ import annotations

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import instrument  # noqa: E402
import settings  # noqa: E402
import shobs_profile as sp  # noqa: E402
from models import Optics  # noqa: E402

from tests.test_app import HAVE_TK, Base  # noqa: E402
from tests.test_review140 import data_home  # noqa: E402

FIELDS = ("e_per_adu", "full_well_e", "linear_limit_adu")


def measured_camera(d, **vals):
    """The example camera profile with these values measured."""
    folder = os.path.join(d, "cameras")
    path = os.path.join(folder, sorted(os.listdir(folder))[0])
    with open(path, encoding="utf-8") as fh:
        doc = json.load(fh)
    for k, v in vals.items():
        doc["values"][k] = sp.record(v, "", "measured")
    sp.write_json(path, doc)
    instrument._CACHE.clear()


@unittest.skipUnless(HAVE_TK, "needs a display")
class CameraBox(Base):
    def page(self):
        d = data_home(self, measured=True)
        measured_camera(d, gain_e_per_adu=0.2563, full_well_e=16660.0, linear_limit_adu=49350.0)
        self.golden_home()
        app = self.open()
        app.update()
        return app, app.pages[0]

    def shown(self, s):
        return tuple(s.cam_entries[k].get() for k in FIELDS)

    def tags(self, s):
        return [t.cget("text") if t.winfo_manager() else "" for t in (s.tags[f"optics.{k}"] for k in FIELDS)]

    def test_shown_grayed_and_never_saved(self):
        app, s = self.page()
        own = {k: settings.load_settings()["optics"].get(k) for k in FIELDS}
        self.assertEqual(self.shown(s), ("0.2563", "16660", "49350"))
        self.assertEqual(self.tags(s), ["from FLUX"] * 3)
        for k in FIELDS:
            self.assertIn("disabled", s.cam_entries[k].state())
        self.assertFalse(s.est_boxes["linear_limit_adu"].master.winfo_manager())       # the tick is about the user's own
        self.assertTrue(s.cam_hint.winfo_manager())
        self.assertFalse(s.dirty_form())
        # what is shown is what the exposures are worked out from
        inp = instrument.inputs(app.optics, app.options, 0.0)
        self.assertEqual((inp.gain, inp.linear_adu), (0.2563, 49350.0))
        s.vars["optics.camera_angle_deg"].set("31")
        self.assertTrue(s.save())
        op = settings.load_settings()["optics"]
        self.assertEqual({k: op.get(k) for k in FIELDS}, own)
        app.update()
        self.assertEqual(self.tags(s), ["from FLUX"] * 3)

    def test_none_brings_back_the_users_own(self):
        app, s = self.page()
        own = tuple(s.vars[f"optics.{k}"].get() for k in FIELDS)
        s.vars["options.snr_profile"].set(s.SNR_NONE)
        s._snr_show()
        app.update()
        self.assertEqual(self.shown(s), own)
        self.assertNotIn("from FLUX", self.tags(s))
        self.assertFalse(s.cam_hint.winfo_manager())
        self.assertTrue(s.est_boxes["linear_limit_adu"].master.winfo_manager())
        s.cam_entries["linear_limit_adu"].delete(0, "end")
        s.cam_entries["linear_limit_adu"].insert(0, "41000")
        self.assertTrue(s.save())
        self.assertEqual(settings.load_settings()["optics"]["linear_limit_adu"], 41000)
        s.vars["options.snr_profile"].set(s.SNR_AUTO)
        s._snr_show()
        self.assertEqual(self.shown(s)[2], "49350")
        self.assertTrue(s.save())
        self.assertEqual(settings.load_settings()["optics"]["linear_limit_adu"], 41000)

    def test_a_value_the_profile_lacks_stays_the_users(self):
        app, s = self.page()
        real = instrument.camera_shown
        instrument.camera_shown = lambda o, p: {"e_per_adu": 0.25}
        self.addCleanup(setattr, instrument, "camera_shown", real)
        s._snr_show()
        app.update()
        self.assertEqual(s.cam_entries["linear_limit_adu"].get(), s.vars["optics.linear_limit_adu"].get())
        self.assertNotIn("disabled", s.cam_entries["linear_limit_adu"].state())

    def test_e_per_adu_stays_open_while_it_picks_the_profile(self):
        app, s = self.page()
        o = app.optics
        self.assertIn("e_per_adu", instrument.camera_shown(o, app.options))
        o.gain = None
        self.assertFalse(instrument.e_per_adu_picks(o, app.options))           # one profile: nothing to pick
        s._snr_show()
        self.assertIn("e_per_adu", s.cam_flux)
        real = instrument.e_per_adu_picks
        instrument.e_per_adu_picks = lambda *_a: True
        self.addCleanup(setattr, instrument, "e_per_adu_picks", real)
        s._snr_show()
        app.update()
        self.assertNotIn("disabled", s.cam_entries["e_per_adu"].state())
        self.assertEqual(self.tags(s), ["picks the FLUX profile, whose 0.2563 is used", "from FLUX", "from FLUX"])

    def test_several_gains_profiles(self):
        d = data_home(self, measured=True)
        o = Optics(camera="ZWO ASI2600MC Air", telescope="14in RC", aperture_mm=356, focal_mm=2900, pixel_um=3.76,
                   e_per_adu=0.75)
        for sub in ("cameras", "systems"):
            for n in [x for x in os.listdir(os.path.join(d, sub)) if "__g100__" in x and x.endswith(".json")]:
                with open(os.path.join(d, sub, n), encoding="utf-8") as fh:
                    text = fh.read().replace("__g100__", "__g0__")
                doc = json.loads(text)
                if sub == "cameras":
                    doc["mode"]["gain_setting"] = 0
                    doc["values"]["gain_e_per_adu"] = sp.record(0.77, "", "measured")
                sp.write_json(os.path.join(d, sub, n.replace("__g100__", "__g0__")), doc)
        instrument._CACHE.clear()
        self.assertTrue(instrument.e_per_adu_picks(o, {}))
        self.assertEqual(instrument.camera_shown(o, {})["e_per_adu"], 0.77)
        o.gain = 100
        self.assertFalse(instrument.e_per_adu_picks(o, {}))

    def test_a_color_camera_shows_the_channel_in_use(self):
        d = data_home(self, measured=True)
        folder = os.path.join(d, "cameras")
        path = os.path.join(folder, sorted(os.listdir(folder))[0])
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
        doc["per_channel"] = {"G": {"gain_e_per_adu": sp.record(0.2411, "", "measured"),
                                    "linear_limit_adu": sp.record(45000.0, "", "measured")}}
        sp.write_json(path, doc)
        instrument._CACHE.clear()
        self.golden_home()
        app = self.open()
        got, inp = instrument.camera_shown(app.optics, app.options), instrument.inputs(app.optics, app.options, 0.0)
        self.assertEqual((got["e_per_adu"], got["linear_limit_adu"]), (0.2411, 45000.0))
        self.assertEqual((got["e_per_adu"], got["linear_limit_adu"]), (inp.gain, inp.linear_adu))

    def test_a_bad_value_underneath_says_where_it_is(self):
        _app, s = self.page()
        s.vars["optics.linear_limit_adu"].set("99999")
        self.assertFalse(s.save())
        self.assertIn("hidden while the one from FLUX shows: choose None under Photometry noise", s.msg_var.get())

    def test_reading_a_frame_says_flux_is_in_use(self):
        import fits_header
        _app, s = self.page()
        real = fits_header.read_camera_values
        fits_header.read_camera_values = lambda _p: ({"optics.e_per_adu": 0.2611, "optics.gain": 100.0}, [], [])
        self.addCleanup(setattr, fits_header, "read_camera_values", real)
        s.read_fits("frame.fits")
        self.assertIn("the SHOBS-FLUX profile is the one in use: e⁻ per ADU (0.2563).", s.fits_var.get())
        self.assertIn("from FITS, from FLUX, set here.", s.prov_var.get())
        self.assertEqual(self.shown(s)[0], "0.2563")
        self.assertTrue(s.save())
        self.assertEqual(settings.load_settings()["optics"]["e_per_adu"], 0.2611)

    def test_a_profile_saved_since_shows_on_return(self):
        app, s = self.page()
        measured_camera(os.environ["SHOBS_DATA_HOME"], linear_limit_adu=40000.0)
        s.refresh()
        self.assertEqual(self.shown(s)[2], "40000")
        self.assertFalse(s.dirty_form())


if __name__ == "__main__":
    unittest.main()
