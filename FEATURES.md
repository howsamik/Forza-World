# IFMA — Feature Specification

What IFMA is meant to be, in full. This is the reference: when a spec in
`specs/` and this file disagree, this file describes the intent and the spec
describes one slice of work toward it.

- `CLAUDE.md` — how to work on the code. Read every session.
- `FEATURES.md` — this file. What the app should do. Read when planning work.
- `specs/*.md` — one task each, disposable once implemented.

**Status** is marked per feature: **Built** (working today), **Partial** (some
of it exists), **Missing** (no code yet). The markers were last gone through
feature by feature on 2026-09-08, against the 1.4 schema, and have been
updated as features landed since. The review of 2026-11-15
(`specs/review-2026-11-15.md`) is the latest full measurement of the app, and
`specs/plan-2026-11-16.md` is the order things are being built in now; where
the "Build order" at the end of this file differs, the plan is newer.

---

## 1. Structure

The spine everything else hangs from.

**Years** — the top-level unit of time. Each year divides into quarters Q1–Q4.
Years order by `year.year_number`, never by `year.id`: the two only ever ran
in step by accident (`docs/model.md`). — **Built**

**Championships** — name, its own rulesets, and a league level. — **Built**

Five league levels: **Masterclass**, **Professional**, **Extra**, **4th League**
(minor league), **Experimental**. The level drives two payout systems:
Super Licence points awarded, and manufacturer payouts. — **Built**

A championship must also state whether it supports an academy, and which other
championship serves as its feeder. — **Missing** (see §8)

**Championships page** — a hero wordmark with the world counts, a carousel of
portrait cards (car photo or blueprint dissolving into the glass, logo on a
frosted island, live pip, name, league, flavour text, Enter), and five league
columns of frosted pills. Dragging a pill between columns changes the series'
league level and so its payouts; dragging within a column orders it. — **Built**
3.0 (stage 1): restored at `/championships` without the glass: a card per
championship (its car in its colour, league, running state, description,
reigning champions, Enter), a New championship card, and the five leagues
as a plain ladder with class, licence points and prize.

**Championship hub** (`/championships/<id>`; 3.0: `/championships/<slug>`,
stage 1, with 2.0's champions' row and grouped names, each season's overview
opened from its block, and the eras and rules on the page; the showcar list
is left out, the picture takes its place) — name with the live pill, league,
flavour text and the series' own counts; then a timeline with the eras washed
under the season bars; a constructors table (crowns, super wins, wins, podiums
with the medal breakdown, one-twos, double podiums) with a season-by-season
finishing grid (gold/silver/bronze, crown seasons in deeper gold, out teams
dimmed); the same for every driver who raced there (nationality, number, best
WDC finish, best race finish, fastest laps, DNFs); every circuit raced with
iteration, scores, seasons, length, laps, lap record and most/latest winner;
the current showcar with a saved list tied to eras and seasons; driver and
constructor points records (new signings start at 0); and the rulebook. —
**Built**, rulebook text still to be written. What a super win is follows
each season's Super win rule (below); by default it depends on the
fastest lap. Up to Formula X season 19 a driver's super wins come from the
roster, which counts them to that season; seasons 1 to 18 no longer say who
set the fastest lap, and their fastest-lap points come from the codex's
season totals. Season 19's rounds record every lap and decide its points.

**Hall of fame** (`/hall-of-fame`) — **Built** 3.0 (stage 4), replacing 2.0's
records page of one series (`/<series>/records` forwards to it). The one dark
room of the app, in Day and in Night: the wall of champions (every season's
drivers' and constructors' champion as a plaque on its livery, Crown
Championships marked); twenty-six records as plaques in four groups (all time,
single season, title margins, constructor podiums), drivers and
constructors, each with its holder large, the next four and its full table
(`/hall-of-fame/<record>`); and 2.0's Champions, Most wins and Most
successful constructors tables at full size. The series switch narrows all
of it; a figure your own record gives otherwise keeps its amber mark. Fastest
laps and super wins are records too, each saying how many seasons it is
counted in until every season records its laps.

