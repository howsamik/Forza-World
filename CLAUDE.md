# IFMA — standing briefing

Read this first, every session. It is the core: what the app is, the rules
that hold everywhere, what has been decided, and where the rest is written.
The detail and the reasons live in `docs/`, one file per area. **Open the
topic file for the area you are about to touch before you touch it** — the
table under "Where the detail is" says which.

## What this is

**IFMA** (International Forza Motorsports Association) is a personal database of
racing-game history: championships, seasons, races, results, drivers, teams,
manufacturers and circuits. It replaced a large hand-maintained Excel file.
Single user, runs locally, no network, no authentication.

It is also the record of a world: the user's own championships, about four
years of them, with lineages, written histories and a newsroom. Treat the
data as that, not as test rows.

## Stack and layout

- **Flask** serving pages to `http://127.0.0.1:8080`. Flask is the only
  thing the app needs to run (`requirements.txt`). Developer tools are in
  `requirements-dev.txt` and are not dependencies of the app.
- **SQLite**, one file: `ifma.db`, next to the app. Not in git.
- `app.py` — every route, and the logic of the pages (about 9,600 lines, 120 routes).
- `engine.py` — the scoring code: rules lookup, points schemes, standings with
  countback, constructor ranks, titles, the super-win rule, licence points,
  the penalty ledger and bans, and the rebuilds of every total derived from
  results. Moved out of `app.py` unchanged on 2026-11-16. `app.py` imports
  its names and hands it the database connection with `engine.bind()`; a
  script or test that wants it imports `app` first. New scoring code goes
  here, not in `app.py`. Its last section, "Recorded figures", reads the
  user's own records (`docs/standings.md`).
- `database.py` — schema in `init_db()`, upgrades in `_migrate()`.
- `templates/` — 58 Jinja2 templates; the pages extend `base.html`. The stylesheet
  is `static/ifma.css` and the script `static/ifma.js`, served files since 4A.
- `test_rules.py` — the unittest suite, 614 tests. Despite its name it covers
  far more than the money rules: standings, titles, timelines, the season
  page, forms, and the three whole-app checks below.
- `check.py`, `checks/`, `hooks/` — the checks every commit passes.
- `codex.py` / `import_codex.py` / `verify_codex.py` — the reader for
  `docs_data/source/IFMA_Master_Data_Codex.md`, the consolidated export of the
  old Excel files; the import that built Formula X and Formula S from it; and
  the checker that compares a database with it. `import_codex.py` refuses a
  database holding real rows unless forced. Do not run it at `ifma.db`.
- `docs_data/` — the two history documents parsed to JSON, and `source/`,
  which holds the codex and both documents themselves.
- `clear_arbitrary.py` — removes the values the app knows it invented
  (`--apply` to write).
- `import_recorded.py` — loads the user's own records into `recorded_figure`
  and takes the invented fastest laps out. A dry run on a copy unless
  `--apply`, which snapshots first (`docs/data.md`).
- `showcars.py` — the drawn car blueprints a championship falls back to.
- `archive/` — one-off scripts that were run once in September 2026. Each
  refuses to run without `--run-archived`. See `archive/README.md`.
- `specs/` — task briefs, the reviews, and the current plan.

Run from source with `python app.py`. `IFMA_NO_BROWSER=1` suppresses the
auto-opened tab. **A rebuilt exe is finished only when `dist\IFMA.exe` has
been copied over the root `IFMA.exe`, and never while IFMA.exe is running**
(`docs/build.md`).

## The data model

```
year → championship → era → season → race → race_result
franchise → team_entry → contract → driver
```

The load-bearing idea is **`team_entry`**: a team is not one row, it is *a
franchise's entry in one specific season*, carrying that season's budget,
colours, manufacturer, car model and engine model. Preserve this. Do not
flatten teams into a single row.

Three levels, three words, two tables. Do not mix them up, and do not coin a
fourth:

```
franchise        the constructor lineage: the whole thing
  team entry     a run of seasons under one name — DERIVED, not stored
    team_entry   one season ("season entry"): budget, livery, engine, car, line-up
```

