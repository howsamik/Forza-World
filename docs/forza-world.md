# Forza World

The design document of the app: the idea, the rules of the look, how the
pages are built, and every ruling made while building them. Open it before
touching a page: `fw_views.py`, `fw_work.py`, `fw_data.py`,
`templates/fw_*.html`, `static/fw/`. (Until stage 8 of 3.0 it was
`docs/forza-world-2.md`.)

## 3.0 in short (2026-12-04 to 2026-12-06)

Sam judged 2.0 a downgrade from 1.6 and agreed `PLAN.md` on 2026-12-04:
**the world first.** No page locks you inside one series; a **series switch**
(All, Formula X, Formula S, and every later series) narrows a list, the
timeline, the hall of fame, the newsroom and Compare, and stays set as you
move around (a cookie, `fw_series`). Seven doors: Home, Championships,
Paddock, Timeline, Hall of fame, Newsroom, and Race control, where the
record is entered. Each championship has its colour (Formula X red,
Formula S green, Endurance blue). Every address starts with its door, and
the addresses of 1.6 and 2.0 forward to the new ones.

It was built from 2.0's code in nine stages, one pull request each, every
one judged by Sam before the next began:

| Stage | Built | Section below |
|---|---|---|
| 0 | Port 8082, the championship colours, upright headings, the two car pictures | Car pictures |
| 1 | The frame, Home, Championships with the leagues, a championship | The front |
| 2 | The Paddock: six lists in two views, the five pages behind them | The Paddock |
| 3 | A season with the title fight to drag and the Grid, a round, the Timeline | Seasons and time |
| 4 | The Hall of fame | The Hall of fame |
| 5 | The Newsroom, and the post on the pages it names | The Newsroom |
| 6 | Race control: the Overview, the Driver market, the Newsdesk, Settings | Race control |
| 7 | A contract's rounds, cars per team, replacing a driver, posts held, the league question | Contracts and corrections |
| 8 | The finish: Compare in the frame, what was left of 2.0 removed, the documents, every check on the real data | The finish |

What follows from here to "How it is built" is 2.0's, as it was written,
with each rule 3.0 changed corrected in place and marked "3.0".

Started 2026-11-30 by Claude in chat, on the user's word. He had judged the
charcoal-and-sand look built across most of 1.6 and dropped it whole: "it suits
Loft, not a racing database". Then: "How would you create an app for this racing
database if you had to start from scratch? And do so." On 2026-12-01, after the
preview: "go ahead and build the full version", as an app of its own beside 1.6,
every form rebuilt by hand.

## What he asked for (2026-11-30, his words in short)

- No more data is asked of him. The work is the app.
- The 1.6 app "is not easy to navigate", and he cannot "see each racing series as a whole".
- Nothing of Loft's look: not its sand accent. Charcoal as a ground is fine. No purple.
- The typeface Archivo is good (he saw it in a specimen and said so).
- Dark mode. Very well organised, rather minimal, clearly defined. Every table
  reads nicely. Modern controls; One UI and Airbnb as the reference for structure.

## The idea

*3.0 replaced this idea with the world first (above): the switch narrows, it
does not lock. The grid stays, as a list's Career view and a championship's
tables.*

**You are always inside one racing series, and every season of it is one click away.**
The black bar holds the two series; the row under it holds that series' parts
and a strip of its season numbers. A page about a driver or a team opens inside
the series you came from and shows that series first.

**A series is seen whole on one grid**: every constructor (or driver) down the
side, every season across, each cell the place they finished in the colours they
wore. It is his old spreadsheet's coloured cells, drawn from the record. The
same grid is the Constructors list and the Drivers list, where a change of
colour along a driver's row is a change of team.

## Direction

- **Product**: the record of two racing series, read by the one person who ran them.
- **Character**: loud, fast, exact.
- **World**: the painted car and the timing screen. Black, white, and team colours.
- **Moments**: the series grid, and a season's results table. Everything else is quiet.
- **Signature**: the number plate, a slanted block in the team's colour with the car's number.

## Rules

1. **The chrome has no colour.** Black bar, white or charcoal surfaces, grey lines.
   All colour on a page is data: a livery, a medal, a result.
2. **One colour says where you are**: the series' own. 3.0 (Sam, 2026-12-04):
   Formula X red, Formula S green, Endurance blue (`fw_data.NAMED_COLOURS`);
   any later series the first free of amber, teal, orange, pink and lime
   (`LATER_COLOURS`). A colour stored as `championship.accent_color` wins.
   In 2.0 it went by order: red for the first series, blue for the second. It appears on the series' tab in the bar, the underline of the open
   part, and the open season's number. Nowhere else.
3. **A livery is shown at full strength**, never as a tint: a cell of a grid, a
   name plate, a number plate, a chip beside a name. The ink on it (black or
   white) is worked out per colour by `fw_data.ink_on` (WCAG luminance).
4. **Gold, silver, bronze mean first, second, third** and nothing else. 3.0
   (Sam, 2026-12-05): results use no red or green, which are championship
   colours now. A points finish is plain ink on a light grey cell, a finish
   without points a grey number, a retirement a grey "Ret", a
   disqualification black (`--pts`, `--fin`, `--ret`, `--dsq` in `fw.css`).
   2.0 had green for points and red for a retirement.
5. **The slant belongs to two things**: number plates (and the small series
   badge), and the tab of the series you are in. Everything else is round:
   cards 18 px, cells 5 to 7 px, controls are pills.
6. **Italic is for the wordmark and the plates** (3.0; in 2.0 page titles and
   figures were italic too). In a grid or a list, a team that no longer races
   or a driver or person who has retired is grey and upright: a grey plate keeping its
   livery's edge, a grey name (Sam, 2026-12-04; the old spreadsheet's italic
   is gone). `TestTheLookOf3` holds the list.
7. **One family, Archivo, used by width**: wide and upright for headings (3.0),
   normal for reading, narrow for the vertical circuit names. Digits are tabular.
8. **Labels are sentence case, in the body face.** No small capitals above headings.
9. **Every colour and size below `:root` is a token** in `static/fw/fw.css`.
   Liveries reach the page as inline custom properties (`--c`, `--i`, `--s`,
   `--a`), which is the one waiver: they are data.
10. **Motion only answers the hand**: 120 ms, and the browser's own page
    transition. None when the system asks for less.
11. **Two themes, day and night**, one token block each. With nothing chosen the
    page follows the computer; the choice is a cookie, `fw_theme`.
12. **Never**: sand or beige, glass, purple, a gradient as paint, a number that
    counts up, a card inside a card.

## How it is built

- **Three apps, three folders.** `IFMA v1.6` is frozen as it was on 2026-11-30 and
  still opens (port 8080). `IFMA v2.0` is frozen too (port 8081). 3.0 is built
  in this repository and opens on port 8082 (3.0). Each has its own `ifma.db`
  beside `app.py`: what is changed in one does not reach the others.
- `fw_views.py` is a Flask blueprint (a bundle of routes the app plugs in) at the
  root: the reading pages. `fw_work.py` adds Race control's own pages to it
  (the Overview, The record, the Driver market, Seasons).
- `fw_data.py` gathers what a page shows. It never imports `app.py`; `app.py`
  hands it its own module (`bind_core`) for the few helpers it borrows. Every
  place, point and title comes from `engine.py`, so no page has a second opinion.
  Its lookups are built once per request and kept on `g`; `fw_views` clears them
  when a request starts.
- **`app.py` keeps the handlers**: what a form saves, and what a Race control
  page is given to show. Their addresses start `/race-control` (3.0, stage 6;
  in 2.0 they were the 1.6 ones, `/drivers/7/edit`, which still forward and
  still save), and the 1.6 reading addresses forward to the pages that
  replaced them, so a save that ends on `url_for('driver_profile')` lands on
  the new page.
