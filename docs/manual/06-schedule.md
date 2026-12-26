# 6. Schedule

The Schedule page turns your ticked targets into a plan for each night. It also keeps the record of what happened:
after each night you mark each block, and SHOBS-SCHED rolls the week forward around it.

Its subtitle reads: *One tab per night, on the site's clock. Lock a block to keep it through rebuilds; mark what
happened (Done, Partial, Clouded out) and Re-review to roll the week forward.*

This chapter covers:

- building a schedule, and how the planner fills a night,
- the night tabs and the night plot,
- the nightly table and its notes,
- locking, removing, moving and re-timing blocks,
- flats and darks, what didn't fit (and **Plan this instead**), free time,
- the weather and dew,
- marking **Done**, **Partial** and **Clouded out** (with what really happened and a note), and **Re-review
  schedule**,
- the **History** page (new in 1.5.0),
- weekly goals for campaigns,
- the out-of-date and past-night warnings.

## Build a schedule

1. At the top of the page, choose **Nights** (1 to 7) and the **first night**. The first night is tonight by
   default; pick tonight or one of the next 13 nights from the list, or type any date (`2026-11-03`, `3 Nov`). These are the
   same nights as the Targets page's **Nights** row.
2. Press **Build schedule**.
3. The busy bar at the lower left of the window shows each step: first, for ticked targets with no comp check
   yet, *Checking comp stars for WASP-12 b (1 of 2)…*; then *Getting the forecast from Open-Meteo…*, then
   *Building 7 nights…*, then *Working out twilight and Moon times…*. **Build schedule** and **Re-review
   schedule** are gray until it finishes (rest the pointer on one: *A build is running.*).
4. When it is done, the busy bar goes, and the line under the controls says what was built, for example *✔ Built 7
   nights: 11 blocks; 2 targets didn't fit (see each night).* That line is the only result: nothing extra appears
   beside the button.

The forecast is said in a plain note after the ✔, because nothing failed and nothing needs you now:

- a saved forecast an hour old or more: *✔ Built 1 night: 3 blocks. Forecast from 2 h ago.*
- Open-Meteo did not answer and a saved forecast was used: *✔ Built 7 nights: 11 blocks. Open-Meteo did not answer
  (timed out); using the forecast from 5 h ago.*
- no forecast at all: the plan is still built. *✔ Built 7 nights: 11 blocks. No forecast (Open-Meteo did not answer
  (timed out)), so it was built without weather; build again later for the weather.*
- Open-Meteo did not answer, and the saved forecast has no hours for the nights you built (nights in the past, or
  beyond its days): *✔ Built 1 night: 3 blocks. No forecast (Open-Meteo did not answer (timed out); the saved
  forecast does not reach these nights), so it was built without weather; build again later for the weather.*

Before a build, SHOBS-SCHED asks APASS about comparison stars for ticked targets that have no comp check yet
(chapter 5). When APASS does not answer, the line adds *Comp stars not checked for HD 219134 and DY Peg (APASS did not
answer): their exposures are judged on the target alone.*

The schedule is saved after every change, so it is there the next time you start SHOBS-SCHED.

Before it builds, SHOBS-SCHED checks for blocks you locked or set by hand (and have not marked yet), from the first
night on, whose target is no longer ticked or no longer in your list. If there are any, a window titled **Blocks set
by hand** asks first, for example: *BL Cam has 2 blocks you locked or set by hand on Tue 03 Nov and Wed 04 Nov.
Their targets are not ticked to plan. Remove them too? (Cancel keeps them in the schedule, with a note that the
target is not planned.)* The middle sentence says *… no longer in your list.* for removed targets, and *Their targets
are not ticked to plan, or no longer in your list.* for a mix. **Remove** takes them out; **Cancel** keeps them, and
each kept block gets the plain note *This target is not ticked to plan* (or *This target is no longer in your list*).
If you keep them, SHOBS-SCHED does not ask about the same blocks again until you restart it. The answer holds for
the build that follows: after **Remove** the blocks are gone from the new schedule. **Re-review schedule**
asks the same question (from tonight on), and so does the Targets page when you untick or remove such a target
(chapter 5), but not while a build is running.

Building again keeps your work: every block you **locked**, set the times of, or **marked** (Done, Partial, Clouded
out) on a night you build again stays on its night with its times and its mark, and the rest of the night is
rebuilt around it. New in 1.6.0: a target you **removed** from a night stays off it, and a **Plan this instead** choice
holds, through every rebuild, build and re-review, until you change it.

**Nights that have passed.** A build files in the history every saved night before tonight that the nights you
are building do not cover, marks included, whatever first night you typed. A night that has not happened yet is
never moved into the history, even when you build with a later first night.

**Nights the new build leaves out.** A saved night from tonight on that the nights you are building (the first
night and **Nights**) leave out leaves the schedule. Its **marked** blocks (Done, Partial, Clouded out) are filed
in the history: they happened. When such a night holds still-planned blocks you locked or set the times of, a
window titled **Build** asks first, for example: *Wed 04 Nov has 2 blocks you locked or set, outside the nights
you are building. Keep them (build 3 nights from Wed 04 Nov), or drop them? Marked blocks are kept in History
either way.*

- **Keep them** makes the build cover those nights too, and the **Nights** box follows.
- **Drop them** builds the nights you asked for; the locked and set blocks on the nights left out are gone.
- **Cancel** builds nothing.

For a single block the question reads *… has 1 block you locked or set, … Keep it (build … nights from …), or drop
it? …* and the buttons are **Keep it** and **Drop it**.

