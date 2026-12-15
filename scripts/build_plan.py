#!/usr/bin/env python3
"""Build data/plan.js for the 12-month run + kettlebell plan.

The plan is a **dated Norwegian singles progression**, Dec 14 2026 -> Oct 3
2027, split into five phases. Session content, run time, intensity, details,
kettlebell work and notes are read from the "Daily Schedule" sheet of
Training Plan (1).xlsx, so the website always matches the spreadsheet.

Stable week (once established, 6 running days, Sunday off):

    Sun  rest from running + KB A (hinge & press)
    Mon  Quality 1: longest sub-threshold (freshest day)
    Tue  easy Z2 + KB B (upper & core)
    Wed  Quality 2: medium sub-threshold
    Thu  easy Z2 + KB C (squat, single-leg & carry)
    Fri  Quality 3: shortest sub-threshold
    Sat  long run, easy

Sub-threshold is MODERATE (RPE 5-6, HR <=165), not hard. The dated plan starts
with a 4-week fresh-start build (3 -> 6 running days), has a 5K time trial on
Sat 2027-02-06, then builds to Bloomsday 12K on Sun 2027-05-02 (goal sub-50:00)
and continues with a general singles block. Paces are effort-based until the
5K time trial; sessions on or before 2027-02-06 carry `effortOnly: true`.

Out-of-range dates fall back to the repeating singles weekly template so the
app can resolve *any* date. Zones/paces come from the workbook's
"Zones & Sessions" sheet.

Run: python3 scripts/build_plan.py
"""

import datetime
import json
import os
import re

import openpyxl

WEEKDAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
XLSX = os.path.join(ROOT, "Training Plan (1).xlsx")
OUT_JS = os.path.join(ROOT, "data", "plan.js")
OUT_JSON = os.path.join(ROOT, "data", "plan.json")

# --- Fallback weekly template (only used outside the dated plan window) -------
KB_A = ("KB A – Hinge & Press (~35'): One-arm swings 4×10 each | "
        "Single-leg RDL (one KB) 3×8 each | Double-KB press 4×5 | "
        "Renegade row 3×5 each | Turkish get-up 3×2 each | Double farmer carry 4×40s")
KB_B = ("KB B – Upper & Core (~25'): Halos 3×8 each way | Double-KB press 4×5 | "
        "Double-KB bent-over row 4×8 | Turkish get-up 3×2 each | "
        "Windmill 2×5 each | Dead bug 3×8 each")
KB_C = ("KB C – Squat, Single-Leg & Carry (~35'): Double-KB front squat 4×8 | "
        "Rear-foot-elevated split squat (goblet) 3×6 each | "
        "Single-leg calf raise 3×12 each | Step-up (stair/low box, double KB) 3×8 each | "
        "Rack carry (one KB) 3×45s each | Side plank 3×35s each")

EASY_HR = "Zone 2 – easy (RPE 3–4; HR ≤133)"
SUB_HR = "Sub-threshold – RPE 5–6; HR ≤165 (moderate, not hard)"

# Session kind -> zone code (drives the app's colour chips).
ZONE_BY_KIND = {
    "subthreshold": "Z3",
    "threshold": "Z4",
    "vo2": "Z5",
    "speed": "SPD",
    "easy": "Z2",
    "long": "Z2",
    "test": "TEST",
    "rest": "",
}

# Offsets documented in the "Zones & Sessions" sheet (seconds per mile vs. the
# 20-min TT pace). Only used to re-derive the pace text when the sheet's formula
# cache is empty — openpyxl drops cached values whenever the workbook is edited
# programmatically, so the "yellow edit me" cell B4 still works after a scripted
# edit. Edit the rule text in the sheet and mirror it here if you change them.
PACE_OFFSETS = [
    ("easy", 100, 150),
    ("sub-threshold", 25, 35),
    ("lactate threshold", 15, 20),
    ("vo2", -10, -5),
]


def clean(value):
    if value is None:
        return None
    text = str(value).strip()
    if text in {"", "—", "–", "-", "--", "n/a", "N/A"}:
        return None
    return text


def easy_run(minutes, strides=False):
    details = "Easy aerobic run %d' (Zone 2, talk-test pace)" % minutes
    if strides:
        details += " | finish with 5×15s strides (relaxed-fast, 45–60s walk/jog between)"
    return details


