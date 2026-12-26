"""SHOBS-SCHED settings, target list, saved schedule and cache locations.

Files (in the user's home folder, like SHOBS-P):
  .shobs_sched_settings.json   site, optics, planner options, weather source, display units
  .shobs_sched_targets.json    targets, priorities, campaign rules and goals
  .shobs_sched/                schedule.json, cache/, sched.log
SHOBS-P's .shobs_p_settings.json is READ (site, optics, observer, its transit finder's limits) and never
written: each app owns its settings.
Tests point everything elsewhere with the SHOBS_SCHED_HOME and SHOBS_P_SETTINGS environment variables."""
from __future__ import annotations

import json
import math
import os
import time
from datetime import datetime, timezone

from models import Optics, Schedule, Site, Target

APP_NAME = "SHOBS-SCHED"
APP_TITLE = "Shiloh Hill Observatory – Photometry Scheduler (SHOBS-SCHED)"
APP_VERSION = "1.7.0"
REPO = "SHOBS-S/SHOBS-SCHED"   # GitHub: releases, and the new-version check (shobs_update.py, #5)


def home() -> str:
    return os.environ.get("SHOBS_SCHED_HOME") or os.path.expanduser("~")


def settings_path() -> str:
    return os.path.join(home(), ".shobs_sched_settings.json")


def targets_path() -> str:
    return os.path.join(home(), ".shobs_sched_targets.json")


def data_dir() -> str:
    d = os.path.join(home(), ".shobs_sched")
    os.makedirs(d, exist_ok=True)
    return d


def schedule_path() -> str:
    return os.path.join(data_dir(), "schedule.json")


def cache_dir() -> str:
    d = os.path.join(data_dir(), "cache")
    os.makedirs(d, exist_ok=True)
    return d


def log_path() -> str:
    return os.path.join(data_dir(), "sched.log")


def shobs_p_settings_path() -> str:
    return os.environ.get("SHOBS_P_SETTINGS") or os.path.join(os.path.expanduser("~"), ".shobs_p_settings.json")


# ---- planner and display options (all settable; defaults from the Requirements doc) -------------------------------

