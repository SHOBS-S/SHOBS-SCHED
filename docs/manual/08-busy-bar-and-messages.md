# 8. The busy bar and messages

SHOBS-SCHED tells you what it is doing in three ways: a **busy bar** while it works, a **result line** when it has
finished, and the **status strip** along the bottom of the window for the latest news (its words are the **status
line**). This chapter explains each, says what a **gray button** means, and lists the messages you will meet most
often.

## The busy bar

Whenever SHOBS-SCHED is working on something that takes more than a moment, a busy bar appears at the **lower left of
the window**, in the status strip. A small **green** bar moves back and forth on the navy strip, and the words beside
it say what the program is doing. This is the same in every SHOBS program: the same green as SHOBS-P's busy bar, so
it stands out against the dark strip. (Before 1.3.0 SHOBS-SCHED's bar was blue, which was hard to see there.)

![The green busy bar at the lower left of the window, on the navy status strip, with "Finding suggested variables (VSX at VizieR; up to a minute or two)…" beside it](img/08-busy-bar.png)

You see it while SHOBS-SCHED is:

| Job | The words say, for example |
|---|---|
| Looking a target up (Targets page, **Add**) | *Looking up WASP-12 b…* |
| Filling in the Targets lists' next events | *Working out each target's next event…* |
| Looking up a star's planets for a new campaign | *Looking up the star HD 219134…* (or *Looking up HD 219134's known planets…* when its position is already known) |
| Finding suggestions | *Finding suggested transits…* (while the planet list and any Priority lists load), *Finding suggested transits: transits of each planet… 121 of 640*, then *Finding suggested transits: the best with their most precise ephemeris… 12 of 50*; *Finding suggested variables (VSX at VizieR; up to a minute or two)… 251 of 1200* |
| Checking comp stars first (Build, Re-review; 1.4.1) | *Checking comp stars for GSC 03308-00462 (1 of 3)…* — only for ticked targets with no SHOBS-P series and no saved comp check; after two targets in a row get no answer it stops asking for the rest |
| Getting the weather (Build, Re-review) | *Getting the forecast from Open-Meteo…* |
| Building the schedule | *Building 7 nights…*, *Re-reviewing 7 nights…*, *Working out twilight and Moon times…*, *Rebuilding Mon 02 Nov…* |
| Checking transit ephemerides (at startup, and when you tick or keep a transit) | *Checking transit ephemerides at the NASA Exoplanet Archive…* |
| Drawing the night plots for the printed card | *Drawing the night plots for the plan card… 3 of 7* |
| Checking comparison stars (Edit dialog, **Check comps**) | *Asking APASS (VizieR) for comparison stars…* (in the dialog's own busy bar) |
| Reading a night's frames (mark window, **Read frames**; 1.5.0) | *Reading the frames' headers… 251 of 612* (in the window's own busy bar) |
| Looking for the night's Lights folder (mark window, as it opens) | *Looking for this night's Lights folder…* (in the window's own busy bar, and on the line under the folder meanwhile) |

Some things to know:

- **A multi-step job changes its words step by step.** **Build schedule**, for example, first says (when there are
  comps to check) *Checking comp stars for …*, then *Getting the forecast from Open-Meteo…*, then *Building 7 nights…*, then *Working out twilight and Moon times…*.
- **When the count is known, the words carry it.** A suggestion search says how far it has got, *… 12 of 40*. The
  bar itself still moves back and forth; it never fills up.
- **A search in two passes names each pass, and each counts up on its own.** **Find suggested transits…** first
  works out the transits of every planet in the Archive's list (*Finding suggested transits: transits of each
  planet… 291 of 302*), then checks the best of them again with each planet's most precise ephemeris (*Finding
  suggested transits: the best with their most precise ephemeris… 12 of 50*).

![The green busy bar with "Finding suggested transits: the best with their most precise ephemeris… 11 of 23": the second pass of the search](img/08-busy-bar-find.png)

- **Dialogs have their own busy bar**, green like the main one. The Edit dialog's planet lookup, for example, shows
  its busy bar at the **dialog's** lower left (*Looking up HD 219134's planets at the NASA Exoplanet Archive…*, or *Asking APASS
  (VizieR) for comparison stars…* after **Check comps**), so the main window stays free.
