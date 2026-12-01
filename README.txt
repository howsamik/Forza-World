Forza World 2.0 - the record of IFMA
====================================

This folder is version 2.0, a new app built on 2026-12-01. Version 1.6 is
untouched in the folder "IFMA v1.6" beside it, and both can be open at once.

TO RUN IT
---------
1. Open a terminal in this folder.
2. Type:  python app.py
3. Your browser opens the app at:  http://127.0.0.1:8081/

Version 1.6 runs the same way from its own folder, on port 8080.
There is no IFMA.exe for 2.0 yet. The exe in the 1.6 folder is 1.6.

THE TWO APPS DO NOT SHARE DATA
------------------------------
This folder has its own "ifma.db", a copy of the 1.6 database taken on
2026-12-01. A change made in one app does not appear in the other.
A snapshot of the database is written to "backups" every time the app
starts, and the newest twenty are kept.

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
