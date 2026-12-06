"""SHOBS-SCHED 1.5.0 short list (5 Dec 2026): the citation form shared with SHOBS-P, -FLUX and -DATA, the
campaign stars' VSX type and period (Targets page columns only, never planning), an empty VizieR cone being "no
star" rather than "no answer", and the shared profile module matching SHOBS-FLUX 1.2.0."""
from __future__ import annotations

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import credits  # noqa: E402
import shobs_profile  # noqa: E402
import targets as T  # noqa: E402
from models import Target  # noqa: E402

from tests.test_app import HAVE_TK, Base  # noqa: E402

EMPTY_CONE = ("#\n#Column\tOID\t(I8)\tInternal identifier\n#Column\tName\t(A30)\tVariable star identifier\n"
              "#Column\tRAJ2000\t(F9.5)\tRight ascension\n\n")


class Citation(unittest.TestCase):
    def test_own_citation_form(self):
        self.assertTrue(credits.citation_text("1.5.0").endswith(
            ", version 1.5.0, Zenodo, doi:10.5281/zenodo.23674791 (all versions)"))

    def test_sibling_concept_dois(self):
        text = credits.credits_text()
        self.assertIn("doi:10.5281/zenodo.23417063 (all versions).", text)       # SHOBS-P concept DOI
        self.assertIn("doi:10.5281/zenodo.24115980 (all versions).", text)       # SHOBS-FLUX concept DOI
        self.assertIn("SHOBS-FLUX: Shiloh Hill Observatory Optical System Characterization", text)
        self.assertNotIn("23417064", text)                                         # P's old v2.2.16 record

    def test_profile_module_version(self):
        self.assertEqual(shobs_profile.SHOBS_PROFILE_VERSION, "1.2.0")


class EmptyCone(unittest.TestCase):
    def test_header_only_reply_is_no_star(self):
        with mock.patch.object(T, "_get_text", return_value=EMPTY_CONE):
            self.assertEqual(T.vizier_asu({"-c": "42.05 +50.88", "-c.rs": "10"}), [])

    def test_garbage_is_still_an_error(self):
        with mock.patch.object(T, "_get_text", return_value="<html>busy</html>"):
            with self.assertRaises(T.FetchError):
                T.vizier_asu({"-c": "42.05 +50.88", "-c.rs": "10"})