- The fonts are in `static/fw/` (four `woff2` files, SIL Open Font Licence, the
  licence beside them), so they travel inside an exe.

## Car pictures (3.0, stage 0)

- **Where they are**: `static/art/cars/<key>.webp`, 1200 by 400, one for each
  car type 1.6 offered, under 1.6's keys (`fw_data.CAR_TYPES`). Formula X's is
  `f1`, a blue car; Formula S's is `f2`, a red one. Both are Astra's, sent by
  Sam on 2026-12-04. The other nine are to make (`PLAN.md` section 7).
- **Which one a championship shows** (`fw_data.car_picture`): a picture uploaded
  on its form, else the picture of its car type (`championship.showcar`), else
  none. Nothing is assumed: an empty slot (`m.car`) says there is no picture yet.
- **The page repaints it** (`fw.js`, "car pictures"). The picture keeps the
  colour it was made in; the browser finds its paint (the commonest strong hue)
  and moves it to the series' colour in OKLab: the hue turns, and lightness and
  strength move to the series' own, each pixel as far as it is coloured. White,
  grey and black stay. Turning the hue alone (as `PLAN.md` put it) left Formula X
  a dark maroon, because the blue paint is darker than the series' red; moving
  the lightness too gives the red of the badge (tried 2026-12-04). The picture
  is hidden until it is repainted (the `js` mark on the page), so it is never
  seen in another series' colour. Both repaint in about a third of a second.

## The front (3.0, stage 1)

`PLAN.md` sections 3, 4.1, 4.2 and 4.3, built on 2026-12-04.

- **The bar** holds the mark, six reading doors (Home, Championships,
  Paddock, Timeline, Hall of fame, Newsroom), search, Day and Night, and the
  button into Race control. `fw_views.DOORS` lists the doors and `DOOR_OF`
  says which door a page belongs to. The 2.0 series tabs in the bar are gone:
  a championship is reached through the Championships door, whose second row
  lists every championship and, on one, its seasons.
- **The series switch** sits in the second row of Paddock, Timeline, Hall of
  fame and Newsroom. `?series=<slug>` (or `all`) picks; the choice is kept in
  the `fw_series` cookie, so the doors of the next page open on it. A slug that
  is not a championship is ignored. The Newsroom door opens `/newsroom` on
  it (stage 5).
- **"Workshop" is called Race control** on every page (PLAN.md section 3). Its
  addresses stay as they were until stage 6, except one: its list of
  championships moved from `/championships` to `/workshop/championships`, so
  the reading page can take `/championships`.
- **Every planned part carries `data-part`** (`wordmark`, `cards`, `timeline`
  and so on), and `TestTheFront` names them, so a part that goes missing fails.
