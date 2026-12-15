# AGENTS.md — Training Log repo

This repo is a personal **running + kettlebell training plan** and a tiny static
web app for viewing today's session and logging how it felt. Read this file, then
`docs/training-context.md`, before making changes.

## What this is

- **Dated Norwegian singles progression** — **Dec 14 2026 → Oct 3 2027** (294
  days, 42 weeks, five phases), starting with a fresh-start rebuild on **Tue
  Dec 15 2026** after four weeks off. Session content lives in the workbook's
  **Daily Schedule** sheet and is parsed into `data/plan.*`.
- **Goal: sub-50:00 at Bloomsday 12K (Sun May 2 2027).** St Paddy's 5 Miler was
  removed. A **5K time trial on Sat Feb 6 2027** (down week) is the pace-setting
  gate.
- **Stable week once established:** 6 running days (Mon–Sat), Sunday off
  running, 3 sub-threshold singles (Mon longest, Wed medium, Fri shortest), 3
  easy/long runs, 3 kettlebell days (Sun A, Tue B, Thu C). No threshold or VO2
  days; optional hill X-session on Fri 2027-04-16 replaces Q3.
- **Build-in weeks 1–4:** 3 → 4 → 5 → 6 running days, easy first, then 1 → 2
  sub-threshold sessions. Paces are effort-based until the 2027-02-06 TT.
- Hosted free on GitHub Pages (static, no build). Live at
  <https://windlej.github.io/training/>.

> **Sheet gotcha:** the old Daily Schedule's `Day` column was mislabeled; the
> parser trusts dates and derives the weekday from the date. (The rewritten
> Dec 2026 schedule has matching weekday labels, but keep trusting dates.)

## Phases

| Phase | Dates | Shape |
|-------|-------|-------|
| 1 Fresh Start — Rebuild | 2026-12-14 → 2027-01-10 | Mon Dec 14 rest/prep; starts Tue Dec 15. 3 → 6 running days over 4 weeks, 0 → 2 sub-threshold sessions, all easy in week 1. 3 KB days, KB C trimmed. |
| 2 Singles Base + 5K TT | 2027-01-11 → 2027-02-07 | First full 3-session singles week; weeks 5–7 build, week 8 down week + **5K TT Sat Feb 6** (resets paces). |
| 3 Singles Build — Sub-50 12K | 2027-02-08 → 2027-04-18 | 6 running days, 3 sub-threshold sessions, down weeks Mar 1–7 and Mar 29–Apr 4; long run builds to 70–72'; optional hill X-session Fri Apr 16. |
| 4 Bloomsday Race Block | 2027-04-19 → 2027-05-02 | Week 19 small (~15%) mileage drop, no deep taper; week 20 race week ends with **Bloomsday 12K Sun May 2** (goal sub-50:00). |
| 5 Post-Bloomsday — General Singles | 2027-05-03 → 2027-10-03 | Recovery week (easy only), ramp back, then sustainable 6-day singles with down week every 4th; no target race. |

## Weekly template (once established)

