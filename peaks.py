"""1.5.2 (GitHub #13): the peak learned from the peaks your own frames measured.

SCHED's peak model was calibrated once (1.4.1) on John's on-sky logs, as a whole. A field or setup that differs (S033,
7 Dec 2026: the model read about 2.7x low then) stays wrong. SHOBS-P writes an on-sky log for every reduction (the SHOBS
data folder's onsky/, one JSON file per run): per frame the exposure, the airmass, the star size (fwhm_px) and, for
every measured star, its catalog magnitude and its brightest raw pixel (peak_adu). Where logs exist for a target
(under its own name, its host's for a planet, or the name of another target at the same position: comps.
same_star_names), the model's peak is scaled by what those frames measured:

  - each star of a frame with a catalog magnitude in the band's catalog band (comps and check, and a transit host
    itself; never a variable's or a campaign's own target, whose brightness is not its catalog value), whose peak sits
    clear of the background (MIN_SIGNAL_FRAC of the linear limit above it; more when the camera's bias is not known)
    and under MAX_PEAK_FRAC of the linear limit (a saturated or non-linear peak would read low), gives a ratio:
        (measured peak - model background) / (model peak - model background),
    the model worked out as now set (zero point, seeing, the 1.4.1 peak calibration) at that frame's exposure and
    airmass, for the focus the frame was taken at: in focus or defocused, told by the frame's own star size (Fable
    review 1.5.2 S1: else a ratio from in-focus frames would cancel the defocus of a target set to defocus);
  - the learned ratio is the LEARN_QUANTILE (84th percentile) of the ratios of the last MAX_NIGHTS nights (within
    MAX_AGE_DAYS, each with MIN_POINTS or more): a peak the frames reached on most nights, good seeing included (John,
    14 Dec 2026, Fable review M3: a median would leave half the frames peaking above the prediction);
  - only logs of the same band and of the same camera gain, camera binning and focal length (3 %) when both sides say,
    of a format this copy reads; never pre-calibrated frames (their pixels are not raw), frames SHOBS-P flagged, or
    frames without an airmass or a star size.

The ratio multiplies the star's part of every predicted peak for that target (the target and its comps alike). No
logs: the model as before. Files only (no network). Each log is read once (kept by name, modified time and size), only
when its file name says it is a wanted target's and recent enough; the folder is listed again at most every
RESCAN_S seconds. Safe to call from the window's thread and the Build's worker at once (one lock)."""
from __future__ import annotations

import json
import math
import os
import re
import threading
import time
from datetime import date

MAX_NIGHTS = 5
MAX_AGE_DAYS = 365
MIN_POINTS = 5
MIN_SIGNAL_FRAC = 0.05        # a star's peak at least this share of the linear limit above the background
MIN_SIGNAL_FRAC_NO_BIAS = 0.15  # … when the camera's bias is not known (it then counts as star light)
MAX_PEAK_FRAC = 0.9           # … and under this share of the linear limit (non-linear / saturated peaks read low)
RATIO_LIMITS = (0.1, 10.0)    # a learned ratio outside these is not believed (a wrong star, a wrong log)
LEARN_QUANTILE = 0.84
FOCAL_TOL = 0.03
RESCAN_S = 2.0
RESULTS_MAX = 256
LOG_FORMAT = "shobs-onsky-log"

_LOCK = threading.RLock()
_FILES: dict = {}             # (folder, file name) → (mtime, size, summary or None)
_LIST = {"folder": None, "at": 0.0, "names": (), "gen": 0}
_RESULTS: dict = {}


def _key(name) -> str:
    return re.sub(r"[\s_\-]+", "", str(name or "")).lower()


