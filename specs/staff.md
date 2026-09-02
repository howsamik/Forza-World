# Spec — Staff: CEOs and Engineers

One task. Read `CLAUDE.md` first. Do the parts in order; Part 0 is a
prerequisite and must be finished and verified before Part 1 starts.

---

## Part 0 — Make the test suite safe to run (do this first)

`test_rules.py` currently calls `os.remove(DATABASE_PATH)` in `setUp()`, and
`DATABASE_PATH` resolves to `ifma.db` in the project folder. **Running the
tests today destroys the user's live database.**

Fix it so the suite runs against a throwaway database:

- Point the tests at a temporary file (for example via `tempfile.mkdtemp()`),
  created in `setUpClass` and removed in `tearDownClass`.
- Do this by overriding the module-level `DATABASE_PATH` that `database.py`
  and `app.py` read, so no production code path changes.
- After the change, `python -m unittest test_rules.py -v` must pass **and**
  leave `ifma.db` untouched. Verify by noting the file's modified time before
  and after the run.
- Delete the warning about this from `README.txt` once it is no longer true.

Do not continue to Part 1 until the tests pass and `ifma.db` is provably
unmodified.

---

## Part 1 — Schema

Two new tables. Both go in `init_db()` in `database.py` using
`CREATE TABLE IF NOT EXISTS`.

```sql
CREATE TABLE IF NOT EXISTS staff (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name            TEXT NOT NULL,
    role                 TEXT NOT NULL DEFAULT 'engineer',
    nationality          TEXT,
    experience_rating    INTEGER,
    achievements         TEXT,
    founded_franchise_id INTEGER,
    prestige_override    TEXT,
    status               TEXT NOT NULL DEFAULT 'active',
    FOREIGN KEY (founded_franchise_id) REFERENCES franchise(id)
);

CREATE TABLE IF NOT EXISTS appointment (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    staff_id       INTEGER NOT NULL,
    franchise_id   INTEGER NOT NULL,
    role           TEXT,
    start_cycle_id INTEGER,
    start_quarter  INTEGER NOT NULL DEFAULT 1,
    end_cycle_id   INTEGER,
    end_quarter    INTEGER,
    FOREIGN KEY (staff_id)       REFERENCES staff(id),
    FOREIGN KEY (franchise_id)   REFERENCES franchise(id),
    FOREIGN KEY (start_cycle_id) REFERENCES cycle(id),
    FOREIGN KEY (end_cycle_id)   REFERENCES cycle(id)
);
```

Field notes:

- **`staff.role`** — `'ceo'`, `'engineer'`, or any custom string the user
  types. Follow the pattern `contract.role` already uses: a dropdown with the
  known values plus a "custom" option that reveals a text input.
- **`experience_rating`** — 1 to 10, nullable. Shown for engineers; hidden for
  CEOs (hidden, not removed — a custom role may want it).
- **`founded_franchise_id`** — optional, for CEOs who founded a team. Displayed
  on the profile as "Founded [team]".
- **`achievements`** — free text, one per line. Not parsed.
- **`prestige_override`** — `NULL` means the tier is computed (Part 2). A
  non-null value is one of the tier keys and wins over the computed one.
- **`status`** — `'active'` or `'retired'`, matching `driver.status`.
- **`appointment.role`** — usually `NULL`, meaning "use `staff.role`". Set it
  when the same person held different posts at different teams.
- **`appointment.end_cycle_id` `NULL` means still in post**, and an open
  appointment covers every future season automatically. That is the point of
  the range model — there is nothing to re-enter each season.

Appointments attach to **`franchise`**, not `team_entry`: staff belong to the
team lineage across seasons, the way drivers belong to one season's entry.

---

## Part 2 — Prestige

Add helpers to `app.py` beside the existing `franchise_prestige` /
`manufacturer_prestige` / `prestige_rank`.

**Score.** For one staff member, over every season their appointments overlap:

```
score = championships_won * 100 + wins * 10 + podiums * 3 + seasons_served * 5
```

Counted from the `team_entry` rows of the appointed franchise whose season
overlaps the appointment window. Reuse `team_entry_stats` rather than writing
new result-counting SQL.

