# 2. Installing and starting

SHOBS-SCHED is a Python program. You install Python once, unzip SHOBS-SCHED, and run one file that sets everything
else up. It takes a few minutes, most of it waiting for downloads.

## What you need

- **Windows 10 or 11, Linux, or a Mac.** SHOBS-SCHED comes with start files for all three. Since 1.5.0 they are the
  same start files as SHOBS-P's (only the name differs), which are used on Windows, Linux and a Mac.
- **Python 3.11 or newer, with Tkinter** (the window toolkit). Python from python.org includes it. On Windows and the
  Mac, install Python 3.14 (below; python.org makes no new 3.13 installers: 3.13.17 was the last); on Linux, 3.13 is
  the best choice. Anaconda or Miniconda also works.
- **An internet connection**, for the install and later for target lookups and the weather.

SHOBS-SCHED uses only three packages on top of Python: **NumPy**, **tzdata** (the world's time zones, so your site's
daylight-saving changes are right on every computer) and **Matplotlib** (the night plot). The setup installs them for
you.

## Install Python (Windows)

1. Go to [python.org/downloads/windows](https://www.python.org/downloads/windows/) and download **Python 3.14**
   for Windows (3.13.17, the last 3.13 with an installer, works too; a Python 3.13 you already have is used first).
   A brand-new Python often has no ready-made copies of the packages yet, so do not pick the newest one just because
   it is offered.
2. Run the installer. On the first screen, tick **Add python.exe to PATH**. The SHOBS-SCHED start files find Python
   this way.
3. Click **Install Now** and wait for it to finish.

> **Tip:** If you already have Python 3.11 or newer (for SHOBS-P, for example), you can skip this. SHOBS-SCHED tries
> each Python it finds and uses the first one that works, Tkinter included. Your Python itself is left as it is.

## Install SHOBS-SCHED on Windows

1. Unzip SHOBS-SCHED somewhere permanent, for example `C:\Astro\shobs_sched`. Avoid your Downloads folder: the
   shortcuts point at this folder, so it should not move.
2. Open the folder. It holds files such as `sched_app.py`, `Create shortcuts.bat`, `Run self-test.bat`,
   `run_windows.bat` and `README.md`.
3. Double-click **Create shortcuts.bat**. A black window opens. The first time it:
   - says `Looking for a Python that can run SHOBS-SCHED...` and lists each Python it tries, with `usable:` and its
     version beside the ones that work, or `not usable:` and the reason for the others;
   - sets up SHOBS-SCHED's own Python environment in `%LOCALAPPDATA%\SHOBS-SCHED\python-env` (your own Python is
     left untouched);
   - says `Installing the Python packages SHOBS-SCHED needs...` and downloads them, one `getting …` line each (NumPy,
     tzdata and Matplotlib). This takes a few minutes. It installs ready-made copies only, so it never has to compile
     anything. When a Python has no ready-made copies of some packages (a brand-new Python often has none yet), it
     says so and tries the next Python: 3.13, 3.12 and 3.11 first, then newer ones;
   - ends with `✔ SHOBS-SCHED is set up with Python 3.x.y.` (the version it used) and makes a **SHOBS-SCHED** icon on the Desktop and in
     the Start menu.
4. When it says `Done. Start SHOBS-SCHED from the Desktop icon or the Start menu.`, press any key to close the window.

If the window says `✖ SHOBS-SCHED could not find a Python it can use`, every Python it tried is listed above that
line with the reason. If it says `✖ SHOBS-SCHED could not set up its packages with any Python on this computer`, each
Python is listed with what went wrong. Either way, install Python 3.14 from python.org (tick **Add python.exe to
PATH**) and run **Create shortcuts.bat** again; your other Pythons can stay. `✖ SHOBS-SCHED is being set up in
another window.` means a second start while the first setup was still running: wait for that window to finish, then
start again (a setup that was cut off, by a closed window or a restart, frees its lock by itself). `✖ The packages could not be downloaded.
Check the internet connection and try again.` means just that. pip, the tool that downloads the packages, writes its
own words to `pip_log.txt` in `%LOCALAPPDATA%\SHOBS-SCHED`; attach it if you report a setup problem. If it says `The shortcuts could not be made. Leave this window open and copy the message above.`, the lines
above it say why.

