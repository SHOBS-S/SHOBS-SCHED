"""SHOBS-SCHED data model: site, optics, targets, blocks and night plans.

Every class round-trips through plain JSON (to_dict / from_dict) so the settings, target list and saved schedules
are readable text files. Times are Julian Dates in UTC ("jd") everywhere inside the program; only the user interface
and the exports turn them into the site's local clock time (see sky.py)."""
from __future__ import annotations

import dataclasses
import re
import uuid
from dataclasses import dataclass, field
from typing import Any

MODES = ("V", "T", "D")                       # internal mode code kept in the files (V / T / D)
MODE_NAMES = {"V": "Variables", "T": "Transits", "D": "Discovery"}
# what the user sees (1.1.0, John 24 Oct): a block's color and name follow its target's TYPE (Transit / Variable /
# Campaign), never a photometry-program mode
TYPE_CODE = {"transit": "T", "variable": "V", "campaign": "D"}
TYPE_NAMES = {"T": "Transit", "V": "Variable", "D": "Campaign"}


def type_code(kind: str) -> str:
    """The color key of a target type: transit → "T", variable → "V", campaign → "D" (anything else → "V")."""
    return TYPE_CODE.get(str(kind or ""), "V")


def block_type_code(b) -> str:
    """A block's color key: "T" for a transit (its kind, or the T mode of an older block), "D" for a campaign, else
    "V". b = a Block or its dict."""
    get = b.get if isinstance(b, dict) else (lambda k, d=None: getattr(b, k, d))
    kind, mode = str(get("kind", "") or ""), str(get("mode", "") or "")
    if kind == "transit" or mode == "T":
        return "T"
    return "D" if kind == "campaign" else "V"


def type_name(kind: str) -> str:
    """"Transit", "Variable" or "Campaign"."""
    return TYPE_NAMES[type_code(kind)]
KINDS = ("transit", "variable", "campaign")   # Targets groups (1.1.0: suggested, hand-added and kept targets share
                                              # their type's box; suggested=True only marks a Find's own pick)
PRIORITIES = ("High", "Normal", "Low")
PRIORITY_RANK = {"High": 0, "Normal": 1, "Low": 2}
BLOCK_STATUS = ("planned", "done", "partial", "clouded")
STATUS_LABELS = {"planned": "Planned", "done": "Done", "partial": "Partial", "clouded": "Clouded out"}


# a note may end in one of these: its full stop is part of the word, so it stays (Fable re-check, 1.5.0); a whole
# word only ("RVs." or "parsec." are sentences, not "vs." or "sec.")
_ABBREV_END = re.compile(r"(?:^|[\s(~\d,])(?:et al|e\.g|i\.e|etc|approx|vs|min|hrs?|sec|no|deg)\.$")


def join_notes(parts) -> str:
    """A block's notes on one line, "; " between them. A note that is a full sentence (ends with ".") loses that
    full stop there, so the line never reads ".;" (1.5.0 reshoot nit); the last note keeps its own ending.
    Fable re-check: a note's own trailing ";" or "," is dropped (never ";;"), a note that is only punctuation is
    dropped, and an abbreviation's dot ("et al.", "~3 hr.") stays."""
    items = []
    for p in parts or []:
        if p is None:
            continue
        t = str(p).strip()
        if not t.strip(".;, "):
            continue
        items.append(t)
    out = []
    for k, t in enumerate(items):
        if k < len(items) - 1:
            t = t.rstrip(";, ")
            low = t.lower()
            if t.endswith(".") and not t.endswith("..") and not _ABBREV_END.search(low):
                t = t[:-1]
        out.append(t)
    return "; ".join(out)


def _new_id() -> str:
    return uuid.uuid4().hex[:12]


def _from_dict(cls, data: dict | None):
    """Build a dataclass from a dict, ignoring unknown keys (files written by a newer version still load) and
    keeping defaults for missing ones (files written by an older version still load)."""
    data = data or {}
    names = {f.name for f in dataclasses.fields(cls)}
    return cls(**{k: v for k, v in data.items() if k in names})


