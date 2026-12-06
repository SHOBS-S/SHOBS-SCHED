"""What really happened on a block (1.5.0, GitHub #8): the actual start, end, exposure and frame count, read from the
headers of the night's light frames. Only reads: a frame is never moved, removed or changed.

A frame belongs to the block's target when its OBJECT names the target (any of its names, matched as SHOBS-DATA
does: "HD 219134 b" = "HD219134"), or else when it points within MATCH_ARCMIN of the target (the mount's RA/DEC or
OBJCTRA/OBJCTDEC). Other frames in the folder (another target of the same night) are counted as skipped.

start = the first frame's DATE-OBS, end = the last frame's DATE-OBS + its EXPTIME, exposure = the most common EXPTIME,
frames = how many matched. Times are JD (UTC), the same as a block's.

Where the folder comes from: SHOBS-DATA's library when it is installed (shobs_data_link.night_lights: the target's
night folder), else the last folder used (settings key "last_lights"). The user can always Browse."""
from __future__ import annotations

import math
import os
import re
from collections import Counter
from datetime import datetime, timedelta, timezone

import fits_header
import shobs_data_link as link
import sky

MATCH_ARCMIN = 10.0
FITS_EXT = (".fit", ".fits", ".fts")
MAX_FILES = 20000             # a folder bigger than this is not one night of one camera: read the first ones only


class ActualsError(Exception):
    """A plain sentence: why nothing could be read."""


def names_of(block, target=None) -> list[str]:
    """Every name the block's target goes by: the block's, the target's and its VSX name."""
    out = [getattr(block, "name", "") or ""]
    if target is not None:
        out.append(target.name or "")
        info = getattr(target, "vsx_info", None)
        if isinstance(info, dict) and info.get("name"):
            out.append(str(info["name"]))
    return [n for n in dict.fromkeys(n.strip() for n in out) if n]


def lights_for(block, night_iso: str, target=None, last: str = "") -> tuple[str, str]:
    """(folder, where) to pre-fill the mark window with: ("…\\4Dec26\\Lights", "library") from SHOBS-DATA's library,
    else (last, "last") when that folder is still there, else ("", "")."""
    got = link.night_lights(names_of(block, target), night_iso)
    if got:
        return got, "library"
    try:
        if last and os.path.isdir(last):
            return last, "last"
    except (OSError, ValueError):
        pass
    return "", ""


def _parse_date_obs(v, time_obs=None) -> float | None:
    """DATE-OBS (UTC) → JD. ISO with the time (2026-12-04T01:14:22.123, a trailing Z or a +00:00 / -05:00 offset
    allowed, seconds up to 60.999 for a leap second), or a date alone with the time in TIME-OBS (or UT)."""
    if not isinstance(v, str):
        return None
    s = v.strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s) and isinstance(time_obs, str) and time_obs.strip():
        s = s + "T" + time_obs.strip()
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})[T ](\d{1,2}):(\d{2}):(\d{2}(?:\.\d*)?)\s*(Z|[+-]\d{2}:?\d{2})?$", s)
    if not m:
        return None
    try:
        dt = datetime(int(m[1]), int(m[2]), int(m[3]), int(m[4]), int(m[5]), tzinfo=timezone.utc)
        dt += timedelta(seconds=float(m[6]))
        off = m[7]
        if off and off != "Z":
            sign = -1 if off[0] == "-" else 1
            digits = off[1:].replace(":", "")
            dt -= sign * timedelta(hours=int(digits[:2]), minutes=int(digits[2:]))
    except (ValueError, OverflowError):
        return None
    return sky.jd_from_datetime(dt)


def _sexagesimal(v, hours: bool) -> float | None:
    """'03 45 12.3' / '+50:52:55' / a number → degrees."""
    if isinstance(v, bool) or v is None:
        return None
    if isinstance(v, (int, float)):
        x = float(v)
        return x if math.isfinite(x) else None
    parts = re.split(r"[\s:hdms°'\"]+", str(v).strip())
    parts = [p for p in parts if p]
    if not parts:
        return None
    try:
        sign = -1.0 if parts[0].startswith("-") else 1.0
        nums = [abs(float(parts[0]))] + [float(p) for p in parts[1:3]]
    except ValueError:
        return None
    x = nums[0] + (nums[1] / 60 if len(nums) > 1 else 0) + (nums[2] / 3600 if len(nums) > 2 else 0)
    x *= sign
    if hours and len(nums) == 1 and abs(x) > 24.0:
        return x                               # one plain number over 24 is degrees written as text, not hours
    return x * 15.0 if hours else x


def _pointing(hdr: dict):
    """(ra, dec) in degrees from a header, or (None, None). RA/DEC first (a number is degrees, as ASIAIR and NINA
    write it; a text value such as '23 13 16.9' is sexagesimal hours), then OBJCTRA/OBJCTDEC (hours for RA)."""
    for rk, dk in (("RA", "DEC"), ("OBJCTRA", "OBJCTDEC")):
        rv, dv = hdr.get(rk), hdr.get(dk)
        if rv is None or dv is None or isinstance(rv, bool) or isinstance(dv, bool):
            continue
        ra = _sexagesimal(rv, hours=isinstance(rv, str))
        dec = _sexagesimal(dv, False)
        if ra is not None and dec is not None and -90.0 <= dec <= 90.0:
            return ra % 360.0, dec
    return None, None


