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