- **You can keep working.** Lookups, searches and builds run in the background; the window stays responsive. The only
  thing that waits is the schedule itself: while a build runs, **Build schedule**, **Re-review schedule** and the
  buttons under a night's table are gray (see "Gray buttons" below).

When the job is done, the busy bar disappears first (unless another job is still running), and then the result
appears, so the job's last words never sit beside its result.

## Result lines: ✔, ⚠ and ✖

When a job finishes, a short **result line** appears next to the button you pressed: beside **Add** on the Targets
page, under the night's heading on the OBSPlan page, and so on. **Build schedule** and **Re-review schedule** put
their result only on the line under the Schedule page's controls (*✔ Built 7 nights: 11 blocks.*), not beside the
button. It starts with an icon and is colored to match:

| Icon | Color | Meaning | Example |
|---|---|---|---|
| **✔** | blue on white | Done, as asked. A plain note may follow (a saved copy used, the forecast's age). | *✔ Added DY Peg (VSX).* |
| **⚠** | dark amber on pale yellow | Done, but something is serious enough to need you: a caution to act on, something left out. | *⚠ Copied 2 targets for Tue 20 Oct; left out (no coordinates): DY Peg. In ASIAIR's Plan: Add → Import, and paste. Position angle 0.00° (set your usual camera angle in Setup).* |
| **✖** | red | Not done, and why. | *✖ The NASA Exoplanet Archive did not answer (service unavailable, HTTP 503) and there is no saved copy for WASP-12 b. Try again later.* |

A short **✔** line beside a button, such as **✔ Done** or *✔ Added DY Peg (VSX).*, fades after a few seconds. A **⚠**
or **✖** line, and any ✔ line that carries extra information, stays until the next action, so you have time to read
it.

**A ⚠ is kept for what is serious and needs you.** News that needs nothing from you has no ⚠: it is a plain note
after the ✔ (*✔ Built 1 night: 3 blocks. Forecast from 2 h ago.*), or a plain line with no icon (*DY Peg is already
in the list (selected below).*, *Not added.* after your own Cancel, the night-wide forecast *Dew expected from
04:05*, *Enter your site on the Setup page first…* on a new install).

The same icons and colors are used everywhere: in the night's warnings, in the table's notes, on the Setup page, in
the plan card. You never need color alone to tell them apart.

## Gray buttons

A button that cannot work right now is **gray**. Rest the pointer on it and a small note says why, so you never
have to press a button to find out that it will not work. For example:

| Gray button | When | The note says |
|---|---|---|
| **Add** (Targets) | Nothing typed. | *Type a name first: a planet (WASP-12 b), a variable (DY Peg) or any star (its name, Gaia DR3 number or RA and Dec).* |
| **Find suggested transits…**, **Find suggested variables…** (Targets) | The site is not entered. | *Enter your site on the Setup page first (latitude, longitude, time zone).* |
| **Check comps** (Edit dialog) | The target has no position. | *The target has no position yet (RA and Dec under Target).* |
| **Look up and add** (Edit dialog, no-transit windows) | The planet box is empty. | *Type the planet's name (e.g. HD 219134 c), or just its letter (c).* |
| **Edit…**, **Remove**, **Keep** (Targets) | No fitting row is selected. | *Select one target in the lists to edit it.* and so on. |
| **Build schedule**, **Re-review schedule** | A build is running, or the site is not entered; for Build, also when no target is ticked. | *A build is running.*, *Enter your site on the Setup page first (latitude, longitude, time zone).*, *No targets are ticked to plan: tick ☑ one or more on the Targets page.* |
| **Lock**, **Remove**, **Move to night…**, **Control night…**, **Edit times…**, **Status**, **Edit mark…** (a night's tab) | No block is selected, or a build is running. | *Select a block in the table first.*, *Wait for the build to finish: a change now would be lost.* |
| **Move to night…** | The block is marked, is a transit or a timed event, or the schedule has one night. | *This block is marked (it is a record of what happened); clear its Status first to move it.*, *… happens at a time set by the sky (a transit or a timed event); it cannot move to another night.*, *There is no other night in the schedule: build more nights first.* |
| **Edit mark…** | The block is not marked yet. | *Set the block's Status first (Done, Partial or Clouded out); then its mark can be edited.* |
| **Plan this instead**, **Put it back** (a night's tab, Didn't fit) | A build is running. | *Wait for the build to finish: a change now would be lost.* |
| **Control night…** (a night's tab) | The block is not a transit's, is a control night already, or the schedule has one night. | *Select a transit's block: a control night repeats its hours and exposure on a night without one.*, *This is a control night already.*, *There is no other night in the schedule: build more nights first.*, *No other night of the schedule suits a control: …* |
| **Unlock**, **Move to night…**, **Edit times…** (a night's tab) | The block is a control night. | *A control night keeps the transit night's hours. Remove it if you no longer want it; Control night… on the transit's block adds one on another night.* |
| **Print plan card** (OBSPlan) | No night is ticked, or the plots are still drawing. | *Tick one or more nights above first.*, *Still drawing the night plots for the plan card: it opens when they are done.* |
| **Read frames** (mark window) | No folder yet, the folder is still being looked for, or it is reading. | *Choose the night's Lights folder first (Browse…).*, *Looking for this night's Lights folder…*, *Reading the frames…* |
| **Export CSV…** (History) | The list is empty. | *No past nights to export yet: blocks show here once their night has passed (or once marked).* |
| The **Fixed** box and the four **By phase** boxes (Setup, Moon distance) | Another Moon setting is chosen. | *Used when Fixed is chosen above.*, *Used when By Moon phase is chosen above.* |

The button comes back by itself as soon as it can work. Should you reach a gray button's action another way (with
the keyboard, say: **Enter** in the empty **Add** box), a plain line says the same thing, with no ✖.

Every button darkens and looks pressed in while you press it, so you can see that the click landed.

## The status strip

The status strip runs along the bottom of the window:

1. **Its first line** holds the latest news from anywhere in the program, colored like a result line, for example
   *✔ Setup saved.* or *✔ Built 7 nights: 11 blocks.*
2. **Its second line** is a short credits line: *© Shiloh Hill Observatory*, *Data: NASA Exoplanet Archive, AAVSO
   VSX, CDS (VizieR, SIMBAD), Open-Meteo, ExoClock, ExoFOP, APASS*, *Night plot after TAPIR* and *Full list: Credits and sources*.
3. **The busy bar** appears at the left end of the first line, before the news, while the program works.
4. **A newer version** (1.4.1): at the right end of the first line, in light blue and underlined, *SHOBS-SCHED 1.4.2
   is available: … — click for details*. Other news never replaces it. See chapter 2, "Updating to a new version".

If something unexpected goes wrong inside the window, the status strip says *✖ Something went wrong: … Details are in
…\sched.log.* See chapter 10.

## Common messages

"…" stands for the names and numbers filled in.

### Anywhere

| Message | What it means | What to do |
|---|---|---|
| *Enter your site on the Setup page first (latitude, longitude, time zone).* (on the Schedule page: *…; then build.*) | A plain line: the site is incomplete. Nothing failed, so there is no ✖; **Build schedule**, **Re-review schedule** and the two **Find** buttons are gray meanwhile. | Fill in Setup and **Save**. |
| *✖ This copy of SHOBS-SCHED is missing ….py (or it did not load), so this part cannot run.* | A program file is missing or damaged. | Unzip SHOBS-SCHED again. |
| *✖ Something went wrong: … Details are in ….* | An unexpected error. | Note what you were doing; see chapter 10. |
| *✖ The target list could not be saved (the file is not writable).* | Your user folder could not be written. | Check the disk and its permissions. |

### Setup

| Message | What it means | What to do |
|---|---|---|
| *✖ Not saved: Latitude is empty: (degrees, north positive).* | A required value is missing. | Type it. |
| *✖ Not saved: … must be between … and ….* (or *… must be at least ….*, *… must be at most ….*) | A value is out of range. | Check its units and sign (west longitudes are negative). |
| *✖ Not saved: … must be a number (you typed “…”).* | Not a number (`nan` and `inf` do not count as numbers). | Type a number. |
| *✖ SHOBS-SCHED cannot write its settings file (…): changes last only until it is closed. Check that the folder can be written to.* | A standing line at the top of Setup: your user folder, or the settings file, cannot be written. | Check the disk and the folder's permissions, then start SHOBS-SCHED again. |
| *SHOBS-P's settings file could not be read (SHOBS-P may have been saving it); its values were not used this time.* | At the top of Setup: SHOBS-P's file was there but could not be read at that moment. | Start SHOBS-SCHED again later. |
| *SHOBS-P's settings file could not be opened (…); its values were not used this time.* | At the top of Setup: SHOBS-P's file is there but could not be opened (locked while SHOBS-P saves it, or no permission); the brackets hold the computer's own words. | Start SHOBS-SCHED again later; check the file's permissions if it stays. |
| *SHOBS-P's settings file was written by a newer SHOBS-P; update SHOBS-SCHED to read it. Its values were not used.* | SHOBS-P is newer than this SHOBS-SCHED knows. | Install the newest SHOBS-SCHED (chapter 2). |
| *SHOBS-P's settings have no site …; enter it here.* (*…; enter them here.* for more than one) | SHOBS-P's file has only part of a site, and the box here is empty too. Said only until SHOBS-SCHED has the value itself. | Type the missing value on Setup and **Save**. |
| *✖ Not saved: Time zone “…” is not a zone name SHOBS-SCHED knows…* | A typed zone name is wrong. | Pick one from the list. |
| *✖ Not saved: Horizon line 3 (“…”) is not two numbers: azimuth and altitude.* | A horizon line cannot be read. | Fix or delete that line. |
| *⚠ Site name cleared: it was SHOBS-P's telescope name (…)* | An older SHOBS-SCHED copied SHOBS-P's telescope name into the site name. | Type your observatory's name and **Save**. |
| *✖ … could not be read: it does not start like a FITS file (no SIMPLE card). Nothing changed.* | The file chosen for **Read from a FITS frame…** is not FITS. | Choose a `.fits` frame from your camera. |

### Targets

| Message | What it means | What to do |
|---|---|---|
| *✔ Added … (NEA, most precise).* | A transiting planet was added with its most precise published ephemeris from the NASA Exoplanet Archive. | Nothing to do. |
| *✖ No planet, variable star, SIMBAD object or Gaia star is called …. Check the spelling; a star SIMBAD does not list can be added by its Gaia DR3 number (…), a name with its position (…) or its RA and Dec (…).* | Every service answered, and none knows the name. | Check the spelling; for a star SIMBAD does not list, type its Gaia DR3 number, a name with its position, or its RA and Dec (chapter 5). |
| *✖ Gaia at VizieR did not answer (…) and there is no saved copy for Gaia DR3 …. Try again later.* | A Gaia number SIMBAD does not know, and Gaia's table could not be reached (or only VizieR's mirrors answered, with no rows: *only VizieR's mirrors answered, and their copy had no rows; the CDS did not answer*). | Try again later, or type the star's RA and Dec. |
| *✖ Gaia DR3 has no source …. Check the number.* | Gaia answered: there is no star with that number. | Check the number (DR2 and DR3 numbers differ). |
| *✖ … reads as a position, but not one SHOBS-SCHED can use. Type the RA in hours and the Dec in degrees (02 48 12.2 +50 52 55), or both in decimal degrees with the RA's point (42.0508 +50.8819); RA under 24 h, Dec from -90 to +90, minutes and seconds under 60.* | Only numbers were typed, but not a position SCHED can read. | Type it in one of the forms given. |
| *✔ Added … (Gaia DR3).*, *✔ Added … (APASS name).*, *✔ Added J… (typed position).* | A star SIMBAD does not list was added from its Gaia number, its name's position or the RA and Dec you typed (new in 1.5.0). A plain note follows when SIMBAD, the Archive or VSX did not answer, or a saved Gaia copy was used. | Nothing to do. |
| *✖ … did not answer (…) and there is no saved copy for …. Try again later.* | A service is down, or you are offline, and the name was never looked up before. | Try again later. |
| *✖ SIMBAD did not answer (…; its mirror: …) and there is no saved copy for …. Try again later.* | SIMBAD is in trouble, not your name: SIMBAD at CDS did not answer, and neither did its mirror at IDIA (Cape Town). The first reason reads *SIMBAD reported a problem on its side* when SIMBAD answered with an error of its own. For a planet host star you do not see this: its position then comes from the NASA Exoplanet Archive instead. | Try again later. The name is not wrong. |
| *✔ Added … (…). … did not answer (…); using the copy from … ago.* | A saved answer was used (a plain note after the ✔). | Fine for planning; it refreshes when the service answers. |
| *… is already in the list (selected below).* | You added a target twice. Its row is selected. | Nothing to do. |
| *Not added.* | You pressed **Cancel** in a window that **Add** opened. | Nothing to do. |
| *✖ Not saved: A transit target needs its period and Tc: type them under Ephemeris, or Cancel to keep the ones it had.* | In the Edit dialog: the Period or Tc box of a transit was emptied. | Type them again, or **Cancel**. |
| *✖ SIMBAD lists … as a planet, but the NASA Exoplanet Archive has no transit ephemeris under that name. Try its Archive name (for example WASP-12 b), or type the planet's values by hand.* | A planet SIMBAD knows but the Archive does not (under that name). | Try its Archive name, or add the star and type the ephemeris. |
| *✔ … Planet list: …* after **Find suggested transits…** | The Archive's planet list could not be refreshed (a plain note after the ✔). | The saved list was used; suggestions may miss the newest planets. |
| *✔ … suggested transits found, soonest first. Used priorities from ExoClock … (… planets) and ExoFOP SG1 … (… TOIs), either list: … planets searched, … of them not in the Archive's list.* | **Find suggested transits…** with a Priority chosen. | Nothing to do. |
| *✔ … ExoFOP did not answer (…) — searched without its priorities.* or *✔ … ExoClock's list now needs a login (HTTP 403) — searched without its priorities.* | A Priority list's server is down, or the list sits behind a login now. The search ran without it (or with its saved copy: *…; using the saved copy from … ago*). | Fine for now; try again later. |
| *✖ No suggestions: …. ExoClock answered, but its list is not in the form SCHED knows (a format change or a SCHED bug; please report it). Untick its priorities to search without it.* | A Priority list arrived in a form SHOBS-SCHED can't read. | Please report it (chapter 10); untick that list's priorities (or ExoFOP: **Don't use**) to search meanwhile. |
| *Done: no new full transits fit … with Setup's “Suggestions and darks” filter (planets already listed are not suggested again).* | No transit passed the filter. | Look at more nights, or widen the filter in Setup (chapter 4). |
| *✔ Added … (NASA Exoplanet Archive). Position from the NASA Exoplanet Archive (SIMBAD did not answer).* | A star's position came from the Archive, not SIMBAD. | Nothing to do; the position is good. |
| *✖ Could not find …'s position: Neither SIMBAD nor the NASA Exoplanet Archive knows …. Check the spelling; a star SIMBAD does not list can be added by its Gaia DR3 number (…), a name with its position (…) or its RA and Dec (…).* | Neither service knows the star. | Check the spelling, or give the star by one of those three ways. |
| *… has … block(s) you locked or set by hand on …. A rebuild keeps blocks set by hand even when the target is no longer planned. Remove it/them too? (Cancel keeps it/them in the schedule, with a note that the target is not planned.)* (after **Remove**: *… even when the target is gone.*) | A question, after you untick or **Remove** a target that has blocks you locked or set by hand on tonight or later nights. | **Remove** takes the blocks out; **Cancel** keeps them. |

### Schedule

| Message | What it means | What to do |
|---|---|---|
| *No targets are ticked to plan (☑ on the Targets page).* | Nothing to build (a plain line; **Build schedule** is gray). | Tick targets on the Targets page. |
| *✔ Built …. Forecast from … ago.* | A saved forecast was used; the note says how old it is. | Nothing to do. |
| *✔ Built …. Open-Meteo did not answer (…); using the forecast from … ago.* | The forecast could not be fetched; a saved one was used. | Fine; build again later for a newer forecast. |
| *✔ Built …. No forecast (…), so it was built without weather; build again later for the weather.* | The forecast could not be fetched and none was saved. | Fine; build again later for the weather. |
| *✔ Built …. No forecast (…; the saved forecast does not reach these nights), so it was built without weather; build again later for the weather.* | The forecast could not be fetched, and the saved one has no hours for the nights built (past nights, or nights beyond its days). | Fine; build again later for the weather. |
| *✔ Built …. Comp stars not checked for … (APASS did not answer): their exposures are judged on the target alone.* | The comp check before the build got no answer from APASS. | Fine; build again later, or press **Check comps** in the target's Edit dialog. |
| *… has/have … block(s) you locked or set, outside the nights you are building. Keep it/them (build … nights from …), or drop it/them? Marked blocks are kept in History either way.* | A question when you press **Build schedule** and the new nights leave out nights, from tonight on, that hold still-planned blocks you locked or set. Marked blocks are not asked about: they are filed in the history. | **Keep them** (the build grows to cover them), **Drop them**, or **Cancel** (builds nothing); **Keep it** / **Drop it** for one block. When keeping would take more than 7 nights (*… Building now drops it/them (keeping it/them would take more than 7 nights). Marked blocks are kept in History.*): **Drop them and build** (**Drop it and build**) or **Cancel**. |
| *⚠ Setup or targets changed since this schedule was built…* | The plan is out of date. | **Build schedule** or **Re-review schedule**. |
| *The schedule starts on …, before tonight. Mark what happened and press Re-review schedule to roll it forward.* | A plain line: the routine morning step. | Mark the blocks, then **Re-review schedule**. |
| *… has passed: this tab is the record of that night (mark what happened, then Re-review schedule).* | A plain line above a past night's plot. | As above. |
| *⚠ Mid-time uncertain by ± … min, longer than the … min baseline: the block may miss ingress or egress (Edit times… to lengthen it, or skip it)* | A transit's predicted mid-time is less certain than its shorter baseline is long. | Lengthen the block with **Edit times…**, or skip it. |
| *… has … block(s) you locked or set by hand on …. Its target is / Their targets are not ticked to plan (or no longer in your list). Remove it/them too? (Cancel keeps it/them in the schedule, with a note that the target is not planned.)* | A question when you press **Build schedule** or **Re-review schedule**. Once you keep them, SHOBS-SCHED does not ask about the same blocks again until you restart it. | **Remove** or **Cancel**. |
| *This target is not ticked to plan* / *This target is no longer in your list* | A plain note on a block you kept with **Cancel**. Information only: no ⚠ on the block or on the night's tab. | Remove the block when you no longer want it. |
| *…: Moon too close (… at best; default for a gibbous Moon 50°)* (or *Setup's default 30°*, or *your limit 40°*) | In **Didn't fit**: the Moon came too near. The brackets name the limit used: Setup's by-phase or fixed default, or the target's own **Moon at least**. | Plan it another night, or change the limit (Setup, or the target's Edit dialog). |
| *Flips at the start (not run wholly before its meridian) so another target fits tonight* | A note: this block gave up its no-flip spot so another target fits. | Nothing to do. |
| *✖ … overlaps … Unlock, remove or move that block first, or pick other times.* | **Edit times…** clashes with a block that stays put. | Choose other times, or free the other block. |
| *✖ … is outside the night (sunset … to sunrise …).* | **Edit times…** outside the night. | Choose times between sunset and sunrise. |
| *✔ Removed … from this night. It stays off when you rebuild; Put it back is under “Didn't fit, and why”.* | You removed a block. | Nothing, or **Put it back** when you change your mind. |
| *… is back on this night.* / *… may be planned again, but got no block: ….* | **Put it back** worked; in the second case other blocks, or the sky, leave it no room. | Read the reason; **Plan this instead** if it is offered. |
| *no room before … left this night* (Didn't fit) | A block you removed or moved away was in this target's way. | Press **Plan this instead** to use the room. |
| *✔ Control night for … added on ….* | The control block is on its night. | Nothing. *No longer planned that night: …* names a target that lost its place. |
| *Every target for this night has a block.* | The same as *Every ticked target has a block.*, when some ticked targets are only for other nights. | Nothing. |
| *✖ Still didn't fit: ….* | **Plan this instead** could not make room. | Read the reason; try another night. |
| *⚠ … set by you: …. Below your limits …* / *⚠ Moved … to … (…). …* | **Edit times…** or **Move to night…** left a caution you should act on. | Read it; choose other times or another night. |
| *✔ … set by you: …. This target is not ticked to plan.* (or another information caution after *✔ Moved … to … (…).*) | The change was made; the caution after it is information only, so there is no ⚠. | Nothing to do. |
| *✔ … Done: 20:14–02:22, 612 frames (from the frames).* / *✔ … Done, as planned.* / *✔ … Clouded out.* | A mark saved (1.5.0), with what was recorded. | Nothing to do. |
| *✖ Type the start and end as HH:MM on the site clock, e.g. 20:14.* / *✖ The end must come after the start.* / *✖ Exposure is a number of seconds and Frames a whole number (or leave them empty).* | In the mark window: a value it cannot read. | Correct the box, then **Save**. |
| *No frames of … found in this folder. Pick another folder, or type the values.* (with, for example, *(212 frames of other nights skipped)* when the folder holds the target's frames of other nights only) | **Read frames** found no light frame of the target (by name or position) taken on this night in the folder. | **Browse…** to the night's Lights folder, or type the values. |
| *The frames could not be read: the folder is not there.* (or *… there are no FITS frames in it.*) | **Read frames** on a folder that is missing or empty. | Pick the right folder. |
| *The search for this night's Lights folder failed (…); Browse… to it, or type the values.* | In the mark window: the search for the night's Lights folder failed; the brackets say why. | **Browse…** to the folder, or type the values. |
| *… blocks on past nights were never marked (…). Unmarked blocks go to the history as not marked (not Done). Mark them now, or go on anyway?* | A question when you press **Re-review schedule** (1.5.0: any unmarked block, locked or not). | **Mark them now**, **Go on anyway** or **Cancel**. |
| *✖ The schedule changed while the window was open: select the block and mark it again.* | Rare: the block moved while its mark window was open. | Select it and mark it again. |

### OBSPlan

| Message | What it means | What to do |
|---|---|---|
| *⚠ …: nothing to export for …: no target that night has coordinates.* | The night's targets have no RA/Dec. | Add positions in the targets' Edit dialogs. |
| *⚠ … Left out (no coordinates): ….* | Some targets had no position. | As above. |
| *⚠ Copied … targets for …; left out (no coordinates): …. In ASIAIR's Plan: Add → Import, and paste. …* | **Copy ASIAIR list** left out targets with no position. | As above. |
| *⚠ The chosen folder … is missing, so the file went to … instead.* | The ASIAIR export folder is not there. | Reconnect it, or choose another. |
| *⚠ The plan card is open in your browser; print it from there. Without the plot for … (…).* (or *⚠ … The night plots could not be drawn (…), so it has none.*) | The card was made, but a night's plot (or every plot) could not be drawn; the brackets say why. | Print it as it is, or press **Print plan card** again; if it stays, see chapter 10. |
| *✖ The browser did not open (…). The plan card is saved at …* | No browser answered. | Open the file yourself and print it. |
| *⚠ Plan out of date (Setup or targets changed since the build). …* | The file was made from an old plan. | Build again, then export again. |

---

Previous: [7. OBSPlan](07-obsplan.md) · Next: [9. Credits and citing](09-credits-and-citing.md)