def build_week(variant):
    """Return the 7 fallback template entries (Sun..Sat) for the singles week."""
    entries = [
        {
            "session": "Rest from running + KB A",
            "kind": "rest", "zone": "", "runMin": 0, "intensity": "—",
            "details": "No running — kettlebell session only.",
            "kb": KB_A, "kbCode": "A",
            "notes": "Strength day. Stop each set ~2 reps shy of failure; quality running always wins.",
        },
        {
            "session": "Quality 1: Sub-Threshold (long)",
            "kind": "subthreshold", "zone": "Z3", "runMin": 44, "intensity": SUB_HR,
            "details": ("WU 10' easy jog + drills | 3×8' @ sub-threshold — effort only "
                        "(RPE 5–6, HR ≤165; 1' easy jog between) | CD 8' easy"),
            "kb": None, "kbCode": None,
            "notes": "Longest sub-threshold of the week — you are freshest here. Last rep ≈ first rep.",
        },
        {
            "session": "Easy Run", "kind": "easy", "zone": "Z2", "runMin": 24,
            "intensity": EASY_HR,
            "details": ("Easy aerobic run 24' (Zone 2, talk-test pace; HR ≤133 — a ceiling, "
                        "not a target)"),
            "kb": KB_B, "kbCode": "B",
            "notes": ("Keep it genuinely easy. KB B after the run or later, ~25–30'; stop "
                      "2 reps shy of failure."),
        },
        {
            "session": "Quality 2: Sub-Threshold (medium)",
            "kind": "subthreshold", "zone": "Z3", "runMin": 35, "intensity": SUB_HR,
            "details": ("WU 8' easy jog + drills | 4×4' @ sub-threshold — effort only "
                        "(RPE 5–6, HR ≤165; 1' easy jog between) | CD 8' easy"),
            "kb": None, "kbCode": None,
            "notes": "Medium session: controlled. If RPE runs high or form degrades, cut it short.",
        },
        {
            "session": "Easy Run", "kind": "easy", "zone": "Z2", "runMin": 18,
            "intensity": EASY_HR,
            "details": ("Easy aerobic run 18' (Zone 2, talk-test pace; HR ≤133 — a ceiling, "
                        "not a target)"),
            "kb": KB_C, "kbCode": "C",
            "notes": ("Easy and flat. KB C after the run (30–35'). If legs are heavy, trim "
                      "sets — never compromises Friday's quality or Saturday's long run."),
        },
        {
            "session": "Quality 3: Sub-Threshold (short)",
            "kind": "subthreshold", "zone": "Z3", "runMin": 25, "intensity": SUB_HR,
            "details": ("WU 8' easy jog + drills | 3×3' @ sub-threshold — effort only "
                        "(RPE 5–6, HR ≤165; 1' easy jog between) | CD 6' easy"),
            "kb": None, "kbCode": None,
            "notes": "Shortest session of the week. Stop at the planned reps even if you feel good.",
        },
        {
            "session": "Long Run", "kind": "long", "zone": "Z2", "runMin": 55,
            "intensity": EASY_HR,
            "details": ("Long run 55' easy (Zone 2; HR ≤133). Steady and relaxed — finish "
                        "feeling you could run 10–15' more."),
            "kb": None, "kbCode": None,
            "notes": "Easy means easy. Walk the hills; HR ≤133 is a ceiling, not a target.",
        },
    ]
    for i, e in enumerate(entries):
        e["dow"] = i
        e["weekday"] = WEEKDAYS[i]
        e["variant"] = variant
    return entries


# --- Phases (the dated schedule lives in the workbook) ------------------------
PHASES = [
    ("1 Fresh Start — Rebuild", "2026-12-14", "2027-01-10"),
    ("2 Singles Base + 5K TT", "2027-01-11", "2027-02-07"),
    ("3 Singles Build — Sub-50 12K", "2027-02-08", "2027-04-18"),
    ("4 Bloomsday Race Block", "2027-04-19", "2027-05-02"),
    ("5 Post-Bloomsday — General Singles", "2027-05-03", "2027-10-03"),
]


def phase_for(iso):
    for name, start, end in PHASES:
        if start <= iso <= end:
            return name
    return None


