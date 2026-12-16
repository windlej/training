# Design system — "Terminal"

**Living document.** This is the source of truth for how the app looks, feels,
and moves. When you change the design, change this file too. The implemented
tokens live in `css/styles.css` (`:root`); everything below mirrors them. The
component vocabulary is built in `js/app.js` (`section()`, `facts()`, `table()`,
`kindToken()`, `barMarkup()`, `columnChart()`, `figure()`), and the static
shell is `index.html`.

> Changing the plan content is a different job — see
> `.opencode/skills/modify-training-plan/SKILL.md`. This doc is about the visual
> language only.

---

## 1. Core feeling

**A useful session console.** One framed window in green IBM Plex Mono: a title
bar, a tab strip, then a stack of panes. Each pane is a numbered command —
`01 today`, `02 session`, `03 steps` — with the title sitting on the top rule.
White is strong emphasis. A small ANSI palette marks real session and status
semantics. Supporting copy is a quieter green than the chrome, so the page is
not one flat laser.

The identity is the real name `training log`, a block cursor, and the terrain
strip: the plan's own weekly volume drawn as an elevation profile. Date, week,
and phase are separate lines so a long phase name wraps as a phrase, not
mid-token.

Behind the page is one quiet contour field, a topographic map in ASCII. It is
dark enough to ignore while reading.

**It is not** a shell emulator, and it is not a CRT costume. There is no prompt,
no typed input, no fake logs, no invented file paths, flags, statuses, or
metrics. No scanlines, glow, or glitch. No box-drawing glyphs either: the
webfont subset does not include U+2500, so a `┌─┐` falls back to a different
mono and misaligns. Frames are CSS rules. Every command-shaped control is a
real button or link that does the real thing. The labels name content
(`01 week`, `02 days`, `03 markers`), they do not claim functionality the app
lacks.

**Mobile first.** The phone layout is the default: full-width panes, title on
the rule, output inside the pane. Desktop does not grow a side gutter — a
gutter reads as a document, not a console. The window measure stays `94ch`.

---

## 2. Palette (14 colours, ANSI/neofetch style)

The page chrome is green and white. Accents are **only** for semantic
session/status data — never borders, page furniture, or decorative headings.
No colored backgrounds except reverse video for selection.

| Token | Hex | Role |
|-------|-----|------|
| `--dp-color-ground` | `#070a07` | Page ground (near-black, slight green) |
| `--dp-color-ink` | `#66ff66` | Primary green: chrome, labels, active |
| `--dp-color-ink-muted` | `#4aaa4a` | Supporting text. Quieter than ink so chrome has depth. ~6.7:1 on ground. |
| `--dp-color-rule` | `#3f8f3f` | Frames and separators. ~4.9:1 on ground, so a 1px rule reads as a drawn pane. |
| `--dp-color-emphasis` | `#ffffff` | Strong emphasis, selected text |
| `--dp-color-dim` | `#8a8a8a` | Rest, disabled, tertiary |
| `--dp-color-cyan` | `#5fd7ff` | Easy / Z2, informational |
| `--dp-color-blue` | `#5f87ff` | Long run |
| `--dp-color-teal` | `#5fd7af` | Sub-threshold / Z3 |
| `--dp-color-yellow` | `#ffd75f` | Threshold / Z4 |
| `--dp-color-orange` | `#ff875f` | VO2 / Z5 |
| `--dp-color-magenta` | `#d787ff` | Speed / strides |
| `--dp-color-red` | `#ff5f5f` | Race / test / skipped |
| `--dp-color-relief` | `#143014` | Contour texture only. Never text, rules, or fills. |

No `color-mix`, no `rgba`, no gradients, no second hue. `transparent` is the only
other value used. Frames, buttons, and inputs share `--dp-color-rule` through
`--dp-control-border`. The rule clears WCAG 1.4.11 against the ground (~4.9:1),
so no separate border colour was added.

The texture must never get brighter than `--dp-color-relief`. If any text gets
harder to read over it, darken the token; do not add backgrounds behind text.

### Session-kind mapping

| Kind | Token | Class | Prefix |
|------|-------|-------|--------|
| easy / Z2 | `[Z2]` cyan | `.tok--easy` | — |
| long | `[LONG]` blue | `.tok--long` | — |
| sub-threshold / Z3 | `[Z3]` teal | `.tok--z3` | — |
| threshold / Z4 | `[Z4]` yellow | `.tok--z4` | — |
| VO2 / Z5 | `[Z5]` orange | `.tok--z5` | — |
| speed / strides | `[SPD]` magenta | `.tok--spd` | `>>` |
| race / test | `[RACE]` red (title white) | `.tok--race` | `!!` |
| rest | `[REST]` dim | `.tok--rest` | — |
| kettlebell | `[KB A/B/C]` green | `.tok--kb` | — |