DEFAULT_OPTIONS = {
    # building the night
    "overhead_slew_min": 3.0,          # slew + settle + plate solve/re-center between blocks
    "overhead_focus_min": 5.0,         # autofocus at the start of the night and when a block asks for it
    "focus_each_target": False,        # 1.7.0: leave time for an autofocus before every target (not only at dusk and
                                       # after a defocused block)
    "flip_lead_min": 12.0,             # start a block this long before its meridian and let the mount flip (10–15)
    "flip_settle_min": 4.0,            # time lost to the flip itself (slew, solve, guide restart)
    "baseline_min": 60.0,              # wanted out-of-transit baseline each side for planned transits
    "baseline_trim_min": 20.0,         # shortest baseline each side when two fixed targets collide
    "min_gap_report_min": 15.0,        # free gaps shorter than this are not listed
    "nights": 1,                       # schedule length (1–7)
    "dew_sensitive_end": True,         # end dew-sensitive runs at the predicted dew onset
    # Suggested transits (John's order, 20 Oct)
    "suggest_vmin": 9.0,
    "suggest_vmax": 13.0,
    "suggest_min_depth": 0.005,
    "suggest_baseline_min": 30.0,
    "suggest_max": 25,                 # Find suggested transits: how many (the Find pop-up sets it; John 24 Oct)
    "suggest_moon_penalty_max": 3.0,   # magnitudes of Moon-brightened sky allowed
    "suggest_exoclock_levels": [],     # Find suggested transits: ExoClock priorities to search ([] = not used; 1.3.0)
    "suggest_exofop_max": None,        # … and the ExoFOP SG1 priority threshold 1–4 (None = not used)
    "darks_on_hand": [],               # exposures (s) the dark library already covers (Setup; fix list 2)
    "tc_sigma_warn_min": 10.0,         # ⚠ when a transit's predicted Tc uncertainty is over this
    # the site-wide default Moon distance (John 26 Oct; Setup's "Mount and limits" box): "phase" = by the Moon's
    # phase that night, "fixed" = moon_sep_fixed every night, "off" = none. A target's own "Moon at least" wins.
    # Applies only while the Moon is up. Per-phase values are mid-range of John's (crescent ~15–20°, quarter
    # 30–40°, gibbous 45–60°, full 60–90°): a little nearer the generous end, as the Moon-brightened sky limit
    # already rejects the worst sky.
    "moon_sep_mode": "phase",
    "moon_sep_fixed": 30.0,
    "moon_sep_crescent": 20.0,
    "moon_sep_quarter": 35.0,
    "moon_sep_gibbous": 50.0,
    "moon_sep_full": 70.0,
    # sky
    "dark_sky_v": 21.5,                # mag/arcsec², for the Moon penalty
    # weather
    "weather_source": "Open-Meteo",
    "dew_spread_c": 2.5,               # dew onset when temperature − dew point falls under this
    # exposures
    "target_peak_frac": 0.8,           # aim the predicted peak at this fraction of the linear limit
    "fwhm_arcsec": 3.0,                # typical seeing FWHM for the cold-start estimate
    "defocus_fwhm_factor": 1.5,        # a defocused target's stars are this many times wider (peak estimate)
    "list_caps_25": True,              # the 12 → 25 cap migration is done (new installs never migrate)
    # exposure by S/N (1.4.0, issue #4; instrument.py, snr.py): the SHOBS-FLUX system profile to read ("auto" =
    # the one matching the telescope and camera, "none", or a profile id) and Setup's own "Photometry noise"
    # values (None = from FLUX, else a rough estimate)
    "snr_profile": "auto",
    "snr_zp": None,                    # zero point of the main band, mag for 1 e⁻/s at airmass 1
    "snr_k": None,                     # extinction, mag per airmass
    "snr_sky": None,                   # dark-sky brightness, mag/arcsec²
    "snr_fwhm": None,                  # seeing FWHM in focus, arcsec
    "snr_read_noise": None,            # e⁻
    "snr_dark": None,                  # e⁻ per pixel per second
    "snr_cy": None,                    # Young's scintillation C_Y
    # the full NINA sequence (1.7.0, GitHub #1; nina_sequence.py)
    "nina_cool_c": None,               # camera temperature to cool to, °C (None = the file does not cool or warm)
    "nina_offset": None,               # camera offset (None = the camera's own setting in NINA)
    "nina_min_alt": 30.0,              # NINA stops a target that sinks to this altitude
    "nina_defocus_steps": None,        # focuser steps added after autofocus for a "defocus" target
    "nina_angle_deg": None,            # position angle NINA shows for the usual framing; None = 360 − the ASIAIR one
    "suggest_hide_out_of_reach": False,   # Find suggested transits: leave out those whose S/N verdict is Out of reach
}


# options that change only the files written for NINA, never the plan (no "Plan out of date" when one is changed)
EXPORT_ONLY = frozenset({"nina_cool_c", "nina_offset", "nina_min_alt", "nina_defocus_steps", "nina_angle_deg"})


def default_settings() -> dict:
    return {"version": APP_VERSION, "site": Site().to_dict(), "optics": Optics().to_dict(),
            "options": dict(DEFAULT_OPTIONS), "observer_code": "", "set_here": [], "shobs_p_read": "",
            "from_fits": {}, "from_finder": {}, "export_dir": "",
            # OBSPlan page: the ASIAIR folder ("" = Downloads); night plots on the printed card
            "asiair_dir": "", "card_plots": True,
            # 1.4.1 (#5): the new-version check (shobs_update.py) — on by default; the last answer kept
            "check_updates": True,
            # 1.5.0 (#8): the last Lights folder the mark window read frames from (when SHOBS-DATA has no library)
            "last_lights": ""}


def _windows_downloads() -> str | None:
    """The real Downloads known folder on Windows (it can be moved, e.g. to another drive), or None."""
    try:
        import ctypes
        import uuid
        from ctypes import wintypes

        class GUID(ctypes.Structure):
            _fields_ = [("Data1", wintypes.DWORD), ("Data2", wintypes.WORD), ("Data3", wintypes.WORD),
                        ("Data4", ctypes.c_ubyte * 8)]
        u = uuid.UUID("{374DE290-123F-4565-9164-39C4925E467B}")      # FOLDERID_Downloads
        g = GUID(u.fields[0], u.fields[1], u.fields[2], (ctypes.c_ubyte * 8).from_buffer_copy(u.bytes[8:]))
        out = ctypes.c_wchar_p()
        if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(g), 0, None, ctypes.byref(out)) != 0:
            return None
        path = out.value
        ctypes.windll.ole32.CoTaskMemFree(out)
        return path or None
    except Exception:
        return None


