# SHOBS-SCHED 1.5.1 — changes and the manual work they need

Maintenance build (12-13 Dec 2026): the shared files re-synced from shobs-build-kit 1.0.5 (1.0.4 on 12 Dec; SHOBS-SCHED 1.5.0 carried
kit 1.0.2), so SHOBS-SCHED carries no bug found in the four-app Fable review. SHOBS-SCHED #12-#14 are not in this build
(John, 7 Dec).

| # | Change | Manual | Shots |
|---|--------|--------|-------|
| 1 | **Linux menu entry** (`shobs_setup.sh`, kit 1.0.3): `StartupWMClass=Shobs-sched`, the class Tk makes of `className="SHOBS-SCHED"` (1.5.0 wrote `SHOBS-SCHED`, which never matched; Linux only, cosmetic) | README New in 1.5.1 | — |
| 2 | **shobs_data_link 1.1.0 -> 1.2.0** (kit 1.0.4; Fable review X-12, X-18/S-11, DATA-10b): `norm_name` drops a lone lower-case planet letter (55 Cnc e); `night_from_folder` reads four-digit years, yyyymmdd and words after an underscore; plain `VERDICT_WORDS` (SCHED does not use them). The History Lights pre-fill finds hand-named night folders | ch 6 (Lights folder paragraph); README | — |
| 2b | **shobs_data_link 1.2.0 -> 1.2.1** (kit 1.0.5, 13 Dec; Fable S151-4/5/6 and kit review K105-1..11): a MicroObservatory folder written `4Dec26_MOBS` or `4Dec26MOBS` is told apart from your own night; punctuation after a planet letter (`WASP-12 b.`, `HD 219134 (b)`) no longer hides it; transients of one survey and year stay apart (ASASSN-24b/c, Gaia24b/c, novae); `TOI-3462.01` matches `TOI-3462`; `Kepler-16 (AB) b` matches `Kepler-16` | ch 6 (Lights folder paragraph); README | — |
| 3 | Version 1.5.1: `settings.APP_VERSION`, CITATION.cff, manual edition line, ch 1 version line; self-test and `tests/test_150_history.py` pin link 1.2.1 | README, ch 1 | RESHOOT every shot with the sidebar (**Version 1.5.1**): see `_shots.md` 1.5.0 list |
| 4 | Nit found while preparing the reshoot (13 Dec): ch 9 still said **SHOBS-SCHED 1.5.0 ©** for the Credits page, and the citation, its line *For 1.5.0 it reads* and the BibTeX `version` read 1.5.0; all now 1.5.1 (the page shows the running version) | ch 9 | `09-credits-page.png` (in the reshoot) |
| 5 | **Reshoot (S151-1), 13 Dec**: the 15 images that show the version retaken on 1.5.1 (`_shots.md`, "1.5.1: what was reshot"). Time has moved on since 1.5.0, so five show other nights: ch 3's night tab is Sat 19 Dec (WASP-12 b's one transit that week; DY Peg under Didn't fit: Moon too close; John's call), ch 6's night tabs are Fri 11 and Thu 10 Dec (HD 219134 Done from the 10 Dec frames), ch 7's OBSPlan is Sun 13 Dec, ch 8's transit search counts *of 25* | ch 3 (caption, times example, a sentence on Didn't fit), ch 5, 6, 7, 8 captions | all 15 retaken |
