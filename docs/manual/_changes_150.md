# SHOBS-SCHED 1.5.0 — changes and the manual work they need

Running list for the 1.5.0 build (started 5 Dec 2026). Part 1 (the short list) was built on 5 Dec; part 2 (GitHub #8,
History) after the weekly usage reset. Every shot that shows the sidebar version line is retaken on 1.5.0.

## Part 1: the short list (5 Dec)

| # | Change | Manual | Shots |
|---|--------|--------|-------|
| 1 | **Citation form** shared with SHOBS-P, -FLUX and -DATA: *…, version X, Zenodo, doi:10.5281/zenodo.23674791 (all versions)*; SHOBS-P and SHOBS-FLUX in Credits by their concept DOIs (P 23417063, FLUX 24115980), FLUX under its full title *Optical System Characterization* with its GitHub address | ch 9 (citation example, DESIGN AND CODE, the SHOBS-P / FLUX paragraph) | RESHOOT `img/09-credits-page.png` |
| 2 | **Campaigns Type / Period from VSX**: a campaign star not added from VSX is looked up in the background (VSX by name, then VizieR B/vsx within 10″), on add, on an Edit that changes its name, position or kind, and at start; display only (the planner never reads it); not in VSX → looked again after 30 days; star fields (mode D) skipped. New `Target.vsx_info` (old files load as None) | ch 5 (the Type / Period paragraph) | RESHOOT `img/05-targets-page.png` (a campaign showing its VSX type) |
| 3 | **Bug (pre-existing): an empty VizieR ASU reply** (the query ran, no star matched) was read as "VizieR did not answer". Now it is "no star": affects the VSX-down fallback by name / position and Find suggested variables through ASU (an empty search now says nothing matched, not that VizieR is down) | — | — |
| 4 | **shobs_profile.py**: checked byte-identical to SHOBS-FLUX 1.2.0's (SHOBS_PROFILE_VERSION 1.2.0); no change needed | — | — |
| 5 | **Stray "✔ Removed DY Peg."** in `img/03-targets-two.png`: retaken from a fresh settings folder in the 1.5.0 reshoot (no white-box patch) | — | RESHOOT `img/03-targets-two.png` |

## Part 2: GitHub #8, History, and the installers (6 Dec)

Calls (John, 5 Dec 11:22 and 17:16): see the handoff and `SCHED 1.5.0 History build plan.md` section 9.

