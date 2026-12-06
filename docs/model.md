# The data model

Open this before touching anything that stores or links a team, a season entry, a lineage, a year, or a name for one of them.

Moved here from `CLAUDE.md` on 2026-11-16, word for word unless a line says otherwise. The reasons are the point: each rule below was written after the thing it forbids had happened.

---

```
year → championship → era → season → race → race_result
franchise → team_entry → contract → driver
```

The load-bearing idea is **`team_entry`**: a team is not one row, it is *a
franchise's entry in one specific season*, carrying that season's budget,
colours, manufacturer, car model and engine model. A team changing engine
supplier or livery between seasons is therefore a new `team_entry`, never an
edit to history. Preserve this. Do not flatten teams into a single row.

**Mind the vocabulary clash.** In the user's language a *team entry* is not
one season — it is the run of seasons the constructor raced under one name.
There are three levels, and only the outer two have their own table:

```
franchise        the constructor lineage: the whole thing
  team entry     a run of seasons under one name — DERIVED, not stored
    team_entry   one season: budget, livery, manufacturer, car, line-up
```

A team entry is derived by grouping a lineage's season rows on
`COALESCE(team_entry.entry_name, team_entry.team_name)`; see
`franchise_entries()`. The default is right for an ordinary rename, which
*does* start a new entry (Alpine → Renault Sport, Lotus Formula X → House
Lotus). `entry_name` is the manual override for a name that changes while
the entry does not — a title sponsor joining it, as in NEOM CycloneFox
Motorsport or NEOM Audi Sport. It is editable on the season entry form.

**A season entry is one season of a lineage, and has no list of its own.**
The user's rule, 2026-10-05: "Each individual team in each season is part
of a lineage" - the flat Teams list, which drew 321 `team_entry` rows as 321
teams, "should not exist as such anymore". The TABLE is untouched (see
above: do not flatten it). What changed is where a row is found:

- `/teams` is a redirect to Constructors (`list_teams`, kept so an old
  address lands somewhere). Nothing may link to it; `TestTheFlatTeamListIsGone`
  scans every template and page. There is no "Teams" in the Paddock, which is
  Contracts and Loans.
- A season entry is reached two ways only: from its **lineage** (the
  profile's Season entries table, one row per season under a heading per
  championship) or from its **season** (the season page's Constructors
  table). `/franchises` is the one registry of teams, so its search matches
  any name a lineage raced under and its engine suppliers - "Alpine" has to
  find Renault Sport - and each row carries the spans it raced in and its
  entries in a running season.
- Its page (`/teams/<id>`, endpoint still `team_profile` so the links into it
  did not change) says whose season it is: the back link and the line under
  the title name the lineage AND the season, the walker steps to the lineage's
  previous and next season in that championship, and every season of the
  lineage is a chip with this one marked. `/teams` sits under the **World**
  hub in `base.html`, in the hubs table and in both hidden navs' own tuples.
- `lineage_seasons(fid)` is the one row set for all of that - the table, the
  spell chips, the walker - with `pos` from `constructor_ranks()`, so the
  finish agrees with the hub and exists for Formula S. Do not write a second
  query for a lineage's seasons.
- **Anything that spans seasons links to the lineage; anything inside one
  season links to the season entry.** A spell (a run of seasons under one
  name) is not a page: its title is not a link, and each of its seasons is a
  chip (`ui.stint_chips`). Linking a spell to its first season is what left
  most season entries unreachable from their own lineage.
- A new one starts from its lineage: `/teams/new` is the form when it knows
  the lineage ("Enter a season", on the lineage) and asks for it first when it
  only knows the season ("Enter a constructor", on the season page), listing
  the constructors that raced the season before at the top. The form opens on
  what the lineage carried - name, team entry, engine supplier, and any livery
  it really has. **Never a placeholder**: an empty colour box stores NULL, the
  pickers carry no `name`, and `livery()` derives a colour until one is set.
  Refusals re-render the form with what was typed. Registering and editing
  share `_team_form.html`, so the two forms cannot grow apart.
- Delete is on the edit page and says what blocks it (`_entry_blockers`);
  it lands on the lineage. Credit is for a running season on both entrances
  (`_grant_voluntary_loan`): the entry's own Credit panel and the ledger's
  grant form.

**Carrying the grid** (`/<championship>/season<n>/carry`) enters last
season's constructors and line-ups into a season from one form.
`carry_plan(db, season, prev)` is the list, and the save REBUILDS it rather
than trusting the form, so only a constructor that raced the season before
and is not in this one can be entered, and only its own drivers signed. What
"carried" means was read off the history, not decided: a constructor's
**budget and strikes run on** from season to season (every Formula X season
20 budget is its season 19 one; Apollo GP holds one strike from S4 to S11),
as do its team entry and livery, while the **car and engine are named afresh**
and are asked for. A changed name drops the carried `entry_name`, because a
new name starts a new team entry. A contract is carried as the same deal.
A contract that ended in mid-season (a `last_round`) is not carried: the
seat went on with whoever came after. A carried contract covers the whole
new season. A season's own logo is never copied: two rows sharing one file means deleting
one row's logo deletes the other's. It is one transaction - all of it or
none - and a refusal re-renders with what was typed. The single registration
form carries the same budget and strikes, but only from an EARLIER season of
the SAME championship.

The season entry page is the one profile that is still not a widget grid.
When it is converted, do not name its grid `teams`: stale `ifma-wgrid-teams`
and `ifma-order-teams` keys from the deleted list are still in browsers.