@dataclass
class Site:
    """Where the telescope is. lon is east-positive (degrees); tz is an IANA zone name ("America/New_York").
    horizon = [(azimuth deg, altitude deg), ...] from the site survey, azimuth from TRUE north, sorted by azimuth;
    empty = flat horizon. The minimum altitude applies on top of the horizon."""
    name: str = ""
    lat: float | None = None
    lon: float | None = None
    elevation_m: float = 0.0
    tz: str = ""
    horizon: list = field(default_factory=list)
    horizon_north: str = "true"               # "true" or "magnetic" (as surveyed)
    magnetic_declination: float = 0.0         # degrees east; used only when horizon_north == "magnetic"
    min_alt: float = 30.0
    max_airmass: float = 2.0
    sun_alt: float = -18.0                    # darkness used for planning (astronomical by default)
    mount: str = "GEM"                        # "GEM" (meridian flips) or "altaz"
    past_meridian_min: float = 5.0            # how long the mount may track past the meridian before it must flip
    flip_delay_min: float = 0.0               # 1.6.0: a late flip: the mount flips this long AFTER the meridian (0 = at
                                              # it); never more than past_meridian_min
    temp_unit: str = "C"                      # "C" or "F" (display only)
    length_unit: str = "m"                    # "m" or "ft" (display only)
    date_format: str = "dmy"                  # Setup's Dates choice: "dmy", "mdy" or "iso" (sky.DATE_STYLES)

    def flip_delay(self) -> float:
        """Minutes after the meridian the mount flips: flip_delay_min, never past what the mount can track."""
        return max(0.0, min(float(self.flip_delay_min or 0.0), float(self.past_meridian_min or 0.0)))

    def complete(self) -> bool:
        return self.lat is not None and self.lon is not None and bool(self.tz)

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)

    @classmethod
    def from_dict(cls, data):
        s = _from_dict(cls, data)
        s.horizon = [tuple(map(float, p)) for p in (s.horizon or [])]
        return s


@dataclass
class Optics:
    """Telescope and camera. Values typed from a spec sheet carry their key in `estimates` (shown with ⚠)."""
    aperture_mm: float | None = None
    focal_mm: float | None = None
    pixel_um: float | None = None
    binning: int = 1
    telescope: str = ""                       # its name ("14in RC"); SHOBS-P's telescope_name lands here
    camera: str = ""
    color_camera: bool = True                 # one-shot-color (Bayer) or mono
    gain: float | None = None                 # camera gain setting (as in the FITS GAIN keyword)
    e_per_adu: float | None = None
    full_well_e: float | None = None
    linear_limit_adu: float = 32000.0         # raw ADU a star's peak should stay under
    qe: float = 0.8                           # typical peak QE, used only for the cold-start exposure estimate
    frame_overhead_s: float | None = None     # per-frame overhead (download, save) on top of the exposure; None =
                                              # the old 3 s default (or a target's own cadence_overhead_s)
    camera_angle_deg: float | None = None     # usual camera (rotator) angle written as ASIAIR's position angle;
                                              # None = 0
    estimates: list = field(default_factory=list)

    def pixel_scale(self) -> float | None:
        """Arcseconds per (binned) pixel, or None."""
        if self.focal_mm and self.pixel_um:
            return 206.265 * self.pixel_um * max(1, int(self.binning or 1)) / self.focal_mm
        return None

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)

    @classmethod
    def from_dict(cls, data):
        return _from_dict(cls, data)


@dataclass
class Planet:
    """A transit ephemeris. t0 in BJD_TDB, period and t14 in days, depth as a fraction (0.015 = 1.5 %)."""
    name: str = ""
    period: float | None = None
    period_err: float | None = None
    t0: float | None = None
    t0_err: float | None = None
    t14: float | None = None
    depth: float | None = None
    ratror: float | None = None               # 1.4.1 (#6): Rp/R* (the Archive's pl_ratror), for the ingress time
    impact: float | None = None               # 1.4.1 (#6): impact parameter b (pl_imppar), for the ingress time
    reference: str = ""                       # where the ephemeris came from ("Kabáth et al. 2022", "your Tc", ...)
    source: str = ""                          # "NEA", "NEA (most precise)", "ExoFOP", "typed"

    def ok(self) -> bool:
        return bool(self.period and self.t0 and self.t14)

    @classmethod
    def from_dict(cls, data):
        return _from_dict(cls, data)


@dataclass
class VarElements:
    """Light elements of a variable: epoch (HJD or BJD; the planner treats them alike, within ~8 min at worst — the
    HJD/BJD difference is under a second) of a minimum or maximum, period in days. any_time = a pulsator with no
    timed event worth catching (any part of the cycle is useful)."""
    vtype: str = ""
    period: float | None = None
    epoch: float | None = None
    epoch_kind: str = "max"                   # "max" (pulsators) or "min" (eclipsing binaries)
    any_time: bool = True
    event_halfwidth_min: float = 60.0         # minutes either side of the event to cover when timed
    mag_max: float | None = None              # brightest
    mag_min: float | None = None              # faintest

    @classmethod
    def from_dict(cls, data):
        return _from_dict(cls, data)


