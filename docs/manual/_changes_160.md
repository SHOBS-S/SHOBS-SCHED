# SHOBS-SCHED 1.6.0: changes and the manual work they need

The fix list John started while planning the TOI-3711 nights (24 Dec 2026); built 26 Dec 2026.

| # | Change | Manual | Shots (RESHOOT before release) |
|---|--------|--------|-------|
| 1 | **Remove holds**: `NightPlan.removed`, kept through one-night rebuilds, Build and Re-review; **Put it back** under Didn't fit; a block moved away does not come back to its old night; Free time, flats, darks and Didn't fit follow at once (`planner.without_block`) | ch 6 | `06-night-tab-lower` |
| 2 | **Plan this instead beats a transit** (`_build_night(prefer_first=True)`, only when the usual order leaves the pick out); the choice is kept (`NightPlan.picked`, newest first); no button when only your own blocks are in the way (`didnt_fit[...]["pick"]`); names what lost its place | ch 6, 8 | - |
| 3 | *Comp stars not checked for* names the targets | ch 6, 8 | - |
| 4 | *longest 37 min* against 51 min free: right (focus at dusk, slew, refocus after a defocused block); the reason now says *after slewing and focusing* | ch 6 | - |
| 5 | **Control night...** (`Block.control_for`, `control_exposure_s`); exported under the star's name | ch 6, 8 | `06-night-tab`, `06-night-tab-lower` (the new button) |
| 6 | **Only on nights** (rule kind `nights`) | ch 5 | the Edit shot that shows Observing |
| 7 | **Flip after the meridian** (`Site.flip_delay_min`, `Block.flip_time`) | ch 4, 6 | `04-setup-page` |
| 8 | **Dew never drops a target**; heaters on = a plain note; two radio buttons instead of the tick | ch 4, 6 | `04-setup-page` |
| 9 | A typed transit opens Edit at its ephemeris | ch 5 | - |
| 10 | Shared kit 1.0.6 (`shobs_data_link` 1.3.0: finds LCO nights) | - | - |
| 11 | Version 1.6.0 | README, ch 1, ch 9 | every shot showing the sidebar's version |
