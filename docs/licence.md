# The Super Licence

Open this before touching licence points (SLP).

Moved here from `CLAUDE.md` on 2026-11-16, word for word unless a line says otherwise. The reasons are the point: each rule below was written after the thing it forbids had happened.

---

**The Super Licence is a ladder that never deducts.** `SLP_CLASSES`
holds the four classes (A, S1, S2, X) with, for each, the points needed
to enter, the race table and the championship table. **The class IS the league level** — `SLP_BY_LEAGUE` maps 1-5 onto X, S2,
S1, A, A, and the requirement descends with the league. There is no
second axis to keep in step. `championship.slp_rules_preset` survives as
an override for a series that genuinely races to another class's rules.
It is needed on one: Formula S sits at league level 3 while racing to S2
rules, which is what the user's own ruleset says ("S2 Class Racing / Pro
League"). Formula X also carries it, set to `X`, which its level gives
anyway; it changes nothing until Formula X moves league.

**A league move asks** (stage 7 of 3.0, 2026-12-05, Sam's answer to the
question stage 1 left open). A drag on `/championships` or the championship's
form that changes the class a championship races to (by its league, or by
its class of its own) saves nothing until one of two answers is chosen:

- **Recount**: every season is priced at the new class, finished ones
  included. `season.slp_class` is cleared on the championship's seasons.
- **Keep**: each finished season keeps the class it was raced under, written
  onto it as `season.slp_class` unless an earlier move kept one already; the
  running season and every later one take the new class (with none running,
  the next season is the first).

`season_slp_class(row)` is the class a season is priced at: its own kept
class, else the championship's as it stands (`slp_class_of`). `recompute_slp`
and the driver's licence rows read it. The question shows, for each answer,
how many drivers' totals change, by running the real recount inside a
savepoint and rolling it back (`licence_move` in `app.py`). After the save the
licences are recounted at once. A move that leaves the class as it was asks
nothing: Formula X and Formula S both carry `slp_rules_preset`, so dragging
either today changes no total. Either way the championship is listed in its
new league only. Before stage 7 a move recounted every finished season at the
next recount (on a copy: clearing Formula X's preset and moving it to league
2 changed 43 of 79 totals).

There is now exactly ONE source of Super Licence points. `process_season_end`
used to award `tier{n}_champion_points` — 100, 80, 60, 40, 20 — and ADD it
to `driver.total_slp`, which was a second ladder on a different scale that
the derived total would wipe on the next recompute. The title pays from the
licence table like everything else, the season end calls `recompute_slp()`
rather than incrementing. Prize money is a *separate* setting, `tier{n}_prize`,
and is untouched; `tier{n}_champion_points` now has no reader at all. It is
left in place rather than deleted, because **champion points are a
manufacturer award, not a driver one** — the user's rule, 2026-09-15 — so
that setting is where what a title pays a manufacturer belongs when that is
built. `league_rules()` derives what a league pays rather than reading a
setting, so the settings page cannot advertise a reward the app does not
give.

Two halves, both derived. `slp_for_result()` is earned result by result
and stored on `race_result.slp_gained`, so a result explains itself;
`slp_for_championship()` is earned once, for where the season finished.
`recompute_slp()` rebuilds `driver.total_slp` from both and is idempotent
by construction, which is the rule the rest of the app already follows
for wins and podiums.

A third term since 2026-11-16: **super wins on record.** Where the roster
counts a driver's super wins (Formula X up to season 19,
`super_wins_on_record`), a win in that span is paid as a plain win in
`slp_gained`, and `recompute_slp()` adds the class's super-win bonus above
a win once per recorded super win (`super_win_bonus`, `_span_bonus`). So a
super win is never paid twice, and none is lost because its race no longer
says who set the fastest lap (`docs/standings.md`, "Recorded figures").

**The app's licence count stands** (the user's ruling, 2026-11-16). The
roster in the drivers' history gives a licence total per driver, worked out
on another ladder; it is stored with the other recorded figures and never
compared, so no page marks it.

Three things about the Formula X table, all deliberate. **Nothing is
deducted** - the ruleset as first written took points off below 17th and
stripped fifteen from a former top-three finisher, which pushed good
drivers out of the category for driving a slow car, since half a
twenty-car grid finishes below tenth by arithmetic. **It pays the top
`ceil(field / 2)`**, so a smaller grid pays fewer people rather than
paying them differently. And **the value is fixed to the finishing
position**, because SLP is a career tally: fifth in season 3 has to be
worth what fifth in season 19 is worth, or comparing two drivers' totals
means nothing. Formula S is deliberately untouched - the same points and
the same fixed top eight.

Anything that walks a career must order it **chronologically**, not by
`season.id`: every Formula S row was created after every Formula X row,
so id order puts a driver's junior seasons after their senior ones.