Status tokens: `[DONE]` green, `[MODIFIED]` yellow, `[SKIPPED]` red,
`[ ]` dim. Calendar also uses `[x]`, `[~]`, `[!]`.

`js/app.js` owns the mapping (`KIND`, `ZONE_CLS`, `STATUS_TEXT`, `CAL_KIND`);
keep token text and class names in sync when adding a kind. Colour is never the
only signal — every token carries a bracketed word or symbol plus a legend.

---

## 3. Typography

- **One family:** IBM Plex Mono, loaded from Google Fonts via `@font-face` in
  `css/styles.css` and bound to the CSS family name **`TerminalPlex`**
  (`--dp-typography-face: "TerminalPlex", monospace`), weights 400 and 500.
- All text, controls, and numbers are monospaced. No second family, no serif, no
  sans fallback as a design choice.
- The Latin subset has no `≤`, `≈`, or `→`, and the plan text uses them. Two
  extra `@font-face` rules load IBM's own `Pi` subset (from the
  `@ibm/plex-mono` package on jsDelivr) for exactly `U+2192, U+2248, U+2264`.
  A new symbol outside both ranges needs adding here, or it falls back to
  another mono.
- Body `18px`, phone `clamp(16px, 4.2vw, 18px)`; labels `16px`; support text
  `14px` (`--dp-typography-small`, used by nav labels below 640px and from
  900px, every meta line and caption); headings `24px`; display `40px` (session title) with
  `--dp-typography-display-narrow: 32px` below 900px.
- Leading: body/list `1.5` (`--dp-typography-list-leading: 27px`), display `1.2`
  (`1.25` narrow).
- Emphasis comes from **weight, white, punctuation, and indentation** — not from
  a second font or oversized type.
- Inputs are `16px` minimum so iOS does not zoom on focus. Readable text is never
  below `14px`; only `aria-hidden` art may be smaller (the strip is `10px`, the
  texture `12px`).

---

## 4. Space, rules, and shape

- **Characters, not pixels, define horizontal rhythm:** `1ch` cell, `2ch`
  gutter (phone indent), `3ch` column gap, `4ch` wide column gap.
- Vertical rhythm: `9px` inset, `18px` compact row, `27px` row, `36px` compact
  section, `54px` section.
- **Rules:** one hairline (`1px`) in `--dp-color-rule` separates commands, fact
  rows, table rows, bar groups, and the menu. The pane border closes a list, so
  the first and last rows inside it draw no rule of their own. No card
  backgrounds, no shadows, no gradients, no blur, no CRT curvature.
- **Ground knockout:** panes are see-through, so the texture shows inside them.
  The menu, terrain strip, pane titles, form fields, dialogs, and toast keep an
  opaque ground.
- **Shape:** `--dp-radius-control: 0`. Every field, button, cell, panel, and
  modal is square. No pills.
- Layout measure: content `94ch` max, centered, inside one window frame.
- Safe areas: `env(safe-area-inset-*)` on the window, modal header, and toast.

---

## 5. Layout

### Shell

0. **Contour layer** — `pre.topo`, first in `<body>`, fixed behind the page and
   sized to the largest viewport (`100lvh`), so a phone toolbar collapsing does
   not resize or redraw it.
1. **Title bar** — `tlog` sits on the top rule. The `h1` is `training log` with
   a block cursor. Under it: date (always today), week (`11 / 42` inside the
   plan, `week A` or `week B` outside it), and phase on their own lines. The
   terrain strip is at the bottom on a phone, and at the right end of the title
   row from 640px, so the header gets no taller there. Not sticky.
2. **Menu** — eight real targets in one `nav`, each ≥44px:
   `today week calendar journal progress plan paces data`. Phone (<640px): four
   columns, two rows, centred `14px` names, numbers hidden. 640–899px: two
   columns, four rows, numbered `01`–`08`. Desktop (≥900px): one sticky row,
   numbered. Dividers are a 1px gap, not doubled borders, and a rule closes the
   bottom. Active view: reverse video plus `aria-current="page"`. `paces` and
   `data` are real buttons that open their dialogs.
3. **`main#app`** — the current view, built from panes. A view may open with one
   plain line (`.view-note`) aligned with pane content.