| Day | Session | Kind |
|-----|---------|------|
| Sun | Rest from running + **KB A** (hinge & press, ~35') | rest |
| Mon | **Quality 1**: longest sub-threshold (freshest day) | subthreshold |
| Tue | Easy Z2 + **KB B** (upper & core, ~25–30') | easy |
| Wed | **Quality 2**: medium sub-threshold | subthreshold |
| Thu | Easy Z2 + **KB C** (squat, single-leg, carry, ~35') | easy |
| Fri | **Quality 3**: shortest sub-threshold | subthreshold |
| Sat | **Long run**, easy (HR ≤133 ceiling; peaks at 72') | long |

Kettlebell days are Sun (A), Tue (B), Thu (C); 30–45 min max; Wednesday has no
KB. **Sub-threshold singles (`kind: subthreshold`, zone Z3) are MODERATE, not
hard** (RPE 5–6, HR ≤165). There is no two-hard-days budget because there are no
hard days; the first block has none, and race/TT or the optional hill X-session
replace a quality slot rather than add to the week.

### Build-in (Dec 15 – Jan 10)

Week 1 (Dec 14–20) has Mon rest/prep, Tue easy + KB B, Thu easy + KB C, Sat
long, Sun rest + KB A (3 runs, 85'). Week 2 adds Mon Q1 (4 runs). Week 3 adds
Wed Q2 and Fri easy (5 runs). Week 4 adds Thu easy (6 runs, still 2 quality
sessions). Week 5 adds Fri Q3 (first full 3-session singles week). Week 8 is the
down week ending in the Saturday 5K time trial.

## File map

- `index.html`, `css/styles.css`, `js/app.js` — the web app. `js/app.js` resolves
  any date to a session (dated schedule first, then the singles fallback),
  handles logging (localStorage), export/import, and a critical-speed pace engine
  (header **Paces** modal: race efforts + max HR → per-workout pace & HR, stored
  in localStorage). **Edit here only for app/UI changes.**
- `data/plan.js` / `data/plan.json` — **generated** plan data (`window.PLAN`):
  `meta`, the dated `schedule` (keyed by ISO date), `weeks`, `phases`, the
  out-of-range singles `template` (A/B), and `zones`. **Never hand-edit** —
  regenerate.
- `scripts/build_plan.py` — parses the workbook's **Daily Schedule** (dates,
  sessions, run minutes, intensity, details, KB work, notes) into
  `schedule`/`weeks`/`phases`, reads zones from `Zones & Sessions`, defines the
  phase list, and keeps the singles `build_week()` fallback for out-of-range
  dates. Marks sessions on or before 2027-02-06 `effortOnly` and sets `meta`.
- `docs/training-principles.md` — the athlete's **authoritative training
  philosophy**. Loaded into every session via `opencode.json` `instructions`;
  the coach follows it over generic advice. Edit it to change how the coach
  thinks, not just what it knows.
- `docs/norwegian-singles.md` — the **distilled method reference** (week shape,
  rep/pace table, HR guardrails, progression, terms, X-sessions). Also loaded via
  `opencode.json` `instructions`. `docs/reference/norwegian-singles-guide.md`
  is the full upstream guide, saved verbatim and **not** auto-loaded.
- `docs/training-context.md` — the athlete's goals, constraints, and preferences.
  Update this when life changes; the coach reads it.
- `docs/how-to-use.md` — plain-language usage guide for the app + coach.
- `docs/design-system.md` — the **living visual design system**. Update it
  alongside any change to `css/styles.css`.
- `scripts/build_history.py` — distills a Strava/SmashRun CSV export into
  `docs/training-history.md` and `data/history-summary.json`. Output is
  **generated and git-ignored** (personal).
- `scripts/sync_smashrun.py` — pulls runs from the free SmashRun API into
  `smashrun-export.csv` and re-runs `build_history.py`. Token stays local.
- `.opencode/` — opencode agent + skill config (see below).

## Rebuild + deploy

```bash
python3 -m pip install openpyxl      # once
python3 scripts/build_plan.py        # regenerates data/plan.js + data/plan.json
```

Then commit on `main` and push; GitHub Pages redeploys automatically.

## Logging data

Logs live in the browser's `localStorage` (private, per-device). To let the
coach read them, export **JSON** from the app's **Data** view and save it as
`journal-export.json` in the repo root. **This file is git-ignored and must
never be committed — the repo is public.**

## opencode config in this repo

- **Agent** `.opencode/agent/training-coach.md` — "training-coach" persona
  (primary mode). Switch to it with the agent picker.
- **Skill** `.opencode/skills/modify-training-plan/SKILL.md` — the safe workflow
  for changing the template, zones, or adding a race/goal.
- Config loads once at startup: **restart opencode after editing any of these.**
