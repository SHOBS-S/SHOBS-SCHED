"""1.5.2 (GitHub #13): the peak learned from the peaks your own frames measured.

SCHED's peak model was calibrated once (1.4.1) on John's on-sky logs, as a whole. A field or setup that differs (S033,
7 Dec 2026: the model read 8.2k ADU at 300 s, the frames measured 13k at 180 s, about 2.7x low) stayed wrong. SHOBS-P
writes an on-sky log for every reduction (the SHOBS data folder's onsky/, one JSON file per run): per frame, the
exposure, the airmass and, for every measured star, its catalog magnitude and its brightest raw pixel (peak_adu). Where
logs exist for a target (under its own name, or the name of another target at the same position), the model's peak is
scaled by what those frames measured:

  - each star of a frame with a catalog magnitude in the band's catalog band (comps, check and, for a transit host,
    the target; never a variable's own target, whose brightness is not its catalog value), whose peak sits clear of
    the background (at least MIN_SIGNAL_FRAC of the linear limit above it) and under MAX_PEAK_FRAC of the linear limit
    (a saturated or non-linear peak would read low), gives a ratio:
        (measured peak - model background) / (model peak - model background),
    the model worked out as now set (zero point, seeing, defocus, the 1.4.1 peak calibration) at that frame's exposure
    and airmass, the Moon left out;
  - a night's ratio is the median of its stars' (MIN_POINTS or more), and the learned ratio is the median of the last
    MAX_NIGHTS nights (within MAX_AGE_DAYS);
  - only logs of the same band, and of the same camera gain, camera binning and focal length (3 %) when both sides
    say; never pre-calibrated frames (their pixels are not raw), nor frames SHOBS-P flagged.

The ratio multiplies the star's part of every predicted peak for that target (the target and its comps alike), so the
exposure it suggests is the one the frames say keeps the peak under the aim. No logs: the model as before. Reading is
files only (no network); the folder is read again only when a file in it changes."""
from __future__ import annotations

import json
import math
import os
import re
import statistics
from datetime import date

MAX_NIGHTS = 5
MAX_AGE_DAYS = 365
MIN_POINTS = 5
MIN_SIGNAL_FRAC = 0.05        # a star's peak at least this share of the linear limit above the background
MAX_PEAK_FRAC = 0.9           # … and under this share of the linear limit (non-linear / saturated peaks read low)
RATIO_LIMITS = (0.1, 10.0)    # a learned ratio outside these is not believed (a wrong star, a wrong log)
FOCAL_TOL = 0.03

_INDEX: dict = {"sig": None, "logs": []}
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


def _summary(doc: dict) -> dict | None:
    """One log's reduced form: {target (key), night, band, catalog_band, setup, frames: [(exptime, airmass,
    [(role, catalog_mag, peak_adu)])]}; None when it cannot be used."""
    if not isinstance(doc, dict) or doc.get("format") != "shobs-onsky-log" or doc.get("precalibrated"):
        return None
    mags = {}
    for s in doc.get("stars") or []:
        if isinstance(s, dict) and s.get("name") is not None:
            mags[str(s["name"])] = (str(s.get("role") or ""), _num(s.get("catalog_mag")))
    frames = []
    for f in doc.get("frames") or []:
        if not isinstance(f, dict) or f.get("precalibrated") or str(f.get("flag") or "").strip():
            continue
        t, x = _num(f.get("exptime_s")), _num(f.get("airmass"))
        if not t or t <= 0:
            continue
        stars = []
        for name, m in (f.get("stars") or {}).items():
            role, cat = mags.get(str(name), ("", None))
            pk = _num((m or {}).get("peak_adu")) if isinstance(m, dict) else None
            if cat is not None and pk is not None and pk > 0:
                stars.append((role, cat, pk))
        if stars:
            frames.append((t, x if x and x >= 1.0 else 1.0, stars))
    if not frames:
        return None
    setup = doc.get("setup") or {}
    return {"target": _key(doc.get("target")), "night": str(doc.get("night") or ""),
            "band": str(doc.get("band") or ""), "catalog_band": str(doc.get("catalog_band") or "V"),
            "gain": _num(setup.get("gain_setting")), "binning": _num(setup.get("camera_binning")),
            "focal": _num(setup.get("focal_header_mm")), "frames": frames}


