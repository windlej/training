# Training Log — 12-Month Run + Kettlebell Plan

A tiny, dependency-free web app that shows **today's workout** from a dated
12-month training progression, lets you **log RPE / distance / notes** afterwards, and
**exports your journal** as JSON or CSV. It runs entirely in the browser and is
hosted for free on GitHub Pages.

- **Today view** — opens on today's session (intensity, run time, details, kettlebell block, notes) plus the RPE log form.
- **Week / Calendar** — any date, past or future; colour-coded by intensity.
- **Journal** — every logged session in one list.
- **Progress** — completion %, time/distance logged, weekly planned-vs-logged volume, RPE trend, adherence by session type.
- **Plan** — the phases, the full 12-month week-by-week schedule, and zones & paces.
- **Paces** (header) — enter race/time-trial results and max HR; the app derives target pace **and HR** for each workout from your critical-speed model.
- **Data** — export/import JSON (backup / move devices) and export CSV.

No build step, no frameworks, no accounts. Your logs live in this browser's
`localStorage`, so **export regularly**.

> **New here? Read [`docs/how-to-use.md`](docs/how-to-use.md)** — a plain-language
> guide to the daily flow, backups, and using the AI training coach.

---

## The training plan

A **dated Norwegian singles progression** — **Dec 14 2026 → Oct 3 2027**,
starting fresh Tue Dec 15 2026 after four weeks off, across five phases with a
down week every 4th. The goal is **sub-50:00 at Bloomsday 12K (Sun May 2 2027)**.
St Paddy's Day 5 Miler was removed; the **5K time trial on Sat Feb 6 2027**
(down week) resets all paces. Session content lives in the workbook's
**Daily Schedule** sheet; the app shows the exact session for any date in the
window. Dates outside the window fall back to a repeating singles template.

Build-in weeks 1–4 add one running day at a time (3 → 4 → 5 → 6), easy first,
then 1 → 2 → 3 sub-threshold sessions. The stable week once established:

