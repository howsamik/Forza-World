IFMA v1.5 - Motorsport Management Application (Portable Version)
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

WHAT'S NEW IN 1.4
-----------------
- Staff: CEOs, engineers and custom roles. Each carries a nationality,
  an experience rating (1-10, for engineers), achievements and an optional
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
Requires Python 3 with Flask installed (pip install flask):
    python app.py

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