@dataclass
class Rule:
    """A campaign rule. kind:
      "no_transit": no data while a planet transits; planet = Planet fields as a dict; pad_min = margin either side.
      "min_alt": the campaign's own minimum altitude (value).
      "min_moon_sep": the campaign's own minimum Moon distance in degrees (value).
      "window": only between local clock times value = "HH:MM-HH:MM".
      "nights": only on these nights, value = "2026-12-28,2026-12-30" (the dates the nights start on; 1.6.0)."""
    kind: str = ""
    value: Any = None
    planet: dict | None = None
    pad_min: float = 0.0
    note: str = ""

    @classmethod
    def from_dict(cls, data):
        return _from_dict(cls, data)


@dataclass
class Target:
    """One row of the Targets page. kind = transit | variable | campaign; mode = the SHOBS-P mode (V / T / D).
    Discovery fields are campaigns with mode "D". suggested = found by SCHED, not chosen by the user."""
    id: str = field(default_factory=_new_id)
    name: str = ""
    kind: str = "variable"
    mode: str = "V"
    ra: float | None = None                   # degrees, J2000
    dec: float | None = None
    vmag: float | None = None
    priority: str = "Normal"
    enabled: bool = True
    suggested: bool = False
    source: str = ""                          # "NEA", "VSX", "VizieR VSX", "SIMBAD", "typed" (typed values);
    #                                           1.5.0: "Gaia DR3", "Gaia DR2", "<catalog> name", "J-name", "typed position"
    planet: dict | None = None                # Planet fields (kind == "transit")
    elements: dict | None = None              # VarElements fields (kind == "variable")
    rules: list = field(default_factory=list) # Rule dicts (campaigns; any kind may carry rules)
    block_min: float = 120.0                  # wanted block length for flexible targets (minutes)
    min_block_min: float = 45.0               # shortest block worth scheduling
    goal_per_week: int = 0                    # campaigns: wanted nights per week (0 = no goal)
    exposure_s: float | None = None           # user's exposure (None = SCHED estimates one)
    exposure_mode: str = ""                   # 1.4.0: "precision" (Best precision), "safe" (Longest safe, 1.3.0's
                                              # rule) or "own" (My exposure = exposure_s); "" = by type (transits
                                              # precision, others safe; an exposure_s of an older file = own)
    snr_band: str = ""                        # 1.4.0: the band the S/N is worked out in ("" = Setup's main band)
    cadence_overhead_s: float | None = 3.0    # old per-frame overhead field (kept for old files); a value other
                                              # than the old 3 s default still applies (planner.frame_cycle_s)
    cycle_s: float | None = None              # "seconds between frames" (total cycle); None = exposure + overhead
    frame_count: int | None = None            # 1.7.0 (NINA, #1): stop after this many frames; the block's length
                                              # follows from it (planner.count_minutes); None = the clock ends the run
    center_ra: float | None = None            # 1.7.0: where the telescope points, when not at the target itself (to
    center_dec: float | None = None           # keep comp stars on the frame); degrees J2000; None = the target
    notes: str = ""
    shobs_p_series: str = ""                  # 1.4.1 (#6): the target's SHOBS-P series file (.cvseries), READ ONLY:
                                              # its comp and check stars join the saturation check
    series_from: str = ""                     # 1.5.2 (#12): the target at the same position its series was carried
                                              # from (comps.carry_series; set once, so a cleared series stays cleared)
    series_carried: str = ""                  # 1.5.2 (#12): the series path that was carried (the Edit hint shows
                                              # only while the field still holds it)
    added: str = ""                           # ISO date added
    planets_checked: bool = False             # its planets were offered once (Edit/Add); later Edits never re-tick
    suggest_info: dict | None = None          # a suggestion's night, "when" (JD of its event / first good night,
                                              # for sorting), score and event text; None for the user's own
    vsx_info: dict | None = None              # 1.5.0: a campaign star's VSX entry, for the Type and Period columns
                                              # only (never planning): {"vtype","period","name","sep_arcsec",
                                              # "checked" (ISO date of the last look)}; vtype "" = not in VSX

    def pointing(self) -> tuple:
        """(ra, dec) the telescope points at: the field center when there is one (1.7.0), else the target."""
        if self.center_ra is not None and self.center_dec is not None:
            return float(self.center_ra), float(self.center_dec)
        return self.ra, self.dec

    def planet_obj(self) -> Planet | None:
        return Planet.from_dict(self.planet) if self.planet else None

    def elements_obj(self) -> VarElements | None:
        return VarElements.from_dict(self.elements) if self.elements else None

    def rules_obj(self) -> list[Rule]:
        return [Rule.from_dict(r) for r in (self.rules or [])]

    def only_nights(self) -> list[str]:
        """The nights (ISO dates) this target is for ("nights" rule, 1.6.0); [] = any night."""
        out = []
        for r in self.rules_obj():
            if r.kind == "nights":
                out += re.findall(r"\d{4}-\d{2}-\d{2}", str(r.value or ""))
        return sorted(set(out))

    def for_night(self, iso: str) -> bool:
        only = self.only_nights()
        return not only or iso in only

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)

    @classmethod
    def from_dict(cls, data):
        return _from_dict(cls, data)


