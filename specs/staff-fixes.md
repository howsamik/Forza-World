# Spec — Appointment date validation, and WDC weighted below WCC

Two changes. Read `CLAUDE.md` first.

---

## 1. A WDC counts less than a WCC

`staff_prestige` weights both titles at 100. Change to **WCC 100, WDC 60**.

Record the reason in a comment: the constructors' title is the team's
achievement, the drivers' title belongs to the driver, and staff contributed
to it less directly.

Update the tests that assert the score, and the formula where `FEATURES.md`
documents it.

---

## 2. Appointment dates are required and must be ordered

An appointment must not save unless all of these hold:

- `start_cycle_id` is set. **Remove the "— unknown —" option** from the Start
  cycle dropdown on both the add and edit forms.
- `start_quarter` is 1–4.
- If an end is given, `end_quarter` is 1–4 **and** the end position is not
  earlier than the start. Compare on `(cycle order, quarter)`, the same way
  `ranges_overlap` does.

**An empty end stays legal and still means "in post".** That is the mechanic
which makes an open appointment cover every future season with nothing to
re-enter. Only a missing *start* is rejected.

Reject server-side in both the add and edit routes. `flash` a message naming
which field is wrong, and re-render the form with what the user typed rather
than discarding it.

**Existing rows:** `_migrate` must not delete or rewrite anything. If any
appointment already has a null start, leave it — the edit form will require a
value the next time that row is saved.

**Leave `ranges_overlap` as it is.** Its handling of a null start becomes
unreachable through the UI, but it is correct for data that already exists and
removing it would break passing tests for no gain.

---

## Out of scope

- The `team_entry_stats` Crown bug. Known, queued, still not to be touched.
- Everything else in `FEATURES.md`'s build order.
- Anything outside the project folder.

---

## Done means

1. Tests pass and `ifma.db` is untouched by the run.
2. New tests: an appointment with no start is rejected; one ending before it
   starts is rejected; one with an empty end still saves and still scores.
3. A staff member with a WCC only scores 100; with a WDC only, 60.
4. `FEATURES.md` prestige formula updated.

Report back: what changed, anything this spec got wrong or left ambiguous, and
anything you decided that it did not cover.
