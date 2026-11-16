# The season cycle: calendar, ending, re-opening

Open this before touching how a season is ended, re-opened or deleted, its
calendar, a cancelled round, or the money switch.

Written 2026-11-16 with package 2A and 2B of `specs/plan-2026-11-16.md`.

---

**Reading pages read; one page holds the tools.** `/<championship>/season<n>/manage`
(`season_manage`) is where a season is changed: its calendar, ending it or
re-opening it, deleting it. The user's decision, 2026-11-16. The season's own
page links there and offers none of those itself. Scoring, the staff check,
pictures and "Carry the grid" still sit on the season page; they move in
package 4D. Each tool on Manage is its own form with its own button
(`.form-actions.inline`), because a page of several forms has no one save bar.

**Ending a season is plan, preview, apply, record, undo.**

- `_end_season_core(db, season, money)` is everything an ending does. It
  writes, does not commit, and files nothing in the newsroom.
- `season_end_preview(sid)` runs that core inside a `SAVEPOINT`, reads the
  state before and after (`season_end_state`, `season_end_changes`) and rolls
  the savepoint back. **The preview is not a description of the routine kept
  in step by hand: it is the routine.** It then calls `invalidate_standings()`,
  because everything memoised during the run described a finished season.
- `season_end_page` shows it: what is missing, who takes the titles, and every
  stored value that moves, as it is and as it will be.
- `end_season` (POST) takes a labelled snapshot, runs the core, and writes a
  row in `season_close` whose `record` is a JSON list of every stored value the
  ending changed, as it stood before.
- `reopen_season` (POST) puts those values back, clears the mark, and rebuilds
  the totals. Only the newest row not yet re-opened is used.

Why: until 2026-11-16 no page could end a season, so Formula X season 20 could
be filled and never closed. The address behind the missing button still
worked, with no guard: posted to on a copy it closed season 20 with no rounds
in it, raised three drivers to the value floor, charged their teams, wrote
"Season #20 has been officially completed." into the newsroom and could not be
reversed.

**What is in the undo record, and what is not.** Budgets, driver values, loans
repaid and loans made: money, which cannot be rebuilt. Career totals, title
counts and licence points are NOT in it. They are derived, so re-opening
rebuilds them (`recompute_constructor_stats`, `recompute_slp`). A loan the
ending made that has since been repaid blocks a re-open: its money went
somewhere after that.

**A season the import finished has no record.** All thirty historical seasons
were marked complete by the import, not ended here. Re-opening one only clears
the mark, and the page says so.

**`stop` and `warn`.** `season_end_missing()` lists what a season lacks. No
calendar, or no result at all, is `stop`: the form asks for the word END.
A round still empty, a round with no winner, a place two drivers share, an
entry with no driver are `warn`: shown, and not in the way. A season can be
ended with gaps. It cannot be ended by accident.

**It files nothing in the newsroom.** The ending used to write three lines of
its own, with no masthead, beside 477 headlines the user wrote. Stories are
the user's. Drafts offered after a round ("After the flag") are package 5B.

**Money is parked behind one switch.** `money_on()` reads the `money_on`
setting, off by default (the user's decision, 2026-11-16). Off, an ending
touches no budget, salary, loan, prize or driver value. On, `_end_season_money`
runs the old rules unchanged: sponsor income, earlier loans repaid, salaries,
the 1.5 M value floor paid by the team, an emergency loan for a budget below
zero, then the champion's prize. Penalties and bans are not money and always
count. Licence points are a count and gate nothing. The tests of the money
rules switch it on in their fixture; `process_season_end(sid, money=True)`
forces it for one call.

The debt rule ("a driver with negative value is out next season") is still
only a sentence in the ending's lines: nothing stores that ban. If the rule is
kept when money is fed, it belongs in the same list as the penalty bans.

**A labelled snapshot is never pruned.** `snapshot_database(label=...)` names
the file for what it precedes: `ifma-<stamp>-before-ending-formula-x-season-20.db`.
It does not match `AUTO_SNAPSHOT`, so the clean-up neither counts nor deletes
it. One is taken before every ending and every re-opening.

**The calendar is one form, one row per round, and it stays**
(`save_season_calendar`). A row with a circuit and no round makes the round; a
changed circuit moves it; an emptied box removes a round that has no results.
A round with results is a record: it is neither removed nor cancelled from
here, and the page says which rows it left alone. Rows nobody touched change
nothing, which the untouched-forms test holds. The builder on the season page
took six rounds and disappeared once any existed; rounds 7 to 24 then went in
one form at a time.

**A cancelled round is `race.is_cancelled`.** On the calendar, never run. Its
column stays in the season table, dimmed. It is not a round to score
(`compute_standings` skips it, and the leaderboards divide the rounds that
were run), not a gap on `/health`, not "to fill" on the dashboard, and never
the next round coming up. It used to be recorded by writing "Canceled" in the
weather, which no count could read. `_carry_cancelled_rounds` flagged the one
such round once, at the first start after the column arrived, and leaves the
weather text as written.

**Deleting a season says what is in the way.** `_season_blockers()` names what
it still holds: rounds, results, season entries, stories, pictures. Only an
empty season can be deleted, and its `season_close` rows and rule values go
with it in one transaction.

**The Races list opens on one season.** `/races` with no season redirects to
the running one, else the latest; a select on the page reaches every other.
Unscoped it drew all 560 rounds and 6,698 results (4.4 MB), and it was where
the dashboard and `/health` sent you when a season had no calendar. Those
links now go to that season's Manage page.
