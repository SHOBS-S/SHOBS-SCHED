# 3. Your first night, step by step

This chapter takes you from a fresh install to a printed plan and a target list in ASIAIR. It plans one transit and
one variable star. Each step has its own chapter in Part 2 with the details; here we keep to the main road.

The example site is "Example Observatory" at latitude 40.0° N, longitude 100.0° W, with a 0.25 m telescope. Use your
own values.

## Step 1: Setup

SHOBS-SCHED opens on the Setup page. If SHOBS-P is installed on this computer, many fields are already filled and
tagged *from SHOBS-P*; check them and go on.

1. In the **Site** box, type:
   - **Name**: `Example Observatory`
   - **Latitude**: `40.0` (north is positive, south negative)
   - **Longitude**: `-100.0` (east is positive, **west is negative**)
   - **Elevation**: your height above sea level.
2. Check **Time zone**. SHOBS-SCHED guesses it from the computer's clock and says so under the box (*Times show as
   Local time (UTC−5) now; guessed from this computer's clock: check it and Save.*). For our example site pick
   `America/Chicago`: choose it from the drop-down list, or type its name.
3. In **Telescope and camera**, type the **Aperture** (`250` mm), **Focal length** and **Pixel size**. The pixel
   scale appears beside **Binning** (for example *1.24″ per pixel*). If you have a FITS frame from this camera and
   telescope, **Read from a FITS frame…** fills the camera fields for you (chapter 4).
4. Type your camera's **Linear limit** in raw ADU, if you know it. It is the brightness above which your camera stops
   responding in proportion to the light. The planner keeps star peaks under it. If you only have the spec sheet's
   value, tick **Linear limit is from the spec sheet** so the plan marks it as an estimate.
5. In **Mount and limits**, choose **Equatorial (flips)** or **Alt-az**, and check **Minimum altitude** (30° by
   default), **Darkness to plan in** (astronomical by default) and **Moon distance at least** (**By Moon phase** by
   default: targets stay 20° from a crescent Moon up to 70° from a full one; chapter 4).
6. If you keep a library of darks, type its exposures in **Darks you already have**, in the **Suggestions and
   darks** box (for example `60, 120, 180`). The night's **Darks to shoot** then lists only the others. The other
   fields in that box filter **Find suggested transits…** and **Find suggested variables…**; their starting values
   will do for now.
7. Leave the **Photometry noise (exposure by S/N)** box as it is. Empty, it uses rough estimates; if you have
   SHOBS-FLUX, its measured profile is found by itself (chapter 4).
8. Press the green **Save** button at the bottom. It says **✔ Saved.**

![The Setup page filled in for Example Observatory (40.0, −100.0, America/Chicago, 250 mm aperture), with "✔ Saved." beside the Save button](img/03-setup-saved.png)

## Step 2: Add a transit and a variable star

1. Click **2 Targets** in the sidebar.
2. In **Add a target** at the top, type `WASP-12 b` and press **Enter** (or click **Add**).
3. The busy bar appears at the lower left of the window, in the status strip, with the words *Looking up WASP-12
   b…*. When it finishes, a result line appears beside the **Add** button, for example *✔ Added WASP-12 b (NEA, most
   precise).* The planet is in the **Transits** box, ticked to plan (☑).
4. Type `DY Peg` and press **Enter**. It is looked up at AAVSO VSX (or its copy at VizieR when VSX does not answer) and
   lands in the **Variables** box, also ticked.

Each row shows the target's next event in the planned nights: for a transit, the night and its ingress, mid and egress
times; for a variable, its next timed minimum or maximum, or *any time* for a star with no event worth timing. The
**Verdict** column says whether your telescope can measure it: *Detectable*, *Marginal*, *Out of reach* or
*Saturates*. With Setup's Photometry noise box empty the word ends in "?" (*Detectable?*): a rough estimate
(chapter 5). A
transit marked *(partial)* is only partly in the dark; if a transit shows *none in the next 7 nights*, no part of any
transit is in the dark this week. Pick another planet, or try **Find suggested transits…** (chapter 5).

![The Targets page with WASP-12 b in Transits (next transit Sat 19 Dec, its Verdict, ✔ NEA (most precise)) and DY Peg in Variables (any time, its Verdict), both ticked, and "✔ Added DY Peg (VSX)." beside Add](img/03-targets-two.png)

## Step 3: Build the schedule

1. Click **3 Schedule** in the sidebar.
2. Set **Nights** to 7 (it starts at 1; you can plan 1 to 7) and check **first night** (tonight by default). These
   are the same nights the Targets page shows; change them on either page.
3. Press **Build schedule**.
4. The busy bar at the lower left says what it is doing, step by step: first, for new targets, *Checking comp
   stars for WASP-12 b (1 of 2)…*, then *Getting the forecast from Open-Meteo…*, then *Building 7 nights…*, then
   *Working out twilight and Moon times…*. When it is done, the busy bar goes, and the line under the button says
   what was built, for example *✔ Built 7 nights: 7 blocks; 2 targets didn't fit (see each night).*

