"""The History page's rows, summary and CSV (1.5.0, GitHub #8; John's calls 5 Dec 2026).

What is shown: every record in the schedule's history (nights that rolled off), plus the nights still in the schedule
that are already past (before tonight), plus any block of a later night that is already marked (a night marked
before it rolled off). Times are on the site clock, as everywhere in SHOBS-SCHED.

Status words: Done, Partial, Clouded out, Not marked, and Replaced: a never-marked block whose time overlaps a Done or
Partial block on the same night, by that block's planned or recorded times (the plan changed on the night; it is
greyed and not counted). Records from before
1.5.0 have no times, so for them "the same night has a Done or Partial" is enough.

Pure Python (no Tk): the page and the tests both use it."""
from __future__ import annotations

import csv
import io
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date, timedelta

import sky
from models import STATUS_LABELS, Schedule

NOT_MARKED = "Not marked"
REPLACED = "Replaced"
COUNTED = ("done", "partial")
SORTS = ("night", "target")


@dataclass
class Row:
    night: str                       # ISO date the night starts on
    name: str
    target_id: str = ""
    mode: str = ""
    status: str = "planned"          # done / partial / clouded / planned
    word: str = ""                   # what the Status column says (Replaced included)
    start: float | None = None       # planned, JD
    end: float | None = None
    minutes: float = 0.0             # planned
    exposure_s: float | None = None  # planned
    frames: int | None = None
    actual_start: float | None = None
    actual_end: float | None = None
    actual_exposure_s: float | None = None
    actual_frames: int | None = None
    source: str = ""
    note: str = ""
    old: bool = False                # a record from before 1.5.0 (no times kept)
    replaced: bool = False
    extra: dict = field(default_factory=dict)

    def recorded(self) -> bool:
        return self.actual_start is not None and self.actual_end is not None

    def actual_minutes(self) -> float | None:
        """Minutes observed: recorded where there is a record, else the planned length (as planned); None when
        nothing was observed (Clouded out, Not marked, Replaced)."""
        if self.replaced or self.status not in COUNTED:
            return None
        if self.recorded():
            return max(0.0, (self.actual_end - self.actual_start) * 1440.0)
        return self.minutes


def _f(x):
    try:
        f = float(x)
    except (TypeError, ValueError):
        return None
    return f if f == f else None


def _row(rec: dict) -> Row:
    st = str(rec.get("status") or "planned")
    if st not in STATUS_LABELS:
        st = "planned"
    frames = rec.get("frames")
    af = rec.get("actual_frames")
    return Row(night=str(rec.get("date") or ""), name=str(rec.get("name") or "?"),
               target_id=str(rec.get("target_id") or ""), mode=str(rec.get("mode") or ""), status=st,
               start=_f(rec.get("start")), end=_f(rec.get("end")), minutes=_f(rec.get("minutes")) or 0.0,
               exposure_s=_f(rec.get("exposure_s")), frames=int(frames) if _f(frames) is not None else None,
               actual_start=_f(rec.get("actual_start")), actual_end=_f(rec.get("actual_end")),
               actual_exposure_s=_f(rec.get("actual_exposure_s")),
               actual_frames=int(af) if _f(af) is not None else None,
               source=str(rec.get("actual_source") or ""), note=str(rec.get("note") or ""),
               old="start" not in rec)


def collect(schedule: Schedule, tonight_iso: str) -> list[Row]:
    """Every row the page shows (unsorted), with Replaced worked out."""
    import planner                                     # (planner pulls numpy: only when the page is shown)
    # Fable review R1-3: a night still in the schedule (built again from a typed past first night) is shown from
    # the schedule's newer plan; its older never-marked history records are not shown twice
    in_schedule = {n.get("date") for n in (schedule.nights or []) if isinstance(n, dict)}
    recs = [r for r in (schedule.history or []) if isinstance(r, dict) and not r.get("scheduled")
            and not (r.get("date") in in_schedule and (r.get("status") or "planned") == "planned")]
    for n in schedule.nights_obj():
        for b in n.blocks_obj():
            if n.date < tonight_iso or (b.status or "planned") != "planned":
                recs.append(planner.history_record(n.date, b))
    rows = [_row(r) for r in recs]
    by_night = defaultdict(list)
    for r in rows:
        by_night[r.night].append(r)
    for night_rows in by_night.values():
        kept = [r for r in night_rows if r.status in COUNTED]
        for r in night_rows:
            if r.status != "planned" or not kept:
                continue
            for k in kept:
                if r.start is None or r.end is None or k.start is None or k.end is None:
                    r.replaced = True          # a record from before 1.5.0: the same night is enough
                    break
                # the kept block's planned slot (any overlap), or its recorded one covering at least half of this
                # block (observed in its place; a Done block running a few minutes long replaces nothing)
                if r.start < k.end and k.start < r.end:
                    r.replaced = True
                    break
                if k.recorded():
                    cover = min(r.end, k.actual_end) - max(r.start, k.actual_start)
                    if cover >= 0.5 * (r.end - r.start) > 0:
                        r.replaced = True
                        break
    for r in rows:
        r.word = REPLACED if r.replaced else (NOT_MARKED if r.status == "planned" else STATUS_LABELS[r.status])
    return rows


