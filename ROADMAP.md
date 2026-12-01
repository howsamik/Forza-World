# IFMA roadmap

For Sam. Written on 2026-11-17 by Claude in chat, from what is on disk: the plan, the commits, `CLAUDE.md`, `DESIGN.md`, `FEATURES.md` and `README.txt`.

This is the one-page view: where the app is, what comes next and why, what waits for you, and ideas kept for later. The detail of every package is in `specs/plan-2026-11-16.md`, and that plan stays the source for what a package contains. A *package* is one job for Claude Code, small enough to finish and check in one sitting.

**Keeping it true.** When a package lands or you answer something, the line here changes the same day.

## 0. The turn of 2026-11-30

**You dropped the charcoal-and-sand look** ("it suits Loft, not a racing database") and asked for the app to be designed again from nothing. Everything below that describes that look (4A's `DESIGN.md`, steps 4 to 8, "the new look" behind a switch) is history. Its files are still in the folder until someone removes them.

**The new Forza World 2.0 is started.** Claude in chat built its first pages that evening. They read the same record and live at `/fw` while they are built; the 1.6 pages are untouched and are now the *Workshop*, where data is edited. Start the app with `python app.py` and open `http://127.0.0.1:8080/fw/`, or press "Open Forza World 2.0" at the top of Settings. The `IFMA.exe` in this folder is still the 1.6 build and has none of it.

**The idea:** you are always inside one racing series, and every season of it is one click away. A series is seen whole on one grid: every constructor (or driver) down the side, every season across, each cell the place they finished in the colours they wore. What is built, the rules of the look and what is missing: `docs/forza-world-2.md`.

**Your word on it so far:** no more data is asked of you; charcoal is fine, the sand accent is not, never purple; the typeface Archivo is good; dark mode; very well organised, rather minimal, every table easy to read; One UI and Airbnb as the reference for structure.

| # | Step | Who | Why |
|---|---|---|---|
| A | Judge the preview: the idea, the day and the night theme, the grid, a season, a driver | You | A look judged after the whole app is rebuilt gets built twice. That is what happened to the last one. |
| B | Change what you want changed, then rebuild the pages still missing: staff, manufacturers, eras and rules, the timeline, the newsroom's mastheads, compare, the glossary, your own records beside the results | Claude | In the order you use them. |
| C | Editing in the new front, where you want it | Claude | You said you will enter no more data, so this waits for your word. |
| D | The move: `/fw` becomes the app, the 1.6 reading pages and the dropped look's files go | Claude, on your yes | It deletes files and tests, so it is its own step. |
| E | Cut **2.0** | Claude, on your yes | The exe rebuilt and copied over the one in this folder, the old version zipped for you, the folder renamed `IFMA v2.0`. |

**Not committed.** The work of 2026-11-30 (the liveries' code, the new front, this file) is in the folder and not in git. It wants one `python check.py` on your machine and a commit.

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
- **Your word of 2026-11-30: no more data is asked of you.** The app does not suit you yet: it is hard to navigate, and a racing series cannot be seen as a whole. The work from here is polishing the app.
- **Settings opens the new front** (2026-11-30): the card at its top is "Forza World 2.0". The switch to the dropped look is no longer offered there.

## 2. Next steps, in order

Steps 1 and 4 to 10 were the plan's order, which you answered with "go". **Steps 4 to 8 are dropped with the look they built** (2026-11-30; see section 0). Step 2 is dropped and step 3 is done. Stage 5, the story, waits for the new front.

| # | Step | Who | Why |
|---|---|---|---|
| 1 | Read `DESIGN.md` (its section 1 is written for you), open `docs/design-sheet.html` in a browser, answer its section 11 | You | Every page of the new look is built from this file. A look judged after it is built gets built twice. |
| 2 | ~~Give Formula X season 20 a calendar and enter one round~~ **Dropped** (you, 2026-11-30: no more data entry is asked of you) | | The season tools of 1.5 stay untried on real data until you enter a round of your own accord. |
| 3 | Real team colours on every season entry. **Done 2026-11-30** by Claude in chat: real liveries where the team is real, otherwise the colour from your original spreadsheet; each change has a `data_note` (kind `derived`), and the snapshot before it is `backups/ifma-20261130-225026-before-liveries.db` | Claude in chat | The new look's signature is rows in team colours. |
| 4 | **4B**: the constructor page in the new look, with a switch back to the old one. **Built 2026-11-19, waiting for your judgement**: open a constructor, press "New look" beside Edit | Claude Code, then you | It is the *pilot*: the first page built in the new look, so you judge the look before the rest follows. It only reads, so it cannot harm the record. It brings the *strip*: seasons across, facts down, each column in that season's team colours. |
| 5 | **4C+4D, merged** (Sam, 2026-11-20): **the pages move to the new look one at a time**, and each is made legible, quiet and in order as it moves (lists, season page, dashboard, profiles, season entry, forms, Settings). First the pilot: things sat "all over the place, with no separation, order nor alignment", so it gets a clear order, separation and one alignment, written into `DESIGN.md` as the rule for every page. The pieces every page shares (the confirm box, styled dropdowns, the tab's name) are built once, in the new look. The old look stays behind the switch until the last page has moved. | Claude Code | Doing the old look's polish and then rebuilding the same pages would do the work twice. |
| 5b | **Moved, 2026-11-20 and 21** (behind the switch): the constructor page in order, the confirm sheet, every list, the season page, five profiles and the championship hub as their own new-look pages; every edit form, Settings, Data health, the bulk pages, Manage season, entering results, season end, carrying the grid, export, quick entry, compare, the glossary, World and Paddock through one desk layer. **Left before 2.0:** the timeline family (the timeline page and the eras drawing), a closer pass on the results screen's grid, the season page's managing tools into Manage season, the bar (4E), then the new look made the default and the old one removed. **The homepage stays the 1.6 one** in both looks (Sam, 2026-11-21). | Claude Code | Most of the app now has its new look; what is left is drawings and the bar. |
| 7 | **4E**: the bar ("Enter round 7", search, keyboard reach) | Claude Code | You open the app to enter a round or to look something up. |
| 8 | Cut **2.0** | Claude Code, on your yes | The new look, complete. A *cut* is a release: the README updated, the exe rebuilt and copied over the one in this folder, the old version zipped for you, and the folder renamed to `IFMA v2.0`. |
| 9 | **Stage 5**, the story: headlines on season, driver and team pages (5A), "After the flag" (5B), milestones (5C), the driver's strip, sortable lists and a page per circuit (5D), poles and places gained (5E) | Claude Code | The newsroom is the least served part of the app. It is last because it sits on pages that Stage 4 rebuilds. |
| 10 | Cut **2.1** | Claude Code, on your yes | The story. |

## 3. What waits for your answers

**Answered 2026-11-19.** A to D: `DESIGN.md` section 11 as proposed (steel, grain and the bounce retire; the warm hues judged again on the pilot); the app's name stays **Forza World**; 👑 keeps its meaning in the app, a Crown Championship; "Technical Director" is the role's name (an engineer is someone else); the looks switch by a developer switch, removed after 2.0. A post held only in a year the team did not race is listed in the staff timeline under the strip. Done the same day: the answers written in (`dfb593f`), four fixes (`f1ecff3`), and the behaviour parts of 4C and 4D in today's look (`c4b236a`); see section 4.

**E. A copy off the laptop.** You said "no GitHub copy yet". Today the code, `ifma.db`, its snapshots and `IFMA-backups/` sit on one disk. Also yours, from the plan's own to-do list: archive `release/IFMA-v1.5-archive.zip`.

**F. `specs/cleanup.md`** is implemented and still in `specs/`. A brief is deleted on your confirmation, not before.

**Parked by your choice.** No answer is needed unless you change your mind.
- Content corrections (plan package 3D): three shared places asked again (2.9, 2.10 and 2.13 in `specs/rulings-3d.md`), the overlapping posts, the spellings of the weather, the records that disagree.
- Which record is canon when two differ. The app shows its own count and marks the difference.
- Money: parked behind one switch in Settings, off. The team academy waits on it, and on its four open questions in `FEATURES.md` section 8.

## 4. Done on 2026-11-19, before the pilot

- The loose ends of 4A: the stale "round 3 still open" line, the full check, the file the sheet left open, this file in git.
- Four fixes: the round's edit form picks weather and time from the lists; Data health counts overlapping posts in the same role only (15 to 10); a second copy of the app says it is already running and does not start; drawn badges keep their gradient id.
- The behaviour parts of the new look, in today's look: one short entrance and no counting numbers; sentence case; a podium line per round on Races; "—" for a budget nobody entered; the drivers list counts drivers; delete on the edit pages of nine lists, not on every row.
- Left for 4D, because the panel grid they live in is being replaced: empty panels folding to one line, and tables as tall as their rows.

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