def _files(folder: str) -> list[str]:
    try:
        names = sorted(os.listdir(folder))
    except OSError as exc:
        raise ActualsError(f"the folder could not be read ({exc.strerror or exc})") from None
    return [os.path.join(folder, n) for n in names
            if n.lower().endswith(FITS_EXT) and not n.startswith(".") and not n.lower().startswith("master")
            and os.path.isfile(os.path.join(folder, n))]


def read_actuals(folder: str, names, ra: float | None = None, dec: float | None = None, progress=None,
                 cancel=None, night=None) -> dict:
    """Read the light frames in `folder` (not its subfolders) and work out the block's actuals. Returns
    {"start","end","exposure_s","frames","skipped","other_nights","unreadable","undated","capped","stopped","folder"};
    frames == 0 means none of them was the target's. night = (jd_from, jd_to): only frames starting inside it count
    (the block's night, noon to noon on the site's clock); the target's frames of other nights are counted apart. ActualsError (a plain reason) when the folder can't be read or holds no
    FITS frames. progress(i, n) is called as it goes; cancel (a threading.Event) stops early."""
    folder = str(folder or "").strip()
    if not folder:
        raise ActualsError("no folder chosen")
    if not os.path.isdir(folder):
        raise ActualsError("the folder is not there")
    files = _files(folder)
    if not files:
        raise ActualsError("there are no FITS frames in it")
    capped = len(files) > MAX_FILES
    files = files[:MAX_FILES]
    keys = {link.norm_name(n) for n in (names or []) if link.norm_name(n)}
    rows, skipped, unreadable, undated, stopped, other_nights = [], 0, 0, 0, False, 0
    for i, p in enumerate(files):
        if cancel is not None and cancel.is_set():
            stopped = True
            break
        if progress is not None and (i % 25 == 0 or i == len(files) - 1):
            progress(i + 1, len(files))
        try:
            hdr = fits_header.read_header(p)
        except fits_header.FitsError:
            unreadable += 1
            continue
        typ = str(hdr.get("IMAGETYP") or hdr.get("FRAME") or "").strip().lower()
        if typ and (any(w in typ for w in ("flat", "dark", "bias", "zero"))
                    or not any(w in typ for w in ("light", "object", "science"))):
            skipped += 1                       # a dark, flat (twilight flat too) or bias in with the lights
            continue
        obj = link.norm_name(hdr.get("OBJECT") or "")
        ours = bool(obj) and obj in keys
        if not ours and ra is not None and dec is not None:
            fra, fdec = _pointing(hdr)
            if fra is not None:
                ours = float(sky.sep_deg(ra, dec, fra, fdec)) * 60.0 <= MATCH_ARCMIN
        if not ours:
            skipped += 1
            continue
        t0 = _parse_date_obs(hdr.get("DATE-OBS"), hdr.get("TIME-OBS") or hdr.get("UT"))
        if t0 is None:
            undated += 1
            continue
        if night is not None and not (night[0] <= t0 < night[1]):
            other_nights += 1
            continue
        exp = fits_header._num(hdr.get("EXPTIME"))
        if exp is None:
            exp = fits_header._num(hdr.get("EXPOSURE"))
        rows.append((t0, exp))
    out = {"folder": folder, "frames": len(rows), "skipped": skipped, "other_nights": other_nights,
           "unreadable": unreadable,
           "undated": undated, "capped": capped, "stopped": stopped,
           "start": None, "end": None, "exposure_s": None}
    if rows:
        rows.sort(key=lambda r: r[0])          # by time only (an EXPTIME of None never compares)
        exps = [e for _t, e in rows if e is not None and e > 0]
        exp = Counter(round(e, 3) for e in exps).most_common(1)[0][0] if exps else None
        last_t, last_e = rows[-1]
        out.update(start=rows[0][0], end=last_t + (last_e or exp or 0.0) / 86400.0, exposure_s=exp)
    return out


def words(res: dict, name: str) -> str:
    """The plain line under the folder row (no ⚠: a routine answer, House Style 27 Oct)."""
    n = res.get("frames", 0)
    bits = []
    if res.get("skipped"):
        bits.append(f"{res['skipped']} other frame{'s' if res['skipped'] != 1 else ''} skipped")
    if res.get("other_nights"):
        k = res["other_nights"]
        bits.append(f"{k} frame{'s' if k != 1 else ''} of other nights skipped")
    if res.get("unreadable"):
        bits.append(f"{res['unreadable']} could not be read")
    if res.get("undated"):
        bits.append(f"{res['undated']} with no DATE-OBS")
    if res.get("capped"):
        bits.append(f"only the first {MAX_FILES} files read")
    if res.get("stopped"):
        bits.append("stopped before the end")
    tail = f" ({'; '.join(bits)})" if bits else ""
    if not n:
        return f"No frames of {name} found in this folder{tail}. Pick another folder, or type the values."
    return f"✔ {n} frame{'s' if n != 1 else ''} of {name} read{tail}."