def _num(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def onsky_dir() -> str:
    try:
        import shobs_profile as sp
        return sp.onsky_dir(make=False)
    except Exception:
        return ""


def _max_version() -> int:
    try:
        import shobs_profile as sp
        return int(sp.ONSKY_FORMAT_VERSION)
    except Exception:
        return 2


def _summary(doc: dict) -> dict | None:
    """One log's reduced form: {target (key), night, band, catalog_band, setup, raw_px, frames: [(exptime, airmass,
    fwhm_px, [(role, catalog_mag, peak_adu)])]}; None when it cannot be used."""
    if not isinstance(doc, dict) or doc.get("format") != LOG_FORMAT or doc.get("precalibrated"):
        return None
    ver = doc.get("format_version")
    if not isinstance(ver, int) or isinstance(ver, bool) or not 1 <= ver <= _max_version():
        return None                                   # a newer format: not read (Fable review 1.5.2 m8)
    mags = {}
    for s in doc.get("stars") or []:
        if isinstance(s, dict) and s.get("name") is not None:
            mags[str(s["name"])] = (str(s.get("role") or ""), _num(s.get("catalog_mag")))
    frames = []
    for f in doc.get("frames") or []:
        if not isinstance(f, dict) or f.get("precalibrated") or str(f.get("flag") or "").strip():
            continue
        t, x, fw = _num(f.get("exptime_s")), _num(f.get("airmass")), _num(f.get("fwhm_px"))
        if not t or t <= 0 or not x or x < 1.0 or not fw or fw <= 0:
            continue                                  # no airmass or star size: not judged (Fable m14, S1)
        stars = []
        for name, m in (f.get("stars") or {}).items():
            role, cat = mags.get(str(name), ("", None))
            pk = _num((m or {}).get("peak_adu")) if isinstance(m, dict) else None
            if cat is not None and pk is not None and pk > 0:
                stars.append((role, cat, pk))
        if stars:
            frames.append((t, x, fw, stars))
    if not frames:
        return None
    setup = doc.get("setup") or {}
    meas = doc.get("measurement") or {}
    return {"target": _key(doc.get("target")), "night": str(doc.get("night") or ""),
            "band": str(doc.get("band") or ""), "catalog_band": str(doc.get("catalog_band") or "V"),
            "gain": _num(setup.get("gain_setting")), "binning": _num(setup.get("camera_binning")),
            "focal": _num(setup.get("focal_header_mm")), "raw_px": _num(meas.get("raw_px_per_px")) or 1.0,
            "frames": frames}


def _night_date(night: str):
    try:
        return date.fromisoformat(str(night)[:10])
    except (TypeError, ValueError):
        return None


def _name_parts(name: str):
    """(night, target key) from a log's file name <night>__<target slug>__<run id>.json, or (None, None)."""
    parts = name[:-5].split("__") if name.lower().endswith(".json") else []
    if len(parts) < 3:
        return None, None
    return _night_date(parts[0]), _key("__".join(parts[1:-1]))


def _listing(folder: str) -> tuple:
    now = time.monotonic()
    if _LIST["folder"] == folder and now - _LIST["at"] < RESCAN_S:
        return _LIST["names"]
    out = []
    try:
        with os.scandir(folder) as it:
            for e in it:
                if e.name.lower().endswith(".json") and e.is_file():
                    try:
                        st = e.stat()
                    except OSError:
                        continue
                    out.append((e.name, st.st_mtime, st.st_size))
    except OSError:
        out = []
    names = tuple(sorted(out))
    if _LIST["folder"] != folder or names != _LIST["names"]:
        _LIST["gen"] += 1
        _RESULTS.clear()
        here = {n for n, _m, _s in names}
        for k in [k for k in _FILES if k[0] == folder and k[1] not in here]:
            del _FILES[k]                             # deleted logs are forgotten (Fable review R2-4)
    _LIST.update(folder=folder, at=now, names=names)
    return names


def _file_key(name) -> str:
    """A name as SHOBS-P writes it in a log's file name (shobs_profile.slug), as a key."""
    try:
        import shobs_profile as sp
        return _key(sp.slug(name))
    except Exception:
        return ""


def logs(names, today: date, folder: str | None = None) -> list[dict]:
    """The usable logs of the targets `names` (as name_variants gives them) from the last MAX_AGE_DAYS."""
    folder = folder if folder is not None else onsky_dir()
    if not folder or not os.path.isdir(folder):
        return []
    want = {_key(n) for n in names if _key(n)}
    want_file = {_file_key(n) for n in names} - {""}
    out = []
    with _LOCK:
        for name, mt, size in _listing(folder):
            night, tkey = _name_parts(name)
            if night is not None and ((want_file and tkey not in want_file) or (today - night).days > MAX_AGE_DAYS
                                      or night > today):
                continue                              # not ours, or too old: never opened
            hit = _FILES.get((folder, name))
            if not (hit and hit[0] == mt and hit[1] == size):
                try:
                    with open(os.path.join(folder, name), encoding="utf-8") as fh:
                        s = _summary(json.load(fh))
                except Exception:
                    s = None                          # a damaged or half-written log is left out, never an error
                _FILES[(folder, name)] = hit = (mt, size, s)
            if hit[2] and hit[2]["target"] in want:
                out.append(hit[2])
    return out


def _same_setup(s: dict, optics) -> bool:
    g, b, f = _num(getattr(optics, "gain", None)), _num(getattr(optics, "binning", None) or 1), \
        _num(getattr(optics, "focal_mm", None))
    if s["gain"] is not None and g is not None and abs(s["gain"] - g) > 1e-6:
        return False
    if s["binning"] is not None and b is not None and int(round(s["binning"])) != int(round(b)):
        return False
    if s["focal"] and f and abs(s["focal"] - f) / f > FOCAL_TOL:
        return False
    return True


def name_variants(names, kind: str) -> list[str]:
    """The names a target's logs may be under: its names, and for a planet its host's (HAT-P-32 b → HAT-P-32,
    TOI-3462.01 → TOI-3462)."""
    every = [str(n or "").strip() for n in names or []]
    if kind == "transit":
        every += [re.sub(r"(?:(?<=\d)|\s+)[b-i]$|\.\d\d$", "", n) for n in every]
    return [n for n in dict.fromkeys(every) if _key(n)]


def _quantile(values: list, q: float) -> float:
    v = sorted(values)
    if len(v) == 1:
        return v[0]
    pos = q * (len(v) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (pos - lo)


def learned_ratio(names, kind: str, band: str, inp, optics, inp_defocused=None, today: date | None = None,
                  folder: str | None = None) -> dict | None:
    """{ratio, nights, points, last_night, words} for a target known by `names` (its own name first), or None when no
    usable log is there. inp: the in-focus model inputs; inp_defocused: the defocused ones (None or the same FWHM:
    every frame is judged in focus). kind: the target's kind (only a transit's own target star counts)."""
    import instrument
    import snr as S
    variants = name_variants(names, kind)
    keys = [_key(n) for n in variants]
    if not keys or inp is None:
        return None
    today = today or date.today()
    cat_band = instrument.BAND_CATALOG.get(band, "V")
    with _LOCK:
        all_logs = logs(variants, today, folder)
        rkey = (tuple(keys), kind, band, repr(inp), repr(inp_defocused), _num(getattr(optics, "gain", None)),
                _num(getattr(optics, "binning", None)), _num(getattr(optics, "focal_mm", None)), today, folder,
                _LIST["gen"])
        if rkey in _RESULTS:
            return _RESULTS[rkey]
    lim = float(inp.linear_adu or 0) or None
    floor = MIN_SIGNAL_FRAC if float(inp.bias_adu or 0.0) > 0 else MIN_SIGNAL_FRAC_NO_BIAS
    base = S.replace(inp, peak_scale=1.0)
    defoc = S.replace(inp_defocused, peak_scale=1.0) if inp_defocused is not None else None
    scale = optics.pixel_scale() if hasattr(optics, "pixel_scale") else None
    split = None
    if defoc is not None and scale and defoc.fwhm > base.fwhm * 1.05:
        split = math.sqrt(base.fwhm * defoc.fwhm)    # arcsec: above it a frame was taken defocused
    per_night: dict = {}
    for s in all_logs:
        if s["band"] != band or s["catalog_band"] != cat_band or not _same_setup(s, optics):
            continue
        nd = _night_date(s["night"])                  # Fable review R2-1: the log's own night, whatever its file name
        if nd is None or (today - nd).days > MAX_AGE_DAYS or nd > today:
            continue
        for t, x, fw, stars in s["frames"]:
            model_inp = base
            if split is not None and fw * s["raw_px"] * scale > split:
                model_inp = defoc
            bg = S.peak_adu(model_inp, 40.0, t, x)                 # sky + dark + bias: a star of magnitude 40
            for role, cat, pk in stars:
                if role not in ("comp", "check") and not (role == "target" and kind == "transit"):
                    continue                                       # Fable M2: a campaign's own star too
                if lim and (pk > MAX_PEAK_FRAC * lim or pk - bg < floor * lim):
                    continue
                model = S.peak_adu(model_inp, cat, t, x) - bg
                if model <= 0:
                    continue
                per_night.setdefault(s["night"][:10], []).append((pk - bg) / model)
    nights = sorted((n for n, r in per_night.items() if len(r) >= MIN_POINTS), reverse=True)[:MAX_NIGHTS]
    out = None
    if nights:
        ratios = [r for n in nights for r in per_night[n]]
        ratio = _quantile(ratios, LEARN_QUANTILE)
        if RATIO_LIMITS[0] <= ratio <= RATIO_LIMITS[1]:
            last = nights[0]
            try:
                d = date.fromisoformat(last)
                last_words = f"{d.day} {d.strftime('%b %Y')}"
            except ValueError:
                last_words = last
            nn = len(nights)
            words = (f"predicted peaks scaled ×{ratio:.2f} to what your frames measured (SHOBS-P, {nn} "
                     f"night{'s' if nn != 1 else ''}, last {last_words}; {len(ratios)} star peaks, "
                     f"{round(LEARN_QUANTILE * 100)} % of them at or under this)")
            out = {"ratio": ratio, "nights": nn, "points": len(ratios), "last_night": last, "words": words}
    with _LOCK:
        if len(_RESULTS) >= RESULTS_MAX:
            _RESULTS.clear()
        _RESULTS[rkey] = out
    return out