![Create shortcuts.bat finishing: the packages checked, the two shortcuts made, and "Done."](img/02-create-shortcuts.png)

> **Tip:** To pin SHOBS-SCHED to the taskbar, open the Start menu, right-click **SHOBS-SCHED** and choose **Pin to
> taskbar**. The pin keeps the SHOBS-SCHED icon (not Python's).

If you ever move the SHOBS-SCHED folder, run **Create shortcuts.bat** again so the shortcuts point at the new place.

## Check the install with the self-test

1. In the SHOBS-SCHED folder, double-click **Run self-test.bat** (on Linux or a Mac, see "Linux and the Mac"
   below).
2. Wait for it to finish. It says `Running the SHOBS-SCHED self-test. It takes about a minute, longer when online
   services are slow...`. The last section waits for each online service, so the window is not stuck when one is
   slow or not answering. A SHOBS-SCHED window may open and close by itself; that is part of the test.
3. The test's own last line reads `RESULT: ALL PASSED`, and the window then ends with `✔ Self-test passed.` and
   where the log is. If a check failed, the test's last line reads `RESULT: N FAILED: …` and names the checks, and
   the window ends with `✖ Self-test: N checks failed (the RESULT line above names them).`; if the test itself
   crashed, with `✖ The self-test itself crashed (see CRASHED above).` If setup failed,
   the test never runs: the window ends with setup's own ✖ line (as for **Create shortcuts.bat**, above) and
   `Leave this window open and copy the message above.`

The test changes none of your settings, targets or schedule: it works in a temporary folder that it deletes at the
end. It checks, in nine sections (1, 2, 3, 4, 4b, 4c, 4d, 5, 6): your Python and its packages (Matplotlib and
time zones included); the sky arithmetic (dark times, meridian times, transit times) against a known week of
plans; the planner; the weather reader and the exports; the exposure by S/N (new in 1.4.0); the exposure bounds
and the new-version check (4c, new in 1.4.1); the History page and reading a block's frames (new in
1.5.0); the window itself (every page, a build, the ASIAIR list, marking a block and the History page, with the
network switched off);
and, for information only, whether the online services and the SIMBAD and VizieR mirrors answer.

Each check is marked `PASS` or `FAIL`. In the last section a service that does not answer is marked `NOTE`, not a
failure: SHOBS-SCHED falls back on its saved copies. The window section says `SKIP` when there is no screen.

The log is written to `selftest_log.txt` in the SHOBS-SCHED folder, and a copy to `SHOBS-SCHED_selftest_log.txt` in
your Downloads folder (your home folder if there is none). If you ever report a problem, attach this file. Chapter 10 has more.

## Start SHOBS-SCHED

Double-click the **SHOBS-SCHED** icon on the Desktop, or choose it from the Start menu. The program opens without a
console window, on the **Setup** page.

The window fills most of the screen. You can resize it or maximize it like any other window.

