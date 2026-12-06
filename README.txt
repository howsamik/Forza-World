Forza World 3.0 - the record of IFMA
====================================

This folder is version 3.0, being built in stages from 2.0 by the plan in
PLAN.md. Versions 1.6 and 2.0 are untouched in the folders "IFMA v1.6" and
"IFMA v2.0" beside it, and all three can be open at once.

TO RUN IT
---------
1. Put a copy of your "ifma.db" in this folder.
2. Open a terminal in this folder.
3. Type:  python app.py
4. Your browser opens the app at:  http://127.0.0.1:8082/

Version 1.6 runs the same way from its own folder on port 8080, and 2.0
on port 8081. There is no IFMA.exe for 3.0 yet.

THE APPS DO NOT SHARE DATA
--------------------------
Each folder has its own "ifma.db". A change made in one app does not
appear in the others. A snapshot of the database is written to "backups"
every time the app starts, and the newest twenty are kept.

WHAT IS NEW IN 3.0 SO FAR
-------------------------
- Stage 0: each championship has its own colour. Formula X is red,
  Formula S green, and an Endurance series will be blue. Headings stand
  upright. The two car pictures are in "static/art/cars", and the app
  paints each in its series' colour; stage 1 puts them on the pages.
  Until a stage rebuilds a page, it looks as it did in 2.0.

WHAT IS NEW IN 2.0
------------------
Everything you see. The app was designed again from nothing.

- You are always inside one racing series, Formula X or Formula S. The row
  under the black bar holds that series' parts and every season's number.
- A series is shown whole on one grid: every constructor, or every driver,
  down the side; every season across; each cell the place they finished,
  in the colours the team wore that year.
- Day and Night: the button at the top right. With nothing chosen the app
  follows your computer.
- Search: press "/" anywhere and type a driver, a team, a circuit or a season.
- The left and right arrow keys step to the season or round beside the open one.
- New pages: engine makers, staff, eras and rules, the timeline, compare,
  the glossary.
- The Workshop (top right) is where the record is entered and put right:
  a list and a form for each kind of thing, a desk for each season, the
  results screen, bulk entry, Data health, Settings and Export. Every
  reading page has an "Edit" link to the form behind it.

WHAT WENT
---------
- The dashboard with its wallpaper and movable panels, and the two looks of
  1.6. Version 2.0 has one look, in two themes.
- Picture galleries and the drawn showcars. The record held none.
- The country buttons above the lists. The find box of a list reads the
  country: type "italy".

CHECKING IT
-----------
    python check.py          the linter, every template, and the 558 tests
    python check.py --real   the same, then opens the pages of a COPY of ifma.db

More: ROADMAP.md (one page, for you) and docs/forza-world-2.md (the design).
