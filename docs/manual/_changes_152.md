# SHOBS-SCHED 1.5.2 — changes and the manual work they need

Bug-fix build (14 Dec 2026): GitHub #12 and #13 (John, 14 Dec: fix in the next SHOBS-SCHED version).

| # | Change | Manual | Shots |
|---|--------|--------|-------|
| 1 | **#12 comps follow the star's position**: `comps.carry_series` gives a target with no series (and none carried before: `Target.series_from`) the readable SHOBS-P series of another target within `SAME_STAR_ARCSEC` (10″); run when the target list loads and on every save; logged; status line on save; Edit dialog hint *Taken from …, at the same position (1.5.2).* | ch 5 (SHOBS-P series) | `05-edit-*` only if it shows the series field with a carried series (CHECK) |
| 2 | **#13 learned peaks**: `peaks.learned_ratio` reads SHOBS-P's on-sky logs (same band, gain, binning, focal length; last 5 nights within a year; comps, check and a transit host; unsaturated, above the sky) and `snr.Inputs.peak_scale` scales the star's part of every predicted peak for that target; `exposure_plan` gives `peak_learned`, a note, and the noise model's peak decides even on the bare cold start; readout *…, from your measured frames* | ch 5 (exposure readout) | `05-edit-exposure.png` only if the example target has logs (CHECK) |
| 3 | Version 1.5.2: `settings.APP_VERSION`, CITATION.cff (date-released at release), manual edition line, ch 1 and ch 9 version lines; tests pin 1.5.2 | README, ch 1, ch 9 | RESHOOT every shot showing the version (sidebar **Version 1.5.2**, ch 9 Credits): see `_shots.md`; until then the manual README's *Screenshots taken from SHOBS-SCHED 1.5.1* line stays true |
