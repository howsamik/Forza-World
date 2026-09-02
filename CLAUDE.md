# IFMA — standing briefing

Read this first, every session.

## What this is

**IFMA** (International Forza Motorsports Association) is a personal database of
racing-game history: championships, seasons, races, results, drivers, teams,
manufacturers and circuits. It replaces a large hand-maintained Excel file.
Single user, runs locally, no network, no authentication.

## Stack and layout

- **Flask** serving pages to `http://127.0.0.1:8080`. Flask is the only
  third-party dependency (`requirements.txt`).
- **SQLite**, one file: `ifma.db`, next to the app.
- `app.py` — every route and all business logic (~2,700 lines, 70 routes).
- `database.py` — schema in `init_db()`, upgrades in `_migrate()`.
- `templates/` — Jinja2 templates. All of them extend `base.html`, which also
  holds the entire stylesheet and all client-side JavaScript inline.
- `test_rules.py` — unittest suite covering season-end money logic.
- Packaged to `IFMA.exe` with `pyinstaller IFMA.spec`.

Run from source with `python app.py`.

## The data model

```
cycle → championship → era → season → race → race_result
franchise → team_entry → contract → driver
```

The load-bearing idea is **`team_entry`**: a team is not one row, it is *a
franchise's entry in one specific season*, carrying that season's budget,
colours and manufacturer. A team changing engine supplier or livery between
seasons is therefore a new `team_entry`, never an edit to history. Preserve
this. Do not flatten teams into a single row.

`franchise` is the lineage entity (`parent_franchise_id` chains ancestries).
Anything that belongs to a team *across* seasons attaches to `franchise`;
anything that belongs to one season attaches to `team_entry`.

Cycles are ordered by `cycle.id`. There is no explicit ordering column.

## House rules

**Never delete or reset `ifma.db`.** It is the user's real data and it is not
in version control (see `.gitignore` for why). If you need a database to
experiment with, make a copy under a different name.

**Schema changes go through `_migrate()` in `database.py`**, as an entry in the
`additions` list, so that an existing database gains the column on next launch
without losing data. Adding a column only to `init_db()` breaks every database
that already exists. New *tables* go in `init_db()` with `CREATE TABLE IF NOT
EXISTS` — that is safe for existing databases.

**Reuse the existing helpers** rather than writing new ones: `fmt_money` and
`fmt_compact` for currency, `prestige_rank` for prestige tiers, `flag_emoji`
for nationality flags, `save_upload` / `delete_upload` for images,
`_safe_delete` for delete routes, `get_setting` / `set_setting` for settings.

**Follow the surrounding style.** No new dependencies, no build step, no
frontend framework. Plain Flask, plain Jinja2, plain SQL.

**Money is euros.** Budgets, fees and loans are all in the same currency.

**Nothing outside the project folder without asking first.** Installing
software, changing PATH or other system settings, and touching files elsewhere
on the machine are out of scope for every spec, whether or not that spec says
so. Report what is needed and stop.

**A guard you have not seen working is not a guard.** When redirecting a
destructive operation — a seed, a migration, a test run — verify the redirect
actually took effect before running it, and abort if it did not. A patch that
silently matches nothing is the common case, not the rare one.

## The three documents

- **`CLAUDE.md`** — this file. How to work on the code. Permanent; update it
  when something in it stops being true.
- **`FEATURES.md`** — what IFMA is meant to do, in full, with each feature
  marked Built, Partial or Missing, and the agreed build order at the end.
  Read it before planning any work. Update the status markers when a feature
  lands.
- **`specs/*.md`** — one task each, disposable. When a spec is implemented and
  confirmed, it can be deleted.

Where a spec and `FEATURES.md` disagree, `FEATURES.md` describes the intent
and the spec describes one slice of work toward it. Neither overrides this
file on questions of *how* to write the code.

## Known problems — do not "fix" these unasked

- `templates/base.html` holds 608 CSS rules and all the JavaScript in one file.
  A restructure is planned but is not part of any current spec.
- All routes live in `app.py`. Splitting it into blueprints is not currently
  wanted.