- **Pieces built once** (`fw_m.html`): `champcard` (a championship as a card),
  `reigning` (the reigning champions), `running`, `figures`, `strip` (the slim
  timeline; a championship's own with a block per season), `erakey`, and `nil`,
  the dot of an empty cell.
- **Era colours** (`fw_data.ERA_COLOURS`): 1.6's eight, without its purple, in
  the order of the eras. They mean an era and nothing else.
- **The slim timeline** (`fw_data.timeline_strip`): years across. On Home every
  championship is one bar split by era; on a championship, every season is a
  block, placed by its quarters, and seasons that share a stretch of time
  share its width. A click on a block opens that season's overview beneath
  (`fw_data.season_overviews`): champions, top three, rounds run, up to three
  headline posts, the way into the season. Without the script it is a link.
- **The leagues** on Championships are 1.6's ladder: drag a championship to
  another league or within one, and every column is posted to
  `/championships/tiers` (`set_championship_tiers`), which writes `tier` and
  `sort_order` together and ignores what it does not know. The league sets the
  licence class, as the championship form always did, and nothing is recounted
  at the move. The next recount (`recompute_slp`, after any saved result, a
  season's end, a re-open) prices every finished season of a championship whose
  class comes from its league at the new class. Formula X and Formula S carry a
  class of their own (`slp_rules_preset`), so a move changes nothing for them.
  Sam, 2026-12-04: keep it as 1.6 had it, marked as possibly needing a rethink
  (`PLAN.md` section 11).
- **A championship's tables** (`fw_data.championship_view`) are 1.6's hub
  tables in 2.0's grid: figures first, then every season across in livery.
  Default order "The grid": who is on the grid now, as they finished the last
  finished season; below a line, the rest, the latest to leave first. A
  constructor's other names are grouped beneath it and open in place.
- **Champions and leaders** (`data-part="leaders"`), beneath the records: 2.0's
  Champions table (season, drivers' champion, "Won by", constructors'
  champion), the newest eight seasons with the rest folded beneath, and its two
  leaders tables, Most wins and Most successful constructors, the top five
  each (`fw_data.leaders`). Smaller here; full size in the Hall of fame
  (stage 4).

### Sam's answers on stage 1 (2026-12-04)

- 1.6's extra figures stay on a championship's tables (Crowns, Super wins,
  Best finish), beside the ones the plan lists.
- 2.0's Champions table, with the margin each title was won by, and its two
  leaders tables stay in both places: full size in the Hall of fame, smaller
  on a championship page.
- A retired driver or a team no longer racing is grey and upright, not
  italic (rule 6).
- A league move keeps 1.6's licence behaviour (The leagues, above), marked
  as possibly needing a rethink.

### Rulings made while building stage 1

- 2.0's ribbon of champions on Home moved to the championship page, where
  the plan puts it. Home shows the reigning champions on each card.
- The newsstand's covers were drawn plainly, in each paper's colour, until the
  Newsroom (stage 5) drew its own; Home now shows those.

## The Paddock (3.0, stage 2)

`PLAN.md` sections 4.6 and 4.7, built on 2026-12-04.

- **One list design for six lists** (`fw_paddock.html`, `fw_data.paddock_list`):
  the head with its tiles, the nationalities as flags with counts, a find box,
  and the rows in two views. *Figures* is a table sorted by a click on a
  column (`?sort=wins`, a second click `?sort=-wins`); numbers open with the
  most, words from A, an empty value always last. *Career* is every season
  across in the team's colours, the final place in the cell, a dot where there
  is nothing. The default order is the first season, a successor straight
  under the constructor it took over.
- **The figures are the ones the championship pages count**
  (`championship_view`, `engines_view`, the staff record), summed across
  championships, so a list and a championship cannot disagree.
- **The series switch narrows every list** to the rows that took part in one
  championship. With All, the career view runs by year (`career_columns`), a
  year with two championships splits its cell, and a line on top of each cell
  says which. A tile (`?only=`) or a flag (`?nat=`) narrows further, and the
  list says so in its heading; the switch drops both, since they may not hold
  in another championship.
- **CEOs and Technical Directors are two lists** (`staff_part`): a page
  stands under its own, and the other address forwards to it.
- **A page behind a list is the same in every championship**
  (`/paddock/drivers/<id>`): the addresses of 2.0 and 1.6 forward to it
  (`url_defaults` drops a series from a link to one). Each page carries an
  Edit pill to its Race control form; a driver and a constructor carry Compare.
- **The thin strip** (`fw_data.thin_strip`, `fw_m.thin`) is the timeline at its
  third size: one career on the world's years, every year from the first. A
  driver's and a manufacturer's lanes are its championships; a person's are
  the posts and the seasons they covered; a constructor has two, its names
  and its staff.
- **In the news**: every post that names the thing in full, as a whole word,
  in any case, newest year first; a constructor under any name it raced
  under. Ten show, the rest behind one click. Since stage 5 a driver's and a
  constructor's come from `posts_naming`, which matches the longest name
  first (The Newsroom, below); a person's and a manufacturer's from
  `in_the_news`.
- **A manufacturer has a badge** (`manufacturer.logo_image`, through
  `_migrate()`, PLAN.md section 10), uploaded on its form like a
  constructor's. Without one, a badge is drawn from the name, in black and
  white: a manufacturer has no colours of its own (a constructor's drawn badge
  wears its livery). The import's "Unspecified" maker is a placeholder, not a
  manufacturer: it has no place in the list, and its page says so.
- **Money columns** (a driver's value, a manufacturer's supply fee) show only
  while the money rules are on.
- **`TestThePaddock` names every planned part** (`data-part`) of each list and
  page, also on a page with nothing recorded.
- **The page walk opens a list's settings one at a time** (`checks/pages.py`,
  `mixed`): an order, a flag, a tile or a view, never a mix of two. Every mix
  on the real data was more pages than the walk's limit, and
  `check.py --real --all` never ended; it now opens all 6,968 in about three
  minutes.

### Rulings made while building stage 2

Each can be reversed; the pull request asks Sam about them.

- 1.6's extra figures stay where 1.6 showed them: prestige, podiums and
  drivers' titles on Manufacturers, Most wins on Circuits, super wins and the
  rest of the figures on a page. 2.0's Super Licence table stays on a driver.
- A list's order lives in its address, so Back and a bookmark keep it. 1.6
  also remembered it from one visit to the next; 3.0 does not.
- The customers grid of a manufacturer shows every year of the world, so two
  manufacturers' grids line up.
- On a circuit, a pole is a start from first place. The record holds no start
  positions yet, so that column is a row of dots.

## Seasons and time (3.0, stage 3)

`PLAN.md` sections 4.4, 4.5 and 4.8, built on 2026-12-04.

- **A season** (`/championships/<series>/season/<n>`, `fw_season.html`,
  `fw_data.season_view`) has twelve parts, each marked `data-part`, and every
  season has all of them, emptier when less is recorded: the head (both
  champions and whether they made a Crown Championship), figures, results,
  the title fight, constructors, the Grid with arrivals and departures,
  awards, stewards, car and rules, calendar, in the news. 2.0's address
  forwards here, and 1.6's `/<series>/season<n>` comes straight here.
- **The title fight** (`fw_data._title_fight`) is 1.6's season progression,
  hidden in 1.6 while "a per-round scrubber" was worked out, and 2.0's chart.
  The tables after every run round are on the page, one `<tbody data-step>`
  each, built by `engine.compute_standings(upto=)`; the handle (a range input
  laid over the chart) shows one and moves a line and a dot on each driver's
  line (`fw.js`). Without the script the final tables show and the handle is
  hidden. After the full distance the constructors stand in their recorded
  order (`engine.constructor_ranks`), as everywhere else. Where the season's
  fastest-lap points are on record only as season totals, the lines leave
  them out until the last step, and the note says so.
- **The Grid** (`_grid`) is 1.6's entered teams as cards in their livery: the
  badge, car and engine, the line-up by contract role, the CEO and Technical
  Director in post that season (`app.staff_season_entries`), and the
  budget while the money rules are on. Under it, **since the season before**
  (`_comings`): who arrived, who left, who changed team, which entry raced
  under a new name. The first season of a championship says it has nothing to
  compare with.
- **Awards and stewards** are 1.6's (`app.season_board`): champion,
  constructors' champion, most wins, the fastest lapper; penalties by round
  and the bans they caused, a ban served this season, and an entry made
  despite one.
- **Car and rules** (`fw_data.season_rules`) shows the scoring first, then
  every field of the car and every rule, "Not set" where the season and its
  era have nothing, and the season's own notes.
- **A round** (`/championships/<series>/season/<n>/round/<r>`, `fw_round.html`,
  `fw_data.round_view`): the classification with grid places, the fastest lap
  and the circuit's lap record, the penalties, and both tables as they stood
  after the round with how far each place moved since the round before
  (`_tables_after`). A cancelled round and one not run keep every panel, each
  saying why it is empty.
- **The Timeline** (`/timeline`, `fw_timeline.html`, `fw_data.timeline_view`)
  is the strip of Home at full size: the same years, lanes and era colours.
  Two zooms, as in 1.6, in the address (`?zoom=overview`, `?zoom=seasons`)
  and switched at once by `fw.js`. *Overview*: each championship one bar split
  by era, a thin line between two seasons. *Seasons*: wider than the page and
  scrolled sideways, opening on the current year; every season a block, the
  era names under the bar, and both champions under each season (2.0's rows:
  the drivers' champion with the car's number, the constructors' champion on
  its livery). A click on a season opens its overview under the lanes
  (`fw_m.seasonov`, the one a championship's page opens). The current year is
  ringed, and each championship's era key sits under the lanes. A season with
  no year is named there rather than placed.
- **`TestSeasonsAndTime` names every planned part** of the three pages: a
  season finished, one running with nothing run, the first of a
  championship; a round run, not run and cancelled; the Timeline in both
  zooms and in an empty world.
- **The page walk treats `zoom` as a list setting** (`checks/pages.py`
  `VIEWS`), opened one at a time.

### Rulings made while building stage 3

Sam agreed to all five on 2026-12-05.

- 1.6's FL and Pen columns stay on a season's results, and drivers under
  contract who never started are listed under the starters.
- The Seasons zoom keeps 2.0's two rows of champions under the seasons.
- A season's overview lists the constructors' top three as well as the
  drivers' (1.6 showed both podiums).
- A grid card names the CEO and Technical Director in post that season.
- Results give up red and green, as `PLAN.md` section 6 proposed: the look's
  rule 4, above.

## The Hall of fame (3.0, stage 4)

`PLAN.md` section 4.9, built on 2026-12-05.

- **The one dark room** (`/hall-of-fame`, `fw_hall.html`, `fw_data.hall_view`):
  the page puts `room` on the html element, and `:root.room` sets the tokens a
  shade below Night, in Day and in Night alike, so the frame darkens with it.
  The colour in it is the liveries, the medals and the gold of a Crown
  Championship. The Day and Night button still switches every other page.
- **The series switch** narrows the whole hall, and the hall door opens on
  it (the `fw_series` cookie), as the Paddock does. 2.0's `/<series>/records`
  forwards to `/hall-of-fame?series=<series>`. Compare stays beside the hall
  in its second row, opened on the championship of the switch, else the first.
- **The wall of champions** (`fw_m.champlaque`): a plaque a season, newest
  last, from `roll_of_honour`: the drivers' champion with the car's number and
  flag, the constructors' champion as a name plate, and a band of the
  constructors' champion's livery across the top. A Crown Championship has a
  gold edge and says so. A running season keeps its place, open, with who
  leads.
- **Records** (`fw_data.HALL_RECORDS`, `hall_records`): twenty-six, in the four
  groups of `HALL_GROUPS`. All time: drivers' titles, wins, podiums, starts,
  fastest laps, super wins; constructors' titles, Crown Championships, wins,
  podiums, super wins. Single season (finished seasons): most wins, most
  points, drivers and constructors; most fastest laps, drivers; most super
  wins, drivers and constructors.
  Title margins: the biggest and the closest, drivers' and constructors'.
  Constructor podiums: one-twos and double podiums, in a career and in a
  season. Each is a plaque (`fw_m.recplaque`): the holder large (name, flag,
  number plate or badge, the figure), the next four, and its full table.
  A drivers' group that fills more than a row starts the constructors on a
  row of their own (`rec-break`).
- **Fastest laps and super wins say what they cover** (Sam, 2026-12-05:
  "this is data I have, just not in the database yet"). A season's laps are
  on record when every round records its lap, or the codex gives its totals
  (`engine.fl_known`); its super wins only when its rounds can give them
  (`super_wins_known`), and a driver's career ones also where the roster
  covers the season. Each of the six records counts the seasons shown that
  qualify and says so at the foot of its plaque and on its full table
  ("Counted in 18 of 30 seasons...", `_hall_cover`); a season that does not
  is left out of a single-season record, never counted as nought. A season
  that records only some of its laps (Sam's Formula S lists, with rounds
  missing that he will tick later) counts those laps, and the super wins
  they make, in a career, so the career records say "Counted in full in...";
  a single-season record leaves it out until every round has its lap. On the
  full table a career figure that leaves out a season of its holder's has
  the `?` mark (`fw_m.lapsure`). As laps are entered, the seasons count and
  the notes go. The per-season figures are `championship_view`'s own count,
  kept season by season (`fl_by`, `sup_by`), so the hall and the
  championship's tables cannot disagree.
- **The figures are the ones the other pages count.** A career is the
  Paddock's row (`paddock_drivers`) or `championship_view`'s constructor
  row summed across championships; a season is the engine's final table;
  a margin is the champion's lead over second place, by the drivers' table
  or by the constructors' order (`season_titles`, so a recorded place
  stands). A one-two or a double podium in a season is counted per season
  entry as `championship_view` counts it per lineage (`_podium_pairs`).
- **Level on the figure, they share the place** (`_placed`): the plaque
  says "Shared by" and the medal of the place is repeated. Ties are listed
  by wins, then podiums, then name in a career; by championship and season,
  earliest first, in a season.
- **A figure your own record gives otherwise keeps its mark**: a driver's
  career wins and podiums against the drivers' history, where its span lies
  in the championships shown (`_driver_mark`); a season entry's wins,
  podiums and points against the teams' history, and a constructor's career
  wins and podiums as the sum of its seasons' marks, each named (`_entry_mark`).
  A driver's career fastest laps against the drivers' history, and a
  season's against the codex where the rounds decide (the contradiction
  names the driver: `driver_id`). Titles, starts, Crown Championships,
  margins and a constructor's super wins are on no record of Sam's; a
  driver's career super wins are, but there the roster is the figure.
