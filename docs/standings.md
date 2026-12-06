# Standings, results and totals

Open this before touching how places, points, titles or career totals are computed, cached or shown, or the results screen.

Moved here from `CLAUDE.md` on 2026-11-16, word for word unless a line says otherwise. The reasons are the point: each rule below was written after the thing it forbids had happened.

---

**Places level on points go by countback, and never by name.** The user's
rule, recorded 2026-11-15. `rank_by_countback(rows)` is the one place that
orders a table: points first; level on points, most wins, then most second
places, then most thirds, and so on down the field. `compute_standings` uses
it for drivers and for teams, and the season page's progressive leaderboards
use it too, so the last of them IS the standings.

Until 2026-11-16 the order was points, wins, podiums, then the driver's name.
Fifteen final places in the history rested on the alphabet. Countback is also
not "wins, then podiums": a second place outranks two thirds. When it went in
it moved nine pairs of neighbours (seven that the name had decided, two that
the podium count had) and six licence totals by two to four points; no title
and no podium place changed. `backups/tables/` holds the before and after.

**Drivers level on everything share the place.** Both carry the same `rank`,
`level` is true on each, and the next rank skips: 1, 2, 2, 4. They are listed
by name, which decides the order on the page and nothing else. So **a place
is `row["rank"]`, never a position in the list**: `enumerate()` over standings
to get a place is the bug. Licence points, titles, the hub and the season
board all read `rank`. Constructors keep a single order, because
`constructor_ranks()` assigns unique slots around the recorded positions;
countback decides between level teams before the name does.

**The final-place licence bonus is for a finished season.** A final place does
not exist until then. `recompute_slp()` and `driver_slp_rows()` both skip a
season that is still running; with one cut to three rounds and left open, its
leader already held the champion's 32 points.

**A driver's team in a table is the one they last raced for.** The results are
read in round order and the latest entry wins. It was whichever row the
database returned first.

