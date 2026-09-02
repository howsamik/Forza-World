# Spec — Clear the open list

Seven parts, ordered by risk. Read `CLAUDE.md` first. Finish and verify each
part before starting the next, and commit after each one so any part can be
rolled back on its own.

**Permission granted for this spec only:** `pip install pyinstaller` in Part 6.
Nothing else outside the project folder.

---

## Part 1 — Fix the Crown stat (wrong data, fix is small)

`team_entry_stats` decides a Crown like this:

```python
champ_driver_team = d[0]["id"] if d else None
if champ_driver_team == te_id:
```

`d[0]["id"]` is a **driver** id. `te_id` is a **team entry** id. Different id
spaces, both small autoincrement integers, so they collide occasionally — the
Crown fires at random rather than never. It is displayed on team profiles, so
the number on screen is wrong today.

`team_entry_titles(te_id, season_id)` already does this correctly, forty lines
below. Use it. A Crown is won when that helper reports **both** WCC and WDC.

Add a test that a team entry whose driver did **not** win the WDC scores zero
Crowns, and one where the same integer appears as both a driver id and a team
entry id — that is the case the old code got wrong.

---

## Part 2 — Mark the seeded data so it can be removed

`ifma.db` holds a test fill — 372 race results and everything around them —
with nothing distinguishing it from real data. Before any Excel import it has
to come out, and there is currently no query that finds it.

Add `is_seed INTEGER NOT NULL DEFAULT 0` via `_migrate`'s `additions` list to
every table the seed writes to: `cycle`, `championship`, `era`, `season`,
`race`, `race_result`, `driver`, `circuit`, `franchise`, `manufacturer`,
`team_entry`, `contract`, `sponsor`, `loan`, `staff`, `appointment`,
`news_log`.

Then set `is_seed = 1` on every row currently in those tables, since everything
there today is seeded. Do this in a one-off script, not in `_migrate` — a
migration that flags rows as fake must never run on a database holding real
data.

Add a `/settings` button, **Remove test data**, that deletes every `is_seed = 1`
row in foreign-key-safe order and reports how many rows went. Put a typed
confirmation on it — the user types `REMOVE` — because it is unrecoverable.

Rows created through the app must always get `is_seed = 0`. The column default
handles that; confirm no insert passes a value.

---

## Part 3 — Make the test fill reproducible

`seed_testfill.py` is no longer in the project folder. Check `git log --stat`
for it.

- **If it is in history:** restore it to the project folder and commit it.
- **If it is not:** rewrite it to produce the same shape — the counts and the
  awkward cases are listed in the 1.4 `README.txt` and in the current database.
  It must set `is_seed = 1` on everything it writes, and it must refuse to run
  against a database that already contains any `is_seed = 0` row.

That refusal is the point of this part: once real data exists, re-seeding must
be impossible rather than merely discouraged.

---

## Part 4 — The four missing fields

All four via `_migrate`'s `additions` list, all four editable in the forms that
own them, all four shown where that record is displayed.

| Table | Column | Notes |
|---|---|---|
| `franchise` | `country TEXT` | A team's country belongs to the lineage, not to one season. Show the flag with the existing `flag_emoji` helper, and use the same searchable flag picker the driver form uses. |
| `loan` | `loan_type TEXT NOT NULL DEFAULT 'voluntary'` | `'voluntary'` or `'emergency'`. Backfill existing rows from the interest rate: 20% is emergency, anything else voluntary. Emergency loans taken automatically must set it. |
| `loan` | `taken_cycle_id INTEGER`, `taken_quarter INTEGER` | When the loan was taken. Backfill from the season of the loan's `team_entry`. |
| `circuit` | `lap_record_cycle_id INTEGER`, `lap_record_quarter INTEGER` | When the lap record was set. Leave null where unknown; display "date unknown" rather than guessing. |

Dating uses cycle plus quarter throughout, the same as seasons and
appointments. Do not invent a second date format.

---

## Part 5 — Season rule toggles

A season's "specific rules" is one freeform `extra_rules` text box. It should
be a list of named rules, each on or off per season.

The rules are not fixed and the user has never enumerated them, so **he defines
them**:

- New table `season_rule` — `id`, `name`, `description`, `is_archived`. This is
  the catalogue of rules that can exist, managed in Settings.
- New table `season_rule_state` — `season_id`, `season_rule_id`, `is_on`. Absent
  row means off.
- On the season form, every non-archived rule appears as a labelled toggle.
- A new season starts with the previous season's toggles in the same era, as a
  starting point the user can change.

**Keep the `extra_rules` column and keep showing it**, labelled as a free note.
Do not parse it and do not delete it — it holds text the user wrote and no
parser will read it correctly.

Archiving a rule hides it from new seasons but leaves history intact. Rules are
never deleted once any season references them.

---

## Part 6 — Rebuild the executable

`IFMA.exe` is a July build and shows none of this. `pip install pyinstaller`,
then `pyinstaller IFMA.spec`, then copy the result from `dist/` to the project
root next to `ifma.db`.

Confirm the rebuilt app launches, reaches `http://127.0.0.1:8080/`, and shows
the Staff pages. Then delete `build/` and `dist/` again — both are ignored by
git and regenerate on demand.

---

## Part 7 — Tidy

Delete `specs/staff-fixes.md` and `specs/staff.md` if either is still present:
both are implemented and confirmed. Update `FEATURES.md` status markers for
everything this spec changes — team country, loan fields, lap record date and
season rule toggles all move off **Missing** or **Partial**.

---

## Done means

1. Full test suite passes and `ifma.db` is untouched by the run.
2. New tests cover: the Crown fix including the colliding-id case, the seed
   removal deleting only `is_seed = 1` rows, the loan type backfill, and a
   season inheriting the previous season's toggles.
3. `python app.py` starts clean, and every page that shows a changed record
   renders with the real data in `ifma.db`.
4. A database from before this spec opens and migrates without losing a row.

Report back: what changed, anything this spec got wrong or left ambiguous, and
anything you decided that it did not cover.