- **A constructor holds a record of one season under the name it raced as
  then**, in that season's livery; a career record under its lineage's name,
  in its latest livery. A driver's career plate is the number the Paddock
  shows, in the latest team's colours.
- **The full table** (`/hall-of-fame/<record>`, `fw_hall_table.html`) lists
  every holder in order, with the season, the team and the runner-up where
  the record has them, and every other record as a way across.
- **2.0's tables at full size** (Sam, 2026-12-04): the Champions table of
  each championship shown, every season with the margin, and Most wins and
  Most successful constructors, the top ten each, with their full tables.
- **`TestTheHallOfFame` names every planned part** (`data-part`: head, wall,
  records, tables, champions, leaders; `data-group` for the four groups;
  `data-record` for each plaque), on All and on each championship, and on
  an empty world.

### Rulings made while building stage 4

Each can be reversed; the pull request asks Sam about them.

- The records are 2.0's ten, 1.6's two points records, the constructors'
  side of each group (item 5), and fastest laps and super wins (Sam,
  2026-12-05, reversing the first build, which left them out). A
  constructor has no fastest-laps record: the codex records the laps per
  driver, and a driver who changed teams in a season would hand them to one
  team by guess.
- A record shows every season only once it is finished; careers count the
  running season too, as the Paddock does (Sam, 2026-12-05: yes).
- A Crown Championship's plaque keeps its gold edge (Sam, 2026-12-05: yes).

## The Newsroom (3.0, stage 5)

`PLAN.md` section 4.10, built on 2026-12-05.

- **One feed** (`/newsroom`, `fw_newsroom.html`, `fw_data.newsroom_view`):
  every post in one column, newest year first, under a header per year that
  stays at the top while its posts pass. A post (`fw_m.post`) shows the
  paper's badge and name, the year, the championship and season, the text set
  large, and every driver and constructor it names as a link. The whole feed
  is one page (477 posts on the real data, about a tenth of a second).
- **The papers down the side are accounts**: badge, name, line, posts. A click
  narrows the feed (`?paper=<slug>`); "Every paper" undoes it. Under them,
  the years, each with its count, narrow to one year (`?year=`, the shown
  number). A find box narrows to a name (`?name=`): a driver's full name, or
  any name a constructor raced under, finds the posts that name that driver or
  lineage; other words find the posts that hold them. Each filter is a chip
  over the feed that clears it alone, and they combine.
- **The series switch narrows all of it**: the covers, the accounts' counts,
  the years, the feed and Most mentioned. The Newsroom door opens on it, as
  the Paddock's does. 2.0's `/<series>/news` forwards here with the switch
  set (and `?paper=<id>` to that paper).
- **The covers** (`fw_m.cover`): every paper's latest issue as a magazine
  cover, in a row over the feed. An issue is a paper's posts in one year
  (`fw_data._issues`); its lead is its newest post that reads as a headline
  (`core.is_headline`). The masthead is drawn from the name
  (`fw_data._masthead`), and each of the five papers has a style of its own,
  keyed by its name (`PAPER_STYLES`): The Driver condensed capitals,
  Subverge Magazine lower case with a tick rule, Helios spaced capitals under
  a sun, 4th Dimension a black band with a sticker, MotorArena a band in its
  colour. A paper added later is drawn plain. The colour is always the
  paper's own (`news_channel.color`); nothing else on a cover is coloured.
- **Most mentioned** (`fw_data.most_named`): the eight names the year's posts
  name most, with a flag or a livery chip, the count and a way to the page.
  Level counts share a place. On a long feed the list follows the year at the
  top of the window (a few lines of `fw.js`); without the script it shows the
  newest year.
- **A paper's page** (`/newsroom/<paper>`, `fw_paper.html`,
  `fw_data.paper_page`): its latest cover as a banner, its line and what it
  covers, the figures (posts, issues, first and latest issue, drivers and
  teams named), its championships and the names it mentions most, every issue
  as a small cover by year, and its posts by year. The series switch narrows
  it. A paper with no posts gets the same page, each part saying it is empty.
- **The names in a post are matched when it is read, never stored**
  (`fw_data._segments`): every driver's full name and every name a
  constructor raced under (its own, and each season entry's team and entry
  names), whole words, in any case, the longest first, so "Aston Martin
  RedBull Racing" is one name and not "RedBull Racing" with two words before
  it. Names of two letters or fewer are left out. The same reading feeds the
  Newsroom, the name filter and **In the news** on a driver, a constructor
  and a season (`posts_naming`), so they cannot disagree. A CEO, a Technical
  Director and a manufacturer keep `in_the_news`, which finds their name the
  same way but links nothing.
- **In the news** on a driver and a constructor links to the Newsroom found
  on that name; on a season, to the Newsroom on that year and championship.
  The page's own name in a post is bold, not a link.
- **Home's newsstand** is the same covers, each with the two posts after its
  lead, and a way into the Newsroom.
- **The Newsroom's second row** holds The feed, each paper (with its colour
  as a dot) and the series switch. Race control's stories and papers forms
  became the Newsdesk in stage 6.
- **The page walk opens the Newsroom's settings one at a time** (`paper`,
  `year`, `name` in `checks/pages.py`), like the Paddock's.
- **`TestTheNewsroom` names every planned part** (`data-part`: head, covers,
  papers, years, filters, feed, mentioned; on a paper's page banner, remit,
  figures, issues, posts), on a small world and on an empty one.

### Sam's answers on stage 5 (2026-12-05)