class CampaignVsx(unittest.TestCase):
    def camp(self, **kw):
        d = dict(name="GSC 03308-00462", kind="campaign", mode="V", ra=42.06, dec=50.89)
        d.update(kw)
        return Target(**d)

    def test_by_name(self):
        got = {"name": "GSC 03308-00462", "vtype": "DSCT", "period": 0.149082, "ra": 42.06, "dec": 50.89}
        with mock.patch.object(T, "_fetch_variable", return_value=got), \
                mock.patch.object(T, "_vizier_cone") as cone:
            info = T.campaign_vsx("GSC 03308-00462", 42.06, 50.89)
        cone.assert_not_called()
        self.assertEqual((info["vtype"], info["period"], info["name"]), ("DSCT", 0.149082, "GSC 03308-00462"))
        self.assertTrue(info["checked"])

    def test_by_position_when_name_unknown(self):
        hit = {"name": "NSV 1", "vtype": "EW", "period": 0.3, "ra": 42.0601, "dec": 50.8901}
        with mock.patch.object(T, "_fetch_variable", return_value=None), \
                mock.patch.object(T, "_vizier_cone", return_value=hit) as cone:
            info = T.campaign_vsx("2MASS J02481220+5052548", 42.06, 50.89)
        self.assertAlmostEqual(cone.call_args[0][2], 10.0 / 3600.0)
        self.assertEqual(info["vtype"], "EW")
        self.assertIsNotNone(info["sep_arcsec"])
        self.assertLess(info["sep_arcsec"], 10.0)

    def test_not_in_vsx(self):
        with mock.patch.object(T, "_fetch_variable", side_effect=T.NotFound("no")), \
                mock.patch.object(T, "_vizier_cone", return_value=None):
            info = T.campaign_vsx("2MASS J02481220+5052548", 42.05, 50.88)
        self.assertEqual(info["vtype"], "")
        self.assertIsNone(info["period"])

    def test_nothing_answered_raises(self):
        with mock.patch.object(T, "_fetch_variable", side_effect=T.FetchError("down")):
            with self.assertRaises(T.FetchError):
                T.campaign_vsx("X", 1.0, 2.0)

    def test_due(self):
        self.assertTrue(T.campaign_vsx_due(self.camp()))
        self.assertFalse(T.campaign_vsx_due(self.camp(mode="D")))                 # a star field's centre
        self.assertFalse(T.campaign_vsx_due(self.camp(kind="variable")))
        self.assertFalse(T.campaign_vsx_due(self.camp(ra=None)))
        self.assertFalse(T.campaign_vsx_due(self.camp(elements={"vtype": "DSCT", "period": 0.15})))
        found = {"vtype": "DSCT", "period": 0.15, "checked": "2026-01-01"}
        self.assertFalse(T.campaign_vsx_due(self.camp(vsx_info=found), "2026-12-05"))
        none = {"vtype": "", "period": None, "checked": "2026-11-20"}
        self.assertFalse(T.campaign_vsx_due(self.camp(vsx_info=none), "2026-12-05"))   # looked 15 days ago
        self.assertTrue(T.campaign_vsx_due(self.camp(vsx_info=none), "2026-12-25"))    # 35 days: look again

    def test_round_trip_and_old_files(self):
        t = self.camp(vsx_info={"vtype": "DSCT", "period": 0.15, "checked": "2026-12-05"})
        self.assertEqual(Target.from_dict(t.to_dict()).vsx_info["vtype"], "DSCT")
        old = self.camp().to_dict()
        old.pop("vsx_info")
        self.assertIsNone(Target.from_dict(old).vsx_info)                        # a 1.4.1 targets file


@unittest.skipUnless(HAVE_TK, "needs Tk")
class CampaignColumns(Base):
    use_fakes = False

    def setUp(self):
        super().setUp()
        self.open()

    def wait_jobs(self):
        self.pump()

    def test_columns_from_vsx_info(self):
        page = self.app.pages[1]
        t = Target(name="GSC 03308-00462", kind="campaign", mode="V", ra=42.06, dec=50.89, vmag=10.6,
                   vsx_info={"vtype": "DSCT", "period": 0.149082, "name": "GSC 03308-00462", "checked": "2026-12-05"})
        cols = [c for c, _h in page.COLS["campaign"]]
        from datetime import date
        vals = dict(zip(cols, page.row_values(t, 2461380.0, date(2026, 12, 5))))
        self.assertEqual(vals["vtype"], "DSCT")
        self.assertNotEqual(vals["period"], "—")
        t.vsx_info = None
        vals = dict(zip(cols, page.row_values(t, 2461380.0, date(2026, 12, 5))))
        self.assertEqual((vals["vtype"], vals["period"]), ("—", "—"))

    def test_lookup_job_fills_and_saves(self):
        page = self.app.pages[1]
        t = Target(name="GSC 03308-00462", kind="campaign", mode="V", ra=42.06, dec=50.89)
        self.app.targets.append(t)
        info = {"vtype": "DSCT", "period": 0.149082, "name": "GSC 03308-00462", "sep_arcsec": None,
                "checked": "2026-12-05"}
        with mock.patch.object(T, "campaign_vsx", return_value=info):
            page.refine_campaign_types([t.id], force=True)
            self.wait_jobs()
        self.assertEqual(self.app.targets_by_id()[t.id].vsx_info["vtype"], "DSCT")

    def test_no_lookup_while_testing_unless_forced(self):
        page = self.app.pages[1]
        t = Target(name="GSC 03308-00462", kind="campaign", mode="V", ra=42.06, dec=50.89)
        self.app.targets.append(t)
        with mock.patch.object(T, "campaign_vsx") as look:
            page.refine_campaign_types([t.id])
            self.wait_jobs()
        look.assert_not_called()


if __name__ == "__main__":
    unittest.main()