def downloads_dir() -> str:
    """The user's Downloads folder (Windows: the Downloads known folder), else ~/Downloads, else the home folder."""
    if os.name == "nt":
        p = _windows_downloads()
        if p and os.path.isdir(p):
            return p
    p = os.path.join(os.path.expanduser("~"), "Downloads")
    return p if os.path.isdir(p) else os.path.expanduser("~")


def export_dir(s: dict) -> str:
    """Where Save CSV opens: the last folder used when it still exists, else the Downloads folder."""
    last = str((s or {}).get("export_dir") or "")
    return last if last and os.path.isdir(last) else downloads_dir()


def _read_json(path: str):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except OSError:
        return None
    except ValueError:
        # unreadable (corrupt) file: keep a copy beside it before defaults replace it on the next save
        try:
            import shutil
            shutil.copy2(path, path + ".bad")
            log(f"{os.path.basename(path)} could not be read; copy kept as {os.path.basename(path)}.bad")
        except Exception:
            pass
        return None


def _write_json(path: str, data) -> bool:
    """Write atomically: a crash or a bad value never leaves a half-written file."""
    try:
        text = json.dumps(data, indent=2, ensure_ascii=False)
    except (TypeError, ValueError):
        return False
    tmp = path + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.replace(tmp, path)
        return True
    except OSError:
        return False


def load_settings() -> dict:
    """SCHED's settings merged over the defaults (new options appear with their defaults)."""
    data = _read_json(settings_path())
    out = default_settings()
    if isinstance(data, dict):
        for k, v in data.items():
            if k == "options" and isinstance(v, dict):
                out["options"].update(v)
            else:
                out[k] = v
        if "from_fits" not in data:          # written by v1.0.0, which never put these limits in set_here
            migrate_v1_limits(out)
        raw = data.get("options") if isinstance(data.get("options"), dict) else {}
        if not raw.get("list_caps_25"):      # written before round 4: migrate once (the default says done)
            out["options"].pop("list_caps_25", None)
            migrate_list_caps(out)
        if raw and "moon_sep_mode" not in raw:   # a settings file from before 1.3.0: say once that the site-wide
            out["moon_default_new"] = True       # Moon distance is new (Fable 1.3.0 review; not saved, see App)
    return out


def migrate_list_caps(s: dict) -> None:
    """The suggestion lists' old default cap of 12 becomes the new default 25, once (John 24 Oct: 12 rows looked
    like a limit of the page). A cap the user chose (any other number) stays; later choices of 12 stay too."""
    o = s.setdefault("options", {})
    if o.get("list_caps_25"):
        return
    if o.get("suggest_max") in (12, 12.0):
        o["suggest_max"] = 25
    vs = o.get("var_search")
    if isinstance(vs, dict) and vs.get("max_results") in (12, 12.0):
        vs["max_results"] = 25
    o["list_caps_25"] = True


MOON_PHASES = ("crescent", "quarter", "gibbous", "full")
MOON_SEP_MODES = ("phase", "fixed", "off")


def moon_phase_name(illum) -> str:
    """The Moon's phase in words from its illuminated fraction (0–1): under 0.30 crescent, under 0.70 quarter,
    under 0.95 gibbous, else full (waxing and waning alike)."""
    f = _num(illum)
    f = 0.0 if f is None else f
    if f < 0.30:
        return "crescent"
    if f < 0.70:
        return "quarter"
    if f < 0.95:
        return "gibbous"
    return "full"


def _opt_deg(o: dict, key: str) -> float:
    x = _num((o or {}).get(key))
    return float(DEFAULT_OPTIONS[key]) if x is None or not (0.0 <= x <= 180.0) else x


def moon_sep_mode(options: dict | None) -> str:
    m = str((options or {}).get("moon_sep_mode") or DEFAULT_OPTIONS["moon_sep_mode"]).strip().lower()
    return m if m in MOON_SEP_MODES else DEFAULT_OPTIONS["moon_sep_mode"]


