"""SHOBS-SCHED credits: the copyright line, how to cite SCHED, and every catalog, service, design and library it
uses, with the acknowledgement each source asks for (the Credits and sources page; same layout as SHOBS-P's)."""
from __future__ import annotations

COPYRIGHT = "© 2026 Shiloh Hill Observatory"
LICENSE_LINE = ("SHOBS-SCHED is free software under the GNU General Public License, version 3 or later; it comes "
                "with NO WARRANTY. See the LICENSE file.")
# The status-bar line (as SHOBS-P's): copyright, what it is built on, its data, and where the full list is.
STATUS_LINE = ("© Shiloh Hill Observatory    Data: NASA Exoplanet Archive, AAVSO VSX, CDS (VizieR, SIMBAD), "
               "Open-Meteo, ExoClock, ExoFOP, APASS    Night plot after TAPIR    Full list: Credits and sources")

# SCHED's Zenodo concept DOI (all versions; resolves to the newest) and an ASCL ID once it has one; the Credits
# page shows "How to cite" only when one is set. 1.5.0: same citation form as SHOBS-P, -FLUX and -DATA
# ("…, version X, Zenodo, doi:… (all versions)").
CITATION_DOI = "10.5281/zenodo.23674791"
ASCL_ID = ""


def citation_text(version: str) -> str:
    """How to cite SHOBS-SCHED, or "" while it has no DOI / ASCL entry."""
    if not (CITATION_DOI or ASCL_ID):
        return ""
    where = ", ".join(x for x in (f"Zenodo, doi:{CITATION_DOI} (all versions)" if CITATION_DOI else "",
                                  f"ascl:{ASCL_ID}" if ASCL_ID else "") if x)
    return (f"Armbrust, J. W., and Shiloh Hill Observatory, SHOBS-SCHED: Shiloh Hill Observatory Photometry Scheduler, "
            f"version {version}, {where}")