When keeping them would take more than 7 nights, the window says *… Building now drops them (keeping them would
take more than 7 nights). Marked blocks are kept in History.* and offers **Drop them and build** (**Drop it and
build** for one block) or **Cancel**.

**A first night in the past.** You can type a past date as the first night and build it again. A night built
again this way is never filed in the history twice, the History page shows it only once (from its newer plan), and
a mark (Done, Partial, Clouded out) is never lost: the newer plan replaces only the records that were never
marked. The other past nights still in the schedule, before or after the nights you build, go to the history
with their marks.

> **Tip:** Building needs your site (latitude, longitude, time zone) and at least one ticked target. Without a site
> the page says *Enter your site on the Setup page first (latitude, longitude, time zone); then build.* Without a
> ticked target it says *No targets are ticked to plan (☑ on the Targets page).* Until both are there, **Build
> schedule** is gray, and resting the pointer on it says what is missing.

### How a night is filled

The planner fills each night in a fixed order. Knowing it helps you read the plan:

1. **Your blocks first.** Locked blocks, blocks whose times you set, and blocks already marked stay exactly as they
   are. If one is no longer possible (the target is below your limits, outside the darkness, inside a no-transit
   window, or overlapping another of your blocks), it stays and gets a ⚠. One whose target you unticked or removed
   stays too, with an information note (see the Build question above).
   A target you chose with **Plan this instead** comes right after these when it cannot fit any other way.
2. **Fixed-time targets next.** Transits (from the baseline before ingress to the baseline after egress) and timed
   variable events (a minimum or maximum ± its half-width). The transit itself must be in the planning darkness and
   above your limits, and, while the Moon is up, no closer to it than the target's **Moon at least** or Setup's
   default **Moon distance at least** (chapter 4); the baselines may run into nautical twilight, and may be shortened
   to fit the night. When two
   fixed-time targets collide, their baselines are trimmed first, down to 20 minutes a side (*Baseline trimmed*).
   If they still collide, one wins: higher priority first, then the rarer chance (a transit not seen again for a
   month beats one that comes back in three nights), then the better signal-to-noise.
3. **Flexible targets last.** Campaigns and any-time variables, High priority first, then Normal, then Low. A
   campaign behind its weekly goal moves up one level. Each gets at most one block a night, of its **Block length**
   (or less when there is less room, but never under its **Shortest useful block**), placed at the best part of the
   night for it: on an equatorial mount wholly before its meridian when a full block fits there, otherwise starting
   about 12 minutes before its meridian (see *Flexible blocks and the meridian flip*, below); on an alt-az mount
   centered on the meridian. Its own rules apply: **Own minimum altitude**, **Moon at least** (or, when that is empty,
   Setup's default **Moon distance at least**, by the Moon's phase that night), **Only between**, and its no-transit
   windows.
4. **Overheads.** A few minutes between blocks for slewing and plate solving, autofocus at the start of the night,
   and a refocus before and after a defocused target (or before every target, with Setup's **Leave time to autofocus before every
   target**).
5. **Weather.** With **End campaigns and variables at dew onset** (Setup, chapter 4), flexible blocks end when dew is
   expected, unless that leaves no useful block: then the target is planned with a ⚠.

### Flexible blocks and the meridian flip

This applies to a German equatorial mount (**Mount** in Setup). An alt-az mount never flips.

When a target crosses the meridian, an equatorial mount must turn to the other side of the pier. The star then lands
on a different part of the sensor, the field is turned 180°, and the guiding and plate solve start again. For a
campaign or an any-time variable you want one long, even series, so a flip in the **middle** of a run is the worst
place for it: it leaves a step in the light curve. The planner places flexible blocks so that this does not happen:

1. **No flip, if a full block fits.** When a whole block of the target's **Block length** fits in the dark before
   the meridian, the block runs wholly before it, ending inside your **Tracks past the meridian** margin (Setup). There
   is no flip at all, and no frames to drop. The note says, for example, *Ends 5 min past its meridian, inside your
   tracking margin; stop by 23:47 at the latest*: stop the run by then, or the mount flips.
