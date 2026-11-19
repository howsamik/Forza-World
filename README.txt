IFMA v1.6 - Motorsport Management Application (Portable Version)
================================================================

TO RUN THE APPLICATION
----------------------
1. Keep "IFMA.exe" and "ifma.db" in the same folder.
2. Double-click "IFMA.exe".
3. A terminal window opens and your browser opens the app at:
   http://127.0.0.1:8080/

The database is upgraded automatically on first launch of each version
(new columns/tables are added; your existing data is preserved).
Uploaded images (track layouts, team logos) are stored in an "uploads"
folder created next to IFMA.exe — keep it with the app and the database.
The "fonts" folder must sit beside IFMA.exe too.

WHAT'S NEW IN 1.6
-----------------
Your own records
- The fastest laps the app once invented, so that super wins and the
  fastest-lap point had something to count, are gone: from Formula X
  seasons 1 to 18 and from every Formula S season. Season 19 keeps its
  own, which were real.
- Where the codex records each driver's fastest-lap points for a Formula X
  season whose rounds do not all say who set the lap (seasons 2 to 18),
  those are the season's fastest-lap points. Which rounds they came from
  is not known, so the season's earlier leaderboards leave them out and
  its final table has them. Where every round says (season 19), the rounds
  decide, and the codex is checked against them.
- The final tables of Formula X seasons 2 to 18 have changed: points in
  all of them, finishing places in most. No title changed hands. Four
  constructors' stored title counts were out of date and are corrected
  (CycloneFox Motorsport, Nihon Design Yamaha, Renault Sport, Raven
  Racing), which raises their prestige. Twenty licence totals moved: the
  licence now pays the super wins your drivers' history counts up to season
  19, and no longer the invented ones.
- A driver's super wins up to Formula X season 19 come from the drivers'
  history, which counts them to that season. A season whose races do not
  all record the fastest lap has super wins nobody can count: Formula X
  seasons 1 to 18 and every Formula S season. A team's super wins in such
  a season read "—" (not known), and a total that leaves such seasons out
  carries a grey "?" that says how many. Entering the laps of every round
  of a season makes its super wins countable again.
- Where your drivers' history or teams' history disagrees with what the
  app counts from the results, an amber "!" sits beside the figure; hover
  over it for both. The figure shown is the app's own count. Also marked:
  a constructors' place you typed in that the standings put behind the
  place below it, ties broken by countback (the place shown is the one
  you typed), and codex
  fastest-lap points that cannot be right for their season, more than it
  had rounds (the codex's figure is shown, as it decides that season's
  points). Data health, "Records that disagree", lists every one. Not
  compared: the codex's season points totals, and the drivers' history's
  licence totals, which were worked out on another scale. The app's
  licence count stands.
- The records are loaded from your documents by import_recorded.py, which
  runs from the source (done on your database on 16 November 2026). A
  database that has not had it run keeps its old laps.

Data health
- A new section, "For you to rule on": places shared in a round (a round
  confirmed as a dead heat aside), rounds with results and no winner,
  stories dated in a year before their season, posts that overlap, and the
  records that disagree. Real faults stay under "Contradictions", which
  should read zero.
- Stored title counts are checked against the standings; "Rebuild totals"
  corrects them.
- "Rounds with no fastest lap recorded" leaves out the seasons known by
  their codex totals. It counts the rounds of Formula X season 1 and of
  Formula S, whose invented laps are gone.

Also
- Licence points print as whole numbers on a season entry's page and on
  the races list.
- The glossary explains Freeroam: a round's weather that was not preset.

WHAT'S NEW IN 1.5
-----------------
Running a season
- "Manage season" on every season page holds the tools that change it: its
  calendar, ending it, re-opening it, deleting it.
- Ending a season first shows what is missing and every value it will
  change, takes a named snapshot of the database, and keeps a record, so
  "Re-open season" can put back exactly what it changed. Nothing is written
  into the newsroom.
- The calendar is one form, one row per round, and it stays. A round that
  was scheduled and never run can be marked cancelled.
- Money (salaries, budgets, loans, prize money, driver value) is parked
  behind one switch in Settings, off: ending a season then touches none of
  it. Penalty points, bans and licence points always count.

Entering results
- Each season has its own address and page: /formula-x/season12.
- Results are entered one round at a time on the season's own screen.
  Type the car numbers in the order they finished, the retirements and the
  fastest lap, and the grid fills itself.
- A place shared by two drivers, a round with no winner or a gap is pointed
  out while you type. A real dead heat can be confirmed per round.
- Career totals, titles and licence points are rebuilt the moment a round
  is saved. Licence points are worked out, never typed.
- Leaving a form with unsaved typing asks first.

The record
- Places level on points go by countback (most wins, then most seconds,
  and so on), never by name. Drivers level on everything share the place.
- What makes a super win is a rule per era and season: a win with the
  fastest lap (the default), a win from pole, or both.
- An era is a preset: its car spec, points scheme and a list of rules that
  every season follows unless it says otherwise. The rules are yours to
  write in Settings.
- Penalty points from a catalogue of offences, a ban threshold, and an era
  option to make points last a year. Reaching the threshold more than once
  bans for that many seasons.
- A season's team is one season of a constructor's lineage. Constructors is
  the one list of teams; "Carry the grid" enters last season's teams and
  line-ups into a new season from one form.
- Data health lists what is missing and what contradicts itself, and
  "Rebuild totals" refreshes every derived figure.

Also
- The timeline, picture galleries, newsroom mastheads, bulk entry, Compare,
  export, a glossary of the app's terms, and a country filter on every list.