def default_moon_sep(options: dict | None, illum) -> tuple[float | None, str]:
    """Setup's default minimum Moon distance for a night whose Moon (at the middle of the night) is this
    illuminated, and the words saying which limit it is ("default for a gibbous Moon 50°"). (None, "") when the
    default is Off. A target's own "Moon at least" rule overrides it (the planner checks that first)."""
    o = options or {}
    mode = moon_sep_mode(o)
    if mode == "off":
        return None, ""
    if mode == "fixed":
        v = _opt_deg(o, "moon_sep_fixed")
        return v, f"Setup's default {v:g}°"
    ph = moon_phase_name(illum)
    v = _opt_deg(o, f"moon_sep_{ph}")
    return v, f"default for a {ph} Moon {v:g}°"


def moon_sep_text(options: dict | None) -> str:
    """Setup's Moon distance default in a few words, for pop-ups ("by phase, 20–70°", "30°", "off")."""
    o = options or {}
    mode = moon_sep_mode(o)
    if mode == "off":
        return "off"
    if mode == "fixed":
        return f"{_opt_deg(o, 'moon_sep_fixed'):g}°"
    vals = [_opt_deg(o, f"moon_sep_{p}") for p in MOON_PHASES]
    return f"by phase, {min(vals):g}–{max(vals):g}°"


def _default_of(dotted: str):
    section, _, field = dotted.partition(".")
    if section == "site":
        return Site().to_dict().get(field)
    if section == "optics":
        return Optics().to_dict().get(field)
    if section == "options":
        return DEFAULT_OPTIONS.get(field)
    return None


def same_value(a, b) -> bool:
    """Two settings values alike: numbers within a part in a million, anything else equal."""
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) \
            and not isinstance(b, bool):
        return abs(float(a) - float(b)) < 1e-6 * max(1.0, abs(float(a)))
    return a == b


def migrate_v1_limits(s: dict) -> list[str]:
    """One-time step for a settings file from v1.0.0: every limit SHOBS-P's finder could seed (minimum altitude,
    darkness, the Suggested filter) whose saved value is not SCHED's default was the user's own choice → set here,
    so the finder never overwrites it. Returns the fields marked."""
    marked = []
    for section, field, *_r in FINDER_FIELDS.values():
        dotted = f"{section}.{field}"
        val = (s.get(section) or {}).get(field)
        if val is not None and not same_value(val, _default_of(dotted)):
            mark_set_here(s, dotted)
            marked.append(dotted)
    if marked:
        log(f"settings from v1.0.0: own limits kept as set here ({', '.join(marked)})")
    return marked


def settings_writable() -> bool:
    """Fable S-12: can SHOBS-SCHED write its settings file here (asked once at start)? A test file is made beside
    it and removed; an existing settings file must also be writable."""
    path = settings_path()
    folder = os.path.dirname(path) or "."
    probe = os.path.join(folder, ".shobs_sched_write_test.tmp")
    try:
        with open(probe, "w", encoding="utf-8") as fh:
            fh.write("ok")
        os.remove(probe)
    except OSError:
        return False
    return not os.path.exists(path) or os.access(path, os.W_OK)


def save_settings(s: dict) -> bool:
    return _write_json(settings_path(), s)


def site_of(s: dict) -> Site:
    return Site.from_dict(s.get("site"))


def optics_of(s: dict) -> Optics:
    return Optics.from_dict(s.get("optics"))


# ---- SHOBS-P settings (read only) ------------------------------------------------------------------------------

SHOBS_P_FIELDS = {
    # SHOBS-P key -> (section, SCHED key)
    "site_lat": ("site", "lat"), "site_lon": ("site", "lon"), "site_elevation": ("site", "elevation_m"),
    "aperture_mm": ("optics", "aperture_mm"), "focal_mm": ("optics", "focal_mm"), "pixel_um": ("optics", "pixel_um"),
    "telescope_name": ("optics", "telescope"),
    "linear_limit_adu": ("optics", "linear_limit_adu"), "site_tz": ("site", "tz"),
}
# Fable SCHED-7 / D5: SHOBS-P 2.4.0 names its settings file's format; older SHOBS-P files have no format keys
SHOBS_P_FORMAT = "shobs-p-settings"
SHOBS_P_FORMAT_VERSION = 1
SHOBS_P_SITE_KEYS = ("site_lat", "site_lon", "site_tz")
# a plain note about the last read of SHOBS-P's file ("" = nothing to say); the Setup page shows it
shobs_p_note = ""
# the site keys a SHOBS-P file that has others lacks ("site_lat", ...): Setup says so only when its own box is empty
shobs_p_missing: list = []