**The super-win rule** — **Built** 2026-11-16. A season rule with three
settings, set on the era and departed from by a season: a win with the
fastest lap (the default, and the user's own), a win from pole, or a win
from pole with the fastest lap. Pole is starting position 1, which a result
records only where its era tracks qualifying or poles; under the two pole
settings a season with no starting positions has no super wins. Every count
reads it: the season entry, Compare, the hub, the constructor's page and the
licence, which pays more for a super win.

**Eras** — presets. An era belongs to one championship and sets what its
seasons play by: the car spec (engine configuration, forced induction, power,
weight, gearbox, drive, tyre type, disc size), the points scoring, and a value
for every rule. It has no dates of its own — it runs from its first season to
its last. — **Built** 2026-09-18. The Eras page draws every championship as a
row across the years with its eras laid along it; each opens its editor. A
new championship starts with one era, "Era 1".

**Era tracking** — what an era *records*, as against what it races by: two
switches, **Qualifying** and **Pole positions**, on the era only (a season
does not override them). — **Partial** 2026-10-04: the switches are stored
(`era.track_qualifying`, `era.track_poles`) and edited in the era form's
Tracking section. The recording is built (2026-11-16): a result stores its
starting position (`race_result.start_position`), typed on the results
screen, and a pole is start position 1. The stat columns (poles, front
rows, places gained) are not built; plan package 5E.

**Seasons** — belong to an era. Each carries:

- season number — **Built**
- start and end position: year plus quarter, and optionally a later end year — **Built**
- **spec, scoring and rules from its era** — **Built** 2026-09-18. A
  season plays by its era's preset except where it says otherwise, and stores
  only those departures. On its edit page every inherited value shows plainly
  (spec and scoring faintly in their boxes) and every departure is
  highlighted, with ↺ to put it back; set a rule back to the era's and it
  stops being a departure. Filled-in points scoring overrides the era's.
- a **free note** — anything the rules do not cover, kept as written. The 18
  freeform rule sheets were moved into the rules on 2026-09-18 (the originals
  are in `specs/rule-sheets-2026-09-18.md`).
- race calendar — round number, circuit, and the top three drivers and teams
  per race — **Built**
- its own page, at `/<championship>/season<n>` — **Built**. The calendar
  and the results as one grand table: a column per round headed by the
  circuit's GP tag and its weather and time-of-day icons, a row per
  driver in standings order, the totals on the right. Beside it the
  constructors' table, the progressive leaderboards (quarters, thirds or
  a half, by round count) with movement and points gained, and the
  awards. The ground is the era's colour with the season's pictures
  cycling over it.
  - The grand table and the constructors' table open with every row on
    screen; a scrollbar appears only when the panel is dragged smaller
    — **Built** 2026-09-17. Round columns are one fixed 62px, which
    holds the widest word of every GP tag in use; a two-word tag wraps
    rather than widening its column. A 24-round season fits a 1920px
    screen with no sideways scroll; 30 rounds, or a laptop screen, still
    scroll sideways. Driver cells are painted in the team's colour.
  - The progressive leaderboards are **hidden for now** (still in Show
    or hide), pending the race result slider.
  - **Race result slider** — **Built** 3.0 (stage 3), as the title fight's
    handle: drag it to any run round and both tables show as they stood
    after it, with how far each place moved.
  - 3.0 (stage 3): the season moved to `/championships/<slug>/season/<n>`,
    with 1.6's grid of entered teams (now cards with arrivals and
    departures since the season before), its awards and stewards, 2.0's
    results, constructors, car and rules, calendar and news. A round has
    its own page with the tables after it.
- **per-season scoring** — the points scheme, the fastest-lap point and
  penalty points are properties of the season, not of the app — **Built**
- **penalty threshold** — the penalty points that earn a ban from the
  next season of the championship — **Built**. The offences themselves
  are a catalogue in Settings, each worth a fixed number of points;
  entering a result picks one and the points follow. The ban is
  reported on both seasons and counted on `/health`, never enforced by
  refusing a contract.

**Ending a season** — **Built** 2026-11-16. From "Manage season"
(`/<championship>/season<n>/manage`), which holds the tools that change a
season: its calendar, ending it or re-opening it, deleting it. Ending first
shows what is missing and every stored value it will change; it then takes a
labelled snapshot, marks the season finished, rebuilds career totals, title
counts and licence points, and keeps a record so that "Re-open season" puts
back exactly what it changed. It files nothing in the newsroom. A season with
no calendar or no result is refused unless the word END is typed. Money
effects run only when the money switch in Settings is on (it is off: the
money layer is parked). Until this, no page could end a season at all.

**The calendar** — **Built** 2026-11-16. One form on Manage season, one row
per round, and it stays: add, move, remove a round that has no results, or
mark one cancelled. A cancelled round keeps its column and is left out of
every count of rounds still to fill.

**Races** — season, circuit, round number in the calendar, lap count, weather,
time of day, and results. — **Built**

**Results** — per driver per race: finishing position, status (classified,
DNF, DNS, DSQ, DNQ), fastest lap, the penalty from the catalogue and the
points it carries,
Super Licence points gained. Entered at
`/<championship>/season<n>/results` on a pre-built grid where every
contracted driver already has a row, with the rounds as a rail across
the top and the round's own conditions edited beside them. — **Built**

---

## 2. Drivers

A cumulative database — a driver persists across championships, teams and
seasons, accumulating history. — **Built**

Each driver carries:

- full stats: races, wins, podiums, DNFs — **Built**
- where and when they raced, and for whom — derived from contracts and
  results, shown on the profile — **Built**
- nationality, with a country flag — **Built**
- racing number, with a clash warning when two drivers in one season share
  one, and an optional per-contract override — **Built**
- sign fee (driver value) — **Built**
- Super Licence points, derived from results — **Built**. A ladder that
  never deducts: race points per result plus a championship award for
  where the season finished, paying the top half of a Formula X grid.
  `recompute_slp()` rebuilds every licence from the results themselves.
- status: active, benched, retired — **Built**

The drivers list keeps its place — **Built** 2026-09-17:

- **The sort is remembered** across visits, in the session. A nationality
  filter and a search are deliberately not: a list that quietly hides most
  of the grid the next time it opens reads as drivers having gone missing.
- **Clicking a nationality** shows only its drivers. Every nationality stays
  listed while one is chosen, the chosen one is lit, and clicking it again —
  or the chip beside the search — shows everyone. The tiles count what is
  shown. The panel fits its chips, so none is scrolled out of reach. The
  same filter, not a copy of it, runs on staff, constructors and
  manufacturers (2026-09-17).
- **Editing a driver comes back to the row.** Save returns to the list
  exactly as it was left — sort, filter, search — with the row put back in
  the same place on screen, in the page and inside the table's panel, and
  lit for two seconds. It works through the profile as well, and holds when
  the edit re-sorts the list around the row. Back from a profile does the
  same without the shine.

---

## 3. Teams

**Franchises are lineages.** A franchise can descend from another, so a team's
ancestry is traceable. — **Built**. The profile prints the succession chain
(`franchise_chain`), so a page shows *Velocity Racing → Vanwall Racing* rather
than one hop. A rename is not a lineage step: a team that changes its name
stays one franchise, and the names it has used are derived from the per-season
`team_entry.team_name` by `franchise_name_history`. Only a buyout, a slot
handover or a facilities sale sets `parent_franchise_id`.

**One franchise per real entity, across championships.** A team that enters
both Formula X and Formula S is one franchise with entries in both, not two
rows sharing a name. — **Built** (agreed 2026-09-08).

**Written team history** — long-form prose on the franchise, shown on the
profile and editable on the franchise form. — **Built**.

A lineage's presence in one season is a **season entry**, which carries that
season's own budget, colours, manufacturer and logo. A team changing engine
supplier or livery between seasons creates a new season entry rather than
editing history. (A **team entry** is the run of seasons under one name,
derived, with no page of its own.)

**A season entry is part of its lineage, not a thing with a list of its
own.** — **Built** 2026-10-05. There is no Teams list: `/teams` forwards to
Constructors, which is the one registry and finds a lineage by any name it
raced under or by its engines. A season entry is reached from its lineage
(the profile's Season entries table: every season, under a heading per
championship, with what it was entered as, its engines and car, where it
finished, wins, podiums, drivers, budget and livery) or from its season. Its
own page names both parents, walks to the lineage's previous and next season
in that championship, and shows every season of the lineage as a chip. A new
one is registered from the lineage ("Enter a season") or from a season page
("Enter a constructor", which lists the constructors that raced the season
before first), on a form that opens on the name, team entry, engine supplier
and real livery the lineage carried and never stores a colour nobody chose.
Any season can be entered, finished ones included. Delete is on the edit
page and says what is in the way. Still open: the page itself is not a
widget grid yet.