- A snapshot of the database is taken at every start. The app keeps its
  twenty newest and never deletes one you have named yourself.
- Values that were invented to try a feature out are logged, and counted
  on Data health.

WHAT'S NEW IN 1.4
-----------------
- Staff: CEOs, engineers and custom roles. Each carries a nationality,
  an experience rating (1-10, for technical directors), achievements and an optional
  founded team. Appointments record a spell at one team as a cycle-plus-
  quarter range; leaving the end open means "still in post", and the post
  then covers every future season with nothing to re-enter.
- Staff appear on their own pages, on each team's profile, across a
  franchise's whole lineage, and as a per-season check on the season hub
  so nobody is left in a seat by accident.
- Staff prestige, scored from results earned while in post. Constructors'
  and drivers' titles are counted separately, with a drivers' title worth
  less: it belongs to the driver more than to the staff.
- Prestige level names are editable in Settings, separately for teams and
  for staff. The thresholds behind them do not move.
- Appointments now require a start, and refuse to end before they begin.

WHAT'S NEW IN v1.2
------------------
- Customisable dashboards: every view uses an 8-column widget grid.
  Click "Edit layout" to drag, resize (⤢ cycles through sizes) or remove
  widgets; "Add widget" re-adds them. Your layout is remembered per view.
- Optional top navigation (Settings > Navigation): a floating island of 6
  sections; hovering a section fans its pages out as a small graph.
- Redesigned Command Centre: championship timeline (founding + duration),
  live sessions, championship list and creative stat widgets.
- Image uploads for circuit track layouts and team logos.
- Team colours now drive glow/background accents across the app.
- Circuit complexity & difficulty use thick, glassy bounce sliders with
  colour + emoji (green → purple).
- Driver nationality shows a country flag; pick from a searchable flag grid.
- Prestige points & ranks for franchises and manufacturers.
- Rich team stats: Crown titles (WCC+WDC), SuperWins (win + fastest lap),
  wins, podiums (hover for P1/P2/P3 breakdown), 1-2 finishes, double podiums.
- Sponsorships: Title / Main / Driver / Minor deals with amount, duration,
  condition and driver link. Income is paid at season end; deals can be
  terminated or deleted.
- Contract roles support a custom option; Reserve greys out seat priority.

WHAT'S NEW IN v1.1
------------------
UI
- Full redesign: dark "race control" theme, frosted glass, glow, animations.
- Command Center dashboard with a tabbed Newsroom.
- Every list/grid can be drag-reordered (when not sorted) and the custom
  order is remembered per view.

Timeline (was "Cycles")
- Horizontally scrollable timeline; each cycle is split into Q1-Q4.
- Seasons plot as bars spanning their start/end quarter; overlapping
  seasons stack in layers (earliest at the bottom). Click a bar to open it.

Championships
- Five league levels chosen with a slider: Masterclass, Professional,
  Extra, 4th League, Experimental. The level drives champion SLP + prize.

Eras
- Now cover a range of cycles of their championship (start/until cycle).

Seasons
- New season view: race calendar strip, per-race result widgets, and
  driver + team standings at quarter / half / three-quarter / full distance.
- Start/end quarter and (optionally) an end cycle.

Race Results
- Pre-built grid: every contracted driver already has a row — just fill in
  position, status, penalty, SLP and one fastest lap, then save the grid.
- Result charts appear on the races tab (large) and season view (compact).

Circuits
- Dropdowns for type, pitlane, complexity and difficulty.
- Prestige rating via interactive half-stars (0-5).

Drivers
- Assigned numbers with a "!" clash flag when two drivers share a number in
  one season; optional per-contract number override.
- Sort by number / nationality / name / championships (grouped) / custom.
- Full profile page: career timeline, per-season stats, and a timeline of
  who used the driver's number. Active / benched / retired statuses.

Franchises & Manufacturers
- Profile pages with development / supply timelines (who, where, when).

Teams
- Primary / secondary / accent colours (hex or colour picker).
- Profile page with lineup, results, franchise-lineage timeline and credit.

Contracts
- Role dropdown with a custom-role option. Reserve greys out seat priority.

Loans
- Terminate a loan to repay it instantly (amount + interest is taken from
  the team's budget immediately).

Newsroom
- Editable, drag-reorderable stories.
- Premade categories (record, transfer, team change, engine change, rule
  change, info, tech, ...) each with a colour, selectable as buttons; new
  categories can be created and appear as buttons.
- Dashboard shows latest picks sorted by hotness, with tabs per championship
  (grouped by season) and a Worldwide tab (grouped by cycle).

Settings
- Points-per-position scheme, plus champion SLP bonus and team prize money
  per league level.

RUNNING FROM SOURCE (optional)
------------------------------
Requires Python 3 and the packages in requirements.txt:
    pip install -r requirements.txt
    python app.py
Before changing the code, read CLAUDE.md, and run "python check.py".

DATABASE
--------
- All data lives in "ifma.db" next to the executable. Back it up by copying
  that file.
- IFMA will not start without an "ifma.db" beside it: it stops and says so,
  rather than open on an empty database in the wrong folder and look as if
  the history were gone. To begin a new, empty database on purpose, start it
  once with IFMA_NEW_DB=1 set.
- A snapshot of the database is taken at every start, into "backups". The
  newest 20 that the app made are kept. A snapshot you rename or copy in by
  hand is never deleted by the app.
- test_rules.py is safe to run: it builds its own throwaway database in a
  temp folder and never touches ifma.db.
