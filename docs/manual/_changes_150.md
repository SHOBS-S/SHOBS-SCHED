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

## Part 2: GitHub #8, History (after the reset)

Calls (John, 5 Dec): see the handoff. Sketch shown in chat 5 Dec 10:20.

## Reshoot list

All shots with the sidebar version line (1.5.0), plus the ones above; the new History page and the mark window.
