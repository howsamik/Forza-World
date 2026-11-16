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
- `app.py` — every route, and the logic of the pages (about 9,400 lines, 118 routes).
- `engine.py` — the scoring code: rules lookup, points schemes, standings with
  countback, constructor ranks, titles, the super-win rule, licence points,
  the penalty ledger and bans, and the rebuilds of every total derived from
  results. Moved out of `app.py` unchanged on 2026-11-16. `app.py` imports
  its names and hands it the database connection with `engine.bind()`; a
  script or test that wants it imports `app` first. New scoring code goes
  here, not in `app.py`.
- `database.py` — schema in `init_db()`, upgrades in `_migrate()`.
- `templates/` — 55 Jinja2 templates. All extend `base.html`, which also holds
  the entire stylesheet and all client-side JavaScript inline (5,400 lines).
- `test_rules.py` — the unittest suite, 511 tests. Despite its name it covers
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
what the change was for, or a bug.

Why these exist: saving Settings crashed on an undefined name for two months
beside 468 passing tests, because no test opened the page and pressed Save.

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

**Money is parked** (`money_on()`, off by default). An ending touches no
budget, salary, loan, prize or driver value while it is off. Penalties, bans
and licence points are not money.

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

**Money is euros.**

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
| `docs/design.md` | the stylesheet, a colour, a material, type, flags, fonts |
| `docs/timeline.md` | `.tlx`, the timeline page, mini timelines, spells timelines |
| `docs/data.md` | correcting stored data, importing, inventing a value, the newsroom's stories |
| `docs/build.md` | rebuilding the exe, what happens at launch, snapshots, adding a column or an index |
| `FEATURES.md` | planning any work: every feature, marked Built, Partial or Missing |
| `specs/plan-2026-11-16.md` | what is being built now, in which order, and why |
| `specs/review-2026-11-15.md` | the 90 findings the plan answers |

Each topic file was moved out of this one on 2026-11-16, word for word. They
record why, which the code never does. When a rule in one stops being true,
correct it there the same day.

## Decisions

Newest first. A decision recorded here overrides an older rule in a topic
file; when you meet such a rule, correct the topic file.

**2026-11-16, the user, on `specs/plan-2026-11-16.md` round 1 ("yes to all,
no GitHub copy yet"):**

- **Order.** Stages 0 to 2 first: protect, guard rails, the season cycle. Then
  the true record, with the design decision running beside it. The story last.
- **The game layer is split.** *Money* (salaries, budgets, loans, prizes,
  driver value) is parked behind one switch in Settings, and season end skips
  it while parked. *Penalties and bans* stay on. *Licence points* stay, shown
  as a count, gating nothing. *Sponsorships* stay reachable, under the money
  switch. The academy waits.
- **1.5 is cut after Stage 2, on the current look.** The constructor page the
  user asked for on 2026-10-06 is the first page of the new look and opens 2.0.
- **Starting position and pole.** Typed on the results screen as one more line
  of car numbers. Stored as one column on a result. A pole is start position 1;
  in an era that tracks poles only, the screen asks for the pole sitter alone.
  Shown: poles, front rows, places gained.
- **A "Manage season" page** holds end, re-open, delete, calendar and
  cancelled rounds, from Stage 2 on. Reading pages read.
- **`pyflakes` may be installed** as a developer tool.
- **No remote copy on GitHub yet.** Do not create one or prepare for one
  until asked.
- Done under this round: the five hand-named snapshots copied to
  `../IFMA-backups/2026-11-16-named-restore-points/`; 261 leftover test
  pictures deleted from `uploads/`; the review, the plan and
  `docs_data/source/` committed.

**2026-11-15, the user, answering the review:**

- **Places level on points go by countback** of finishing places (most wins,
  then most seconds, and so on), never by name. Drivers level on everything
  share the place. Not built yet (plan, package 2E).
- **Formula X season 7 round 14 is a true dead heat** and stays: two winners,
  no second place. It is the one shared place the database keeps on purpose.
  The other 17 shared places are slips for the user to rule on. A version for
  other people must not accept a shared place.
- **A super win is a win with the fastest lap** by default. Built as the
  system rule `super_win` (`docs/rules.md`): win and fastest lap, pole and
  win, or pole and win and fastest lap, set per era and season.
- The codex and both history documents live in `docs_data/source/`.

**2026-11-16, the user, on round 2:** yes to all.

- **The invented fastest laps come out** of the points, super wins, licences
  and the award. The codex's fastest-lap figures per driver per season go in,
  and the roster's career figures.
- **Where two records disagree, the app's own record wins, and every
  contradiction is flagged** with a warning mark that explains the conflict
  on hover.
- **The scoring code moves to `engine.py`.** Done.
- **The roster's career totals run to the latest finished season**, Formula X
  season 19, as its own heading says ("until Season 19").

**Still open** (plan, round 3): everything about the new look.

**2026-10-05 and earlier:** recorded in the topic files, with their dates.

## The documents

- **`CLAUDE.md`** — this file. The core. Keep it under 300 lines: a new rule
  that holds everywhere goes here in two or three lines, and its story goes in
  a topic file. It was 1,030 lines, read whole at the start of every session.
- **`docs/*.md`** — how each area works and why. Permanent.
- **`FEATURES.md`** — what IFMA is meant to do, with each feature marked Built,
  Partial or Missing. Update the markers when a feature lands.
- **`specs/*.md`** — one task each, the reviews, and the plan. A task brief is
  deleted once the user confirms it is done, not on implementation alone.

Where a spec and `FEATURES.md` disagree, `FEATURES.md` describes the intent.
Neither overrides this file on *how* to write the code.

## Known problems — do not "fix" these unasked

- `templates/base.html` holds the whole stylesheet and all the JavaScript.
  Moving them into served files is in the plan (Stage 4A) and waits for it.
- All routes live in `app.py`. Splitting it into blueprints is not wanted.
  The scoring code is in `engine.py` (the user's yes, 2026-11-16); nothing
  else is to be split off unasked.
- The `.tl-*` quarter-grid rules and the `.ctl-*` dashboard strip in
  `base.html` are dead, but still in the file. Remove them by matching each
  **rule** by its selector, never by cutting between comment banners: a range
  cut once took Tabs, sliders, Search, Glossary and the stacked-table rules
  with it.
