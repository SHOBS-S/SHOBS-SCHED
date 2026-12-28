# SHOBS-SCHED — Shiloh Hill Observatory Photometry Scheduler

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23674791.svg)](https://doi.org/10.5281/zenodo.23674791)

SHOBS-SCHED plans each night's **photometry** — **transits**, **variable stars** and **campaigns** (stars or fields
you visit on many nights) — for tonight (the default) or up to seven nights ahead (the Nights setting, shared by the
Targets and Schedule pages), and exports each night for ASIAIR or NINA (a target file to import) plus a printable
plan card.

It is a *photometry* scheduler: it knows about transit baselines, timed minima and maxima, saturation
and the camera's linear limit, defocus, and campaign goals. It is not meant for deep-sky imaging plans (hours of
integration per filter on a nebula or galaxy); general imaging planners do that job better.

It works on its own. If [SHOBS-P](https://github.com/SHOBS-S/SHOBS-P) is installed on the same computer,
SHOBS-SCHED reads its site and equipment settings so you type them once (it never changes SHOBS-P's files). A
SHOBS-FLUX instrument profile, if there is one, makes the exposure-by-S/N verdict a measured one (it is read only).

## What it does

1. **Setup** — your site (latitude, longitude, elevation, time zone), optics and camera, mount (German equatorial
   with meridian flips, or alt-az), minimum altitude, maximum airmass, darkness, the horizon profile from a site
   survey, the weather source, and the filters the Find buttons use (host V range, transit depth, baseline,
   Moon-brightened sky) with the exposures your dark library already covers.
2. **Targets** — three boxes, each with its own scroll bar: **Campaigns** (long-running stars and fields with
   priorities, weekly goals and rules such as "no data while a planet transits"), **Transits** (ephemerides from
   the NASA Exoplanet Archive, the most precise published one for the coming weeks, with the predicted mid-transit
   uncertainty) and **Variables** (light elements from the AAVSO VSX, or VizieR's copy of it); drag the bar between
   Transits and Variables to share the room. Each row shows its period and its next event in the planned nights
   (a transit's night, ingress, mid and egress; a variable's timed minimum or maximum, or "any time"), soonest
   first. **Find suggested transits…** and **Find suggested variables…** (eclipsing minima, RR Lyrae maxima, short
   pulsators with a whole cycle in the dark, and long-period fillers from VSX, by type, period, brightness and
   amplitude; up to 25 of each by default) add other good targets unticked into the same boxes; the **Plan** tick
   (first column) decides what is built, and ticking a suggestion (or **Keep**) keeps it: the next search no longer
   replaces it. Add any target by name (when SIMBAD at CDS does not answer, its mirror at IDIA in Cape Town is
   asked, and a planet host's position can come from the NASA Exoplanet Archive).
3. **Schedule** — builds each night: fixed-time targets first (transits with baseline, timed minima/maxima), then
   campaigns and any-time variables by priority at their best airmass, with twilight, the Moon, your horizon,
   meridian flips (a campaign block that fits wholly before its meridian runs there with no flip; otherwise it
   starts 10–15 min before the meridian and lets the mount flip, never in the middle of the run), overheads and the
   dew forecast. Each night lists its own cautions (a flip in a transit, dew cutting a block, counterweight up, no dark
   time), what didn't fit and the clouds; the date tabs carry no warning signs.
   Each night shows a night plot (every block's airmass through the night over the twilight shading, with the
   Moon, transits and meridian flips, and the hourly weather above it; click a block or a table row to pick it
   out), the nightly table, flats and darks to shoot, what didn't fit and why (with *Plan this instead*), and free
   time. Mark each block Done, Partial or Clouded out (the blank entry clears a mark); **Re-review** rolls the week
   forward and puts missed targets back in the pool.
4. **OBSPlan** — the plan card itself, on screen: print it (with or without the night plots), or send one night at a
   time to **ASIAIR** (a CSV for its Plan import, saved to Downloads or a folder that syncs to your tablet/phone) or
   to **NINA**: a complete sequence that runs the night as planned, or a target list for *Import targets*.

All times are shown on your **site's clock**, whatever time zone the computer is set to, and labeled
"Local time (UTC−4)" (on a daylight-saving night "Local time (UTC−4 → UTC−5)").

Setup can also **read your camera from a FITS frame** (camera, gain, e⁻/ADU, pixel size, focal length, binning,
camera angle), and every Setup value is tagged with where it came from: *from SHOBS-P*, *from FITS* or *set here*.

## New in 1.7.0

* **NINA runs the night.** **NINA sequence** on the OBSPlan page writes the whole night as a file for NINA's Advanced
  Sequencer: cool and unpark; each target slewed, centered, guided and focused in time for its planned start; its
  exposure, gain, offset and wait between frames; the meridian flip where one is planned; the planned end; then stop
  guiding, park and warm up. Setup's new **NINA sequence** box holds what the plan does not know.
* **Stop after so many frames.** A target can have its own frame count (Edit). The block's length follows from it, so
  the time and the frames on the card agree. Without one, the clock ends the run, as before.
* **A field center for each target** (Edit), when the best framing for the comp stars is not centered on the target.
* **A “defocus” target is focused first.** The plan now leaves the autofocus minutes before it, not only after it.
* **Fixed: the camera angle in the NINA target list.** NINA counts the angle the other way round from ASIAIR (30° in
  ASIAIR is 330° in NINA). Both NINA files now carry NINA's angle; the ASIAIR list is unchanged.
* **Reading a NINA frame in Setup.** Its rotator angle is the rotator's own, so **Usual camera angle** is left as it is;
  and a ZWO camera's name (MM or MC) sets mono or color when the frame has no Bayer keyword.
* **The date tabs show only the date.** The ⚠ in front of a night is gone: its weather and cautions are on the night
  itself, for you to judge. The *Dew expected from …* line above the plot is gone too: the weather strip marks it.
* **Setup's camera box shows the values in use** (GitHub #19). With a SHOBS-FLUX profile, its e⁻ per ADU, full well
  and linear limit are shown there, grayed and tagged *from FLUX*, instead of older ones of your own that were not
  being used. Yours are kept, and come back when no profile is in use. The exposures and the S/N do not change.
* **The night plot's labels keep off the lines.** A target's bold line could run through its own transit times. They,
  the flip and meridian labels and the airmass numbers now move to a free place nearby.
* **A plain “no defocus” in the notes** no longer counts as a defocus target.

## New in 1.6.0

* **Your choices for a night hold.** A target you **Remove** from a night stays off it through every rebuild, build and
  re-review, until you press **Put it back**. **Plan this instead** now beats a transit too, keeps its choice, names
  what lost its place, and shows only where it can help.
* **Control night…** repeats a transit's run, same hours and exposure, on a night with no transit.
* **Only on nights** (Edit): choose which nights a target is for.
* **A late flip** (Setup, **Flip after the meridian**): planned, noted and drawn, for example, after egress.
* **Dew** no longer drops a campaign for the whole night: it is planned with a caution, or, with heaters on, a plain
  note.
* A star added as a transit you type yourself opens at its ephemeris boxes at once; *Comp stars not checked* names the
  targets; the *longest* stretch in Didn't fit says it is after slewing and focusing.

## New in 1.5.2

* **Comps follow the star, not its name** (GitHub #12): a target added at the position of another target that has a
  SHOBS-P series (the same star under a new name) takes that series, so its real comps join the saturation check.
  The Edit dialog says where it came from; clearing it is kept.
* **Peaks learned from your own frames** (GitHub #13): SHOBS-SCHED reads the on-sky logs SHOBS-P writes after every
  reduction and scales its predicted peaks for a target so that 84 % of what the target's comps (and a transit
  host) really measured sits at or under the prediction: same band and camera setup, each frame against the model
  for its own focus, last 5 nights. The exposure readout says so (*…, from your measured frames*, and a note with the
  factor and the nights). No logs: the model as before.

## New in 1.5.1

A small maintenance release; nothing you plan or see changes.

* **Linux menu entry:** SHOBS-SCHED's window is now matched to its menu entry, so the panel shows the SHOBS-SCHED icon
  instead of a generic one. If you made the menu entry with an older version, run `./run_linux.sh --desktop` once
  more in the new folder: the entry is rewritten, so the panel shows the icon and the menu starts the new version.
* **Finding a night's Lights folder** (marking Done or Partial): night folders named by hand, such as `29Nov2026`,
  `20261129` or `29Nov26_run2`, are found in SHOBS-DATA's library too, and so is a planet written without its letter
  (or with it in brackets, `HD 219134 (b)`) or a TOI candidate (`TOI-3462.01` finds `TOI-3462`). A MicroObservatory
  folder (with MOBS in its name: `4Dec26 MOBS`, `4Dec26_MOBS`) beside your own night folder is not the one picked.

## New in 1.5.0

* **What really happened** (GitHub issue #8). Marking a block **Done** or **Partial** opens a small window: the
  night's **Lights folder** (filled in from SHOBS-DATA's library when SHOBS-DATA is installed, else the last folder
  used), **Read frames** to take the actual start, end, exposure and frame count from the frames' headers (by
  `OBJECT`, else by position within 10′; it only reads), the values to type over, and a one-line **Note**.
  **Clouded out** asks only for the note. **Edit mark…** opens it again.
* **History**, a new sidebar button under the steps: every past block, planned and what happened, with the recorded
  times, exposure, frames and note; a summary (nights, clear nights, hours observed, not marked; per target; by week);
  **Sort by** Night or Target or any column; **Export CSV…** on the site's clock. A never-marked block that overlaps a
  Done or Partial block that night is shown as *Replaced* and not counted.
* **Re-review** now asks about every block on a past night that was never marked, not only locked ones: **Mark them
  now** or **Go on anyway**.
* **Installers**: SHOBS-P's start files (Windows, Mac and Linux), now kept in one place for all SHOBS apps, with
  ready-made packages only and every Python tried in turn; on a Mac, **Create shortcut.command** makes a SHOBS-SCHED
  app with its icon; a second start while setup is still running waits instead of breaking it; the self-test checks
  that the shared files are the ones released; on Linux `./run_linux.sh` and `./run_selftest.sh` replace
  `start_linux.sh`; the self-test says how it went. Also: the citation form shared with SHOBS-P, -FLUX and -DATA,
  the campaign stars' VSX type and period on the Targets page, and an empty VizieR answer read as "no star".
* **After the Fable review**: a button that cannot work now is gray and says why when the pointer rests on it (no more
  "select … first" scolding), and every button darkens while pressed; ⚠ is kept for what is serious and needs you (a
  saved copy used, the forecast's age, a night's dew forecast or a target already in the list are plain notes);
  **Build** never files a night that has not happened in the history, files every past night it does not cover with its
  marks (a mark is never lost), and asks (**Keep it** / **Drop it**, or **Keep them** / **Drop them**) before leaving
  out nights with still-planned blocks you locked or set; Setup has **Dates** (Wed 04 Nov / Wed Nov 04 / Wed 2026-11-04)
  and an **Observer code** field; **Open in Notepad** is now **Open as text** (TextEdit on a Mac); the self-test's last
  line is `RESULT: ALL PASSED` or `RESULT: N FAILED: …`; the new-version tick moved from Setup to **Credits and
  sources**.
* **Small fixes**: Setup's *✔ Saved.* goes away as soon as a field is changed or a FITS frame is read (it no longer
  sits beside *Press Save to keep these values.*); a block's notes no longer read *".;"* after a full sentence; opening
  **Credits and sources** no longer widens the sidebar.

## New in 1.4.1

* **The exposure names the bound that decided it** (GitHub issue #6). Best precision and Longest safe keep inside
  three bounds: **saturation** of the target *and* the stars you will measure (the comparison and check stars of the
  target's SHOBS-P series, read only; without one, the APASS stars up to 1.5 mag brighter than the target, which a
  Build now checks first), **cadence** (frame cycle at most P/50 for a variable or campaign, at most the ingress ÷ 10
  for a transit) and **precision** within them. The Edit window's new **Bounds** line reads, for example, *180 s,
  cadence-limited (P/50 = 4.3 min) · peak 61 % of linear ✓ (check star) · 1.2 ppt / 10 min, Detectable · cap costs
  1 % vs 300 s*, and a plot line marks the cap. **An answer always comes back**: when nothing fits, the exposure is
  still a number, with a sentence saying which bound broke and what to do.
* **Checked against real nights.** The back-test against SHOBS-P's on-sky logs (36 runs, Sep–Nov 2026) found the
  predicted peaks 1.3–1.9× low; with a SHOBS-FLUX zero point they are now scaled to match (median error 9 % at
  30 s and longer). A SHOBS-P series' comps now count in the 10-minute precision.
* **New-version check** (#5): at start, once a day and in the background, SHOBS-SCHED asks GitHub whether a newer
  version is out and says so on the status strip, with the release's highlights a click away. It never downloads
  anything; the tick at the bottom of **Credits and sources** turns it off (it was on Setup before 1.5.0). Want an
  email for each release? On GitHub: **Watch → Custom → Releases** (or the feed
  `https://github.com/SHOBS-S/SHOBS-SCHED/releases.atom`).
* The precision plot's *over linear* / *saturated* words are no longer clipped, and a CDS server that does not
  answer is skipped for 10 minutes (the mirrors are asked at once).

## New in 1.4.0

* **Exposure by S/N, with a verdict** (GitHub issue #4). A target's **Edit…** window has an **Exposure** section:
  *Best precision* (the shortest standard exposure within 2 % of the best 10-minute precision whose peak stays under
  your linear-limit aim), *Longest safe* (1.3.0's rule on rough numbers; with a measured or typed zero point the
  same noise model's peak that the verdict uses) or *My exposure*. A transit's default is Best precision once its
  zero point is measured by SHOBS-FLUX or typed in Setup, and *Longest safe until a zero point is measured or typed
  in Setup*; variables and campaigns default to Longest safe. Your own choice always wins: a click on a button pins
  it. It shows the band, which
  magnitude was used and how, where the numbers came from (*from FLUX*, *set here* or *estimate*), the predicted peak,
  the precision per 10-minute bin, the noise budget (photon, sky, scintillation, read) as a small bar, the transit's
  bins and the S/N with a verdict word: **Detectable** (S/N 10 or more, green), **Marginal** (5–10, yellow), **Out of
  reach** (plain, with the reason) or **Saturates** (the predicted peak is over your linear limit, whatever the S/N).
  A small plot of precision against exposure (the over-linear and saturated ranges shaded) picks another exposure with
  a click, and **Check comps** asks APASS for comparison stars near the target's V and color.
* The verdict shows on the **Targets** lists (a Verdict column), in **Find suggested transits** (with **Hide out of
  reach**), on the **Schedule** (Exposure "120 s (S/N)", Notes lead with the verdict) and on the **OBSPlan** card.
* **Works without SHOBS-FLUX.** With a SHOBS-FLUX instrument profile for your telescope and camera (found by name,
  camera and focal length within 3 %, or chosen in Setup), its measured zero point, extinction, sky, seeing,
  scintillation, read noise, gain, linear limit and overhead are used; otherwise the values you type in Setup's
  new **Photometry noise** box; otherwise rough estimates, and then the verdict word carries a "?"
  (*Detectable?*, *Marginal?*, *Out of reach?*, *Saturates?*): same thresholds, but a guess, not a measurement.
  **Hide out of reach** never hides a guess.
  SCHED reads the profiles through `shobs_profile.py`, the file the SHOBS apps share, and never writes them.
* Flip notes by type: a variable's or campaign's says *Pre-flip frames carry no weight in the night mean*, a
  transit's *(~HH:MM). Pre-flip frames are kept; SHOBS-P fits the flip step*.
* The **Campaigns** box shows the star's VSX **Type** and **Period** (kept when a variable becomes a campaign).
* SHOBS-P is cited by its concept DOI, 10.5281/zenodo.23417063.

## Install (Windows)

1. Unzip anywhere (for example `C:\Astro\shobs_sched`).
2. Double-click **Create shortcuts.bat**. It finds a Python 3.11 or newer with Tkinter (python.org, Anaconda, …;
   with no Python yet, install Python 3.14 from python.org first and tick *Add python.exe to PATH*),
   gives SHOBS-SCHED its own environment in `%LOCALAPPDATA%\SHOBS-SCHED`, installs `numpy`, `tzdata` and
   `matplotlib`, and puts a SHOBS-SCHED icon on the Desktop and in the Start menu.
3. **Run self-test.bat** checks the install; `run_windows.bat` starts the app with a console window beside it.

Upgrading: after unzipping a new version over the old one, double-click **Create shortcuts.bat** again (it installs
any new packages, e.g. matplotlib for the night plot).

## Install (Mac and Linux)

1. On a Mac, install Python 3.14 from [python.org](https://www.python.org/downloads/macos/) (then run its *Install
   Certificates.command*). On Linux, a Python 3.11 or newer with Tkinter (e.g. the `python3-tk` package) will do;
   3.13 is the best choice.
2. Unzip SHOBS-SCHED anywhere.
3. **Mac:** double-click **Start SHOBS-SCHED.command** (the first time macOS may refuse: Control-click it, choose
   Open, then Open again; on macOS 15 and newer: System Settings → Privacy & Security → Open Anyway).
   **Linux:** `./run_linux.sh` in a terminal in that folder (`./run_linux.sh --desktop` adds a menu entry).
   The first start gives SHOBS-SCHED its own environment (`~/Library/Application Support/SHOBS-SCHED` on a Mac,
   `~/.local/share/SHOBS-SCHED` on Linux) and installs the packages; it prefers Python 3.13, 3.12 or 3.11, whose
   packages come ready-made, so nothing has to be compiled.
4. **Run self-test.command** (Mac) or `./run_selftest.sh` (Linux) checks the install.
5. **Mac:** double-click **Create shortcut.command** once for a SHOBS-SCHED app with its icon in Applications and on
   the Desktop (drag it to the Dock to keep it there).

Settings live in your home folder: `.shobs_sched_settings.json`, `.shobs_sched_targets.json` and the
`.shobs_sched` folder (saved schedule, cache, log).

## Documentation

**[The SHOBS-SCHED User's Manual](docs/manual/README.md)** (written for version 1.7.0) walks you through the program
step by step: installing, your first night, the Setup, Targets, Schedule and OBSPlan pages, the busy bar and messages,
troubleshooting and a glossary. A PDF of the whole manual can be built with `python tools/build_manual_pdf.py`.

Problems and ideas: please open a GitHub Issue at <https://github.com/SHOBS-S/SHOBS-SCHED/issues>, with the
self-test log (manual chapter 10, "Reporting a problem").

## Data sources

NASA Exoplanet Archive (ephemerides), AAVSO VSX and VizieR B/vsx (variable stars), SIMBAD (names and positions),
Open-Meteo (weather), APASS DR9 at VizieR (the comp check, when you ask). Sky brightness from the Moon: Krisciunas &
Schaefer (1991, PASP 103, 1033). Scintillation: Osborn et al. (2015, MNRAS 452, 1707). Sun and Moon positions from
the Astronomical Almanac's low-precision formulas.

## Credits

**Credits and sources** (the sidebar button) lists every catalog, service, design and library with the
acknowledgement each asks for, and can save the list as text.

To cite SHOBS-SCHED, use its Zenodo DOI, [10.5281/zenodo.23674791](https://doi.org/10.5281/zenodo.23674791) (all
versions; see [CITATION.cff](CITATION.cff)), or copy the line under **How to cite** on the Credits page.

The Schedule tab's night plot follows the design of the airmass plot in **TAPIR**
(`plot_airmass.cgi`) by Eric Jensen, Swarthmore College — GPL-3; Jensen, E. 2013, Astrophysics Source Code
Library, [ascl:1306.007](https://ascl.net/1306.007); <https://github.com/elnjensen/Tapir>: airmass and elevation
axes, twilight shading with the times across the top, the nautical-twilight ± 1.5 h time span, and the Moon's line
growing with its phase. SCHED's plot is its own code (matplotlib); no TAPIR code is copied.

## License

Copyright © 2026 Shiloh Hill Observatory.

SHOBS-SCHED is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any
later version. It is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY. See the
[LICENSE](LICENSE) file for details.
