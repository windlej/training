# Modify the training plan

The training plan is a **generated artifact**. Edit the source, rebuild, verify,
then commit. Never hand-edit `data/plan.js` or `data/plan.json` — they are
overwritten on every build.

## Source of truth

The dated plan (**Dec 14 2026 → Oct 3 2027**, Norwegian singles, goal Bloomsday
12K sub-50:00 on May 2 2027) lives in the workbook's **Daily Schedule** sheet and
is parsed into `PLAN.schedule` by `scripts/build_plan.py`. `build_week()` is only
the out-of-range fallback.

| Want to change | Edit |
|----------------|------|
| Sessions, run durations, intervals, KB blocks (dated) | `Training Plan (1).xlsx` → "Daily Schedule" sheet |
| Sessions outside the plan window (fallback) | `scripts/build_plan.py` → `build_week()` |
| Phase boundaries | `scripts/build_plan.py` → `PHASES` (also keep sheet Phase column in sync) |
| Zones, effort rules, pace anchor text | `Training Plan (1).xlsx` → "Zones & Sessions" sheet |
| Goal / framing text | `scripts/build_plan.py` → `main()` → `meta` |
| Athlete goals, constraints, injuries | `docs/training-context.md` |
| App behavior / display | `js/app.js` |

> **Sheet gotcha:** the Daily Schedule's `Day` column used to run one day ahead
> of the real weekday. `build_plan.py` ignores it and derives the weekday from
> the **Date** column — keep trusting dates.

## Workflow

1. **Clarify the goal.** Restate the change and its training intent. If it
   conflicts with `docs/training-context.md` constraints, say so.
2. **Edit the source.** For dated sessions, edit the **Daily Schedule** sheet and
   save the `.xlsx`. For the out-of-range fallback, edit `build_week()` in
   `scripts/build_plan.py`; reuse the helper constants (`KB_A`, `KB_B`, `KB_C`,
   `EASY_HR`, `SUB_HR`).
3. **Rebuild:**
   ```bash
   python3 scripts/build_plan.py
   ```
   Expect: `schedule: 294 days, 42 weeks, 5 phases (2026-12-14 -> 2027-10-03); zones=4`
   (or the new day count if the plan window changed).
4. **Verify.** Syntax-check the generated app data and preview:
   ```bash
   node --check data/plan.js
   node --check js/app.js
   python3 -m http.server 8000   # open http://localhost:8000
   ```
5. **Show the diff** (`git diff --stat`, plus the affected weeks from
   `data/plan.json`) and confirm before committing.
6. Commit on `main` and push; GitHub Pages redeploys automatically.

## Guardrails

- **Norwegian singles shape:** Sun rest + KB A; Mon longest sub-threshold; Tue
  easy + KB B; Wed medium sub-threshold; Thu easy + KB C; Fri shortest
  sub-threshold; Sat long easy run. No threshold/VO2 sessions unless the athlete
  explicitly changes the philosophy.
- **Sub-threshold is moderate** (RPE 5–6, HR ≤165), not hard. Easy HR ≤133 is a
  ceiling.
- **Kettlebell days:** 3/week (Sun A, Tue B, Thu C), 30–45 min max; KB C is the
  first thing trimmed/dropped; stop ~2 reps shy of failure.
- Keep weekday runs ≤ 60', long run ≤ 90' (this plan peaks at 72').
- Progress one variable at a time (reps/time first, then pace). Down week ~25–30%
  every 4th week, trim KB C to 2 sets.
- Paces are effort-only on or before 2027-02-06; the 5K time trial resets them.
- X-sessions are optional and replace a quality slot, never added on top.

## Adding a race / goal

1. Record the race in `docs/training-context.md` (distance, date, goal time).
2. Add the race date and a short/light approach to the Daily Schedule sheet.
   Label the race row `Race` / `Time Trial` so `build_plan.py` classifies it as
   `test`. A race replaces a quality slot, never adds one.
3. Update `PHASES` if needed, rebuild, verify, and confirm the block with the
   athlete before committing.

## Examples

- _"Trim Thursday's KB C in down weeks"_ → edit those dated rows' Notes/KB
  fields in the Daily Schedule sheet and rebuild.
- _"Move the 5K time trial"_ → move the `5K Time Trial` row and adjust the week
  around it; update `PHASES`/meta dates and the `effortOnly` cutoff in
  `scripts/build_plan.py` if the date changes.
- _"Cap long runs at 80'"_ → edit the sheet rows, or the fallback `Sat` entry in
  `build_week()`.

After any plan change, keep `AGENTS.md`'s template table and
`docs/training-context.md` in sync with the build.

Base directory for this skill: /Users/jeremiahwindle/Documents/personal/training/.opencode/skills/modify-training-plan