def classify(session):
    """Map a sheet session name to an app 'kind'."""
    s = (session or "").lower()
    if s.startswith("race"):
        return "test"
    if "time trial" in s:
        return "test"
    # Norwegian singles: sub-threshold is *moderate*, so it gets its own kind and
    # must be tested before the plain "threshold" match below.
    if "sub-threshold" in s or "subthreshold" in s:
        return "subthreshold"
    if "threshold" in s:
        return "threshold"
    if "vo2" in s:
        return "vo2"
    if "hill" in s or "sprint" in s or "stride" in s:
        return "speed"
    if s.startswith("long"):
        return "long"
    if s.startswith("easy"):
        return "easy"
    if s.startswith("rest"):
        return "rest"
    return "easy"


def fmt_pace(seconds):
    seconds = int(round(seconds))
    return "%d:%02d" % (seconds // 60, seconds % 60)


def derive_pace(name, tt_secs):
    """Pace text for a zone, derived from the 20-min TT pace when the sheet's
    cached formula result is unavailable."""
    if tt_secs is None:
        return None
    key = (name or "").lower()
    for prefix, lo, hi in PACE_OFFSETS:
        if key.startswith(prefix):
            return "%s – %s" % (fmt_pace(tt_secs + lo), fmt_pace(tt_secs + hi))
    return None


def split_kb(text):
    """Return (exercise_list, kb_code) with the 'KB X – Title (...):' header removed."""
    if text is None:
        return None, None
    m = re.match(r"^KB\s+([ABC])\b", text)
    code = m.group(1) if m else None
    body = re.sub(r"^KB\s+[A-Z]\s*[–-]\s*[^:]*:\s*", "", text).strip()
    return (body or None), code


def js_dow(dt):
    return (dt.weekday() + 1) % 7  # JS getDay(): Sun=0 .. Sat=6


def as_int(value):
    if isinstance(value, float):
        return int(value)
    if isinstance(value, int):
        return value
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def parse_schedule(wb):
    """Read the Daily Schedule sheet into (schedule, weeks, phases)."""
    ws = wb["Daily Schedule"]
    rows = list(ws.iter_rows(values_only=True))

    header = next((i for i, r in enumerate(rows) if clean(r[0]) == "Week"), None)
    if header is None:
        raise RuntimeError("Daily Schedule: header row not found")

    schedule = {}

    for row in rows[header + 1:]:
        dt = row[1]
        if not isinstance(dt, (datetime.datetime, datetime.date)):
            continue
        if isinstance(dt, datetime.datetime):
            dt = dt.date()
        session = clean(row[4])
        if not session:
            continue

        iso = dt.isoformat()
        kind = classify(session)
        kb_body, kb_code = split_kb(clean(row[8]))
        week = as_int(row[0])
        run_min = as_int(row[5])
        phase = clean(row[3])

        schedule[iso] = {
            "session": session,
            "kind": kind,
            "zone": ZONE_BY_KIND.get(kind, ""),
            "runMin": run_min,
            "intensity": clean(row[6]) or "—",
            "details": clean(row[7]) or "",
            "kb": kb_body,
            "kbCode": kb_code,
            "notes": clean(row[9]),
            "week": week,
            "phase": phase,
            "dow": js_dow(dt),
            "weekday": dt.strftime("%a"),
        }

    return schedule


def aggregate(schedule):
    """Recompute per-week totals and the phase list from a finished schedule."""
    weeks = {}
    for iso in sorted(schedule):
        e = schedule[iso]
        phase = phase_for(iso)
        if phase:
            e["phase"] = phase

        agg = weeks.get(e["week"])
        if agg is None:
            agg = weeks[e["week"]] = {
                "week": e["week"], "phase": e.get("phase"),
                "start": iso, "end": iso,
                "longMin": 0, "totalRunMin": 0, "quality": 0, "moderate": 0,
                "_phase_counts": {},
            }
        agg["start"] = min(agg["start"], iso)
        agg["end"] = max(agg["end"], iso)
        if e.get("phase"):
            agg["_phase_counts"][e["phase"]] = agg["_phase_counts"].get(e["phase"], 0) + 1
        agg["totalRunMin"] += e.get("runMin") or 0
        if e.get("kind") == "long":
            agg["longMin"] = max(agg["longMin"], e.get("runMin") or 0)
        if e.get("kind") in ("threshold", "vo2", "speed"):
            agg["quality"] += 1
        if e.get("kind") == "subthreshold":
            agg["moderate"] += 1

    ordered = [weeks[k] for k in sorted(weeks)]
    # The app's week grid is Sun -> Sat while the singles block runs Mon -> Sun,
    # so the first block week and the week closing on the time trial straddle a
    # phase boundary. Label each week by the phase most of its days belong to.
    for w in ordered:
        counts = w.pop("_phase_counts", {})
        if counts:
            w["phase"] = max(counts, key=counts.get)
    phases = [{"name": n, "start": s, "end": e} for n, s, e in PHASES]
    return ordered, phases


def parse_zones(wb, tt_miles=None):
    try:
        tt_secs = 1200.0 / float(tt_miles) if tt_miles else None
    except (TypeError, ValueError):
        tt_secs = None

    ws = wb["Zones & Sessions"]
    rows = list(ws.iter_rows(values_only=True))
    zones = []
    started = False
    for row in rows:
        c0 = clean(row[0])
        if c0 and c0.lower().startswith("intensity system"):
            started = True
            continue
        if not started or not c0:
            continue
        if clean(row[2]) is None and clean(row[3]) is None:
            continue
        zones.append({
            "name": c0,
            "purpose": clean(row[1]),
            "rpe": clean(row[2]),
            "pace": clean(row[3]) or derive_pace(c0, tt_secs),
            "rule": clean(row[4]),
            "sessions": clean(row[5]),
            "frequency": clean(row[6]),
        })
    return zones


def parse_footer(wb):
    ws = wb["Zones & Sessions"]
    rows = list(ws.iter_rows(values_only=True))
    tt_miles = None
    rotation = []
    note = None
    for row in rows:
        c0 = clean(row[0])
        c1 = clean(row[1])
        if not c0:
            continue
        if c0.startswith("5K time trial distance") or c0.startswith("20-min time trial distance"):
            tt_miles = row[1]
        elif c0.startswith("Paces are"):
            note = c0
    return tt_miles, rotation, note


def main():
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    tt_miles, _rotation, zones_note = parse_footer(wb)
    zones = parse_zones(wb, tt_miles)

    schedule = parse_schedule(wb)

    # Effort-only until the 5K time trial resets the pace model.
    for iso, entry in schedule.items():
        if iso <= "2027-02-06" and entry.get("kind") in ("easy", "long", "subthreshold"):
            entry["effortOnly"] = True

    weeks, phases = aggregate(schedule)
    start = min(schedule)
    end = max(schedule)

    plan = {
        "meta": {
            "title": "Bloomsday 12K — Norwegian Singles Plan",
            "goal": "Sub-50:00 at Bloomsday 12K (May 2, 2027), starting fresh Tue Dec 15, "
                    "2026 after four weeks off. Norwegian singles: 6 running days once "
                    "established, Sunday off, 3 kettlebell days — built around family and work.",
            "note": "A dated Norwegian singles progression (Dec 14 2026 – Oct 3 2027): "
                    "4-week fresh-start build (3→6 running days, easy first) → singles base + "
                    "5K time trial (Feb 6, resets paces) → sub-50 12K build with down weeks → "
                    "lighter Bloomsday week + race (May 2) → general singles. Sub-threshold "
                    "singles (RPE 5–6, HR ≤165) are MODERATE, not hard; there are no threshold "
                    "or VO2 days. Easy running has an HR ≤133 ceiling. Paces are effort-based "
                    "until the Feb 6 time trial. Dates outside the plan fall back to the "
                    "repeating singles week.",
            "timeTrialMiles": tt_miles,
            "timeTrialNote": "The 5K time trial on 2027-02-06 sets the pace anchor. Enter it in Paces (menu 07) after you run it.",
            "zonesNote": zones_note,
            "anchor": start,
            "start": start,
            "end": end,
        },
        "template": {"A": build_week("A"), "B": build_week("B")},
        "schedule": schedule,
        "weeks": weeks,
        "phases": phases,
        "zones": zones,
    }

    with open(OUT_JSON, "w") as fh:
        json.dump(plan, fh, indent=2)
    with open(OUT_JS, "w") as fh:
        fh.write("// Generated by scripts/build_plan.py — do not edit by hand.\n")
        fh.write("window.PLAN = ")
        json.dump(plan, fh, separators=(",", ":"))
        fh.write(";\n")

    print("schedule: %d days, %d weeks, %d phases (%s -> %s); zones=%d"
          % (len(schedule), len(weeks), len(phases), start, end, len(zones)))


if __name__ == "__main__":
    main()
