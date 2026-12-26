"""SHOBS-SCHED's full NINA sequence for one night (1.7.0, GitHub #1).

N.I.N.A.'s Advanced Sequencer opens a JSON file ("Load complete sequence from JSON file"). This module writes one from
a planned night: cool, unpark, each target at its time (slew and center, guide, autofocus, defocus step, exposures
until the planned end, an altitude limit or a frame count), then stop guiding, park and warm.

The format was matched, item by item, to a sequence NINA 3.2 saved on John's own rig (20 Dec 2026, a simplified copy is
tests/fixtures/nina_template.json) and checked against NINA's source, branch release/3.2.x (commit 9c1661d):
  https://github.com/isbeorn/nina/tree/release/3.2.x/NINA.Sequencer
What that source says, and this file relies on:
  * Container/ExecutionStrategy/SequentialStrategy.cs: before each instruction every condition of its container AND of
    the containers around it is checked, so a target's own conditions end its exposure loop too. A target whose time
    is already past is skipped whole (a sequence restarted in the middle of the night goes on with the right one).
    A container with conditions repeats while they all hold, hence the "loop 1 time" beside the target's end time.
  * Conditions/TimeCondition.cs: no exposure starts that would end after the time; a clock time earlier than sunrise
    belongs to the next morning (Utility/DateTimeProvider/TimeProvider.cs), and so in WaitForTime.
  * Conditions/AltitudeCondition.cs: holds while the target rises OR is above the limit. A rising target would so be
    shot from below the limit: its start is moved here to when it gets there.
  * Trigger/MeridianFlip/MeridianFlipTrigger.cs: the flip's minutes after the meridian are read from NINA's profile
    (Options > Imaging > Auto Meridian Flip), never from the sequence. The file can only have the trigger or not.
  * TelescopeVM.SetTrackingMode (NINA.WPF.Base) does nothing on a parked mount, so tracking can always be stopped first.
  * SequenceItem/Imaging/TakeExposure.cs: gain or offset -1 = the camera's own setting in NINA.
Every target stands on its own (Fable review 1.7.0): it stops what the one before left running, points, guides and, when
defocused, focuses again, so it is right too when NINA is restarted in the middle of the night and skips the others.
Pure functions: no Tk, no files."""
from __future__ import annotations

import json
import math

import numpy as np

import export
import sky
from models import Block, NightPlan, Optics, Site, Target

MIN = 1.0 / 1440.0
LATE_MIN = 1.0                 # a start later than this is told
TRIM_MIN = 5.0                 # an altitude cut longer than this needs a look (⚠), a shorter one is a plain note
DEFAULT_MIN_ALT = 30.0

_SEQ = "NINA.Sequencer"
_LIST = "System.Collections.ObjectModel.ObservableCollection`1[[{0}, NINA.Sequencer]], System.ObjectModel"
_CONDITIONS = _LIST.format("NINA.Sequencer.Conditions.ISequenceCondition")
_ITEMS = _LIST.format("NINA.Sequencer.SequenceItem.ISequenceItem")
_TRIGGERS = _LIST.format("NINA.Sequencer.Trigger.ISequenceTrigger")
_EXPOSURE_INFO = ("NINA.Core.Utility.AsyncObservableCollection`1[[NINA.Sequencer.Utility.ExposureInfo, "
                  "NINA.Sequencer]], NINA.Core")
_CLOCK = {"$type": "NINA.Sequencer.Utility.DateTimeProvider.TimeProvider, NINA.Sequencer"}
TRACK_SIDEREAL, TRACK_STOPPED = 0, 5           # NINA.Equipment/Interfaces/ITelescope.cs, enum TrackingMode
PARK_ATTEMPTS = 3
LESS_THAN = 1                                  # NINA.Core/Enum/ComparisonOperatorEnum.cs


class _Ids:
    """NINA's numbering: every object has a "$id" (1, 2, 3 ... in the order written) that its children refer to."""

    def __init__(self):
        self.n = 0

    def new(self) -> str:
        self.n += 1
        return str(self.n)


def _strategy() -> dict:
    return {"$type": f"{_SEQ}.Container.ExecutionStrategy.SequentialStrategy, {_SEQ}"}