- A rename is not a new franchise. `parent_franchise_id` is only for a
  succession (a buyout, a slot handover).
- A franchise spans championships.
- A season entry has no list of its own: it is reached from its lineage or
  from its season. `/teams` is only a redirect.
- Anything that spans seasons links to the lineage; anything inside one season
  links to the season entry.
- Years are stored from 1 and shown from 0. Nothing orders by `year.id`.

All of it, with the reasons: `docs/model.md`.

## Before every commit

**Run `python check.py` and put its output in the report.** It runs the linter
(`pyflakes`), compiles every template and runs the tests. Three of those tests
look at the whole app from the outside (`checks/pages.py`):

- every page answers on a small world,
- every page answers on an **empty** world,
- **every edit form posted back untouched leaves the database exactly as it
  was.**

`python check.py --real` also opens the pages of a COPY of `ifma.db`. A git
hook runs the fast part on every commit; switch it on once per checkout with
`git config core.hooksPath hooks`.

**Changing how places or points are decided: dump the tables first.**
`python checks/tables.py dump <label>` writes every season's final tables and
every licence total, from a copy of `ifma.db`, into `backups/tables/`. Run it
before and after, then `python checks/tables.py diff`. What moved is either
what the change was for, or a bug. (`--db PATH` dumps a copy of another file.)

## House rules

**The world's vocabulary is the user's, not yours — do not coin terms and do
not use a defined one loosely.** A **Crown Championship** is both titles,
drivers' and constructors', taken in one season by one team. The user's
histories shorten it to a capitalised **Crown**, which is still the double.
Using the word for ONE title ("a constructors' crown", "crowned champion")
claims a double that may not have happened: six season summaries once did,
and one of them was false. Say "title" or "championship" for one, "Crown
Championship" for both, and check the data before writing either into prose.
The in-app `/glossary` is the reference; link to it rather than inventing a
synonym.

**Never delete or reset `ifma.db`.** It is the user's real data and it is not
in version control. Probe and experiment on a copy, with the redirect asserted
before anything runs. Back up before any write to the real file.

**A guard you have not seen working is not a guard.** When redirecting a
destructive operation — a seed, a migration, a test run — verify the redirect
took effect before running it, and abort if it did not. Every new check gets a
test that shows it failing on purpose.

**Schema changes go through `_migrate()` in `database.py`**, as an entry in the
`additions` list, so an existing database gains the column on next launch. New
*tables* go in `init_db()` with `CREATE TABLE IF NOT EXISTS`. An index on a
migrated column goes in the short index block AFTER `_migrate()`. A start must
not change the database file when nothing was edited.

**A form may only write what somebody changed.** Put what is stored, and
nothing else, in an input. Give a select an option for "not set". Never post a
default: a slider once stored its resting position, a bulk page its
placeholder colours. The untouched-forms test holds every form to this the day
its page is linked from anywhere.

**A value nobody chose is not a value.** No placeholders in stored data. Where
a value had to be invented so a feature had something to work on, it is logged
in `data_note` and counted on `/health` (`docs/data.md`).

**Derive, do not store; recompute, never increment.** A figure that can be
rebuilt from results is rebuilt from results. One function answers each
question, and everything reads it: `constructor_ranks()` for who finished
where, `lineage_seasons()` for a lineage's seasons, `season_board()` for the
season page, `penalty_ledger()` for what stands against a driver. Do not write
a second query for something one of them already answers. Anything that writes
`race_result` calls `invalidate_standings()`.

**A change that touches many rows is plan, preview, apply, record, undo.**
The user sees what will change before it does, and the app can reverse exactly
what it did. Ending a season is the model (`docs/season-cycle.md`): the preview
runs the real routine inside a savepoint and rolls it back, so it cannot
disagree with the button. "Carry the grid" follows the same shape.

**Money is euros, and parked** (`money_on()`, off by default). An ending
touches no budget, salary, loan, prize or driver value while it is off.
Penalties, bans and licence points are not money.

