# SHOBS-SCHED 1.7.0: changes and the manual work they need

The full NINA sequence (GitHub #1), John's go-ahead 26 Dec 2026.

| # | Change | Manual | Shots (RESHOOT before release) |
|---|--------|--------|-------|
| 1 | **NINA sequence** button (`nina_sequence.py`): the night as a NINA 3.2 Advanced Sequencer file; **Export to NINA** is now **NINA target list** | ch 1, 3, 7, 10 | `07-obsplan-page`; a new shot of the result lines |
| 2 | Setup's **NINA sequence** box (`nina_*` options, `focus_each_target`) | ch 4 | `04-setup-page` |
| 3 | **Stop after** N frames (`Target.frame_count`, `Block.count`, `planner.count_minutes`) | ch 5, 6 | the Edit shot that shows Observing |
| 4 | **Field center** (`Target.center_ra`, `center_dec`), used by all three exports | ch 5 | the Edit shot that shows Target |
| 5 | Fixed: NINA's position angle is 360 less ASIAIR's (`export.nina_angle`) | ch 4, 7, 11 | `07-obsplan-page` (the angle line) |
| 7 | **Read from a FITS frame** (27 Dec): NINA's ROTATOR is mechanical and is not taken; a ZWO name (MM / MC) sets the sensor when there is no BAYERPAT | ch 4 | none (`04-fits-summary` shows a frame neither touches) |
| 8 | A phrase of its own saying "no defocus" / "do not defocus" in the notes no longer makes a defocus target (`planner._defocused`) | ch 5 | none |
| 9 | No ⚠ on the night tabs (John 27 Dec); the cautions on the night itself stay | ch 3, 5, 6, 8, README | RESHOOT every shot of the Schedule page whose tabs show a ⚠ (`03-night-tab`, `06-night-tab`, `06-night-tab-lower`, `06-schedule-page` and any other) |
| 10 | No night-wide *Dew expected from …* line above the plot (John 27 Dec); the block cautions and the weather strip stay | ch 6, 8, README | the same Schedule shots as 9 |
| 11 | Setup's camera box shows FLUX's e⁻ per ADU, full well and linear limit, grayed, *from FLUX* (GitHub #19, John 27 Dec) | ch 4, README | `04-setup-page` with a FLUX profile in use |
| 12 | The night plot's labels keep off the lines (seen by John 27 Dec: a target's bold line ran through *Transit 20:58–23:09*): transit times, no-transit notes, flip / meridian labels and airmass numbers take the nearest free place; the twilight labels use a third row in a small window | ch 6, README | the same Schedule shots as 9 |
| 6 | Version 1.7.0 | README, ch 1, ch 9 | every shot showing the sidebar's version |

The 1.6.0 list (`_changes_160.md`) is still to be shot too.

Also in 1.7.0: the plan leaves the autofocus minutes before a "defocus" target too (its steps count from a fresh
autofocus), so such a target can start about 5 minutes later than in 1.6.0 when another target runs before it.