![SHOBS-SCHED on first start: the Setup page with empty fields, the line "Enter your site and equipment once", the time zone guessed from the computer's clock, and the Photometry noise box with its estimate tags](img/02-first-start.png)

### Other ways to start

**run_windows.bat** starts SHOBS-SCHED with a black console window beside it, using the same Python as the shortcuts,
and checks the packages first. Use it when the program will not start from its icon: the console shows the error,
and the window stays open with `SHOBS-SCHED did not start, or stopped with an error. Leave this window open and
copy the message above.`

### Linux and the Mac

SHOBS-SCHED comes with start files for Linux and the Mac. Since 1.5.0 they are SHOBS-P's start files with the name
changed, so they behave exactly as SHOBS-P's do. They find a Python that can run SHOBS-SCHED, give SHOBS-SCHED its own
Python environment, install the packages (ready-made copies only, so nothing is ever compiled) and start the program.

**Install Python.**

- **Mac:** install **Python 3.14** from [python.org/downloads/macos](https://www.python.org/downloads/macos/) (it
  includes Tk, the window toolkit). Pick 3.14 even if a newer Python is offered: a brand-new Python often has no
  ready-made copies of the packages yet. Python 3.13 works too, but python.org has no Mac installers after
  **3.13.17**.
- **Linux:** Python 3.13, 3.12 or 3.11 with Tkinter. Add Tkinter (and, on Debian-based systems, the venv package)
  with your package manager: Debian, Ubuntu, Mint `sudo apt install python3-tk python3-venv`; Fedora
  `sudo dnf install python3-tkinter`; Arch `sudo pacman -S tk`.

**Start SHOBS-SCHED.**

1. Unzip SHOBS-SCHED where you want to keep it.
2. Start it:
   - **Mac:** double-click **Start SHOBS-SCHED.command**. The first time, macOS may refuse to open a file from a
     downloaded zip. Then right-click (or Control-click) it, choose **Open**, and **Open** again. On macOS 15 and
     newer there may be no **Open**: go to System Settings → Privacy & Security and press **Open Anyway**. Keep the
     Terminal window open while SHOBS-SCHED runs; closing it closes the program.
   - **Mac, an app with its icon (new in 1.5.0):** double-click **Create shortcut.command** once. It makes
     **SHOBS-SCHED.app** with the SHOBS-SCHED logo in Applications (the one in your home folder if you may not write
     to the main one) and puts **SHOBS-SCHED** on your Desktop; drag it to the Dock to keep it there. The app starts
     SHOBS-SCHED from this folder through Terminal (macOS lets Terminal, but not a homemade app, read folders in
     Downloads, Desktop and Documents). If SHOBS-SCHED has not been set up yet, and at the first start of a new
     version or folder, the Terminal window stays up so you can watch the setup; other starts put it in the Dock as
     SHOBS-SCHED starts. Leave it there while SHOBS-SCHED runs (closing it closes SHOBS-SCHED). When SHOBS-SCHED
     closes, the Terminal window comes back up (with the message, if SHOBS-SCHED stopped with an error); then close
     it. While SHOBS-SCHED runs, its Dock icon is Python's, and opening the app again only says that SHOBS-SCHED is
     already running. The first time, macOS may ask whether Terminal may open files in your Downloads (or Desktop,
     Documents) folder: answer OK. Run **Create shortcut.command** again if you move the SHOBS-SCHED folder or unzip
     a new version somewhere else.
   - **Linux:** open a terminal in the SHOBS-SCHED folder and type `./run_linux.sh`. For an entry in your
     applications menu (and an icon on your Desktop, if you have one), type `./run_linux.sh --desktop` once; it
     needs no `sudo`. Run it again if you move the folder.
3. The first start says what it is doing. It looks like this (your paths and versions will differ):

        Looking for a Python that can run SHOBS-SCHED...
          Trying /Library/Frameworks/Python.framework/Versions/3.13/bin/python3...
            usable: Python 3.13.1

        Setting up SHOBS-SCHED's own Python environment with Python 3.13.1 (/Library/Frameworks/...)
        ...
        Installing the Python packages SHOBS-SCHED needs...
            getting numpy
            ...
        ✔ SHOBS-SCHED is set up with Python 3.13.1.

   Then SHOBS-SCHED opens. Later starts skip all this.

Pythons are tried in the order 3.13, 3.12, 3.11, then newer ones. A Python that cannot run SHOBS-SCHED (no Tkinter, a
Tk older than 8.6, older than 3.11) is marked `not usable:` with the reason. A Python with no ready-made copies of
some packages says so and the next one is tried; that is not an error.

If it ends with `✖ SHOBS-SCHED could not find a Python it can use` or `✖ SHOBS-SCHED could not set up its packages
with any Python on this computer`, install Python as above and start again. `✖ SHOBS-SCHED is being set up in another
window.` means a second start while the first setup still runs: wait for it, then start again. pip's own words are in `pip_log.txt`:
`~/Library/Application Support/SHOBS-SCHED/pip_log.txt` on a Mac, `~/.local/share/SHOBS-SCHED/pip_log.txt` on Linux.
Attach it if you report a setup problem.

**The self-test.** On a Mac, double-click **Run self-test.command**. On Linux, type `./run_selftest.sh`. It is the
same test as on Windows (above), and ends the same way (`✔ Self-test passed.` and where the log is); the log goes to
`selftest_log.txt` in the SHOBS-SCHED folder and a copy to `SHOBS-SCHED_selftest_log.txt` in your Downloads folder
(your home folder if there is none). On Linux with no screen it runs the window test on a hidden screen when `xvfb-run` is installed.

Times, settings files and exports work the same way as on Windows. Buttons that open a file or folder use the
system's own opener (`xdg-open` on Linux, `open` on the Mac). **Open as text** opens the file in Notepad on
Windows, in TextEdit on the Mac and in a text editor on Linux.

## Where SHOBS-SCHED keeps your things

Everything you enter is kept in your user folder (`C:\Users\<you>` on Windows, your home folder `~` elsewhere), not
in the program folder, so an update never loses it:

| File or folder | What it holds |
|---|---|
| `.shobs_sched_settings.json` | Setup (site, telescope and camera, mount, limits, horizon, weather, suggestions and darks), the remembered search choices, the ASIAIR export folder and the **Include night plots** tick. |
| `.shobs_sched_targets.json` | Your target list: every Campaign, Transit and Variable, with priorities, ticks, goals, rules and notes. |
| `.shobs_sched\schedule.json` | The saved schedule: every night, its blocks and your Done / Partial / Clouded out marks, plus the history of past nights. |
| `.shobs_sched\cache\` | Saved answers from the online services (lookups, the transit catalog, the forecast) and the latest plan card (`plan_card.html`). |
| `.shobs_sched\sched.log` | The program's log (chapter 10). |

The names start with a dot, so Windows Explorer may hide them. Type `%USERPROFILE%` into the Explorer address bar
and turn on **Hidden items** under **View** to see them.

The Python environment is separate again: it holds only Python and its packages. It is in
`%LOCALAPPDATA%\SHOBS-SCHED` on Windows, `~/Library/Application Support/SHOBS-SCHED` on a Mac, and
`~/.local/share/SHOBS-SCHED` on Linux.

> **Note:** Each file is written in one go (to a temporary file first, then swapped in), so a crash never leaves a
> half-written file. If a file ever cannot be read, SHOBS-SCHED keeps a copy beside it with `.bad` added to its name
> and starts from defaults.

## Updating to a new version

**How you hear of one (new in 1.4.1).** At start, SHOBS-SCHED asks GitHub, in the background and at most once a day,
whether a newer version is out. When one is, the status strip says so at its right end, in light blue, for example
*SHOBS-SCHED 1.4.2 is available: Exposure picks name their bound — click for details*. Click it: a small **New
version** window lists what the new version brings, with an **Open release page** button (your web browser opens the
release page, with the zip, the users manual and the full notes) and **Close**. When a release names no highlights,
the note says *… is available — see the release notes* and a click opens the page at once.

SHOBS-SCHED never downloads or installs anything itself, and nothing about you is sent (only the program's name and
version, which GitHub asks of every caller). With no internet, or when GitHub does not answer, it says nothing. To
turn the check off: **Credits and sources** → untick **Check for new versions at start (asks GitHub once a day;
never downloads anything)** at the bottom of the page (chapter 9). For an email at each
release instead: on the GitHub page, **Watch** → **Custom** → **Releases** (or follow
`https://github.com/SHOBS-S/SHOBS-SCHED/releases.atom` in a feed reader).

1. Unzip the new version, over the old folder or beside it.
2. On Windows, double-click **Create shortcuts.bat** in the new folder. It points the shortcuts at it and installs
   any new packages the new version needs. The Python environment is shared by every SHOBS-SCHED version, so this is
   quick. On Linux or a Mac, just start the new version with its start file: it checks the packages and installs
   what a new version needs. On a Mac, run **Create shortcut.command** in the new folder if you unzipped it
   somewhere else, so the SHOBS-SCHED app starts the new version. On Linux, if you made the menu entry before
   (`./run_linux.sh --desktop`), run that command once more in the new folder: the entry is rewritten, so the menu
   starts the new version and (from 1.5.1) the panel shows SHOBS-SCHED's icon. (Upgrading from 1.4.1 or older on
   Linux: `start_linux.sh` is gone; use `./run_linux.sh`.)

Your settings, targets and schedule stay where they are, in your user folder.

---

Previous: [1. What SHOBS-SCHED is](01-what-it-is.md) · Next: [3. Your first night, step by step](03-first-night.md)