4. **Status bar** — a real status line: ASCII spinner, `local` (logs stay in
   this browser), a `[data]` button, and one note about export and the
   repeating-week fallback. The spinner stays on the same line as `local`. No
   invented metrics.

### Terrain strip

`pre.terrain`, four rows, one character per week in `PLAN.weeks` (42 now), so
about 252×44px. Height is that week's `totalRunMin` scaled to 0–15:
`floor(v / 4)` picks the row, `v % 4` picks the surface character from
`_ . - '`, and `:` fills below. Down weeks read as dips.

- Past weeks and the current week are `ink`; future weeks are `rule`.
- The current week is `^` on the surface with `|` below, in `ink`.
- The week being browsed is the same marker in `emphasis` (white). When it is
  the current week, only the green marker shows.
- Outside the plan there is no marker.
- It never scrolls or shifts; that would put markers on the wrong weeks.
- No `PLAN.weeks`: the element is removed and no space is held.

### Contour texture

Drawn by the second block in `js/app.js` from a fixed height function; it is
decoration, not data, so it has no legend or caption. Characters are `/ \ | -`.
Scrolling moves through the terrain in 14px steps. A tap raises a small hill
that sinks back in under a second. It redraws only on scroll, tap, or a change
of size, at most once per frame.

### Panes

Every section is:

```html
<section class="cmd">
  <h2 class="cmd-label"><span class="cmd-num">01</span>today</h2>
  <div class="cmd-out">…output…</div>
</section>
```

- The label is positioned on the top rule (ground knockout), at every width.
- Panes are inset `1ch` from the window. `.cmd--flush` (the calendar month)
  drops the side inset and side borders so seven columns still fit at 320px.
- Gap between panes is larger than the gap between lines inside a pane.
- The kettlebell block does not draw a second frame inside its pane.

### Output patterns in use

- **Aligned fact rows** — `dt` 12ch (`10ch` at tablet) + value: session facts,
  progress totals. Below 540px, session facts put a short value beside a `10ch`
  label and wrap a long one underneath; other fact rows stack.
- **Numbered steps** — `01` gutter + instruction, for a session's warm-up /
  main set / cool-down.
- **`-` line lists** — kettlebell sets.
- **`>` quoted statements** — the plan goal and per-session notes.
- **Comparison tables** — phases, the 53-week schedule, anchors, zones. On a
  phone each row becomes stacked `label value` lines via `td::before`
  (`data-k`); no horizontal scrolling.
- **Figures** — one chart vocabulary, three primitives, all drawn from
  `store.logs` / `PLAN`:
  - **Bullet bar** — `[#####|...]`, 10 cells. Fill = value, `|` = target,
    dim dots = the rest. Used for completion / split / adherence and the
    volume rows (fill = logged, `|` = planned). Volume shows up to 12 weeks,
    starting no earlier than plan week 1 or the oldest log.
  - **Column plot** — `<pre class="chart">` with a 3ch axis, `|` spine, `+`
    origin, `---` baseline and one-character columns at 2-cell pitch. Week
    load uses filled columns whose character is the real status
    (`# done`, `+ modified`, `! skipped`, `= planned`); the RPE trend uses
    `dots: true` so each session is a single mark at its value.
  - **Figure wrapper** — `<figure>` + `figcaption` (window/units) + plot
    (`aria-hidden`) + one-line note (legend/summary). The caption and note are
    the text alternative.
  - Legend notes wrap between keys, never between a symbol and its label
    (`noteKeys()`).
  - Rules: zero baseline; round the scale up to a friendly minute step; no
    figure under three data points; ASCII glyphs only; one figure per idea.
- **Tables with a figure column** — the phases table carries a load bullet per
  phase (`Planned load`), so a comparison table can visualise one column
  without a second, redundant chart.

---

## 6. Components

- **Day navigator** — `[<]` date input `[>]`, weekday + week beneath, and a real
  `[jump to today]` when off today. The date input is at least 44px tall and
  keeps the native picker icon unfiltered (`color-scheme: dark` already draws it
  light).
- **Session panel** — display-size white session title, then an aligned fact
  table: DATE, WEEK, TYPE (token + kind word), TIME, INTENSITY, PACE, STATUS.
  The masthead and the DATE row already say "today", so there is no kicker.
- **Kettlebell block** — headed by `[KB A]` + real name, with `-` set lines.
  No second border; the pane is the frame.
- **Log form** — status buttons show `[ ]`/`[x]` + label and `aria-pressed`;
  selected states are reverse video in the status colour. Duration, distance,
  RPE range (with `<output>` and hint), feel, notes. Save is a filled green
  control; Clear is red-outlined.
