# Screenshots (SHOBS-SCHED manual, 1.5.2 edition)

Retaken for 1.2.0 on 31 Oct 2026 and for 1.3.0 (maximized window, resized to 2200 px wide). `02-create-shortcuts.png`
is kept from 1.1.0: the Windows setup did not change.

## 1.5.2: what was reshot (14 Dec 2026)

Done on build-1.5.2 7123f5d (installed in `C:\Astro\shobs_sched`, 1.5.1 files kept in `_backup_pre_152`; Windows
self-test 11:16 ALL PASSED), example site, no SHOBS-P, no SHOBS-FLUX profile, no SHOBS-DATA library, maximized,
full-screen control (raw shots 3840 px in `sched_shots\img\r152`, resized to 2200 px; the two busy-bar crops kept at
1500 px). The same 15 images as in 1.5.1 (every one showing the sidebar's **Version**); 1.5.2 changes nothing else on
them (the learned-peak line needs on-sky logs, the carried-series hint needs SHOBS-P: the example has neither).

- Same as 1.5.1 except **Version 1.5.2** (checked pixel for pixel against the 1.5.1 raw shots, `cmp.py`):
  `02-first-start`, `03-setup-saved`, `04-setup-page` (both joined with `stitch2.py`), `04-fits-summary` (fresh
  folder from `_old\home_fresh_151`; Save, then `example_frame2.fits`; then `example_frame.fits` read back and saved),
  `09-credits-page`, `06-history`.
- `03-targets-two`: DY Peg removed and added again after a restart (caught by a burst); its next night is now Mon 14 Dec.
- `03-night-tab`: Sat 19 Dec, WASP-12 b selected; this time the forecast has no dew (ch 3 caption updated).
- `05-targets-page` (HAT-P-32 b selected, Variables at the top) and `01-window-parts` made from it with the 1.5.1 label
  overlay laid over (the overlay = the pixels where the 1.5.1 `01-window-parts` differs from the 1.5.1
  `05-targets-page`). Ch 5 caption dates updated.
- `06-night-tab`, `06-night-tab-lower`: rebuilt from Tue 08 Dec (7 nights, so tonight is in the build and the past
  tabs say "has passed"; from Mon 07 every night was past); Fri 11 Dec U Peg selected; Thu 10 Dec HD 219134 marked Done
  with **Read frames** on `W:\Variables\HD219134\10Dec26\Lights` (210 frames, 17:50–19:45).
- `07-obsplan-page`: built from tonight (Mon 14 Dec), Mon 14 and Tue 15 ticked, Export to ASIAIR on Mon 14. Caption
  updated.
- `08-busy-bar`, `08-busy-bar-find`: bursts after a restart; Find suggested transits now counts *11 of 23* (ch 8
  caption updated).
- The example home was put back afterwards from `sched_shots\_old\home_pre_152` (builds kept as
  `_old\schedule_152_built_14dec.json`, `_old\targets_152_after_finds.json`).

## 1.5.1: what was reshot (13 Dec 2026)

Done on build-1.5.1 3708db0 (installed in `C:\Astro\shobs_sched`, 1.5.0 kept in `_backup_pre_151`), example site, no
SHOBS-P, no SHOBS-FLUX profile, no SHOBS-DATA library, maximized, the window in front (full-screen control; raw shots
3840 px in `sched_shots\img\r151`, resized to 2200 px). Every image showing the sidebar's **Version** was retaken (15);
nothing on the others changed.

- Same as 1.5.0 except **Version 1.5.1** (checked pixel for pixel against the 1.5.0 raw shots): `02-first-start`,
  `03-setup-saved`, `04-setup-page` (both two captures joined with `stitch2.py`), `04-fits-summary` (fresh settings
  folder, the 1.5.0 values typed; `example_frame2.fits` read after Save, then `example_frame.fits` read back and
  saved), `09-credits-page`. `03-setup-saved` taken after a restart and Save, so the FITS summary box is gone, as in
  1.5.0.
- `03-targets-two`: fresh home, Nights set to 7 (the program's default is 1), DY Peg removed and added again after a
  restart (clean status strip) and caught by BURST within the 6 s. Next transit now Sat 19 Dec.
- `03-night-tab`: tonight's week (13 to 19 Dec) has one WASP-12 b transit, Sat 19 Dec, and DY Peg does not fit that
  night (Moon 81 %, 42° at best); John 13 Dec: shoot Sat 19 Dec as it is and fix the text (ch 3 caption, times
  example and a sentence on DY Peg under Didn't fit).
- `05-targets-page` (HAT-P-32 b selected, Variables at the top) and `01-window-parts` made from it with the 1.5.0 label
  boxes and pointers laid over (nothing under them moved).
- `06-history`: example home as it was; more nights have passed since 1.5.0 (25 planned, 51 not marked), scrolled so
  the table starts at Sun 06 Dec as before. Ch 6 caption numbers updated.
- `07-obsplan-page`: the example home's schedule (6 to 12 Dec) had passed (a "Last built for … (past)" line), so a
  fresh build from tonight; Sun 13 and Mon 14 Dec ticked, Export to ASIAIR on Sun 13 Dec. Caption updated.
- `08-busy-bar`, `08-busy-bar-find`: crops (0, 1858, 1500, 2088) and (0, 1900, 1500, 2088) of a BURST during Find
  suggested variables (after a restart, so no earlier result line) and Find suggested transits (*10 of 25*: Show at
  most 25). Ch 8 caption updated.
- `06-night-tab`, `06-night-tab-lower`: every night of the 1 to 7 Dec rebuild had passed, so the tabs read "Last built
  … (past)" instead of "has passed"; a real rebuild from Mon 07 Dec (typed in first night) to tonight. `06-night-tab`
  = Fri 11 Dec, U Peg selected (no night of that week had a dew line); `06-night-tab-lower` = Thu 10 Dec, HD 219134
  marked Done with **Read frames** on John's real night (`W:\Variables\HD219134\10Dec26\Lights`, 210 frames). Ch 6
  captions updated.
- The example home was put back afterwards from `sched_shots\_old\home_pre_151` (the builds and marks kept as
  `_old\schedule_151_*.json`, `_old\targets_151_after_finds.json`).

REUSE (no version on them, nothing changed): `02-create-shortcuts`, `04-photometry-noise`, `05-edit-dialog`,
`05-edit-exposure`, `05-find-transits`, `05-find-variables`, `05-remove-dialog`, `06-mark-clouded`, `06-mark-window`,
`07-plan-card-print`.

## 1.5.0: what was reshot (6 Dec 2026)

Done on build-1.5.0 (installed in `C:\Astro\shobs_sched`, the three nits below fixed first), example site, no
SHOBS-P, no SHOBS-FLUX profile, no SHOBS-DATA library. Every main-window shot was retaken (sidebar: **History** and
**Version 1.5.0**), plus the installer console and the three new History shots.

- `02-create-shortcuts.png`: a re-run of Create shortcuts.bat (environment already there: *Checking the Python
  packages…*, *Using Python: …*, the two shortcuts, *Done.*); the username in the paths patched to `astro`, glyph for
  glyph (monospace). Cropped to the text.
- `02-first-start.png`, `04-setup-page.png`: two captures joined (the page scrolls), as before; only the page area is
  taken from the second capture, so the sidebar and Save bar stay whole.
- `02-first-start`, `03-setup-saved`, `04-setup-page`, `04-fits-summary`, `03-targets-two`, `03-night-tab`: a fresh
  settings folder (`home_fresh`, emptied first: the 1.4.1 one still held hidden settings), the example values as in
  1.4.1 (Example 10in, 250 mm, the FITS-read camera, horizon 0 20 / 90 25 / 180 15 / 270 22, darks 60, 120, 180).
  `03-targets-two` caught within the 6 s the *✔ Added DY Peg (VSX).* line stays.
- `01-window-parts.png`: `05-targets-page.png` with the 1.4.1 labels laid over it (the label boxes and the title
  pointer copied from the 1.4.1 image; nothing under them changed place).
- `05-targets-page.png`: the example home with its suggested transits taken out (kept in
  `sched_shots\_old\targets_with_suggested_transits.json`); HD 219134 shows its VSX type (CST).
- `06-mark-window`, `06-mark-clouded`, `06-history`, `06-night-tab`, `06-night-tab-lower`: real marks. Schedules
  built from 15 Nov, 22 Nov and 29 Nov, then tonight; HD 219134 marked Done with **Read frames** on John's real
  nights (`W:\Variables\HD219134\<night>\Lights`: 16, 17, 18, 27, 30 Nov and 1 Dec), 19 Nov Clouded out (the
  historical forecast says overcast until 04:00; no frames on W:), everything else left unmarked. The recorded times
  of 16 Nov and 1 Dec cover the planned U Peg block, so U Peg shows *Replaced* on those nights. The two night tabs are
  Mon 30 Nov from a rebuild from 30 Nov (HD 219134 marked Done again from its frames); the History home was put back
  afterwards (`_old\schedule_150_with_history.json`).
- `07-obsplan-page.png`: the ASIAIR export folder set to `C:\Astro\ASIAIR` (no username in the paths), Sun 06 and
  Mon 07 Dec ticked, Export to ASIAIR on Sun 06 Dec.
- `08-busy-bar.png`, `08-busy-bar-find.png`: crops of the lower left during Find suggested variables / transits
  (second pass, *10 of 40*).

REUSE (nothing on them changed in 1.5.0, no sidebar in the image): `04-photometry-noise.png` (checked against a
1.5.0 capture: same box), `05-edit-dialog.png`, `05-edit-exposure.png`, `05-find-transits.png`,
`05-find-variables.png` (the window opened in this session: unchanged), `05-remove-dialog.png` (likewise),
`07-plan-card-print.png` (the card has no version line; its notes had no ".;").

Nits found while shooting, fixed in 1.5.0 before the shots (see `_changes_150.md`, items 14–16): the "✔ Saved."
beside Save stayed after a FITS frame was read or a field typed; notes joined as ".;" after a full sentence; the
bold "on" Credits and sources button widened the sidebar and shifted every page.

## 1.4.1: what must be reshot

**Done 10 Nov 2026** on build 394d62c (example site, no SHOBS-P, no FLUX profile): every image in the table below and
every main-window shot, except the REUSE list. Notes from the session: 05-edit-exposure came out **40 s,
comp-candidate-limited** (APASS V 10.47, 9.9′ away), not the "90 s capped" guessed below, because the comp check now
bounds Longest safe (chapter 5 updated); 02-first-start and 04-setup-page are two captures joined so the whole page
(New versions box included) shows; 05-edit-dialog is joined the same way to show the start of Observing; the
username in 07-obsplan-page's paths reads "you"; 03-targets-two and 03-night-tab come from a fresh settings folder
(NEA was down, so WASP-12 b's saved Archive answer was copied in).

Same house rule and the same set-up as 1.4.0 below (example site, **no SHOBS-FLUX profile**, no real observatory
names). Every main-window shot shows **Version 1.4.1** in the sidebar, so all of them are reshot again; the 1.4.0
table below says how to set each up. On top of that:

| File | What changed in 1.4.1 | Set up before taking it |
|---|---|---|
| `img/05-edit-exposure.png` | The new **Bounds** line under the Exposure line (*… cadence-limited (ingress ~18 min (10 % of T14) ÷ 10 = 108 s) · peak … · cap costs …*), the gray notes under it, the plot's gray dashed **cadence cap** line and its words on their own backing (the nit: *over linear* no longer clipped). The exposure itself is now 90 s capped (was 90 s by peak for WASP-12 b; check the shot's numbers against the text in chapter 5). | As in 1.4.0 (WASP-12 b, Longest safe, after **Check comps**). No SHOBS-P on the shots computer, so no SHOBS-P series row. |
| `img/05-edit-dialog.png` | The Exposure section grew (Bounds line, notes). | As in 1.4.0 (HD 219134 campaign). |
| `img/04-setup-page.png`, `img/02-first-start.png`, `img/03-setup-saved.png` | The new **New versions** box (one tick box and its gray hint) in the right column. | As in 1.4.0. |
| `img/03-night-tab.png`, `img/06-night-tab.png`, `img/06-night-tab-lower.png` | Block notes may now carry *Exposure … s: cadence-limited (…)* and the 1.4.1 plain notes. | As in 1.4.0. |
| `img/08-busy-bar.png` | Optional: a Build's first step *Checking comp stars for … (1 of N)…* could replace the old example. | As in 1.4.0. |

NEW (optional, chapter 2 "Updating to a new version"): `img/02-new-version.png`, the **New version** window (needs a
newer release than the running one on GitHub, so it can only be shot once 1.4.2 exists, or from a test copy whose
version is set below 1.4.1). Not referenced yet.

REUSE: `img/02-create-shortcuts.png`, `img/05-find-variables.png`, `img/05-remove-dialog.png`,
`img/05-find-transits.png` (the window did not change in 1.4.1), `img/04-photometry-noise.png` (the box did not
change; no sidebar in the crop), `img/04-fits-summary.png` only if its crop shows no sidebar (else reshoot).

## 1.4.0: what must be reshot

House rule: never reuse an image when its page or dialog changed; reuse is fine when nothing on it changed. Every
shot of the **main window** shows the sidebar's version (**Version 1.3.0**, now **Version 1.4.0**), so all of them
are reshot on 1.4.0. On top of that, these pages and dialogs changed in 1.4.0 (see `_changes_140.md`).

**For every 1.4.0 shot:** the example site as below, and **no SHOBS-FLUX profile** (no `~/.shobs` folder, or start
SHOBS-SCHED with `SHOBS_DATA_HOME` set to an empty folder), so the verdicts are the rough ones with a "?" that most
users will see first. Never use the real observatory's SHOBS-FLUX profile (its telescope and name). Setup's
**Photometry noise** box stays empty.

### RESHOOT

| File | Why | Set up before taking it |
|---|---|---|
| `img/01-window-parts.png` | Sidebar version 1.4.0; the Targets page has the Verdict column. | Targets page as for `05-targets-page.png` (or the Schedule page), whole window. |
| `img/02-first-start.png` | Sidebar version; the new **Photometry noise (exposure by S/N)** box at the bottom of the left column. | Fresh settings folder, no SHOBS-P, no SHOBS-FLUX profiles. The box shows **Automatic**, *No SHOBS-FLUX profile matches the telescope and camera above …*, empty fields tagged *estimate* (no values yet: no telescope). |
| `img/03-setup-saved.png` | Sidebar version; the Photometry noise box (its *estimate 19.76*-style tags now show values). | Example Observatory filled in as in 1.3.0 (40.0, −100.0, America/Chicago, 250 mm), Photometry noise left empty, Save → "✔ Saved." |
| `img/03-targets-two.png` | Sidebar version; the **Verdict** column (e.g. *Detectable?*). | WASP-12 b and DY Peg ticked; "✔ Added DY Peg (VSX)." |
| `img/03-night-tab.png` | Sidebar version; Notes lead with the verdict; DY Peg's flip note now reads *… Pre-flip frames carry no weight in the night mean.*; the transit's Exposure *(est.)* (Longest safe without FLUX). | Build schedule with the two targets; "✔ Built … nights"; ideally the transit row selected so its verdict note shows in full. |
| `img/04-setup-page.png` | Sidebar version; the new Photometry noise box (bottom of the left column). | Whole Setup page, two columns, example values, darks on hand `60, 120, 180`, Moon distance **By Moon phase**; Photometry noise empty (Automatic, the "No SHOBS-FLUX profile matches" line, seven *estimate …* tags). |
| `img/04-fits-summary.png` | Sidebar version; the left column is taller (new box), so the page around the summary moved. | Read from a FITS frame… with the example frame (no ROTATOR → ⚠), as in 1.3.0. |
| `img/05-targets-page.png` | Sidebar version; **Verdict** column in all three boxes; Campaigns' new **Type** and **Period** columns; the details line now names the exposure mode and the verdict. | As in 1.3.0 (ExoClock **Alert** + **High**, ExoFOP **1–2**, HAT-P-32 b ticked and selected, the HD 219134 campaign, the variables), **Hide out of reach** unticked so a mix of verdicts shows (*Detectable?*, *Marginal?*, *Out of reach?*). If possible add one campaign that came from a VSX variable (move a variable to Campaigns in Edit) so Type and Period show values beside HD 219134's *—*. |
| `img/05-edit-dialog.png` | New **Exposure** section between Target and Observing (the Observing part lost its Exposure row). | Edit HD 219134 (campaign), planets b and c ticked, as before. The dialog scrolls: show the top (Target, Exposure, Observing) and as much of No data while a planet transits as fits. |
| `img/05-find-transits.png` | New **Hide out of reach** tick with its gray words under the Priority rows. | Open the window with ExoClock **Alert** and **High** ticked, ExoFOP **1–2**, and **Hide out of reach** ticked. |
| `img/06-night-tab.png` | Sidebar version; Notes lead with the verdict; Exposure shows *(S/N)* or *(est.)*; flip notes by type. | As in 1.3.0. Before building, set one target (e.g. HAT-P-32 b) to **Best precision** in Edit so the table shows a *… (S/N)* exposure beside the *(est.)* ones. Select the transit row so its notes show in full under the table. |
| `img/06-night-tab-lower.png` | Sidebar version; Notes lead with the verdict; the transit's flip notes. | As in 1.3.0 (WASP-12 b with *(flip)* and *⚠ Meridian flip during the transit*), the transit selected. |
| `img/07-obsplan-page.png` | Sidebar version; the Exposure cell has the verdict word under it (green / yellow tint). | As in 1.3.0, after the 06 build (so one exposure reads *(S/N)*). |
| `img/07-plan-card-print.png` | The printed card's Exposure column now has the verdict in bold under the exposure (and *(S/N)*). | Print plan card with Include night plots, as in 1.3.0; capture so the nightly table's Exposure column is readable. |
| `img/08-busy-bar.png` | Sidebar version in the crop. | Start **Find suggested variables…** and capture the lower left while the green bar runs. |
| `img/08-busy-bar-find.png` | Sidebar version in the crop. | **Find suggested transits…** in its second pass ("…: the best with their most precise ephemeris… N of M"). |
| `img/09-credits-page.png` | Header now "SHOBS-SCHED 1.4.0"; new **APASS DR9 (via VizieR)** entry; SHOBS-FLUX, Scintillation and Sun-like colors entries; SHOBS-P's concept DOI. | Credits and sources page scrolled so How to cite and CATALOGS AND SERVICES (down to APASS DR9) show; ideally after **Copy**. |

### NEW shots

| File | Chapter | Set up before taking it |
|---|---|---|
| `img/04-photometry-noise.png` | 4 | Close-up of Setup's **Photometry noise (exposure by S/N)** box after `03-setup-saved` (example values, no profile): **Automatic**, the "No SHOBS-FLUX profile matches …" line, the seven empty fields with their *estimate …* tags (zero point *estimate 19.76* or similar), the gray hint. |
| `img/05-edit-exposure.png` | 5 | Edit **WASP-12 b** (transit) on the example site, no profile, nothing chosen (so **Longest safe**). Crop to the Exposure section: the three buttons, the gray hint, Band *Green channel (TG)* with *estimate (no FLUX profile)*, the magnitude line, the readout (Exposure … (Longest safe) · predicted peak …; Precision … per 10-minute bin), the noise budget bar and words, the transit line, *S/N …  Detectable?* in green with its reason, the gray line (airmass, *Rough estimate …*, *Longest safe until SHOBS-FLUX measures this system …*), the precision vs exposure plot with the green circle, and the Comps line after **Check comps** (*✔ Checked with APASS.* under it). |

Optional (not referenced by a chapter): the Edit dialog's own green busy bar during **Check comps** (*Asking APASS
(VizieR) for comparison stars…*); a variable's Exposure section (*Range … mag (VSX; … % in flux), against one
10-minute bin*); a *Saturates?* readout (a bright star at **My exposure** 60 s, the Exposure line yellow, the plot's
yellow and pink shading).

### REUSE (nothing on them changed in 1.4.0)

| File | Why it can be reused |
|---|---|
| `img/02-create-shortcuts.png` | The Windows setup console did not change. |
| `img/05-find-variables.png` | The Find suggested variables window did not change in 1.4.0 (no sidebar in the shot). |
| `img/05-remove-dialog.png` | The Remove targets window did not change (no sidebar in the shot). |

## Every shot

Every image the manual refers to, with the window and state it should show. Take them on Windows, with the
example site (Example Observatory, latitude 40.0, longitude −100.0, America/Chicago, a 0.25 m telescope). Never use
the real observatory's coordinates or name. Save as PNG in `docs/manual/img/` with exactly these names.

| File | Chapter | What it should show |
|---|---|---|
| `img/01-window-parts.png` | 1 | The whole main window on the Targets or Schedule page, with the sidebar ("Shiloh Hill / Observatory / Photometry / Scheduler", "(SHOBS-SCHED)", the tagline, STEPS 1–4, Credits and sources, Version 1.4.0), the white page area with its title and subtitle, and the status strip at the bottom (status line and credits line). Ideally labeled with arrows: sidebar, page title, page, status strip, busy-bar position. |
| `img/02-create-shortcuts.png` | 2 | The black console window of Create shortcuts.bat at the end of a first run: "Looking for a Python…", the "usable:" line, "Setting up SHOBS-SCHED's own Python environment…", the package check, and "Done. Start SHOBS-SCHED from the Desktop icon or the Start menu." |
| `img/02-first-start.png` | 2 | SHOBS-SCHED on first start with no SHOBS-P installed: the Setup page, empty fields, the top line "Enter your site and equipment once (or read the camera from a FITS frame)…", the guessed time zone with its hint, and the Photometry noise box at the bottom of the left column. |
| `img/03-setup-saved.png` | 3 | The Setup page filled in for Example Observatory (40.0, −100.0, America/Chicago, 250 mm aperture), with "✔ Saved." beside the green Save button, and "set here" tags beside the typed fields. |
| `img/03-targets-two.png` | 3 | The Targets page with WASP-12 b in the Transits box and DY Peg in the Variables box, both ticked ☑, their event columns and Verdict filled; the result line "✔ Added DY Peg (VSX)." beside Add. |
| `img/03-night-tab.png` | 3 | The Schedule page after Build schedule: a night tab selected, the night's line (dark, Moon, weather), the night plot with a green transit block and a navy variable block, and the nightly table with both rows (their Notes led by the verdict); "✔ Built … nights" in the message line. |
| `img/04-setup-page.png` | 4 | The whole Setup page in its two-column layout: Mount and limits (with Moon distance at least: By Moon phase, Fixed, the four By phase boxes and the hint) and Weather on the left with Site; Telescope and camera, Horizon profile (a few az/alt lines) and Suggestions and darks (with darks on hand) on the right; Photometry noise (exposure by S/N) at the bottom of the left column; the source line at the top; Save at the bottom. |
| `img/04-photometry-noise.png` | 4 | The Photometry noise (exposure by S/N) box alone: Instrument profile **Automatic**, the status line, the seven fields with their tags, the gray hint. |
| `img/04-fits-summary.png` | 4 | The Telescope and camera box right after Read from a FITS frame…: the "⚠ Read the header of … Press Save to keep these values." summary (⚠ because the example frame has no ROTATOR) with its "Changed:" list (old → new), and "from FITS" tags beside the filled fields. |
| `img/05-targets-page.png` | 5 | The Targets page with several targets in all three boxes (a campaign with "This week" progress, transits with Night/Ingress/Mid/Egress, variables with "min …"/"any time"), a mix of ticked and unticked (gray) rows, the Verdict column (and the campaigns' Type and Period), one row selected with its details line (exposure mode and verdict), the Nights row, and the buttons at the bottom. |
| `img/05-edit-dialog.png` | 5 | The Edit dialog for a campaign on a planet-host star (a made-up or public example such as HD 219134): Target, the Exposure section, and Observing fields (Moon at least: "° away (empty = Setup's default)"), the "No data while a planet transits" part with the Archive result line, the ticked transiting planets, a grayed non-transiting planet, the window list, and Notes. |
| `img/05-edit-exposure.png` | 5 | The Edit dialog's Exposure section for a transit (WASP-12 b): buttons, Band and tag, magnitude line, readout, noise budget bar, transit line, S/N and verdict, gray line, precision vs exposure plot, Comps line and Check comps. |
| `img/05-find-variables.png` | 5 | The Find suggested variables window: Types ticks (first four ticked), Include uncertain types, Period (days/hours), Brightness, Amplitude at least, Show at most, the Nights line, Search and Cancel. |
| `img/06-night-tab.png` | 6 | One night tab in detail: the night's line, a ⚠ dew line, the weather strip (cloud bars, temperature and dew-point lines, spread numbers, the dashed dew-onset line), the night plot with twilight shading, the Moon's dashed gold line, a transit with its green band and lighter baselines, a ▼ flip marker, label boxes; the nightly table (Exposure with *(S/N)* / *(est.)*, Notes led by the verdict) with one row selected (highlighted on the plot); the Lock / Remove / Move to night… / Edit times… / Status row; and the Flats and darks, Didn't fit (with a Plan this instead button) and Free time boxes. |
| `img/07-obsplan-page.png` | 7 | The OBSPlan page: the night ticks, Print plan card with Include night plots ticked, the position-angle line, the ASIAIR export folder line, and one night of the on-screen card (date heading with Export to ASIAIR, Export to NINA and Copy ASIAIR list; the facts line; the table, with the verdict under each exposure; Flats/Darks/Free time lists), with an "✔ ASIAIR: saved …" result line and its Open folder / Open in Notepad / Show file contents buttons. |
| `img/07-plan-card-print.png` | 7 | The printed plan card open in a web browser: "Photometry plan, <dates>" title, the site line (Example Observatory, 40.000° N, 100.000° W), one night's facts and weather line, its night plot (print style), and the start of the nightly table (the verdict in bold under each exposure). |
| `img/08-busy-bar.png` | 8 | A close-up of the lower left of the main window during a long job: the green busy bar on the navy status strip with its words beside it (Find suggested variables; a build on a fast PC is over before the bar can be caught). |
| `img/09-credits-page.png` | 9 | The Credits and sources page: "SHOBS-SCHED 1.4.0 © 2026 Shiloh Hill Observatory", the license line, How to cite SHOBS-SCHED (the citation with doi:10.5281/zenodo.23674791) and Copy, the list (CATALOGS AND SERVICES first, with ExoClock, ExoFOP-TESS and APASS DR9), Save credits as text… and Back. |
| `img/05-find-transits.png` | 5 | The Find suggested transits window: its text naming Setup's "Suggestions and darks" box, the values and Setup's Moon distance, Show at most, the Nights line, the Priority rows (ExoClock priority ticks, ExoFOP SG1 priority), Hide out of reach with its gray words, Search and Cancel. |
| `img/05-remove-dialog.png` | 5 | The app's own Remove targets window: "Remove DY Peg from the list? …" with Remove and Cancel. |
| `img/06-night-tab-lower.png` | 6 | A second night: a block with "stop by … at the latest", a transit whose Meridian reads "(flip)", its "⚠ Meridian flip during the transit" caution, the Notes led by the verdict, the tab marked ⚠. |
| `img/08-busy-bar-find.png` | 8 | The green busy bar during Find suggested transits, showing the stage and its count ("…: the best with their most precise ephemeris… 10 of 37"). |

## 1.5.0 run-through fix: reshoot (7 Dec 2026)

DONE 7 Dec 2026 on build-1.5.0-fable 066c6b3 + the start-up fix (#32), example home, maximized, scrolled to the top as before; raw shot `sched_shots\img\r150g\09-credits-page.png` (3840 px), resized to 2200 px. Ch 9 alt text updated. The status line at the foot of every window (*Data: NASA Exoplanet Archive, AAVSO VSX, CDS (VizieR, SIMBAD), …, APASS*) does not name Gaia: Gaia is reached through VizieR (named there), its acknowledgement is on this page, and adding it to the foot would mean reshooting every shot.

| Shot | What changed | How to shoot it |
|---|---|---|
| `img/09-credits-page.png` | CATALOGS AND SERVICES has a new **Gaia DR3 and DR2 (via VizieR)** entry after APASS DR9, and the APASS DR9 *Used for* line now ends *…and the V of a star added by its Gaia number, a name with its position, or a typed position (1.5.0).* (_changes_150 #30) | As the 7 Dec shot: How to cite at the top, the list scrolled as before, the bottom row (Save credits as text…, the Check for new versions tick, Back) showing. Alt text in ch 9: add Gaia to the list of catalogs. |

## 1.5.0 Fable fixes: what was reshot (7 Dec 2026)

Done on build-1.5.0-fable (installed in `C:\Astro\shobs_sched`, with changes 28–29 first), example site, no SHOBS-P,
no SHOBS-FLUX profile, no SHOBS-DATA library. All 14 images in the table below were retaken; the rest were kept.

- `02-first-start`, `03-setup-saved`, `04-setup-page`, `04-fits-summary`, `03-targets-two`, `03-night-tab`: a fresh
  settings folder, the example values typed as in 1.5.0 (Example 10in, 250 mm, the FITS-read camera, horizon
  0 20 / 90 25 / 180 15 / 270 22, darks 60, 120, 180). `02-first-start` and `04-setup-page` are two captures joined
  (the sidebar taken whole from the first). `04-fits-summary` reads `example_frame2.fits` after Save. `03-targets-two`
  caught within the 6 s by the shot helper's BURST command. `03-night-tab` is tonight's real Mon 07 Dec (dew from
  20:00, before the WASP-12 b block: its new caution shows).
- `05-targets-page`: the example home with its suggested transits taken out; `01-window-parts` made from it with the
  1.5.0 labels laid over.
- `06-history`, `09-credits-page`, `07-obsplan-page` (Mon 07 and Tue 08 Dec ticked, Export to ASIAIR on Mon 07) and
  `07-plan-card-print` (Mon 07 to Tue 08 Dec, cropped to the page: no browser bar, no username) on the example home.
- `06-night-tab`, `06-night-tab-lower`: every night of the 30 Nov schedule had passed (each tab then says to build),
  so (John 7 Dec) a real rebuild from Tue 01 Dec to tonight: Wed 02 Dec with U Peg selected (dew from 18:51, before
  its block), and Tue 01 Dec with HD 219134 Done (Recorded from the frames). No transit flip shows in these two now.

## 1.5.0 Fable fixes: reshoots

The fixes after the Fable review changed what these shots show. No image was edited; each one below is to be shot
again on the fixed build (example site, as before). "Seen" means the old image was looked at; "by the code" means
the change follows from the code and the image's caption.

| File | What no longer matches |
|---|---|
| `img/02-first-start.png` | Setup page: the Site box now has the **Dates** radio buttons (Wed 04 Nov / Wed Nov 04 / Wed 2026-11-04) and the **Observer code** field; the **New versions** box is gone from the right column; the Moon **Fixed** box is gray (By Moon phase is chosen). The caption no longer names the New versions box. (By the code.) |
| `img/03-setup-saved.png` | Setup page, as above: **Dates**, **Observer code**, no **New versions** box, gray **Fixed** box; a ticked spec-sheet box now shows a gray *(an estimate)*, not *⚠ estimate*. (By the code.) |
| `img/04-setup-page.png` | Setup page, as above (the caption no longer names the New versions box). Shoot it with **By Moon phase** chosen so the gray **Fixed** box and the four live phase boxes show. (By the code.) |
| `img/04-fits-summary.png` | Only if the Site box, the Moon boxes, a spec-sheet tick (*⚠ estimate* → *(an estimate)*) or the New versions box is inside the crop: then as above. The FITS summary itself did not change. (By the code.) |
| `img/01-window-parts.png` | Made from `05-targets-page.png`: **Add** is now gray while the name box is empty, and **Keep** is gray unless a suggestion is selected; the Source cell of TOI-7303.01 reads *✔ ExoFOP · ⚠ Tc ± 71.3 min* and is now the plain *Tc ± 71.3 min (uncertain)*. Make it again from the new `05-targets-page.png`. (Seen.) |
| `img/03-targets-two.png` | **Add** is green with an empty name box (now gray); **Keep (a suggestion stays when you Find again)** is live with DY Peg selected, which is not a suggestion (now gray). (Seen.) |
| `img/05-targets-page.png` | The same two buttons: **Add** gray with the box empty, **Keep** gray with HAT-P-32 b (not a suggestion) selected. The **Source** column: TOI-7303.01 shows *✔ ExoFOP · ⚠ Tc ± 71.3 min*; it is now the plain *Tc ± 71.3 min (uncertain)*, no ⚠. A variable's timing note in the event column, if one is in the shot, is now plain too: *(time uncertain ±… min)* / *(no usable timing)* (none shows in the old image). (Seen.) |
| `img/03-night-tab.png` | The night-wide line *⚠ Dew expected from 01:00* stands on yellow above the plot; it is now the plain line *Dew expected from 01:00* (no ⚠, no yellow). The selected block's own *⚠ Dew expected from 01:00* under the table stays. The weather strip's legend reads *grey bars = cloud %*; it now reads *gray bars*. (The buttons are right as they are: a transit is selected, so Move to night… and Edit mark… are gray.) (Seen.) The plot's *⚠ dew from 01:00* label is now *dew from 01:00*. |
| `img/06-night-tab.png` | The *has passed: this tab is the record of that night* line is now a plain line, not a ⚠ line on yellow (the caption says so now); the night-wide dew line above the plot is plain too (*Dew expected from …*, no ⚠, no yellow; the caption now says "the plain dew line"), while the selected block's own *⚠ Dew expected from 00:20* stays; the weather strip's legend reads *gray bars*. Keep a block selected, so the buttons under the table are live. (By the code and the caption.) If the plot shows a *⚠ dew from …* label, it is now *dew from …*. |
| `img/06-night-tab-lower.png` | If the upper part of the tab is in the crop: the plain *has passed* line, the plain night-wide *Dew expected from …* line and *gray bars*, as above. Any *Baseline trimmed*, *Ephemeris uncertain*, *This target is not ticked to plan* or *This target is no longer in your list* caution in the notes now has no ⚠. (By the code.) |
| `img/06-history.png` | The **Night** column now follows Setup's Dates style with the weekday and year (*Sat 05 Dec 2026*, was *5 Dec 2026*). (By the code.) |
| `img/07-obsplan-page.png` | The button under the ASIAIR result line reads **Open as text** (was **Open in Notepad**). (Seen.) |
| `img/07-plan-card-print.png` | RESHOOT: the weather line's *⚠ Dew from …* is now *Dew from …*, the plot's yellow *⚠ dew from …* label is now *dew from …*, the notes cell's *⚠ Baseline trimmed (…)* is now plain, and *grey bars* is *gray bars*. |
| `img/09-credits-page.png` | The bottom row now holds the tick **Check for new versions at start (asks GitHub once a day; never downloads anything)** between **Save credits as text…** and **Back**; the Methods entries read *A Sun-like star's colors* and *Precession … for meridian times*; the SHOBS-P entry says *started from the transit planner of SHOBS-P before 2.3.0*. Scroll so the bottom row shows. (By the code.) |

Not changed, and fine to keep: `02-create-shortcuts.png`, `04-photometry-noise.png` (the box alone), `05-edit-dialog.png`
and `06-mark-window.png` (both seen), `05-edit-exposure.png`, `05-find-transits.png`, `05-find-variables.png`,
`05-remove-dialog.png`, `06-mark-clouded.png`, `08-busy-bar.png`, `08-busy-bar-find.png`.

After the independent review fixes (7 Dec), also check when reshooting: no shot may show a red *✖ Enter your site
on the Setup page first…* line (it is a plain line now, on the Schedule page and beside the Find buttons), a red
*✖ Type a name first…* beside **Add**, or live (green) **Find suggested transits…** / **Find suggested
variables…** buttons on a page with no site entered (they are gray then). None of the 1.5.0 images shows one of
these (the Targets shots have a site, so their Find buttons are rightly live; `05-edit-dialog.png`, seen, has a
position, so **Check comps** is rightly live, and **Look up and add** is below its crop).

Worth a new shot if there is time (no chapter needs one yet): a gray button with its hover note (for chapter 8's
"Gray buttons"), and the **Build** question with **Keep it** / **Drop it** (or **… them**) (chapter 6; its text now ends
*Marked blocks are kept in History either way.*).
