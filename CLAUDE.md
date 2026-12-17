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

- **This repository is Forza World.** Version 3.0 was built here from the
  2.0 code, by the plan in `PLAN.md`, in nine stages (0 to 8), one pull
  request each into `main` (see "Building 3.0" below; where each stands: `ROADMAP.md`).
  1.6 ends at commit `d4bb0d0`, 2.0 at `2f9c3be`; on the user's laptop both
  stay frozen in folders of their own (`IFMA v1.6`, `IFMA v2.0`).
- **Flask** serving pages to `http://127.0.0.1:8082` (1.6 is on 8080, 2.0 on 8081). Flask is the only
  thing the app needs to run (`requirements.txt`). Developer tools are in
  `requirements-dev.txt` and are not dependencies of the app.
- **SQLite**, one file: `ifma.db`, next to the app. Not in git.
- `app.py` — every handler: what a form saves and what a Race control page is given
  (about 9,400 lines), at `/race-control/...`; the 1.6 and 2.0 addresses forward from here.
- `fw_views.py`, `fw_work.py` — the blueprint `fw`: the reading pages at the root (Compare at
  `/hall-of-fame/compare`), and Race control's Overview, record, market and seasons. `fw_data.py` gathers what they show,
  from `engine.py`; it never imports `app.py`.
- `engine.py` — the scoring code: rules lookup, points schemes, standings with countback,
  constructor ranks, titles, the super-win rule, licence points, the penalty ledger and bans, and
  the rebuilds of every total derived from results. Moved out of `app.py` unchanged on 2026-11-16.
  `app.py` imports its names and hands it the database connection with `engine.bind()`; a script or
  test that wants it imports `app` first. New scoring code goes here, not in `app.py`. Its last
  section, "Recorded figures", reads the user's own records (`docs/standings.md`).
- `database.py` — schema in `init_db()`, upgrades in `_migrate()`.
- `templates/` — 70 Jinja2 templates, all `fw_*.html`. Reading pages extend
  `fw_base.html`, Race control pages `fw_ws.html`; forms are built from the pieces
  in `fw_f.html`. A test fails on a template nothing uses and on a macro of
  `fw_m.html` or `fw_f.html` nothing calls (`TestTheFinish`). The stylesheet is `static/fw/fw.css`, the script
  `static/fw/fw.js`, and `results.js` for the results screen.
- `test_rules.py` — the unittest suite, 720 tests: standings, titles, forms, the handlers, and
  the three whole-app checks below. `docs/tests-removed-2.0.md` lists the 1.6 tests that went.
- `check.py`, `checks/`, `hooks/` — the checks every commit passes.
- `codex.py` / `import_codex.py` / `verify_codex.py` — the reader for
  `docs_data/source/IFMA_Master_Data_Codex.md`, the consolidated export of the old Excel files;
  the import that built Formula X and Formula S from it; and the checker that compares a database
  with it. `import_codex.py` refuses a database holding real rows unless forced. Do not run it at `ifma.db`.
- `docs_data/` — the history documents as JSON, and `source/` with the codex.
  `archive/` — one-off scripts of September 2026. `specs/` — 1.6's briefs: history.
- `clear_arbitrary.py` — removes values the app invented (`--apply` writes).
- `import_recorded.py` — loads the user's own records into `recorded_figure`
  and takes the invented fastest laps out; `import_laps.py` enters Sam's lists of fastest laps
  round by round, with `--undo`. Both a dry run on a copy unless `--apply`, which snapshots first (`docs/data.md`).

Run from source with `python app.py`. `IFMA_NO_BROWSER=1` suppresses the
auto-opened tab; `IFMA_PORT` changes the port. The exe is built on GitHub's Windows
machines for each release: `.github/workflows/windows-exe.yml` runs `check.py`, PyInstaller
and `release.py`, which makes the release folder, tries a copy and zips it (`docs/build.md`).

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

## Building 3.0

- **`PLAN.md` is the plan; build to it.** Section 4 lists every page: what
  it shows, where each part comes from, what is left out. Leaving out anything
  not already under *Left out* is a question for the user, asked first.
- **One stage at a time** (`PLAN.md` section 8), each on its own branch with one pull
  request. Never start the next stage without the user's word. Stage 8, the finish, is the
  last the plan has; work after it is the user's to name.
- **Every page gets a test naming its planned parts**, so a part that goes
  missing fails the suite.
- **Show the result:** screenshots in Day and Night, each beside the 1.6 and
  2.0 page it replaces. Run those versions from their commits in a worktree
  (`git worktree add ../v16 d4bb0d0`) on another port, with a copy of the data.
- **Data in a cloud thread:** no `ifma.db` comes with a clone. Copy the one in
  the project's files (`/mnt/project-files/`) to `ifma.db`; never write back.

## Before every commit