Each night gets a tab, named by its date (for example **Sat 14 Nov**). A **⚠** in front of a tab's name means that
night has something that needs your attention, for example a meridian flip during a transit, dew cutting a block,
or no dark time. A target that didn't fit, or a cloudy forecast, is listed on the tab but puts no ⚠ on it.

5. Click the tab of the night you want to observe. You see:
   - a line with the dark hours, the Moon and the weather summary, for example *Dark 18:58–05:51 (astronomical) ·
     Moon 30 % (up at dusk, sets 21:40) · Overcast all night*. The Moon's part follows the dark hours: *down at
     dusk, rises 01:12*, *up at dusk, sets 21:40*, or *up all night*;
   - the **night plot**: each target's airmass through the night, its block in bold, twilight shading, the Moon, and
     the hourly weather above;
   - the **nightly table**: one row per block, with the time, target, position (RA / Dec), altitude, meridian time,
     exposure, frames and notes;
   - under it, **Flats and darks to shoot**, **Didn't fit, and why**, and **Free time**.

Click a row (or a block on the plot) to pick it out. Read the notes. Each block's notes start with its verdict, for
example *Detectable? (S/N ~53, rough estimate): a 1.37 % dip against 1.1 ppt per 10-min bin, 18 bins in transit* for
WASP-12 b, then its times: *Ingress 22:07, mid 23:37, egress 01:07 (±1 min)*. When a variable's block starts just
before its meridian, its notes say so: *Start before the meridian and let it flip (~20:13). Pre-flip frames carry no
weight in the night mean.*

Not every target fits every night. In the picture below, the week's one WASP-12 b transit falls on Sat 19 Dec, and
DY Peg is under **Didn't fit, and why** that night: the gibbous Moon is too close to it, and the line names its next
chance.

![The ⚠ Sat 19 Dec tab: the night's line (Moon 81 %, up at dusk, sets 04:15; 30–50 % cloud until 22:00, then 60–100 % cloud until 02:00, then 20–60 % cloud until 04:00, then clear; dew from 18:55), the plain line "Dew expected from 18:55", the weather strip, the night plot with the WASP-12 b transit block (21:07–02:07) selected and its flip marker (01:17), the nightly table under it, its notes led by the block's verdict, the selected block's own "⚠ Dew expected from 18:55 (before this block starts)", and DY Peg under Didn't fit, and why (Moon too close; next chance Sun 20 Dec)](img/03-night-tab.png)

## Step 4: Print the plan card

1. Click **4 OBSPlan** in the sidebar. The plan card for the ticked nights is on screen.
2. Under **Nights**, tick only the night you will observe (all coming nights are ticked at first).
3. Leave **Include night plots** ticked if you want the plot on the card.
4. Press **Print plan card**. The card opens in your web browser. Print it from there (in most browsers, **Ctrl+P**).

The card is black on white with big times, so you can read it at the telescope by red light.

## Step 5: Send the night to ASIAIR

1. On the OBSPlan page, find the night's heading on the card. Beside it are **Export to ASIAIR**, **Export to NINA**
   and **Copy ASIAIR list**.
2. Press **Export to ASIAIR**. A line under the heading says where the file went, for example *✔ ASIAIR: saved 2
   targets for Sat 14 Nov to C:\Users\you\Downloads\SHOBS-SCHED_ASIAIR_2026-11-14.csv. In ASIAIR's Plan: Add →
   Import, and paste the file's text.*
3. Open the file (**Open as text**), copy its text, and in ASIAIR's **Plan**, choose **Add → Import** and paste.

ASIAIR takes the targets' positions, in time order. The times, exposures and notes are on your plan card.

> **Tip:** On the OBSPlan page, **Choose folder…** can send the ASIAIR files to a folder that syncs to the phone or
> tablet that runs ASIAIR (iCloud Drive, OneDrive). Then the file is waiting there.

## Step 6: The morning after

1. Open the Schedule page and the night's tab.
2. Click each row and set its **Status**: **Done**, **Partial** or **Clouded out**. **Done** and **Partial** open
   a small window for what really happened: the night's Lights folder, **Read frames** (it fills in the start,
   end, exposure and frames from the frames themselves) and a note. Saving it as it is means "as planned".
   **Clouded out** asks only for a note. Chapter 6 has the details.
3. When the week moves on, press **Re-review schedule**. If blocks on past nights were never marked, it asks
   first: **Mark them now** or **Go on anyway**. Then the past nights go into the history, the schedule rolls
   forward to tonight, and targets that were clouded out or only partly observed go back into the pool to be
   planned again.
4. The **History** button in the sidebar shows what was planned and what happened, night by night (chapter 6).

That is the whole cycle. Chapters 4 to 7 cover every page in detail.

---

Previous: [2. Installing and starting](02-installing.md) · Next: [4. Setup](04-setup.md)