| Day | Session |
|-----|---------|
| **Sun** | Rest from running + **KB A** (hinge & press, ~35') |
| **Mon** | Quality 1: **longest sub-threshold** (freshest day) |
| **Tue** | Easy Zone 2 + **KB B** (upper & core, ~25–30') |
| **Wed** | Quality 2: **medium sub-threshold** — no kettlebell |
| **Thu** | Easy Zone 2 + **KB C** (squat / single-leg / carry, ~35') |
| **Fri** | Quality 3: **shortest sub-threshold** |
| **Sat** | **Long run**, easy (HR ≤133 ceiling; peaks at 72') |

Sub-threshold is **moderate** (RPE 5–6, HR ≤165), not hard; there are no
threshold/VO2 days. Easy HR ≤133 is a ceiling. Paces are effort-based until the
Feb 6 5K time trial. One optional hill X-session (Fri Apr 16) replaces a short
sub-threshold session for Doomsday Hill. Bloomsday week 19 is a small (~15%)
mileage drop, not a deep taper. Effort/RPE always wins over the watch on hot,
hilly, or tired days.

---

## Training paces

Open **Paces** in the header and enter your max heart rate, an **AeC %**
(anaerobic-capacity fraction, default 12%), and one or more all-out efforts (a
race or time trial: distance, time, date). From those the app derives your target
**pace range and HR** for every workout.

**Two or more efforts** — critical-speed model:

```
CS   = (d₂ − d₁) / (t₂ − t₁)          critical speed (m/s)
D'   = d_small − CS · t_small          anaerobic distance capacity (m)
vVO₂ = min( CS + D' / 425.5 , Riegel 6-min pace from the shorter race )
```

**One effort** — single-race model:

```
P_race    = time / distance × 1609        (sec/mi of the effort)
CP pace   = P_race / (1 − AeC/2)
vVO₂ pace = 2·P_race − CP pace
CS = CP speed, vVO₂ = vVO₂ speed
```

**Zone speeds** (either model), as fractions of vVO₂ — tuned so easy/recovery
lands where it should rather than far too slow:

```
LT2 = (1 − 1.5·AeC)·vVO₂     LT1 = (1 − 1.9·AeC)·vVO₂
FatMax = (1 − 2.4·AeC)·vVO₂
BZ2 = (1 − 2.75·AeC)·vVO₂    BZ1 = (1 − 3.55·AeC)·vVO₂
```

At the 12% default that's LT2 0.82, LT1 0.772, FatMax 0.712, BZ2 0.67, BZ1 0.574
of vVO₂.

The app lists the full anchor ladder — **vVO2 Max → Critical Power → LT2 / MLSS →
LT1 / AeT → FatMax → Bottom of Zone 2 → Bottom of Zone 1** — with a pace and HR for
each, then the zone ranges. Zones: `Z2 = BZ2→LT1` (easy, long), `Z4 = LT2→CS`
(threshold), `Z5 = CS→vVO₂` (VO2), `Z6` faster than vVO₂ (sprints). HR targets
scale from %maxHR (vVO₂ 100, CS 93, LT2 88, LT1 83, FatMax 78, BZ2 73, BZ1 60).
Lower **AeC = better aerobic fitness** (~6.5–7% elite, up to ~15% newer runners).
Efforts, AeC, and max HR are stored in this browser only and included in your
JSON export.

---

## Repo layout

```
index.html              # app shell
css/styles.css          # styling (light + dark)
js/app.js               # all app logic (resolves any date's session)
data/plan.js            # generated: dated schedule + phases + zones
data/plan.json          # same data as JSON
scripts/build_plan.py   # parses the workbook's Daily Schedule into data/plan.*
scripts/build_history.py  # distills a Strava/SmashRun CSV into a history digest
scripts/sync_smashrun.py  # pulls runs from the free SmashRun API into smashrun-export.csv + digest
docs/                   # training-principles.md, norwegian-singles.md, context, how-to-use
docs/reference/         # full upstream Norwegian singles guide (not auto-loaded)
Training Plan (1).xlsx  # original source workbook (source of session content)
```

`data/plan.js` / `data/plan.json` are **generated** — don't hand-edit them.
Edit session content in the workbook's Daily Schedule (or Zones & Sessions),
then rebuild. Phase boundaries (`PHASES`) and the out-of-range singles fallback
template live in `scripts/build_plan.py`.

---

## Local preview

```bash
python3 -m http.server 8000
# open http://localhost:8000
```

## Rebuild the data

```bash
python3 -m pip install openpyxl
python3 scripts/build_plan.py
```

---

## Deploy on GitHub Pages (free)

This repo is already set up as a static site (no build step):

1. Push to GitHub (`main`).
2. Repo → **Settings → Pages → Source: "Deploy from a branch"**.
3. Branch **main**, folder **/(root)** → Save.
4. Live at `https://<username>.github.io/<repo>/`.

Add the site to your phone's home screen for one-tap access.

---

## How logging works

- Logs are keyed by date (`YYYY-MM-DD`) in `localStorage` under `tp.logs.v1`.
- Each entry: `status` (completed / modified / skipped), `duration`, `distance`,
  `rpe` (1–10), `feel`, `notes`.
- **Data → Export JSON** is a full backup. **Import / restore JSON** merges it
  back (imported dates override). **Export CSV** opens in Excel / Sheets.

---

## Coaching with opencode

This repo ships an opencode **training-coach** agent and supporting docs:

- `docs/training-principles.md` — **your authoritative training philosophy.** This
  is how you "teach" the coach the rules to follow; it's loaded into every
  session. Edit it to change how the coach thinks.
- `docs/training-context.md` — **your** goals, races, constraints, injuries. Edit
  this when life changes; the coach reads it every session.
- `.opencode/agent/training-coach.md` — the coach persona. Switch to it with the
  agent picker.
- `.opencode/skills/modify-training-plan/SKILL.md` — the safe workflow for
  changing the template, zones, or adding a race.
- `AGENTS.md` — repo/plan context loaded automatically.

To have the coach review your actual training, export **JSON** from the app's
**Data** view and save it as `journal-export.json` in the repo root (git-ignored).
For long-term context, feed it your history:

```bash
python3 scripts/build_history.py history.csv   # from a Strava/SmashRun export
```

This writes `docs/training-history.md` (volume, consistency, PBs, yearly trends)
for the coach to read. See `docs/how-to-use.md` for how to get the CSV. Restart
opencode after editing any `.opencode/` or `opencode.json` file.

## Roadmap

- [x] Sync actuals from SmashRun (free API) into the history digest via `scripts/sync_smashrun.py`.
- [ ] Import actuals into app logs (GPX/CSV or API) for Progress charts.
- [ ] Compute pace zones from the Feb 2027 5K time trial entry instead of the placeholder.
- [ ] Training-load model (RPE × duration, acute:chronic ratio) and fatigue warnings.
- [ ] Per-day template editing in the UI (no code changes).
- [x] Drive edits and coaching via opencode with a repo-scoped "training coach" agent.
- [x] Distill Strava/SmashRun history into a coach-readable digest.