**Run `python check.py` and put its output in the report.** It runs the linter
(`pyflakes`), compiles every template and runs the tests. Three of those tests
look at the whole app from the outside (`checks/pages.py`):

every page answers on a small world and on an **empty** one, and **every edit
form posted back untouched leaves the database exactly as it was.**

`python check.py --real` also opens the pages of a COPY of `ifma.db`. A git
hook runs the fast part on every commit; switch it on once per checkout with
`git config core.hooksPath hooks`.

**Changing how places or points are decided: dump the tables first.**
`python checks/tables.py dump <label>` writes every season's final tables and
every licence total, from a copy of `ifma.db`, into `backups/tables/`. Run it
before and after, then `python checks/tables.py diff`: what moved is the point of the change, or a bug.

## House rules

**The world's vocabulary is the user's, not yours — do not coin terms and do
not use a defined one loosely.** A **Crown Championship** is both titles,
drivers' and constructors', taken in one season by one team. The user's
histories shorten it to a capitalised **Crown**, which is still the double.
Using the word for ONE title ("a constructors' crown", "crowned champion")
claims a double that may not have happened: six season summaries once did,
and one of them was false. Say "title" or "championship" for one, "Crown
Championship" for both, and check the data before writing either into prose.
The in-app `/glossary` (`fw_data.GLOSSARY`) is the reference; link to it rather
than inventing a synonym.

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
where, `fw_data.season_view()` for the season page, `penalty_ledger()` for
what stands against a driver, the lookups of `fw_data` for a page. Do not write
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

**Reuse the existing helpers**: the `money` filter for currency, the `flagsvg`
filter for flags (drawn, never emoji), `save_upload` / `delete_upload` for
images, `_safe_delete` for delete routes, `get_setting` / `set_setting` for
settings, `local_path` / `with_query` for a return address, the macros of
`fw_f.html` for every field of a form and of `fw_m.html` for a plate, a chip,
a flag. `fw_data.colour()` is the only way a stored colour reaches a page.

**Follow the surrounding style.** No new dependencies, no build step, no
frontend framework. Plain Flask, Jinja2 and SQL. A developer tool is not a dependency.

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
| `docs/forza-world.md` | any page, list, form or address: 3.0 in short, the rules of the look, every stage of 3.0 with its rulings, Race control's forms, the gaps (until stage 8 `docs/forza-world-2.md`) |
| `docs/data.md` | correcting stored data, importing, inventing a value, the newsroom's stories |
| `docs/build.md` | rebuilding the exe, what happens at launch, snapshots, adding a column or an index |
| `FEATURES.md` | planning any work: every feature, marked Built, Partial or Missing |
| `ROADMAP.md` | where 3.0 stands, its pull requests and what is next; the one-page view for the user |
| `docs/tests-removed-2.0.md` | before restoring or rewriting a 1.6 test: which went, and why |

Each topic file records why. When a rule in one stops being true, correct it the same day.

## Decisions

Newest first. A decision recorded here overrides an older rule in a topic
file; when you meet such a rule, correct the topic file.

**2026-12-17, the user:** the app is to feel native, not like a web app: **3.1** opens in a window of its own (Edge in app mode, `desktop.py`), starts from a folder instead of one unpacking file, keeps drawn pages (`pagecache.py`) and swaps pages in place (`fw.js`); details and reasons in `docs/build.md`. A rebuild in Rust is under his consideration, and major layout changes come later.

**2026-12-06, the user, on stage 8's questions:** Compare gains fastest laps, super wins, retirements and best finish; the code only tests call is removed, in its own pull request; the Glossary's new entries stay; the exe is built on GitHub's Windows machines, not his laptop, and 3.0 is published as a GitHub release with a README written for publishing (`docs/build.md`).

**2026-12-06, the user, on stage 7:** the app marks a driver standing in between two contracts of a seat's regular driver a substitution, says so, and can be told it is not one; seats named #1 and #2 are set per season; a replacement gives the right driver's own number, else their fallback, else asks for one; a swapped name keeps its possessive (Higgins', Thayakaran's); the Newsdesk by year, the league-move question and moving a raced driver stay as built; the six shared names are linked once, at the first start (`docs/forza-world.md`).

**2026-12-05, the user, on stage 6:** release deletes a contract, the market's table saves at once, a finished season stays editable, a name a driver shares with a CEO links the driver, a person's and a manufacturer's "In the news" keep plain matching, Most mentioned counts drivers and teams. A driver who raced for a team that season is not released or moved off it. A moved post loses its pin. Stage 7 is added (`PLAN.md` 4.13): a contract's rounds, cars per team (2), replacing a wrong driver for a season or chosen rounds with its posts, a driver's posts held, a league move that asks whether to recount, the Newsdesk by year.

