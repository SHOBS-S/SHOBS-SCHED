"""1.5.0 run-through (7 Dec 2026): a real star SIMBAD does not list can be added by its Gaia DR3 / DR2 number, by a
name with its position in it (APASS J…, 2MASS J…, ZTF J…) or by a typed RA and Dec. John's S033 (Gaia DR3
440531844915790208 = APASS J024812.2+505255) was refused with "Check the spelling" although the name was right."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import targets as T  # noqa: E402
from test_targets import Base, DOWN, EMPTY_NEA  # noqa: E402

GAIA_S033 = b"RA_ICRS,DE_ICRS\n42.05079296091,50.88187292000\n"
GAIA_NONE = b"RA_ICRS,DE_ICRS\n"
APASS_S033 = b"RAJ2000,DEJ2000,Vmag\n42.050800,50.881900,13.437\n"
APASS_FAR = b"RAJ2000,DEJ2000,Vmag\n42.052500,50.881900,11.2\n"     # 4 arcsec away: another star
VIZ_VSX_EMPTY = b'Name,OID,Type\n'


def not_known():
    """Every name service answers 'no such name' (planet, VSX, VizieR VSX, SIMBAD, the Archive's host)."""
    return [
        (["api.object"], "targets_vsx_none.json"),
        (["B/vsx"], VIZ_VSX_EMPTY),
        (["sim-script"], "targets_simbad_none.txt"),
        (["exoplanetarchive"], EMPTY_NEA),
    ]


class TestParse(unittest.TestCase):
    def test_typed_positions(self):
        for text in ("02 48 12.2 +50 52 55", "02:48:12.2 +50:52:55", "02h48m12.2s +50d52m55s", "2 48 12.2, 50 52 55"):
            ra, dec = T.parse_typed_position(text)
            self.assertAlmostEqual(ra, 42.050833, places=5, msg=text)
            self.assertAlmostEqual(dec, 50.881944, places=5, msg=text)
        self.assertEqual(T.parse_typed_position("42.0508 +50.8819"), (42.0508, 50.8819))
        self.assertAlmostEqual(T.parse_typed_position("02 48 12.2 -05 52 55")[1], -5.881944, places=5)
        for name in ("DY Peg", "WASP-12 b", "HD 219134", "12 34", "V1441 Her", "TOI-2046 b", "NGC 7789", "",
                     "25 00 00 +10 00 00", "10.5 +95.0"):
            self.assertIsNone(T.parse_typed_position(name), name)

    def test_jnames(self):
        cat, ra, dec = T._jname_position("APASS J024812.2+505255")
        self.assertEqual(cat, "APASS")
        self.assertAlmostEqual(ra, 42.050833, places=5)
        self.assertAlmostEqual(dec, 50.881944, places=5)
        cat, ra, dec = T._jname_position("2MASS J02481220+5052548")       # decimals without the point
        self.assertEqual(cat, "2MASS")
        self.assertAlmostEqual(ra, 42.050833, places=5)
        self.assertAlmostEqual(dec, 50.881889, places=5)
        self.assertEqual(T._jname_position("ASASSN-V J053532.71+213452.1")[0], "ASASSN-V")
        self.assertEqual(T._jname_position("ZTF J170716.17+561320.8")[0], "ZTF")
        for name in ("DY Peg", "WASP-12 b", "Kepler-10 b", "HAT-P-32 b", "V1441 Her", "J1"):
            self.assertIsNone(T._jname_position(name), name)

    def test_jstamp(self):
        self.assertEqual(T._jstamp(42.0508333333, 50.8819444444), "024812.2+505255")
        self.assertEqual(T._jstamp(0.0, -0.5), "000000.0-003000")


class TestCatalogStar(Base):
    def test_s033_by_gaia_number(self):
        r = self.route([(["gaiadr3"], GAIA_S033), (["apass9"], APASS_S033)] + not_known())
        with self.assertRaises(T.NeedsMode) as cm:
            T.add_target("Gaia DR3 440531844915790208")
        e = cm.exception
        self.assertEqual(e.name, "Gaia DR3 440531844915790208")
        self.assertAlmostEqual(e.ra, 42.050793, places=5)
        self.assertAlmostEqual(e.dec, 50.881873, places=5)
        self.assertEqual(e.vmag, 13.44)
        self.assertEqual((e.via, e.source), ("Gaia", "Gaia DR3"))
        self.assertIn("Gaia DR3", e.message)
        self.assertTrue(any("sim-script" in u for u in r.calls))        # SIMBAD is still asked first

    def test_lowercase_and_dr2(self):
        self.route([(["gaia2"], GAIA_S033), (["apass9"], APASS_S033)] + not_known())
        with self.assertRaises(T.NeedsMode) as cm:
            T.add_target("gaia dr2 440531844915790208")
        self.assertEqual(cm.exception.source, "Gaia DR2")

    def test_gaia_number_gaia_does_not_have(self):
        self.route([(["gaiadr3"], GAIA_NONE)] + not_known())
        with self.assertRaises(T.NotFound) as cm:
            T.add_target("Gaia DR3 12345678")
        self.assertIn("Gaia DR3 number", cm.exception.message)        # says how else to give the star

    def test_gaia_down_is_not_not_found(self):
        self.route([(["gaiadr3"], DOWN)] + not_known())
        with self.assertRaises(T.LookupError_) as cm:
            T.add_target("Gaia DR3 440531844915790208")
        self.assertNotIsInstance(cm.exception, T.NotFound)
        self.assertIn("did not answer", cm.exception.message)

    def test_apass_name(self):
        self.route([(["apass9"], APASS_S033)] + not_known())
        with self.assertRaises(T.NeedsMode) as cm:
            T.add_target("APASS J024812.2+505255")
        e = cm.exception
        self.assertEqual((e.name, e.via, e.source, e.vmag), ("APASS J024812.2+505255", "name", "APASS name", 13.44))

    def test_v_only_from_the_star_itself(self):
        self.route([(["apass9"], APASS_FAR)] + not_known())
        with self.assertRaises(T.NeedsMode) as cm:
            T.add_target("APASS J024812.2+505255")
        self.assertIsNone(cm.exception.vmag)

    def test_v_missing_when_apass_down_never_stops_the_add(self):
        self.route([(["apass9"], DOWN)] + not_known())
        with self.assertRaises(T.NeedsMode) as cm:
            T.add_target("APASS J024812.2+505255")
        self.assertIsNone(cm.exception.vmag)

    def test_typed_position_asks_no_name_service(self):
        r = self.route([(["apass9"], APASS_S033)])
        with self.assertRaises(T.NeedsMode) as cm:
            T.add_target("02 48 12.2 +50 52 55")
        e = cm.exception
        self.assertEqual((e.name, e.via, e.source), ("J024812.2+505255", "typed", "typed position"))
        self.assertAlmostEqual(e.ra, 42.050833, places=5)
        self.assertFalse(any("sim-script" in u or "api.object" in u or "exoplanetarchive" in u for u in r.calls))

    def test_simbad_still_wins_for_a_name_it_knows(self):
        # a J-name SIMBAD knows keeps SIMBAD's answer (its V and type): the catalog path is only a fallback
        self.route([(["sim-script"], "targets_simbad_ngc7789.txt"), (["api.object"], "targets_vsx_none.json"),
                    (["B/vsx"], VIZ_VSX_EMPTY), (["exoplanetarchive"], EMPTY_NEA)])
        with self.assertRaises(T.NeedsMode) as cm:
            T.add_target("APASS J024812.2+505255")
        self.assertEqual(cm.exception.source, "SIMBAD")

    def test_unknown_name_message(self):
        self.route(not_known())
        with self.assertRaises(T.NotFound) as cm:
            T.add_target("nosuchthing 12345")
        m = cm.exception.message
        self.assertIn("Check the spelling", m)
        self.assertIn("Gaia DR3", m)
        self.assertIn("RA and Dec", m)


if __name__ == "__main__":
    unittest.main()
