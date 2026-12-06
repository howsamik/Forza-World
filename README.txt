Forza World 3.0 - the record of IFMA
====================================

This folder is version 3.0, built in nine stages from 2.0 by the plan in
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

The first start on your database adds the few columns 3.0 needs and links
the six people who are also drivers. A snapshot is taken first, and every
later start leaves the file as it is.

THE APPS DO NOT SHARE DATA
--------------------------
Each folder has its own "ifma.db". A change made in one app does not
appear in the others. A snapshot of the database is written to "backups"
every time the app starts, and the newest twenty are kept.

WHAT IS NEW IN 3.0
------------------
The world comes first. No page locks you inside one series.

- Seven doors along the top: Home, Championships, Paddock, Timeline,
  Hall of fame, Newsroom, and Race control, where the record is entered.
- The series switch (All, Formula X, Formula S) narrows a list, the
  timeline, the hall of fame, the newsroom and Compare, and stays set as
  you move around. Formula X is red, Formula S green, and an Endurance
  series will be blue.
- Home: the world's figures, a card for each championship with its car
  and its reigning champions, the timeline, the rounds coming up, the
  newsstand.
- Championships: the cards, and the five leagues; drag a championship
  between them.
- A championship: its champions, its timeline, its constructors and
  drivers season by season, its circuits, records, eras and rules.
- A season: the results, the title fight with a handle you drag from round
  to round, the constructors, the Grid with who arrived and who left,
  awards, stewards, the calendar, the news.
- Paddock: Drivers, CEOs, Directors, Constructors, Manufacturers and
  Circuits, each as figures or as a career across the seasons, and a page
  for each one.
- Timeline: every championship on the years, in two zooms.
- Hall of fame: the dark room. The wall of champions, and the records as
  plaques with their full tables.
- Newsroom: every post as one feed, the papers as accounts with their
  covers, the names most mentioned, a page for each paper.
- Race control: an Overview of what needs you, the seasons and their
  desks, the Driver market (every team's seats, sign, move, release,
  replace a driver entered by mistake), the Newsdesk, the record's lists
  and forms, bulk entry, Data health, Export, Settings.
- Compare: two drivers or two constructors side by side, in one
  championship or across all of them.
- Search: press "/" anywhere. Left and right arrows step to the season or
  round beside the open one. Day and Night: the button at the top right.

The addresses of 1.6 and 2.0 still work: each forwards to the page that
replaced it.

WHAT WENT
---------
- The dashboard with its wallpaper and movable panels, and the two looks of
  1.6. 3.0 has one look, in two themes.
- Picture galleries and the drawn showcars: one picture of the car in each
  championship's colour takes their place.
- Dragging a list into an order of your own, and the page of one season
  entry (its line-up and results are on the season's Grid and on the
  constructor). Both are open questions in PLAN.md, section 11.

CHECKING IT
-----------
    python check.py          the linter, every template, and the 751 tests
    python check.py --real   the same, then opens the pages of a COPY of ifma.db

More: ROADMAP.md (one page, for you) and docs/forza-world.md (the design).
