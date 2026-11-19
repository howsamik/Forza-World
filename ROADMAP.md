# IFMA roadmap

For Sam. Written on 2026-11-17 by Claude in chat, from what is on disk: the plan, the commits, `CLAUDE.md`, `DESIGN.md`, `FEATURES.md` and `README.txt`.

This is the one-page view: where the app is, what comes next and why, what waits for you, and ideas kept for later. The detail of every package is in `specs/plan-2026-11-16.md`, and that plan stays the source for what a package contains. A *package* is one job for Claude Code, small enough to finish and check in one sitting.

**Keeping it true.** When a package lands or you answer something, the line here changes the same day.

## 1. Where the app stands

- **Version 1.6**, which you called done on 2026-11-16. The `IFMA.exe` in this folder is that build.
- **What 16 November did.** 27 commits (a *commit* is one saved step in the code's history; there are 109 now). Version 1.5 made a season runnable from start to end: a calendar, a new results screen, ending and re-opening a season, and places level on points settled by countback (most wins, then most seconds, and so on). Version 1.6 put your own records beside the results and took the 535 invented fastest laps out.
- **The last task: 4A**, three commits after 1.6.
  - The stylesheet (the file that says how every page looks) and the script (the code that runs in the browser) moved out of `templates/base.html` into `static/ifma.css` and `static/ifma.js`. Nothing on screen changed. `base.html` shrank from 5,520 lines to 323.
  - `DESIGN.md` was written. It is the new look on paper: colours, sizes, rules, and every button and table with its states. `docs/design-sheet.html` draws it.
  - **The new look is not live.** The app still shows the 1.6 look.
- **Size today:** 606 tests (a *test* is a small program that checks one behaviour of the app), 120 routes (a *route* is one address the app answers), 58 page templates, 30 tables in `ifma.db`.
- **Your running season.** Formula X season 20 has its 11 teams and 22 contracts, and no calendar, so there is no round to enter yet. No season has been ended with the new "End season", and no result holds a starting position. The season tools of 1.5 have run on tests and on copies only.
- **Stopped on your word** (2026-11-16): corrections to the content. What Data health still lists stays listed.

## 2. Next steps, in order

Steps 1 and 4 to 10 are the plan's order, which you answered with "go". Steps 2 and 3 are my additions, and yours to skip.

| # | Step | Who | Why |
|---|---|---|---|
| 1 | Read `DESIGN.md` (its section 1 is written for you), open `docs/design-sheet.html` in a browser, answer its section 11 | You | Every page of the new look is built from this file. A look judged after it is built gets built twice. |
| 2 | Give Formula X season 20 a calendar and enter one round | You | It is the first real use of the 1.5 season tools. A fault is cheaper to find now than under a new look. It costs no build. |
| 3 | Give the teams of the pilot page their real colours, on Bulk entry, Liveries (`/bulk/liveries`) | You | 319 of 321 season entries (a *season entry* is one team in one season) wear a colour the app worked out from the team's name. The new look's signature is rows in team colours. Judge it on yours. The page has 69 rows and they cover all 321. |
| 4 | **4B**: the constructor page in the new look, with a switch back to the old one | Claude Code | It is the *pilot*: the first page built in the new look, so you judge the look before the rest follows. It only reads, so it cannot harm the record. It brings the *strip*: seasons across, facts down, each column in that season's team colours. |
| 5 | **4C**: legible and quiet across the app (text contrast, nothing below 12 px, one short entrance, an in-app confirm box) | Claude Code | It fixes what the review measured on every page. It needs the app's name (section 3, B). |
| 6 | **4D**: the first screen of each page (lists, season page, dashboard, profiles, forms) | Claude Code | The largest part of the look. It comes after the pilot so that each page follows a model you accepted. |
| 7 | **4E**: the bar ("Enter round 7", search, keyboard reach) | Claude Code | You open the app to enter a round or to look something up. |
| 8 | Cut **2.0** | Claude Code, on your yes | The new look, complete. A *cut* is a release: the README updated, the exe rebuilt and copied over the one in this folder, the old version zipped for you, and the folder renamed to `IFMA v2.0`. |
| 9 | **Stage 5**, the story: headlines on season, driver and team pages (5A), "After the flag" (5B), milestones (5C), the driver's strip, sortable lists and a page per circuit (5D), poles and places gained (5E) | Claude Code | The newsroom is the least served part of the app. It is last because it sits on pages that Stage 4 rebuilds. |
| 10 | Cut **2.1** | Claude Code, on your yes | The story. |

## 3. What waits for your answers

**A. `DESIGN.md`, section 11**, eleven points. Three want a plain yes or no:
- Brushed steel and grain retire from the controls (point 10). Claude Code's own call, not yours yet.
- No bounce in everyday motion (point 10). The same.
- Sand, gold, bronze and amber: do they read apart at a glance (point 1)? On the sheet the gold "1" and the amber "!" are both small filled discs, told apart by hue alone.

The other points are settled on the pilot page in use.

**B. The app's name.** The bar says Forza World. The browser tab says IFMA Motorsport. `DESIGN.md` section 9 writes IFMA as if it were decided. You have not ruled. 4C needs it.

**C. The crown.** In the app today 👑 marks a Crown Championship: both titles in one season. `DESIGN.md` section 6 gives it the meaning "a title", and the sheet prints it beside "Champion". By your own vocabulary rule that claims a double for a single title. One meaning has to go.

**D. Three points for the 4B brief.** The row label "Technical Director" against the role the app calls Engineer. Where to list a person whose post overlaps none of the team's seasons. How the two looks are switched: in Settings, on the page, or both.

**E. A copy off the laptop.** You said "no GitHub copy yet". Today the code, `ifma.db`, its snapshots and `IFMA-backups/` sit on one disk. Also yours, from the plan's own to-do list: archive `release/IFMA-v1.5-archive.zip`.

**F. `specs/cleanup.md`** is implemented and still in `specs/`. A brief is deleted on your confirmation, not before.

**Parked by your choice.** No answer is needed unless you change your mind.
- Content corrections (plan package 3D): three shared places asked again (2.9, 2.10 and 2.13 in `specs/rulings-3d.md`), the overlapping posts, the spellings of the weather, the records that disagree.
- Which record is canon when two differ. The app shows its own count and marks the difference.
- Money: parked behind one switch in Settings, off. The team academy waits on it, and on its four open questions in `FEATURES.md` section 8.

## 4. Small loose ends from 4A

For Claude Code's next sitting. None blocks anything.

- `CLAUDE.md`, Decisions: the line "Still open (plan, round 3): everything about the new look" contradicts the entry above it, which records round 3 as answered.
- The last two commits (`d9acc75`, `667203f`) state no full run of `python check.py`. The commit hook runs only its fast part. Run the full check once before 4B starts.
- `checks/design_sheet.py`, line 40, opens `DESIGN.md` and never closes it. A warning, not a fault.
- `dist/IFMA.exe` is newer than the `IFMA.exe` in this folder. It holds 4A and was built to test the bundle. It is not a release. The one to run is the `IFMA.exe` in this folder.
- `CLAUDE.md` is 298 lines against its own cap of 300.
- This file is not in git yet, and `CLAUDE.md`'s table "Where the detail is" does not name it. Add the row and commit both with the next package.

## 5. Later, not in the order

**From the plan:**
- Feeding the money layer from the codex's value tables, then the team academy.
- The race result slider: replay a season round by round. Two questions are open in `FEATURES.md`, Build order, section 6.
- A version for other people. "Some day" (your answer to question 23).
- Paste from Excel on the bulk pages (3E).
- The review's checking scripts moved into `checks/` (the rest of 3C).
- Speed, only if a page feels slow after Stage 4.

**Suggested by Claude in chat on 2026-11-17. Nothing is built or briefed.**
- A team's headlines on its own page, built inside 4B. It is a third of 5A, and the pilot is a team's page.
- "Carry the calendar": a new season's calendar starts as last season's, for you to edit. Formula X kept 21 to 24 of its 24 circuits in every season from 12 to 19, and season 19's calendar was season 18's, slot for slot.
- The newsroom's categories. All 477 stories are filed under "info", so the category filter has nothing to filter.

## 6. Where to look

| For | Open |
|---|---|
| What a package contains, and Claude Code's own report of what is built | `specs/plan-2026-11-16.md` |
| The new look | `DESIGN.md`, `docs/design-sheet.html` |
| Every feature, marked Built, Partial or Missing | `FEATURES.md` |
| What changed in each version | `README.txt` |
| The 90 findings the plan answers | `specs/review-2026-11-15.md` |