| # | Change | Manual | Shots |
|---|--------|--------|-------|
| 6 | **Mark window**: Done / Partial open it (Lights folder pre-filled from SHOBS-DATA's library via the shared `shobs_data_link.py` 1.1.0, else the last folder; Browse…, Read frames, Start / End / Exposure / Frames, Note; Save unchanged = as planned); Clouded out = note only; Cancel keeps the old mark; **Edit mark…** button (grayed while unmarked); clearing a mark clears its record and note | ch 6 (Change a block; After the night; What really happened), ch 8 (messages, busy bar row), ch 11 (Actual) | NEW `img/06-mark-window.png` (Done, after Read frames: the ✔ line, the four boxes, a note), NEW `img/06-mark-clouded.png` (note-only), RESHOOT `img/06-night-tab.png` (Edit mark… button; a row's Recorded / Your note line) |
| 7 | **History page** (sidebar under the steps): Night, Target, Mode, Status, Planned, Actual, Exposure, Frames, Note; Replaced (timed overlap, or same night for old records); Sort by Night / Target + heading sort (▲▼); summary, per target, clear nights by week; Export CSV… (site clock) | ch 6 (History), README (TOC), ch 11 (History, Replaced) | NEW `img/06-history.png` (a few weeks of real marks, one Replaced row, a note) |
| 8 | **Re-review** asks about EVERY unmarked block on past nights: Mark them now / Go on anyway / Cancel | ch 6 (Re-review), ch 8 | — (a question box; no shot) |
| 9 | **One history record helper** (planner.history_record) for build / running / roll-forward; old schedule files load unchanged | — | — |
| 10 | **Installers = SHOBS-P 2.3.5 (#83)**: setup_python.ps1 (every usable Python, ready-made only, `getting …` lines, ✔/✖ endings, self-test result line); shobs_setup.sh (P's, without the SHOBS-P.app docking), run_linux.sh, run_selftest.sh, Start/Run .command, Run self-test.bat, run_windows.bat; Tk 8.6 check (--tk86); selftest.py exits 0 / 10 / 11; start_linux.sh removed | ch 2 (Windows steps, self-test, Linux and the Mac rewritten), ch 10 (self-test, Linux row), README | RESHOOT `img/02-create-shortcuts.png` (new wording: `getting …`, `✔ SHOBS-SCHED is set up with Python …`) |
| 11 | **Stray root `SHOBS-SCHED Users Manual 1.4.1.html` removed** (F6) | — | — |
| 12 | **Credits**: SHOBS-DATA added under Design and code (concept DOI 10.5281/zenodo.24841136) | ch 9 | (already in the 09-credits reshoot) |
| 13 | **Self-test**: section 4d (History, actuals, link version); the window test marks a block and opens History | ch 2, ch 10 | — |
| 14 | **Shared files from shobs-build-kit 1.0.2 (first sync, 7 Dec)**: the shared `.py` files and every installer/launcher now come from the kit (`shared_manifest.json` + `shared_check.py`; self-test line *shared files match shared_manifest.json*; release zip refuses a shared file that differs from the manifest). User-facing: **Create shortcut.command** (Mac app with icon; Terminal to the Dock while it runs); `✖ … is being set up in another window` (one setup at a time, Windows too); Python 3.14 named for Windows and the Mac; the self-test log copy falls back to the home folder | ch 2 (What you need, Windows Python, the ✖ lines, the Mac app, self-test log, updating), ch 10 (Environment, log, Mac start, Tk row, Typical problems), README | — (no shot shows the changed text; `02-create-shortcuts.png`'s successful run reads the same) |

## Part 3: nits found in the reshoot session (6 Dec)

| # | Change | Manual | Shots |
|---|--------|--------|-------|
| 14 | **Setup: "✔ Saved." goes stale.** It stayed beside Save after a FITS frame was read (beside "Press Save to keep these values.") or a field was typed. It now clears as soon as the form differs from what was saved (`_unsaved_since_save`, on the tag refresh after any edit and after Read from a FITS frame). Test: `tests/test_setup.py` TestSavedNoteGoesStale | — | `04-fits-summary.png` shows it gone |
| 15 | **Notes joined as ".;"** ("…carry no weight in the night mean.; Goal: …") in the nightly table, the notes line under it, the plan card and its CSV. `models.join_notes`: "; " between notes, a note's own closing full stop dropped there (the last keeps it). Test: `tests/test_export.py` TestJoinNotes | — | `06-night-tab*.png` |
| 16 | **Sidebar widened on Credits and sources** (its bold "on" style is wider than the sidebar), shifting every page while Credits was open. The Credits button's "on" look is now the color only (`StepOnPlain.TButton`); the steps and History keep bold. Test: `tests/test_round4.py` test_sidebar_width_steady | — | `09-credits-page.png` |
| 17 | **Fable re-check of 14**: the clear reached only fields with a source tag; moon separation, S/N, weather source, dew, horizon north / declination, temperature unit, the two spec-sheet ticks and the horizon box still left "✔ Saved." beside unsaved values. Now every form variable, the ticks and the horizon box (`<<Modified>>`, also an imported CSV) clear it (`_watch_form`). Test: `tests/test_setup.py` TestSavedNoteEveryField (loops over every field) | — | — |
| 18 | **Fable re-check of 15**: `join_notes` no longer gives ";;" (a note ending in ";") or a lone separator (a note that is only "."), and an abbreviation keeps its dot ("et al.", "~3 hr.", "e.g.", whole words only: "RVs." is still a sentence; Fable round 2); the weather-source notes and the comp-check note use it too. Test: `tests/test_export.py` TestJoinNotesEdges | — | — |
| 19 | **Fable re-check of 16 + house rule**: the sidebar test now also checks the lit Credits style uses the plain step font (the width test alone passed by luck of the font); every step button, the lit one too, darkens when pressed (`STEP_PRESSED`). Test: `tests/test_round4.py` test_step_buttons_darken_when_pressed | — | — |

## Part 4: after the independent review of the Fable build (7 Dec)

| # | Change | Manual | Shots |
|---|--------|--------|-------|
| 20 | **Build**: every saved night before tonight that the new span does not cover goes to the history with its marks, whatever first night is typed; a night from tonight on that is left out leaves the schedule and its marked blocks are filed; the Build question asks only about still-planned locked / set blocks (**Keep it** / **Drop it**, **Keep them** / **Drop them**, *Marked blocks are kept in History either way.*); a Remove in **Blocks set by hand** holds for the build; History shows a night built again once | ch 6 (Build a schedule), ch 8, README | — |
| 21 | **Result lines**: *No forecast (…; the saved forecast does not reach these nights)…*; Move to night… / Edit times… give ⚠ only for a serious caution (information follows the ✔); the plan card line names a plot that could not be drawn | ch 6, ch 7, ch 8 | — |
| 22 | **Gray with a reason**: the two Find buttons (no site), Look up and add, Check comps, Plan this instead (during a build), History's Export CSV…; Enter in the empty Add box and the *Enter your site…* lines are plain (no ✖) | ch 5, ch 6, ch 8 | — |
| 23 | **Plain, not ⚠**: the night-wide *Dew expected from …* line (the block it reaches keeps its ⚠); variables' *(time uncertain …)* / *(no usable timing)* | ch 5, ch 6, ch 8 | RESHOOT `03-night-tab.png`, `06-night-tab.png`, `05-targets-page.png`, `01-window-parts.png` (see `_shots.md`) |
| 24 | **Mark window**: the Lights search runs on the window's own busy bar and the line says *Looking for this night's Lights folder…*; a library that cannot be read is said in the window | ch 6, ch 8 | — |
| 25 | **Setup**: Observer code shown in capitals after Save; SHOBS-P's file *could not be opened (…)*; a missing site key said only when the box here is empty too; the first-night box and History's week labels follow **Dates** (ISO: the full date) | ch 4, ch 6, ch 8 | — |
| 26 | **Spring-forward night**: a time in the missing hour is read as before (02:30 → 03:30 on the new clock), not an hour early | ch 6 | — |
| 27 | **Manual only** (R2-14 to R2-18): ch 2's self-test sections (nine, 4c added), ch 5's "Days are written…" line, ch 3 / ch 6 Build steps name the comp check, curly quotes in two ch 8 messages, `_shots.md` reshoot rows | ch 2, 3, 5, 6, 8, `_shots.md` | — |
| 28 | **Found while reshooting (7 Dec)**: the Targets page's "✔ Removed DY Peg." line stayed after DY Peg was added back (adding a target, or finding it already in the list, now clears it; a campaign's own line still follows). Fable check of #28/#29: no bugs, 3 nits fixed (this clear on the already-listed path, dew arriving exactly at a block's start counts as during it, a test that add_star's line survives) | — | — |
| 29 | **Dew before a block (John 7 Dec)**: a block that starts after the dew onset gets *⚠ Dew expected from 20:00 (before this block starts)*; before, only a block the dew reached partway had a dew caution | ch 6 | RESHOOT `03-night-tab.png`, `06-night-tab.png` (done 7 Dec) |
| 30 | **Run-through (John 7 Dec): a star SIMBAD does not list** (his S033, *Gaia DR3 440531844915790208*, was refused with *Check the spelling*): Add a target now also takes a **Gaia DR3 / DR2 number** (Gaia at VizieR), a **name with its position** (APASS J…, 2MASS J… with or without the seconds' point, ZTF J…, ASASSN-V J…) and a **typed RA and Dec** (sexagesimal, RA in hours, or decimal degrees; named by its J-name; no name service asked). SIMBAD is still asked first. V from APASS DR9 within 3″ (none otherwise; never stops the add). Source column *✔ Gaia DR3* / *✔ APASS name* / *✔ typed position*. The not-found line says how else to give a real star; Gaia not answering is said as such, never as an unknown name. Credits: **Gaia DR3 and DR2 (via VizieR)** entry with ESA's acknowledgement; APASS entry names the new use. tests/test_150_catalog.py, test_app add test | ch 5, ch 8, ch 9, ch 10 | RESHOOT `09-credits-page.png` |
| 31 | **Fable check of #30** (report `150fable_REVIEW_catalog_add.md`: 0 serious, 4 moderate, 8 minor, 8 nits; all fixed): the window's opening line comes from the lookup (*… is not in SIMBAD; its position is from Gaia DR3 (VizieR).* / *… is read from its name.* / *Using the position you typed (J…).*), and says *SIMBAD did not answer, so …* when it did not; an empty answer from a VizieR mirror is not taken as *no such Gaia source* (the mirrors' DR2 copy is empty); unit marks are read (an RA marked h is in hours; a mark in the wrong place is refused); Unicode minus and primes, upper-case marks; numbers that read as a position but are not usable get their own line and ask no name service; J-name minutes and seconds checked, and the position centred (half the last digit); a Gaia number or J-name is added when the Archive or VSX does not answer (the result line says so); the Gaia answer is saved for a year; the APASS V is asked for at most 8 s and matches across RA 0; Gaia's J2000 columns; *Gaia EDR3 …* and a bare *Gaia …* number; *Gaia DR3 has no source …. Check the number.*; no repeated note after the ✔; **✔ J-name** for a bare J… name; the empty-box line names the new ways (the hint beside the box is unchanged: *any star* is now true, and changing it would mean reshooting every Targets shot) | ch 5, ch 8 | — |

## Reshoot list (done 6 Dec 2026: see `_shots.md`, 1.5.0)

Every shot with the sidebar version line (now **Version 1.5.0**, and the sidebar now has the **History** button), plus:

- `img/03-targets-two.png` from a fresh settings folder (item 5)
- `img/05-targets-page.png` (a campaign showing its VSX type, item 2)
- `img/09-credits-page.png` (citation form, SHOBS-DATA entry)
- `img/02-create-shortcuts.png` (new installer wording, item 10)
- `img/06-night-tab.png` and `img/06-night-tab-lower.png` (Edit mark… on the button row, Recorded / Your note line, item 6)
- NEW `img/06-mark-window.png`, `img/06-mark-clouded.png`, `img/06-history.png` (items 6, 7): add them to ch 6 with
  alt text when shot