**Penalty points that last a year** — an era's own switch, in its Rules.
— **Built** 2026-10-05. Off, a season counts its own penalty points and
everybody starts the next on nothing, as always. On, a point counts for a
year from the round it was earned in: one earned in season 19's round 7 still
counts through season 20's round 7 and is gone before round 8, and one earned
in round 24 of a season followed by a 20-round season expires after that
final round. It never outlives the season after its own. The ban threshold is
met by what STANDS against a driver at a round, last season's unexpired
points included, so a driver can reach it sooner. Reaching it wipes the
driver's points as in F1, but only when that season ends: the driver finishes
the season with them standing, and carries none into the next. The season
page prints what stands now (the P column, the Penalties panel with last
season's as dashed chips) and a ban says how it was reached. Only where
penalty points are counted; the season being tallied decides whether it
inherits; a season that did not count them hands nothing on. A season cannot
override it.

**A ban is a season long for each threshold reached.** — **Built**
2026-10-05. Reach the threshold and the driver finishes the season but misses
the next one of that championship; reach it again before the season ends and
it is two. Nothing is wiped mid-season, so the second threshold is at twice
the first: with a threshold of 5, ten points standing is two seasons out. A
ban is earned at a round where the driver is given points, never by points
carried in alone. The Bans panel says how long, which seasons are missed, and
on a later season which season of the ban is being served; the ban list,
`/health` and Carry the grid all follow the longer ban. Reported, not
enforced, as before. The same in every era, whether or not its points last a
year.

**Carry the grid** — enter last season's constructors and line-ups into a
new season from one form. — **Built** 2026-10-05. A season page offers it
while any constructor from the season before is still not in it, and so does
"Enter a constructor". One row per constructor, in the order they finished,
its line-up beside it, everything ticked: untick who is not coming back,
change what changed, save once. What runs on is carried — the team entry,
the livery, the strikes, the closing budget, and each driver's seat, role,
number, salary and contract length. What is new each season is asked for —
the car and the engine. A season's own logo, sponsors and loans are not
carried. A driver starts unticked, with the reason said, if retired, banned
from the season by last season's penalties, or already signed for someone
in it (the one case that cannot be ticked). It is all or nothing: a row that
cannot be saved carries nothing and keeps what was typed. Registering one
constructor carries the same budget and strikes, from the season before in
the same series only.

Each team carries:

- full stats: crown titles (both championships in one season), SuperWins (a win
  with the fastest lap), wins, podiums with a P1/P2/P3 breakdown, 1-2 finishes,
  double podiums — **Built**
- where and when they raced, and their results — **Built**
- distinct colours: one primary plus one or two accents — **Built** (no entry
  has colours set yet; the templates fall back to the violet default)
- manufacturer — **Built**
- **car model** and **engine model**, per season — **Built**
- **final WCC position**, per season — **Built**. `compute_standings` can
  derive a position, but only under today's points scheme; the recorded number
  is the fact.
- logo image — **Built**
- budget — **Built**
- **country** — **Built**. Held on the franchise, not the season entry, so it
  carries across the lineage. Uses the same flag picker the driver form does.
- who they employ: CEO, Engineers, Drivers — drivers **Built** via contracts,
  staff **Built** (see §7)

**Full team driver allocation timeline** — who drove for the team, when, in
which seat. — **Partial**: the profile shows lineup and a franchise-lineage
timeline; the driver-allocation timeline itself needs confirming against what
is actually wanted.

---

## 4. Manufacturers

Usually the engine makers, sometimes the majority constructor. The distinction
matters: an Aston Martin Racing team running a Mercedes engine has **Mercedes**
as its manufacturer and **Aston Martin** as its constructor — the team itself.

Each manufacturer carries name, base fee, status, prestige, full stats, and a
list of the teams it supplies with a timeline of who and when. — **Built**

**Country of origin** — **Built** 2026-09-17, set on the add and edit forms,
shown as a flag beside the name and on the profile, and the manufacturers
list filters by it like every other list with a country. Nothing in the
imported data carried one, so every manufacturer starts without a country.

**Champion points are awarded to manufacturers only** — the rule, stated
2026-09-15; the build is for another time. The figures already exist and are
safe: the codex's *Champion Points* column was imported into
`manufacturer.stat_total_points`, and `recompute_constructor_stats()` rewrites
only wins and podiums, so nothing overwrites them — Ferrari 1132, McLaren 890,
down to a long tail of zeroes. Two things are wrong today. The manufacturers
column and the profile tile both label it **"Points"**, which reads as race
points scored; and `manufacturer_prestige()` already feeds it in at ×0.1, so
champion points quietly move the tier badge under a name that does not say so.
The now-orphaned `tier{n}_champion_points` settings (100/80/60/40/20) are the
natural home for what a title pays. — **Not built**

For now they mean one thing only: a manufacturer's overall standing, the
ranking of the marques. **Name: Marque Points (MP)** — proposed 2026-09-16,
pending confirmation.

*Crown Points was proposed first and withdrawn.* A **Crown** already exists
and is shipped: `stats["crowns"]`, both titles taken in one season, and a
`Crowns` column on the constructors leaderboard. A Crown is one season's
double; this tally is a career. Two meanings, one word, adjacent columns -
so the name was dropped rather than explained.

The name follows the rule SLP already sets: it says what the thing IS, and
the colour is a separate layer. A Super Licence is not called "Diamond
Points", so a marque's tally is not named after purple either. The two
currencies are opposites and coloured as such - a licence is a driver's
*permission to climb*, bright and forward, **diamond light blue `#a9dcf0`*;
Marque Points are a manufacturer's *record of what it already won*, deep and
backward, **muted dark purple `#6d4d89`**.

Three notes for whoever builds it:

- **Never shorten the label back to "Points".** That is the existing
  mislabel, and it is the whole reason the figure reads as race points
  scored. The column and the tile say "Marque Points" or nothing.
- `--accent` is already `#8b5cf6`, a bright violet driving the
  championships, system and newsroom tones. A purple that is not clearly
  darker and greyer will read as "the accent" and carry no meaning.
- `#6d4d89` is a FILL, not a text colour on this canvas. The number needs a
  lighter tint - about `#b99bd6` - on a soft purple chip. Mind that a
  `--marque` variable will sit beside the unrelated `.marquee` rail class.

---

## 5. Circuits

Name, length, circuit type, pitlane type, complexity, difficulty, prestige
rating as five half-stars, and a track layout image. — **Built**

Lap record: the time and the driver who set it. — **Built**
**When** the record was set — **Built**, as year plus quarter. Left null where
unknown, and shown as "date unknown" rather than guessed.

---

## 6. Contracts

Bind a driver to a team entry:

- seat priority — driver number 1 or number 2 within the team — **Built**
- duration in years — **Built**
- which team — **Built**
- role: lead, second, reserve, test, or a custom role. Reserve greys out seat
  priority. — **Built**

**The Driver market** (`/race-control/market/<series>/<n>`) — **Built** 3.0
(stage 6), replacing the contracts list of 642 rows. One season at a time:
every team a card in its livery with its lead, second and reserve seats;
sign, move (a taken seat swaps) and release in place; the free agents
beside, with where each last raced; arrivals and departures against the
season before; every seat as one table for bulk work; Loans as a tab.
A driver who has raced for a team that season is not released from it or
moved off it, since the results screen lists a team's drivers by contract.

**Contracts and corrections** (`PLAN.md` 4.13) — **Built** 3.0 (stage 7): a
contract's first and last round, shown on the market, the contract form, the
Grid and the driver page, with a release after a round and a signing from
one; a "cars per team" rule, 2 when not set, that the results screen keeps;
replacing a driver entered by mistake, for a season or chosen rounds, posts
included (their possessives kept right), with preview and undo, giving the
right driver's own number or their fallback number (`/race-control/replace/<entry>`); a CEO or
Technical Director linked to the driver they are, confirmed pair by pair
(`/race-control/identities`; the six of today linked at the first start, on Sam's word), with "Posts held" on the driver page; a league
move that asks whether to recount past seasons or keep their class; the
Newsdesk one year at a time, with All years beside. Sam's asks on the stage: a driver standing in
for some rounds marked "Substitution" in place of Lead or Second (by hand, or
by the app, which says so and can be told otherwise), and a
season entry that names its seats #1 and #2 for a team whose drivers are
equal.

---

## 7. Staff — CEOs and Technical Directors

*2026-11-19, the user:* the main technical role is shown as **Technical
Director**; "engineer" is someone else's job. It is still stored as
`engineer`.

**Built.** Implemented 2026-09-02 from `specs/staff.md`, which can now be
retired. "Head of Engineering" is another name for Engineer, not a separate
role.

One `staff` table with a **role** column — `ceo`, `engineer`, or a custom
string, following the pattern contracts already use for driver roles.

Each staff member carries:

- full name, nationality, status (active / retired) — the staff list
  filters by nationality, together with its role and status filters
- **experience rating** 1–10 — used for engineers
- **achievements** — free text
- **prestige**: diamond, gold, silver, bronze, white — computed from results
  earned while employed, with a manual override
- **founded franchise** — optional, for CEOs who founded a team

**Employment is an appointment**: one staff member, one franchise, a start and
an optional end, both expressed as year plus quarter. No end means still in
post, and an open appointment covers every future season without re-entry.
Appointments attach to the **franchise**, not to a single season's team entry,
because staff belong to the team lineage across seasons.

Prestige score is `WCC × 100 + WDC × 60 + wins × 10 + podiums × 3 + seasons × 5`
over the seasons an appointment overlaps. A constructors' title is the team's
own achievement; a drivers' title belongs to the driver, so it counts for less.
Tier thresholds match the ones franchises and manufacturers use, so equal
scores mean equal standing.

An appointment requires a start (year plus quarter) and may not end before it
starts. An empty end is still legal and still means "in post".

**Two vocabularies, on purpose.** Staff tiers default to
Diamond/Gold/Silver/Bronze/White; franchises and manufacturers to
Legendary/Elite/Established/Rising/Newcomer. Same five thresholds, different
names, because the two measure different things. Both sets are renameable in
Settings — the names are labels over the thresholds, not the thresholds
themselves. Overrides are stored by tier slot, so a rename keeps them attached.

---

## 8. Team academy

**Missing.** The largest single feature and the most rule-heavy. Nothing is
built; the rules below are the design.

**Record per academy driver:** driver, when signed, whether graduated, and
whether they still hold a contract with the academy team.

**Sign-fee benefit**

- A team with a driver in its academy pays **no sign fee** for that driver, for
  up to **2 seasons** from the driver joining the sport the team competes in.
- If the driver had already raced for another team while still holding academy
  ties to this team, the benefit shrinks to **one year at −75%** of the sign
  fee.

**Running cost**

- The academy team pays **€2M per year** for each academy driver signed, until
  that driver starts racing for the team.
- If the driver races for a **rival** team instead, the rival pays **€1M per
  year** to the academy contract holder. The holder still pays its €2M, so the
  cost is effectively halved.

**Expiry**

- **3 years** outside the contract-holding team, or
- **4 years** racing for the team.

**Extension** — only by the team, and only where the driver has not yet had the
chance to race for them and the team believes in the driver.

**Termination** — by either driver or team, when relations sour. The driver
loses any sign priority for that team; the team loses a driver it trained.

**Championship fields** — a championship states whether it supports an academy,
and which other championship serves as its feeder.

**Open questions before this can be built**

1. "Up to 2 seasons of him joining the sport" — counted from the driver's debut
   season, or from the signing?
2. What counts as "had the chance to race for the team"? A vacant seat they
   were passed over for, or something the user judges case by case?
3. Does the €2M stop on expiry, or on the driver joining any team?
4. Are the €2M / €1M figures fixed, or should they be settings like the points
   scheme is?

---

## 9. Money

**Loans** — **Built**

Recorded: which team, the amount, the interest rate, whether it is repaid, the
loan **type**, and **when** it was taken as year plus quarter. Type is stored
rather than inferred from the rate; existing rows were backfilled from it.

- **Voluntary credit** — 10% interest.
- **Emergency bailout** — 20% interest, taken automatically when a team cannot
  cover its obligations.
- Terminating a loan repays it instantly: the full amount plus interest comes
  straight out of the team's budget.

**Sponsorships** — **Built**

Four tiers: **Title**, **Main**, **Driver**, **Minor**. Each deal records an
amount per season, a duration, a condition, and an optional linked driver.
Income is paid at season end. Deals can be terminated or deleted.

**Driver value (sign fee) calculation** — **Partial**

Recalculated at season end. **Missing:** recalculation per race result — and
the per-race formula has not been written down, so this is a design question
before it is a build task.

**Team prize money** — paid per league level at season end, configurable in
settings. — **Built**

---

## 10. Newsroom

Stories about the sport, in categories, filtered and ranked.

**Built:** categories with colours, shown as selectable buttons; user-created
custom categories (name plus colour, manual stories only); separation by year;
championship tag and a worldwide view; optional season tag; an archive in
publishing order that can be dragged into a custom order; a main feed showing
hot stories ranked by prestige and topic; filtering in the feed; editing any
story.

**The Newsroom** (`/newsroom`) — **Built** 3.0 (stage 5), replacing 1.6's
`/news` and 2.0's stories by paper (`/<series>/news` forwards to it). One feed
of every post, newest year first; the papers down the side as accounts that
narrow it; every paper's latest issue as a cover in its own style; the names
mentioned most in the year shown; filters by paper, series, year and name;
a page for each paper (`/newsroom/<paper>`) with its cover, figures, issues
and posts. Every driver and constructor a post names is a link, matched when
the page is read. The same post sits under "In the news" on a driver, a
constructor and a season. 1.6's hot picks, the dragged order and the
category tabs are left out of the reading pages (`PLAN.md` 4.10); the
categories and the order are still stored and edited in Race control.
3.0 (stage 6): a post also links the CEOs, Technical Directors and
manufacturers it names; a name a manufacturer shares with a team links the
team.

**The Newsdesk** (`/race-control/newsdesk`) — **Built** 3.0 (stage 6),
replacing 2.0's stories and papers lists: write a post (paper, text, year,
championship, season, kind); the papers with their line, colour, latest
lead and cover picture; every post, narrowed to a paper; a pin that makes a
post its paper's lead headline of that year on the covers.

**Categories:** WCC win, WDC win, record, transfer, new entry (driver, track,
team), leave sport (driver, track, team), engine change, rule or regulation
change, info, tech, season end, driver ban, loans, scandal.

**Automatic generation** — **Missing, on purpose for now.** Until 2026-11-16
the ending of a season wrote three lines of its own into the newsroom, with no
masthead, beside the headlines the user wrote. It files nothing now: the app
will offer DRAFTS after a round is saved ("After the flag", plan package 5B)
and never publish by itself. The triggers such drafts would cover:

- a driver changes teams
- a team changes something (engine, colours, name, ownership)
- a season **starts**
- a record is set, and where
- a new driver, team or track enters; any of them leaves
- a rule or regulation change
- a driver ban
- a scandal
- a loan taken or repaid

Season end, WDC and WCC winners are already automatic.

---

## 11. Timeline

A horizontal, left-to-right timeline split by years, each year divided into
Q1–Q4. Every season of every championship is drawn as a bar spanning its start
and end quarter; overlapping seasons stack in layers, earliest at the bottom.
Clicking a bar opens that season. Horizontally scrollable, fading at both ends.
— **Built**. 3.0 (stage 3): rebuilt flat, with no fade: two zooms, Overview
(a bar per championship split by era) and Seasons (every season a block, both
champions under it); a click opens the season's overview; the current year
ringed; each championship's era key.

---

## 11b. Working with the data

**Bulk entry** (`/bulk`) — grids that edit one attribute family across every
row at once: team liveries (set per team entry, written to all its seasons),
circuit specs, and lap counts a season at a time. Blank inputs are left alone,
so a column can be filled over several sittings. — **Built**

**Comparison** (`/compare`) — up to four drivers or four constructors side by
side on one set of definitions, with the strongest value in each row marked, a
per-championship split, and a season-by-season position strip. — **Partial**
since 2.0, which compared two. 3.0 (stage 8, `/hall-of-fame/compare`): two
drivers or two constructors, the stronger figure in each row marked, the
series switch narrowing it to one championship and All setting the careers
side by side across every one, every season both finished with its
championship and final places. 1.6's `/compare` forwards there with its
first two picks. Since 2026-12-06 it also counts super wins, fastest laps,
best finish and retirements, as the Paddock does. Four at a time and the
position strip are not back.

**Data health** (`/health`) — gaps, contradictions and loose ends on one page,
each with the link that fixes it. Contradictions should read zero. — **Built**.
Since 2026-11-16 it also sees places shared in a round (a dead heat aside),
rounds with results and no winner, stored title counts against the
standings, stories dated before their season and overlapping posts.

**Records against results** (`/health/records`) — every place where the
user's codex, drivers' history or teams' history disagrees with what the app
counts, with both figures and a link. The app's figure is the one shown,
with an amber "!" beside it that explains on hover. — **Built** 2026-11-16.

**Export** (`/export`) — a consistent database snapshot taken through SQLite's
backup API, and a CSV bundle with a README explaining how the ids join.
Restoring is a manual file swap; there is no import. — **Built**

**Search** — on drivers, contracts, news, circuits, staff, constructors and
manufacturers. Constructors are found by any name they raced under and by
their engine suppliers as well as by their own name, since that list is the
only list of teams. — **Built**

**Glossary** (`/glossary`) — the three levels of "team" and the counting
terms. — **Built**. 3.0 (stage 8): in 3.0's words (Manufacturer, the
Constructors list), with the words 3.0 brought: CEO, Technical Director, the
seats (Lead and Second, #1 and #2), Cars per team, Substitution; and 1.6's
League, Driver contract and Penalty points back.

---

## 12. Settings

3.0 (stage 6): one column of cards with a jump list beside it, under Race
control (`/race-control/settings`). Every Workshop page moved under
`/race-control`, with an Overview (running seasons and their next round,
seasons with no calendar, the open data checks, four shortcuts) and The
record (every list); the season desk gained the staff check. — **Built**

Team prize money per league level. — **Built**. Points scoring is no longer
a setting: it belongs to eras and seasons.

**Season rules** — the catalogue every era and season chooses from, edited
here and only here: each rule's name, the description behind its ?, and its
options. Two options make a switch (the first is "on"), more make buttons or
a slider, none makes a number. A + adds a rule; a bin removes one and every
era's and season's setting for it. Fastest-lap points, penalty points and
the ban threshold score seasons, so they can be renamed but not removed. —
**Built** 2026-09-18.

**Edit pages** — every one is laid out in sections: a heading and one line of
what it covers on the left, its fields in deliberate columns on the right,
and a save bar that follows a long form down. The add panels on the lists
use the same columns. — **Built** 2026-09-18.

Customisable dashboards: every view is an 8-column widget grid where widgets
can be dragged, resized and removed, remembered per view. Optional top
navigation. — **Built** in 1.6; 3.0 leaves the layout editor out (`PLAN.md`
4.1) and composes Home once: world figures, the championship cards, the slim
timeline, coming up, running seasons, figure tiles, the newsstand.

---

## Build order

Audited 2026-09-11, at v1.5. Every number below was measured, not
remembered; re-measure before trusting them, because the point of
`/health` is that they move.

### 1. Correctness risk — do these before adding anything

**Test coverage moved, and one number in this audit was wrong.** The
`unittest.main()` block sat mid-file with five classes defined after
it, so 132 tests existed and only 104 ever ran; “132 tests pass” was
reported on that basis. The runner moved to the end of the file on
2026-09-12 and all 132 passed. Twelve more landed on 2026-09-13
covering the gallery write routes and the year calendar — 144 now.

**Every save form is now tested from the outside** — 2026-11-16. The suite
was 511 cases then, and is 601 at 1.6. `python check.py` runs them with the linter and a compile of
every template, and three of them look at the whole app rather than one
feature: every page answers on a small world, every page answers on an empty
world, and every edit form posted back untouched leaves the database exactly
as it was. That last one covers Settings, the four `/bulk/*` savers, the
results grid and every `/…/edit` form, and it found seven screens that wrote
what nobody chose. Still with no test of their own: `process_season_end`
beyond the money rules (it is rebuilt in the plan's package 2A), and most
delete routes.

~~**Nine race numbers are shared inside one season**~~ — resolved
2026-09-11. Ridzon took 13, Kayes 91, Ymo 71, Senna 24; Afarina kept 27.
Each driver carries one number across every contract, so both
`driver.preferred_number` and every `contract.race_number` moved
together, and each new number was checked against every season that
driver races before writing. `/health` reports zero.

~~**249 of 252 icon-only controls on a list page have no accessible
name.**~~ — fixed 2026-09-11. Every `<a>` or `<button>` whose whole
content is one icon now carries a `title` and an `aria-label` taken from
the icon it draws. 35 controls across 19 templates; the rendered pages
check clean (252 of 252 on drivers, 1,287 of 1,287 on teams). Keep it
that way: a new icon-only control needs a name written at the same time,
because nothing enforces it.

### 2. Data the app cannot invent

Bulk entry exists for the first three; the rest need a form or a script.

- **lap counts** — 560 of 560 blank (`/bulk/laps`)
- **circuit complexity and prestige** — 46 of 46 blank each (`/bulk/circuits`)
- **circuit length** — 9 of 46 blank
- **team liveries** — 319 of 321 blank (`/bulk/liveries`). Until these
  land, every team colour in the app is a hue derived from the name.
- **contract salaries** — all 642 read 0, so every wage bill, and every
  budget that spends one, is fiction. Deferred on purpose 2026-09-11 and
  now tracked on `/health`; there is no bulk grid for it yet, and adding
  one is the obvious next entry-tooling job.
- **fastest laps** — 535 rounds were filled with INVENTED laps on
  2026-09-15. `import_recorded.py` takes them out (2026-11-16) and puts in
  the codex's fastest-lap points per driver per season instead, which is
  how the user's records hold them: no round says who set the lap. Formula
  X seasons 2 to 18 are known that way; season 19 records every round's lap
  (real ones, kept); Formula X season 1 and Formula S have none, and the
  rounds of a running season are entered as they are raced.
- **penalties** — none recorded, and the offence catalogue is empty
  until the first one is written in Settings
- ~~**staff nationality** — 38 of 79 unset~~ — all 79 have been set since
  before 2026-09-18 (`docs/data.md`)
- **written histories** — 21 of 42 lineages have none
- **logos** — no championship and no team entry has one; the drawn
  wordmark is the fallback everywhere
- **pictures** — 0 attached. The `gallery_image` table and the upload
  panels on the championship hub and the season page landed
  2026-09-13; until something is attached the timeline falls back to
  drawing each series' car blueprint
- **season specs** — 14 of 31 seasons have no hp/kg/engine
- **Formula S final WCC positions** — 0 of 113 entries, so that series'
  constructor order is entirely reconstructed from points
- **seven Formula S teams** named in the source with no season to sit in
  (Raikönnen Corse, Volkermann, SoleStar, Porsche RennSport Design,
  Silvæ Racing, Tenkai Zero Racing, Sträthorn) — presumably season 12
- **Formula X season 20** is running with no calendar at all

### 3. Product gaps still open from the customer review

- **Budget scope is unlabelled** (review #6, #15). A completed season
  reads €0 and nobody can tell whether that is the starting, ending or
  remaining balance. Probably needs a second column, not just a label —
  decide the meaning first.
- ~~**Timeline has no navigation aids**~~ (#11) — done 2026-09-13. The
  page opens on the latest year, the compact/exploded lens is the
  zoom and holds the year under the middle of the frame across the
  change, the era legend filters every lane at once, arrow keys and
  Home/End walk the track, and the latest year is washed as a “now”
  column. Still missing: a minimap for a 40-year exploded track.
- **Carousel has no position indicator** (#18) — on a narrow screen one
  card is visible with no sense of how many there are.
- **Sliders are not keyboard-operable** (#19). Low value for a local
  single-user app; the icon-name fix above is worth far more.
- ~~**The newsroom still renders every story twice**~~ (#25) — gone with
  1.6's page: 3.0's Newsroom (stage 5) is one feed.
- **No import path.** Export is one-way: the CSV bundle is for
  longevity, and restoring means swapping `ifma.db` by hand. That is a
  defensible choice, but it should be a decision rather than an
  oversight.

### 4. Engineering debt

- *Done 2026-11-16 (plan 4A):* the stylesheet and the script left
  `base.html` for `static/ifma.css` and `static/ifma.js`. Before that,
  `templates/base.html` was 4,507 lines and held every rule and all the
  script; `app.py` is 7,305 lines and 104 routes. Both were already
  noted as deliberately deferred and both grew again in v1.5 — the
  season page added most of this round, and deleting `/results` gave
  back about 250 lines. Splitting the stylesheet into a served static
  file is the cheaper half and would not disturb the exe, since
  `uploads/` and `fonts/` already prove the pattern.
- `.claude/settings.local.json` still holds eight paths from the old
  folder names. Machine-local and gitignored, so the only cost is extra
  permission prompts.
- The `v1.5` branch is merged into `main` and can be deleted.
- The dead `.tl-*` quarter-grid and `.ctl-*` dashboard-strip rules are
  still in `static/ifma.css`; the `.tlx` component replaced both. Read the
  removal warning in CLAUDE.md first — cutting between comment banners
  took 600 lines of unrelated rules with it once.
- The timeline page leans on hover to drive its wallpaper. Focus does
  the same thing, but there is no touch equivalent beyond tapping.

### 5. Earlier order, still standing

4. **Newsroom triggers** — the missing automatic stories.
5. **Academy** — last: most rules, and it depends on contracts,
   franchises and money being stable.

**Driver value per race** is still not in the order because the formula
does not exist yet.

### 6. Later — agreed, not scheduled

- **Race result slider** (season page) — marked for later on 2026-09-17.
  A horizontal slider over the grand table: results to the right of the
  pointer are hidden and reappear as it moves right, so dragging it
  replays the drivers' championship race by race. Meant to replace the
  progressive leaderboards, which are hidden until it exists. Two
  questions are open and must be answered before it is designed:
  1. Does it sit above the grand table as a slider, or drive the table's
     own view directly?
  2. Do the standings order and the points totals move with it, or only
     which cells are shown?
- **Qualifying and pole position tracking** — the era switches landed
  2026-10-04; the recording on 2026-11-16 (the starting position on each
  result, typed on the results screen, decided as plan question 24, so
  points 1 to 3 below are settled); the stat columns are still to do. The
  user's rule for display: **if any era of a championship has the switch
  on, even once, that championship's stat tables show the stat** — the
  hub's drivers and constructors tables, and the profiles' per-championship
  tables. Across every season of that championship, per the same-structure
  rule: a season whose era did not track it shows the column dimmed with a
  dash, not a missing column. Decided (plan question 24, 2026-11-16):
  1. Entered on the results screen, as one more line of car numbers.
  2. Stored as one column on a result, `race_result.start_position`.
  3. A pole is start position 1; in an era that tracks poles only, the
     screen asks for the pole sitter alone.
  4. Shown: poles, front rows, places gained (plan package 5E, not built).