def read_shobs_p() -> dict | None:
    """SHOBS-P's saved settings, or None when SHOBS-P is not installed (no file) or its file can't be used now.
    Never writes, and never leaves a file beside SHOBS-P's (Fable X-9: no .bad copy of another app's file).
    shobs_p_note says why a file that is there was not used, or which site keys it lacks."""
    global shobs_p_note, shobs_p_missing
    shobs_p_note, shobs_p_missing = "", []
    try:
        with open(shobs_p_settings_path(), encoding="utf-8-sig") as fh:      # a byte-order mark is fine
            data = json.load(fh)
    except FileNotFoundError:
        return None                                    # SHOBS-P is not installed
    except OSError as exc:
        # there, but not readable now (locked while SHOBS-P saves it, or no permission): review R1-12
        shobs_p_note = (f"SHOBS-P's settings file could not be opened ({exc.strerror or exc}); its values were not "
                        "used this time.")
        return None
    except ValueError:
        shobs_p_note = ("SHOBS-P's settings file could not be read (SHOBS-P may have been saving it); its values "
                        "were not used this time.")
        return None
    if not isinstance(data, dict):
        shobs_p_note = "SHOBS-P's settings file is not in a form SHOBS-SCHED knows; its values were not used."
        return None
    fmt, ver = data.get("format"), data.get("format_version")
    if fmt is not None and fmt != SHOBS_P_FORMAT:
        shobs_p_note = "SHOBS-P's settings file is not in a form SHOBS-SCHED knows; its values were not used."
        return None
    if fmt is not None:
        if not isinstance(ver, int) or isinstance(ver, bool) or ver < 1:
            shobs_p_note = "SHOBS-P's settings file is not in a form SHOBS-SCHED knows; its values were not used."
            return None
        if ver > SHOBS_P_FORMAT_VERSION:
            shobs_p_note = ("SHOBS-P's settings file was written by a newer SHOBS-P; update SHOBS-SCHED to read "
                            "it. Its values were not used.")
            return None
    data = {k: v for k, v in data.items() if k not in ("format", "format_version")}
    has_site = [k for k in SHOBS_P_SITE_KEYS if data.get(k) not in (None, "")]
    if has_site and len(has_site) < len(SHOBS_P_SITE_KEYS):
        shobs_p_missing = [k for k in SHOBS_P_SITE_KEYS if k not in has_site]
    return data


def _num(v):
    """A finite number, or None (text, NaN and ±inf are not values)."""
    try:
        f = float(v)
        return f if math.isfinite(f) else None
    except (TypeError, ValueError, OverflowError):
        return None


# SHOBS-P's "Tonight's transits" finder limits (its settings' "finder" section) → SCHED's starting values.
# finder key -> (section, SCHED key, lowest, highest, scale). The finder's depth is in PERCENT, SCHED's a fraction;
# its "full transit + baseline" filter is SCHED's Suggested filter. "moon" (minimum Moon separation) is not
# seeded: SCHED's default Moon distance is phase-aware (Setup's own); the finder's time strings and switches are
# its own.
FINDER_FIELDS = {
    "min_alt": ("site", "min_alt", 0.0, 89.0, 1.0),
    "sun_alt": ("site", "sun_alt", -24.0, -6.0, 1.0),
    "baseline": ("options", "suggest_baseline_min", 0.0, 600.0, 1.0),
    "vmin": ("options", "suggest_vmin", -2.0, 25.0, 1.0),
    "vmax": ("options", "suggest_vmax", -2.0, 25.0, 1.0),
    "depth": ("options", "suggest_min_depth", 0.0, 100.0, 0.01),
}