**2026-12-05, the user, on stage 5:** the five cover styles, covers dark in Day and Night, the feed as one page, Most mentioned at eight names, an issue as a paper's year led by its newest headline, and the name filter all stay; in stage 6 a post also links the CEOs, Technical Directors and manufacturers it names, a name shared with a team linking the team. Longest-name matching awaits his word (`docs/forza-world.md`).

**2026-12-05, the user, on stage 4:** fastest laps and super wins are Hall of fame records though few seasons record their laps yet ("data I have, just not in the database yet"): each says how many seasons it is counted in and fills in as laps are entered; single-season records count finished seasons only; a Crown Championship plaque keeps its gold edge (`docs/forza-world.md`).

**2026-12-05, the user, on stage 3:** results use no red or green (points plain ink, a finish without points grey, a retirement a grey "Ret", a disqualification black, medals as they are); 1.6's FL and Pen columns and the non-starters stay on a season's results; the Seasons zoom keeps 2.0's champions, an overview both top threes, a grid card its CEO and Technical Director (`docs/forza-world.md`).

**2026-12-04, the user, on stage 1:** 1.6's extra figures stay on a championship's tables; 2.0's champions and leaders tables stay, full in the Hall of fame and smaller on a championship; retired names are grey and upright, never italic; a league move keeps 1.6's licence behaviour, marked for a rethink (`PLAN.md` section 11, `docs/licence.md`).

**2026-12-04, the user:** 2.0 judged a downgrade from 1.6; **Forza World 3.0** is planned in `PLAN.md` and agreed: world first with a series switch, seven doors, Formula X red, Formula S green, Endurance blue, no Customize buttons. The code moved to this private GitHub repository (replacing "no GitHub copy yet") and is built by a Claude Code project, a stage per pull request.

**2026-11-30, the user:** no more data is asked of him; the work is the app. He dropped the charcoal-and-sand look whole ("it suits Loft") and asked for the app designed again from nothing: **Forza World 2.0**. Charcoal is fine, the sand accent was the problem; the two apps must not look alike; Archivo; dark mode; "very well organised, kinda minimalistic, clearly defined, each table should read nicely"; One UI and Airbnb for structure; no purple.

**2026-11-19, the user:** the main technical role is **Technical Director** (an engineer is someone else); the app's face is **Forza World**.

**2026-11-16, the user, evening:** the content is there to see the systems work; its truth is not a priority. **No corrections to it now: build and polish the app.** 1.6 called done; round 3 answered "go" (the plan's recommendations). Earlier that day: FX S7 R14 is a dead heat; licence points keep the app's count; a bump zips the old version, renames the folder.

**2026-11-16, the user, on round 2:** yes to all.
- **The invented fastest laps come out** of the points, super wins, licences and the award; the codex's fastest-lap points per driver per season and the roster's career figures go in (`import_recorded.py`, `docs/standings.md`).
- **Where two records disagree, the app's own figure is shown, and every contradiction is flagged** with an amber mark (`m.flagmark`) that explains it on hover, and listed on `/health/records`. Never corrected silently.
- **The roster's career totals run to Formula X season 19** ("until Season 19").

**2026-11-16, the user, on `specs/plan-2026-11-16.md` round 1:**
- **The game layer is split.** *Money* (salaries, budgets, loans, prizes, driver value) is parked behind one switch in Settings, and season end skips it while parked. *Penalties and bans* stay on. *Licence points* stay, shown as a count, gating nothing. *Sponsorships* stay reachable, under the money switch. The academy waits.
- **Starting position and pole:** one more line of car numbers on the results screen, one column on a result; a pole is start position 1.
- **"Manage season"** holds end, re-open, delete, calendar, cancelled rounds.

**2026-11-15, the user, answering the review:**
- **Places level on points go by countback** of finishing places (most wins, then most seconds, and so on), never by name. Drivers level on everything share the place. Built (2E).
- **Formula X season 7 round 14 is a true dead heat** and stays: two winners, no second place, marked `dead_heat` (2026-11-16). The one kept on purpose. The other 17 shared places are slips for the user to rule on. A version for other people must not accept a shared place.
- **A super win is a win with the fastest lap** by default. Built as the system rule `super_win` (`docs/rules.md`): win and fastest lap, pole and win, or pole and win and fastest lap, set per era and season.

**2026-10-05 and earlier:** recorded in the topic files, with their dates.

## The documents

- **`CLAUDE.md`** — this file. Keep it under 300 lines: a new rule goes here
  in two or three lines, its story in a topic file.
- **`docs/*.md`** — how each area works and why. Permanent.
- **`FEATURES.md`** — what IFMA is meant to do, with each feature marked Built,
  Partial or Missing. Update the markers when a feature lands.

## Known problems — do not "fix" these unasked

- The handlers all live in `app.py`; splitting them further is not wanted unasked.
- `FEATURES.md` and the older topic files name 1.6 pages; their rules still hold. The code only tests called went on 2026-12-06 (`docs/tests-removed-2.0.md`).
