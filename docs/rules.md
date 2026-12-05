# Eras, seasons and rules

Open this before touching the rule catalogue, an era's preset, a season's departures, or the tracking switches.

Moved here from `CLAUDE.md` on 2026-11-16, word for word unless a line says otherwise. The reasons are the point: each rule below was written after the thing it forbids had happened.

---

**An era is a preset; a season stores only its departures.** Rules live
in `season_rule` (the catalogue: `rule_key`, `kind`, `options` as "A|B|C",
`is_system`), `era_rule_value` (the preset) and `season_rule_value` (a
season's departures). A season's value for a rule is its own, else its era's,
else not set — `season_rule_value(sid, key)`; the scoring helpers
(`season_scoring`, `penalty_threshold`, `points_scheme`) all read through that,
and not set is off. Every save goes through `save_rule_values`, which never
stores a season value equal to its era's, and `prune_era_copies` drops the
ones an era change makes redundant — that invariant is what the highlight on
the season form means. Spec and points scoring follow the same rule, as
columns: `era.spec_*` / `era.points_scheme`, overridden by the season's own.
**Retired, not dropped:** `season.fl_points`, `season.penalty_points`,
`season.penalty_threshold` (carried into the rule tables once by
`_carry_scoring_into_rules`, never read again) and `season_rule_state`. The
catalogue is seeded once (`rules_seeded`), so a rule deleted in Settings stays
deleted. Deleting a season or an era clears its rule values in the same
transaction, so a refused delete keeps them.
An era also has two **tracking** switches, `track_qualifying` and
`track_poles` - what it records, not what it races by - so they are
era-only columns, not rules, and a season does not override them. Only the
era form reads them; the recording and the stat columns are on the build
order (FEATURES.md §6).

**What makes a super win is the system rule `super_win`** (2026-11-16, the
user's ruling of 2026-11-15). Three options, read by POSITION like a switch,
so Settings can reword them without changing their meaning:
`SUPER_WIN_RULES` maps them to (needs the fastest lap, needs pole). The first
- a win with the fastest lap - is the default and what an unset rule means.
`super_win_rule(season_id)` reads it once per season (cached, dropped by
`invalidate_standings()`), and `is_super_win(rule, position, status,
fastest_lap, start_position)` is the one place that answers "is this a super
win". The season entry, Compare, the hub, the constructor's page and the
licence (`slp_for_result` now takes the answer, not the lap) all ask it. Pole
is `race_result.start_position == 1`; nothing recorded, no pole.

Two traps. **No commas, slashes or bars in a rule's options**: Settings
splits on all three, so "Pole, win and fastest lap" came back from an
untouched save as four options. It is "Pole and win and fastest lap". And a
**system choice keeps its number of options** in Settings, or the meaning of
each position would shift; `edit_season_rule` refuses anything else. A system
rule added to a database after its catalogue was seeded is inserted on the
next start at `SORT_AT[key]` (15, beside the fastest-lap point), not at its
index, which would collide with an older rule's place.


**How many cars a team races in one round is the system rule `cars_per_team`**
(3.0 stage 7, Sam's answer of 2026-12-05). A number; blank means 2, which is
what every season had. Set on an era's preset or as a season's departure.
`engine.cars_per_team(season_id)` reads it. The results screen says it and
refuses a round where a team has more drivers with a result than it allows
(`docs/forza-world-2.md`, stage 7). Seeded at `SORT_AT` 155, after the rules
of the race.