**The championship hub computes standings once and everything reads
from that.** `championship_hub()` in `app.py` calls `compute_standings()`
for every season of the series a single time and keeps the driver and
team ranks, points and champions in `st[season_id]`; the constructors
grid, the drivers grid, the crowns, the points records and the timeline
all derive from that one pass, so a position can never disagree between
two tables on the same page. A *Crown Championship* (the user's
histories shorten it to a capitalised Crown) is both titles in one season
(the WDC winner's most-started entry also topped the team standings),
shown as the deeper gold cell; a *super win* is decided by the season's
Super win rule (see `docs/rules.md`) - by default a win with the fastest
lap.

**Recorded figures: one source for each figure** (the user's rulings,
2026-11-16; `engine.py`, section "Recorded figures"). The table
`recorded_figure` holds what the user's own documents say, beside what the
app rebuilds from results. Two of its figures ARE the app's figure, because
nothing finer exists:

- *Fastest-lap points as season totals.* The codex gives them per driver per
  Formula X season (`fl_codex_totals`); the laps the app once held for
  seasons 1 to 18 were invented and came out. **One source per season:**
  where every raced round records its lap (`fl_known_by_round`, which
  also counts a running season as known; season 19)
  the rounds decide, as the app's own record, and the codex is checked
  against them (a contradiction where a driver's figures differ); where
  they do not all, the totals decide. `fl_points_on_record(season_id)`
  returns the totals only where they decide. A season they decide has ONE
  source of fastest-lap points, its totals:
  `compute_standings`, `season_board`, the hub and Compare all skip the
  per-round point there, and a lap ticked on one of its rounds scores
  nothing until every round has one. The totals cannot be split by round,
  so only the full distance carries them: `compute_standings(upto=...)`
  short of the end leaves them out, and of the season page's progressive
  leaderboards only the last has them, so the last is still the standings.
  A driver's go to the team they last raced for, as their points do.
- *Career super wins.* The roster gives each driver's Formula X super wins up
  to season 19, as its heading says, though season 19's rounds record their
  laps (`career_record`, `in_record_span`). Inside that span a
  driver's super wins are NOT counted race by race (`super_wins_on_record`):
  the recorded count replaces them in the hub and Compare, and
  `recompute_slp` pays the class's super-win bonus above a win once per
  recorded super win. A constructor has no such record, so the hub still
  counts a team's.
- *Not known is not nought.* A finished season whose rounds do not ALL
  record a fastest lap, under a super-win rule that needs the lap, has super
  wins nobody can count (`super_wins_known`): `team_entry_stats` gives None
  and the season entry shows "—" with the reason; the hub, Compare and the
  lineage page add a grey "?" (`ui.not_counted`) to a total that leaves such
  seasons out. One lap typed into such a season does not make it known:
  that would turn "not known" into a count that reads as complete. A
  pole-and-win season is counted as ever.

Everything else on record is checked, never used: `contradictions()` lists
each place a record and the results disagree (a team's wins, podiums or
points; a driver's career wins, podiums, retirements or fastest laps; a
recorded constructors' place held on no more points than the place
below it; more fastest-lap points on record than a season had rounds; the
codex against a season whose rounds all record their lap). **The app's
figure is the one shown** (the user's ruling), except a typed constructors'
place, which `constructor_ranks` lets stand: each contradiction's text ends
by saying which figure the page shows. `record_flag(subject, id, *figures)`
gives the hover text, the `ui.disputed` macro draws the amber "!" beside the
figure, and `/health/records` lists them all with both numbers. A page that
prints one of these figures asks `ui.disputed` for it. Not compared: the
codex's season points totals (not stored), and the roster's licence totals
(stored): **the user ruled on 2026-11-16 that the app's licence count
stands.** The roster's was worked out on another ladder and differed for 41
of its 48 drivers, nearly all lower; marking them all said nothing.

When it went in, the app's standings came to equal the codex's season totals
in 26 of 30 seasons (10 before); no title changed hands. The four left are
results, not laps: Formula S seasons 9 and 10 have half points in the codex,
Formula X season 1 (Natalie Cruz) and season 5 (Samuel Derrxe) are a point
or two apart. `backups/tables/` holds the before and after. **Since 3D the
codex is no longer the target in every season:** the user placed the drivers
in fourteen shared places on 2026-11-16, where the codex had given both the
same points, so `verify_codex.py` reports 15 of 30 seasons with a driver
total that differs (7 before). That is the ruling, not a regression.

**One function answers "who finished where" — `constructor_ranks()`.**
Four places merged a recorded `wcc_position` with the reconstruction,
each in its own way, and `team_entry_titles` did not merge at all —
which is how a team profile came to print a crown beside a recorded
second place while the hub printed the record correctly. The hub,
`season_titles`, `team_entry_titles` and `season_detail` all read the
one helper now. Anything new that needs a finishing order reads it too.

The merge **renumbers**, it does not layer. Writing one position by hand
is an ordinary action — the team form offers a plain number field — and
layering a record over a reconstruction left a season with a recorded 2
and no recorded 1 with nobody at position 1 at all, so it lost its
constructors' champion on every page at once. And it is an *assignment*,
not a sort: sorting on "recorded position, else computed rank" reads
plausibly and is wrong, because recording the points leader as SECOND
leaves nobody claiming first and the renumber promotes them straight
back. Recorded entries take the slots they name; the rest fill the gaps
in points order. `/health` counts seasons with a partial record.

**Where `team_entry.wcc_position` is recorded it is the truth, for every
purpose.** The documents carry a final WCC position for most Formula X
seasons; `compute_standings` only reconstructs one, and the two can
disagree — season 3 puts McLaren top on reconstructed points but second
in the record. The recorded order is merged into `trank` before anything
reads it, so the printed position, the title count and the crown all come
from one source. Feeding the grid from the record while deciding crowns
from the reconstruction is exactly the bug that put a crown next to a
second place. The season page follows the same rule for its full-season
constructor standings, so the two pages cannot print different placings
for one season; the quarter-distance panels stay reconstructions, since
no record exists for a part-run season. Formula S has no recorded
positions anywhere and falls back to the computed rank.

**Both hub tables are ordered as a grid in motion, not a hall of fame.**
Whoever is racing now comes first, in the order they finished the last
*completed* season (a new entry with no place there sorts to the end of
that block); everyone else follows in the order they left — most recent
departure first, and within one season by where they finished it. A
constructor is "on the grid" if it has an entry in the latest season; a
driver, if they hold a contract in it. Off-grid rows sit below a line
(3.0; dimmed in 1.6). The league columns on `/championships` post every column to
`/championships/tiers` after a drop, which writes `tier` and
`sort_order` together. Showcars over time live in `champ_showcar`
(era- or season-tied, most specific match wins, the championship's own
showcar is the fallback).

**Cached statistics are recomputed, never incremented.** This now
covers constructors as well as drivers: `recompute_constructor_stats()`
rebuilds `franchise` and `manufacturer` wins and podiums from
`race_result`, and `stat_championships` from the merged order. It runs
at season end for whoever raced, and is callable over everything as a
repair pass. Wins and podiums mean *classified* wins and podiums
everywhere, cached totals included — that filter used to be on the
display helpers only.
`process_season_end` used to add a season's tallies to
`driver.stat_wins` and friends. Increments drift: ending a season twice
counts twice, an edited or deleted result is never subtracted, and an
import that writes totals directly gets added to rather than replaced.
Sixty-six of eighty-three drivers disagreed with their own race results
this way — one profile header read 0 wins beside a career timeline
showing 3. The season-end now recomputes each affected driver's totals
from `race_result` outright, which is idempotent. `total_slp` was the
exception and accumulated by hand, because `slp_gained` was 0 on every
historical row; it is derived now, and `recompute_slp()` rebuilds both
halves of it from the results - see the Super Licence below. If a figure
can be derived from results, derive it or recompute it; do not maintain
a running total by hand.

**`season_board()` computes the season page in one pass.** The grand
table, the constructors' table, the progressive leaderboards and the
awards are four views of the same results. Computing them apart is how
two tables on one page come to print different placings — the bug
`constructor_ranks()` exists to end — so they come out of one function
and the template only formats them. The full-distance order is the one
`compute_standings` already gave every other page, and the constructor
order is `constructor_ranks()`.

`season_splits(total)` decides how a season divides, first rule wins:
under six rounds the full season only; six to fifteen a half then full;
sixteen and up, quarters if it divides by four, thirds if by three, and
otherwise an estimated half. Twenty-four rounds are quarters, not
thirds, because quarters are listed first. `compute_standings` takes
`upto`, an exact round count, for exactly this — `fraction` could only
ever say "the first ceil(n x f) rounds".

**An empty cell in the grand table IS a DNS.** Twelve drivers take the
start of a round and every one of them gets a row; anything that goes
wrong after the start is a DNF. So the absence of a row is not missing
data, it is the record of a driver who did not start, and the cell
prints a dash. (This paragraph said the opposite until 2026-09-14 — the
twelve-rows-per-race shape was read as "only the scorers are kept". It
is not; twelve is the field that started.) `read_status()` is the
vocabulary: classified, DNF, DNS, DSQ, DNQ, and "no entry" for anything
it does not recognise. Disqualified prints DSQ, which is what the rows
store and what the word means.

**The results screen, as rebuilt on 2026-11-16** (`season_results`,
`save_season_results`, `season_results.html`). What it holds to:

- **A row is a contract**, and a result is found by driver AND season entry.
  It used to be found by driver alone: a driver with two seats in a season
  showed one result on both rows, and saving the round untouched moved a win
  to the other team. One result a round for a driver; a second is refused by
  name. Signing a second seat is allowed and said.
- **Licence points are not a field.** The app works them out, and they are not
  in the "was this row touched" test. As a field that arrived filled in, an
  emptied row was left as a ghost: classified, no position, still a start.
- **Every total is rebuilt after every save** (`recompute_totals()`, a quarter
  of a second on the full history): career figures, wins, podiums, titles,
  licences. They were rebuilt only at season end, which no page could reach.
  The bulk fastest-lap page does the same. `/health` has "Rebuild totals" for
  totals that went stale another way.
- **Quick entry**: car numbers in finishing order, the retirements, the
  fastest lap, and where the era asks, the starting grid or the pole. It only
  fills the grid; none of its boxes has a `name`, so the grid is still the one
  thing posted. A finishing order replaces the round: every row is emptied
  first. A token must fit exactly one driver or nothing is filled.
- **What looks wrong is said, not refused** (`round_problems()`): a place two
  drivers share, nobody first, a gap. The page marks it while it is typed and
  the save says it again. Nothing typed is thrown away.
- **A dead heat is confirmed, per round** (`race.dead_heat`). Ticked, a shared
  place is meant and stops being reported. Formula X season 7 round 14 is the
  one the history has. A version for other people must refuse a shared place
  instead; that is not built.
- **A fastest lap can be taken off**: the "none" radio posts 0.
- **Leaving with typed work asks first** (`data-guard`, and every `.fcard`
  form; `window.ifmaDirty()` for a script that fills fields). "Done" is "Save
  and close".
- **Weather and time are written only when another is chosen.** The boxes
  open on how the stored text reads, so posting them back used to rewrite
  "L. Rain" and file a time of day found inside "Clear - Dawn".
- **The starting position** is `race_result.start_position`, asked for only
  when the season's era tracks qualifying (a box per row) or poles only (one
  radio; that driver started first). A start alone is not a result: a driver
  with no finish and no status has no row to keep it on. An era that tracks
  neither posts nothing and what is stored is kept.
- Penalty fields are out of the Tab order until the row has a penalty; Up,
  Down and Enter walk the Finish column; the foot with Save follows the reader.

**Results are entered against the season.** `/results` listed every
result in the database with a grid for one race bolted on the side, and
is deleted along with `/results/add`, `/results/<id>/edit` and
`/results/<id>/delete`. The grid is at
`/<championship>/season<n>/results`: the rounds are a rail across the
top, the round's own conditions — circuit, laps, weather, time of day —
are edited beside its results because they are what the season table's
column heading is made of, and saving offers the next round. Clearing
every field on a row deletes that result, which is what the old grid
already did.

**Derived figures are cached per request, and the cache is invalidated
by hand.** `compute_standings` memoises full-distance standings in `g`,
because every staff member's prestige walks their seasons and each walk
used to recompute the same season from scratch — the staff list took
4.3 seconds. `staff_prestige` and `season_titles` memoise too. Anything
that writes `race_result` must call `invalidate_standings()`; a cache
that outlives the data it summarises is worse than no cache. Interval
standings (a quarter, a half) are deliberately not cached.