**A message says what kind it is:** `flash(text, "ok" | "warn" | "alert" |
"info")`. A refusal is "warn", something missing or broken is "alert". A test
fails on a `flash()` with no kind.

**A colour is `#rgb` or `#rrggbb`, checked on save** (`clean_colour`,
`posted_colour`). `livery(color, name)` gives the colour to DRAW for a team
that has none stored; it is paint, never something to put in a form.

**Every page of a kind has the same structure, whatever its data.** A season
with less recorded gets the same panels and columns, emptier; an empty piece
says why it is empty. Do not hide a piece behind `{% if data %}`.

**Reuse the existing helpers**: `fmt_money` and `fmt_compact` for currency,
`prestige_rank` for prestige tiers, `flag_svg` for flags (drawn, never emoji),
`save_upload` / `delete_upload` for images, `_safe_delete` for delete routes,
`get_setting` / `set_setting` for settings, `franchise_chain` for a succession,
`local_path` / `with_query` for a return address, `ui.section` for edit forms.

**Follow the surrounding style.** No new dependencies, no build step, no
frontend framework. Plain Flask, plain Jinja2, plain SQL. A developer tool
that the app does not need at run time (the linter) is not a dependency.

**Nothing outside the project folder without asking first.** Installing
software, changing system settings, and touching files elsewhere on the
machine are out of scope unless the user has said yes to that thing.

## Where the detail is

| File | Open it before you touch |
|---|---|
| `docs/model.md` | anything that stores or links a team, a season entry, a lineage, a year; carrying the grid; the calendar |
| `docs/standings.md` | how places, points, titles or career totals are computed, cached or shown; the results screen |
| `docs/season-cycle.md` | ending, re-opening or deleting a season; its calendar; a cancelled round; the money switch |
| `docs/licence.md` | Super Licence points |
| `docs/penalties.md` | penalty points, the offence catalogue, thresholds, bans |
| `docs/rules.md` | the rule catalogue, an era's preset, a season's departures, tracking switches |
| `docs/pages.md` | a page, a list, a panel grid, an edit form, a URL, a filter, search |
| `docs/forza-world-2.md` | anything under `/fw`, the new front (2.0): the idea, the rules of its look, its pages, its gaps. `DESIGN.md` is the look dropped on 2026-11-30 |
| `docs/design.md` | the stylesheet as built to 1.6, a colour, a material, type, flags, fonts |
| `docs/timeline.md` | `.tlx`, the timeline page, mini timelines, spells timelines |
| `docs/data.md` | correcting stored data, importing, inventing a value, the newsroom's stories |
| `docs/build.md` | rebuilding the exe, what happens at launch, snapshots, adding a column or an index |
| `FEATURES.md` | planning any work: every feature, marked Built, Partial or Missing |
| `specs/plan-2026-11-16.md`, `ROADMAP.md` | what is being built now, in which order, and why; the one-page view for the user |
| `specs/review-2026-11-15.md` | the 90 findings the plan answers |

Each topic file records why, which the code never does. When a rule in one
stops being true, correct it there the same day.

## Decisions

Newest first. A decision recorded here overrides an older rule in a topic
file; when you meet such a rule, correct the topic file.

**2026-11-30, the user:** no more data is asked of him; the work is the app. He dropped the charcoal-and-sand look of `DESIGN.md` whole ("it suits Loft") and asked for the app designed again from nothing: **Forza World 2.0, the new front, lives under `/fw`** (`fw_views.py`, `fw_data.py`, `templates/fw_*.html`, `static/fw/`), started that evening by Claude in chat. Read `docs/forza-world-2.md` before touching it; `ROADMAP.md` section 0 is the order of work. The 1.6 pages are the Workshop until rebuilt. The dropped look's files (`look2.css`, `*2.html`, `/dev/look`) wait for removal: build nothing on them. The same day every livery was filled (each with a `derived` `data_note`).
**2026-11-19, the user:** the main technical role is **Technical Director** (an engineer is someone else); the app's face is
**Forza World**; a developer switch between the looks, removed after 2.0. **2026-11-20:** 4C and 4D merged: pages move to the new look one by one. **2026-11-21:** the homepage stays the 1.6 one, in both looks.