- The five cover styles stay, one per paper; a later paper is drawn plainly.
- The covers stay dark in Day and in Night.
- The whole feed stays one page, its year headers held at the top.
- Most mentioned stays at eight names, following the year at the top.
- A post will also link the CEOs and Technical Directors it names, built in
  stage 6 with the same matching. Manufacturers too ("link them as well"):
  a name a manufacturer shares with a team (Ferrari, Honda, Jaguar and seven
  more) links the team; a name only a manufacturer has links the
  manufacturer (Sam's choice, 2026-12-05).
- An issue stays a paper's year, led by its newest headline, until the
  Newsdesk's pin (stage 6).
- The name filter stays as built: a full name finds the posts naming that
  driver or constructor, other words are a plain text search.
- Longest-name matching ("In the news", ruling 1 below): Sam asked for it
  explained; it stays as built until he answers.

### Rulings made while building stage 5

Each can be reversed; the pull request asks Sam about them.

- 2.0's "In the news" counted a name inside a longer one: a constructor's
  posts held the posts of every lineage whose name contains its own
  (RedBull Racing's 19 held 12 of Aston Martin RedBull Racing's), and Damian
  Walker's held one of Damian Walker Jr.'s. Longest first counts each once.
- An issue is a paper's year, and its lead the newest headline. Choosing the
  lead by hand (a pin) belongs to the Newsdesk (stage 6).
- A cover is dark in Day and in Night, as a printed cover is.
- 1.6's hot picks, the dragged order and the category tabs stay out
  (`PLAN.md` 4.10, Left out).

## Race control (3.0, stage 6)

`PLAN.md` section 4.11, built on 2026-12-05.

- **Every Workshop address starts with `/race-control`** (`PLAN.md` section
  3). Each handler carries both rules, the old one first and the new one
  second, so `url_for` builds the new one and a form posted to an old address
  still saves. A GET to an old address forwards to the new one with its query
  (`_forward_old_addresses` in `app.py`); a reading address that 1.6 shared
  with a handler (`/drivers/<id>`) is not Race control's and goes where it
  went before. The 2.0 test literals were moved to the new addresses.
- **The frame** (`fw_ws.html`): nine lanes, Overview, Seasons, Driver market,
  Newsdesk, The record, Bulk entry, Data health, Export, Settings. The
  record's own lists are a second row under The record.
- **Overview** (`/race-control`, `fw_workshop.html`,
  `fw_data.overview_view`): four shortcuts (enter the next round's results,
  the Driver market, write a post, add a season to a championship); every
  running season with its next round, how many rounds have a result, and a
  way to its desk and its market; running seasons with no calendar; and the
  data checks that have something to do, with their counts and a way to
  each. A check that finds nothing stays on Data health.
- **The record** (`/race-control/record`, `fw_ws_record.html`): one card for
  each list of 2.0, with its count: drivers, CEOs and Technical Directors,
  constructors and their season entries, manufacturers, circuits,
  championships with their eras and seasons, rounds.
- **The Driver market** (`/race-control/market/<series>/<n>`,
  `fw_ws_market.html`, `fw_data.market_view`) replaces the contracts list of
  642 rows. One season at a time, chosen from a strip of every season; with
  no season named it opens the running one. Every team of the season is a
  card in its livery: badge, engine, the lead and second seats with each
  driver's number, its reserves, who is in post, and its season entry. A
  seat is changed in place: "Change" moves the driver to another seat of the
  same season (a taken seat swaps, the number and terms go with each
  driver), opens the contract's own form, or releases the driver. An open
  seat and "Add a reserve" sign a free agent. The free agents are beside the
  board, grouped active, benched and retired, each with where they last
  raced and a seat to sign them to. Under the board, the arrivals and
  departures against the season before (`fw_m.comings`, the Grid's own). The
  **Table** tab is every seat of the season as one form for bulk work
  (`bulk_contracts`): a row nobody changed does nothing, Empty releases,
  another driver replaces, a changed number or term is written, and two
  drivers put in one seat save nothing at all. The **Loans** tab is 2.0's
  loans page. `/race-control/contracts` forwards to the market
  (`?team_entry_id=` to that season, on that team's card).
- **Releasing a driver deletes the contract**, but **a driver who has raced
  for the team that season is not released, nor moved to another team**
  (`_raced_for`): the results screen lists a team's drivers by their
  contracts, so those rounds would drop off it while still counting. The
  market says why and offers a reserve seat of the same team; the table
  offers no Empty for that seat and saves nothing if one is forced; the
  contract's own form will not delete it either. A finished season can be
  changed in the market; it says so. *Stage 7 replaced the refusal: such a
  driver is released after a round, and signed to another team from the
  next (below).*
- **The Newsdesk** (`/race-control/newsdesk`, `fw_ws_news.html`,
  `fw_data.newsdesk_view`) is 2.0's stories and papers lists on one page.
  Write a post: paper, text, year (chosen, never set for you), championship,
  season, kind. Beside it the papers: badge, name, line, the headline its
  latest issue leads with, its posts, whether its cover is a picture, and a
  form to add one with its colour. Under them every post, narrowed to a paper
  or to posts under none, each with its year, paper, championship and season;
  its text opens its form. **The pin** (`lead_news`): a post pinned leads its
  paper's issue of its year on the covers, on the paper's page and on Home,
  in place of the newest headline (`fw_data.issue_lead`). One pin to an
  issue: pinning another moves it. A post under no paper, or one that is not
  a headline, cannot lead. A pinned post filed under another paper or year
  leaves the pin behind. The mark is `news_log.is_lead`, the one column this
  stage adds (`PLAN.md` section 10). `/race-control/newsdesk/papers` forwards
  to the Newsdesk's papers.
- **A paper's form takes its cover picture** (`artwork`): with none, its badge
  and cover are drawn in its style; a picture takes the badge's place and
  sits on its cover. The handler already read it; the form now offers it.
- **A post links the CEOs, Technical Directors and manufacturers it names**
  (Sam, 2026-12-05), by the same matching as drivers and teams
  (`fw_data._mention_index`, `MENTION_KINDS`). When one name belongs to two
  kinds, a driver comes first, then a team, a person, a manufacturer: a name
  a manufacturer shares with a team links the team. A person's and a
  manufacturer's "In the news" now reads the same links. Most mentioned still
  counts drivers and teams.
- **Settings** (`fw_ws_settings.html`): as in 2.0, as one column of cards with
  a jump list beside it that stays in view: names of the standings, money
  (on or off), the rules (how many), the penalties (how many), the record
  itself.
- **The season desk's staff check** (`fw_data.staff_check`, `PLAN.md` 4.4 moved
  it from the season page): every team entered, with the CEOs and Technical
  Directors whose posts cover the season, and "Nobody in post" or "No
  Technical Director" where a role is empty, with the way to appoint
  someone. "End here" closes a post still open at the end of that season,
  behind a question, and returns to the desk, as 1.6's did.
- **`TestRaceControl` names every planned part** (`data-part`: on the
  Overview head, shortcuts, running, no-calendar, checks; on the market head,
  seasons, figures, tabs, board, free, comings, arrivals, and table on its
  Table; on Settings jump and cards; on the desk staff-check), with the
  market's sign, move, swap, release and table, the forwards, and every form
  in Race control posting to a `/race-control` address. The Newsdesk's parts
  (head, compose, papers, posts, paper-filter, kinds), its pin and the
  paper's cover are tested with the Newsroom's posts in `TestTheNewsroom`.

### Sam's answers on stage 6 (2026-12-05)

1. Releasing a driver deletes the contract: yes. But contracts change in
   mid-season: a team can have several drivers across a season, only a set
   number racing at once (2 by default, set by championship or season). And a
   wrongly entered driver should be easy to replace by the right one, the
   stats, records and contract moving with it. Neither was in `PLAN.md`.
   Meanwhile a driver who has raced for the team that season is not released
   (above). Second answer, the same day: yes to a contract's rounds, to a
   "cars per team" rule (2 by default) and to replacing a driver for the whole
   season or chosen rounds, posts included. `PLAN.md` 4.13, stage 7.
2. The market's table saves at once: yes.
3. A finished season stays editable in the market: yes.
4. A name a driver shares with a CEO or Technical Director links the driver:
   yes. He wants the driver page to be an identity page ("all the info about
   them, where they raced, what post they occupied"): second answer, yes: a
   person linked to the driver they are, "Posts held" on the driver page
   (`PLAN.md` 4.13, stage 7).
5. A person's and a manufacturer's "In the news" keep plain matching: yes.
6. Most mentioned counts drivers and teams: yes.
7. A pinned post moved to another year or paper loses its pin (as built):
   "the first option there is good, not the other way".
8. Licence points after a league move: the move should ask whether to
   recount every season or to start from the running one, the championship
   listed in its new league only. `PLAN.md` 4.13, stage 7; until then as 1.6
   had it (`docs/licence.md`).
9. The market's table stays one page. The Newsdesk's posts go one year at a
   time if that reads well, else stay one page ("it depends on how well can
   we integrate it to the design"). `PLAN.md` 4.13, stage 7.

### Rulings made while building stage 6

Each can be reversed; the pull request asks Sam about them.

- Releasing a driver deletes the contract rather than marking it ended: a
  contract is one season, so there is nothing left of it to keep.
- The market's table saves at once, as the other bulk pages do, and lists
  every change it made. It is not previewed first.
- A finished season's market can still be changed, with a note on the page:
  this is a history, and who was signed can be put right years later.
- A name that is both a driver's and a CEO's links the driver.
- A shortcut with nothing to point at says so: with no round waiting, "Enter
  results" opens Seasons.
- 2.0's contracts list (`fw_ws_contracts.html`) went with the market. Its
  "Sign a driver" handler (`add_contract`, removed 2026-12-06) had no page: the market signs
  through `market_sign`, and both called `sign_contract`, so the warnings about
  a number or a seat count are the same.

## Contracts and corrections (3.0, stage 7)

`PLAN.md` section 4.13, built on 2026-12-05 from Sam's answers on stage 6.

- **A contract names its rounds** (`contract.first_round`, `last_round`;
  empty is an open end, so every contract of before covers its whole
  season). `rounds_words()` says it everywhere the same way: "until round 6",
  "from round 7", "rounds 3 to 5". Two contracts may share a seat in rounds
  that do not overlap, so the table lost its `UNIQUE (team_entry_id,
  priority_order)`: `_migrate()` rebuilds it once, column by column, and the
  rule is the app's (`_seat_clash`, and `_team_clash` for one driver signed
  twice to one team in overlapping rounds). Every route that signs, moves or
  edits asks them.
- **The market** shows the rounds on a held seat and the open part of a seat
  as a seat of its own ("Open from round 7"). A driver who has raced is
  released *after a round* (`market_release` with `after`): the contract keeps
  every raced round, and the seat opens from the next. "Release" without a
  round still deletes a contract with no race in it. A free agent is anyone
  with no contract running to the season's end, "Free from round N". A
  driver who has raced for a team is not moved to another; the market says
  to sign them to it from the next round. A reserve is signed from a chosen
  round. The contract's own form has a Rounds panel; it refuses a last round
  before a raced one, and a first round after the last. The season's Grid
  and the driver's contracts say the rounds. Carrying the grid leaves out a
  contract that ended in mid-season ("left the team after round N").
- **Cars per team** is the system rule `cars_per_team` (`docs/rules.md`):
  blank means 2, set on an era or a season. The results screen lists, for
  each round, the contracts that cover it and any contract that already
  holds a result in it (`round_contracts`); it says "N cars per team" and
  warns before posting (`results.js`); the save refuses the whole round when
  a team has more drivers with a result than the rule allows, and names them.
- **Replace a driver** (`/race-control/replace/<team entry>`,
  `fw_ws_replace.html`), reached from each held seat on the market ("Entered
  by mistake? Replace"). Choose the wrong driver and the right one, the whole
  season or chosen rounds. The preview (`replacement_plan`) lists the
  results with their points, penalties and fastest laps; the contract,
  moved whole or split (the wrong driver keeps the other rounds); a
  circuit's lap record set in those rounds; the season's recorded figures
  (whole season only); and every post of the season naming the wrong
  driver, its text before and after, each one ticked and any left out. What
  it does to the table, the title and both licences is the real routine run
  in a savepoint and taken back (`_replacement_effect`). A clash (the right
  driver already at the team, or with a result in one of those rounds, or a
  recorded figure of their own for the season) blocks it. Apply takes a
  snapshot, writes (`_replace_core`), recounts every total, and records
  what it changed in `driver_replacement`; Undo puts back each value still as
  it was left, and lists any it could not. The contract's number becomes the
  right driver's own number when they have one; when another driver on the
  grid carries it in those rounds, their fallback number
  (`driver.fallback_number`, on the driver's form); with no fallback that is
  free, the Apply panel asks for one, which is carried and kept as their
  fallback, and the undo takes it off again (Sam, 2026-12-06,
  `_number_holders`). A post's name is swapped with its possessive kept
  right (`swap_name`, `possessive`): a name ending in s takes the
  apostrophe alone ("Jodie Higgins' win" becomes "Yuwan Thayakaran's win",
  and back); an apostrophe after a name in s that a quote mark opened before
  is a closing quote, not a possessive. The replace page's own sentences use
  the same rule.
- **A driver's posts held**: `staff.driver_id` links a CEO or Technical
  Director to the driver they are. `/race-control/identities`
  (`fw_ws_identities.html`) lists each name a driver shares with a person,
  with what the driver's page gains, and links a pair only when "Link them"
  is pressed; linked pairs can be unlinked. The six pairs of today are linked
  at the first start, on Sam's word (below). The person's
  form has the same choice. The driver's page has "Posts held", the strip
  and the list of the person's page, on every driver (empty, it says why);
  the person's page says "As a driver" with the link.
- **A league move asks** (`docs/licence.md`): a drag on Championships or the
  championship's form that changes the licence class saves nothing until
  answered: recount every season at the new class, or keep the class each
  finished season was raced under (`season.slp_class`) and use the new one
  from the running season on (the next when none runs). Each answer says how
  many drivers' licence totals change, from the real recount in a savepoint
  (`licence_move`). The drag shows the question in a dialog; the form shows
  it under the league when the league or the class of its own is changed.
  The licences are recounted at once after the save.
- **The Newsdesk by year**: the posts show one year at a time, the newest
  first, the years as a bar under the paper filter with "All years" at its
  end (`newsdesk_view(paper, year)`, `?year=`). Sam picks between this and
  the whole page from the screenshots.
- **A substitution** (Sam, 2026-12-05, on stage 7): the role `Substitution`
  (`CONTRACT_ROLES`). Signing a driver to a seat for some rounds offers a
  tick, "A substitution: stands in for the regular driver" (`substitute`);
  the contract's form offers it as a role. `fw_data.role_shown()` says
  "Substitution" in place of the seat's name on the market, the Grid, the
  driver's contracts and the season entry's form. Moving the contract to
  another seat keeps it; carrying the grid gives the carried contract its
  seat's role again. A reserve is never a substitution.
  **The app marks one too** (Sam, 2026-12-06: "App could do it, but notify
  that it did so with the option to not do it"): a contract with the same
  other driver in its seat before it and after it stands in for them
  (`_stand_ins`). When a signing, a move, the contract's form or a
  replacement for chosen rounds makes a contract stand in, and it still has
  its seat's own name, the app marks it (`_mark_stand_ins`), says so in an
  "info" message, and the market card shows the notice on that seat with
  "Not a substitution" (`?marked=`, `market_substitution`). Every seat's
  Change panel has the same button, or "A substitution" to put the mark on.
  Only a contract that comes to stand in BY the change is marked, so a mark
  taken off stays off; a role chosen on the contract's form is the user's.
  A replacement's preview says it will mark one; its undo takes the
  contract away whole, mark and all.
- **Seats named #1 and #2** (Sam, 2026-12-05, on stage 7):
  `team_entry.numbered_seats`, empty for Lead and Second, 1 for #1 and #2.
  Set on the market card ("Seats", `market_seat_names`) and on the season
  entry's form ("Its two seats"); carrying the grid copies it.
  `fw_data.seat_name()` is the one place a seat is named.
- **`TestContractsAndCorrections`** names the parts: on the market
  release-after and rounds, the contract form's rounds, the results screen's
  cars, the replace page's head, choose, preview, results, contract, laps,
  figures, totals, posts, apply, made; the identities page's head, pairs,
  linked; the driver's posts-held and posts-strip; the person's driver; the
  league-move question on the form and on Championships; the Newsdesk's
  year-bar and all-years. Each refusal is tested refusing.

### Rulings made while building stage 7

Sam answered the pull request's questions on 2026-12-06:

- The Newsdesk shows one year at a time, opening on the newest, with "All
  years" one press away (his question 1: as recommended). The search box
  finds within the year shown.
- A league move asks only when the class changes (question 2: yes). Formula
  X and Formula S both name their class on their form (X and S2), so
  dragging either asks nothing and changes no licence total; clearing the
  class on the form asks.
- A replacement gives the moved contract the right driver's own number,
  then their fallback, then asks (question 3, above).
- A replaced name in a post keeps its possessive right (question 4: "it
  should correctly apply the ' and 's ... the most common 98%").
- A driver who has raced for a team is moved to another only by signing them
  there from the next round, so the rounds they raced stay with the first
  (question 5: yes).
- The six shared names are one person each: Sam confirmed all six on
  2026-12-06 ("you can also link all of those names"). The first start of
  3.0 on his database links them once (`database._link_confirmed_identities`,
  marked `identities_linked`), each only where the person and the driver
  carry that name under the ids of his record; a pair unlinked later on
  `/race-control/identities` stays unlinked. Any new shared name waits
  there for his word, as before.
- A driver with a result in a round counts towards the cars of their team in
  it; a reserve listed but not entered does not.
- The app marks only a driver between two contracts of one regular driver,
  never a contract that runs to the season's end: a driver signed from
  round 7 to the end may be a new regular driver. The tick marks that one
  by hand.
- A substitution keeps its seat (Lead or Second underneath, `priority_order`),
  so the results screen and the order on the Grid are as before; only the
  word shown changes.
- "Posts held" and "As a driver" show on every driver and person page,
  empty when there is no link, as the house rule on structure asks.

## The finish (3.0, stage 8)

`PLAN.md` section 8, the last stage: what was left of 2.0's pages removed,
the documents, every check on a copy of the real database. Built on
2026-12-06.

- **Compare** (`PLAN.md` 4.12) was the one reading page still as 2.0 drew it:
  under the head "Records", with the hall's two tabs drawn a second time
  inside the page, at `/<series>/compare`, and of one series only, the
  switch offering no All. 1.6's `/compare` (four at a time, across every
  championship) answered nothing in 2.0 or 3.0. Now it is
  `/hall-of-fame/compare` (`fw_views.compare`, `fw_data.compare_view`), the
  second part of the hall's row, as stage 4 placed it: head "Compare", the
  pickers, the figures (2.0's: titles, wins, podiums, starts, seasons,
  points, and for drivers who finished ahead in the rounds both raced; for
  constructors seasons, points and Crown Championships), and the seasons
  they shared, each a plate in that season's colours. The series switch
  narrows it; **with All it sets the two careers side by side across every
  championship**, the championships each raced in as badges by their names,
  every shared season with its championship's badge, in the order they were
  raced (by year). The figures are each championship's grid
  (`driver_grid`, `constructor_grid`) added up, so they cannot disagree
  with it; points are added as each championship scored them, and the page
  says so.
- **After stage 8, Sam's yes of 2026-12-06**: Compare also counts super
  wins, fastest laps, best finish and retirements for a driver, and super
  wins for a constructor. They are the Paddock's own count
  (`paddock_drivers`, `championship_view` through `_cv`), read by
  `_compare_extras`, so the two pages cannot disagree. The lower place
  leads on best finish, and retirements lead neither way. A count with
  seasons whose rounds record no fastest lap carries the "?" that says in
  how many (Sam, 2026-12-05, stage 4).
- **Its addresses forward**: 2.0's `/<series>/compare?kind=&a=&b=` opens it
  with the switch on that championship and the same two picked; 1.6's
  `/compare?kind=&id=&id=` (and 2.0's `/1.6/compare`) with All and the first
  two of its picks.
- **The way in from a page** (`compare_href`): a driver's and a constructor's
  page open it with them picked first. The switch stays as it is where it
  holds them; where it names a championship they never raced in, the link
  sets it to All, so they are never missing from the picks. The Paddock's
  Drivers and Constructors lists keep their "Compare two".
- **Removed, because nothing used them any more**: 2.0's papers list
  (`fw_ws_papers.html`; the Newsdesk took its place in stage 6), the records
  tabs (`m.recordtabs`, `m.subnav`) and the fastest-laps line (`m.extras`)
  of `fw_m.html`, `fw_data.series_facts`, `season_choices`, `SEAT_ROLE`, and
  `home_series` with its six queries, which chose the series a page opened
  in: 2.0's "always inside one series", which 3.0 does not have. 29 style
  rules of 2.0's pages (its timeline, its series title, its big name plate,
  its records tabs) and four of 2.0's tabs in `DOOR_OF`.
- **Kept, on purpose**: the forwards of every 1.6 and 2.0 address
  (`PLAN.md` section 3); the 1.6 reading-page functions only tests call, and
  the four handlers no page posts to (removed after stage 8, Sam's yes); the
  Glossary and the page that says an address is wrong (`PLAN.md` 4.12,
  from 2.0, already in 3.0's frame).
- **The Glossary** speaks 3.0's words: Manufacturer for 2.0's "Engine maker"
  (the Paddock's word since stage 2), the Constructors list for 2.0's
  "constructors' grid", licence points that gate nothing (Sam, 2026-11-16),
  and the words 3.0 brought: CEO, Technical Director, Lead and Second, #1
  and #2, Cars per team, Substitution. Three entries 2.0 had dropped come
  back from 1.6's glossary in 1.6's words: League (1.6's "League level"),
  Driver contract (now with its rounds) and Penalty points.
- **`TestTheFinish`** names Compare's parts (head, pickers, figures, shared;
  choose when nothing is picked), on All, on one championship, for
  constructors and on an empty world; its forwards; the way from a page; the
  Glossary's words. Two checks hold the code to having no leftovers: **every
  template is rendered or extended, included or imported**, and **every
  macro of `fw_m.html` and `fw_f.html` is called**. Both are shown failing
  on purpose, and the template check was seen failing with
  `fw_ws_papers.html` put back.

## Race control's forms (2.0's Workshop)

Every form was written from nothing on one set of pieces, `templates/fw_f.html`.
A form posts the field names its handler in `app.py` reads; only the look and the
wording are new.

- **A list** is: a title with one sentence saying what the thing is, an "Add"
  panel that opens in place, a find box that hides rows as you type (it reads the
  whole row, including hidden text such as a country's name), and a table whose
  first cell opens the form.
- **A form** is: panels of fields in a grid, one black Save button on a bar that
  stays at the bottom of the window, Cancel beside it, and deleting apart from
  saving in its own panel, behind a question.
- **A field holds what is stored and nothing else.** A select has a "Not set"
  choice. A colour is a text field with a picker beside it; the picker has no
  name, so its resting grey is never posted. In an era an empty rule means "not
  settled"; in a season it means "as the era has it", and a field of the season's
  own is marked.
- **A field that only matters with the money rules on** (`f.money`) is shown when
  they are on and travels as a hidden field when they are off, so a save never
  blanks it.
- **The season desk** (`/race-control/seasons/<series>/<n>`, 2.0's
  `/<series>/season<n>/manage`) is where a season is worked on: who is
  entered, who is in post, the calendar, ending or re-opening, deleting.
  Entering results, the rules and car of the season, and carrying a grid open
  from it.
- **Reading pages link to the form behind them** with one quiet "Edit" pill at
  the top right. Nothing else on a reading page edits.

## Pages

| Address | Shows |
|---|---|
| `/` | Home (3.0): the wordmark and world figures, a card per championship, the slim timeline, coming up, running seasons, figure tiles, the newsstand |
| `/championships` | Championships (3.0): the cards, New championship, the five leagues |
| `/championships/<series>` | A championship (3.0): banner, figures, champions, timeline with each season's overview, constructors, drivers, circuits, records, eras and rules. `/<series>/` and `/<series>/eras` forward here |
| `/championships/<series>/season/<n>` | A season (3.0): head, figures, results, the title fight with its handle, constructors, the Grid with arrivals and departures, awards, stewards, car and rules, calendar, in the news. 2.0's `/<series>/season/<n>` and 1.6's `/<series>/season<n>` forward here |
| `/championships/<series>/season/<n>/round/<r>` | A round (3.0): classification, fastest lap, penalties, both tables after it. 2.0's `/<series>/season/<n>/round/<r>` forwards here |
| `/paddock/drivers`, `/ceos`, `/directors`, `/constructors`, `/manufacturers`, `/circuits` | The Paddock (3.0): six lists, each in two views (Figures, Career), narrowed by the series switch, a tile or a flag. `/paddock` opens Drivers |
| `/paddock/drivers/<id>`, `/ceos/<id>`, `/directors/<id>`, `/constructors/<id>`, `/manufacturers/<id>`, `/circuits/<id>` | The page of one, the same in every championship. 2.0's `/<series>/drivers` and the like, and 1.6's `/drivers/<id>`, forward here |
| `/hall-of-fame`, `/hall-of-fame/<record>` | The Hall of fame (3.0): the wall of champions, twenty-six records as plaques in four groups, 2.0's champions and leaders tables; one record's full table. 2.0's `/<series>/records` forwards here |
| `/newsroom`, `/newsroom/<paper>` | The Newsroom (3.0): the covers, the papers as accounts, the years, the feed of every post, Most mentioned; one paper's page. 2.0's `/<series>/news` forwards here |
| `/hall-of-fame/compare` | Compare (3.0, stage 8): two drivers or two constructors side by side, narrowed by the switch, across every championship with All. 2.0's `/<series>/compare` and 1.6's `/compare` forward here |
| `/timeline`, `/glossary`, `/search.json` | The Timeline (3.0): every championship on the years, in two zooms (`?zoom=overview`, `?zoom=seasons`), a season's overview a click away; what the words mean; the search box's index |
| `/race-control`, `/race-control/seasons` | Race control (3.0): the Overview; every season with the ways into it. 2.0's `/workshop` and `/workshop/seasons` forward here |
| `/race-control/market/<series>/<n>` | The Driver market (3.0): one season's teams and seats, the free agents, arrivals and departures; `?view=table` every seat as one form; the Loans tab is `/race-control/loans`. 2.0's `/contracts` forwards here |
| `/race-control/newsdesk` | The Newsdesk (3.0): write a post, the papers, every post with its pin, the kinds of story. 2.0's `/news` and `/channels` forward here |
| `/race-control/record`, `/race-control/drivers`, `/constructors`, `/circuits`, `/staff`, `/manufacturers`, `/championships`, `/rounds` | The record (3.0) and its lists, each with its `/<id>/edit` form. 2.0's `/drivers`, `/franchises` and the rest forward here |
| `/race-control/seasons/<series>/<n>`, `/results`, `/end`, `/carry` | The season desk and its three tools. 2.0's `/<series>/season<n>/manage` and the rest forward here |
| `/race-control/bulk`, `/health`, `/health/records`, `/settings`, `/export` | Bulk grids, Data health, your own records, Settings, Export. 2.0's `/bulk` and the rest forward here |

Keys: `/` goes to the search box; the left and right arrows step to the season
or round beside the open one.

## Rulings made while building (2026-12-01, the user away)

Each is a choice Claude made alone; any of them can be reversed.

- **The Workshop keeps the 1.6 addresses** (`/drivers`, not `/workshop/drivers`).
  About 500 tests post to them, and every handler redirects to them by name.
  3.0, stage 6: every one moved under `/race-control` (`PLAN.md` section 3);
  the old ones forward, and a form posted to one still saves.
- **No pictures galleries and no showcar drawings.** The record holds none, and
  the new pages have no place for them. The upload handlers for galleries remain
  without a page; the series form no longer offers a showcar.
- **A badge and a circuit map can still be uploaded** (constructor, season entry,
  circuit), but the reading pages do not draw them yet. 3.0: the Paddock draws a
  constructor's and a manufacturer's badge and a circuit's map (stage 2).
- **The several-rounds-at-once calendar builder and the quick scoring form have
  no page.** The desk's calendar adds rounds row by row; the three scoring
  settings are rule fields of the season form. Both handlers remain.
- **The country chips of the 1.6 lists are gone.** The find box reads the country.
  A list narrowed by its address (`?nat=`, `?q=`) says so and offers the way out.
- **A story can be filed under a paper from its form** (a small addition to two
  handlers). A paper's colour is kept but not painted.
- **Settings no longer writes the wallpaper, motion and glass settings** of the
  1.6 look. `/eras` and `/entry` forward to the Workshop pages that replaced them.
- **Tests that described a removed page were removed with it**, each listed with
  its reason in `docs/tests-removed-2.0.md`. Tests of a handler were kept and,
  where they read a page, pointed at the new markup.

## Known gaps: stop and ask here

- **Judged stage by stage, not yet as a whole.** Sam saw every stage of 3.0
  and answered its questions; stages 0 to 7 are merged into `main`
  (2026-12-06), stage 8 waits for his word (`ROADMAP.md`).
- **The exe** is built on GitHub's Windows machines, by Sam's yes of
  2026-12-06, and attached to the release `release-3.0` once Sam publishes
  it on GitHub (`docs/build.md`). Until he puts it beside his `ifma.db`,
  `IFMA.exe` in the 1.6 folder is the 1.6 app.
- **A phone**: the pages reflow below 760 px and were looked at only at desktop widths.
- **The code only tests called** went on 2026-12-06, by Sam's yes, in a pull
  request of its own: the functions of the 1.6 reading pages
  (`lineage_seasons`, `franchise_name_history`, `timeline_lanes`,
  `franchise_chain` and a few more) and the four handlers no page posted to
  (the gallery uploads, the calendar builder, the quick scoring form,
  `add_contract`). Each removed test and why: `docs/tests-removed-2.0.md`.
- **Pictures**: nine of the eleven car types have no picture yet (`PLAN.md`
  section 7); the logo, map and cover slots are drawn stand-ins until
  something is uploaded.
- **Staff standings and the licence** are shown as 1.6 worked them out; the
  constructors' "prestige" names are kept in Settings but shown nowhere.
- **Still open in `PLAN.md` section 11**: longest-name matching in the
  Newsroom (kept as built until Sam answers), a custom order for a list, a
  page of its own for a season entry, the colours of championships after
  Endurance.