- **Week** — the load figure (7 planned-minute columns, status characters,
  `S M T W T F S` labels) above one row per day: `DOW DATE` | token + session +
  metadata | status token. Phone stacks the session and tags under the date
  line.
- **Calendar** — 7 equal columns at 320px, cells ≥56px tall. Each cell is a
  button: day number, a bracketed kind character (`[2] [L] [3] [4] [5] [S] [R]
  [·]`), and a status mark (`[ ] [x] [~] [!]`). A two-line legend explains both,
  so colour is never the only signal. Today gets a white border.
- **Journal** — monospaced log lines as real buttons: date, session, kind and
  status tokens, then RPE · time · distance · pace · feel and a `-` note.
- **Progress** — totals as fact rows with a real 10-character completion bar,
  a completed/skipped/not-logged split, the 12-week volume bullets (logged
  fill, planned tick), the RPE dot plot, and adherence by session type.
- **Plan** — title, `>` goal quote, phases table (with a load bullet per
  phase), full week-by-week schedule, then either the computed anchor/zone
  tables or the static zone reference.
- **Dialogs** — full-screen on phone with a sticky header and scrollable body;
  centered square panel on desktop. Real actions: export/import JSON, export
  CSV, unit select, erase, add/remove effort, save paces. Close is `[x]`
  (`aria-label="Close"`); Escape closes; Tab is trapped; focus returns to the
  opener.
- **Toast** — a single bottom status line prefixed with `>`, `role="status"`,
  safe-area aware.
- **Controls** — rectangular, flat, monospaced. Default: rule border + green
  text. Hover: inversion or underline. Focus: `2px` white outline, `2px` offset.
  Tap targets ≥44px.

There is no icon system: functional glyphs are text (`[<]`, `[>]`, `[x]`, `[+]`,
`[open data]`), with accessible names where the glyph alone is ambiguous.

---

## 7. Motion

- **Cursor** blinks at `--dp-motion-cursor` (1.2s), discrete steps.
- **Status spinner** `| / - \` on the status line, 1s, discrete steps. It is a
  liveness mark, not a metric.
- **Terrain reveal:** once on load, left to right, 600ms in hard steps. After
  that the strip is still; only the markers change, and only on a date change.
- **Contour field:** moves only in answer to scroll or tap. Nothing runs while
  the page is idle. No device tilt.
- `prefers-reduced-motion: reduce`: cursor and spinner freeze, the strip appears
  at once (the white marker still moves, because it is information), and the
  texture is drawn once and ignores scroll and tap.
- Nothing else moves: no rise, hover lift, modal pop, gradient shifts, typed-out
  logs, or invented output. Hover colour changes are 80ms and also stop.

---

## 8. Accessibility

- Real `button` / `input` / `select` / `textarea` / `a` elements with accessible
  names; the command labels are real `h2`s, session title an `h3`.
- Reading order equals DOM order; the skip link reaches `main#app`
  (`tabindex="-1"`).
- `aria-current="page"` on the active view, `aria-pressed` on status buttons,
  `aria-label` on calendar cells (date, session, kind, status, RPE), `role="status"`
  on the toast, `aria-labelledby` on the dialog.
- Focus is always visible (white outline). Dialogs trap Tab and restore focus.
- ASCII art (terrain strip, contour field, charts) is `aria-hidden="true"`.
  Charts have a text version in the caption or note; the strip's week is also in
  the header as text; the texture carries no information.
- The strip and texture take no pointer input of their own and add no tab stops.
- Accents were checked for contrast against black; body green/white is well above
  4.5:1.
- No information is hover-only.
- **Re-renders keep focus.** Views are template strings written into `#app`, so
  `captureFocus()` records a stable selector (`#id`, `data-action`, `data-status`,
  `data-date`) before the write and `restoreFocus()` re-focuses it after. If the
  control no longer exists (a view switch), focus moves to `main#app` instead of
  falling to `<body>`.
- `data/plan.js` failing to load renders a one-line message in `#app` rather than
  a blank page.

---

## 9. Anti-patterns — do not do

- Fake shell prompts, commands, logs, file paths, flags, statuses, or metrics.
- Gradients, glow, gloss, backdrop blur, CRT curvature, scan lines, glitch.
- Textures other than the contour field, or a second background effect.
- `rgba` or opacity-dimmed text.
- Art that looks like a chart but is not drawn from `PLAN` or saved logs.
- An animated mascot or decorative figure.
- Box-drawing or braille glyphs as chrome. They are outside the webfont subset
  and fall back to a different mono, which is how a TUI starts to look rough.