def _signature(folder: str):
    try:
        names = sorted(n for n in os.listdir(folder) if n.lower().endswith(".json"))
    except OSError:
        return ()
    sig = []
    for n in names:
        try:
            st = os.stat(os.path.join(folder, n))
            sig.append((n, st.st_mtime, st.st_size))
        except OSError:
            continue
    return tuple(sig)


def logs(folder: str | None = None) -> list[dict]:
    """Every usable on-sky log's summary (read again only when the folder's files change)."""
    folder = folder if folder is not None else onsky_dir()
    if not folder or not os.path.isdir(folder):
        return []
    sig = (folder, _signature(folder))
    if _INDEX["sig"] == sig:
        return _INDEX["logs"]
    out = []
    for n, _m, _s in sig[1]:
        try:
            with open(os.path.join(folder, n), encoding="utf-8") as fh:
                s = _summary(json.load(fh))
        except Exception:
            continue                       # a damaged or half-written log is left out, never an error
        if s:
            out.append(s)
    _INDEX.update(sig=sig, logs=out)
    _RESULTS.clear()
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


def _night_date(night: str):
    try:
        return date.fromisoformat(night[:10])
    except (TypeError, ValueError):
        return None


def learned_ratio(names, kind: str, band: str, inp, optics, today: date | None = None,
                  folder: str | None = None) -> dict | None:
    """{ratio, nights, points, last_night, words} for a target known by `names` (its own name first), or None when
    no usable log is there. kind: the target's kind ("variable" leaves its own target star out)."""
    import instrument
    import snr as S
    every = list(names or [])
    if kind == "transit":
        # SHOBS-P logs a transit under its host's name (HAT-P-32 for HAT-P-32 b): the planet letter dropped too
        every += [re.sub(r"(?:(?<=\d)|\s+)[b-i]$", "", str(n).strip()) for n in every]
    keys = [k for k in dict.fromkeys(_key(n) for n in every) if k]
    if not keys or inp is None:
        return None
    all_logs = logs(folder)
    cat_band = instrument.BAND_CATALOG.get(band, "V")
    today = today or date.today()
    rkey = (tuple(keys), kind, band, repr(inp), _num(getattr(optics, "gain", None)),
            _num(getattr(optics, "binning", None)), _num(getattr(optics, "focal_mm", None)), today, id(all_logs),
            folder)
    if rkey in _RESULTS:
        return _RESULTS[rkey]
    lim = float(inp.linear_adu or 0) or None
    base = S.replace(inp, peak_scale=1.0) if hasattr(inp, "peak_scale") else inp
    per_night: dict = {}
    for s in all_logs:
        if s["target"] not in keys or s["band"] != band or s["catalog_band"] != cat_band or not _same_setup(s, optics):
            continue
        nd = _night_date(s["night"])
        if nd is None or (today - nd).days > MAX_AGE_DAYS or nd > today:
            continue
        for t, x, stars in s["frames"]:
            bg = S.peak_adu(base, 40.0, t, x)                      # sky + dark + bias: a star of magnitude 40
            for role, cat, pk in stars:
                if role == "target" and kind == "variable":
                    continue
                if role not in ("target", "comp", "check"):
                    continue
                if lim and (pk > MAX_PEAK_FRAC * lim or pk - bg < MIN_SIGNAL_FRAC * lim):
                    continue
                model = S.peak_adu(base, cat, t, x) - bg
                if model <= 0:
                    continue
                per_night.setdefault(s["night"][:10], []).append((pk - bg) / model)
    nights = sorted((n for n, r in per_night.items() if len(r) >= MIN_POINTS), reverse=True)[:MAX_NIGHTS]
    if not nights:
        _RESULTS[rkey] = None
        return None
    ratio = statistics.median(statistics.median(per_night[n]) for n in nights)
    if not (RATIO_LIMITS[0] <= ratio <= RATIO_LIMITS[1]):
        _RESULTS[rkey] = None
        return None
    pts = sum(len(per_night[n]) for n in nights)
    last = nights[0]
    try:
        d = date.fromisoformat(last)
        last_words = f"{d.day} {d.strftime('%b %Y')}"
    except ValueError:
        last_words = last
    nn = len(nights)
    words = (f"predicted peaks scaled ×{ratio:.2f} to what your frames measured (SHOBS-P, {nn} "
             f"night{'s' if nn != 1 else ''}, last {last_words}; {pts} star peaks)")
    out = {"ratio": ratio, "nights": nn, "points": pts, "last_night": last, "words": words}
    _RESULTS[rkey] = out
    return out
