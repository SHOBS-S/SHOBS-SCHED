# SHOBS-SCHED 1.5.1 — changes and the manual work they need

Maintenance build (12 Dec 2026): the shared files re-synced from shobs-build-kit 1.0.4 (SHOBS-SCHED 1.5.0 carried kit
1.0.2), so SHOBS-SCHED carries no bug found in the four-app Fable review. SHOBS-SCHED #12-#14 are not in this build
(John, 7 Dec).

| # | Change | Manual | Shots |
|---|--------|--------|-------|
| 1 | **Linux menu entry** (`shobs_setup.sh`, kit 1.0.3): `StartupWMClass=Shobs-sched`, the class Tk makes of `className="SHOBS-SCHED"` (1.5.0 wrote `SHOBS-SCHED`, which never matched; Linux only, cosmetic) | README New in 1.5.1 | — |
| 2 | **shobs_data_link 1.1.0 -> 1.2.0** (kit 1.0.4; Fable review X-12, X-18/S-11, DATA-10b): `norm_name` drops a lone lower-case planet letter (55 Cnc e); `night_from_folder` reads four-digit years, yyyymmdd and words after an underscore; plain `VERDICT_WORDS` (SCHED does not use them). The History Lights pre-fill finds hand-named night folders | ch 6 (Lights folder paragraph); README | — |
| 3 | Version 1.5.1: `settings.APP_VERSION`, CITATION.cff, manual edition line, ch 1 version line; self-test and `tests/test_150_history.py` pin link 1.2.0 | README, ch 1 | RESHOOT every shot with the sidebar (**Version 1.5.1**): see `_shots.md` 1.5.0 list |
