# 7. OBSPlan: the plan card, ASIAIR and NINA

The OBSPlan page is the plan card itself, on screen: the nights you tick, laid out the way they print. From here you
print the card, and send one night at a time to ASIAIR or NINA.

Its subtitle reads: *The plan card for the ticked nights. Print it, or send one night at a time: NINA sequence runs the
whole night as planned; the ASIAIR and NINA target lists carry positions only.*

This chapter covers:

- choosing the nights,
- what is on the card,
- printing, with or without the night plots,
- **Export to ASIAIR**, **Copy ASIAIR list** and the ASIAIR export folder,
- **NINA sequence**: the whole night, ready to run in NINA (new in 1.7.0),
- **NINA target list**: positions only,
- the camera angle in the files.

![The OBSPlan page: the night ticks with their block counts (Mon 14 and Tue 15 Dec ticked, the other nights unticked), Print plan card and Include night plots, the position-angle line, the ASIAIR export folder (chosen: C:\Astro\ASIAIR, with Choose folder… and Use Downloads), and the on-screen card for Mon 14 Dec and the start of Tue 15 Dec, each night with its Export to ASIAIR, Export to NINA and Copy ASIAIR list buttons and its Moon facts ("Moon 32 %, up at dusk, sets 22:39"); under Mon 14 Dec, the ASIAIR result line with Open folder, Open as text and Show file contents; in the table the Exposure cell with its verdict word under it (U Peg 10 s est., Detectable? on green)](img/07-obsplan-page.png)

## Choose the nights

Under **Nights** is one tick per night of the schedule, with its number of blocks, for example **Tue 20 Oct (3
blocks)**. Tonight and the nights after it are ticked at first; past nights are not. The card below shows the ticked
nights; **Print plan card** prints them. With no night ticked the button is gray (rest the pointer on it: *Tick
one or more nights above first.*).

With no schedule yet, the page says *No schedule yet: build one on the Schedule page.*

## What is on the card

The printed card's title is **Photometry plan, Tue 20 Oct 2026** for one night, or **Photometry plan, Tue 20 Oct
to Mon 26 Oct 2026** for several. Under it is your site line: the site's name, its latitude and longitude, and your
observer code (Setup, or from SHOBS-P) when there is one (*Example Observatory · 40.000° N, 100.000° W*).

For each night:

- **The date**, with the dark hours and which darkness (*Dark 19:42–05:58 (astronomical)*), the Moon in the order
  the dark night meets it (*Moon 62 %, down at dusk, rises 23:10*, or *Moon 95 %, up all night*; the same words as the
  Schedule page, chapter 6), and which clock the times are on (*Times: Local time (UTC−5)*).
- **The weather**: *Weather (Open-Meteo): Clear until 02:00, then 60–80 % cloud. High 12 °C, low 4 °C, wind up
  to 15 km/h. Dew from 04:05*.
