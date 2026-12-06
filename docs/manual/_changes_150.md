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

## Reshoot list

Every shot with the sidebar version line (now **Version 1.5.0**, and the sidebar now has the **History** button), plus:

- `img/03-targets-two.png` from a fresh settings folder (item 5)
- `img/05-targets-page.png` (a campaign showing its VSX type, item 2)
- `img/09-credits-page.png` (citation form, SHOBS-DATA entry)
- `img/02-create-shortcuts.png` (new installer wording, item 10)
- `img/06-night-tab.png` and `img/06-night-tab-lower.png` (Edit mark… on the button row, Recorded / Your note line, item 6)
- NEW `img/06-mark-window.png`, `img/06-mark-clouded.png`, `img/06-history.png` (items 6, 7): add them to ch 6 with
  alt text when shot