def finder_values(p: dict | None) -> dict:
    """SHOBS-P's finder limits as SCHED values ("site.min_alt" → 30.0, "options.suggest_min_depth" → 0.005).
    Missing, non-numeric or out-of-range values are skipped; a V range with min above max is skipped whole."""
    f = (p or {}).get("finder")
    out: dict = {}
    if not isinstance(f, dict):
        return out
    for key, (section, field, lo, hi, scale) in FINDER_FIELDS.items():
        v = f.get(key)
        if isinstance(v, bool):
            continue
        v = _num(v)
        if v is None or not (lo <= v <= hi):
            continue
        out[f"{section}.{field}"] = round(v * scale, 9)
    a, b = out.get("options.suggest_vmin"), out.get("options.suggest_vmax")
    if a is not None and b is not None and a > b:
        out.pop("options.suggest_vmin")
        out.pop("options.suggest_vmax")
    return out


def shobs_p_values(p: dict | None) -> dict:
    """Every value SHOBS-P's settings can give SCHED, as {"section.key": value} ("site.lat" → 35.3, "site.mount" →
    "GEM", "observer_code" → "JABA", "site.min_alt" → 30.0 from its finder). Empty or unusable values are left out."""
    p = p or {}
    out: dict = {}
    for key, (section, field) in SHOBS_P_FIELDS.items():
        if key not in p:
            continue
        if field in ("name", "tz", "telescope"):
            val = str(p[key] or "").strip()
            if not val:
                continue
        else:
            val = _num(p[key])
            if val is None:
                continue
        out[f"{section}.{field}"] = val
    mount = str(p.get("mount") or "").lower()
    if mount:
        out["site.mount"] = "altaz" if ("alt" in mount and "az" in mount) else "GEM"
    if p.get("observer_code"):
        out["observer_code"] = str(p["observer_code"])
    out.update(finder_values(p))
    return out


def protected(s: dict) -> set:
    """Fields SHOBS-P must not overwrite: typed here ("set here") or read from a FITS frame ("from FITS")."""
    return set(s.get("set_here") or []) | set(from_fits(s))


def from_fits(s: dict) -> dict:
    """The fields last filled from a FITS frame, {"optics.gain": 100.0, ...} (the value as read: a field typed over
    since is the user's own and leaves this record)."""
    ff = s.get("from_fits")
    return dict(ff) if isinstance(ff, dict) else {}


def from_finder(s: dict) -> dict:
    """The limits seeded from SHOBS-P's finder, {"site.min_alt": 30.0, ...} (the value seeded). Seeded once: a later
    change of SHOBS-P's finder does not move them; a value typed over one is the user's own and leaves this record."""
    ff = s.get("from_finder")
    return dict(ff) if isinstance(ff, dict) else {}


FINDER_DOTTED = frozenset(f"{sec}.{fld}" for sec, fld, *_r in FINDER_FIELDS.values())


def merge_shobs_p(s: dict) -> tuple[dict, list[str]]:
    """Fill site/optics from SHOBS-P where SCHED has no value of its own ("set here" and "from FITS" values always
    win); these follow SHOBS-P. Its finder's limits are STARTING values only: one is applied when SCHED's value is
    still SCHED's default, once (recorded in s['from_finder']), never again. Returns (settings, the field names that
    are SHOBS-P's, seeded limits included). s['shobs_p_read'] records the file's date.
    Also undoes an older build's slip: SHOBS-P's telescope name copied into the site name is cleared (logged; the
    name cleared is left in s['site_name_cleared'] for the Setup page to say once — not saved)."""
    p = read_shobs_p()
    taken: list[str] = []
    if not p:
        s["shobs_p_read"] = ""
        return s, taken
    keep = protected(s)
    scope = str(p.get("telescope_name") or "").strip()
    site = s.setdefault("site", {})
    if scope and str(site.get("name") or "").strip() == scope and "site.name" not in keep:
        site["name"] = ""
        s["site_name_cleared"] = scope
        log(f"site name “{scope}” was SHOBS-P's telescope name (copied there by an older build); cleared")
    seeded = from_finder(s)
    for dotted, val in shobs_p_values(p).items():
        if dotted in keep:
            continue
        section, _, field = dotted.partition(".")
        if dotted in FINDER_DOTTED:
            cur = (s.get(section) or {}).get(field)
            if dotted in seeded:                               # seeded before: SCHED keeps it
                if same_value(cur, seeded[dotted]):
                    taken.append(dotted)
                continue
            if cur is not None and not same_value(cur, _default_of(dotted)):
                continue                                       # SCHED's own value
            seeded[dotted] = val
        if not field:
            s[section] = val
        else:
            s.setdefault(section, {})[field] = val
        taken.append(dotted)
    s["from_finder"] = seeded
    try:
        stamp = os.path.getmtime(shobs_p_settings_path())
        s["shobs_p_read"] = datetime.fromtimestamp(stamp).strftime("%Y-%m-%d")
    except OSError:
        s["shobs_p_read"] = "?"
    return s, taken