Each derived entry carries its own colours and its own share of the record.
The constructor carries the totals, **kept per championship**, because a
lineage's record in one series says nothing about its record in another —
`franchise.stat_total_wins` is the all-series total and is the coarse
number, not the interesting one. The constructor's name autofills from the
most recent name in the highest-tier championship it raced in, and is
overridable: `CycloneFox Motorsport` and `Endstone Automotive` are both
manual, because their most recent names were not the ones that stuck.

`franchise` is the lineage entity (`parent_franchise_id` chains ancestries).
Anything that belongs to a team *across* seasons attaches to `franchise`;
anything that belongs to one season attaches to `team_entry`.

**A rename is not a new franchise.** Ferrari → Formula Ferrari, McLaren →
McLaren FXRT → McLaren XRace, Lotus Formula X → House Lotus: one franchise
each, with the name changing on `team_entry.team_name`. `parent_franchise_id`
is for a *succession* — a buyout, a slot handover, a facilities sale — where
the source document treats the successor as a new team with its own ledger
(RedBull Racing → Aston Martin: "The new team's stats started from zero").
Creating a franchise per season, or per name, is the specific mistake the
2026-09-08 pass existed to undo. Do not reintroduce it.

**A franchise spans championships.** A team that enters both Formula X and
Formula S is one franchise with entries in both.

**Years are the backbone calendar, and nobody manages them.** A year
exists because a season entered it: there is no add, edit or delete
route, and `year.name` is derived from `year_number` rather than typed.
A season form names its year by NUMBER and `ensure_years()` fills any gap
up to it, because a calendar with a hole in it cannot be ordered.

**The calendar is STORED from 1 and SHOWN from 0.** GP-Sprint season 1
ran before Formula X existed, so the first year of the history reads
"Year 0" — but `year.year_number` runs 1..n with no zero and no holes.
Exactly two functions carry the offset, and nothing else may do the sum:
`year_label(stored)` for what a person reads and `year_stored(shown)`
for what goes in the column. `year_name()` derives the display name from
them, and `year_label` is a Jinja global for the two timeline rulers.
Conversion happens only where a number meets a person: the rulers, the
derived name, and `posted_year_id`. `ensure_years`, `year_id_for` and
every query speak stored numbers.

A literal year 0 was tried first, on 2026-09-15, and abandoned the same
day. Two reasons, both of which bit: zero is falsy, so `if not number`,
`if n and n > 0` and `{{ y.year_number or loop.index }}` each read it as
"no year given" — the last is why the ruler printed "1, 1, 2, 3"; and
the row had to be inserted last, so it carried the HIGHEST id and any
code still ordering years by `id` drew the first season of the history at
the far right of the timeline.

Which is also why **years no longer order by `year.id`** anywhere. The
two have run in step by accident, not by construction, ever since the
`cycle` rename left ids starting at 23. Anything asking "which came
first" reads `year_number`, including the `(year, quarter)` pairs
`ranges_overlap` compares — through `year_order(year_id)`, which falls
back to the id where `year_number` is NULL, exactly as ordering behaved
before that column existed.

The table was called `cycle` up to v1.5. The rename runs at the TOP of
`init_db()`, before the CREATE TABLE block rather than inside
`_migrate()` which runs after it — otherwise `CREATE TABLE IF NOT EXISTS
year` makes an empty table first and the rename fails against it while
the real rows sit in `cycle`. That is not hypothetical; the dev server's
reloader did it twice, in both directions. The guard resolves it rather
than refusing: with two calendars present, the EMPTY one is the stray
whichever it is, and only two populated tables need a human.

**A glossary exists because the model has three words for "team".**
`/glossary` is the reference for lineage vs team entry vs season entry,
plus the counting terms (crown, super win, WDC/WCC, SLP). It is reachable
from the book icon in the bar. When a term is ambiguous in the UI, link
there rather than inventing a new synonym.

## A contract's rounds (3.0 stage 7)

A contract is one driver in one seat of one season entry, and since stage 7
it may cover only some rounds: `contract.first_round` and `last_round`, either
empty for an open end. Every contract from before has both empty and covers
its season. Two contracts may share a seat in rounds that do not overlap
(Ada until round 4, Cy from round 5), so the database no longer holds one
driver to a seat: the `UNIQUE (team_entry_id, priority_order)` went in a
one-time rebuild in `_migrate()`, and the rule is the app's, round by round
(`_seat_clash`, `_team_clash` in `app.py`). A contract never loses a round its
driver raced: the release after a round, the contract's form and a
replacement all refuse it. The results screen lists, in each round, the
contracts that cover it (`round_contracts`).

A contract's `role` may be "Substitution": a driver standing in for the
regular one for some rounds, marked by hand or, between two contracts of
the regular driver, by the app, which says so. It keeps its seat
(`priority_order`); only the word shown changes. A season entry may name
its seats #1 and #2 in place of Lead and Second (`team_entry.numbered_seats`,
1; empty for Lead and Second), for a team whose drivers are equal. Like the
livery it belongs to the season, and carrying the grid copies it.

`staff.driver_id` is the driver a CEO or Technical Director is: set only when
confirmed, on `/race-control/identities` or the person's form. The six pairs
Sam confirmed on 2026-12-06 are linked once by the first start
(`CONFIRMED_IDENTITIES` in `database.py`).