**2026-11-16, the user, evening:** the content is there to see the systems work; its truth is not a priority.
**No corrections to it now: build and polish the app.** 1.6 called done; round 3 answered "go" (the plan's recommendations). Earlier
that day: FX S7 R14 is a dead heat; licence points keep the app's count; a bump zips the old version, renames the folder.

**2026-11-16, the user, on round 2:** yes to all.

- **The invented fastest laps come out** of the points, super wins, licences
  and the award; the codex's fastest-lap points per driver per season and the
  roster's career figures go in (`import_recorded.py`, `docs/standings.md`).
- **Where two records disagree, the app's own figure is shown, and every
  contradiction is flagged** with an amber mark (`ui.disputed`) that explains
  it on hover, and listed on `/health/records`. Never corrected silently.
- **The roster's career totals run to the latest finished season**, Formula X
  season 19, as its own heading says ("until Season 19").

**2026-11-16, the user, on `specs/plan-2026-11-16.md` round 1 ("yes to all,
no GitHub copy yet"):**

- **Order.** Protect, guard rails, season cycle (done); true record and design; story last.
- **The game layer is split.** *Money* (salaries, budgets, loans, prizes,
  driver value) is parked behind one switch in Settings, and season end skips
  it while parked. *Penalties and bans* stay on. *Licence points* stay, shown
  as a count, gating nothing. *Sponsorships* stay reachable, under the money
  switch. The academy waits.
- **1.5 was cut after Stage 2.** The 2026-10-06 constructor page opens 2.0.
- **Starting position and pole.** Typed on the results screen as one more line
  of car numbers. Stored as one column on a result. A pole is start position 1;
  in an era that tracks poles only, the screen asks for the pole sitter alone.
  Shown: poles, front rows, places gained.
- **"Manage season"** holds end, re-open, delete, calendar, cancelled rounds.
- **No remote copy on GitHub yet**; do not create or prepare one until asked.

**2026-11-15, the user, answering the review:**

- **Places level on points go by countback** of finishing places (most wins,
  then most seconds, and so on), never by name. Drivers level on everything
  share the place. Built (2E).
- **Formula X season 7 round 14 is a true dead heat** and stays: two winners,
  no second place, marked `dead_heat` (2026-11-16). The one kept on purpose.
  The other 17 shared places are slips for the user to rule on. A version for
  other people must not accept a shared place.
- **A super win is a win with the fastest lap** by default. Built as the
  system rule `super_win` (`docs/rules.md`): win and fastest lap, pole and
  win, or pole and win and fastest lap, set per era and season.

**2026-10-05 and earlier:** recorded in the topic files, with their dates.

## The documents

- **`CLAUDE.md`** — this file. The core. Keep it under 300 lines (it was
  1,030): a new rule goes here in two or three lines, its story in a topic file.
- **`docs/*.md`** — how each area works and why. Permanent.
- **`FEATURES.md`** — what IFMA is meant to do, with each feature marked Built,
  Partial or Missing. Update the markers when a feature lands.
- **`specs/*.md`** — one task each, the reviews, and the plan. A task brief is
  deleted once the user confirms it is done, not on implementation alone.

Where a spec and `FEATURES.md` disagree, `FEATURES.md` describes the intent.
Neither overrides this file on *how* to write the code.

## Known problems — do not "fix" these unasked

- All routes live in `app.py`. Splitting it into blueprints is not wanted.
  The scoring code is in `engine.py` (the user's yes, 2026-11-16); nothing
  else is to be split off unasked.
- The `.tl-*` quarter-grid rules and the `.ctl-*` dashboard strip in
  `static/ifma.css` are dead, but still in the file. Remove them by matching each
  **rule** by its selector, never by cutting between comment banners: a range
  cut once took Tabs, sliders, Search, Glossary and the stacked-table rules
  with it.