- **The night plot** (when **Include night plots** is ticked; printed card only).
- **The nightly table**: **Time**, **Target**, **RA / Dec (J2000)**, **Alt**, **Meridian**, **Exposure**, **Frames**
  and **Notes**. The times are big and bold, so you can read them at the telescope. On screen each target's name sits on
  its type's color (the printed card is plain black on white). Locked blocks say *(locked)*, blocks you timed say *(set by you)*, and marked blocks show their mark
  in brackets (*[Done]*). Estimated exposures say *est.* (the Schedule page's table writes *(est.)*); an exposure
  chosen by S/N says *(S/N)* (*120 s (S/N)*) and never *est.* Under the exposure is the block's **verdict** word
  (new in 1.4.0; chapter 5): on screen on a green tint for *Detectable* and a yellow one for *Marginal*, on the
  printed card in bold. The verdict and its S/N also lead the block's notes. The **Meridian** column gives the time
  only; a flip during the block is in the notes.
- **Flats**, **Darks** and **Free time**, as lists under the table. Under **Darks**, *To shoot: …* lists the
  exposures not covered by Setup's **Darks you already have**, or *All on hand (…)* when they all are.

The footer gives the clock once more, with the time zone's name: *SHOBS-SCHED · all times Local time (UTC−5)
(America/Chicago)* on the printed card, *All times Local time (UTC−5) (America/Chicago)* on screen.

"Didn't fit, and why" is not on the card. That is a planning decision you make on the Schedule page; the card is what
you will actually do.

## Print the plan card

1. Tick the nights you want.
2. Leave **Include night plots** ticked to print each night's plot, or untick it for a shorter card. The choice is
   remembered.
3. Press **Print plan card**.
4. While the plots are drawn, the busy bar at the lower left says *Drawing the night plots for the plan card…*
   (with a count, *2 of 7*, for several nights). **Print plan card** is gray until it is done (*Still drawing the
   night plots for the plan card: it opens when they are done.*).
5. The card opens in your web browser, and the result line says *✔ The plan card is open in your browser; print it
   from there.* Print it from the browser (in most browsers, **Ctrl+P**). If a night's plot could not be drawn,
   the card still opens, and the line carries a ⚠ and says which one is missing and why: *⚠ The plan card is open
   in your browser; print it from there. Without the plot for Tue 08 Dec (…).* (When every plot fails it names
   every night; when the drawing job itself fails: *⚠ … The night plots could not be drawn (…), so it has none.*)

The card is black on white with no colors you need, so it prints well on any printer. It is set up to print in
landscape. With plots, each night takes
two pages: the date, facts and plot on the first, the table and lists on the second. A table never splits across
pages if it fits on one.

The card is saved as `plan_card.html` in SHOBS-SCHED's cache folder (chapter 2), replaced each time you print. If the
browser does not open, the result line gives the file's full path so you can open it yourself.

![The plan card open in a browser: the title "Photometry plan, Mon 07 Dec to Tue 08 Dec 2026", the site line, Mon 07 Dec's facts and weather (its plain "Dew from 01:00"), its night plot in print colors (gray bars, the "dew from 01:00" label), and the start of the nightly table (its Exposure cells with the verdict in bold under them)](img/07-plan-card-print.png)

> **Tip:** Untick past nights before printing: the card is easier to use at the telescope with only the nights to
> come.

## Export to ASIAIR

ASIAIR's **Plan** can import a list of targets. SHOBS-SCHED writes that list for one night at a time, in the order the
blocks start, each target once. It carries the targets' positions (RA and Dec, J2000) and the camera angle. ASIAIR does
not import times or exposures; those are on your plan card.

1. Find the night on the card. Beside its date are **Export to ASIAIR**, **NINA sequence**, **NINA target
   list** and **Copy ASIAIR list**.
2. Press **Export to ASIAIR**.
3. A result line under the night's heading says where the file went: *✔ ASIAIR: saved 3 targets for Tue 20 Oct to
   C:\Users\you\Downloads\SHOBS-SCHED_ASIAIR_2026-10-20.csv. In ASIAIR's Plan: Add → Import, and paste the file's
   text. Position angle 0.00° (set your usual camera angle in Setup).*
4. Under the line are **Open folder**, **Open as text** (Notepad on Windows, TextEdit on the Mac, a text editor on
   Linux) and **Show file contents ▸** (which shows the file's text right there).
5. In ASIAIR, open **Plan**, choose **Add → Import**, and paste the file's text.

The file is named `SHOBS-SCHED_ASIAIR_<date>.csv`. Its format is the one Telescopius gives ASIAIR (*Pane, RA, DEC,
Position Angle (East), Pane width (arcmins), Pane height (arcmins), Overlap, Row, Column*), with each target's name in
the first column, in plain letters.

### The ASIAIR export folder

By default the files go to your Downloads folder. To have them land on the phone or tablet that runs ASIAIR:

1. Under **ASIAIR export folder:**, press **Choose folder…**.
2. Pick a folder that syncs to that device, for example an iCloud Drive or OneDrive folder.
3. The line says *✔ Export to ASIAIR now writes to …*. Each night's file is then waiting on the device.

**Use Downloads** (shown once you have chosen a folder) goes back to the Downloads folder. If the chosen folder goes missing (a drive not connected), the
folder line shows *⚠ not found: files go to Downloads*, and the export says where the file went instead.

### Copy ASIAIR list

**Copy ASIAIR list** puts the same list on the clipboard instead of in a file: *✔ Copied 3 targets for Tue 20 Oct.
In ASIAIR's Plan: Add → Import, and paste. Position angle 0.00° (set your usual camera angle in Setup).* Use it when
ASIAIR runs on the same computer, or you paste through a remote-desktop app.

When some targets have no position, they are left out and the line says so with a ⚠, still with the ASIAIR steps:
*⚠ Copied 2 targets for Tue 20 Oct; left out (no coordinates): DY Peg. In ASIAIR's Plan: Add → Import, and paste.
Position angle 0.00° (set your usual camera angle in Setup).*

## NINA sequence

New in 1.7.0. **NINA sequence** writes the whole night as a file for N.I.N.A.'s **Advanced Sequencer**: NINA then runs
the night as it is planned here. The file was matched to a sequence saved by NINA 3.2. Fill in Setup's **NINA sequence**
box first (chapter 4).

### Make it and load it

1. Beside the night's date, press **NINA sequence**.
2. Read the lines under the heading. The first says where the file went (your Downloads folder,
   `SHOBS-SCHED_NINA_sequence_<date>.json`); the next says what it runs, for example *Runs HD 219134 18:40–20:32 or 200
   frames; TOI-3711 20:45–00:15.* Lines starting with *Check:* need a decision from you before the night.
3. Copy the file to the computer that runs NINA, if that is another one.
4. In NINA, open the **Advanced Sequencer** and load the file (the button whose hint is *Load complete sequence from
   JSON file*).
5. Look it over: the targets, the times, and no red marks once your equipment is connected. Then start it.

> **Caution:** Try a new file in daylight first, with NINA's simulators or with someone at the telescope. SHOBS-SCHED does
> not know your cables, your pier or your roof.

### What it does

1. **Start.** Cools the camera (with a temperature in Setup), waits, and unparks the mount just before the first target's
   preparations, so you can start the sequence in the afternoon. A parked mount stays parked until then; one that is not
   parked stops tracking and stays where it is.
2. **Each target** first stops guiding and tracking, so the mount rests until the target's time. Then, a few minutes
   before its planned start: slew and center (plate solve), start guiding, autofocus where the plan leaves the time
   (always for a "defocus" target, followed by its defocus steps). The first frame is taken at the planned start. The
   rotator is never moved: the file only shows the angle.
3. **Exposures** with the planned exposure, Setup's gain, offset and binning, and a wait between frames for a target with
   its own **Seconds between frames** (that interval, less the exposure and Setup's per-frame overhead).
4. **It stops** at the planned end. No exposure is started that would run past it. It stops sooner at the target's frame
   count, or when the target sinks to Setup's **Stop a target below**.
5. **End.** Stops guiding and tracking, parks (up to three tries), and warms the camera.

If an autofocus fails, NINA goes on from wherever its own autofocus settings leave the focuser.

If you have to restart in the middle of the night, start the same file again: targets whose time is past are skipped,
and a target still in its block is centered again (and focused again, where the file has an autofocus for it) and
goes on until its planned end. (Its frame count starts again from zero.)

The file knows clock times, not the date: load the file of the night you are observing (the date is in its name and in the
sequence's title).

Blocks you already marked Done, Partial or Clouded out are left out.

### Clocks

The file's times are your **site's** clock. The computer that runs NINA must keep the same time zone. On the two nights a
year when the clocks change, the line says to check the times after the change.

### The meridian flip

A target with a planned flip gets NINA's **Meridian Flip** trigger; the others do not, so NINA leaves them alone. NINA
keeps the flip's own settings in its profile, not in the sequence, so the result line tells you what to type: *Meridian
flip for TOI-3711: in NINA, Options > Imaging > Auto Meridian Flip, set Minutes after Meridian to 20 and Max Minutes
after Meridian to at least 20.* The minutes are Setup's **Flip after the meridian** (chapter 4).

### The lines to check

| Line | What to do |
|---|---|
| *… starts at 22:41, when it reaches 30° (planned 22:00).* / *… stops at about 23:38, when it sinks to 30° (planned 02:00).* | The block runs below Setup's **Stop a target below**. Move the block, or lower that limit. (A cut of 5 minutes or less is only a plain note.) |
| *…: first frame about 5 min after its planned 21:03 (…)* | The block before it ends too late for the slew and autofocus. Tick **Leave time to autofocus before every target** in Setup and build again, or move a block. |
| *… is a defocus target, but Setup has no defocus steps: it will be shot in focus.* | Type **Defocus by** in Setup. A bright star may saturate in focus. |
| *… flips while defocused: untick Auto Focus after Flip in NINA, or the flip puts it back in focus.* | That box is beside NINA's other flip settings. |
| *Left out: … (no coordinates)* | Add its RA and Dec in **Edit**. Also *(no exposure)*, *(never above 30° in its block)* and *(no time left after … ends at 23:00)*, for a block inside another one. |
| *The clocks change during this night…* | See **Clocks** above. |

## NINA target list

**NINA target list** (called **Export to NINA** before 1.7.0) writes the night's targets for N.I.N.A.'s Sequencer, in the same Telescopius layout (proper CSV,
with each target's real name). The file goes to your Downloads folder as `SHOBS-SCHED_NINA_<date>.csv`.

In NINA: **Sequencer → Import targets**, and pick the file. The result line warns you, as NINA's import does: *It
REPLACES the targets now in the sequence; each target gets your default sequence template.* So set up your default
template for photometry (exposure, filter, and so on) first, or adjust each target after the import.

As with ASIAIR, this file carries positions and the camera angle only.

## The camera angle

Every file gives each target a **position angle**, the same for every target. ASIAIR and NINA count it in opposite
directions, so they get different numbers for the same framing: the ASIAIR list has Setup's **Usual camera angle
(rotator)**, the NINA files 360° less that angle, or Setup's **Position angle in NINA** when you typed one (chapter 4).
The line under **Print plan card** says both, for example *Position angle in the ASIAIR list: 30.00° (Setup's usual camera
angle). In the NINA files: 330.00° (Setup's usual camera angle, as NINA counts it).*

> Before 1.7.0 the NINA list carried ASIAIR's number, which turned the framing by twice the angle. A list exported with an
> older version should be exported again.

Why it matters: ASIAIR reads the angle as "turn the camera to this angle". If it were left at 0° while your flats
were taken at another angle, the plan would turn the camera and your flats would no longer match the frames. Set your
usual angle in Setup (or read it from a FITS frame) so the plan keeps the camera where your flats were taken. When no
angle is set, 0° is written and the line says *set your usual camera angle in Setup*.

## When the plan is out of date

If Setup or your targets changed since the schedule was built, a ⚠ bar at the top of the page says *⚠ Plan out of
date: Setup or targets changed since it was built. Press Build schedule on the Schedule page before printing or
exporting.* Printing and exports still work, but each result line starts with *⚠ Plan out of date (Setup or targets
changed since the build).* A result for a night disappears when that night is rebuilt, since the file no longer
matches it.

---

Previous: [6. Schedule](06-schedule.md) · Next: [8. The busy bar and messages](08-busy-bar-and-messages.md)