**Overlap test.** A season occupies `(cycle_id, start_quarter)` to
`(end_cycle_id or cycle_id, end_quarter)`. An appointment occupies
`(start_cycle_id, start_quarter)` to `(end_cycle_id, end_quarter)`, with a null
`end_cycle_id` meaning open-ended. Cycles order by `cycle.id`. Compare on the
pair `(cycle order, quarter)`; two ranges overlap when each starts on or before
the other ends. Write this as one small helper and unit-test it — it is the
only fiddly logic in this spec.

**Tiers.** Use these thresholds and names:

| Score | Tier | Suggested colour |
|---|---|---|
| 600+ | Diamond | `#b9f2ff` |
| 300+ | Gold | `#ffd166` |
| 120+ | Silver | `#c0c8d8` |
| 30+ | Bronze | `#cd7f32` |
| below | White | `#eef1f6` |

The thresholds deliberately match `prestige_rank`, so a staff member and a
franchise with the same score sit at the same level. Adjust the colours to fit
the theme if they clash; keep the names.

When `prestige_override` is set, show that tier and mark it as manually set —
a small pin icon or similar — so it is obvious the number is not driving it.

---

## Part 3 — Pages

Model these on the existing driver pages, which do the same job.

| Route | Mirrors | Contents |
|---|---|---|
| `/staff` | `/drivers` | List with filters by role and status, sortable, drag-reorderable like other lists |
| `/staff/add` | `/drivers/add` | Create |
| `/staff/<id>` | `/drivers/<did>` | Profile: appointment timeline, computed prestige, experience, achievements, founded team |
| `/staff/<id>/edit` | `/drivers/<did>/edit` | Edit, including prestige override |
| `/staff/<id>/delete` | `/drivers/<did>/delete` | Use `_safe_delete` |
| `/staff/<id>/appointments/add` | `/teams/<tid>/sponsors/add` | Add a post |
| `/appointments/<id>/edit` | — | Edit a post |
| `/appointments/<id>/end` | `/sponsors/<sid>/terminate` | Set the end cycle + quarter on an open post |
| `/appointments/<id>/delete` | — | Use `_safe_delete` |

Templates: `staff.html`, `staff_profile.html`, `edit_staff.html`,
`edit_appointment.html`. Add "Staff" to the navigation alongside Drivers.

The appointment timeline on the profile should read like the existing
manufacturer supply timeline on `manufacturer_profile.html` — who, where, when.

---

## Part 4 — Integration

**`team_profile.html`** — a "Staff" block showing who is currently in post for
that franchise (open appointments), and below it the historical list. Link each
name to its staff profile.

**`franchise_profile.html`** — a staff timeline across the lineage, next to the
existing development timeline.

**Season creation** — after a new season's team entries exist, show a panel:
for each franchise entering, list who is currently in post, with a link to add
someone or to end an appointment. This is a **confirmation checkpoint, not a
copy step**: open appointments already carry forward on their own, so nothing
is duplicated. The panel exists so the user notices a CEO who should have left.

---

## Out of scope — do not touch

- The team academy. It is a separate, later spec.
- Restructuring `base.html`, splitting `app.py`, or any other refactor.
- Existing tables, except adding the two new ones. No columns on `driver`,
  `contract`, `team_entry` or `franchise`.
- The prestige names used by franchises and manufacturers. They stay as they
  are even though the vocabularies now differ; unifying them is a separate
  decision the user has not made.

---

## Done means

1. `python -m unittest test_rules.py -v` passes and leaves `ifma.db` untouched.
2. New unit tests cover the range-overlap helper and the prestige score,
   including an open-ended appointment and a season spanning two cycles.
3. A staff member can be created, given two appointments at different teams
   with different roles, and both appear on their profile timeline and on each
   team's profile.
4. An existing `ifma.db` from before this change opens without error and gains
   the new tables.
5. `python app.py` starts clean with no console errors.

Report back: what changed, anything in this spec that turned out wrong or
ambiguous, and anything you decided that this spec did not cover.
