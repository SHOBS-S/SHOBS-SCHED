"""SHOBS-SCHED planner: builds each night's blocks (Requirements doc, decisions of 20 Oct).

One night (build_night), in this order:
  1. Locked / set-by-user blocks (and blocks already marked Done/Partial/Clouded), exactly as they are; ⚠ when
     one is no longer possible (target below the limits, outside the darkness, inside a blackout, overlapping).
  2. Fixed-time targets: transits (ingress − baseline … egress + baseline; the transit itself inside the planning
     darkness and above every limit; the baselines may run into nautical twilight and may be shortened to fit, down
     to `baseline_trim_min` a side) and timed variable events (event ± event_halfwidth).
     Collisions: first trim baselines toward `baseline_trim_min`; if both then fit, keep both (⚠ "baseline
     trimmed"); otherwise the winner is the `prefer`red target, then higher priority, then the rarer next chance
     (next feasible full event within 60 nights), then the better S/N (depth / noise by V).
  3. Flexible targets (campaigns incl. Discovery fields, any-time variables) by priority (a campaign behind its
     weekly goal moves up one level), each at most once, in free time near its ideal spot (below), never inside
     its blackouts, inside its own rules (min_alt, min_moon_sep, window) and the site limits (Setup's default
     Moon distance, by phase, for a target without its own min_moon_sep; fixed-time targets too). A campaign behind
     its weekly goal that finds no room may shrink other flexible blocks toward their minimum ("shorten for goals
     only"); nothing else does.
  4. Flip rule (GEM): never START a block within an hour after its target's meridian; the start goes to
     `flip_lead_min` before the meridian ("Start before the meridian and let it flip (~HH:MM). Pre-flip frames carry
     no weight in the night mean."; a transit's: "Start before the meridian and let it flip (~HH:MM). Pre-flip frames are kept; SHOBS-P fits the
     flip step."; 1.4.0),
     and a flip costs `flip_settle_min` of usable time. A block ending inside the mount's
     `site.past_meridian_min` tracking margin needs no flip ("stop by HH:MM at the latest"). Alt-az mounts never
     flip (⚠ zenith keyhole above 85°). Southern sites: the same hour-angle logic.
  5. Overheads: `overhead_slew_min` between blocks, `overhead_focus_min` at the start of the night (flexible blocks
     start no earlier than dusk + focus) and again after a defocused block ("defocus" in the target's notes).
  6. Weather: flexible blocks end at the dew onset (`dew_sensitive_end`) when a useful block fits before it, else
     they are planned with the ⚠ (1.6.0: dew never drops a target); ⚠ on fixed blocks crossing it; with
     `dew_sensitive_end` off (heaters on) dew is a plain note. A note when ≥ 70 % cloud covers most of a block
     (cloudy hours are not removed in v1).
  0. (1.6.0) A target removed from the night, or whose "nights" rule leaves the night out, is not planned. A target
     chosen with "Plan this instead" is placed right after step 1 when the usual order leaves it without a block.
     A late flip (site.flip_delay_min) comes that long after the meridian; starts still follow the meridian.
  7. Didn't fit (with the reason and the next chance), free gaps, flats and darks lines.

Where a flexible block goes. Candidates are every whole-minute start in the free time (length min(block_min, room)).
The cost of a candidate is its distance (minutes) from the IDEAL start, plus LOST_MIN_WEIGHT per usable minute
it loses against the longest candidate (shorter room, or a flip's settle time), plus AIRMASS_WEIGHT per unit of
worse mean airmass; the cheapest wins. The ideal start on a GEM is `flip_lead_min` before the meridian: the flip
happens at the start while you are there, then the whole run is on one pier side with the best part of the night
for that target (this is also how John's hand plans place blocks). On an alt-az mount the block is centred on the
meridian. A target whose meridian is before dusk thus starts as early as it can, one whose meridian is after dawn
runs as late as it can. Second GEM ideal (1.2.0, John 29 Oct): when a full-length block fits in the dark wholly
BEFORE the meridian (ending inside `site.past_meridian_min`), that is the ideal instead: no flip, no settle, no
dropped frames. A placement with the flip in the MIDDLE of the run costs MIDFLIP_COST_MIN extra (a pier-side step
in a campaign series); settle time only matters for a flip at the start. No flip if it can, but never at another
target's cost (John 31 Oct): build_night retries a no-flip block at flip-at-start when that fits more targets.

Times: JD (UTC) inside; the site's zone (site.tz) for every clock time in a note, never the computer's."""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timedelta, timezone

import numpy as np

import events
import sky
from models import PRIORITY_RANK, Block, NightPlan, Schedule, Target
from settings import DEFAULT_OPTIONS, default_moon_sep

MIN = 1.0 / 1440.0
SIDEREAL_DAY = 0.99726957
STANDARD_EXPOSURES = (0.75, 1, 2, 5, 10, 20, 30, 40, 60, 90, 120, 180, 300)
FLIP_AFTER_MIN = 60.0          # a block must not START within this long after its target's meridian (GEM)
FLIP_BEFORE_MIN = 5.0          # ... nor this close before it (no time to settle before the flip)
SEARCH_NIGHTS = 60             # how far ahead "next chance" looks
AIRMASS_WEIGHT = 300.0         # flexible placement: minutes of distance from the ideal start per unit mean airmass
LOST_MIN_WEIGHT = 1.5          # flexible placement: minutes of distance from the ideal start per usable minute lost
MIDFLIP_COST_MIN = 240.0       # flexible placement: a meridian flip in the MIDDLE of the run (a pier-side step in a
                               # campaign series) costs like starting 4 h from the ideal (fix list 24, John 29 Oct)
NUDGE_MAX_MIN = 20.0           # an earlier flexible block may end up to this much early so the next one can start
                               # before its meridian (instead of an hour after it)
EPS = 0.2 * MIN

# Cold-start exposure model (estimate_exposure). Calibrated so John's anchor (V 11.4, 60 s, 14" f/8,
# ASI2600MC gain 100 = 0.243 e/ADU, 3" seeing, airmass 1.2) predicts a raw green peak of ~15k ADU (data: 10–17k).
V0_PHOTONS = 8.8e5             # photons s⁻¹ cm⁻² from a V = 0 star across the V band (~1000 ph/s/cm²/Å × 880 Å)
OBSTRUCTION_AREA = 0.30        # fraction of the aperture area lost to the central obstruction (and spider)
OPTICS_THROUGHPUT = 0.80       # mirrors, corrector, window
MONO_BAND_FACTOR = 2.5         # an unfiltered mono camera collects about this much more than a Bayer green pixel
CLOUDY_PCT = 70.0


# ---- small helpers ---------------------------------------------------------------------------------------------

def _opts(options: dict | None) -> dict:
    o = dict(DEFAULT_OPTIONS)
    o.update(options or {})
    return o


def fmt_exposure(s: float | None) -> str:
    if s is None:
        return "—"
    return f"{float(s):g} s"


def _k(adu: float) -> str:
    """32000 → '32k'."""
    return f"{adu / 1000:.0f}k"


def no_dark_note(lowest, sun_alt) -> str:
    """The night-wide ✖ line for a night with no planning darkness (the planner and the app share it; fix list 19)."""
    def deg(x):
        return f"{x:.1f}°".replace("-", "−")

    why = (f"no dark time tonight: the Sun gets no lower than {deg(lowest)} (planning darkness {deg(sun_alt)})"
           if lowest is not None else f"no dark time tonight (planning darkness {deg(sun_alt)})")
    if sun_alt < sky.NAUTICAL and lowest is not None and lowest < sky.NAUTICAL:
        why += "; nautical darkness (Sun below −12°) is possible if you allow it in Setup"
    elif lowest is not None and lowest >= sky.NAUTICAL:
        why += "; the sky never gets darker than nautical twilight tonight"
    return "✖ " + why[0].upper() + why[1:]


def _fmt_day(d: date, site=None) -> str:
    """The app's day style everywhere ("Wed 04 Nov"; fix list 16), in Setup's Dates choice (Fable SCHED-8)."""
    return sky.day_text(d, site)


def _is_fixed(t: Target) -> bool:
    if t.kind == "transit":
        return True
    if t.kind == "variable":
        el = t.elements_obj()
        return bool(el and not el.any_time and el.period and el.epoch)
    return False


COUNT_SPARE_MIN = 5.0          # added to a block sized for a frame count, so a slow download does not cost the last
                               # frames (it also covers a flip's flip_settle_min)
COUNT_MAX_MIN = 900.0


def frame_count(t: Target | None) -> int | None:
    """The target's own frame count (1.7.0), or None: the clock ends its runs. A transit or a timed event is always
    ended by the clock: its hours are set by the sky."""
    try:
        n = int(t.frame_count or 0) if t is not None else 0
    except (TypeError, ValueError):
        return None
    return n if n > 0 and not _is_fixed(t) else None


def count_minutes(t: Target | None, optics=None) -> float | None:
    """Minutes a block needs for the target's frame count, COUNT_SPARE_MIN included; None without a count, or when
    the seconds per frame are not known beforehand (neither My exposure nor Seconds between frames)."""
    n = frame_count(t)
    if n is None:
        return None
    own = float(t.exposure_s) if t.exposure_s and t.exposure_mode in ("own", "") else 0.0
    if not own and not t.cycle_s:
        return None
    per, _how = frame_cycle_s(t, own, optics)
    return min(COUNT_MAX_MIN, math.ceil(n * per / 60.0 - 1e-9) + COUNT_SPARE_MIN)


def sized_for_count(t: Target, optics=None) -> Target:
    """The target with its block length set by its frame count (itself when it has none)."""
    m = count_minutes(t, optics)
    return t if m is None else replace(t, block_min=m, min_block_min=min(float(t.min_block_min or 45.0), m))


# a clause that says only "no defocus" ("please do not defocus"). Anything more in the clause ("saturates without defocus",
# "do not defocus less than 100 steps") keeps the target a defocus one: a bright star shot in focus is the worse mistake
_NO_DEFOCUS = re.compile(r"[ \t]*(?:please[ \t]+)?(?:(?:do|must|should)[ \t]+)?(?:no|not|never|without|don['’]?t)[ \t]+"
                         r"(?:any[ \t]+)?defocus(?:ed|ing)?[ \t]*")


def _defocused(t: Target | None) -> bool:
    """The word "defocus" in the notes asks for it; a clause of its own saying "no defocus" or "do not defocus" does not."""
    return bool(t and any("defocus" in c and not _NO_DEFOCUS.fullmatch(c)
                          for c in re.split(r"[.;,:!?()\n\r]", (t.notes or "").lower())))


def _short_planet(name: str) -> str:
    """'HD 219134 c' → 'planet c' (plan-doc style); other names unchanged."""
    parts = (name or "").split()
    if len(parts) >= 2 and len(parts[-1]) == 1 and parts[-1].isalpha():
        return f"planet {parts[-1]}"
    return name or "planet"


def _period_text(p_days: float) -> str:
    return f"P ≈ {p_days * 24:.2f} h" if p_days < 2.0 else f"P ≈ {p_days:.2f} d"


def _noise_proxy(v: float | None) -> float:
    """Relative noise per point by V (scintillation/systematics floor + photon noise): a documented proxy only."""
    v = 12.0 if v is None else float(v)
    return math.sqrt(0.5 ** 2 + 10 ** (0.4 * (v - 12.0)))


def _depth_of(t: Target) -> float:
    if t.kind == "transit":
        pl = t.planet_obj()
        return float(pl.depth or 0.005) if pl else 0.005
    el = t.elements_obj()
    if el and el.mag_max is not None and el.mag_min is not None:
        return 1.0 - 10.0 ** (-0.4 * abs(el.mag_min - el.mag_max))     # the range as a flux fraction
    return 0.05


def _snr(t: Target) -> float:
    return _depth_of(t) / _noise_proxy(t.vmag)