def sort_rows(rows: list[Row], by: str = "night", column: str | None = None, reverse: bool = False) -> list[Row]:
    """by: "night" (newest first, then by time) or "target" (A–Z, nights newest first). column: a heading clicked
    (sorts by that column; reverse flips it)."""
    def t(r):
        return r.start if r.start is not None else 0.0
    if column:
        keyf = {"night": lambda r: (r.night, t(r)), "target": lambda r: (r.name.lower(), r.night),
                "mode": lambda r: (r.mode, r.night), "status": lambda r: (r.word, r.night),
                "planned": lambda r: (r.minutes, r.night),
                "actual": lambda r: (r.actual_minutes() or -1, r.night),
                "exposure": lambda r: ((r.actual_exposure_s if r.recorded() else r.exposure_s) or 0, r.night),
                "frames": lambda r: ((r.actual_frames if r.recorded() else r.frames) or 0, r.night),
                "note": lambda r: (r.note.lower(), r.night)}.get(column)
        if keyf is not None:
            return sorted(rows, key=keyf, reverse=reverse)
    if by == "target":
        out = sorted(rows, key=lambda r: (-_ord(r.night), t(r)))
        return sorted(out, key=lambda r: r.name.lower())
    return sorted(rows, key=lambda r: (-_ord(r.night), t(r)))


def _ord(iso: str) -> int:
    try:
        return date.fromisoformat(iso).toordinal()
    except ValueError:
        return 0


def night_words(iso: str, style="dmy") -> str:
    """The History table's night, in Setup's Dates choice with the year (Fable SCHED-8)."""
    try:
        d = date.fromisoformat(iso)
    except ValueError:
        return iso
    return sky.day_text(d, style, year=True)


def _num(x) -> str:
    if x is None:
        return ""
    return f"{x:g}" if x != int(x) else str(int(x))


def cells(r: Row, tz: str, style="dmy") -> dict:
    """The table's text for a row (site clock)."""
    planned = (f"{sky.hhmm(r.start, tz)}–{sky.hhmm(r.end, tz)}" if r.start is not None and r.end is not None
               else f"{r.minutes:.0f} min")
    if r.replaced:
        actual = "not counted"
    elif r.status in COUNTED:
        if r.recorded():
            actual = (f"{sky.hhmm(r.actual_start, tz)}–{sky.hhmm(r.actual_end, tz)} "
                      f"({r.actual_minutes():.0f} min)")
        else:
            actual = "as planned (not recorded)" if r.old else f"as planned ({r.minutes:.0f} min)"
    else:
        actual = "—"
    if r.status in COUNTED and not r.replaced:
        exp = r.actual_exposure_s if r.recorded() else r.exposure_s
        fr = r.actual_frames if r.recorded() else r.frames
    else:
        exp = fr = None
    return {"night": night_words(r.night, style), "target": r.name, "mode": r.mode or "—", "status": r.word,
            "planned": planned, "actual": actual, "exposure": f"{_num(exp)} s" if exp else "—",
            "frames": str(fr) if fr else "—", "note": r.note}


def summary(rows: list[Row]) -> dict:
    """What the summary lines say, for the rows shown. Replaced rows are not counted anywhere."""
    live = [r for r in rows if not r.replaced]
    nights = sorted({r.night for r in live})
    clear = sorted({r.night for r in live if r.status == "done"})
    planned_h = sum(r.minutes for r in live) / 60.0
    observed_h = sum(r.actual_minutes() or 0.0 for r in live) / 60.0
    per = defaultdict(Counter)
    for r in live:
        per[r.name][r.status] += 1
    per_target = []
    for name in sorted(per, key=lambda n: (-sum(per[n].values()), n.lower())):
        c = per[name]
        bits = [f"{c[k]} {w}" for k, w in (("done", "Done"), ("partial", "Partial"), ("clouded", "Clouded"),
                                           ("planned", "not marked")) if c[k]]
        per_target.append((name, ", ".join(bits)))
    weeks = defaultdict(lambda: [set(), set()])
    for r in live:
        try:
            d = date.fromisoformat(r.night)
        except ValueError:
            continue
        monday = d - timedelta(days=d.weekday())
        weeks[monday][0].add(r.night)
        if r.status == "done":
            weeks[monday][1].add(r.night)
    by_week = [(m, len(v[1]), len(v[0])) for m, v in sorted(weeks.items(), reverse=True)]
    return {"nights": len(nights), "clear": len(clear),
            "clear_pct": round(100.0 * len(clear) / len(nights)) if nights else 0,
            "observed_h": observed_h, "planned_h": planned_h,
            "not_marked": sum(1 for r in live if r.status == "planned"),
            "replaced": len(rows) - len(live), "per_target": per_target, "by_week": by_week}


CSV_COLUMNS = ("Night", "Target", "Mode", "Status", "Planned start", "Planned end", "Planned min",
               "Actual start", "Actual end", "Actual min", "Exposure s", "Frames", "Recorded from", "Note")


def to_csv(rows: list[Row], tz: str, version: str) -> str:
    """The rows shown, as CSV text: the table's columns plus planned and actual minutes, times on the site clock
    (HH:MM), a first line saying what it is."""
    buf = io.StringIO()
    buf.write(f"# SHOBS-SCHED {version} history; times on the site clock ({tz}); {len(rows)} rows\n")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(CSV_COLUMNS)
    for r in rows:
        am = r.actual_minutes()
        rec = r.recorded()
        exp = r.actual_exposure_s if rec else (r.exposure_s if r.status in COUNTED and not r.replaced else None)
        fr = r.actual_frames if rec else (r.frames if r.status in COUNTED and not r.replaced else None)
        w.writerow([r.night, r.name, r.mode, r.word,
                    sky.hhmm(r.start, tz) if r.start is not None else "",
                    sky.hhmm(r.end, tz) if r.end is not None else "", f"{r.minutes:.0f}",
                    sky.hhmm(r.actual_start, tz) if rec else "", sky.hhmm(r.actual_end, tz) if rec else "",
                    f"{am:.0f}" if am is not None else "", _num(exp), fr if fr is not None else "",
                    {"frames": "frames", "form": "typed"}.get(r.source, "as planned" if am is not None else ""),
                    r.note])
    return buf.getvalue()