2. **Otherwise, flip at the start.** When a full block does not fit before the meridian, the block starts about 12
   minutes before the meridian. The mount flips while you are there at the start, and the rest of the run is on one
   side of the pier. The note says *Start before the meridian and let it flip (~22:40). Pre-flip frames carry no
   weight in the night mean.* (A transit's note differs; see "Notes you will see" below.)
3. **A flip in the middle only as a last resort.** The planner counts a mid-run flip as a heavy cost (as bad as
   starting 4 hours from the best time), so it only places one there when nothing better fits. The block then gets
   *⚠ Meridian flip in the middle of the run (~01:10): a pier-side step in the series*.

**No flip, but not at another target's cost.** Running a block wholly before the meridian puts it earlier in the
night than a flip-at-start block. Sometimes that takes the room another target needed. When targets didn't fit, the
planner tries each no-flip block at flip-at-start instead, and keeps the change only when every target that fitted
still fits and at least one more does. Every block moved this way then says *Flips at the start (not run wholly
before its meridian) so another target fits tonight*. Blocks you locked or set the times of are never changed this
way. Only a room that holds the **whole** block counts as "fits before the meridian": a shorter no-flip run never wins
over a full flip-at-start block.

Fixed-time blocks (transits, timed events) cannot move: their flip falls where it falls, with a note (and a ⚠ when it
is inside the transit).

## The night tabs

Each night has a tab named by its date, for example **Tue 20 Oct**. A **⚠** in front of the name means the night
needs your attention: a block still planned (not yet marked) has a caution you should act on, or the night has a
night-wide ✖ (no dark time). A target that didn't fit, a cloudy forecast, the plain night-wide line *Dew expected
from 04:05* above the plot (a block that the dew reaches, or that starts after the dew onset, has its own *⚠ Dew expected from …*
caution, and that one does mark the tab), and the plain
cautions *Baseline trimmed*, *Ephemeris uncertain*, *This target is no longer in your list* and *This target
is not ticked to plan* do not put a ⚠ on the tab; you still see them on the night itself. A night that has passed says **(past)**.

A tab is built the first time you open it. At the top is the night's line: the date, the dark hours and which darkness
(*Dark 19:42–05:58 (astronomical)*), the Moon (below) and the weather summary (*Clear until 02:00, then 60–80 %
cloud; dew from 04:05*). Under it come any night-wide lines, such as the plain *Dew expected from 04:05* (a
forecast, so no ⚠), or *✖ No dark time tonight: the Sun gets no lower than −15.2° (planning darkness −18.0°); nautical darkness
(Sun below −12°) is possible if you allow it in Setup*.

The Moon is given in the order the dark night meets it: whether it is up or down at dusk, then what it does before
dawn. For example *Moon 62 % (down at dusk, rises 23:10)*, *Moon 48 % (up at dusk, sets 01:35)*, or, when it does not
rise or set in the dark, *Moon 95 % (up all night)* or *Moon 3 % (down all night)*.

![A night tab (Fri 11 Dec (past), its tab marked ⚠): the night's line (Moon 9 %, up at dusk, sets 19:30; clear until 00:00, then about 50 % cloud until 01:00, then overcast until 03:00, then clear) and the plain "has passed: this tab is the record of that night" line, the weather strip (gray bars = cloud %) above the night plot, the DY Peg, U Peg and HD 219134 blocks with the U Peg block selected and drawn bright; the nightly table with its 10 s (est.) exposure and its notes (led by the verdict), the selected block's notes, the Lock, Remove, Move to night… (grayed), Edit times…, Status and Edit mark… (grayed: not marked) row, and the Flats and darks, Didn't fit (WASP-12 b and HAT-P-32 b: transit not all in the darkness; TZ Aur: too little time before its maximum) and Free time boxes](img/06-night-tab.png)

## The night plot

The night plot shows the whole night at a glance. Its design follows the airmass plot of TAPIR by Eric Jensen
(chapter 9).

- **Across:** the time on the site's clock, from 1.5 hours before nautical dusk to 1.5 hours after nautical dawn,
  with the sunset, twilight and sunrise times along the top. The sky is shaded by twilight: lighter at dusk and
  dawn, darkest in astronomical night.
- **Down:** airmass on the left (1.0 at the top), elevation (altitude) on the right. The red dashed line is your
  maximum airmass (*max airmass 2*).
- **Title:** the date, your site's name and the Moon's phase; at the right, the selected block (*Selected: HAT-P-6 b
  (Transit) 19:05–00:36*).
- **Each planned target:** its path through the whole night is drawn faint; its block is drawn bold in its type's
  color (green Transit, navy Variable, plum Campaign), with the airmass at the block's start and end. A label box
  gives its name, start and end, and its distance from the Moon.
- **Transits:** the transit itself (ingress to egress) is a green band with its times (*Transit 20:05–23:36*), its
  baselines a fainter green band.
- **Meridian:** a **▼** marks a meridian flip inside a block (*flip 21:27*); a **|** marks a meridian crossing that
  needs no flip (*meridian 21:05*).
- **The Moon:** a dashed gold line, thicker when fuller.
- **No-transit windows:** hatched, but only where one changed the plan.
- **Locked blocks** and blocks you set the times of have a gold box edge.
- **Weather strip** (above the plot, on the same time axis): gray bars for cloud %, a red line for temperature and a
  blue line for the dew point, the spread (temperature minus dew point) as numbers along the top, a blue fill where
  dew is likely (spread under your Setup threshold), and a dashed line with *dew from 04:05* at the dew onset. With
  no forecast, the strip says *No forecast for this night*.

Point at the plot to read the values under the pointer on the line under it: the time, the target or Moon line
nearest the pointer (airmass and altitude), the block at that time, and that hour's weather. **Click a block** to
select its row in the table; the selected target is drawn bright and thick and every other one fades. Click beside
the blocks to clear it. A legend under the plot repeats these meanings.

The plot grows with the window: a taller window gives a taller plot.

> **Note:** If Matplotlib is missing, the plot's place shows *⚠ Night plot needs matplotlib — run Create
> shortcuts.bat again* on Windows (on a Mac and on Linux it names that system's start file instead). Everything else
> on the page works. See chapter 10.

## The nightly table

One row per block, in time order, tinted by the target's type:

| Column | What it shows |
|---|---|
| **Time** | Start–end on the site's clock. |
| **Target** | The name, with *· locked*, *· set by you*, or the mark (*· Done*, *· Partial*, *· Clouded out*). |
| **RA / Dec (J2000)** | The target's position. |
| **Alt** | The highest altitude in the block and its airmass, e.g. *62° (X 1.13)*. |
| **Meridian** | When the target crosses the meridian; *(flip)* when the mount flips during the block, e.g. *22:44 (flip)* (the flip's time is in the notes), or *23:05 (flip 23:25)* for a late flip (Setup, chapter 4). |
| **Exposure** | The exposure, e.g. *40 s*. *120 s (S/N)* means it was chosen by S/N (**Best precision**, chapter 5). *40 s (est.)* means SHOBS-SCHED estimated it (**Longest safe**: the 1.3.0 way with no SHOBS-FLUX profile and nothing typed in Setup, otherwise by the noise model's peak), and also marks a Best precision exposure that could not keep the peak under the aim (the star is too bright even at the shortest exposure). Your own exposure has no mark. The OBSPlan page and the plan card write *est.* and put the verdict under the exposure (chapter 7). |
| **Frames** | About how many frames fit (*~240*); for a transit also how many fall in the transit (*~240 (~135 in transit)*). |
| **Notes** | The verdict first (new in 1.4.0), then what to know about this block (below), then its cautions. |

Click a row to select it (and pick it out on the plot). The line under the table shows its notes and cautions in
full, each caution on its own line: a ⚠ line for one that needs you, a plain line for information.

### Notes you will see

- **The verdict** (first, on every block that has one): the verdict word with its S/N, then what it rests on, worked
  out for this night's airmass and Moon (chapter 5):
  - *Detectable (S/N 18): a 1.00 % dip against 1.7 ppt per 10-min bin, 9 bins in transit*
  - *Marginal (S/N 7.4): a 0.05 mag range against 6.1 ppt per 10-min bin* (a variable)
  - *Detectable? (S/N ~63, rough estimate): …*: no measured zero point yet, so it is a guess (the "~" says the same);
  - *Out of reach (S/N 3.1, needs 5): …*, or *Out of reach? (S/N ~3.1, needs 5, rough estimate): …*;
  - *Saturates: peak ~140 % of your linear limit at 120 s (shorten it or defocus)* (with *(rough estimate)* after the
    word when the numbers are rough).

  Without a SHOBS-FLUX profile, transits are on **Longest safe**, so their Exposure reads *… (est.)* even though
  their notes give the S/N.
- **Transits**: *Ingress 21:32, mid 22:44, egress 23:56 (±1 min)* and *Baseline 60 min before ingress, 60 min after
  egress*. After a flip at the start the baseline note reads *Baseline 48 min before ingress (after the flip; the
  kept pre-flip frames add more), 60 min after egress*.
- **Timed variables**: *Minimum at 01:14* or *Maximum at 22:05*.
- **Any-time variables**: *About 1.3 cycles (P ≈ 1.75 h)*, how much of the light curve you will cover.
- **Campaigns with a goal**: *Goal: 3 nights a week*, and when it is behind, *Behind its weekly goal (0 of 3 so
  far): moved up one priority level*.
- **No-transit windows**: *No HD 219134 after 04:28 (planet c transit)*.
- **Flips** (equatorial mount; see *Flexible blocks and the meridian flip*): *Ends 3 min past its meridian, inside
  your tracking margin; stop by 03:38 at the latest* (or *Ends at its meridian; stop by 03:40 at the latest*), *Meridian
  flip at ~01:10; drop the frames during the flip*, and *Flips at the start (not run wholly before its meridian) so
  another target fits tonight*. The flip-at-start note depends on the target's type (new in 1.4.0):
  - a variable or campaign: *Start before the meridian and let it flip (~22:40). Pre-flip frames carry no weight in
    the night mean.* One night's mean brightness does not need them.
  - a transit: *Start before the meridian and let it flip (~22:40). Pre-flip frames are kept; SHOBS-P fits the flip
    step.*
    Keep them: SHOBS-P fits the small step the flip leaves in the light curve, and the extra baseline helps.
- **Your choice**: *Placed first: you chose it for this night (Plan this instead)*.
- **Control nights**: *Control night: no transit; the hours and exposure planned for Tue 29 Dec when you added it*. No verdict and no S/N, because
  there is no transit to detect.
- **Dew with heaters on**: *Dew expected from 18:55: heaters on*.
- **Room for the next block**: *Ends 12 min early so DY Peg can start before its meridian*.
- **Clouds**: *Cloud ≥ 70 % forecast for most of this block*. A plain note, not a caution.
- **Your own frame interval**: *Frames every 45 s (your seconds between frames)*.
- **Defocused targets**: *Refocus before and after this block*.
- **Targets with a frame count** (new in 1.7.0): *Stops at your 200 frames*, or *Room for about 150 of your 200 frames*
  when the block had to be shorter.
- Your own notes from the target's Edit dialog.

### Cautions

A caution that needs you to do something carries a **⚠**. One that is only information is a plain line.

| Caution | What it means |
|---|---|
| *Ephemeris uncertain: mid-time ± 25 min* | Information. The transit may come early or late, but the uncertainty is no longer than the block's shorter baseline. Worth observing; consider extra baseline. |
| *⚠ Mid-time uncertain by ± 45 min, longer than the 30 min baseline: the block may miss ingress or egress (Edit times… to lengthen it, or skip it)* | The uncertainty is longer than the shorter of the block's two baselines. Lengthen the block with **Edit times…**, or skip the transit. |
| *Baseline trimmed (next to WASP-12 b)* | Information. It shares the night with another fixed-time target; its baseline is shorter. |
| *⚠ Meridian flip during the transit (23:05)* | The flip falls between ingress and egress. Expect a gap and a step in the light curve. |
| *⚠ Meridian flip in the middle of the run (~01:10): a pier-side step in the series* | A flexible block that could not avoid a mid-run flip. Expect a step in the light curve at the flip. |
| *⚠ Starts 20 min after its meridian: the mount may flip at once (start before 22:40 if you can)* | Start before the meridian time if you can. |
| *⚠ Counterweight up beyond HA ±6 h (04:10)* | Equatorial mount: the target is more than 6 hours from the meridian during the block, so the mount runs counterweight-up. Check your mount allows it. |
| *⚠ Zenith keyhole: 87° at 23:40* | Alt-az mount: the target passes too near the zenith to track smoothly. |
| *⚠ estimate: peak ~45k, near your 32k limit — check a frame* | Your exposure may go past the linear limit. Take a test frame. |
| *⚠ estimate: even 0.75 s may saturate…; defocus* | A star too bright for the shortest standard exposure. Defocus, and write "defocus" in its notes. |
| *⚠ Dew expected from 04:05* | Dew is forecast during the block (*… (before this block starts)* when the dew is already there when the block begins; *…: the block ends there* when the dew setting cut it short). |
| *⚠ A transit falls in this control block (21:58–00:09): it is no control* | The target's ephemeris changed after you added the control night. Remove it, or pick another night. |
| *⚠ Below your limits 03:10–03:40* (or *… at 03:10* for a moment) | One of your own (locked) blocks now runs below your limits. A marked block (Done, Partial, Clouded out) gets no such caution: it is a record of what happened. |
| *⚠ Overlaps your block …* / *⚠ Inside a blackout: …* | One of your own blocks clashes with another or with a no-transit window. |
| *This target is no longer in your list* | Information. A block you locked or set by hand, kept when its target was removed. Remove it if you no longer want it. |
| *This target is not ticked to plan* | Information. A block you locked or set by hand, kept when its target was unticked (it is still in your list). Remove it, or tick the target again. |

*Baseline trimmed*, *Ephemeris uncertain*, *This target is no longer in your list* and *This target is not
ticked to plan* are for your information: they carry no ⚠ and do not put one on the night's tab. The ⚠ cautions
do, while the block is still planned. (A schedule saved by an older version shows them the same way.)

## Change a block

Select a row, then use the buttons under the table. A result line under the buttons says what happened.

Until a block is selected, the buttons and the **Status** box are gray; rest the pointer on one and it says
*Select a block in the table first.* A button that cannot work for the selected block is gray too, with its own
reason.

- **Lock** keeps the block's times through every rebuild (*✔ HAT-P-23 b locked: it keeps its times when you
  rebuild.*). The button reads **Unlock** for a locked block or one you set the times of.
- **Remove** takes the block off this night, and it **stays off** when the night is rebuilt, built again or
  re-reviewed (new in 1.6.0). The *Didn't fit* box then lists it (*TOI-3711 b: you took it off this night*) with a
  **Put it back** button. The other blocks stay where they are; press **Plan this instead** beside a target that can
  now use the room. To drop a target from every night, untick it on the Targets page.
- **Move to night…** moves a flexible block to another night of the schedule. It keeps its place in the sky, so it
  starts about 4 minutes earlier on the clock for each night later (later for an earlier night); the planner checks
  it is still up. The block is kept there (the table says *set by you*), and that night is rebuilt around it. A
  transit or a timed event cannot move: its time is set by the sky, so the button is gray for those, and resting
  the pointer on it says *WASP-12 b happens at a time set by the sky (a transit or a timed event); it cannot move
  to another night.* It is also gray when the schedule has only one night (*There is no other night in the
  schedule: build more nights first.*).
- **Control night…** (new in 1.6.0) is for a transit's block. It repeats that run, the same clock hours and the same
  exposure, on a night when the planet does not transit, so you can see what your setup and sky do on their own. Choose
  the night; only nights of the schedule with no transit in those hours, no block of this target and none of your own
  blocks in the way are listed (when there is none, the button is gray). The block is named *TOI-3711 b control* and is
  exported to ASIAIR and NINA under the star's own name. It keeps the hours and exposure it was added with, so
  **Unlock**, **Move to night…** and **Edit times…** are gray for it: if the transit night's plan changes, remove the
  control and add it again. If a planned target loses its place that night, the result line names it.
- **Edit times…** asks for a new start and end (`HH:MM` on the site's clock). The block is marked *set by you*, keeps
  those times through rebuilds, and the night is rebuilt around it. The times must be between sunset and sunrise, and
  must not overlap a block that stays put (fixed, locked, set by you, or marked).
- **Status** and **Edit mark…** record what happened (see "After the night" below). **Edit mark…** is gray until
  the block is marked (*Set the block's Status first (Done, Partial or Clouded out); then its mark can be
  edited.*).

When the change leaves a problem you should act on, the result line of **Move to night…** or **Edit times…** says
so with a ⚠, for example *⚠ BL Cam set by you: 23:10–01:00. Below your limits 00:40–01:00.* A caution that is only
information follows the ✔ plainly: *✔ BL Cam set by you: 23:10–01:00. This target is not ticked to plan.*

While a build or rebuild runs, these buttons are gray, and so is **Plan this instead** (below): *Wait for the
build to finish: a change now would be lost.*

**The night the clocks go back.** On the night daylight saving ends, one hour happens twice, so a time such as
`01:30` could mean either. In **Edit times…** and in the mark window (below), SHOBS-SCHED takes the one nearest
the time the box held, and a time you did not change keeps its exact value. A target's **Only between** window
(chapter 5) that names a doubled hour gets the widest window: the first 01:30 for its start, the second for its
end.

**The night the clocks go forward.** On the night daylight saving starts, one hour does not happen: the clock
jumps from 02:00 to 03:00 (in the United States). A time typed inside it, such as `02:30`, is read as it always
was, on the clock from before the change: 02:30 becomes 03:30 on the new clock, never an hour early.

## Flats and darks, didn't fit, free time

Under the table are three boxes.

![Another past night (Thu 10 Dec) with the HD 219134 block selected after it was marked Done: the hatched window where HD 219134 b transits, the table's row reads "HD 219134 · Done", and the line under the table ends "Recorded: 17:50–19:45, 0.75 s × 210 (from the frames)."; the Status box shows Done and Edit mark… is live, with the result line "✔ HD 219134: Done, 17:50–19:45, 210 frames (from the frames)." under the buttons; and the Flats and darks, Didn't fit and Free time boxes](img/06-night-tab-lower.png)

**Flats and darks to shoot.** For example *Flats: one set at the night's camera angle; a meridian flip's 180° turn
needs no new flats*, and *Darks to shoot: 0.75 s, 45 s, 60 s*. A defocused target adds *flats at the defocus position
too*. List the darks you already have under **Darks you already have** in Setup's **Suggestions and darks** box
(chapter 4), for example `60, 120, 180`. *Darks to shoot* then lists only the exposures your library does not cover,
and when it covers them all the line says *Darks: all on hand (45 s, 60 s)*.

Why one set of flats is enough after a flip: a flip turns the camera 180° with the telescope, so the dust and
vignetting stay where they were relative to the sensor. A rotator angle change is different, which is why the plan
keeps the camera angle fixed.

**Didn't fit, and why.** Every ticked target for this night that got no block, with the reason and its next chance, for example:

- *WASP-12 b: collides with HAT-P-23 b; next chance Fri 23 Oct*
- *BL Cam: below your limits all night (highest 24°; limit 30° there); next chance Mon 26 Oct*
- *DY Peg: no free stretch of 45 min left tonight (longest 19 min, after slewing and focusing); next
  chance Wed 04 Nov*. The minutes are less than the Free time box shows, because the slew (and a refocus after a
  defocused block) must fit in too.
- *KELT-1 b: no transit tonight*
- *BL Cam: Moon too close (38° at best; default for a gibbous Moon 50°)*, or for a transit *Moon too close during
  the transit 22:10–00:45 (31°; your limit 40°)*. The words in brackets say which limit was used: *your limit 40°* is
  the target's own **Moon at least**; *default for a gibbous Moon 50°* (crescent, quarter, gibbous or full) is Setup's
  **Moon distance at least** by phase; *Setup's default 30°* is its **Fixed** value (chapter 4).

When another block took the room (a collision, or no free stretch left), a green **Plan this instead** button appears
under the line. It rebuilds the night with that target first, before transits and timed events too (new in 1.6.0);
the one that gave way then appears here instead, with its own button. When there is room for both, both stay. The choice
holds when the night is built again; the newest choice wins. The button does not appear when only blocks you locked, set
or marked are in the way (*… your own blocks leave it no room*): change those first. It only ever plans a ticked target.
The result line says *✔ Rebuilt with WASP-12 b first.* and names any target that lost its place (*No longer planned that
night: HAT-P-23 b.*), or *✖ Still didn't fit: …* when it cannot be done.

A target you removed from the night is listed here too, with **Put it back**.
Both buttons are gray while a build or rebuild runs (*Wait for the build to finish: a change now would be lost.*).

**Free time.** Gaps of 15 minutes or more in the dark with nothing planned, for example *Free 00:36–01:02 (26 min)*. A good place
for an extra any-time variable, or for flats and darks.

## Weather and dew

The forecast comes from Open-Meteo for your site each time you build or re-review. It is shown:

- in the night's line (the summary),
- in the weather strip over the night plot,
- in the blocks' cautions (dew) and notes (cloud),
- on the plan card.

Why dew matters for photometry: a dewing corrector or mirror dims the stars gradually, which looks like a slow
trend in your light curve, or ruins a transit's egress. With **End campaigns and variables at dew
onset** chosen in Setup, flexible blocks end at the dew onset (*⚠ Dew expected from 04:05: the block ends there*). When the
dew comes so early that no useful block is left before it, the target is planned anyway, with *⚠ Dew expected from
18:55*, and you decide. Fixed-time blocks are not cut either: a transit happens when it happens. With **Plan through it
(dew heaters on)** nothing is cut and the dew is a plain note.

Cloudy hours are not removed from the plan. A block that is mostly under 70 % cloud or more gets the note *Cloud ≥
70 % forecast for most of this block*. It is a plain note, not a ⚠, and it does not put a ⚠ on the night's tab: the
plan stays, because forecasts change, and you decide on the night.

## After the night: mark what happened

1. Open the night's tab.
2. Select a block.
3. Choose its **Status**: **Done**, **Partial** or **Clouded out**. A small window opens (below); **Save** puts the
   mark on. **Cancel** (or Escape) leaves the block as it was.

The empty entry at the top of the **Status** list clears a mark, and with it whatever was recorded for the block:
*✔ BL Cam: mark cleared (planned, not marked); its recorded times and note went with it (mark it again to record
them).* (The second half only appears when there was something recorded.)

Marked blocks stay where they are on rebuilds, and the table shows the mark. Done and Clouded out rows are grayed.

What each mark means for the planner:

| Mark | Counts toward a campaign's weekly goal? | Target back in the pool for later nights? |
|---|---|---|
| **Done** | Yes | No need |
| **Partial** | No (counts as missed) | Yes |
| **Clouded out** | No (counts as missed) | Yes |

### What really happened (new in 1.5.0)

**Done** and **Partial** open a window titled with the mark and the block (*Done: HD 219134*); its first line adds the
night (*Done: HD 219134, night of Fri 04 Dec*). It holds:

- **Lights folder**, with **Browse…** and **Read frames**. When SHOBS-DATA is installed, SHOBS-SCHED fills in the
  night's folder from SHOBS-DATA's library (for example `W:\Exoplanet\HD 219134\4Dec26\Lights`) and says *Found in
  SHOBS-DATA's library: Read frames to fill the values from it.* Night folders you named by hand are found too, when
  the name starts with the date as day, three-letter month and year, written together or with spaces (`29Nov2026`,
  `29 Nov 2026`, `29Nov26_run2`), or as year-month-day (`20261129`, `2026-11-29`); other styles (`29-Nov-2026`,
  `2026_11_29`, `Nov29_2026`) are not read. A planet written without its letter is found too (`55 Cnc` for 55 Cnc e),
  and so is one written with it in brackets (`HD 219134 (b)`) or a TOI candidate (`TOI-3462.01` finds `TOI-3462`).
  A MicroObservatory folder (with MOBS in its name: `4Dec26 MOBS`, `4Dec26_MOBS`) beside your own night folder is
  not the one picked. Without SHOBS-DATA it fills in the last folder you used (*The last folder you used: Read
  frames if it is this night's.*), or leaves the box empty (*Browse… to the night's Lights folder to fill the values
  from its frames, or type them.*). The folder is looked for in the background: the window opens at once, its own
  busy bar (lower left of the window) and the line under the folder both say *Looking for this night's Lights
  folder…*, and the folder fills in when it is found. A folder you typed or browsed to in the meantime is kept. If
  the search fails, the line says so: *The search for this night's Lights folder failed (…); Browse… to it, or type
  the values.* **Browse…** picks a folder and reads it at once. **Read frames** is gray until there is a
  folder (*Choose the night's Lights folder first (Browse…).*, or *Looking for this night's Lights folder…* while
  the search runs) and while it is reading.
- **Read frames** reads the headers of the light frames in that folder (never the frames themselves, and it changes
  nothing). A frame counts when its `OBJECT` names the target (any spelling: *HD 219134 b*, *HD219134*), or else when
  it points within 10′ of the target. The line under the folder then says, for example, *✔ 612 frames of HD 219134
  read (14 other frames skipped).*, and the four boxes below are filled from the frames: the first frame's start, the
  last frame's end, the most common exposure and the number of frames. Darks, flats and biases in the folder are
  skipped. When no frame is the target's: *No frames of HD 219134 found in this folder. Pick another folder, or type
  the values.* Only frames taken on this night count (noon to noon on the site's clock): frames of the target from
  other nights in the same folder are left out and counted (*… 212 frames of other nights skipped*), so last week's
  folder or a folder of several nights never fills in the wrong times. The busy bar in the window's lower left shows
  the count while it reads.
- **Start**, **End** (`HH:MM`, site clock), **Exposure (s)** and **Frames**. They start with the planned values (the
  gray line under them repeats the plan). You can type over any of them.
- **Note**: one line of your own, for example *autofocus late* or *cirrus after 23:30*.

![The Done: HD 219134 window for the night of Mon 16 Nov after Read frames: the Lights folder W:\Variables\HD219134\16Nov26\Lights with Browse… and Read frames, "✔ 210 frames of HD 219134 read.", Start 18:52, End 20:52, Exposure 0.75 s and Frames 210 filled from the frames, the gray line "Planned 21:10–23:10, 1 s × 1800. Save as it is = as planned.", a note, and Save and Cancel](img/06-mark-window.png)

**Save** with the planned values left as they are means "as planned": nothing extra is recorded, and the History page
says *as planned*. Typing the planned values back after a read also means "as planned". Values read from the frames, or typed, are recorded with the mark; the line under the table then
says, for example, *Recorded: 20:14–02:22, 30 s × 612 (from the frames).* and *Your note: autofocus late*.

**Clouded out** opens a smaller window with only the **Note**. A note is optional: press Enter to save without one.

![The Clouded out: HD 219134 window for the night of Thu 19 Nov: only the Note box (here "Overcast until 04:00; no frames taken."), the gray line "A note is optional: Enter saves without one.", and Save and Cancel](img/06-mark-clouded.png)

**Edit mark…** opens the same window again for a marked block, with what was saved.

> **Tip:** The Lights folder that was read is remembered with the block, so **Edit mark…** opens on it.

## Re-review: roll the week forward

**Re-review schedule** moves the schedule on to tonight:

1. Nights before tonight go into the history, with their marks and what was recorded.
2. The schedule keeps its length (seven nights stays seven nights), so new nights are added at the end.
3. Everything that is not locked, set by you or marked is rebuilt, with a new forecast. Targets clouded out or only
   partly observed are back in the pool and get planned again where they fit.

If any block on a past night was never marked (locked or not), SHOBS-SCHED asks first, for example *6 blocks on past
nights were never marked (BL Cam, DY Peg, HD 219134). Unmarked blocks go to the history as not marked (not Done).
Mark them now, or go on anyway?* **Mark them now** opens the first such night with its block selected, and does not
re-review yet: mark the blocks, then press **Re-review schedule** again. **Go on anyway** re-reviews. **Cancel** does
neither. Like **Build schedule**, it also asks about blocks you locked or set by hand whose targets are unticked or
removed (see "Build a schedule" above).

The busy bar says *Re-reviewing 7 nights…* while it works, and the line under the controls reports the result as for a build.

## History (new in 1.5.0)

**History**, the button under the four steps in the sidebar, lists every block of every past night: what was planned
and what happened. It is a look back, not a step: **Back** returns to the page you came from. It only shows; marks are
changed on the Schedule page.

Its subtitle reads: *What was planned on past nights and what happened. Mark blocks on the Schedule page (Done,
Partial, Clouded out); grayed rows were replaced by another block that night and are not counted.*

**What it lists.** Every block that has gone into the history (by **Re-review** or a later **Build**), every block of
the nights still in the schedule that are already past, and any block already marked on a later night.

**The table**, one row per block:

| Column | What it shows |
|---|---|
| **Night** | The night, by the date it starts on, with the year, in Setup's **Dates** style (*Fri 04 Dec 2026*). |
| **Target**, **Mode** | The block's target and its SHOBS-P mode (V, T or D). |
| **Status** | *Done*, *Partial*, *Clouded out*, *Not marked*, or *Replaced* (below). |
| **Planned** | The planned times (*20:10–02:30*). Records from before 1.5.0 kept only the length (*325 min*). |
| **Actual** | Done and Partial: the recorded times and minutes (*20:14–02:22 (368 min)*), or *as planned (380 min)* when nothing was recorded; records from before 1.5.0 say *as planned (not recorded)*. Others: —. |
| **Exposure**, **Frames** | Done and Partial: the recorded values, else the planned ones. |
| **Note** | Your note. |

**Replaced.** On a busy night the plan sometimes changes at the telescope: you observe another target in a block's
place and mark only that one. A block that was never marked and overlaps a Done or Partial block of the same night
(by that block's planned times; or, when it has recorded times, when they cover at least half of the unmarked block)
is shown grayed as *Replaced*, with *not counted* under Actual, and it counts nowhere in the summary. Records from before
1.5.0 kept no times, so for them "the same night has a Done or Partial block" is enough.

**Sort by** **Night (newest first)**, the default, or **Target (A–Z)** (each target's nights newest first). Clicking a
column heading sorts by that column instead (▲); a second click reverses it (▼). Choosing **Night** or **Target**
again goes back to that order.

**The summary**, above the table: *Nights planned 26 · Clear nights (a Done) 15 of 26 (58 %) · Hours observed 41.5 of
58.0 h · Not marked 6* (and *Replaced 2 (not counted)* when there are any). Hours observed are Done and Partial
blocks, by their recorded times where there are some, else as planned. Under it, each target's count (*HD 219134: 12
Done, 2 Partial, 5 Clouded*) and the clear nights of the last six weeks, Monday to Sunday (*30 Nov 3/5*; the Monday's date follows Setup's **Dates**:
*Nov 30 3/5*, or the full date *2026-11-30 3/5* in the ISO style).

![The History page, sorted by night (newest first): the summary (Nights planned 25 · Clear nights (a Done) 6 of 25 (24 %) · Hours observed 13.2 of 122.2 h · Not marked 51 · Replaced 2 (not counted)), the per-target line and the clear nights by week; the table from Sun 06 Dec 2026 back to Tue 17 Nov 2026 (the Night column in Setup's Dates style) with HD 219134's Done nights and their recorded times and frames, a Clouded out night with its note, a grayed U Peg row marked Replaced (not counted), the Not marked rows, and Export CSV… and Back](img/06-history.png)

**Export CSV…** saves the rows as listed (in the order shown) as a CSV file for a spreadsheet: the night (ISO date),
target, mode, status, planned start, end and minutes, actual start, end and minutes, exposure, frames, where the
values came from (*frames*, *typed* or *as planned*) and the note. Times are on the site's clock, like everywhere in
SHOBS-SCHED; the first line says so and names the version. The button is gray while the list is empty; resting
the pointer on it says *No past nights to export yet: blocks show here once their night has passed (or once
marked).*

## Weekly goals for campaigns

A campaign with a **Goal** (nights a week, in its Edit dialog) is paced through the week, Monday to Sunday:

- **Done** nights count, and so do nights already planned for it earlier in this schedule. Partial and Clouded out
  nights do not.
- A campaign is **behind** when it cannot reach its goal without tonight, or is behind an even pace through the week.
  A goal of 1 is behind from Monday until it has a night; a goal of 2 is behind from Monday until it has one night,
  and from Thursday until it has two.
- A campaign that is behind is placed one priority level higher. If there is no room at all, it may shorten other
  flexible blocks (toward their shortest useful length) to get its night.

The Targets page's **This week** column shows the progress, for example *2 of 3 this week*.

## Warnings about the schedule itself

- **Setup or targets changed.** After you save a change in Setup, or change a ticked target (tick, untick, edit,
  priority), the schedule was built from the old values. The page says *⚠ Setup or targets changed since this
  schedule was built: press Build schedule (or Re-review) to rebuild it with the changes.* The OBSPlan page shows a
  similar warning, and still lets you print and export. Unticked suggestions coming and going do not count.
- **The schedule starts before tonight.** A plain line, because it is a routine morning step: *The schedule starts
  on Mon 19 Oct, before tonight. Mark what happened and press Re-review schedule to roll it forward.* Past nights
  stay visible as a record, with a plain line above the plot: *Mon 19 Oct has passed: this tab is the record of
  that night (mark what happened, then Re-review schedule).*
- **Every night has passed.** *⚠ Last built for Thu 22 Oct (past): press Build schedule.*

---

Previous: [5. Targets](05-targets.md) · Next: [7. OBSPlan](07-obsplan.md)