@dataclass
class Block:
    """A scheduled stretch of one target on one night. start/end in JD (UTC).
    For a transit: t1/tc/t4 are ingress/mid/egress. fixed = time set by the sky (transit, timed minimum);
    locked = set by the user (survives rebuilds; times kept). status follows the Done/Partial/Clouded marks."""
    target_id: str = ""
    name: str = ""
    mode: str = "V"
    kind: str = "variable"
    ra: float | None = None                   # target's J2000 position (copied for the table and exports)
    dec: float | None = None
    start: float = 0.0
    end: float = 0.0
    fixed: bool = False
    locked: bool = False
    set_by_user: bool = False
    t1: float | None = None
    tc: float | None = None
    t4: float | None = None
    tc_sigma_min: float | None = None
    meridian: float | None = None             # JD of the target's meridian crossing within/near the block
    flip_in_block: bool = False
    flip_time: float | None = None            # 1.6.0: JD of the flip inside the block (the meridian, or later with
                                              # Setup's "Flip after the meridian"); None = no flip
    control_for: str = ""                     # 1.6.0: a control night: the ISO date of the transit night it copies
    control_exposure_s: float | None = None   # ... and that block's exposure, kept through rebuilds
    alt_start: float | None = None
    alt_end: float | None = None
    alt_min: float | None = None
    alt_max: float | None = None
    airmass_start: float | None = None
    airmass_best: float | None = None
    airmass_end: float | None = None
    moon_sep: float | None = None
    exposure_s: float | None = None
    exposure_is_estimate: bool = True
    exposure_how: str = ""                    # 1.4.0: "precision" / "safe" / "own" (how the exposure was chosen)
    snr: float | None = None                  # 1.4.0: S/N of the transit (or of a variable's range) at that exposure
    verdict: str = ""                         # "Detectable", "Marginal", "Out of reach", "Saturates";
                                              # with "?" from a rough estimate; or ""
    precision_bin: float | None = None        # relative flux scatter per 10-minute bin
    frames: int | None = None
    count: int | None = None                  # 1.7.0: the target's own frame count (Target.frame_count) this block was
                                              # sized for; None = the clock ends it
    frames_in_transit: int | None = None
    cycle_s: float | None = None              # seconds per frame used for the frame counts
    peak_adu: float | None = None
    notes: list = field(default_factory=list)       # plain sentences for the Notes column
    cautions: list = field(default_factory=list)    # "⚠ ..." lines
    status: str = "planned"
    rotator_side: str = ""                          # "", "east", "west" (pier side after any flip)
    # 1.5.0 (#8): what really happened, set in the mark window when the block is marked Done or Partial (from the
    # night's lights or typed); None = not recorded (shown as planned). note = the user's own line, any status.
    actual_start: float | None = None               # JD (UTC): first frame's start
    actual_end: float | None = None                 # JD (UTC): last frame's end
    actual_exposure_s: float | None = None
    actual_frames: int | None = None
    actual_source: str = ""                         # "frames" (read from a lights folder), "form" (typed) or ""
    actual_lights: str = ""                         # the folder the frames were read from ("frames" only)
    note: str = ""                                  # one line of the user's own text (never notes/cautions)

    def minutes(self) -> float:
        return (self.end - self.start) * 1440.0

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)

    @classmethod
    def from_dict(cls, data):
        return _from_dict(cls, data)


