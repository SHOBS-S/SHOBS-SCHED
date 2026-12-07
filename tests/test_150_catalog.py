"""1.5.0 run-through (7 Dec 2026): a real star SIMBAD does not list can be added by its Gaia DR3 / EDR3 / DR2
number, by a name with its position in it (APASS J…, 2MASS J…, ZTF J…) or by a typed RA and Dec. John's S033 (Gaia
DR3 440531844915790208 = APASS J024812.2+505255) was refused with "Check the spelling" although the name was right.
The Fable check of the first version (150fable_REVIEW_catalog_add.md, M1-M4, m1-m8, n1-n8) is covered here too."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import targets as T  # noqa: E402
from test_targets import Base, DOWN, EMPTY_NEA  # noqa: E402

# Gaia DR3 at VizieR, 7 Dec 2026: J2000 columns and the epoch-2016 place
GAIA_S033 = b"RAJ2000,DEJ2000,RA_ICRS,DE_ICRS\n42.05079128831,50.88188048332,42.05079296091,50.88187292000\n"
GAIA_NONE = b"RAJ2000,DEJ2000,RA_ICRS,DE_ICRS\n"
ASU_GAIA_EMPTY = (b"#Column\tRAJ2000\t(F15.11)\tRight ascension\t[ucd=pos.eq.ra;meta.main]\n"
                  b"#Column\tDEJ2000\t(F15.11)\tDeclination\t[ucd=pos.eq.dec;meta.main]\n")
ASU_GAIA_S033 = ASU_GAIA_EMPTY + (b"RAJ2000\tDEJ2000\tRA_ICRS\tDE_ICRS\n deg\t deg\t deg\t deg\n"
                                  b"---------------\t---------------\t---------------\t---------------\n"
                                  b" 42.05079128831\t 50.88188048332\t042.05079296091\t+50.88187292000\n")
APASS_S033 = b"RAJ2000,DEJ2000,Vmag\n42.050800,50.881900,13.437\n"
APASS_FAR = b"RAJ2000,DEJ2000,Vmag\n42.052500,50.881900,11.2\n"     # 4 arcsec away: another star
VIZ_VSX_EMPTY = b'Name,OID,Type\n'
S033_GAIA = "Gaia DR3 440531844915790208"


def not_known(simbad="targets_simbad_none.txt"):
    """Every name service answers 'no such name' (planet, VSX, VizieR VSX, SIMBAD, the Archive's host)."""
    return [
        (["api.object"], "targets_vsx_none.json"),
        (["B/vsx"], VIZ_VSX_EMPTY),
        (["sim-script"], simbad),
        (["exoplanetarchive"], EMPTY_NEA),
    ]


class TestParse(unittest.TestCase):
    def test_typed_positions(self):
        for text in ("02 48 12.2 +50 52 55", "02:48:12.2 +50:52:55", "02h48m12.2s +50d52m55s", "2 48 12.2, 50 52 55",
                     "02H48M12.2S +50D52M55S", "02h48m12.2s +50°52′55″", "02 48 12.2 +50°52'55\""):
            got = T.parse_typed_position(text)
            self.assertIsNotNone(got, text)
            self.assertAlmostEqual(got[0], 42.050833, places=5, msg=text)
            self.assertAlmostEqual(got[1], 50.881944, places=5, msg=text)
        self.assertEqual(T.parse_typed_position("42.0508 +50.8819"), (42.0508, 50.8819))
        self.assertEqual(T.parse_typed_position("42d +50.8819d"), (42.0, 50.8819))
        ra, dec = T.parse_typed_position("2.8034h +50.8819")              # Fable M4: an RA marked h is in hours
        self.assertAlmostEqual(ra, 42.051, places=6)
        for minus in ("-", "−", "–"):                           # Fable m1: Unicode minus keeps its sign
            self.assertAlmostEqual(T.parse_typed_position(f"02 48 12.2 {minus}05 52 55")[1], -5.881944, places=5)
        self.assertAlmostEqual(T.parse_typed_position("02 48 12.2 -00 30 00")[1], -0.5)

    def test_not_positions(self):
        for text in ("DY Peg", "WASP-12 b", "HD 219134", "12 34", "V1441 Her", "TOI-2046 b", "TOI-2046.01", "NGC 7789",
                     "", "25 00 00 +10 00 00", "10.5 +95.0", "BD+50 1234", "TYC 3308-462-1", "HIP 12345", "51 Peg",
                     "3C 273", "M 31", "10d 03m 03s +50 52 55",                # RA in degrees with marks: refused
                     "02 48 12.2 +50h52m55s", "1.5 2m", "02 48 60 +50 52 55", "02 48 12.2 +50 52"):
            self.assertIsNone(T.parse_typed_position(text), text)
        for text in ("12 34", "25 00 00 +10 00 00", "02 48 60 +50 52 55", "10d 03m 03s +50 52 55", "02 48 12.2 +50 52"):
            self.assertTrue(T.position_shaped(text), text)
        for text in ("DY Peg", "HD 219134", "51 Peg", "3C 273", "1234"):
            self.assertFalse(T.position_shaped(text), text)

    def test_jnames(self):
        cat, ra, dec = T._jname_position("APASS J024812.2+505255")
        self.assertEqual(cat, "APASS")
        self.assertAlmostEqual(ra, (2 + 48 / 60 + 12.25 / 3600) * 15, places=7)   # centred: half the last digit
        self.assertAlmostEqual(dec, 50 + 52 / 60 + 55.5 / 3600, places=7)
        cat, ra, dec = T._jname_position("2MASS J02481220+5052548")       # decimals without the point
        self.assertEqual(cat, "2MASS")
        self.assertAlmostEqual(ra, (2 + 48 / 60 + 12.205 / 3600) * 15, places=7)
        self.assertAlmostEqual(dec, 50 + 52 / 60 + 54.85 / 3600, places=7)
        self.assertEqual(T._jname_position("ASASSN-V J053532.71+213452.1")[0], "ASASSN-V")
        self.assertEqual(T._jname_position("ZTF J170716.17+561320.8")[0], "ZTF")
        self.assertLess(T._jname_position("APASS J024812.2−505255")[2], 0)    # Fable m1
        for name in ("DY Peg", "WASP-12 b", "Kepler-10 b", "HAT-P-32 b", "V1441 Her", "J1",
                     "APASS J029912.2+509955", "APASS J244812.2+505255", "APASS J024812.2+915255"):   # Fable m4
            self.assertIsNone(T._jname_position(name), name)

    def test_jstamp(self):
        self.assertEqual(T._jstamp(42.0508333333, 50.8819444444), "024812.2+505255")
        self.assertEqual(T._jstamp(0.0, -0.5), "000000.0-003000")


class TestCatalogStar(Base):
    def setUp(self):
        super().setUp()
        T._CDS_DOWN.update(at=None, why="")

    def tearDown(self):
        T._CDS_DOWN.update(at=None, why="")
        super().tearDown()

    def test_s033_by_gaia_number(self):
        r = self.route([(["gaiadr3"], GAIA_S033), (["apass9"], APASS_S033)] + not_known())
        with self.assertRaises(T.NeedsMode) as cm:
            T.add_target(S033_GAIA)
        e = cm.exception
        self.assertEqual(e.name, S033_GAIA)
        self.assertAlmostEqual(e.ra, 42.05079128831, places=9)          # Fable n1: the J2000 columns
        self.assertAlmostEqual(e.dec, 50.88188048332, places=9)
        self.assertEqual(e.vmag, 13.44)
        self.assertEqual((e.via, e.source, e.note), ("Gaia", "Gaia DR3", ""))   # Fable n7: no repeated note
        self.assertEqual(e.lead, f"{S033_GAIA} is not in SIMBAD; its position is from Gaia DR3 (VizieR).")  # M1
        self.assertTrue(any("sim-script" in u for u in r.calls))        # SIMBAD is still asked first

    def test_saved_copy(self):
        """Fable m6: a Gaia answer is saved; a repeat add with VizieR down uses it and says so."""
        self.route([(["gaiadr3"], GAIA_S033), (["apass9"], APASS_S033)] + not_known())
        with self.assertRaises(T.NeedsMode):
            T.add_target(S033_GAIA)
        self.route([(["gaiadr3"], DOWN), (["apass9"], DOWN)] + not_known())
        with self.assertRaises(T.NeedsMode) as cm:
            T.add_target(S033_GAIA)
        self.assertAlmostEqual(cm.exception.ra, 42.05079128831, places=9)
        self.assertIsNone(cm.exception.vmag)

    def test_edr3_bare_and_lowercase(self):
        for typed in ("gaia edr3 440531844915790208", "Gaia 440531844915790208", "gaia dr3 440531844915790208"):
            self.route([(["gaiadr3"], GAIA_S033), (["apass9"], APASS_S033)] + not_known())
            with self.assertRaises(T.NeedsMode) as cm:
                T.add_target(typed)
            self.assertEqual((cm.exception.source, cm.exception.name), ("Gaia DR3", S033_GAIA), typed)

    def test_dr2(self):
        self.route([(["gaia2"], GAIA_S033), (["apass9"], APASS_S033)] + not_known())
        with self.assertRaises(T.NeedsMode) as cm:
            T.add_target("Gaia DR2 440531844915790208")
        self.assertEqual(cm.exception.source, "Gaia DR2")

    def test_gaia_number_gaia_does_not_have(self):
        self.route([(["gaiadr3"], GAIA_NONE)] + not_known())
        with self.assertRaises(T.NotFound) as cm:
            T.add_target("Gaia DR3 12345678")
        self.assertEqual(cm.exception.message, "Gaia DR3 has no source 12345678. Check the number.")   # Fable n6

    def test_gaia_down_is_not_not_found(self):
        self.route([(["gaiadr3"], DOWN)] + not_known())
        with self.assertRaises(T.LookupError_) as cm:
            T.add_target(S033_GAIA)
        self.assertNotIsInstance(cm.exception, T.NotFound)
        self.assertIn("Gaia at VizieR did not answer", cm.exception.message)

    def test_mirror_empty_is_not_not_found(self):
        """Fable M3: TAP down, the CDS's ASU down, a mirror answers empty (their DR2 copy is empty for every star):
        not proof the source does not exist."""
        self.route([(["tapvizier"], DOWN), (["vizier.cds.unistra.fr"], DOWN), (["gaia2"], ASU_GAIA_EMPTY)]
                   + not_known())
        with self.assertRaises(T.LookupError_) as cm:
            T.add_target("Gaia DR2 4472832130942575872")
        self.assertNotIsInstance(cm.exception, T.NotFound)
        self.assertIn("mirrors", cm.exception.message)

    def test_mirror_with_rows_is_used(self):
        self.route([(["tapvizier"], DOWN), (["vizier.cds.unistra.fr"], DOWN), (["gaiadr3"], ASU_GAIA_S033),
                    (["apass9"], DOWN)] + not_known())
        with self.assertRaises(T.NeedsMode) as cm:
            T.add_target(S033_GAIA)
        self.assertAlmostEqual(cm.exception.ra, 42.05079128831, places=9)

    def test_cds_asu_empty_is_final(self):
        self.route([(["tapvizier"], DOWN), (["vizier.cds.unistra.fr", "gaiadr3"], ASU_GAIA_EMPTY)] + not_known())
        with self.assertRaises(T.NotFound) as cm:
            T.add_target("Gaia DR3 12345678")
        self.assertIn("has no source", cm.exception.message)

    def test_simbad_down_says_so(self):
        """Fable M2: SIMBAD (both servers) down + a J-name or Gaia number: added from its name / Gaia, and both the
        window and the result line say SIMBAD did not answer (never 'is not in SIMBAD')."""
        self.route([(["gaiadr3"], GAIA_S033), (["apass9"], APASS_S033)] + not_known(simbad=DOWN))
        with self.assertRaises(T.NeedsMode) as cm:
            T.add_target(S033_GAIA)
        e = cm.exception
        self.assertEqual(e.lead, f"SIMBAD did not answer, so {S033_GAIA}'s position is from Gaia DR3 (VizieR).")
        self.assertIn("SIMBAD did not answer", e.note)
        self.route([(["apass9"], APASS_S033)] + not_known(simbad=DOWN))
        with self.assertRaises(T.NeedsMode) as cm:
            T.add_target("2MASS J02481220+5052548")
        self.assertTrue(cm.exception.lead.startswith("SIMBAD did not answer, so 2MASS J02481220+5052548's position"))
        self.assertNotIn("not in SIMBAD", cm.exception.lead)

    def test_archive_down_still_adds_with_a_note(self):
        """Fable m5: the Archive down + a J-name: added (as a typed position would be), the note says so."""
        self.route([(["apass9"], APASS_S033), (["exoplanetarchive"], DOWN), (["api.object"], "targets_vsx_none.json"),
                    (["B/vsx"], VIZ_VSX_EMPTY), (["sim-script"], "targets_simbad_none.txt")])
        with self.assertRaises(T.NeedsMode) as cm:
            T.add_target("APASS J024812.2+505255")
        self.assertIn("NASA Exoplanet Archive did not answer", cm.exception.note)

    def test_apass_name(self):
        self.route([(["apass9"], APASS_S033)] + not_known())
        with self.assertRaises(T.NeedsMode) as cm:
            T.add_target("APASS J024812.2+505255")
        e = cm.exception
        self.assertEqual((e.name, e.via, e.source, e.vmag), ("APASS J024812.2+505255", "name", "APASS name", 13.44))
        self.assertEqual(e.lead, "APASS J024812.2+505255 is not in SIMBAD; its position is read from its name.")

    def test_bare_jname_source(self):
        self.route([(["apass9"], APASS_S033)] + not_known())
        with self.assertRaises(T.NeedsMode) as cm:
            T.add_target("J024812.2+505255")
        self.assertEqual(cm.exception.source, "J-name")                   # Fable n3

    def test_v_only_from_the_star_itself(self):
        self.route([(["apass9"], APASS_FAR)] + not_known())
        with self.assertRaises(T.NeedsMode) as cm:
            T.add_target("APASS J024812.2+505255")
        self.assertIsNone(cm.exception.vmag)

    def test_v_across_ra_zero(self):
        self.route([(["apass9"], b"RAJ2000,DEJ2000,Vmag\n0.000100,10.000000,12.5\n")])
        self.assertEqual(T._apass_v_at(359.9999, 10.0), 12.5)              # Fable n4

    def test_v_lookup_is_quick(self):
        seen = []
        orig = T.http_get

        def slow(url, timeout=30):
            seen.append(getattr(T._QUICK, "cap", None))      # the cap the real http_get applies
            raise DOWN
        T.http_get = slow
        try:
            self.assertIsNone(T._apass_v_at(42.05, 50.88))
        finally:
            T.http_get = orig
        self.assertTrue(seen and all(c is not None and c <= T.CATALOG_V_TIMEOUT_S for c in seen), seen)    # Fable m7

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
        self.assertEqual((e.name, e.via, e.source, e.note), ("J024812.2+505255", "typed", "typed position", ""))
        self.assertEqual(e.lead, "Using the position you typed (J024812.2+505255).")   # Fable M2: no "not in SIMBAD"
        self.assertAlmostEqual(e.ra, 42.050833, places=5)
        self.assertFalse(any("sim-script" in u or "api.object" in u or "exoplanetarchive" in u for u in r.calls))

    def test_position_shaped_but_unusable(self):
        r = self.route([])
        for text in ("24 00 00 +10 00 00", "02 48 12.2 +95 00 00", "10d 03m 03s +50 52 55"):
            with self.assertRaises(T.NotFound) as cm:
                T.add_target(text)
            self.assertIn("reads as a position", cm.exception.message, text)     # Fable m3: no name services
        self.assertEqual(r.calls, [])

    def test_simbad_still_wins_for_a_name_it_knows(self):
        # a J-name SIMBAD knows keeps SIMBAD's answer (its V and type): the catalog path is only a fallback
        self.route([(["sim-script"], "targets_simbad_ngc7789.txt"), (["api.object"], "targets_vsx_none.json"),
                    (["B/vsx"], VIZ_VSX_EMPTY), (["exoplanetarchive"], EMPTY_NEA)])
        with self.assertRaises(T.NeedsMode) as cm:
            T.add_target("APASS J024812.2+505255")
        self.assertEqual(cm.exception.source, "SIMBAD")
        self.assertEqual(cm.exception.lead, "")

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
