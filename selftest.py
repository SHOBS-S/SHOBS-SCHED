"""SHOBS-SCHED self-test: checks this copy with the Python the shortcuts use. It changes no data: settings, targets
and the schedule are read from and written to a temporary folder only.

The log goes to selftest_log.txt next to this file and a copy to Downloads\\SHOBS-SCHED_selftest_log.txt.
Sections:
  1 environment (Python, numpy, Tkinter, time zones)
  2 sky and events against the Oct 19–24 2026 plan (dark times, meridians, transit times)
  3 planner: the five golden nights
  4 weather and export (recorded forecast; CSV; plan card)
  4b exposure by S/N (1.4.0): the shared shobs_profile.py, an example SHOBS-FLUX profile, the noise model and its
    verdict, the flip notes, the SHOBS-P DOI
  5 the window (all four pages, a build, the CSV) — needs a display
  6 live services (NASA Exoplanet Archive, SIMBAD and its IDIA mirror, VizieR and its IDIA mirror, AAVSO VSX,
    Open-Meteo, and the ExoClock and ExoFOP priority lists): reported, never a failure
"""
from __future__ import annotations

import io
import json
import os
import shutil
import sys
import tempfile
import time
import traceback
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = tempfile.mkdtemp(prefix="shobs_sched_selftest_")
os.environ["SHOBS_SCHED_HOME"] = TMP
os.environ["SHOBS_P_SETTINGS"] = os.path.join(TMP, "no_shobs_p.json")
os.environ["SHOBS_DATA_HOME"] = os.path.join(TMP, "shobs")      # never the computer's own SHOBS-FLUX profiles
sys.path.insert(0, HERE)

OUT = io.StringIO()
FAILS: list[str] = []


def say(line: str = "") -> None:
    print(line)
    OUT.write(line + "\n")