def mark_set_here(s: dict, dotted: str) -> None:
    """Remember that the user changed this value in SCHED (it then overrides SHOBS-P's)."""
    lst = list(s.get("set_here") or [])
    if dotted not in lst:
        lst.append(dotted)
    s["set_here"] = lst


# ---- time zone guess ----------------------------------------------------------------------------------------------

_PREFERRED_ZONES = (
    "America/New_York", "America/Chicago", "America/Denver", "America/Phoenix", "America/Los_Angeles",
    "America/Anchorage", "Pacific/Honolulu", "America/Halifax", "America/St_Johns", "America/Sao_Paulo",
    "America/Argentina/Buenos_Aires", "America/Santiago", "America/Mexico_City", "Europe/London", "Europe/Dublin",
    "Europe/Lisbon", "Europe/Paris", "Europe/Berlin", "Europe/Warsaw", "Europe/Athens", "Europe/Helsinki",
    "Europe/Moscow", "Africa/Johannesburg", "Asia/Dubai", "Asia/Kolkata", "Asia/Shanghai", "Asia/Tokyo",
    "Australia/Perth", "Australia/Adelaide", "Australia/Brisbane", "Australia/Sydney", "Pacific/Auckland", "UTC",
)


def guess_tz() -> str:
    """An IANA zone whose January and July offsets match this computer's (Windows does not tell Python its IANA
    name). The user can change it on the Setup page; the site's zone, not the computer's, drives every time."""
    try:
        from zoneinfo import ZoneInfo
    except ImportError:
        return "UTC"
    y = datetime.now().year

    def offsets(tz):
        return tuple(datetime(y, m, 15, 12, tzinfo=tz).utcoffset() for m in (1, 7))

    try:
        mine = tuple(datetime(y, m, 15, 12).astimezone().utcoffset() for m in (1, 7))
    except Exception:
        return "UTC"
    for name in _PREFERRED_ZONES:
        try:
            if offsets(ZoneInfo(name)) == mine:
                return name
        except Exception:
            continue
    return "UTC"


def all_zones() -> list[str]:
    try:
        from zoneinfo import available_timezones
        zones = sorted(z for z in available_timezones() if "/" in z and not z.startswith(("Etc/", "SystemV/")))
        return zones + ["UTC"]
    except Exception:
        return list(_PREFERRED_ZONES)


# ---- targets and schedule ------------------------------------------------------------------------------------------

def load_targets() -> list[Target]:
    data = _read_json(targets_path())
    rows = data.get("targets", []) if isinstance(data, dict) else (data if isinstance(data, list) else [])
    out = []
    for r in rows:
        if isinstance(r, dict):
            try:
                out.append(Target.from_dict(r))
            except TypeError:
                continue
    return out


def save_targets(targets: list[Target]) -> bool:
    return _write_json(targets_path(), {"version": APP_VERSION, "targets": [t.to_dict() for t in targets]})


def load_schedule() -> Schedule:
    data = _read_json(schedule_path())
    return Schedule.from_dict(data) if isinstance(data, dict) else Schedule()


def save_schedule(sch: Schedule) -> bool:
    return _write_json(schedule_path(), sch.to_dict())


# ---- log -------------------------------------------------------------------------------------------------------

def log(line: str) -> None:
    """One time-stamped line in .shobs_sched/sched.log (rotated at 2 MB). Never raises."""
    try:
        path = log_path()
        if os.path.exists(path) and os.path.getsize(path) > 2_000_000:
            os.replace(path, path + ".1")
        stamp = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S")
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(f"{stamp}  {line}\n")
    except Exception:
        pass


def file_age_days(path: str) -> float | None:
    try:
        return (time.time() - os.path.getmtime(path)) / 86400.0
    except OSError:
        return None