def _coords(ids: _Ids, ra: float, dec: float) -> dict:
    """InputCoordinates: whole hours/degrees and minutes, seconds to 0.1; rounded as one number so that 59.96 s
    carries over instead of reading 60."""
    tenths = int(round((float(ra) % 360.0) / 15.0 * 36000.0)) % (24 * 36000)
    d = int(round(abs(float(dec)) * 36000.0))
    return {"$id": ids.new(), "$type": "NINA.Astrometry.InputCoordinates, NINA.Astrometry",
            "RAHours": tenths // 36000, "RAMinutes": tenths % 36000 // 600, "RASeconds": tenths % 600 / 10.0,
            "NegativeDec": float(dec) < 0 and d > 0,
            "DecDegrees": -(d // 36000) if float(dec) < 0 else d // 36000,
            "DecMinutes": d % 36000 // 600, "DecSeconds": d % 600 / 10.0}


def _collection(ids: _Ids, kind: str, makers, parent: str) -> dict:
    out = {"$id": ids.new(), "$type": kind, "$values": []}
    out["$values"] = [m(ids, parent) for m in makers]
    return out


def item(kind: str, attempts: int = 1, **fields):
    """An instruction; fields may hold a function (ids) -> value for a nested object, numbered in its place."""
    def make(ids, parent):
        out = {"$id": ids.new(), "$type": f"{_SEQ}.SequenceItem.{kind}, {_SEQ}"}
        for k, v in fields.items():
            out[k] = v(ids) if callable(v) else v
        out.update({"Parent": {"$ref": parent}, "ErrorBehavior": 0, "Attempts": attempts})
        return out
    return make


def condition(kind: str, **fields):
    def make(ids, parent):
        out = {"$id": ids.new(), "$type": f"{_SEQ}.Conditions.{kind}, {_SEQ}"}
        for k, v in fields.items():
            out[k] = v(ids) if callable(v) else v
        out["Parent"] = {"$ref": parent}
        return out
    return make


def container(kind: str, name, items=(), conditions=(), triggers=(), extra=None):
    """A container. extra: a function (ids) -> the fields NINA writes before "Strategy" (a target's)."""
    def make(ids, parent):
        me = ids.new()
        out = {"$id": me, "$type": f"{_SEQ}.Container.{kind}, {_SEQ}"}
        if extra:
            out.update(extra(ids))
        out.update({"Strategy": _strategy(), "Name": name})
        out["Conditions"] = _collection(ids, _CONDITIONS, conditions, me)
        out["IsExpanded"] = True
        out["Items"] = _collection(ids, _ITEMS, items, me)
        out["Triggers"] = _collection(ids, _TRIGGERS, triggers, me)
        out["Parent"] = {"$ref": parent} if parent else None
        out.update({"ErrorBehavior": 0, "Attempts": 1})
        return out
    return make


def flip_trigger(ids, parent):
    out = {"$id": ids.new(), "$type": f"{_SEQ}.Trigger.MeridianFlip.MeridianFlipTrigger, {_SEQ}",
           "Parent": {"$ref": parent}}
    out["TriggerRunner"] = container("SequentialContainer", None)(ids, None)
    return out


def _clock(jd: float, tz: str) -> dict:
    t = sky.to_local(jd + 0.5 / 86400.0, tz)               # to the nearest second (to_local cuts)
    return {"Hours": t.hour, "Minutes": t.minute, "MinutesOffset": 0, "Seconds": t.second,
            "SelectedProvider": dict(_CLOCK)}


def _num(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def min_alt(options: dict | None) -> float:
    x = _num((options or {}).get("nina_min_alt"))
    return DEFAULT_MIN_ALT if x is None or not 0.0 <= x < 90.0 else x


def wait_between(t: Target | None, exposure_s: float, optics: Optics | None) -> float:
    """Seconds NINA waits after each frame: only for a target with its own "Seconds between frames": that interval
    less the exposure and the camera's download time (Setup's per-frame overhead, else 3 s)."""
    if t is None or not t.cycle_s:
        return 0.0
    ov = _num(getattr(optics, "frame_overhead_s", None))
    return max(0.0, round(float(t.cycle_s) - float(exposure_s) - (3.0 if ov is None else ov), 1))


def _same_place(a, b) -> bool:
    return a is not None and float(sky.sep_deg(a["ra"], a["dec"], b["ra"], b["dec"])) < 1.0 / 60.0


def plan(night, targets_by_id, site: Site, optics: Optics | None = None, options: dict | None = None) -> dict:
    """What the sequence does, before it is written: {"runs": [...], "skipped": [names with why], "warn": [...],
    "notes": [...]}. A run: name, ra, dec (the field center when the target has one), wait (JD the instruction set
    starts), start, end (JD), first (JD of the first frame), exposure, gap_s, count, autofocus, defocus (steps moved,
    signed), flip."""
    from planner import _defocused, _opts
    o = _opts(options)
    n = night if isinstance(night, NightPlan) else NightPlan.from_dict(night)
    limit = min_alt(o)
    slew, focus = float(o["overhead_slew_min"]) * MIN, float(o["overhead_focus_min"]) * MIN
    steps = int(_num(o.get("nina_defocus_steps")) or 0)
    each = bool(o.get("focus_each_target"))
    out = {"runs": [], "skipped": [], "warn": [], "notes": []}
    warn, notes = out["warn"], out["notes"]

    def hh(jd):
        return sky.hhmm(jd, site.tz)

    blocks = sorted((Block.from_dict(b) if isinstance(b, dict) else b for b in n.blocks or []),
                    key=lambda b: (b.start, b.end))
    marked = [b.name for b in blocks if (b.status or "planned") != "planned"]
    if marked:
        notes.append(f"Left out, already marked: {', '.join(dict.fromkeys(marked))}.")
    prev, prev_end, defocused_now = None, None, False
    for b in blocks:
        if (b.status or "planned") != "planned":
            continue
        t = export._target((targets_by_id or {}).get(b.target_id))
        name = export.nina_name(t.name if (t is not None and b.control_for) else b.name)
        ra, dec = export.export_coords(b, targets_by_id)
        if ra is None:
            out["skipped"].append(f"{name} (no coordinates)")
            continue
        if not b.exposure_s or float(b.exposure_s) <= 0:
            out["skipped"].append(f"{name} (no exposure)")
            continue
        if b.end - b.start < MIN:
            out["skipped"].append(f"{name} (its block ends before it starts)")
            continue
        # the part of the block above the altitude limit: NINA stops a setting target by itself, but would start a
        # rising one below it
        k = max(2, int(math.ceil((b.end - b.start) * 1440.0)) + 1)
        jd = np.linspace(b.start, b.end, k)
        high = np.nonzero(np.asarray(sky.target_alt(ra, dec, site, jd), dtype=float) >= limit)[0]
        if not len(high) or jd[high[-1]] - jd[high[0]] < MIN:
            out["skipped"].append(f"{name} (never above {limit:g}° in its block)")
            continue
        first, last = float(jd[high[0]]), float(jd[high[-1]])
        cuts = []
        if high[0] > 0:
            cuts.append((first - b.start, f"{name} starts at {hh(first)}, when it reaches {limit:g}° (planned "
                                          f"{hh(b.start)})."))
        if high[-1] < k - 1:
            cuts.append((b.end - last, f"{name} stops at about {hh(last)}, when it sinks to {limit:g}° (planned "
                                       f"{hh(b.end)})."))
        run = {"name": name, "ra": ra, "dec": dec, "end": float(b.end), "exposure": float(b.exposure_s),
               "gap_s": wait_between(t, b.exposure_s, optics), "count": int(b.count) if b.count else None,
               "flip": bool(b.flip_in_block) and (site.mount or "GEM").lower() != "altaz", "start": first}
        same = _same_place(prev, run)
        want = _defocused(t)
        roomy = prev_end is None or prev_end + slew + focus <= first + 1e-9
        # a defocused run always focuses first: its steps count from there, whatever ran (or was skipped) before it
        af = roomy or bool(want and steps) or defocused_now or (each and not same)
        lead = slew + (focus if af else 0.0)
        late = (prev_end - (first - lead)) * 1440.0 if prev_end is not None else 0.0
        if late > 0 and first + late * MIN > last - MIN:
            out["skipped"].append(f"{name} (no time left after {prev['name']} ends at {hh(prev_end)})")
            continue
        for cut, words in cuts:
            (warn if cut * 1440.0 > TRIM_MIN else notes).append(words)
        run["autofocus"] = af
        if want and not steps:
            warn.append(f"{name} is a defocus target, but Setup has no defocus steps: it will be shot in focus.")
        run["defocus"] = steps if want else 0
        defocused_now = bool(want and steps)
        run["wait"] = first - lead
        if late > LATE_MIN:
            words = (f"{name}: first frame about {late:.0f} min after its planned {hh(first)} ({prev['name']} ends at "
                     f"{hh(prev_end)}, then slew{' and autofocus' if af else ''}).")
            (notes if same and not af and late * MIN <= slew + 1e-9 else warn).append(words)
        if not af and not same:
            notes.append(f"No autofocus before {name}: the plan leaves no time for one.")
        if run["flip"] and defocused_now:
            warn.append(f"{name} flips while defocused: untick Auto Focus after Flip in NINA, or the flip puts it "
                        "back in focus.")
        out["runs"].append(run)
        prev, prev_end = run, last
    runs = out["runs"]
    if runs and sky.to_local(runs[0]["wait"], site.tz).utcoffset() != sky.to_local(runs[-1]["end"],
                                                                                  site.tz).utcoffset():
        warn.append("The clocks change during this night, and NINA goes by the clock: the times after the change can "
                    "be an hour off.")
    return out


def sequence(night, targets_by_id, site: Site, optics: Optics | None = None, options: dict | None = None,
             name: str = "") -> tuple[dict | None, dict]:
    """(the sequence as NINA's JSON objects, the plan it was made from); None when no target can be run."""
    p = plan(night, targets_by_id, site, optics, options)
    runs = p["runs"]
    if not runs:
        return None, p
    o = dict(options or {})
    n = night if isinstance(night, NightPlan) else NightPlan.from_dict(night)
    pa = export.nina_angle(optics, options)
    gain = _num(getattr(optics, "gain", None))
    offset = _num(o.get("nina_offset"))
    cool = _num(o.get("nina_cool_c"))
    binning = max(1, int(getattr(optics, "binning", 1) or 1))
    limit = min_alt(o)

    def wait_until(jd):
        return item("Utility.WaitForTime", **_clock(jd, site.tz))

    def target(run):
        ra, dec = run["ra"], run["dec"]
        xy = lambda ids: _coords(ids, ra, dec)                                    # noqa: E731
        shoot = [item("Imaging.TakeExposure", ExposureTime=run["exposure"], Gain=-1 if gain is None else int(gain),
                      Offset=-1 if offset is None else int(offset),
                      Binning=lambda ids: {"$id": ids.new(), "$type": "NINA.Core.Model.Equipment.BinningMode, "
                                                                      "NINA.Core", "X": binning, "Y": binning},
                      ImageType="LIGHT", ExposureCount=0)]
        if run["gap_s"] > 0:
            shoot.append(item("Utility.WaitForTimeSpan", Time=float(run["gap_s"])))
        stops = [condition("AltitudeCondition", HasDsoParent=True, Data=lambda ids: {
            "$id": ids.new(), "$type": f"{_SEQ}.SequenceItem.Utility.WaitLoopData, {_SEQ}", "Coordinates": xy(ids),
            "Offset": float(limit), "Comparator": LESS_THAN})]
        if run["count"]:
            stops.append(condition("LoopCondition", CompletedIterations=0, Iterations=run["count"]))
        # the mount rests until this target's time: it never follows the last target past the meridian or down
        steps = [item("Guider.StopGuiding"), item("Telescope.SetTracking", TrackingMode=TRACK_STOPPED),
                 wait_until(run["wait"]), item("Telescope.SetTracking", TrackingMode=TRACK_SIDEREAL),
                 item("Platesolving.Center", Inherited=True, Coordinates=xy),
                 item("Guider.StartGuiding", ForceCalibration=False)]
        if run["autofocus"]:
            steps.append(item("Autofocus.RunAutofocus"))
        if run["defocus"]:
            steps.append(item("Focuser.MoveFocuserRelative", RelativePosition=run["defocus"]))
        steps.append(wait_until(run["start"]))
        # the flip belongs to the exposures: on the whole target it would be judged once with the mount still at the
        # last one
        steps.append(container("SequentialContainer", "Exposures", shoot, stops, [flip_trigger] if run["flip"] else []))

        def extra(ids):
            return {"Target": {"$id": ids.new(), "$type": "NINA.Astrometry.InputTarget, NINA.Astrometry",
                               "Expanded": True, "TargetName": run["name"], "PositionAngle": pa,
                               "InputCoordinates": xy(ids)},
                    "ExposureInfoListExpanded": False,
                    "ExposureInfoList": {"$id": ids.new(), "$type": _EXPOSURE_INFO, "$values": []}}
        return container("DeepSkyObjectContainer", run["name"], steps,
                         [condition("TimeCondition", **_clock(run["end"], site.tz)),
                          condition("LoopCondition", CompletedIterations=0, Iterations=1)], extra=extra)

    start = [item("Camera.CoolCamera", Temperature=cool, Duration=0.0)] if cool is not None else []
    # still until the first target's time: a parked mount stays parked (UnPark starts tracking on some mounts), one
    # left unparked stops tracking
    start += [item("Telescope.SetTracking", TrackingMode=TRACK_STOPPED), wait_until(runs[0]["wait"]),
              item("Telescope.UnparkScope")]
    end = [item("Guider.StopGuiding"), item("Telescope.SetTracking", TrackingMode=TRACK_STOPPED),
           item("Telescope.ParkScope", attempts=PARK_ATTEMPTS)]
    if cool is not None:
        end.append(item("Camera.WarmCamera", Duration=0.0))
    root = container("SequenceRootContainer", name or f"SHOBS-SCHED {str(n.date)[:10]}",
                     [container("StartAreaContainer", "Start", start),
                      container("TargetAreaContainer", "Targets", [target(r) for r in runs]),
                      container("EndAreaContainer", "End", end)])(_Ids(), None)
    return root, p


def text(root: dict) -> str:
    """The file's text: NINA's own layout (two spaces, Windows line ends)."""
    return json.dumps(root, indent=2, ensure_ascii=False).replace("\n", "\r\n") + "\r\n"


def flip_words(p: dict, site: Site) -> str:
    """What to set in NINA for the planned flips, "" when no target flips."""
    names = [r["name"] for r in p["runs"] if r["flip"]]
    if not names:
        return ""
    late = site.flip_delay()
    return (f"Meridian flip for {', '.join(dict.fromkeys(names))}: in NINA, Options > Imaging > Auto Meridian Flip, set "
            f"Minutes after Meridian to {late:g}" + (f" and Max Minutes after Meridian to at least {late:g}" if late
                                                    else "") + ".")


def summary(p: dict, site: Site, optics: Optics | None, options: dict | None) -> tuple[str, list[str], list[str]]:
    """(one line on what the file runs, the ⚠ sentences, the plain ones) for the page's result line."""
    o = dict(options or {})
    lines = [f"{r['name']} {sky.hhmm(r['start'], site.tz)}–{sky.hhmm(r['end'], site.tz)}"
             + (f" or {r['count']} frames" if r["count"] else "") for r in p["runs"]]
    warn = list(p["warn"])
    if p["skipped"]:
        warn.insert(0, f"Left out: {', '.join(p['skipped'])}.")
    notes = list(p["notes"])
    flip = flip_words(p, site)
    if flip:
        notes.insert(0, flip)
    own = [w for w, x in (("gain", getattr(optics, "gain", None)), ("offset", o.get("nina_offset")))
           if _num(x) is None]
    if own:
        notes.append(f"No {' or '.join(own)} in Setup: NINA uses the camera's own.")
    if _num(o.get("nina_cool_c")) is None:
        notes.append("No camera temperature in Setup: the file does not cool or warm the camera.")
    return "; ".join(lines), warn, notes