# (section, [(name, used for, citation / acknowledgement, web address)])
CREDITS = [
    ("Catalogs and services", [
        ("NASA Exoplanet Archive", "Transit targets: period, mid-transit time (the most precise published "
         "ephemeris), duration, depth and host star; the transit catalog behind Find suggested transits; a star's "
         "known planets for no-transit windows (TAP service).",
         "\"This research has made use of the NASA Exoplanet Archive, which is operated by the California Institute "
         "of Technology, under contract with the National Aeronautics and Space Administration under the Exoplanet "
         "Exploration Program.\" Akeson, R. L. et al. 2013, PASP 125, 989.",
         "https://exoplanetarchive.ipac.caltech.edu"),
        ("AAVSO VSX", "Variable-star targets: type, period, epoch and range; the stars offered by Find suggested "
         "variables.",
         "Watson, C. L., Henden, A. A. & Price, A. 2006, Society for Astronomical Sciences Annual Symposium 25, 47.",
         "https://vsx.aavso.org"),
        ("VizieR (CDS)", "Access to VSX (catalog B/vsx) when VSX itself does not answer, and for the variable "
         "search (at CDS, or its mirrors at the CfA and IDIA, Cape Town).",
         "\"This research has made use of the VizieR catalogue access tool, CDS, Strasbourg Astronomical "
         "Observatory, France (DOI : 10.26093/cds/vizier).\" Ochsenbein, F. et al. 2000, A&AS 143, 23.",
         "https://vizier.cds.unistra.fr"),
        ("SIMBAD (CDS)", "Positions and V magnitudes of stars added by name (campaigns and other targets), at "
         "CDS or its mirror at IDIA, Cape Town.",
         "\"This research has made use of the SIMBAD database, CDS, Strasbourg Astronomical Observatory, France.\" "
         "Wenger, M. et al. 2000, A&AS 143, 9.", "https://simbad.cds.unistra.fr"),
        ("ExoClock", "The optional ExoClock priorities (Alert, High, Medium, Low) in Find suggested transits, and "
         "the ephemeris of an ExoClock planet the NASA Exoplanet Archive does not list.",
         "Kokori, A. et al. 2021, Experimental Astronomy 53, 547 (ExoClock I); Kokori, A. et al. 2022, ApJS 258, 40 "
         "(ExoClock II); Kokori, A. et al. 2023, ApJS 265, 4 (ExoClock III).", "https://www.exoclock.space"),
        ("ExoFOP-TESS", "The optional ExoFOP SG1 priorities in Find suggested transits (the TOI table), and the "
         "ephemeris, depth and duration of TESS planet candidates (TOIs) not yet in the NASA Exoplanet Archive.",
         "\"This research has made use of the Exoplanet Follow-up Observation Program (ExoFOP; DOI: "
         "10.26134/ExoFOP5) website, which is operated by the California Institute of Technology, under contract "
         "with the National Aeronautics and Space Administration under the Exoplanet Exploration Program.\"",
         "https://exofop.ipac.caltech.edu/tess"),
        ("APASS DR9 (via VizieR)", "The comp check in a target's Edit window (Check comps: stars near the target's "
         "V and B−V), and Build schedule's comp step (the likely comps whose peaks the exposure must protect, for "
         "targets with no saved check; 1.4.1), and the V of a star added by its Gaia number, a name with its "
         "position, or a typed position (1.5.0).",
         "\"This research was made possible through the use of the AAVSO Photometric All-Sky Survey (APASS), funded "
         "by the Robert Martin Ayers Sciences Fund and NSF AST-1412587.\" Henden, A. A. et al. 2016, VizieR On-line "
         "Data Catalog II/336.", "https://www.aavso.org/apass"),
        ("Gaia DR3 and DR2 (via VizieR)", "The position of a star added by its Gaia DR3 or DR2 source number, for "
         "stars SIMBAD does not list (1.5.0).",
         "\"This work has made use of data from the European Space Agency (ESA) mission Gaia "
         "(https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium (DPAC, "
         "https://www.cosmos.esa.int/web/gaia/dpac/consortium). Funding for the DPAC has been provided by national "
         "institutions, in particular the institutions participating in the Gaia Multilateral Agreement.\" Gaia "
         "Collaboration, Vallenari, A. et al. 2023, A&A 674, A1 (DR3); Gaia Collaboration, Brown, A. G. A. et al. "
         "2018, A&A 616, A1 (DR2).", "https://www.cosmos.esa.int/gaia"),
        ("Open-Meteo", "Hourly cloud cover, temperature, dew point and wind for each planned night (the weather "
         "strip and the dew onset).",
         "Weather data by Open-Meteo.com, licensed under CC BY 4.0. Zippenfenig, P. 2023, Open-Meteo.com Weather "
         "API, Zenodo, doi:10.5281/zenodo.7970649.", "https://open-meteo.com"),
    ]),
    ("Design and code", [
        ("TAPIR", "The design of the night plot (airmass and elevation, twilight bands with their times, the Moon "
         "line by phase, the transit band).",
         "Jensen, E. 2013, \"Tapir: A web interface for transit/eclipse observability\", Astrophysics Source Code "
         "Library, ascl:1306.007 (GPL-3).", "https://github.com/elnjensen/Tapir"),
        ("SHOBS-FLUX", "The instrument profiles (zero point, extinction, sky, seeing, scintillation, read noise, "
         "gain, linear limit, overhead) behind the exposure by S/N, read through the shared shobs_profile.py; SCHED "
         "only reads them and works without them.",
         "Armbrust, J. W., and Shiloh Hill Observatory, SHOBS-FLUX: Shiloh Hill Observatory Optical System "
         "Characterization, Zenodo, doi:10.5281/zenodo.24115980 (all versions).",
         "https://github.com/SHOBS-S/SHOBS-FLUX"),
        ("SHOBS-DATA", "1.5.0: the mark window's Lights folder is filled in from SHOBS-DATA's library (its night "
         "folders), read through the shared shobs_data_link.py; SCHED only reads it and works without it.",
         "Armbrust, J. W., and Shiloh Hill Observatory, SHOBS-DATA: Shiloh Hill Observatory Data Ingest and "
         "Library, Zenodo, doi:10.5281/zenodo.24841136 (all versions).", "https://github.com/SHOBS-S/SHOBS-DATA"),
        ("SHOBS-P", "SCHED's sky arithmetic (Sun, Moon, twilight, altitude, meridian, the most precise ephemeris) "
         "started from the transit planner of SHOBS-P before 2.3.0; SCHED reads SHOBS-P's settings when SHOBS-P is installed.",
         "Armbrust, J. W., and Shiloh Hill Observatory, SHOBS-P: Shiloh Hill Observatory Photometry, Zenodo, "
         "doi:10.5281/zenodo.23417063 (all versions).", "https://github.com/SHOBS-S/SHOBS-P"),
    ]),
    ("Libraries", [
        ("Python and Tk", "The program and its windows.", "Python Software Foundation.", "https://www.python.org"),
        ("NumPy", "Array math throughout.", "Harris, C. R. et al. 2020, Nature 585, 357.", "https://numpy.org"),
        ("Matplotlib", "The night plot on the Schedule page and on the printed plan card.",
         "Hunter, J. D. 2007, Computing in Science & Engineering 9, 90.", "https://matplotlib.org"),
        ("tzdata (IANA Time Zone Database)", "The site's time zone and its daylight-saving changes on every "
         "computer.", "The IANA Time Zone Database.", "https://www.iana.org/time-zones"),
    ]),
    ("Methods", [
        ("Sun and Moon positions", "Twilight, darkness, Moon rise and set, Moon distance.",
         "The Astronomical Almanac's low-precision formulas (Sun ~0.01°, Moon ~0.3°).", ""),
        ("Moonlit sky brightness", "The Moon penalty for suggested transits, the exposure estimate and the S/N.",
         "Krisciunas, K. & Schaefer, B. E. 1991, PASP 103, 1033.", ""),
        ("Scintillation", "The scintillation part of the noise budget (exposure by S/N).",
         "Young, A. T. 1967, AJ 72, 747; Osborn, J. et al. 2015, MNRAS 452, 1707 (modified Young approximation, as "
         "SHOBS-P and SHOBS-FLUX).", ""),
        ("A Sun-like star's colors", "Carrying a target's V into another band for the S/N (red or blue channel, "
         "B, R, I, Sloan) when the profile has a zero point there.",
         "Willmer, C. N. A. 2018, ApJS 236, 47 (the Sun's absolute magnitudes).", ""),
        ("Precession", "J2000 positions to the equator of date for meridian times.",
         "Lieske, J. H. et al. 1977, A&A 58, 1 (IAU 1976 precession).", ""),
        ("Transit timing uncertainty", "The predicted mid-transit uncertainty from the ephemeris errors, and the "
         "choice of the most precise published ephemeris.", "As SHOBS-P (propagated period and epoch errors).", ""),
    ]),
]


def credits_text() -> str:
    """The whole list as plain text (the page's text box and Save credits as text)."""
    lines = []
    for section, items in CREDITS:
        lines.append(section.upper())
        lines.append("")
        for name, use, cite, url in items:
            lines.append(name)
            lines.append(f"  Used for: {use}")
            lines.append(f"  {cite}")
            if url:
                lines.append(f"  {url}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"