def _airmass(alt):
    a = np.asarray(alt, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        x = 1.0 / np.sin(np.radians(np.maximum(a, 1.0)))
    return x


def _runs(mask: np.ndarray) -> list[tuple[int, int]]:
    """[(i0, i1), ...] half-open index runs where mask is True."""
    m = np.concatenate([[False], np.asarray(mask, dtype=bool), [False]])
    d = np.diff(m.astype(np.int8))
    starts = np.flatnonzero(d == 1)
    ends = np.flatnonzero(d == -1)
    return list(zip(starts.tolist(), ends.tolist()))


# ---- exposure ----------------------------------------------------------------------------------------------------

def _e_per_adu(optics) -> tuple[float, bool]:
    if optics.e_per_adu:
        return float(optics.e_per_adu), True
    if optics.full_well_e:
        return float(optics.full_well_e) / 65535.0, False
    return 1.0, False


def _defocus_factor(o: dict) -> float:
    try:
        f = float(o.get("defocus_fwhm_factor") or 1.5)
    except (TypeError, ValueError):
        f = 1.5
    return f if f >= 1.0 else 1.0


def predict_peak_adu(vmag, exposure_s, optics, options=None, airmass: float = 1.2,
                     moon_penalty: float = 0.0, defocused: bool = False) -> float | None:
    """Predicted raw peak (ADU) of a star's brightest pixel (Bayer green for a color camera), sky included.
    Gaussian PSF of FWHM options['fwhm_arcsec'] integrated over the central pixel. defocused: the FWHM is widened by
    options['defocus_fwhm_factor'] (default 1.5×, which matched a +125-step defocus on HD 219134: ~19k ADU at 0.75 s) — a Gaussian of the wider FWHM stands in for the donut, so it is a
    rough estimate. None when V or the optics are missing."""
    if vmag is None or not optics or not optics.aperture_mm:
        return None
    scale = optics.pixel_scale()
    if not scale:
        return None
    o = _opts(options)
    fwhm = float(o.get("fwhm_arcsec") or 3.0)
    if defocused:
        fwhm *= _defocus_factor(o)
    d_cm = float(optics.aperture_mm) / 10.0
    area = math.pi * (d_cm / 2.0) ** 2 * (1.0 - OBSTRUCTION_AREA)
    band = 1.0 if optics.color_camera else MONO_BAND_FACTOR
    trans = OPTICS_THROUGHPUT * 10 ** (-0.4 * sky.EXTINCTION_K * max(1.0, float(airmass or 1.2)))
    rate0 = V0_PHOTONS * area * trans * float(optics.qe or 0.8) * band          # e⁻/s for V = 0
    star_e = rate0 * 10 ** (-0.4 * float(vmag)) * float(exposure_s)
    sigma_px = fwhm / 2.3548 / scale
    frac = math.erf(0.5 / (math.sqrt(2.0) * sigma_px)) ** 2
    sky_v = float(o.get("dark_sky_v", sky.DARK_SKY_V)) - max(0.0, float(moon_penalty or 0.0))
    sky_e = rate0 * 10 ** (-0.4 * sky_v) * scale ** 2 * float(exposure_s)
    epa, _ = _e_per_adu(optics)
    return (star_e * frac + sky_e) / epa


def estimate_exposure(target: Target, optics, options: dict | None = None, airmass: float = 1.2,
                      moon_penalty: float = 0.0) -> dict:
    """{exposure_s, peak_adu, is_estimate, note}. With target.exposure_s set by the user, that exposure is kept
    and its peak predicted (⚠ when over the linear limit). Otherwise the longest standard exposure whose predicted
    peak stays under target_peak_frac × linear limit — always labelled an estimate."""
    o = _opts(options)
    limit = float(optics.linear_limit_adu or 32000.0) if optics else 32000.0
    aim = float(o.get("target_peak_frac") or 0.8) * limit
    fwhm = float(o.get("fwhm_arcsec") or 3.0)
    dfc = _defocused(target)
    fac = _defocus_factor(o)
    dword = f"defocused (stars ~{fac:g}× wider)" if dfc else ""

    def peak(e):
        return predict_peak_adu(target.vmag, e, optics, o, airmass, moon_penalty, defocused=dfc)

    if target.exposure_s:
        e = float(target.exposure_s)
        p = peak(e)
        if p is None:
            return {"exposure_s": e, "peak_adu": None, "is_estimate": False,
                    "note": "Your exposure; defocused" if dfc else "Your exposure"}
        # The cold-start model is rough (seeing, focus, transparency): only flag a clear excess.
        if p >= 2.0 * limit:
            note = (f"✖ estimate{' ' + dword if dfc else ''}: peak ~{_k(p)}, over twice your {_k(limit)} limit — "
                    f"shorten {fmt_exposure(e)}" + (" or defocus more" if dfc else " or defocus"))
        elif p > 1.5 * limit:
            note = (f"⚠ estimate{' ' + dword if dfc else ''}: peak ~{_k(p)}, near your {_k(limit)} limit — "
                    f"check a frame")
        elif dfc:
            note = f"Your exposure; {dword}: predicted peak ~{p:,.0f} ADU (estimate)"
        else:
            note = f"Your exposure; predicted peak ~{p:,.0f} ADU"
        return {"exposure_s": e, "peak_adu": p, "is_estimate": False, "note": note}
    if target.vmag is None:
        return {"exposure_s": 60.0, "peak_adu": None, "is_estimate": True,
                "note": "estimate: 60 s placeholder (no V magnitude); set your own exposure"}
    if peak(60.0) is None:
        return {"exposure_s": 60.0, "peak_adu": None, "is_estimate": True,
                "note": "estimate: 60 s placeholder (telescope and camera not set up)"}
    best = None
    for e in STANDARD_EXPOSURES:
        if peak(e) <= aim:
            best = e
    if best is None:
        best = STANDARD_EXPOSURES[0]
        p = peak(best)
        if dfc:
            note = (f"⚠ estimate: even {fmt_exposure(best)} may saturate {dword} (predicted peak ~{p:,.0f} ADU, "
                    f"limit {limit:,.0f}); defocus more")
        else:
            note = (f"⚠ estimate: even {fmt_exposure(best)} may saturate (predicted peak ~{p:,.0f} ADU, limit "
                    f"{limit:,.0f}); defocus")
    else:
        p = peak(best)
        if dfc:
            note = (f"estimate from V {float(target.vmag):.1f}, {dword}, {fwhm:g}\" seeing: peak ~{p:,.0f} ADU")
        else:
            note = f"estimate from V {float(target.vmag):.1f} and {fwhm:g}\" seeing: peak ~{p:,.0f} ADU"
    return {"exposure_s": float(best), "peak_adu": p, "is_estimate": True, "note": note}


# ---- frame cadence -----------------------------------------------------------------------------------------------

OLD_DEFAULT_OVERHEAD_S = 3.0   # Target.cadence_overhead_s default in old files (not a choice the user made)


def frame_cycle_s(target: Target, exposure_s, optics=None) -> tuple[float, str]:
    """(seconds per frame, how it was found). The target's own "seconds between frames" (total cycle) wins; else
    exposure + overhead, the overhead being a target's own old cadence_overhead_s when it differs from the old 3 s
    default, else Setup's per-frame overhead, else 3 s.
    TODO (later version): learn the cycle from the DATE-OBS spacing of the user's own FITS frames."""
    e = float(exposure_s or 0.0)
    if target is not None and target.cycle_s:
        return max(float(target.cycle_s), e), "cycle"
    own = getattr(target, "cadence_overhead_s", None) if target is not None else None
    if own is not None and abs(float(own) - OLD_DEFAULT_OVERHEAD_S) > 1e-9:
        return e + max(0.0, float(own)), "target"
    site = getattr(optics, "frame_overhead_s", None) if optics is not None else None
    if site is not None:
        return e + max(0.0, float(site)), "setup"
    return e + (float(own) if own is not None else OLD_DEFAULT_OVERHEAD_S), "default"


# ---- exposure by S/N (1.4.0, GitHub issue #4) --------------------------------------------------------------------
#
# Three ways to choose a target's exposure (the Edit dialog's radio buttons, Target.exposure_mode):
#   "precision"  Best precision (default for transits once the zero point is measured by SHOBS-FLUX or typed in
#                Setup; until then Longest safe — John, 8 Nov 2026): snr.best_exposure over STANDARD_EXPOSURES with the noise
#                model's own peak (a FLUX profile's zero point, seeing and linear limit when there is one).
#   "safe"       Longest safe (default for the others, and for transits on rough numbers): the longest standard
#                exposure whose predicted peak stays under the aim. With a SHOBS-FLUX profile or typed values in
#                use the peak is the noise model's (the same one "Saturates" uses); on the bare cold start the choice
#                is estimate_exposure above, exactly as in 1.3.0 (guarded against Saturates), with the noise model's
#                peak shown. My exposure's peak warnings follow the same rule (cold_inputs).
#   "own"        My exposure: Target.exposure_s (an exposure_s in an older file is this).
# Whatever chose it, the noise model then gives that exposure's 10-minute precision, the S/N and the verdict
# (snr.py; the inputs and their sources from instrument.py).

EXPOSURE_MODES = ("precision", "safe", "own")
MODE_WORDS = {"precision": "Best precision", "safe": "Longest safe", "own": "My exposure"}


def measured(optics, options=None) -> bool:
    """Is the main band's zero point measured (a SHOBS-FLUX profile) or typed in Setup (set here)? Best precision is
    a transit's default only then (John, 8 Nov 2026), and the noise model's peak replaces 1.3.0's."""
    import instrument
    try:
        inp = instrument.inputs(optics, _opts(options))
    except Exception:
        return False
    return bool(inp is not None and inp.sources.get("zp") in ("from FLUX", "set here"))


def cold_inputs(inp) -> bool:
    """Are the noise-model inputs SCHED's bare cold start (no SHOBS-FLUX profile in use, nothing typed in Setup's
    Photometry noise box)? Only then does Longest safe keep 1.3.0's own peak model (estimate_exposure) to choose the
    exposure; with a profile (even one whose zero point is only FLUX's estimate) or typed values, Longest safe, My
    exposure's warnings and the Saturates check all use the noise model's peak (review 8 Nov 2026)."""
    if inp is None:
        return True
    src = inp.sources or {}
    if src.get("profile"):
        return False
    return not any(str(v).startswith("set here") for k, v in src.items() if k not in ("all", "profile"))


def default_mode(t: Target, is_measured: bool) -> str:
    """The exposure mode a target gets when the user has chosen none: Best precision for a transit once its zero
    point is measured (SHOBS-FLUX) or typed in Setup, Longest safe otherwise (rough numbers do not pick exposures)."""
    return "precision" if (t is not None and t.kind == "transit" and is_measured) else "safe"


def exposure_mode(t: Target, is_measured: bool = False) -> str:
    """The way this target's exposure is chosen (see above): its exposure_s (My exposure), else the user's choice,
    else default_mode."""
    if t is not None and t.exposure_s:
        return "own"
    m = str(getattr(t, "exposure_mode", "") or "")
    if m in ("precision", "safe"):
        return m
    return default_mode(t, is_measured)


def _amplitude(t: Target) -> float | None:
    el = t.elements_obj()
    if el and el.mag_max is not None and el.mag_min is not None and el.mag_min != el.mag_max:
        return abs(float(el.mag_min) - float(el.mag_max))
    return None


def _pct(x: float) -> str:
    return f"{x * 100:.2f} %" if x < 0.1 else f"{x * 100:.1f} %"


def _own_note(pk, lim, e, dword, dfc):
    """The note on the user's own exposure, from the noise model's peak: ✖ at twice the linear limit, ⚠ over it."""
    more = " or defocus more" if dfc else " or defocus"
    if pk >= 2.0 * lim:
        return (f"✖ Your exposure{dword}: predicted peak ~{_k(pk)}, over twice your {_k(lim)} linear limit — "
                f"shorten {fmt_exposure(e)}" + more)
    if pk > lim:
        return (f"⚠ Your exposure{dword}: predicted peak ~{_k(pk)}, over your {_k(lim)} linear limit — "
                f"shorten {fmt_exposure(e)}" + more)
    return f"Your exposure{';' + dword if dfc else ''}: predicted peak ~{pk:,.0f} ADU"


# ---- the three bounds (1.4.1, GitHub issue #6) --------------------------------------------------------------------
#
# The chosen exposure must satisfy all three, and the readout says which one decided it:
#   1. saturation / linearity: the target AND the stars that will be measured (comps.py: the SHOBS-P series' comps and
#      check, else the APASS comp candidates) stay under the aim (target_peak_frac of the linear limit);
#   2. cadence: the frame cycle (exposure + overhead) at most P/50 for a variable or campaign with a period, at most
#      the ingress ÷ 10 for a transit (ingress from T14, b and Rp/R*; ~10 % of T14 when b or Rp/R* is not known);
#   3. precision: within 1 and 2, Best precision or the longest (Longest safe), as the mode says.
# Bounds 1 and 2 are upper limits; SCHED takes the shorter. An answer always comes back (John, 10 Nov 2026): when the
# shortest exposure still breaks a limit, it is given with a sentence saying which bound broke and what to do.

CADENCE_VAR_DIVISOR = 50.0         # variables and campaigns: frame cycle ≤ P/50 (SHOBS-P's #54 time-resolution rule)
CADENCE_INGRESS_DIVISOR = 10.0     # transits: frame cycle ≤ ingress ÷ 10 (John, 10 Nov 2026)
INGRESS_T14_FRACTION = 0.10        # ingress when b or Rp/R* is unknown: ~10 % of T14
POOR_COST = 0.25                   # a cap costing this much precision (or a worse verdict) is said in words
SHORT_EXPOSURE_S = 5.0             # under this the back-test's peaks varied ±40 % night to night (a plain note)


def _mins(sec: float) -> str:
    return f"{sec / 60.0:.1f} min" if sec < 600 else f"{sec / 60.0:.0f} min"


def ingress_s(pl) -> tuple[float | None, bool]:
    """(ingress duration in seconds, estimated?) of a transit: T14 · (Rp/R*) / (1 − b²) (Winn 2010, small planet,
    at most half of T14) when b and Rp/R* are known, else INGRESS_T14_FRACTION of T14 (estimated = True). (None,
    False) without a T14."""
    if pl is None or not pl.t14:
        return None, False
    t14 = float(pl.t14) * 86400.0
    k, b = getattr(pl, "ratror", None), getattr(pl, "impact", None)
    if k and b is not None and 0 < float(k) < 1 and 0 <= float(b) and 1.0 - float(b) ** 2 > 0.05:
        return min(0.5 * t14, t14 * float(k) / (1.0 - float(b) ** 2)), False
    return INGRESS_T14_FRACTION * t14, True


def cadence_cap(t: Target) -> dict | None:
    """The time-resolution cap on the frame cycle: {cap_s, rule ("P/50" / "ingress ÷ 10"), words ("P/50 = 4.3 min",
    "ingress 18 min ÷ 10"), estimated (ingress from 10 % of T14)}; None when the target has no period or T14."""
    if t is None:
        return None
    if t.kind == "transit":
        ing, est = ingress_s(t.planet_obj())
        if not ing:
            return None
        cap = ing / CADENCE_INGRESS_DIVISOR
        words = (f"ingress ~{_mins(ing)} (10 % of T14) ÷ 10 = {cap:.0f} s" if est
                 else f"ingress {_mins(ing)} ÷ 10 = {cap:.0f} s")
        return {"cap_s": cap, "rule": "ingress ÷ 10", "words": words, "estimated": est, "ingress_s": ing}
    el = t.elements_obj()
    if el and el.period and float(el.period) > 0:
        cap = float(el.period) * 86400.0 / CADENCE_VAR_DIVISOR
        return {"cap_s": cap, "rule": "P/50", "words": f"P/50 = {_mins(cap) if cap >= 120 else f'{cap:.0f} s'}",
                "estimated": False}
    return None


def _is_comp(s: dict) -> bool:
    """A SHOBS-P series comp ("Comp 1" … "Comp 10"), not an APASS "Comp candidate"."""
    r = str(s.get("role") or "")
    return r.startswith("Comp ") and r[5:].isdigit()


def _star_label(s: dict) -> str:
    role = s.get("role") or "star"
    if _is_comp(s) or role == "Check":
        return f"{role} ({s.get('name')})" if s.get("name") else role
    return f"{role.lower()} {s.get('name')}"


def _bounds(t: Target, inp, band: str, airmass: float, pen: float, overhead, aim: float, optics) -> dict:
    """Bounds 1 and 2 for exposure_plan: {e_max (s, or inf), sat_cap, sat_by (star), cad, e_cad, stars (each with its
    curve), field, measured (comps.measured_stars), cautions, notes}. The noise model gives each star's peak."""
    import comps
    import instrument
    import snr as S
    out = {"e_max": math.inf, "sat_cap": None, "sat_by": None, "cad": None, "e_cad": None, "stars": [], "field": [],
           "measured": {"source": "none", "stars": [], "field": [], "candidates": [], "note": ""},
           "cautions": [], "notes": [], "dropped": [], "optics": optics}
    if inp is not None:
        try:
            m = comps.measured_stars(t, optics)
        except Exception as exc:                      # a damaged cache or file: target only, said plainly
            m = {"source": "none", "stars": [], "field": [], "candidates": [],
                 "note": f"comps not checked ({type(exc).__name__})"}
        out["measured"] = m
        lim = inp.linear_adu
        shortest = STANDARD_EXPOSURES[0]
        for group, key in ((m.get("stars") or [], "stars"), (m.get("field") or [], "field")):
            for s0 in group:
                # a series' magnitudes are in its own catalog band (V or the TG-matched Gaia/APASS values SHOBS-P
                # uses); like the target's V they are carried into the S/N band with catalog_mag
                mag, _w = instrument.catalog_mag(s0["v"], band)
                if mag is None:
                    continue
                c = S.curve(inp, mag, STANDARD_EXPOSURES, airmass, pen, overhead)
                s = dict(s0, band_mag=mag, curve=c)
                if key == "field":
                    out["field"].append(s)
                    continue
                over_short = bool(c) and c[0]["peak_frac"] > aim
                if over_short and m.get("source") == "catalog":
                    # a candidate too bright even at the shortest exposure cannot be a comp: not a bound
                    out["dropped"].append(s)
                    continue
                s["t_aim"] = S.exposure_at_peak(c, aim * lim)
                s["over_short"] = over_short
                out["stars"].append(s)
        capped = [s for s in out["stars"] if s.get("t_aim") is not None]
        if capped:
            by = min(capped, key=lambda s: s["t_aim"])
            out["sat_cap"], out["sat_by"] = by["t_aim"] if not by["over_short"] else shortest, by
    cad = cadence_cap(t)
    out["cad"] = cad
    if cad:
        if t.cycle_s:
            if float(t.cycle_s) > cad["cap_s"] * 1.0001:
                out["notes"].append(f"your seconds between frames ({float(t.cycle_s):g} s) are longer than "
                                    f"{cad['rule']} ({cad['words']}); timing ~{float(t.cycle_s) / cad['cap_s']:.1f}× "
                                    "coarser than the rule")
        else:
            out["e_cad"] = cad["cap_s"] - max(0.0, float(overhead(cad["cap_s"])))
    caps = [x for x in (out["sat_cap"], out["e_cad"]) if x is not None]
    out["e_max"] = min(caps) if caps else math.inf
    return out


def _learned_peak(t: Target, band: str, inp, optics, o: dict, elevation_m: float) -> dict | None:
    """1.5.2 (#13): peaks.learned_ratio for the target under its own name and the names of the targets at its
    position (comps.same_star_names, #12), each frame judged against the model for the focus it was taken at (in
    focus or defocused: Fable review S1); None without a model (no inputs) or without usable on-sky logs. A damaged
    log or a missing module never stops the plan."""
    if inp is None:
        return None
    try:
        import comps
        import instrument
        import peaks
        notes = t.notes or ""
        focus = instrument.inputs(optics, o, elevation_m, band, defocused=False, notes=notes)
        defoc = instrument.inputs(optics, o, elevation_m, band, defocused=True, notes=notes)
        return peaks.learned_ratio(comps.same_star_names(t), t.kind, band, focus or inp, optics, inp_defocused=defoc)
    except Exception as exc:
        try:
            import settings
            settings.log(f"learned peak for {t.name}: {exc!r}")
        except Exception:
            pass
        return None


def _pick_under(points: list, e_max: float) -> list:
    return [p for p in points if p["t"] <= e_max * (1.0 + 1e-9)]


def exposure_plan(target: Target, optics, options: dict | None = None, airmass: float = 1.2,
                  moon_penalty: float = 0.0, elevation_m: float = 0.0, band: str | None = None,
                  mode: str | None = None, exposure_s: float | None = None) -> dict:
    """The exposure and what it buys, for the planner, the Edit dialog's readout, the Targets list and Find
    suggested transits:
      mode, exposure_s, peak_adu, is_estimate, note (as estimate_exposure's: a ⚠/✖ one is a caution),
      band, band_words, catalog_line, tag ("from FLUX" / "set here" / "estimate (…)"), rough,
      sigma (per 10-min bin), parts {photon, sky, read, scint} (shares of the variance), frames_per_bin,
      peak_frac (of the linear limit), linear_adu, sat_adu, curve (precision vs exposure),
      depth, duration_days, bins, snr, verdict, reason (plain words; the readout's and the notes' line).
    mode / exposure_s override the target's own (the dialog shows a choice before it is saved)."""
    import instrument
    import snr as S
    o = _opts(options)
    t = target
    dfc = _defocused(t)
    band = band or (getattr(t, "snr_band", "") or "") or None
    if band and band not in instrument.bands(optics, o):
        band = None
    band = band or instrument.main_band(optics)
    inp = instrument.inputs(optics, o, elevation_m, band, defocused=dfc, notes=t.notes or "")
    learned = _learned_peak(t, band, inp, optics, o, elevation_m)   # 1.5.2 (#13): the target's own frames' peaks
    if learned:
        inp = S.replace(inp, peak_scale=learned["ratio"])
    is_measured = measured(optics, o)
    chosen = mode in EXPOSURE_MODES
    mode = mode if chosen else exposure_mode(t, is_measured)
    by_default = not chosen and not t.exposure_s and str(getattr(t, "exposure_mode", "") or "") not in (
        "precision", "safe")
    mag, cat_line = instrument.catalog_mag(t.vmag, band)
    out = {"mode": mode, "band": band, "band_words": instrument.band_words(band), "catalog_line": cat_line,
           "tag": (inp.sources.get("all") if inp else "estimate (no FLUX profile)"), "rough": bool(inp is None
                                                                                                 or inp.rough),
           "sigma": None, "parts": {}, "frames_per_bin": None, "peak_frac": None, "curve": [], "depth": None,
           "duration_days": None, "bins": None, "snr": None, "verdict": "", "reason": "",
           "linear_adu": inp.linear_adu if inp else None, "sat_adu": inp.sat_adu if inp else None,
           "inputs": inp, "measured": is_measured, "peak_learned": learned,
           # a transit on Longest safe only because no zero point is measured or typed (the readout says so)
           "safe_until_measured": bool(by_default and t.kind == "transit" and not is_measured)}

    def overhead(e):
        # the target's own cycle, its own overhead or Setup's per-frame overhead: as the planner's frame counts;
        # the FLUX profile's only instead of the bare 3 s default
        per, how = frame_cycle_s(t, e, optics)
        if how in ("cycle", "target", "setup"):
            return per - e
        return inp.overhead_s if inp else per - e

    # the Moon's light added to the sky the noise model uses (the penalty came against Setup's dark sky; a measured
    # profile sky is often much brighter: subtracting the same magnitudes would count the Moon several times)
    pen_snr = (S.rebase_moon_penalty(moon_penalty, float(o.get("dark_sky_v", sky.DARK_SKY_V)), inp.sky_mag)
               if inp else 0.0)
    out["moon_penalty_snr"] = pen_snr
    # the aim as a fraction of the linear limit, never at or over it (a hand-edited settings file)
    aim = min(float(o.get("target_peak_frac") or 0.8), 0.99)
    pts = S.curve(inp, mag, STANDARD_EXPOSURES, airmass, pen_snr, overhead) if (inp and mag is not None) else []
    out["curve"] = pts
    # one peak model everywhere once a profile or typed values are in use (cold_inputs); on the bare cold start
    # Longest safe still chooses by 1.3.0's peak, but the peak shown is the noise model's (see below)
    # 1.5.2 (#13): peaks learned from the target's own frames are measured numbers: the noise model's peak decides
    model = bool(pts) and (not cold_inputs(inp) or bool(learned))
    lim = inp.linear_adu if inp else None
    dword = f" defocused (stars ~{_defocus_factor(o):g}× wider)" if dfc else ""
    # bounds 1 and 2 (1.4.1, #6): the stars that will be measured, and the time-resolution cap
    out.update(exposure_cautions=[], exposure_notes=[], bounds_line="", bound="", bound_note="")
    bnd = _bounds(t, inp, band, airmass, pen_snr, overhead, aim, optics) if pts else None
    e_max = bnd["e_max"] if bnd else math.inf
    out["bounds"] = bnd
    free_e = None                                   # the pick without bounds 1 and 2 (what the cap costs)
    if mode == "own" and model:
        e = float(exposure_s if exposure_s else (t.exposure_s or 60.0))
        pk = S.peak_adu(S.replace(inp, overhead_s=max(0.0, overhead(e))), mag, e, airmass, pen_snr)
        note = _own_note(pk, lim, e, dword, dfc)
        out.update(exposure_s=e, peak_adu=pk, is_estimate=False, note=note)
    elif mode == "own":
        e = float(exposure_s if exposure_s else (t.exposure_s or 60.0))
        tt = Target.from_dict(dict(t.to_dict(), exposure_s=e))
        ex = estimate_exposure(tt, optics, o, airmass, moon_penalty)
        out.update(exposure_s=e, peak_adu=ex["peak_adu"], is_estimate=False, note=ex["note"])
    elif mode == "safe" and model:
        under = [p for p in pts if p["peak_frac"] <= aim]
        if under:
            free = max(under, key=lambda p: p["t"])
            free_e = free["t"]
            inside = _pick_under(under, e_max)
            pick = max(inside, key=lambda p: p["t"]) if inside else min(pts, key=lambda p: p["t"])
            note = (f"Longest safe{dword}: peak ~{pick['peak_frac'] * 100:.0f} % of your {_k(lim)} linear limit "
                    f"(~{pick['peak']:,.0f} ADU)")
        else:
            pick = min(pts, key=lambda p: p["t"])
            note = (f"⚠ even {fmt_exposure(pick['t'])} may saturate{dword} (predicted peak ~{pick['peak']:,.0f} ADU, "
                    f"limit {lim:,.0f}); " + ("defocus more" if dfc else "defocus"))
        out.update(exposure_s=float(pick["t"]), peak_adu=pick["peak"], is_estimate=True, note=note)
    elif mode == "precision" and pts:
        free, _ok = S.best_exposure(pts, aim)
        free_e = free["t"] if _ok else None
        pick, fits = free, _ok
        if _ok and free["t"] > e_max * (1.0 + 1e-9):
            # the cap bites only when Best precision's own pick is past it: then the longest exposure inside the cap
            # (re-running the 2 % rule on the capped set would move its anchor and pick shorter still — John's first
            # look, HAT-P-32 b: 60 s "cadence-limited" under a 109 s cap that 90 s already met)
            inside = [p for p in _pick_under(pts, e_max) if p["peak_frac"] <= aim]
            pick = max(inside, key=lambda p: p["t"]) if inside else min(pts, key=lambda p: p["t"])
            fits = pick["peak_frac"] <= aim
        out["fits"] = fits
        e = pick["t"]
        if fits:
            note = (f"S/N exposure: peak ~{pick['peak_frac'] * 100:.0f} % of your {_k(lim)} linear limit; "
                    f"{S.ppt(pick['sigma'])} per 10 min")
        elif dfc:
            note = (f"⚠ estimate: even {fmt_exposure(e)} may saturate defocused (predicted peak ~{pick['peak']:,.0f} "
                    f"ADU, limit {lim:,.0f}); defocus more")
        else:
            note = (f"⚠ estimate: even {fmt_exposure(e)} may saturate (predicted peak ~{pick['peak']:,.0f} ADU, "
                    f"limit {lim:,.0f}); defocus")
        out.update(exposure_s=float(e), peak_adu=pick["peak"], is_estimate=True, note=note)
    else:
        if mode == "precision":
            out["mode"] = "safe"                        # nothing to work the S/N from: 1.3.0's rule
        ex = estimate_exposure(Target.from_dict(dict(t.to_dict(), exposure_s=None)), optics, o, airmass,
                               moon_penalty)
        e = ex["exposure_s"]
        if pts and not ex["note"].startswith("⚠"):
            # the guard: 1.3.0's peak and the noise model's differ a little (the sky through the airmass, dark
            # current); never hand on an exposure the Saturates check flags while a shorter one is under the aim
            by_t = {p["t"]: p for p in pts}
            if e in by_t and by_t[e]["peak_frac"] > 1.0:
                shorter = [x for x in STANDARD_EXPOSURES if x < e and by_t[x]["peak_frac"] <= aim]
                if shorter:
                    ex = dict(ex, exposure_s=float(max(shorter)))
        if pts and not ex["note"].startswith("⚠"):
            free_e = float(ex["exposure_s"])
            if free_e > e_max * (1.0 + 1e-9):
                # bounds 1 and 2 (1.4.1): step down to the longest standard exposure inside them (the shortest
                # when even that is outside; the notes below say why)
                inside = [x for x in STANDARD_EXPOSURES if x <= e_max * (1.0 + 1e-9)]
                ex = dict(ex, exposure_s=float(max(inside) if inside else STANDARD_EXPOSURES[0]))
        out.update(exposure_s=ex["exposure_s"], peak_adu=ex["peak_adu"], is_estimate=True, note=ex["note"])
    if not inp:
        out["reason"] = ("telescope and camera not set up (aperture, focal length, pixel size)"
                         if not (optics and optics.aperture_mm and optics.pixel_scale()) else
                         f"no zero point for {instrument.band_words(band)}")
        return out
    if mag is None:
        out["reason"] = "no V magnitude"
        return out
    e = out["exposure_s"]
    use = S.replace(inp, overhead_s=max(0.0, overhead(e)))
    bp = S.bin_precision(use, mag, e, airmass, pen_snr)
    pk = S.peak_adu(use, mag, e, airmass, pen_snr)
    out.update(sigma=bp["sigma"], parts=bp["parts"], frames_per_bin=bp["frames"], peak_frac=pk / inp.linear_adu,
               model_peak_adu=pk, sigma_target=bp["sigma"], sigma_with="the target star alone")
    # 1.4.1 (#6 back-test): with the SHOBS-P series' comps known, the 10-minute precision counts their noise too
    if bnd is not None and bnd["measured"].get("source") == "series":
        cm = [s["band_mag"] for s in bnd["stars"] if _is_comp(s)]
        if cm and math.isfinite(bp["sigma"]):
            ens = S.ensemble_variance(use, cm, e, airmass, pen_snr)
            tot = bp["sigma"] ** 2 + ens / max(1e-9, bp["frames"])
            out.update(sigma=math.sqrt(tot), sigma_with=f"the target and its {len(cm)} "
                       f"comp{'s' if len(cm) != 1 else ''} (SHOBS-P series)")
            bp = dict(bp, sigma=math.sqrt(tot))
    if not model:
        # the bare cold start: the exposure was chosen as 1.3.0 did, but the peak shown everywhere (the note, the
        # Schedule's cautions, the readout) is the noise model's, so they never disagree
        out["peak_adu"] = pk
        note = re.sub(r"peak ~[\d,]+ ADU", f"peak ~{pk:,.0f} ADU", str(out.get("note") or ""))
        out["note"] = re.sub(r"peak ~\d+k,", f"peak ~{_k(pk)},", note)
        if out.get("mode") == "own" and pk > inp.linear_adu and not out["note"].startswith(("⚠", "✖")):
            # 1.3.0 warned only from 1.5× the limit; a "Saturates?" own exposure always carries its caution into
            # the Schedule (Fable S1)
            out["note"] = _own_note(pk, inp.linear_adu, e, dword, dfc)
    rough = inp.rough
    if t.kind == "transit":
        pl = t.planet_obj()
        depth, dur = (pl.depth, pl.t14) if pl else (None, None)
        out.update(depth=depth, duration_days=dur, bins=S.bins_in(dur) if dur else None)
        val = S.transit_snr(depth, bp["sigma"], dur) if depth and dur else None
        what = (f"a {_pct(depth)} dip against {S.ppt(bp['sigma'])} per 10-min bin, "
                f"{S.bins_in(dur):.0f} bins in transit") if (depth and dur) else ""
        missing_why = "no transit depth or duration to judge" if not (depth and dur) else ""
    else:
        amp = _amplitude(t)
        out.update(depth=S.flux_fraction(amp) if amp else None, amplitude_mag=amp)
        val = S.amplitude_snr(amp, bp["sigma"]) if amp else None
        what = f"a {amp:.2f} mag range against {S.ppt(bp['sigma'])} per 10-min bin" if amp else ""
        missing_why = ("" if amp else "no amplitude to judge (VSX gives no range)" if t.elements_obj()
                       else "no amplitude to judge (not a VSX variable)")
    out["snr"] = val
    word = S.verdict(val, rough)
    # in every mode: a saturating exposure is never "Detectable". (On the bare cold start Longest safe chooses by
    # 1.3.0's predict_peak_adu, which dims the sky with the airmass, while snr.sky_rate takes the sky as measured; the
    # guard above steps such a pick down rather than hand on a "Saturates?", and the peak shown is this one.)
    saturated = pk > inp.linear_adu
    out["saturated"] = saturated
    if saturated:
        word = S.saturates(rough)
        fix = ("shorten it or defocus more" if dfc else "shorten it or defocus") if (
            mode == "own" or e > STANDARD_EXPOSURES[0]) else ("defocus more" if dfc else "defocus")
        what = f"peak ~{pk / inp.linear_adu * 100:.0f} % of your linear limit at {fmt_exposure(e)} ({fix})"
    out["verdict"] = word
    est = " (rough estimate)" if rough else ""
    if not word:
        out["reason"] = missing_why
    elif saturated:
        # one bracket: "(shorten it or defocus; rough estimate)"
        out["reason"] = (what[:-1] + "; rough estimate)") if (rough and what.endswith(")")) else what + est
    elif word.startswith("Out of reach"):
        out["reason"] = (f"S/N ~{val:.1f} (needs {S.MARGINAL_SNR:g}; rough estimate, no measured zero point): {what}"
                         if rough else f"S/N {val:.1f} (needs {S.MARGINAL_SNR:g}): {what}")
    elif rough:
        out["reason"] = f"S/N ~{val:.0f} (rough estimate, no measured zero point): {what}"
    else:
        out["reason"] = f"S/N {val:.0f}: {what}" if val >= 10 else f"S/N {val:.1f}: {what}"
    out["what"] = what
    if bnd is not None:
        _report_bounds(out, t, inp, mag, bnd, free_e, e, airmass, pen_snr, overhead, aim, dfc)
    return out


def _report_bounds(out: dict, t: Target, inp, mag, bnd: dict, free_e, e: float, airmass: float, pen: float,
                   overhead, aim: float, dfc: bool) -> None:
    """Fill out's bound (which bound decided the exposure), bounds_line (the readout's one line), bound_note (the
    Schedule's line when a cap decided it), exposure_cautions (⚠: serious, needs action) and exposure_notes (plain),
    following #6's 'When nothing fits' table: an answer always comes back, with the reason when it is not a good one."""
    import snr as S
    mode = out.get("mode")
    lim = inp.linear_adu
    shortest = STANDARD_EXPOSURES[0]
    cautions, notes = [], []
    cad = bnd.get("cad")

    def frac_at(curve, x):
        for p in curve or []:
            if abs(p["t"] - x) < 1e-9:
                return p["peak_frac"]
        if curve:                                      # an exposure between the standard ones (My exposure)
            return S.peak_adu(S.replace(inp, overhead_s=max(0.0, overhead(x))), curve_mag(curve), x, airmass,
                              pen) / lim
        return None

    def curve_mag(curve):
        return curve[0].get("_mag")

    for s in bnd["stars"] + bnd["field"]:
        for p in s["curve"]:
            p["_mag"] = s["band_mag"]

    # row 1: a measured star (SHOBS-P comp or check) over the aim even at the shortest exposure → ⚠, fainter comp
    for s in bnd["stars"]:
        if s.get("over_short") and bnd["measured"].get("source") == "series":
            pct = s["curve"][0]["peak_frac"] * 100.0
            fix = "pick a fainter check star" if s.get("role") == "Check" else "pick a fainter comp"
            alt = _fainter_candidate(t, bnd, aim, s)
            cautions.append(f"⚠ even {fmt_exposure(shortest)} may saturate {_star_label(s)} (peak ~{pct:.0f} % of the "
                            f"linear limit); {fix}" + (f", e.g. {alt}" if alt else ""))
    # a measured star over the linear limit at the user's own exposure → ⚠ (the target's own is in the note)
    if mode == "own":
        over_c = []
        for s in bnd["stars"]:
            f = frac_at(s["curve"], e)
            if f is None or f <= 1.0 or s.get("over_short"):
                continue
            if _is_comp(s) or s.get("role") == "Check":
                cautions.append(f"⚠ Your exposure: {_star_label(s)} predicted peak ~{f * 100:.0f} % of the linear "
                                f"limit — shorten {fmt_exposure(e)}")
            else:
                over_c.append((f, s))
        if over_c:                                     # stars nobody chose yet: one plain line (Fable S2-2)
            f, s = max(over_c, key=lambda x: x[0])
            n = len(over_c)
            notes.append(f"{n} comp candidate{'s' if n != 1 else ''} would be over the linear limit at "
                         f"{fmt_exposure(e)} (brightest {s['name']}, ~{f * 100:.0f} %): pick fainter comps")
    dropped = bnd.get("dropped") or []
    if dropped:
        b0 = min(dropped, key=lambda s: s["v"])
        n = len(dropped)
        notes.append(f"{n} comp candidate{'s' if n != 1 else ''} would saturate even at {fmt_exposure(shortest)} "
                     f"(brightest {b0['name']}): don't use {'them' if n != 1 else 'it'} as comps")
    # row 2: the timing cap is shorter than the frame cycle the camera can do
    if cad and bnd.get("e_cad") is not None and bnd["e_cad"] < shortest:
        cyc = shortest + max(0.0, float(overhead(shortest)))
        notes.append(f"cadence-limited: frame cycle {cyc:.1f} s can't reach {cad['rule']} = {cad['cap_s']:.1f} s; "
                     f"timing ~{cyc / cad['cap_s']:.1f}× coarser than the rule")
    elif cad and mode == "own" and bnd.get("e_cad") is not None and e > bnd["e_cad"] * 1.0001:
        cyc = e + max(0.0, float(overhead(e)))
        notes.append(f"Your exposure: frame cycle {cyc:.0f} s is longer than {cad['words']}; timing "
                     f"~{cyc / cad['cap_s']:.1f}× coarser than the rule")
    notes.extend(bnd.get("notes") or [])
    # which bound decided it
    capped = free_e is not None and e < float(free_e) * (1.0 - 1e-9) and mode in ("safe", "precision")
    sat_cap, e_cad = bnd.get("sat_cap"), bnd.get("e_cad")
    if mode == "own":
        won = "your exposure"
    elif capped and e_cad is not None and (sat_cap is None or e_cad <= sat_cap):
        won = f"cadence-limited ({cad['words']})"
        if cad.get("estimated"):
            pl = t.planet_obj()
            known = bool(pl and getattr(pl, "ratror", None) and getattr(pl, "impact", None) is not None)
            notes.append("ingress taken as ~10 % of T14 (" + ("a grazing transit: b near 1)" if known else
                                                            "the planet's b or Rp/R* is not known)"))
    elif capped and sat_cap is not None:
        by = bnd["sat_by"]
        role = by.get("role", "")
        won = (f"comp-limited ({_star_label(by)}, V {by['v']:.2f})" if _is_comp(by) else
               f"check-star-limited ({_star_label(by)}, V {by['v']:.2f})" if role == "Check" else
               f"comp-candidate-limited ({by.get('name')})")
    elif mode == "precision":
        won = "Best precision"
    elif out.get("note", "").startswith("⚠") or (out.get("peak_frac") or 0) > aim:
        won = "target too bright"
    elif float(e) >= STANDARD_EXPOSURES[-1]:
        won = f"longest standard exposure ({fmt_exposure(STANDARD_EXPOSURES[-1])})"
    else:
        won = "peak-limited (target)"
    out["bound"] = won
    # the brightest pixel among the target and the measured stars at this exposure
    who, top = "target", out.get("peak_frac")
    for s in bnd["stars"]:
        f = frac_at(s["curve"], e)
        if f is not None and (top is None or f > top):
            if won.startswith(("comp-", "check-star-")) and s is bnd.get("sat_by"):
                who = "that star"                     # already named by the bound (John's run-through nit)
            else:
                who = ("brightest comp" if _is_comp(s) else
                       "check star" if s.get("role") == "Check" else "brightest comp candidate")
                who += f": {s['name']}" if (_is_comp(s) or s.get("role") == "Check") else ""
            top = f
    peak_part = ""
    if top is not None:
        peak_part = f"peak {top * 100:.0f} % of linear {'✓' if top <= 1.0 else 'over'} ({who})"
    sig = out.get("sigma")
    parts = [f"{fmt_exposure(e)}, {won}"]
    if peak_part:
        parts.append(peak_part)
    if sig is not None and math.isfinite(sig):
        parts.append(f"{S.ppt(sig)} / 10 min" + (f", {out['verdict']}" if out.get("verdict") else ""))
    # row 4: what the cap costs (and a worse verdict) in words
    if capped:
        use = S.replace(inp, overhead_s=max(0.0, overhead(float(free_e))))
        bpf = S.bin_precision(use, mag, float(free_e), airmass, pen)
        sig_free = bpf["sigma"]
        cm = [s["band_mag"] for s in bnd["stars"] if _is_comp(s)] if bnd["measured"].get("source") == "series" else []
        if cm and math.isfinite(sig_free):
            sig_free = math.sqrt(sig_free ** 2 + S.ensemble_variance(use, cm, float(free_e), airmass, pen)
                                 / max(1e-9, bpf["frames"]))
        if sig and sig_free and math.isfinite(sig_free) and sig_free > 0:
            cost = sig / sig_free - 1.0
            pct = max(0.0, cost) * 100
            parts.append(f"cap costs {'<1' if pct < 1 else f'{pct:.0f}'} % vs {fmt_exposure(float(free_e))}")
            v_free = None
            if t.kind == "transit":
                pl = t.planet_obj()
                if pl and pl.depth and pl.t14:
                    v_free = S.transit_snr(pl.depth, sig_free, pl.t14)
            else:
                amp = _amplitude(t)
                v_free = S.amplitude_snr(amp, sig_free) if amp else None
            w_free = S.verdict(v_free, inp.rough) if v_free is not None else ""
            worse = bool(w_free and out.get("verdict") and w_free != out["verdict"]
                         and not str(out["verdict"]).startswith("Saturates"))
            if cost >= POOR_COST or worse:
                why = (f"timing coarser than {cad['rule']}" if won.startswith("cadence") else
                       f"{_star_label(bnd['sat_by'])} over the linear-limit aim" if bnd.get("sat_by") else "")
                fe = fmt_exposure(float(free_e))
                there = (f"{w_free} at {fe}" if worse else f"{S.ppt(sig_free)} / 10 min at {fe}")
                notes.append(f"cap costs {cost * 100:.0f} % vs {fe} ({there}" + (f", but {why}" if why else "")
                             + "); you can trade timing for photons with My exposure")
        out["bound_note"] = f"Exposure {fmt_exposure(e)}: {won}"
    # the back-test (#6): under ~5 s the seeing is frozen in each frame and the peak varies ±40 % night to night
    if mode in ("safe", "precision") and float(e) < SHORT_EXPOSURE_S and not out.get("note", "").startswith("⚠"):
        notes.append("short exposure: the peak varies about ±40 % night to night with the seeing; check the "
                     "first frames' peaks (or defocus a little more)")
    # row 6 (and a series that could not be read): plain
    mnote = bnd["measured"].get("note")
    readout_only = []
    if mnote and mnote.startswith("comps not checked yet"):
        readout_only.append(mnote)          # the Edit readout says it; a Schedule block need not (a Build asks)
    elif mnote:
        notes.append(mnote)
    over_f = []
    for s in bnd["field"]:
        f = frac_at(s["curve"], e)
        if f is not None and f > 1.0:
            over_f.append(s)
    if over_f:                                         # one line however many (Fable S2-2)
        b0 = min(over_f, key=lambda s: s["v"])
        n = len(over_f)
        notes.append(f"{n} brighter field star{'s' if n != 1 else ''} would be over the linear limit at "
                     f"{fmt_exposure(e)} (brightest {b0['name']}; not comp candidates: just don't measure "
                     f"{'them' if n != 1 else 'it'})")
    out["bounds_line"] = " · ".join(parts)
    out["exposure_cautions"] = list(dict.fromkeys(cautions))
    if out.get("peak_learned"):
        notes.append(out["peak_learned"]["words"])     # 1.5.2 (#13)
    out["exposure_notes"] = list(dict.fromkeys(notes))
    out["readout_notes"] = readout_only


def exposure_words(plan: dict) -> list[str]:
    """The exposure's lines for a block or the readout, in order: the ⚠ cautions (saturation first), the bound that
    decided it (when a cap did), then the plain notes."""
    out = list(plan.get("exposure_cautions") or [])
    if plan.get("bound_note"):
        out.append(plan["bound_note"])
    return out + list(plan.get("exposure_notes") or [])


def _fainter_candidate(t: Target, bnd: dict, aim: float, culprit: dict) -> str:
    """An APASS comp candidate fainter than the culprit that stays under the aim at the shortest exposure, when the
    comp check is saved ("APASS V 10.92 (4.1′ away)"), else ""."""
    try:
        import comps
        import targets as tg
        if t.ra is None or t.dec is None or t.vmag is None:
            return ""
        data = tg.saved_comp_stars(*t.pointing(), tg.comp_radius_arcmin(bnd.get("optics")), t.vmag)
        if not data:
            return ""
        cands, _b = comps.catalog_split(data.get("rows") or [], t.ra, t.dec, t.vmag)
        ok = [c for c in cands if c["v"] > culprit["v"] + 0.3]
        ok.sort(key=lambda c: abs(c["v"] - float(t.vmag)))
        return ok[0]["name"] if ok else ""
    except Exception:
        return ""


def verdict_note(plan: dict) -> str:
    """The Notes column's first line for a block: "Detectable (S/N 18): a 1.00 % dip against 1.7 ppt per 10-min
    bin, 9 bins in transit" (0.01 / (0.0017 / √9) ≈ 18), "Detectable? (S/N ~62, rough estimate): …", "Out of reach (S/N 3.1, needs 5): …",
    "Saturates: peak ~1070 % of your linear limit at 60 s (…)"."""
    word = plan.get("verdict") or ""
    if not word:
        return ""
    v, what = plan.get("snr"), plan.get("what") or ""
    rough = bool(plan.get("rough"))
    if word.startswith("Saturates") or v is None:
        return f"{word}{' (rough estimate)' if rough else ''}: {what}" if what else word
    if word.startswith("Out of reach"):
        head = f"S/N {'~' if rough else ''}{v:.1f}, needs 5" + (", rough estimate" if rough else "")
    elif rough:
        head = f"S/N ~{v:.0f}, rough estimate"
    else:
        head = f"S/N {v:.0f}" if v >= 10 else f"S/N {v:.1f}"
    return f"{word} ({head}): {what}" if what else f"{word} ({head})"


def best_airmass(t: Target, site) -> float:
    """The target's airmass at its highest from the site (1.2 when the site or position is unknown)."""
    if site is None or getattr(site, "lat", None) is None or t.dec is None:
        return 1.2
    alt = 90.0 - abs(float(site.lat) - float(t.dec))
    if alt <= 1.0:
        return float(getattr(site, "max_airmass", 2.0) or 2.0)
    return max(1.0, 1.0 / math.sin(math.radians(alt)))


def target_verdict(t: Target, optics, options, site) -> dict:
    """exposure_plan at the target's best airmass under a dark sky (the Targets list's Verdict column)."""
    return exposure_plan(t, optics, options, airmass=best_airmass(t, site), moon_penalty=0.0,
                         elevation_m=float(getattr(site, "elevation_m", 0.0) or 0.0) if site else 0.0)


# ---- darkness cache (next-chance searches look at many nights) -------------------------------------------------

_DARK_CACHE: dict = {}


def _dark(d: date, site, level: float | None = None) -> tuple[float, float] | None:
    lvl = site.sun_alt if level is None else level
    key = (round(site.lat, 5), round(site.lon, 5), site.tz, float(lvl), d.isoformat())
    if key not in _DARK_CACHE:
        if len(_DARK_CACHE) > 20000:
            _DARK_CACHE.clear()
        _DARK_CACHE[key] = sky.night_window(d, site, lvl)
    return _DARK_CACHE[key]


def _up_all(t: Target, site, a: float, b: float, min_alt=None, n: int = 9) -> bool:
    jd = np.linspace(a, b, n)
    return bool(np.all(sky.up_mask(t.ra, t.dec, site, jd, min_alt)))


def _rule_min_alt(t: Target):
    for r in t.rules_obj():
        if r.kind == "min_alt" and r.value is not None:
            try:
                return float(r.value)
            except (TypeError, ValueError):
                pass
    return None


def _next_chance(t: Target, d: date, site, options: dict, nights: int = SEARCH_NIGHTS) -> date | None:
    """The first night after d with a feasible full event (fixed targets) or a long-enough dark, up stretch
    (flexible targets). None when none within `nights`."""
    if t.ra is None or t.dec is None or not site.complete():
        return None
    min_alt = _rule_min_alt(t)
    if _is_fixed(t):
        j0 = sky.local_noon_jd(d + timedelta(days=1), site.tz)
        j1 = sky.local_noon_jd(d + timedelta(days=nights + 1), site.tz)
        if t.kind == "transit":
            pl = t.planet_obj()
            evs = [(e["t1"], e["t4"]) for e in events.transit_events(pl, t.ra, t.dec, j0, j1)] if pl and pl.ok() else []
        else:
            el = t.elements_obj()
            evs = [(e["t"], e["t"]) for e in events.variable_events(el, t.ra, t.dec, j0, j1)]
        for a, b in evs:
            nd = sky.night_date_of(0.5 * (a + b), site.tz)
            if nd <= d or not t.for_night(nd.isoformat()):
                continue
            w = _dark(nd, site)
            if not w or a < w[0] or b > w[1]:
                continue
            if _up_all(t, site, a, b, min_alt):
                return nd
        return None
    need = float(t.min_block_min or 45.0)
    for k in range(1, nights + 1):
        nd = d + timedelta(days=k)
        w = _dark(nd, site) if t.for_night(nd.isoformat()) else None
        if not w:
            continue
        jd = np.arange(w[0], w[1], 5 * MIN)
        if len(jd) < 2:
            continue
        up = sky.up_mask(t.ra, t.dec, site, jd, min_alt)
        best = max((b - a for a, b in _runs(up)), default=0) * 5
        if best >= need:
            return nd
    return None


# ---- the night builder -----------------------------------------------------------------------------------------

@dataclass
class _P:
    """A placed (or candidate) stretch of time while the night is being built."""
    tg: Target | None
    tid: str
    name: str
    kind: str                       # "locked", "transit", "event", "flex"
    start: float
    end: float
    c_lo: float | None = None       # fixed: the event core (t1…t4, or the event time)
    c_hi: float | None = None
    min_pre: float = 0.0            # days of margin before/after the core that must stay
    min_post: float = 0.0
    ev: dict | None = None
    block: Block | None = None      # the user's block (locked)
    notes: list = field(default_factory=list)
    cautions: list = field(default_factory=list)
    trimmed_by: list = field(default_factory=list)
    dew_cut: bool = False
    fallback_flip: bool = False

    @property
    def trimmable(self) -> bool:
        return self.kind in ("transit", "event")

    @property
    def defocus(self) -> bool:
        return _defocused(self.tg)


class _Night:
    def __init__(self, d, site, optics, targets, options, locked, weather, history, prefer, removed=(),
                 prefer_first=False):
        self.d = d
        self.site = site
        self.optics = optics
        self.targets = [sized_for_count(t, optics) for t in targets or []]
        self.o = _opts(options)
        self.locked = list(locked or [])
        self.weather = weather or None
        self.history = list(history or [])
        self.prefer = list(dict.fromkeys(prefer or ()))   # "Plan this instead", the newest pick first
        self.removed = set(removed or ()) - set(self.prefer)     # taken off this night by the user (1.6.0)
        self.prefer_first = bool(prefer_first)            # the picks are placed before the fixed-time targets
        self.flip_at_start: set = set()   # targets that give up the no-flip spot so another fits (fix list 24)
        self.used_noflip: set = set()     # targets placed wholly before their meridian by the no-flip ideal
        self.tz = site.tz
        self.placed: list[_P] = []
        self.done_ids: set[str] = set()
        self.uncut: dict = {}             # target id -> its mask without the dew cut (1.6.0)
        self.plan = NightPlan(date=d.isoformat())
        self._arrays: dict = {}
        self._next: dict = {}
        self.info: dict = {}

    # -- small utilities --
    def hh(self, jd):
        return sky.hhmm(jd, self.tz)

    def gap(self, a: Target | None, b: Target | None) -> float:
        """Overhead between a block of target a and a following block of target b: the slew (none when both are
        the same star, e.g. planets b and c of one system) plus a refocus after a defocused block, and before a
        defocused one (1.7.0: its defocus steps count from a fresh autofocus)."""
        same = (a is not None and b is not None and a.ra is not None and b.ra is not None
                and float(sky.sep_deg(a.ra, a.dec, b.ra, b.dec)) < 1.0 / 60.0)
        focus = _defocused(b) or _defocused(a) or (self.o.get("focus_each_target") and not same)
        g = 0.0 if same and not focus else float(self.o["overhead_slew_min"])
        if focus:
            g += float(self.o["overhead_focus_min"])
        return g * MIN

    def next_chance(self, t: Target) -> date | None:
        if t.id not in self._next:
            self._next[t.id] = _next_chance(t, self.d, self.site, self.o)
        return self._next[t.id]

    def next_text(self, t: Target) -> tuple[str, str]:
        nd = self.next_chance(t)
        if nd is None:
            return "", f"no chance in the next {SEARCH_NIGHTS} nights"
        return nd.isoformat(), f"next chance {_fmt_day(nd, self.site)}"

    def didnt_fit(self, t: Target, reason: str, with_next: bool = True, pick: bool | None = None, **more):
        """pick: could "Plan this instead" help (another block took the room, and not only blocks you locked)?
        more (for without_block): windows = [(start, end)] where it could go tonight; blocker = the id of the block a
        fixed-time target collides with; need = the minutes a flexible one needs."""
        iso, txt = self.next_text(t) if with_next else ("", "")
        full = f"{reason}; {txt}" if txt else reason
        d = {"target_id": t.id, "name": t.name, "reason": full, "next_chance": iso}
        if pick is not None:
            d["pick"] = bool(pick)
        d.update(more)
        self.plan.didnt_fit.append(d)

    def arr(self, t: Target) -> dict:
        """Per-target arrays on the night grid: alt, lim, up, airmass, moon separation."""
        if t.id in self._arrays:
            return self._arrays[t.id]
        g = self.grid
        alt = np.asarray(sky.target_alt(t.ra, t.dec, self.site, g), dtype=float)
        min_alt = _rule_min_alt(t)
        lim = np.asarray(sky.limit_alt(t.ra, t.dec, self.site, g, min_alt), dtype=float)
        a = {"alt": alt, "lim": lim, "up": alt >= lim, "x": _airmass(alt),
             "moon": np.asarray(sky.target_moon_sep(t.ra, t.dec, g), dtype=float)}
        self._arrays[t.id] = a
        return a

    def moon_limit(self, t: Target) -> tuple[float | None, str]:
        """The minimum Moon distance for t tonight and the words naming it: its own "Moon at least" rule (even a
        low one) wins; otherwise Setup's default (by the Moon's phase at the middle of the night, fixed, or off).
        Like the rule, it only applies while the Moon is up."""
        own = None
        for r in t.rules_obj():
            if r.kind == "min_moon_sep" and r.value is not None:
                own = float(r.value)
        if own is not None:
            return own, f"your limit {own:g}°"
        return default_moon_sep(self.o, (self.info or {}).get("moon_illum"))

    def idx(self, jd: float) -> int:
        return int(round((jd - self.grid[0]) * 1440.0))

    def meridians(self, t: Target) -> list[float]:
        mid = 0.5 * (self.dusk + self.dawn)
        m = sky.target_meridian(t.ra, t.dec, self.site, mid)
        return [m - SIDEREAL_DAY, m, m + SIDEREAL_DAY]

    def meridian_near(self, t: Target, jd: float) -> float:
        return sky.target_meridian(t.ra, t.dec, self.site, jd)

    @property
    def flex_lead(self) -> float:
        """Minutes before the meridian a flexible flip-at-start block starts: flip_lead_min; with a late flip (1.6.0)
        less, since the mount flips that much later anyway and the frames before the flip carry no weight."""
        return max(FLIP_BEFORE_MIN, float(self.o["flip_lead_min"]) - self.site.flip_delay())

    @property
    def gem(self) -> bool:
        return (self.site.mount or "GEM").lower() != "altaz"

    # -- the build --
    def build(self) -> NightPlan:
        site, plan = self.site, self.plan
        plan.built = datetime.now(timezone.utc).isoformat(timespec="seconds")
        iso = self.d.isoformat()
        enabled = [t for t in self.targets if (t.enabled or t.id in self.prefer) and t.id not in self.removed
                   and t.for_night(iso)]
        if not site.complete():
            plan.notes.append("✖ Site not set up (latitude, longitude and time zone are needed)")
            for t in enabled:
                self.didnt_fit(t, "site not set up", with_next=False)
            self._keep_locked_without_sky("site not set up")
            return plan
        if not sky.zone_ok(site.tz):
            plan.notes.append(f"✖ Time zone '{site.tz}' not available; times shown in UTC")
        info = sky.night_info(self.d, site)
        self.info = info
        plan.dusk, plan.dawn = info["dusk"], info["dawn"]
        plan.civil_dusk, plan.civil_dawn = info["civil_dusk"], info["civil_dawn"]
        plan.nautical_dusk, plan.nautical_dawn = info["nautical_dusk"], info["nautical_dawn"]
        plan.moon_illum, plan.moonrise, plan.moonset = info["moon_illum"], info["moonrise"], info["moonset"]
        if self.weather:
            plan.weather = self.weather
        if not info["dark_ok"]:
            plan.notes.append(no_dark_note(info.get("darkest_sun_alt"), site.sun_alt))
            for t in enabled:
                self.didnt_fit(t, "no dark time tonight")
            self._keep_locked_without_sky("no dark time tonight")
            return plan
        self.dusk, self.dawn = info["dusk"], info["dawn"]
        # Baselines may run into nautical twilight (Sun ≤ −12°) when planning uses a darker limit.
        if site.sun_alt < sky.NAUTICAL and info["nautical_dusk"] is not None:
            self.base_lo, self.base_hi = info["nautical_dusk"], info["nautical_dawn"]
        else:
            self.base_lo, self.base_hi = self.dusk, self.dawn
        g0 = math.floor(min(self.base_lo, self.dusk) * 1440.0) / 1440.0
        g1 = math.ceil(max(self.base_hi, self.dawn) * 1440.0) / 1440.0
        n = int(round((g1 - g0) * 1440.0)) + 1
        self.grid = g0 + np.arange(n) * MIN
        focus = float(self.o["overhead_focus_min"]) * MIN
        self.flex_dark = (self.grid >= self.dusk + focus - EPS) & (self.grid + MIN <= self.dawn + EPS)
        self.moon_up = np.asarray(sky.moon_alt_at(site, self.grid), dtype=float) > 0.0
        self.dew = None
        if self.weather and self.weather.get("dew_onset"):
            self.dew = float(self.weather["dew_onset"])
            # no night-wide line (John 27 Dec 2026): the weather strip and the night's line show it; a block it
            # reaches says so itself

        by_id = {t.id: t for t in self.targets}
        self._place_locked(by_id)
        no_pos = [t for t in enabled if t.id not in self.done_ids and (t.ra is None or t.dec is None)]
        for t in no_pos:
            self.didnt_fit(t, "no position (RA/Dec missing)", with_next=False)
            self.done_ids.add(t.id)
        todo = [t for t in enabled if t.id not in self.done_ids]
        if self.prefer_first:
            for tid in self.prefer:
                pick = [t for t in todo if t.id == tid]
                (self._place_fixed if pick and _is_fixed(pick[0]) else self._place_flexible)(pick)
            todo = [t for t in todo if t.id not in self.done_ids]
        self._place_fixed([t for t in todo if _is_fixed(t)])
        self._place_flexible([t for t in todo if not _is_fixed(t)])
        self._finish()
        return plan

    def _keep_locked_without_sky(self, why: str):
        for b in self.locked:
            b = Block.from_dict(b.to_dict())
            text = f"⚠ {why[0].upper() + why[1:]}"
            if text not in b.cautions:
                b.cautions = list(b.cautions) + [text]
            self.plan.blocks.append(b.to_dict())
        self.plan.blocks.sort(key=lambda x: x["start"])

    # 1. locked ----------------------------------------------------------------------------------------------------
    def _place_locked(self, by_id):
        for b in sorted(self.locked, key=lambda x: x.start):
            b = Block.from_dict(b.to_dict())
            t = by_id.get(b.target_id)
            p = _P(tg=t, tid=b.target_id, name=b.name or (t.name if t else "?"), kind="locked", start=b.start,
                   end=b.end, block=b)
            if b.end <= b.start:
                p.cautions.append("⚠ Ends before it starts: check the times")
            if b.t1 is not None and b.t4 is not None:
                p.c_lo, p.c_hi = b.t1, b.t4
            for q in self.placed:
                if q.start < p.end and p.start < q.end:
                    p.cautions.append(f"⚠ Overlaps your block {q.name} ({self.hh(q.start)}–{self.hh(q.end)})")
            if t is None:
                p.cautions.append("This target is no longer in your list")
            elif not t.enabled and t.id not in self.prefer:
                p.cautions.append("This target is not ticked to plan")
            marked = (b.status or "planned") != "planned"     # a record of what happened: no planning cautions
            if t is not None and t.ra is not None and not marked:
                jd = np.linspace(b.start, b.end, max(3, int(b.minutes() / 2) + 1))
                up = sky.up_mask(t.ra, t.dec, self.site, jd, _rule_min_alt(t))
                if not np.all(up):
                    bad = jd[~up]
                    a_, z_ = self.hh(bad[0]), self.hh(bad[-1])
                    p.cautions.append(f"⚠ Below your limits {a_}–{z_}" if a_ != z_ else
                                      f"⚠ Below your limits at {a_}")       # review R4 (seen): never "00:52–00:52"
                if b.start < self.base_lo - EPS or b.end > self.base_hi + EPS:
                    p.cautions.append(f"⚠ Outside the darkness (dark {self.hh(self.dusk)}–{self.hh(self.dawn)})")
                for bo in events.blackouts(t, b.start, b.end):
                    p.cautions.append(f"⚠ Inside a blackout: {bo['reason']} {self.hh(bo['start'])}–"
                                      f"{self.hh(bo['end'])}")
            self.placed.append(p)
            # every kept block (locked, set by you, or marked Done / Partial / Clouded out) settles its target for
            # tonight: a Clouded-out / Partial target goes back to the pool for LATER nights, not again tonight
            # (re-planning it here duplicated it on every rebuild of a marked night)
            self.done_ids.add(b.target_id)

    # 2. fixed-time targets ----------------------------------------------------------------------------------------
    def _fixed_candidates(self, t: Target) -> tuple[list[_P], str]:
        """Every feasible window of this target tonight (best first), or [] and the reason."""
        j0, j1 = self.grid[0], self.grid[-1]
        o = self.o
        trim = float(o["baseline_trim_min"]) * MIN
        if t.kind == "transit":
            pl = t.planet_obj()
            if not pl or not pl.ok():
                return [], "no ephemeris (period, mid-time and duration are needed)"
            evs = [e for e in events.transit_events(pl, t.ra, t.dec, j0, j1)
                   if e["t4"] > self.base_lo and e["t1"] < self.base_hi]
            if not evs:
                return [], "no transit tonight"
            want = float(o["baseline_min"]) * MIN
        else:
            el = t.elements_obj()
            evs = [e for e in events.variable_events(el, t.ra, t.dec, j0, j1)]
            if not evs:
                return [], f"no timed {'minimum' if (el.epoch_kind or '') == 'min' else 'maximum'} tonight"
            want = float(el.event_halfwidth_min or 60.0) * MIN
        a = self.arr(t)
        up = a["up"]
        moon_lim, moon_words = self.moon_limit(t)
        out, reasons = [], []
        for e in evs:
            if t.kind == "transit":
                c_lo, c_hi = e["t1"], e["t4"]
                min_side = trim
                label = f"transit {self.hh(c_lo)}–{self.hh(c_hi)}"
            else:
                c_lo = c_hi = e["t"]
                min_side = want / 2.0
                label = f"{e['kind']} at {self.hh(c_lo)}"
            if c_lo < self.dusk - EPS or c_hi > self.dawn + EPS:
                reasons.append(f"{label} not all in the darkness ({self.hh(self.dusk)}–{self.hh(self.dawn)})")
                continue
            i_lo, i_hi = self.idx(c_lo), self.idx(c_hi)
            if not np.all(up[max(0, i_lo):i_hi + 1]):
                k = max(0, i_lo) + int(np.argmin(up[max(0, i_lo):i_hi + 1]))
                reasons.append(f"{label} below your limits (altitude {a['alt'][k]:.0f}° at {self.hh(self.grid[k])}; "
                               f"limit {a['lim'][k]:.0f}°)")
                continue
            if moon_lim is not None:
                sl = slice(max(0, i_lo), i_hi + 1)
                near = (a["moon"][sl] < moon_lim) & self.moon_up[sl]
                if np.any(near):
                    reasons.append(f"Moon too close during the {label} ({np.min(a['moon'][sl][near]):.0f}°; "
                                   f"{moon_words})")
                    continue
            blk = [b for b in events.blackouts(t, c_lo - min_side, c_hi + min_side)]
            if blk:
                reasons.append(f"blacked out ({blk[0]['reason']})")
                continue
            # the up-run around the core, inside the baseline twilight limits
            run = [r for r in _runs(up & (self.grid >= self.base_lo - EPS) & (self.grid <= self.base_hi + EPS))
                   if r[0] <= i_lo and r[1] > i_hi]
            r0, r1 = (self.grid[run[0][0]], self.grid[run[0][1] - 1]) if run else (c_lo, c_hi)
            lo = max(c_lo - want, r0, self.base_lo)
            hi = min(c_hi + want, r1, self.base_hi)
            p = _P(tg=t, tid=t.id, name=t.name, kind="transit" if t.kind == "transit" else "event",
                   start=lo, end=hi, c_lo=c_lo, c_hi=c_hi, min_pre=min_side, min_post=min_side, ev=e)
            if c_lo - lo < min_side - EPS or hi - c_hi < min_side - EPS:
                short = "before ingress" if c_lo - lo < min_side - EPS else "after egress"
                if t.kind != "transit":
                    short = "before the event" if c_lo - lo < min_side - EPS else "after the event"
                got = (c_lo - lo) if "before" in short else (hi - c_hi)
                why = "twilight" if (lo <= self.base_lo + EPS or hi >= self.base_hi - EPS) else "your limits"
                reasons.append(f"{label}: only {got * 1440:.0f} min {short} ({why}); needs ≥ "
                               f"{min_side * 1440:.0f}")
                continue
            if self.gem:
                self._meridian_adjust(p, up)
            out.append(p)
        if not out:
            return [], (reasons[0] if reasons else "no event tonight")
        # best first: lowest mean airmass over the core
        out.sort(key=lambda q: float(np.nanmean(a["x"][self.idx(q.c_lo):self.idx(q.c_hi) + 1])))
        return out, ""

    def _meridian_adjust(self, p: _P, up: np.ndarray):
        """GEM: keep a fixed window from starting just after the meridian and from flipping in a baseline when a
        small trim avoids it (the plan doc's K2-29 b: "stop by 03:38 at the latest")."""
        t = p.tg
        lead = float(self.o["flip_lead_min"]) * MIN
        settle = float(self.o["flip_settle_min"]) * MIN
        margin = float(self.site.past_meridian_min or 0.0) * MIN
        late = self.site.flip_delay() * MIN                  # 1.6.0: the flip comes this long after the meridian
        for m in self.meridians(t):
            # meridian in the block (after-egress baseline, or the transit itself with a wide margin): end inside
            # the tracking margin when egress + the minimum baseline still fits there — no flip at all
            if p.start < m < p.end and p.end - m > margin and p.c_hi + p.min_post <= m + margin + EPS:
                # a 2-minute safety margin when the baseline allows it, else right up to the margin
                p.end = max(m + margin - 2 * MIN, p.c_hi + p.min_post)
            # meridian in the before-ingress baseline: start flip_lead before it (pre-flip frames are dropped)
            if p.start < m < p.c_lo:
                if p.c_lo - (m + late + settle) >= p.min_pre - EPS:
                    s_new = m - lead
                    if s_new >= p.start:
                        p.start = s_new
                    elif m - p.start < FLIP_BEFORE_MIN * MIN:
                        # starting a few minutes before the meridian leaves no time to settle: start earlier
                        i, j = self.idx(s_new), self.idx(p.start)
                        if s_new >= self.base_lo - EPS and i >= 0 and np.all(up[i:j + 1]):
                            p.start = s_new
                elif m + late < p.c_lo and p.end - m > margin + EPS:
                    p.cautions.append(f"⚠ Meridian flip only {(p.c_lo - m - late) * 1440:.0f} min before the event "
                                      f"({self.hh(m + late)})")
            # start within an hour after the meridian: move it before the meridian, or later if that cannot be
            if 0.0 <= p.start - m < FLIP_AFTER_MIN * MIN:
                s_new = m - lead
                i = self.idx(s_new)
                j = self.idx(p.start)
                if s_new >= self.base_lo - EPS and i >= 0 and np.all(up[i:j + 1]):
                    p.start = s_new
                elif p.c_lo - (m + FLIP_AFTER_MIN * MIN) >= p.min_pre - EPS:
                    p.start = m + FLIP_AFTER_MIN * MIN
                else:
                    p.fallback_flip = True

    def _rank_key(self, t: Target, rare: dict) -> tuple:
        days = rare.get(t.id, 0)
        return (0 if t.id in self.prefer else 1, PRIORITY_RANK.get(t.priority, 1), -days, -_snr(t), t.name)

    def _place_fixed(self, fixed: list[Target]):
        cands = {}
        for t in fixed:
            lst, why = self._fixed_candidates(t)
            if not lst:
                self.didnt_fit(t, why)
                self.done_ids.add(t.id)
                continue
            cands[t.id] = (t, lst)
        # rarity only matters for targets whose windows touch another's
        rare = {}
        ids = list(cands)
        for i, a in enumerate(ids):
            for b in ids[i + 1:]:
                if any(self._overlap(p, q) for p in cands[a][1] for q in cands[b][1]):
                    for x in (a, b):
                        if x not in rare:
                            nd = self.next_chance(cands[x][0])
                            rare[x] = (nd - self.d).days if nd else SEARCH_NIGHTS + 1
        order = sorted(cands.values(), key=lambda tl: self._rank_key(tl[0], rare))
        for t, lst in order:
            loser_of = None
            for c in lst:
                ok, blocker = self._try_fit(c)
                if ok:
                    self.placed.append(c)
                    break
                loser_of = loser_of or blocker
            else:
                if loser_of is not None and loser_of.kind == "locked":
                    why = f"collides with your locked block {loser_of.name}"
                else:
                    why = f"collides with {loser_of.name if loser_of else 'another block'}"
                pick = self._room_beside_locked(lst)
                if not pick and "your locked block" not in why:
                    why += "; your own blocks leave it no room either"
                self.didnt_fit(t, why, pick=pick, blocker=loser_of.tid if loser_of else "",
                             windows=[(c.c_lo - c.min_pre, c.c_hi + c.min_post) for c in lst])
            self.done_ids.add(t.id)

    def _room_beside_locked(self, cands: list[_P]) -> bool:
        """Would one of these windows fit if only your own (locked) blocks were on the night? Then "Plan this
        instead" can help; otherwise it cannot (1.6.0)."""
        kept, self.placed = self.placed, [p for p in self.placed if p.kind == "locked"]
        try:
            return any(self._try_fit(replace(c, trimmed_by=list(c.trimmed_by)))[0] for c in cands)
        finally:
            self.placed = kept

    def _overlap(self, p: _P, q: _P) -> bool:
        g = self.gap(p.tg, q.tg)
        return p.start < q.end + g and q.start < p.end + g

    @staticmethod
    def _split(space: float, a: float, b: float, min_a: float, min_b: float) -> tuple[float, float]:
        """Share `space` between two baselines that want a and b, keeping at least min_a and min_b."""
        if a + b <= space:
            return a, b
        x = min(a, max(space / 2.0, space - b))
        x = max(x, min_a)
        x = min(x, space - min_b)
        return x, min(b, space - x)

    def _bad_start_meridian(self, t: Target, s: float) -> float | None:
        """GEM: the meridian a start at s sits too close to (FLIP_BEFORE_MIN before … FLIP_AFTER_MIN after)."""
        if not self.gem or t is None:
            return None
        for m in self.meridians(t):
            if -FLIP_BEFORE_MIN * MIN < s - m < FLIP_AFTER_MIN * MIN:
                return m
        return None

    def _flip_start(self, q: _P, s: float, earliest: float) -> float:
        """A start for fixed block q (wanted: s; not before `earliest`) that obeys the flip rule: flip_lead
        before the meridian (pre-flip frames dropped, so the baseline after the flip must still be ≥ the minimum),
        else an hour after it; s unchanged when neither works."""
        m = self._bad_start_meridian(q.tg, s)
        if m is None:
            return s
        lead = float(self.o["flip_lead_min"]) * MIN
        settle = (float(self.o["flip_settle_min"]) + self.site.flip_delay()) * MIN
        s1 = m - lead
        if s1 >= max(earliest, self.base_lo) - EPS and q.c_lo - (m + settle) >= q.min_pre - EPS:
            i, j = self.idx(s1), self.idx(s)
            if i >= 0 and np.all(self.arr(q.tg)["up"][i:j + 1]):
                return s1
        s2 = m + FLIP_AFTER_MIN * MIN
        if q.c_lo - s2 >= q.min_pre - EPS:
            return s2
        return s

    def _try_fit(self, c: _P) -> tuple[bool, _P | None]:
        """Fit candidate c among the placed blocks, trimming baselines (c's and other fixed blocks') toward their
        minimum. Commits trims only on success. Returns (ok, the block it collides with)."""
        new = {id(p): [p.start, p.end] for p in self.placed}
        cs, ce = c.start, c.end
        c_mid = 0.5 * (c.c_lo + c.c_hi)
        for p in sorted(self.placed, key=lambda q: q.start):
            ps, pe = new[id(p)]
            g_pc, g_cp = self.gap(p.tg, c.tg), self.gap(c.tg, p.tg)
            if pe + g_pc <= cs + EPS or ce + g_cp <= ps + EPS:
                continue
            p_mid = 0.5 * (p.c_lo + p.c_hi) if p.c_lo is not None else 0.5 * (ps + pe)
            if p_mid <= c_mid:                        # p before c
                p_fix_end = (p.c_hi + p.min_post) if p.trimmable else pe
                if p_fix_end + g_pc > c.c_lo - c.min_pre + EPS:
                    return False, p
                if p.trimmable:
                    space = c.c_lo - p.c_hi - g_pc
                    post, pre = self._split(space, pe - p.c_hi, c.c_lo - cs, p.min_post, c.min_pre)
                    s_new = c.c_lo - pre
                    s_flip = self._flip_start(c, s_new, p.c_hi + p.min_post + g_pc)
                    if s_flip != s_new:               # the later block obeys the flip rule; p gives way
                        cs = s_flip
                        new[id(p)][1] = min(pe, s_flip - g_pc)
                    else:
                        new[id(p)][1] = p.c_hi + post
                        cs = s_new
                else:
                    cs = max(cs, pe + g_pc)
                    cs = self._flip_start(c, cs, pe + g_pc)
            else:                                     # p after c
                p_fix_start = (p.c_lo - p.min_pre) if p.trimmable else ps
                if c.c_hi + c.min_post + g_cp > p_fix_start + EPS:
                    return False, p
                if p.trimmable:
                    space = p.c_lo - c.c_hi - g_cp
                    post, pre = self._split(space, ce - c.c_hi, p.c_lo - ps, c.min_post, p.min_pre)
                    s_new = p.c_lo - pre
                    s_flip = self._flip_start(p, s_new, c.c_hi + c.min_post + g_cp)
                    if s_flip != s_new:
                        new[id(p)][0] = s_flip
                        ce = min(ce, s_flip - g_cp)
                    else:
                        ce = c.c_hi + post
                        new[id(p)][0] = s_new
                else:
                    ce = min(ce, ps - g_cp)
            if ce - c.c_hi < c.min_post - EPS or c.c_lo - cs < c.min_pre - EPS:
                return False, p
        # final check: nothing overlaps after all the trims
        for p in self.placed:
            ps, pe = new[id(p)]
            if ps < ce + self.gap(c.tg, p.tg) - EPS and cs < pe + self.gap(p.tg, c.tg) - EPS:
                return False, p
        for p in self.placed:
            ps, pe = new[id(p)]
            if (ps, pe) != (p.start, p.end):
                p.start, p.end = ps, pe
                p.trimmed_by.append(c.name)
        if (cs, ce) != (c.start, c.end):
            others = [p.name for p in self.placed if p.start < ce + 30 * MIN and cs < p.end + 30 * MIN]
            c.trimmed_by.extend(others[:1] or ["another block"])
        c.start, c.end = cs, ce
        return True, None

    # 3. flexible targets ------------------------------------------------------------------------------------------
    def _week_count(self, t: Target) -> int:
        monday = self.d - timedelta(days=self.d.weekday())
        dates = set()
        for r in self.history:
            if r.get("target_id") != t.id:
                continue
            try:
                rd = date.fromisoformat(str(r.get("date") or ""))
            except (TypeError, ValueError):
                continue
            st = r.get("status")
            if monday <= rd < self.d and (st == "done" or (st == "planned" and r.get("scheduled"))):
                dates.add(rd)
        return len(dates)

    def _behind(self, t: Target) -> bool:
        """A campaign is behind its weekly goal (week = Mon–Sun, counting Done nights and nights planned earlier
        in this schedule) when it cannot reach the goal without tonight, or when it is behind an even pace:
        count < ceil(goal × (nights of the week so far, tonight included) / 7). So a goal of 1 is behind from
        Monday until it has a night, a goal of 2 from Monday until one night and from Thursday until two."""
        if t.kind != "campaign" or not t.goal_per_week:
            return False
        goal = int(t.goal_per_week)
        count = self._week_count(t)
        if count >= goal:
            return False
        remaining = 7 - self.d.weekday()            # tonight through Sunday night
        return goal - count >= remaining or count < math.ceil(goal * (self.d.weekday() + 1) / 7.0)

    def _goal_unmet(self, t: Target) -> bool:
        return t.kind == "campaign" and bool(t.goal_per_week) and self._week_count(t) < int(t.goal_per_week)

    def _flex_mask(self, t: Target) -> tuple[np.ndarray, str, list]:
        """Where t may be observed tonight (before occupancy), the reason when nowhere, and its blackouts."""
        a = self.arr(t)
        need = int(math.ceil(float(t.min_block_min or 45.0)))

        def longest(m):
            return max((r1 - r0 for r0, r1 in _runs(m)), default=0)

        m = self.flex_dark & a["up"]
        if longest(m) < need:
            up_min = int(np.sum(m))
            dark = self.flex_dark
            if up_min == 0:
                hi = float(np.max(a["alt"][dark])) if np.any(dark) else float("nan")
                k = int(np.argmax(np.where(dark, a["alt"], -99.0)))
                return m, (f"below your limits all night (highest {hi:.0f}°; limit {a['lim'][k]:.0f}° there)"), []
            return m, f"up only {longest(m)} min in a row in the dark (needs {need})", []
        moon_lim, moon_words = self.moon_limit(t)
        if moon_lim is not None:
            m2 = m & ((a["moon"] >= moon_lim) | ~self.moon_up)
            if longest(m2) < need:
                best = float(np.max(a["moon"][m])) if np.any(m) else 0.0
                return m2, f"Moon too close ({best:.0f}° at best; {moon_words})", []
            m = m2
        for r in t.rules_obj():
            if r.kind == "window":
                w = events.clock_window(r, self.d, self.tz)
                if w:
                    m2 = m & (self.grid >= w[0] - EPS) & (self.grid + MIN <= w[1] + EPS)
                    if longest(m2) < need:
                        return m2, f"not up long enough inside its window {r.value}", []
                    m = m2
        bos = events.blackouts(t, self.grid[0], self.grid[-1])
        if bos:
            m2 = m.copy()
            for bo in bos:
                m2 &= ~((self.grid + MIN > bo["start"] + EPS) & (self.grid < bo["end"] - EPS))
            if longest(m2) < need:
                bo = bos[0]
                return m2, (f"blacked out ({_short_planet(bo['reason'].replace(' transits', ''))} transit "
                            f"{self.hh(bo['start'])}–{self.hh(bo['end'])})"), bos
            m = m2
        if self.dew is not None and self.o.get("dew_sensitive_end"):
            # 1.6.0 (John 24 Dec): dew that leaves no useful block before it no longer drops the target for the whole
            # night: it is planned without the cut, and its block carries the ⚠ dew caution
            m2 = m & (self.grid + MIN <= self.dew + EPS)
            if longest(m2) >= need:
                self.uncut[t.id] = m                # ... nor when the other blocks take the room before the dew
                m = m2
        return m, "", bos

    def _place_flexible(self, flex: list[Target]):
        info = []
        for t in flex:
            m, why, bos = self._flex_mask(t)
            if why:
                self.didnt_fit(t, why)
                self.done_ids.add(t.id)
                continue
            rank = PRIORITY_RANK.get(t.priority, 1)
            behind = self._behind(t)
            if behind:
                rank -= 1
            # same priority: a campaign with an unmet weekly goal goes before targets without one
            info.append(((0 if t.id in self.prefer else 1, rank, 0 if behind else 1,
                          0 if self._goal_unmet(t) else 1, int(np.sum(m)), t.name), t, m, bos, rank))
        info.sort(key=lambda x: x[0])
        missed = []
        for _key, t, m, bos, rank in info:
            p = self._place_one_flex(t, m)
            if p is None:
                missed.append((t, m, bos, rank))
            else:
                self._accept_flex(p, t, bos, rank)
            self.done_ids.add(t.id)
        # second pass: a campaign behind its weekly goal that got nothing may take time from same- or
        # lower-priority flexible blocks longer than their minimum (they shrink toward min_block_min); any-time
        # variables and campaigns on pace never shrink others (they go to Didn't fit)
        for t, m, bos, rank in missed:
            if t.id in self.uncut:                  # room only after the dew onset: planned there, with the ⚠
                m = self.uncut[t.id]
                p = self._place_one_flex(t, m)
                if p is not None:
                    self._accept_flex(p, t, bos, rank)
                    continue
            # "Shorten for goals only" (John, 22 Oct): only a campaign behind its weekly goal may shrink others
            p = self._squeeze_for(t, m, rank) if self._behind(t) else None
            if p is not None:
                self._accept_flex(p, t, bos, rank)
                continue
            need = int(math.ceil(float(t.min_block_min or 45.0)))
            free = m & self._free_mask(t)
            longest = max((r1 - r0 for r0, r1 in _runs(free)), default=0)
            alone = m & self._free_mask(t, locked_only=True)
            pick = max((r1 - r0 for r0, r1 in _runs(alone)), default=0) >= need
            # 1.6.0 (John 24 Dec): the slew (and refocus) beside the other blocks is taken off, so this is less than
            # the Free time box says: said here
            self.didnt_fit(t, f"no free stretch of {need} min left tonight (longest {longest} min, after slewing "
                              "and focusing)" + ("" if pick else "; your own blocks leave it no room"),
                           pick=pick, need=need,
                           windows=[(float(self.grid[a]), float(self.grid[b - 1]) + MIN) for a, b in _runs(m)
                                    if b - a >= need])

    def _accept_flex(self, p: _P, t: Target, bos: list, rank: int):
        if self._behind(t):
            p.notes.append(f"Behind its weekly goal ({self._week_count(t)} of {t.goal_per_week} so far): "
                           f"moved up one priority level")
        p.ev = {"blackouts": bos}
        p.rank = rank
        self.placed.append(p)

    def _squeeze_for(self, x: Target, mask: np.ndarray, rank: int) -> _P | None:
        """Shrink one placed flexible block (same or lower priority, longer than its minimum) so x fits."""
        x_need = float(x.min_block_min or 45.0)
        peers = [p for p in self.placed if p.kind == "flex" and getattr(p, "rank", 1) >= rank]
        peers.sort(key=lambda p: -(p.end - p.start))
        for p in peers:
            p_min = min(float(p.tg.min_block_min or 45.0), float(p.tg.block_min or 120.0)) * MIN
            if (p.end - p.start) - p_min < x_need * MIN - EPS:
                continue
            orig = (p.start, p.end)
            for var in ((orig[0], orig[0] + p_min), (orig[1] - p_min, orig[1])):
                if var[0] != orig[0] and self._bad_start_meridian(p.tg, var[0]) is not None:
                    continue
                p.start, p.end = var
                q = self._best_flex(x, mask)
                p.start, p.end = orig
                if q is None:
                    continue
                lo, hi = orig
                if q.start >= var[1]:
                    hi = min(hi, q.start - self.gap(p.tg, x))
                else:
                    lo = max(lo, q.end + self.gap(x, p.tg))
                if hi - lo < p_min - EPS:
                    continue
                if lo != orig[0] and self._bad_start_meridian(p.tg, lo) is not None:
                    continue
                p.start, p.end = lo, hi
                p.notes.append(f"Shortened to make room for {x.name}")
                return q
        return None

    def _free_mask(self, t: Target, locked_only: bool = False) -> np.ndarray:
        free = np.ones(len(self.grid), dtype=bool)
        for p in self.placed:
            if locked_only and p.kind != "locked":
                continue
            g_before = self.gap(t, p.tg)     # t then p
            g_after = self.gap(p.tg, t)      # p then t
            free &= ~((self.grid > p.start - g_before - MIN + 1e-7) & (self.grid < p.end + g_after - 1e-7))
        return free

    def _ideal_start(self, t: Target) -> float:
        lead = self.flex_lead
        want = float(t.block_min or 120.0)
        mid = 0.5 * (self.dusk + self.dawn)
        m_ideal = min(self.meridians(t), key=lambda m: abs(m - mid))
        return m_ideal - (lead * MIN if self.gem else want / 2.0 * MIN)

    def _place_one_flex(self, t: Target, mask: np.ndarray) -> _P | None:
        """_best_flex, plus (GEM) the nudge: when an earlier flexible block's end keeps t from starting before its
        meridian, that block may end up to NUDGE_MAX_MIN early (never under its minimum) if that is cheaper
        overall (the lost minutes count at LOST_MIN_WEIGHT)."""
        p, cost = self._best_flex(t, mask, with_cost=True)
        if p is None or not self.gem:
            return p
        margin = float(self.site.past_meridian_min or 0.0) * MIN
        if not any(p.start < m < p.end and p.end - m > margin for m in self.meridians(t)):
            return p                                   # no flip in it (the whole block before the meridian)
        ideal = self._ideal_start(t)
        if p.start <= ideal + EPS:
            return p
        for a in sorted((q for q in self.placed if q.kind == "flex"), key=lambda q: q.end):
            g = self.gap(a.tg, t)
            if not (a.start < ideal < a.end + g + MIN):
                continue
            new_end = ideal - g
            a_min = min(float(a.tg.min_block_min or 45.0), float(a.tg.block_min or 120.0)) * MIN
            lost = (a.end - new_end) * 1440.0
            if lost < 0.5 or new_end - a.start < a_min - EPS or lost > NUDGE_MAX_MIN + 1e-6:
                continue
            old = a.end
            a.end = new_end
            q, c2 = self._best_flex(t, mask, with_cost=True)
            if q is not None and c2 + LOST_MIN_WEIGHT * lost < cost:
                a.notes.append(f"Ends {lost:.0f} min early so {t.name} can start before its meridian")
                a.dew_cut = False
                return q
            a.end = old
        return p

    def _best_flex(self, t: Target, mask: np.ndarray, with_cost: bool = False):
        ok = mask & self._free_mask(t)
        a = self.arr(t)
        want = int(round(float(t.block_min or 120.0)))
        need = int(math.ceil(float(t.min_block_min or 45.0)))
        need = min(need, want)
        lead = self.flex_lead
        settle = float(self.o["flip_settle_min"])
        margin = float(self.site.past_meridian_min or 0.0)
        mers = self.meridians(t)
        mid = 0.5 * (self.dusk + self.dawn)
        m_ideal = min(mers, key=lambda m: abs(m - mid))
        ideal = m_ideal - (lead * MIN if self.gem else want / 2.0 * MIN)
        xs = np.concatenate([[0.0], np.cumsum(np.nan_to_num(a["x"], nan=9.0))])
        g = self.grid
        cands, fallback = [], []
        for i0, i1 in _runs(ok):
            if i1 - i0 < need:
                continue
            for s in range(i0, i1 - need + 1):
                L = min(want, i1 - s)
                ts, te = g[s], g[s] + L * MIN
                usable = float(L)
                bad_start = False
                midflip = False
                if self.gem:
                    for m in mers:
                        dm = (ts - m) * 1440.0
                        if -FLIP_BEFORE_MIN < dm < FLIP_AFTER_MIN:
                            bad_start = True
                        if ts < m < te and (te - m) * 1440.0 > margin:
                            usable -= settle
                            if (m - ts) * 1440.0 > lead + 10.0:
                                midflip = True          # not the flip-at-start: a flip in the middle of the run
                meanx = (xs[s + L] - xs[s]) / L
                row = (s, L, usable, meanx, midflip)
                (fallback if bad_start else cands).append(row)
        pool = cands or fallback
        if not pool:
            return (None, None) if with_cost else None
        noflip = False
        if self.gem:
            # a second ideal (fix list 24, John 29 Oct): the WHOLE block before the meridian, ending inside the
            # tracking margin (no flip, no settle, no dropped frames). It wins whenever a full-length block fits in
            # the dark before the meridian; otherwise the flip goes at the start (flip_lead before the meridian).
            # Only a FULL block counts (1.3.0): a room shorter than the wanted block never makes a short no-flip run
            # beat the flip-at-start placement.
            before = m_ideal + margin * MIN - want * MIN
            whole = [r for r in pool if r[1] >= want
                     and g[r[0]] + r[1] * MIN <= m_ideal + margin * MIN + EPS
                     and not any(g[r[0]] < m < g[r[0]] + r[1] * MIN and (g[r[0]] + r[1] * MIN - m) * 1440.0 > margin
                                 for m in mers)]
            if whole and t.id not in self.flip_at_start:
                ideal = before
                noflip = True

        def cost(r):     # absolute, so costs of different free layouts compare (the nudge)
            return (abs(g[r[0]] - ideal) * 1440.0 + LOST_MIN_WEIGHT * (want - r[2]) + AIRMASS_WEIGHT * r[3]
                    + (MIDFLIP_COST_MIN if r[4] else 0.0) + (1000.0 if not cands else 0.0))

        best = min(pool, key=lambda r: (cost(r), r[0]))
        s, L = best[0], best[1]
        p = _P(tg=t, tid=t.id, name=t.name, kind="flex", start=g[s], end=g[s] + L * MIN)
        p.noflip_ideal = noflip
        p.fallback_flip = not cands
        if self.dew is not None and self.o.get("dew_sensitive_end") and abs(p.end - self.dew) <= 2 * MIN:
            p.dew_cut = True
        return (p, cost(best)) if with_cost else p

    # 4. finishing --------------------------------------------------------------------------------------------------
    def _finish(self):
        plan = self.plan
        defocus_names = []
        blocks = []
        for p in sorted(self.placed, key=lambda q: q.start):
            b = self._make_block(p)
            blocks.append(b)
            if _defocused(p.tg):
                defocus_names.append(p.name)
        plan.blocks = [b.to_dict() for b in blocks]
        plan.free = free_gaps(blocks, self.dusk, self.dawn, float(self.o["min_gap_report_min"]))
        plan.flats, plan.darks = flats_darks(blocks, defocus_names, self.o)

    def _make_block(self, p: _P) -> Block:
        t, o, site = p.tg, self.o, self.site
        if p.kind == "locked":
            b = p.block
            b.cautions = [c for c in (b.cautions or []) if not c.startswith(("⚠", "✖"))]
            b.notes = []
        else:
            b = Block(target_id=t.id, name=t.name, mode=t.mode, kind=t.kind, fixed=p.kind in ("transit", "event"))
        b.start, b.end = float(p.start), float(p.end)
        cautions = list(b.cautions) + p.cautions
        notes: list[str] = []
        if t is None or t.ra is None:
            b.cautions = cautions
            b.notes = notes
            return b
        b.mode, b.kind = t.mode, t.kind
        b.ra, b.dec = t.ra, t.dec
        minutes = max(1e-6, (b.end - b.start) * 1440.0)
        jd = np.linspace(b.start, b.end, max(3, int(minutes / 2) + 1))
        alt = np.asarray(sky.target_alt(t.ra, t.dec, site, jd), dtype=float)
        x = _airmass(alt)
        b.alt_start, b.alt_end = float(alt[0]), float(alt[-1])
        b.alt_min, b.alt_max = float(alt.min()), float(alt.max())
        b.airmass_start, b.airmass_end = float(x[0]), float(x[-1])
        b.airmass_best = float(np.min(x))
        b.moon_sep = float(np.min(sky.target_moon_sep(t.ra, t.dec, jd)))
        mid = 0.5 * (b.start + b.end)
        m = self.meridian_near(t, mid)
        b.meridian = float(m)

        # the event itself
        base_i = None
        ev = p.ev if p.kind in ("transit", "event") else None
        if p.kind == "locked" and b.t1 is not None:
            ev = {"t1": b.t1, "tc": b.tc, "t4": b.t4, "sigma_min": b.tc_sigma_min}
        if t.kind == "transit" and ev and "t1" in ev:
            b.t1, b.tc, b.t4 = ev["t1"], ev["tc"], ev["t4"]
            b.tc_sigma_min = ev.get("sigma_min")
            s = f"Ingress {self.hh(b.t1)}, mid {self.hh(b.tc)}, egress {self.hh(b.t4)}"
            if b.tc_sigma_min is not None:
                s += f" (±{max(1, int(round(b.tc_sigma_min)))} min)"
            notes.append(s)
            base_i = len(notes)
            notes.append(f"Baseline {max(0.0, (b.t1 - b.start) * 1440):.0f} min before ingress, "
                         f"{max(0.0, (b.end - b.t4) * 1440):.0f} min after egress")
            if b.tc_sigma_min is not None and b.tc_sigma_min > float(o["tc_sigma_warn_min"]):
                # Fable S-7: information, unless the uncertainty is longer than the shorter baseline: then the
                # block may miss ingress or egress, which needs the user (lengthen the block, or skip it)
                base = min(max(0.0, (b.t1 - b.start) * 1440), max(0.0, (b.end - b.t4) * 1440))
                if b.tc_sigma_min > base:
                    cautions.append(f"⚠ Mid-time uncertain by ± {b.tc_sigma_min:.0f} min, longer than the "
                                    f"{base:.0f} min baseline: the block may miss ingress or egress (Edit times… "
                                    "to lengthen it, or skip it)")
                else:
                    cautions.append(f"Ephemeris uncertain: mid-time ± {b.tc_sigma_min:.0f} min")
        elif p.kind == "event" and ev:
            word = "Minimum" if ev.get("kind") == "min" else "Maximum"
            notes.append(f"{word} at {self.hh(ev['t'])}")
        if p.trimmed_by:
            cautions.append(f"Baseline trimmed (next to {', '.join(dict.fromkeys(p.trimmed_by))})")

        # meridian and flips
        flip = False
        flip_in_transit = False
        b.flip_time = None
        if self.gem:
            margin = float(site.past_meridian_min or 0.0)
            late = site.flip_delay()
            for mm in (m - SIDEREAL_DAY, m, m + SIDEREAL_DAY):
                if b.start < mm < b.end:
                    past = (b.end - mm) * 1440.0
                    if past <= margin + 1e-6:
                        stop = self.hh(mm + margin * MIN)
                        if past < 0.5:
                            notes.append(f"Ends at its meridian; stop by {stop} at the latest")
                        else:
                            notes.append(f"Ends {past:.0f} min past its meridian, inside your tracking margin; "
                                         f"stop by {stop} at the latest")
                    else:
                        flip = True
                        b.meridian = float(mm)
                        ft = b.flip_time = float(mm + late * MIN)     # when it flips (1.6.0: maybe a late flip)
                        before = (mm - b.start) * 1440.0
                        if before <= (self.flex_lead if p.kind == "flex" else float(o["flip_lead_min"])) + 10.0:
                            notes.append(flip_start_note(t.kind, self.hh(ft)))
                            if base_i is not None and ft < b.t1:
                                kept = max(0.0, (b.t1 - ft) * 1440 - float(o["flip_settle_min"]))
                                notes[base_i] = (f"Baseline {kept:.0f} min before ingress (after the flip; the kept "
                                                 f"pre-flip frames add more), "
                                                 f"{max(0.0, (b.end - b.t4) * 1440):.0f} min after egress")
                        else:
                            notes.append(f"Meridian flip at ~{self.hh(ft)}"
                                         + (f" ({late:g} min after its meridian)" if late else "")
                                         + "; drop the frames during the flip")
                            if p.kind == "flex":
                                cautions.append(f"⚠ Meridian flip in the middle of the run (~{self.hh(ft)}): a "
                                                "pier-side step in the series")
                        if b.t1 is not None and b.t1 < ft < b.t4:
                            flip_in_transit = True
                            cautions.append(f"⚠ Meridian flip during the transit ({self.hh(ft)})")
                after = (b.start - mm) * 1440.0
                if 0.0 <= after < FLIP_AFTER_MIN and not (p.kind == "flex" and not p.fallback_flip):
                    cautions.append(f"⚠ Starts {after:.0f} min after its meridian: the mount may flip at once "
                                    f"(start before {self.hh(mm)} if you can)")
            ha = np.abs(np.asarray(sky.target_hour_angle(t.ra, t.dec, site, jd), dtype=float)) / 15.0
            max_ha = float(o.get("max_ha_h", 6.0) or 6.0)
            if np.any(ha > max_ha):
                k = int(np.argmax(ha > max_ha))
                cautions.append(f"⚠ Counterweight up beyond HA ±{max_ha:g} h ({self.hh(jd[k])})")
        elif b.alt_max > 85.0:
            k = int(np.argmax(alt))
            cautions.append(f"⚠ Zenith keyhole: {b.alt_max:.0f}° at {self.hh(jd[k])}")
        b.flip_in_block = flip
        usable = minutes - (float(o["flip_settle_min"]) if flip else 0.0)

        # kind-specific notes
        el = t.elements_obj()
        if t.kind == "variable" and el and el.any_time and el.period:
            cyc = usable / (float(el.period) * 1440.0)
            notes.append(f"About {cyc:.1f} cycles ({_period_text(float(el.period))})")
        if t.kind == "campaign" and t.goal_per_week:
            notes.append(f"Goal: {t.goal_per_week} night{'s' if t.goal_per_week != 1 else ''} a week")
        bos = (p.ev or {}).get("blackouts") if p.kind == "flex" else events.blackouts(t, self.dusk, self.dawn)
        for bo in bos or []:
            if bo["end"] < self.dusk or bo["start"] > self.dawn:
                continue
            who = _short_planet(bo["reason"].replace(" transits", ""))
            if bo["end"] >= self.dawn:
                notes.append(f"No {t.name} after {self.hh(bo['start'])} ({who} transit)")
            elif bo["start"] <= self.dusk:
                notes.append(f"No {t.name} before {self.hh(bo['end'])} ({who} transit)")
            else:
                notes.append(f"No {t.name} {self.hh(bo['start'])}–{self.hh(bo['end'])} ({who} transit)")
        if p.kind != "locked" and t.id in self.prefer:
            notes.append("Placed first: you chose it for this night (Plan this instead)")
        notes.extend(p.notes)
        if t.notes:
            notes.append(t.notes.strip())
        if _defocused(t):
            notes.append("Refocus before and after this block")
        if t.pointing() != (t.ra, t.dec):
            notes.append(f"Field center {sky.fmt_ra(t.center_ra, 1)} {sky.fmt_dec(t.center_dec)}")

        # exposure and frames
        pen = float(np.mean(sky.moon_sky_penalty(t.ra, t.dec, site, jd[:: max(1, len(jd) // 20)],
                                                 float(o.get("dark_sky_v", sky.DARK_SKY_V)))))
        control = bool(b.control_for)
        tx = replace(t, exposure_mode="own", exposure_s=b.control_exposure_s) \
            if control and b.control_exposure_s else t       # a control night keeps the transit night's exposure
        ex = exposure_plan(tx, self.optics, o, airmass=b.airmass_best or 1.2, moon_penalty=pen,
                           elevation_m=float(site.elevation_m or 0.0))
        b.exposure_s = ex["exposure_s"]
        b.exposure_is_estimate = ex["is_estimate"]
        b.peak_adu = ex["peak_adu"]
        # an S/N exposure that cannot keep under the aim is not shown as "(S/N)" (it is the shortest, flagged)
        b.exposure_how = ex["mode"] if ex.get("fits", True) else "precision_over"
        b.snr, b.verdict, b.precision_bin = ex["snr"], ex["verdict"], ex["sigma"]
        if control:                                   # no transit in it: no S/N of one, no verdict (1.6.0)
            b.snr, b.verdict = None, ""
            notes.insert(0, control_note(b.control_for, site))
            j0, j1 = b.start - 0.5, b.end + 0.5
            pl_ = t.planet_obj() if t.kind == "transit" else None
            for e in events.transit_events(pl_, t.ra, t.dec, j0, j1) if pl_ and pl_.ok() else []:
                if e["t1"] < b.end and e["t4"] > b.start:
                    cautions.append(f"⚠ A transit falls in this control block ({self.hh(e['t1'])}–"
                                    f"{self.hh(e['t4'])}): it is no control")
        if ex["note"].startswith(("⚠", "✖")):
            cautions.append(ex["note"])
        # 1.4.1 (#6): which bound decided the exposure (when a cap did), the stars it could not protect, the
        # cadence it could not reach — an answer always comes with its reason
        cautions.extend(ex.get("exposure_cautions") or [])
        if ex.get("bound_note"):
            notes.append(ex["bound_note"])
        notes.extend(ex.get("exposure_notes") or [])
        per, how = frame_cycle_s(tx, b.exposure_s, self.optics)
        b.cycle_s = per if per > 0 else None
        if how == "cycle":
            notes.append(f"Frames every {per:g} s (your seconds between frames)")
        b.frames = int(usable * 60.0 / per) if per > 0 else None
        b.count = frame_count(t)                        # 1.7.0: the target's own frame count
        if b.count and b.frames is not None:
            if b.frames < b.count:
                notes.append(f"Room for about {b.frames} of your {b.count} frames")
            else:
                b.frames = b.count
                notes.append(f"Stops at your {b.count} frames")
        if b.t1 is not None and b.t4 is not None and per > 0:
            ov = max(0.0, (min(b.t4, b.end) - max(b.t1, b.start)) * 1440.0)
            if flip_in_transit:
                ov = max(0.0, ov - float(o["flip_settle_min"]))
            b.frames_in_transit = int(ov * 60.0 / per)

        # weather
        if self.dew is not None and not o.get("dew_sensitive_end"):
            # 1.6.0: Setup says the heaters are on: dew is no call to act, only a plain note
            if self.dew < b.end:
                notes.append(f"Dew expected from {self.hh(self.dew)}: heaters on")
        elif self.dew is not None:
            if p.kind == "flex" and p.dew_cut:
                cautions.append(f"⚠ Dew expected from {self.hh(self.dew)}: the block ends there")
            elif b.start <= self.dew < b.end:        # dew arriving at the block's start is dew during it
                cautions.append(f"⚠ Dew expected from {self.hh(self.dew)}")
            elif self.dew < b.start:
                # reshoot finding (John 7 Dec): a block wholly after the onset runs in dew all the way, so it is
                # warned too, not less than a block the dew only reaches partway
                cautions.append(f"⚠ Dew expected from {self.hh(self.dew)} (before this block starts)")
        hours = (self.weather or {}).get("hours") or []
        inside = [h for h in hours if h.get("jd") is not None and b.start - 0.5 / 24 <= h["jd"] <= b.end]
        if inside:
            cloudy = [h for h in inside if (h.get("cloud") or 0) >= CLOUDY_PCT]
            if len(cloudy) > len(inside) / 2.0:
                # a plain note, not a ⚠: clouds are what they are (John 27 Oct; fix list 25)
                notes.append(f"Cloud ≥ {CLOUDY_PCT:.0f} % forecast for most of this block")
        vn = "" if control else verdict_note(ex)
        if vn:
            notes.insert(0, vn)                        # the Notes column leads with the verdict (1.4.0)
        b.notes = notes
        b.cautions = list(dict.fromkeys(cautions))
        return b


def flip_start_note(kind: str, hhmm: str) -> str:
    """The note of a block that starts just before its meridian and lets the mount flip (1.4.0, by type): a
    transit's pre-flip frames are kept (SHOBS-P fits the flip step); a variable's or campaign's carry no weight in the
    night mean."""
    if kind == "transit":
        return (f"Start before the meridian and let it flip (~{hhmm}). Pre-flip frames are kept; SHOBS-P fits the "
                "flip step.")
    return f"Start before the meridian and let it flip (~{hhmm}). Pre-flip frames carry no weight in the night mean."


FLIP_AT_START_NOTE = "Flips at the start (not run wholly before its meridian) so another target fits tonight"


def free_gaps(blocks: list, dusk: float | None, dawn: float | None, min_gap_min: float) -> list[tuple]:
    """The free gaps of at least min_gap_min in the planning darkness, beside these blocks (in time order)."""
    if dusk is None or dawn is None:
        return []
    minimum = float(min_gap_min) * MIN
    out, cur = [], dusk
    for b in sorted(blocks, key=lambda x: x.start):
        if b.start - cur >= minimum and b.start > cur:
            out.append((cur, min(b.start, dawn)))
        cur = max(cur, b.end)
    if dawn - cur >= minimum:
        out.append((cur, dawn))
    return [(a, b) for a, b in out if b - a >= minimum]


def flats_darks(blocks: list, defocus_names: list, options: dict) -> tuple[list, list]:
    """The Flats and Darks lines for these blocks."""
    if not blocks:
        return [], []
    line = "Flats: one set at the night's camera angle; a meridian flip's 180° turn needs no new flats"
    if defocus_names:
        line += f"; flats at the defocus position too ({', '.join(dict.fromkeys(defocus_names))})"
    exposures = sorted({float(b.exposure_s) for b in blocks if b.exposure_s})
    on_hand = {round(float(x), 3) for x in (_opts(options).get("darks_on_hand") or [])}
    need = [e for e in exposures if round(e, 3) not in on_hand]
    darks = []
    if need:
        darks.append("Darks to shoot: " + ", ".join(fmt_exposure(e) for e in need))
    elif exposures:
        darks.append("Darks: all on hand (" + ", ".join(fmt_exposure(e) for e in exposures) + ")")
    return [line], darks


def without_block(night: NightPlan, b: Block, targets_by_id: dict, options: dict, take_off: bool = True) -> NightPlan:
    """The night after block b left it without a rebuild (Remove, Move; 1.6.0): the other blocks stay where they are;
    the free time, flats, darks and Didn't fit follow. take_off: its target stays off when the night is rebuilt."""
    out = NightPlan.from_dict(night.to_dict())
    left = [x for x in out.blocks_obj() if not (x.target_id == b.target_id and abs(x.start - b.start) < 1e-6)]
    out.blocks = [x.to_dict() for x in left]
    if take_off:
        out.removed = [x for x in out.removed if x != b.target_id] + [b.target_id]
        out.picked = [x for x in out.picked if x != b.target_id]
    out.free = free_gaps(left, out.dusk, out.dawn, float(_opts(options)["min_gap_report_min"]))
    out.flats, out.darks = flats_darks(left, [x.name for x in left if _defocused(targets_by_id.get(x.target_id))],
                                       options)
    o = _opts(options)
    kept = [x for x in left if x.locked or x.set_by_user or (x.status or "planned") != "planned"]
    slew, focus = float(o["overhead_slew_min"]) * MIN, float(o["overhead_focus_min"]) * MIN

    def soft(tid) -> float:
        return focus if _defocused(targets_by_id.get(tid)) else 0.0

    def usable(a, z, tid) -> tuple:
        """The free gap a-z without the focus at dusk, or the slew (and refocus) beside a block."""
        each = bool(o.get("focus_each_target"))          # 1.7.0: an autofocus before every target
        before = next((x for x in left if abs(x.end - a) < EPS), None)
        lo = a + (slew + (focus if each else max(soft(before.target_id), soft(tid))) if before is not None else focus)
        after = next((x for x in left if abs(x.start - z) < EPS), None)
        return lo, z - (slew + (focus if each else max(soft(tid), soft(after.target_id))) if after is not None else 0.0)

    def fits_now(d) -> bool:
        """The old reason no longer holds: a free gap where the target is up is long enough for it, or the block it collided with is gone and no block you kept is in its way."""
        windows = d.get("windows") or []
        if d.get("need"):
            gaps = [usable(a, z, d.get("target_id")) for a, z in out.free]
            return any(min(z, w1) - max(a, w0) >= float(d["need"]) * MIN - EPS for a, z in gaps for w0, w1 in windows)
        mine = d.get("pick") is False                   # only blocks you kept were in its way
        return bool(d.get("blocker")) and (mine or d["blocker"] == b.target_id) and any(
            not any(x.start < w1 and w0 < x.end for x in kept) for w0, w1 in windows)
    for d in out.didnt_fit:
        if fits_now(d):
            nxt = re.search(r"; (?:next chance|no chance in the next) .*$", str(d.get("reason", "")))
            d["reason"] = f"no room before {b.name} left this night" + (nxt.group(0) if nxt else "")
            d["pick"] = True
    return out


def control_note(iso: str, site) -> str:
    """The lead note of a control block (1.6.0)."""
    try:
        when = _fmt_day(date.fromisoformat(iso), site)
    except (TypeError, ValueError):
        when = "the transit night"
    return f"Control night: no transit; the hours and exposure planned for {when} when you added it"


def build_night(d: date, site, optics, targets: list, options: dict, locked: list = (),
                weather: dict | None = None, history: list | None = None,
                prefer=(), removed=()) -> NightPlan:
    """_build_night with the user's own choices for the night (1.6.0, John 24 Dec). removed = target ids taken off
    this night: not planned, and remembered in plan.removed. prefer = ids chosen with "Plan this instead", the newest
    first, remembered in plan.picked: the night is built as usual, and when a pick still has no block, again with
    the picks placed before everything but your locked blocks, transits and timed events included."""
    prefer = list(dict.fromkeys(prefer or ()))
    removed = [x for x in dict.fromkeys(removed or ()) if x not in prefer]
    plan = _build_night(d, site, optics, targets, options, locked, weather, history, prefer, removed)

    def score(p) -> tuple:
        have = {b.get("target_id") for b in p.blocks}
        return tuple(x in have for x in prefer)
    if prefer and not all(score(plan)):
        first = _build_night(d, site, optics, targets, options, locked, weather, history, prefer, removed,
                             prefer_first=True)
        if score(first) > score(plan):
            plan = first
    known = {t.id for t in targets}
    have = {b.get("target_id") for b in plan.blocks}
    plan.removed, plan.picked = [x for x in removed if x in known], [x for x in prefer if x in have]
    return plan


def _build_night(d: date, site, optics, targets: list, options: dict, locked, weather, history, prefer, removed,
                 prefer_first: bool = False) -> NightPlan:
    """Plan the night that starts on local date d (see the module docstring for the rules).

    No flip if it can, but never at another target's cost (John 31 Oct): when flexible targets didn't fit, each block
    that took its no-flip spot (wholly before its meridian) is tried at flip-at-start instead; the first change that
    gets more targets onto the night is kept (and again, until no change helps)."""
    def one(flip_at_start: set) -> tuple:
        n = _Night(d, site, optics, targets, options, locked, weather, history, prefer, removed, prefer_first)
        n.flip_at_start = set(flip_at_start)
        plan = n.build()
        used = {p.tid for p in n.placed if p.kind == "flex" and getattr(p, "noflip_ideal", False)}
        return plan, used

    def fitted(plan) -> set:
        return {b.get("target_id") for b in plan.blocks}

    fas: set = set()
    plan, used = one(fas)
    for _round in range(4):
        if not plan.didnt_fit or not used:
            break
        better = None
        for tid in sorted(used):
            trial, trial_used = one(fas | {tid})
            if fitted(trial) > fitted(plan):     # a strict superset: nothing that fitted is lost (review)
                better = (tid, trial, trial_used)
                break
        if better is None:
            break
        tid, plan, used = better
        fas.add(tid)
    # the note goes on every block that gave up its no-flip spot, after the last round: each round builds a new plan,
    # so a note put on an earlier round's plan was lost (1.3.0)
    for b in plan.blocks:
        if b.get("target_id") in fas and not (b.get("locked") or b.get("set_by_user")):
            b.setdefault("notes", []).append(FLIP_AT_START_NOTE)
    return plan


# ---- several nights --------------------------------------------------------------------------------------------

def _kept_blocks(night: NightPlan | None) -> list[Block]:
    if not night:
        return []
    return [b for b in night.blocks_obj() if b.locked or b.set_by_user or (b.status or "planned") != "planned"]


def build_schedule(start: date, n_nights: int, site, optics, targets, options, prior: Schedule | None = None,
                   weather_by_date: dict | None = None, prefer_by_date: dict | None = None) -> Schedule:
    """A rolling schedule of n_nights from `start`. Every locked / set-by-user block of `prior` (and every block
    already marked Done / Partial / Clouded) stays on its night with its times and status; the rest is rebuilt
    around it. Campaign goals count the history plus the nights planned earlier in this build."""
    n_nights = max(1, min(int(n_nights or 1), 31))
    prior_nights = {n.date: n for n in prior.nights_obj()} if prior else {}
    history = list(prior.history) if prior else []
    running: list[dict] = []
    nights = []
    for k in range(n_nights):
        d = start + timedelta(days=k)
        iso = d.isoformat()
        old = prior_nights.get(iso)
        locked = _kept_blocks(old)
        # 1.6.0: what you took off or chose on a night holds when it is built again (an unticked pick does not)
        ticked = {t.id for t in targets if t.enabled}
        picks = list((prefer_by_date or {}).get(iso, ())) + [x for x in (old.picked if old else []) if x in ticked]
        plan = build_night(d, site, optics, targets, options, locked=locked,
                           weather=(weather_by_date or {}).get(iso), history=history + running,
                           prefer=picks, removed=list(old.removed) if old else ())
        for b in plan.blocks_obj():
            running.append(history_record(iso, b, scheduled=True))
        nights.append(plan.to_dict())
    return Schedule(nights=nights, history=history, built=datetime.now(timezone.utc).isoformat(timespec="seconds"))


def running_records(nights, before_iso: str, tonight_iso: str = "") -> list[dict]:
    """The records build_schedule passes on for the nights planned before `before_iso` in the same schedule (each
    block with its status and minutes, scheduled=True), so rebuilding ONE night paces weekly goals exactly as the
    full build did. A never-marked block on a night before `tonight_iso` is left out (Fable SCHED-10): Re-review
    files it as a plain history record, which does not count either, so a one-night rebuild and a Re-review pace a
    weekly goal the same way."""
    out = []
    for n in nights or []:
        n = n if isinstance(n, NightPlan) else NightPlan.from_dict(n)
        if not n.date or n.date >= before_iso:
            continue
        for b in n.blocks_obj():
            if tonight_iso and n.date < tonight_iso and (b.status or "planned") == "planned":
                continue
            out.append(history_record(n.date, b, scheduled=True))
    return out


def history_record(night_iso: str, b: Block, scheduled: bool = False) -> dict:
    """One block as a history record: what roll_forward keeps when its night passes, and (scheduled=True) what
    build_schedule / running_records pass on for the nights still in the schedule. ONE place, so the fields can't
    drift (1.5.0, #8). Weekly-goal pacing reads only date, target_id, status and minutes (only Done counts); the
    History page reads the rest. minutes stays the planned length."""
    rec = {"date": night_iso, "target_id": b.target_id, "name": b.name, "status": b.status or "planned",
           "minutes": round(b.minutes(), 1), "mode": b.mode, "kind": b.kind,
           "start": b.start, "end": b.end, "exposure_s": b.exposure_s, "frames": b.frames,
           "actual_start": b.actual_start, "actual_end": b.actual_end,
           "actual_exposure_s": b.actual_exposure_s, "actual_frames": b.actual_frames,
           "actual_source": b.actual_source or "", "actual_lights": b.actual_lights or "", "note": b.note or ""}
    if scheduled:
        rec["scheduled"] = True
    else:
        # review R4-2: the whole block too, so a night built again gets it back as it was (a transit keeps its
        # ingress/mid/egress, its frames in transit, its cautions and its fixed time); older records lack it
        rec["block"] = b.to_dict()
    return rec


def history_for_night(schedule: Schedule, iso: str, tonight_iso: str = "") -> list:
    """history + running records: what build_night needs to rebuild night `iso` of `schedule` alone."""
    return list(schedule.history) + running_records(schedule.nights, iso, tonight_iso)


def _record_key(r: dict) -> tuple:
    try:
        st = round(float(r.get("start") or 0), 6)
    except (TypeError, ValueError):
        st = 0.0
    return (r.get("date", ""), r.get("target_id", ""), st)


def roll_forward(schedule: Schedule, today: date) -> Schedule:
    """Nights before `today` go into the history (one record per block with its status and minutes); the others
    are kept as they are. Used by rereview. Callers pass today = tonight at the latest: a night that has not
    happened is never filed (Fable SCHED-1).
    A night already in the history (it was built again from a typed past first night) is never filed twice (Fable
    SCHED-2): its newer plan replaces the older never-marked records, and a mark (Done / Partial / Clouded out) is
    never lost: an older marked record stays, and a never-marked block in its slot is not filed again."""
    return file_nights(schedule, lambda iso: _night_before(iso, today))


def file_nights(schedule: Schedule, filed, marked_only=None) -> Schedule:
    """The one way nights leave the schedule for the history. filed(iso) True: the night goes to the history
    (every block). marked_only(iso) True: the night leaves the schedule and only its marked blocks are filed (a
    night still to come or running that a Build leaves out: a mark is a record, never dropped; Fable review R1-4).
    Everything else stays in the schedule. A night filed again replaces its older never-marked records; marks are
    never lost (see roll_forward)."""
    history = list(schedule.history)
    keep, rolled = [], []
    for n in schedule.nights_obj():
        if not n.date or not _iso_ok(n.date):
            continue
        if filed(n.date):
            rolled.append((n, False))
        elif marked_only is not None and marked_only(n.date):
            rolled.append((n, True))
        else:
            keep.append(n.to_dict())
    again = {n.date for n, _m in rolled} & {r.get("date") for r in history if isinstance(r, dict)}
    if again:
        history = [r for r in history if not (isinstance(r, dict) and r.get("date") in again
                                              and (r.get("status") or "planned") == "planned")]
    marked = {_record_key(r) for r in history if isinstance(r, dict) and r.get("date") in again}
    for n, only_marked in rolled:
        for b in n.blocks_obj():
            if only_marked and (b.status or "planned") == "planned":
                continue
            rec = history_record(n.date, b)
            k = _record_key(rec)
            if k in marked:
                if (rec["status"] or "planned") == "planned":
                    continue                            # the older record holds the mark
                history = [r for r in history if not (isinstance(r, dict) and _record_key(r) == k)]
            history.append(rec)
    return Schedule(nights=keep, history=history, built=schedule.built)


def prepare_build(schedule: Schedule, start: date, n_nights: int, tonight: date) -> Schedule:
    """What a Build of n_nights from `start` keeps of the saved schedule (Fable SCHED-1/2, review R1-2/R1-4/R2-2):
    every night before tonight that the new span does not cover goes to the history, marks included (whatever the
    first night typed); a night from tonight on outside the span leaves the schedule, its marked blocks filed (they
    happened); the nights inside the span stay, so their marked / locked / set blocks are kept by the rebuild."""
    first = start.isoformat()
    last = (start + timedelta(days=max(1, int(n_nights or 1)) - 1)).isoformat()
    t = tonight.isoformat()

    def inside(iso):
        return first <= iso <= last
    out = file_nights(schedule, lambda iso: iso < t and not inside(iso),
                      marked_only=lambda iso: iso >= t and not inside(iso))
    # review R3-1: a night built again gets its filed marks back (the block shows Done on its tab, and History
    # shows it once); records from before 1.5.0 without times stay in the history
    back, hist = {}, []
    for r in out.history:
        b = _restorable(r) if isinstance(r, dict) and inside(str(r.get("date", "")).strip()) else None
        if b is not None:
            back.setdefault(str(r["date"]).strip(), []).append(b)
        else:
            hist.append(r)
    if not back:
        return out
    nights = {n["date"]: NightPlan.from_dict(n) for n in out.nights}
    for iso, blocks in back.items():
        n = nights.get(iso) or NightPlan(date=iso)
        have = n.blocks_obj()
        for b in blocks:
            same = [x for x in have if x.target_id == b.target_id and abs(x.start - b.start) < 1e-6]
            for x in same:                              # the record's mark wins over a never-marked copy
                if (x.status or "planned") == "planned":
                    have.remove(x)
            if not any((x.status or "planned") != "planned" for x in same):
                have.append(b)
        n.blocks = [x.to_dict() for x in sorted(have, key=lambda x: x.start)]
        nights[iso] = n
    return Schedule(nights=[nights[k].to_dict() for k in sorted(nights)], history=hist, built=out.built)


def _restorable(r: dict) -> Block | None:
    """A history record as the block to put back on its night (review R3-1/R4-2/R4-5), or None when it is not a
    mark that can go back: never-marked, an unknown status, or times that are missing or not numbers (a record
    from before 1.5.0, or a hand-edited file): those stay in the history."""
    status = r.get("status") or "planned"
    if status == "planned" or status not in ("done", "partial", "clouded"):
        return None
    src = r.get("block") if isinstance(r.get("block"), dict) else r
    try:
        s, e = float(src.get("start")), float(src.get("end"))
    except (TypeError, ValueError):
        return None
    if not (math.isfinite(s) and math.isfinite(e) and e > s):
        return None
    b = Block.from_dict(src)
    b.start, b.end, b.status = s, e, status
    for k in ("actual_start", "actual_end", "actual_exposure_s", "actual_frames", "actual_source",
              "actual_lights", "note"):
        if k in r:
            setattr(b, k, r.get(k))                  # the record's mark wins over the stored block's copy
    return b


def _iso_ok(iso: str) -> bool:
    try:
        date.fromisoformat(iso)
        return True
    except (TypeError, ValueError):
        return False


def _night_before(iso: str, today: date) -> bool:
    try:
        return date.fromisoformat(iso) < today
    except (TypeError, ValueError):
        return False


def left_out_kept(schedule: Schedule, start: date, n_nights: int, tonight: date) -> list[tuple[str, Block]]:
    """(night, block) for every still-planned block you locked or set on a night from tonight on that a Build of
    n_nights from `start` would leave out of the schedule (Fable SCHED-3): the app asks before dropping them. A
    MARKED block is not asked about: it is a record, filed in the history whatever the answer (review R1-4)."""
    first, last = start.isoformat(), (start + timedelta(days=max(1, int(n_nights or 1)) - 1)).isoformat()
    out = []
    for n in schedule.nights_obj():
        if not n.date or n.date < tonight.isoformat() or first <= n.date <= last:
            continue
        out += [(n.date, b) for b in n.blocks_obj() if (b.locked or b.set_by_user)
                and (b.status or "planned") == "planned"]
    return out


def rereview(schedule: Schedule, today: date, site, optics, targets, options,
             weather_by_date: dict | None = None) -> Schedule:
    """Roll the schedule forward to `today`: nights before today go into the history (one record per block with
    its status and minutes), the schedule keeps its length (7 nights normally) from today on, and everything not
    locked/marked is rebuilt — so targets whose blocks were Clouded out or Partial are back in the pool, and a
    Clouded/Partial campaign night counts as missed for its weekly goal (only Done counts)."""
    length = len(schedule.nights) or 7
    prior = roll_forward(schedule, today)
    return build_schedule(today, length, site, optics, targets, options, prior=prior,
                          weather_by_date=weather_by_date)


def fold_past(schedule: Schedule, before: date) -> Schedule:
    """Same as roll_forward (name kept from the parallel round-2 branch)."""
    return roll_forward(schedule, before)
