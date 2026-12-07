# 9. Credits and citing

SHOBS-SCHED stands on other people's work: catalogs and online services, a published plot design, Python libraries
and published methods. When you publish results from nights planned with it, please credit the sources your work
used.

## The Credits and sources page

1. Click **Credits and sources** near the bottom of the sidebar. It is not a step: **Back** returns you to the page
   you came from.
2. At the top: **SHOBS-SCHED 1.5.0 © 2026 Shiloh Hill Observatory**, the license line, and **How to cite
   SHOBS-SCHED** with the citation and a **Copy** button (see "How to cite SHOBS-SCHED" below).
3. Below that, the full list, in four parts:
   - **CATALOGS AND SERVICES**: the NASA Exoplanet Archive, AAVSO VSX, VizieR (CDS), SIMBAD (CDS), ExoClock,
     ExoFOP-TESS, **APASS DR9 (via VizieR)**, **Gaia DR3 and DR2 (via VizieR)** and Open-Meteo. The VizieR and SIMBAD entries also name the mirrors
     SHOBS-SCHED asks when CDS does not answer: VizieR's at the CfA and at IDIA (Cape Town), and SIMBAD's at IDIA.
     ExoClock and ExoFOP-TESS give the optional priorities of **Find suggested transits…** (chapter 5). APASS (new
     in 1.4.0) answers **Check comps** in a target's Edit dialog and, since 1.4.1, **Build schedule**'s comp step for
     targets with no saved comp check (the stars whose peaks the exposure must protect), and since 1.5.0 the V of a
     star added by its Gaia number, a name with its position or a typed position. Gaia (new in 1.5.0) gives the
     position of a star added by its Gaia DR3 or DR2 number (chapter 5).
   - **DESIGN AND CODE**: TAPIR (the night plot's design), **SHOBS-FLUX** (new in 1.4.0: the instrument profiles
     behind the exposure by S/N, which SHOBS-SCHED only reads), **SHOBS-DATA** (new in 1.5.0: its library fills in
     the mark window's Lights folder, read only) and SHOBS-P (where SHOBS-SCHED's sky arithmetic started). Since 1.5.0
     all three are cited by their Zenodo concept DOIs, in the same form as SHOBS-SCHED's own.
   - **LIBRARIES**: Python and Tk, NumPy, Matplotlib, and tzdata (the IANA Time Zone Database).
   - **METHODS**: the Sun and Moon positions (the Astronomical Almanac's low-precision formulas), the moonlit sky
     brightness (Krisciunas & Schaefer 1991; now also used for the S/N), **Scintillation** (Young 1967; Osborn et al.
     2015, new in 1.4.0: the scintillation part of the noise budget), **A Sun-like star's colors** (Willmer 2018, new
     in 1.4.0: carrying a target's V into another band), precession (IAU 1976, for meridian times), and the
     transit-timing uncertainty.

   For each source the page says what SHOBS-SCHED uses it for and gives the reference. Sentences in quotes are the
   acknowledgements each source asks for, in its own words.
4. To keep a copy, click **Save credits as text…**. It offers `SHOBS-SCHED_credits.txt` in your Downloads folder.
5. At the bottom of the page, beside **Back**, is one tick box: **Check for new versions at start (asks GitHub
   once a day; never downloads anything)**. It is on by default. With it on, SHOBS-SCHED asks GitHub once a day
   whether a newer version is out and says so on the status strip (chapter 2, "Updating to a new version"). The
   tick is saved as soon as you change it; unticking clears a note already on the strip. (Before 1.5.0 this tick
   was on the Setup page; it is in the same place in every SHOBS program now.)

![The Credits and sources page: "SHOBS-SCHED 1.5.0 © 2026 Shiloh Hill Observatory", the license line, How to cite SHOBS-SCHED with its Copy button, the list of catalogs (with APASS DR9, whose Used for line now names the V of a star added by its Gaia number or position, and the new Gaia DR3 and DR2 entry with ESA's acknowledgement), design and code (with SHOBS-FLUX and SHOBS-DATA), libraries and methods, and at the bottom Save credits as text…, the Check for new versions at start tick and Back](img/09-credits-page.png)

The saved text starts with the same citation (*How to cite SHOBS-SCHED:*) before the list.

The second line of the status strip is a short version of the same credits, always on screen (it names the main
data sources: the NASA Exoplanet Archive, AAVSO VSX, CDS (VizieR, SIMBAD), Open-Meteo, ExoClock, ExoFOP and
APASS).

## The night plot and TAPIR

The Schedule page's night plot follows the design of the airmass plot in **TAPIR** (`plot_airmass.cgi`) by Eric
Jensen, Swarthmore College: Jensen, E. 2013, *Tapir: A web interface for transit/eclipse observability*,
Astrophysics Source Code Library, [ascl:1306.007](https://ascl.net/1306.007);
<https://github.com/elnjensen/Tapir> (GPL-3). The ideas taken from it: airmass and elevation axes, twilight
shading with the times across the top, the nautical-twilight ± 1.5 h time span, and the Moon's line growing with its
phase. SHOBS-SCHED's plot is its own code (Matplotlib); no TAPIR code is copied.

## What to include in a paper or article

A plan is not a result, so most work needs only the sources of the *data* you report, credited through SHOBS-P or
your reduction program. When the planning itself matters to your work (for example a transit timing from a planet
SHOBS-SCHED suggested, or an ephemeris it chose), include:

- the **NASA Exoplanet Archive** for planet ephemerides and the transit catalog;
- **AAVSO VSX** (and **VizieR**) for variable-star elements and suggestions;
- **SIMBAD** for positions of stars added by name;
- **ExoClock** when you used its priorities, or a planet came from its list: Kokori, A. et al. 2021, Experimental
  Astronomy 53, 547 (ExoClock I); Kokori, A. et al. 2022, ApJS 258, 40 (ExoClock II); Kokori, A. et al. 2023, ApJS
  265, 4 (ExoClock III);
- **APASS** when you chose comparison stars with **Check comps**: Henden, A. A. et al. 2016, VizieR On-line Data
  Catalog II/336, with the acknowledgement it asks for: *"This research was made possible through the use of the
  AAVSO Photometric All-Sky Survey (APASS), funded by the Robert Martin Ayers Sciences Fund and NSF AST-1412587."*
- **ExoFOP-TESS** when you used its SG1 priorities, or observed a TESS candidate (TOI) from its table, with the
  acknowledgement it asks for: *"This research has made use of the Exoplanet Follow-up Observation Program (ExoFOP;
  DOI: 10.26134/ExoFOP5) website, which is operated by the California Institute of Technology, under contract with
  the National Aeronautics and Space Administration under the Exoplanet Exploration Program."*

A mirror serves the same CDS data, so a lookup answered by the CfA or IDIA mirror is credited to VizieR or SIMBAD as
usual.

When in doubt, include the saved credits text in an appendix or data note.

## How to cite SHOBS-SCHED

SHOBS-SCHED is archived on Zenodo, with the DOI **10.5281/zenodo.23674791** (<https://doi.org/10.5281/zenodo.23674791>).
This is the *concept* DOI: it stands for all versions of SHOBS-SCHED and always leads to the newest one, so it stays
right however often the program is updated. Cite it with the version you used.

The **How to cite SHOBS-SCHED** section at the top of the Credits and sources page gives the citation, ready to
paste; press **Copy** to put it on the clipboard (*✔ Citation copied to the clipboard.*). For 1.5.0 it reads:

*Armbrust, J. W., and Shiloh Hill Observatory, SHOBS-SCHED: Shiloh Hill Observatory Photometry Scheduler, version
1.5.0, Zenodo, doi:10.5281/zenodo.23674791 (all versions)*

The *(all versions)* at the end (new in 1.5.0) says the DOI is the concept DOI; SHOBS-P, SHOBS-FLUX and SHOBS-DATA
cite themselves and each other the same way.

The version in it is always the one you are running (it is also at the bottom of the sidebar).

The program folder also has a **CITATION.cff** file, the standard citation file that GitHub and reference managers
read. It holds the same details: title, version, the date of the release, authors (John W. Armbrust and Shiloh
Hill Observatory), the license, the code's home (<https://github.com/SHOBS-S/SHOBS-SCHED>) and the DOI.

For a reference list in BibTeX, for example:

```bibtex
@software{shobs_sched,
  author    = {Armbrust, John W. and {Shiloh Hill Observatory}},
  title     = {{SHOBS-SCHED: Shiloh Hill Observatory Photometry Scheduler}},
  version   = {1.5.0},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.23674791},
  url       = {https://doi.org/10.5281/zenodo.23674791}
}
```

SHOBS-SCHED has no ASCL entry yet.

SHOBS-P, the sister program, is archived on Zenodo under its concept DOI **10.5281/zenodo.23417063**
(<https://doi.org/10.5281/zenodo.23417063>), which, like SHOBS-SCHED's, stands for all its versions and leads to the
newest. (Before 1.4.0 the credits named an older record of one SHOBS-P version.) The Credits and sources page cites
it as *Armbrust, J. W., and Shiloh Hill Observatory, SHOBS-P: Shiloh Hill Observatory Photometry, Zenodo,
doi:10.5281/zenodo.23417063 (all versions).* SHOBS-FLUX is cited the same way, by its concept DOI
**10.5281/zenodo.24115980** (*…, SHOBS-FLUX: Shiloh Hill Observatory Optical System Characterization, Zenodo,
doi:10.5281/zenodo.24115980 (all versions).*).

## License

SHOBS-SCHED is free software under the GNU General Public License, version 3 or later. You may use it, share it and
change it under that license's terms. It comes with no warranty. The full text is in the **LICENSE** file in the
program folder.

## How SHOBS-SCHED was made

SHOBS-SCHED was designed at Shiloh Hill Observatory and checked against the observatory's own hand-made plans (the
self-test still compares it with one of those weeks). Most of the code was written with the help of an AI assistant
(Anthropic's Claude), working to the observatory's specifications.

Bug reports, questions and ideas are welcome, as GitHub Issues at
<https://github.com/SHOBS-S/SHOBS-SCHED/issues> (see [10. Troubleshooting](10-troubleshooting.md), "Reporting a
problem").

---

Previous: [8. The busy bar and messages](08-busy-bar-and-messages.md) · Next: [10. Troubleshooting](10-troubleshooting.md)