- Rounded cards, pills, chips with backgrounds, colored page furniture.
- A second frame inside a pane (nested boxes).
- Lucide/SVG icon sets, emoji icons, mixed families.
- Colour as the only signal; accent colour on borders or headings.
- Animating typing, layout, or invented output. Idle animation in the texture.
- Horizontal scrolling at any width; ASCII that doesn't fit 320px.
- Tables that require sideways scrolling on a phone.

---

## 10. Files & how to change it

| File | Owns |
|------|------|
| `css/styles.css` | Tokens, `@font-face`, commands, components, motion, reduced motion. **Start here.** |
| `index.html` | Contour and strip elements, wordmark, masthead, menu, footer, dialog shell, toast, theme colour. |
| `js/app.js` | View markup helpers (`section`, `facts`, `table`, `kindToken`) and the chart vocabulary (`barModel`, `barMarkup`, `columnChart`, `figure`), the header and terrain strip (`renderHeader`, `renderTerrain`), and the contour field; the wordmark is static in HTML. |

**Workflow for a visual change:** edit the token in `css/styles.css`; every
component follows. Update the tables above if a token value changes. Re-check
320 / 540 / 800 / 1100 / 1440 and a keyboard pass. Quick visual QA (no build):

```bash
# renders each view; headless Chrome, no install
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$CHROME" --headless=new --hide-scrollbars --window-size=1100,1500 \
  --virtual-time-budget=5000 --screenshot=/tmp/day.png \
  "file://$PWD/index.html#day"
```

Headless Chrome clamps its window to a minimum width, so true 320px shots need
the page loaded inside a fixed-width iframe (or device emulation).

---

## Changelog

- **2026-10-12** — Initial chilled Y2K × Nature system (Work Sans, Lucide,
  light/dark).
- **2026-10-12** — Re-cut as **Orbital Contour Map** (8-colour palette, glossy
  central node, contour field, orbit rings).
- **2026-11-07** — Re-cut as **Terminal**. Dark only (single black theme), IBM
  Plex Mono everywhere, 13-colour ANSI palette used only for session/status
  semantics, numbered command gutter, character-aligned rows and tables,
  10-character bars, ASCII wordmark and RPE chart, square corners, no gradients,
  blur, glow, pills, or icons. Removed the terrain field, orbit rings, glossy
  node, Lucide system, and the light theme. Logging, exports, imports, unit
  switch, and the critical-speed pace engine are unchanged.
- **2026-11-07** — Hardening pass after an accessibility/UX audit: focus is
  restored by selector across in-place re-renders (day steps, status, save,
  month nav) and moves to `main` on view switches; journal RPE/distance values
  are escaped; the unit switch repaints immediately; form controls use a 6.08:1
  border token; `--dp-typography-small` replaces 27 literals; dropped the
  duplicate `today` kicker and the duplicate empty status token; added a plan
  data guard and a font preconnect.
- **2026-11-07** — Data figures. One chart grammar (`barModel`, `barMarkup`,
  `columnChart`, `figure`): bullet bars with a planned tick, a `<pre>` column
  plot with a real axis and zero baseline, and a caption/note wrapper. Added
  the Week load chart, 12-week volume bullets (replacing the old bar rows), an
  RPE dot plot, and a per-phase load column in the Plan table. Captions carry
  the window and units; every plot is `aria-hidden` with a text alternative.
- **2026-12-15** — Console pass. Dropped the figlet banner and the side gutter.
  One window: title bar, tab strip (1px gap dividers), panes with titles on the
  rule, status line. Quieter muted green (`#4aaa4a`) and a readable rule
  (`#3f8f3f`). ASCII runner plus status spinner; both freeze under reduced
  motion. Header week and phase are separate lines so the plan name no longer
  breaks as `12-plan`.
- **2026-12-15** — Finish pass. Removed the animated title-bar figure. Added the terrain
  strip (weekly plan volume, current and browsed week) and the ASCII contour
  texture with one new token, `--dp-color-relief`: the two exceptions to
  "nothing else moves" and "no textures". Phone menu is now 4×2 without numbers.
  Loaded `≤ ≈ →` from IBM Plex's Pi subset. Fixed the progress caption, the
  menu's missing bottom rule, the date field at 320px, doubled rules, the
  spinner's own line, and legends splitting symbol from label. `WEEK n / 42` in
  the header, one-line short session facts on phones, `=` for planned load,
  volume from plan week 1, tighter empty journal.