def check(name: str, ok: bool, detail: str = "") -> None:
    say(f"  {'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    if not ok:
        FAILS.append(name)


def section(title: str, fn) -> None:
    say("")
    say(title)
    t0 = time.time()
    try:
        fn()
    except Exception:
        FAILS.append(title)
        say("  FAIL  (unexpected error)")
        for line in traceback.format_exc().splitlines():
            say("        " + line)
    say(f"  ({time.time() - t0:.1f} s)")


def golden():
    with open(os.path.join(HERE, "tests", "fixtures", "golden_oct19_24.json"), encoding="utf-8") as fh:
        return json.load(fh)


def minutes(hhmm_a: str, hhmm_b: str) -> float:
    a = int(hhmm_a[:2]) * 60 + int(hhmm_a[3:])
    b = int(hhmm_b[:2]) * 60 + int(hhmm_b[3:])
    d = (a - b) % 1440
    return min(d, 1440 - d)


def s1_environment():
    import numpy
    say(f"  Python {sys.version.split()[0]} ({sys.executable})")
    say(f"  numpy {numpy.__version__}")
    try:
        import matplotlib
        from matplotlib.backends import backend_agg  # noqa: F401  (the night plot and its PNG)
        from matplotlib.backends import backend_tkagg  # noqa: F401  (the Schedule tab's plot)
        ok, ver = True, matplotlib.__version__
    except Exception as exc:
        if sys.platform.startswith("win"):
            fix = "run Create shortcuts.bat again"
        elif sys.platform == "darwin":
            fix = "start SHOBS-SCHED again with Start SHOBS-SCHED.command"
        else:
            fix = "start SHOBS-SCHED again with ./run_linux.sh"
        ok, ver = False, f"does not load ({exc}); {fix}"
    check(f"matplotlib {ver} (the night plot)", ok)
    import tkinter
    say(f"  Tk {tkinter.TkVersion}")
    from zoneinfo import ZoneInfo
    for z in ("America/New_York", "Australia/Sydney", "Europe/Oslo", "Asia/Tokyo"):
        ZoneInfo(z)
    check("time zones load (tzdata)", True)
    import settings
    check("settings point at the test folder", settings.settings_path().startswith(TMP))
    check("time-zone guess", bool(settings.guess_tz()), settings.guess_tz())
    import shared_check   # shobs-build-kit: the shared files re-hashed against shared_manifest.json (as SHOBS-P's)
    problems = shared_check.check()
    check("shared files match shared_manifest.json", problems == [], "; ".join(problems))


def s2_sky():
    import events
    import sky
    from models import Site, Target
    g = golden()
    site = Site.from_dict(g["site"])
    tg = {t["name"]: Target.from_dict(t) for t in g["targets"]}
    for n in g["nights"]:
        d = date.fromisoformat(n["date"])
        info = sky.night_info(d, site)
        dusk, dawn = sky.hhmm(info["dusk"], site.tz), sky.hhmm(info["dawn"], site.tz)
        check(f"{n['date']} dark {dusk}–{dawn}", minutes(dusk, n["dusk"]) <= 3 and minutes(dawn, n["dawn"]) <= 3,
              f"plan {n['dusk']}–{n['dawn']}")
        j0, j1 = sky.night_span(d, site)
        for name, exp in n.get("transits", {}).items():
            t = tg[name]
            ev = [e for e in events.transit_events(t.planet_obj(), t.ra, t.dec, j0, j1)]
            got = [sky.hhmm(ev[0][k], site.tz) for k in ("t1", "tc", "t4")] if ev else ["—"] * 3
            ok = bool(ev) and all(minutes(a, b) <= 3 for a, b in zip(got, exp))
            check(f"{n['date']} {name} {'/'.join(got)}", ok, "plan " + "/".join(exp))
        for name, exp in n.get("blackouts", {}).items():
            b = [x for x in events.blackouts(tg[name], j0, j1) if minutes(sky.hhmm(x["start"], site.tz), exp[0]) <= 3]
            check(f"{n['date']} {name} blackout {exp[0]}–{exp[1]}", bool(b))
    hd = tg["HD 219134"]
    mer = sky.hhmm(sky.target_meridian(hd.ra, hd.dec, site, sky.local_jd(date(2026, 10, 21), 23, 0, site.tz)), site.tz)
    check(f"HD 219134 meridian 21 Oct {mer}", minutes(mer, "22:40") <= 2, "plan 22:40")


def s3_planner():
    import planner
    import settings
    import sky
    from models import Optics, Site, Target
    g = golden()
    site, optics = Site.from_dict(g["site"]), Optics.from_dict(g["optics"])
    options = dict(settings.DEFAULT_OPTIONS)
    all_t = [Target.from_dict(t) for t in g["targets"]]
    for n in g["nights"]:
        d = date.fromisoformat(n["date"])
        tg = [t for t in all_t if t.name in n["enabled"]]
        night = planner.build_night(d, site, optics, tg, options)
        blocks = night.blocks_obj()
        names = {b.name for b in blocks}
        missing = [x for x in n["enabled"] if x not in names]
        line = ", ".join(f"{b.name} {sky.hhmm(b.start, site.tz)}–{sky.hhmm(b.end, site.tz)}" for b in blocks)
        check(f"{n['date']} every planned target placed", not missing, line if not missing else f"missing {missing}")
        bs = sorted(blocks, key=lambda b: b.start)
        check(f"{n['date']} no overlapping blocks", all(a.end <= b.start + 1e-6 for a, b in zip(bs, bs[1:])))
    t0 = time.time()
    sch = planner.build_schedule(date(2026, 10, 19), 7, site, optics, all_t, options)
    check("7-night build with every target", len(sch.nights) == 7, f"{time.time() - t0:.1f} s")


def s4_weather_export():
    import export
    import planner
    import settings
    import weather
    from models import Optics, Site, Target
    g = golden()
    site, optics = Site.from_dict(g["site"]), Optics.from_dict(g["optics"])
    fx = os.path.join(HERE, "tests", "fixtures", "weather_openmeteo_shobs_20261022.json")
    with open(fx, encoding="utf-8") as fh:
        reply = json.load(fh)
    old = weather.http_get_json
    weather.http_get_json = lambda *a, **k: reply
    try:
        got = weather.OpenMeteo().fetch(site, date(2026, 10, 22), 2, dict(settings.DEFAULT_OPTIONS))
    finally:
        weather.http_get_json = old
    first = got.get("2026-10-22", {})
    check("recorded Open-Meteo forecast parses", bool(first.get("hours")), first.get("summary", ""))
    tg = [Target.from_dict(t) for t in g["targets"]]
    by_id = {t.id: t for t in tg}
    n = planner.build_night(date(2026, 10, 22), site, optics, [t for t in tg if t.name in ("HD 219134", "K2-29 b")],
                            dict(settings.DEFAULT_OPTIONS))
    rows = export.table_rows(n, site, targets_by_id=by_id)
    check("nightly table rows", len(rows) == len(n.blocks) and all(r.get("time") for r in rows))
    csv = export.asiair_csv([n], by_id, site, optics=optics)
    check("ASIAIR CSV", csv.count("\n") + 1 == 1 + len({b["target_id"] for b in n.blocks}), csv.splitlines()[0][:60])
    import nina_sequence
    root, seq = nina_sequence.sequence(n, by_id, site, optics, dict(settings.DEFAULT_OPTIONS))
    back = json.loads(nina_sequence.text(root))["Items"]["$values"] if root else []
    check("NINA sequence", len(back) == 3 and len(back[1]["Items"]["$values"]) == len(seq["runs"]) > 0,
          f"{len(seq['runs'])} targets")
    html = export.plan_card_html([n], site, settings.default_settings(), targets_by_id=by_id)
    check("plan card HTML", "K2-29 b" in html and "HD 219134" in html)


def s4b_snr():
    import credits
    import instrument
    import planner
    import shobs_profile as sp
    import snr
    from models import Optics, Target
    g = golden()
    optics = Optics.from_dict(dict(g["optics"], telescope="14in RC"))
    check(f"shared shobs_profile.py {sp.SHOBS_PROFILE_VERSION}", sp.SHOBS_PROFILE_VERSION == instrument.BUILT_AGAINST
          and not sp.self_check(), f"built against {instrument.BUILT_AGAINST}")
    home = os.environ["SHOBS_DATA_HOME"]
    check("no SHOBS-FLUX profile: rough estimate", instrument.resolve(optics, {}) is None
          and instrument.inputs(optics, {}, 280).rough and not os.path.exists(home))
    # the cold-start zero point predicts 1.3.0's peak
    inp = instrument.inputs(optics, {}, 280)
    old, new = planner.predict_peak_adu(11.4, 60, optics, {}, 1.2), snr.peak_adu(inp, 11.4, 60, 1.2)
    check(f"cold start matches 1.3.0's peak ({new:,.0f} vs {old:,.0f} ADU)", abs(new / old - 1) < 0.01)
    t0 = Target.from_dict([x for x in g["targets"] if x["name"] == "TOI-2046 b"][0])
    t0.exposure_s = None
    cs = planner.exposure_plan(t0, optics, {}, 1.3, 0.0, 280, mode="safe")
    old13 = planner.estimate_exposure(t0, optics, {}, 1.3)["exposure_s"]
    e_max = (cs.get("bounds") or {}).get("e_max", float("inf"))
    want = old13 if old13 <= e_max else max(x for x in planner.STANDARD_EXPOSURES if x <= e_max)
    check(f"cold start: Longest safe is 1.3.0's rule inside the 1.4.1 bounds ({cs['exposure_s']:g} s, "
          f"{cs.get('bound') or ''})", cs["exposure_s"] == want, f"1.3.0 alone: {old13:g} s")
    shutil.copytree(os.path.join(HERE, "tests", "fixtures", "shobs_data"), home, dirs_exist_ok=True)
    instrument._CACHE.clear()
    res = instrument.resolve(optics, {})
    check("example SHOBS-FLUX profile found for the 14in RC", bool(res) and res["id"].startswith("14in-rc-2900mm"),
          res["id"] if res else "none")
    t = Target.from_dict([x for x in g["targets"] if x["name"] == "TOI-2046 b"][0])
    t.exposure_s = None
    d = planner.exposure_plan(t, optics, {}, airmass=1.3, moon_penalty=0.0, elevation_m=280)
    check("rough numbers: a transit stays on Longest safe", d["mode"] == "safe" and d["safe_until_measured"])
    t.exposure_mode = "precision"
    p = planner.exposure_plan(t, optics, {}, airmass=1.3, moon_penalty=0.0, elevation_m=280)
    check(f"TOI-2046 b by S/N: {p['exposure_s']:g} s, {snr.ppt(p['sigma'])} per 10 min, {p['verdict']}",
          p["mode"] == "precision" and p["verdict"] == "Detectable?" and p["snr"] and p["snr"] > 10, p["reason"])
    sat = planner.exposure_plan(t, optics, {}, 1.3, 0.0, 280, mode="own", exposure_s=600)
    check(f"a saturating exposure says {sat['verdict']}", sat["verdict"] == "Saturates?", sat["reason"])
    m = snr.rebase_moon_penalty(3.0, 21.5, 18.84)
    check(f"the Moon on a measured 18.84 sky adds {m:.2f} mag (not 3)", 0.5 < m < 1.0)
    safe = planner.exposure_plan(t, optics, {}, 1.3, 0.0, 280, mode="safe")
    check(f"with a profile, Longest safe ({safe['exposure_s']:g} s) never says Saturates",
          not safe.get("saturated") and not str(safe["verdict"]).startswith("Saturates"), safe["reason"])
    t.exposure_mode = ""
    typed = planner.exposure_plan(t, optics, {"snr_zp": 21.0}, 1.3, 0.0, 280)
    tsafe = planner.exposure_plan(t, optics, {"snr_zp": 21.0}, 1.3, 0.0, 280, mode="safe")
    check("a zero point typed in Setup: Best precision, and Longest safe on the same peak model",
          typed["mode"] == "precision" and not typed["rough"] and tsafe["peak_frac"] <= 0.8 + 1e-9,
          f"Longest safe {tsafe['exposure_s']:g} s, peak {tsafe['peak_frac'] * 100:.0f} %")
    check("flip notes by type", planner.flip_start_note("transit", "22:40") == "Start before the meridian and let it "
          "flip (~22:40). Pre-flip frames are kept; SHOBS-P fits the flip step."
          and "no weight in the night mean" in planner.flip_start_note("variable", "22:40"))
    check("SHOBS-P cited by its concept DOI", "zenodo.23417063" in credits.credits_text()
          and "23417064" not in credits.credits_text())
    shutil.rmtree(home, ignore_errors=True)
    instrument._CACHE.clear()


def s5_window():
    try:
        import tkinter
        root = tkinter.Tk()
        root.destroy()
    except Exception as exc:
        say(f"  SKIP  no display ({exc})")
        return
    import subprocess
    # Its own process: the window test turns the network off and uses its own temporary folder.
    p = subprocess.run([sys.executable, os.path.join(HERE, "sched_app.py"), "--selftest-ui"], cwd=HERE,
                       capture_output=True, text=True, timeout=600)
    for line in (p.stdout + p.stderr).strip().splitlines()[-12:]:
        say("        " + line)
    check("window: all pages, a build, the CSV, a mark and History", p.returncode == 0)


def s6_live():
    import urllib.request

    import settings
    tests = [
        ("NASA Exoplanet Archive", "https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query="
         "select+pl_name+from+pscomppars+where+pl_name+%3D+%27HAT-P-23+b%27&format=csv"),
        ("SIMBAD", "https://simbad.cds.unistra.fr/simbad/sim-id?Ident=HD+219134&output.format=ASCII"),
        ("VizieR (VSX copy)", "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync?REQUEST=doQuery&LANG=ADQL"
         "&FORMAT=csv&QUERY=SELECT+Name+FROM+%22B/vsx/vsx%22+WHERE+Name%3D%27BL+Cam%27"),
        ("SIMBAD mirror (IDIA)", "https://simbad.idia.ac.za/simbad/sim-id?Ident=HD+219134&output.format=ASCII"),
        ("VizieR mirror (IDIA)", "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/vsx/vsx&Name=BL+Cam"
         "&-out.max=1"),
        ("AAVSO VSX", "https://www.aavso.org/vsx/index.php?view=api.object&ident=BL+Cam&format=json"),
        ("Open-Meteo", "https://api.open-meteo.com/v1/forecast?latitude=35&longitude=-80&hourly=temperature_2m"
         "&forecast_days=1"),
    ]
    for name, url in tests:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": f"SHOBS-SCHED/{settings.APP_VERSION} selftest"})
            with urllib.request.urlopen(req, timeout=20) as r:
                say(f"  OK    {name} answered (HTTP {r.status})")
        except Exception as exc:
            say(f"  NOTE  {name} did not answer ({exc}); SCHED falls back to its saved copies")
    # the optional priority lists of Find suggested transits (1.3.0): information only, never a failure
    try:
        import targets
        lists = (("ExoClock planet list", targets.EXOCLOCK_URL, targets.parse_exoclock_json, "planets"),
                 ("ExoFOP TOI table", targets.EXOFOP_TOI_URL, targets.parse_exofop_csv, "TOIs (not FP/FA)"))
    except Exception as exc:
        say(f"  NOTE  priority lists not checked ({exc})")
        lists = ()
    for name, url, parse, what in lists:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": f"SHOBS-SCHED/{settings.APP_VERSION} selftest"})
            with urllib.request.urlopen(req, timeout=120) as r:
                text = r.read().decode("utf-8", "replace")
            say(f"  OK    {name} answered: {len(parse(text))} {what}")
        except Exception as exc:
            say(f"  NOTE  {name}: {exc}; Find suggested transits searches without it")


def _downloads() -> str:
    """The Downloads folder the app uses (Windows' known folder, even when moved to another drive)."""
    try:
        import settings
        return settings.downloads_dir()
    except Exception:
        return os.path.join(os.path.expanduser("~"), "Downloads")


def s4c_bounds():
    """1.4.1 (#6): the three bounds and 'an answer always comes back'; the new-version check (#5) offline."""
    import planner
    import shobs_update
    from models import Target, VarElements
    el = VarElements(vtype="DSCT", period=0.149082, epoch=2460000.0, any_time=True, mag_max=13.5, mag_min=13.57)
    t = Target(name="GSC 03308-00462 (test)", kind="campaign", ra=300.0, dec=50.0, vmag=13.5,
               elements=el.__dict__.copy())
    from models import Optics
    optics = Optics.from_dict(dict(golden()["optics"], telescope="14in RC"))
    p = planner.exposure_plan(t, optics, {}, 1.1, 0.0, 280)
    check(f"P/50 caps a δ Scuti's frame cycle: {p['exposure_s']:g} s ({p.get('bound')})",
          p["exposure_s"] + 3.0 <= 0.149082 * 86400 / 50 and str(p.get("bound", "")).startswith("cadence-limited"),
          p.get("bounds_line", ""))
    fast = Target.from_dict(dict(t.to_dict(), elements=dict(el.__dict__, period=0.002)))
    q = planner.exposure_plan(fast, optics, {}, 1.1, 0.0, 280)
    check("a cap under the frame cycle still answers (shortest exposure + why)",
          q["exposure_s"] == planner.STANDARD_EXPOSURES[0]
          and any(n.startswith("cadence-limited: frame cycle") for n in q.get("exposure_notes") or []))
    hl = shobs_update.parse_highlights("Highlights:\n- one\n- two\n\nmore")
    check("new-version check reads a release's Highlights (no network)", hl == ["one", "two"]
          and shobs_update.note_text("SHOBS-SCHED", "9.9.9", hl).endswith("— click for details"))


def s4d_history():
    """1.5.0 (#8): the History page's Replaced rule and summary, and reading a block's actuals from frames."""
    import actuals
    import history
    import shobs_data_link
    from models import Schedule
    recs = [{"date": "2026-11-08", "target_id": "a", "name": "HD 219134", "status": "done", "minutes": 300.0},
            {"date": "2026-11-08", "target_id": "b", "name": "MW Cam", "status": "planned", "minutes": 60.0}]
    rows = history.collect(Schedule(history=recs), "2026-12-06")
    sm = history.summary(rows)
    check("History: a never-marked block on a Done night is Replaced, not counted",
          [r.word for r in rows] == ["Done", "Replaced"] and sm["not_marked"] == 0 and sm["clear"] == 1)
    d = os.path.join(TMP, "lights")
    os.makedirs(d, exist_ok=True)
    cards = ["SIMPLE  =                    T", "BITPIX  =                   16", "NAXIS   =                    0",
             "IMAGETYP= 'Light'", "OBJECT  = 'HD 219134'", "EXPTIME =                 30.0",
             "DATE-OBS= '2026-12-05T01:14:00'", "END"]
    data = "".join(c.ljust(80) for c in cards).encode("ascii")
    with open(os.path.join(d, "Light_001.fit"), "wb") as fh:
        fh.write(data + b" " * (-len(data) % 2880))
    res = actuals.read_actuals(d, ["HD 219134 b"])
    check("a block's actuals read from its frames' headers (OBJECT, DATE-OBS, EXPTIME)",
          res["frames"] == 1 and res["exposure_s"] == 30.0, actuals.words(res, "HD 219134 b"))
    check(f"shared SHOBS-DATA link {shobs_data_link.SHOBS_DATA_LINK_VERSION} (night_lights)",
          shobs_data_link.SHOBS_DATA_LINK_VERSION == "1.3.0" and hasattr(shobs_data_link, "night_lights"))


def main() -> int:
    import settings
    say(f"SHOBS-SCHED self-test, version {settings.APP_VERSION}, {time.strftime('%Y-%m-%d %H:%M')}")
    say(f"Folder: {HERE}")
    section("1. Environment", s1_environment)
    section("2. Sky and events vs the Oct 19-24 plan", s2_sky)
    section("3. Planner: the five golden nights", s3_planner)
    section("4. Weather and export", s4_weather_export)
    section("4b. Exposure by S/N", s4b_snr)
    section("4c. Exposure bounds and the new-version check (1.4.1)", s4c_bounds)
    section("4d. History and what happened (1.5.0)", s4d_history)
    section("5. Window", s5_window)
    section("6. Live services (information only)", s6_live)
    say("")
    # Fable X-5: one result line in all four SHOBS apps (as SHOBS-P's): "RESULT: ALL PASSED" or
    # "RESULT: N FAILED: …"; exit codes 0 passed, 10 checks failed, 11 crashed
    say("RESULT: " + ("ALL PASSED" if not FAILS else f"{len(FAILS)} FAILED: " + "; ".join(FAILS)))
    text = OUT.getvalue()
    for path in (os.path.join(HERE, "selftest_log.txt"),
                 os.path.join(_downloads(), "SHOBS-SCHED_selftest_log.txt")):
        try:
            if os.path.isdir(os.path.dirname(path)):
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(text)
        except OSError:
            pass
    shutil.rmtree(TMP, ignore_errors=True)
    # 1.5.0: the exit codes the launchers read (as SHOBS-P's): 0 passed, 10 checks failed, 11 crashed
    return 0 if not FAILS else 10


def run() -> int:
    try:
        return main()
    except Exception:
        import traceback
        text = OUT.getvalue() + "\nCRASHED:\n" + traceback.format_exc()
        print("CRASHED:\n" + traceback.format_exc())
        try:
            with open(os.path.join(HERE, "selftest_log.txt"), "w", encoding="utf-8") as fh:
                fh.write(text)
        except OSError:
            pass
        return 11


if __name__ == "__main__":
    sys.exit(run())