@dataclass
class NightPlan:
    """One night: date = the local calendar date the night STARTS on (ISO "2026-10-22").
    dusk/dawn = the planning darkness (site.sun_alt); civil/nautical are for the block bar shading."""
    date: str = ""
    dusk: float | None = None
    dawn: float | None = None
    civil_dusk: float | None = None
    civil_dawn: float | None = None
    nautical_dusk: float | None = None
    nautical_dawn: float | None = None
    moon_illum: float | None = None
    moonrise: float | None = None
    moonset: float | None = None
    blocks: list = field(default_factory=list)       # Block dicts, sorted by start
    didnt_fit: list = field(default_factory=list)    # {"target_id","name","reason","next_chance"(ISO date or "")};
                                                     # 1.6.0: "pick": False = "Plan this instead" cannot help
    removed: list = field(default_factory=list)      # 1.6.0: ids of targets the user took off this night (kept
                                                     # through rebuilds until put back)
    picked: list = field(default_factory=list)       # 1.6.0: ids chosen with "Plan this instead", newest first (kept
                                                     # through rebuilds)
    free: list = field(default_factory=list)         # [(start, end), ...] gaps over 15 min
    flats: list = field(default_factory=list)        # sentences ("Flats at rotator 210° (HD 219134, NGC 7789)")
    darks: list = field(default_factory=list)        # sentences ("Darks to shoot: 45 s × 20")
    weather: dict | None = None                      # weather.py's night dict (hours, dew_onset, summary, ...)
    built: str = ""                                  # ISO timestamp of the build
    notes: list = field(default_factory=list)        # night-wide messages ("✖ No dark time tonight: ...")

    def blocks_obj(self) -> list[Block]:
        return [Block.from_dict(b) for b in self.blocks]

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)

    @classmethod
    def from_dict(cls, data):
        return _from_dict(cls, data)


@dataclass
class Schedule:
    """The rolling schedule: up to 7 NightPlans plus the history of marks (kept after a night rolls off, so
    campaign progress and Re-review still know what was done)."""
    nights: list = field(default_factory=list)       # NightPlan dicts, by date
    history: list = field(default_factory=list)      # {"date","target_id","name","status","minutes"}; 1.5.0 adds
                                                     # mode, kind, start, end, exposure_s, frames (planned), the
                                                     # actual_* fields and note (planner.history_record)
    built: str = ""

    def nights_obj(self) -> list[NightPlan]:
        return [NightPlan.from_dict(n) for n in self.nights]

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)

    @classmethod
    def from_dict(cls, data):
        return _from_dict(cls, data)


ACTUAL_FIELDS = ("actual_start", "actual_end", "actual_exposure_s", "actual_frames", "actual_source",
                 "actual_lights")


def clear_actuals(block: "Block") -> None:
    """A mark cleared (back to planned): what was recorded for it goes too (marking again records it again)."""
    block.actual_start = block.actual_end = block.actual_exposure_s = block.actual_frames = None
    block.actual_source = block.actual_lights = ""


# Block cautions that are information, not a call to act: they never raise a night tab's ⚠ (fix list 25). Since
# the Fable review (S-7) the planner writes them without the ⚠; these prefixes are kept for schedules saved before.
INFO_CAUTIONS = ("⚠ Baseline trimmed", "⚠ Ephemeris uncertain",
                 "⚠ This target is no longer in your list",    # a hand-set block the user chose to keep (review)
                 "⚠ This target is not ticked to plan")        # the same, its target unticked but listed (1.3.0)


def caution_shown(text: str) -> str:
    """A block caution as shown and exported: an information caution saved by an older build loses its ⚠."""
    text = str(text or "").strip()
    return text[1:].lstrip() if text.startswith(INFO_CAUTIONS) else text


def serious_caution(text: str) -> bool:
    """A block caution that needs action (flip in the event, dew cutting the block, counterweight up, below limits,
    overlap...): it raises the night tab's ⚠. Plain notes and INFO_CAUTIONS do not."""
    text = str(text or "").strip()
    return text.startswith(("⚠", "✖")) and not text.startswith(INFO_CAUTIONS)


def serious_night(night: dict) -> bool:
    """Does this night's tab carry ⚠? Only a serious caution on a still-planned block, or a night-wide ✖ (no dark
    time). "Didn't fit" suggestions, clouds and night-wide notes (the dew forecast is plain) never do (John 27 Oct 13:23)."""
    for b in night.get("blocks", []) or []:
        if b.get("status", "planned") == "planned" and any(serious_caution(c) for c in b.get("cautions") or []):
            return True
    return any(str(x).strip().startswith("✖") for x in night.get("notes", []) or [])
