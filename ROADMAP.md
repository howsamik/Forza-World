# Forza World 2.0: where it stands

For Sam. Written on 2026-12-01 by Claude in chat, from what is on disk. One page: what was built, how to open it, what waits for you, what could come next. The detail is in `docs/forza-world-2.md`.

**Keeping it true.** When something here changes, this page changes the same day.

## 1. What 2.0 is

A new app in its own folder, `IFMA v2.0`, beside `IFMA v1.6`. Both open. Each has its own copy of the database, so nothing you try in one reaches the other.

| | Folder | Address | Database |
|---|---|---|---|
| 1.6, frozen | `IFMA v1.6` | `http://127.0.0.1:8080/` | its own `ifma.db` |
| 2.0 | `IFMA v2.0` | `http://127.0.0.1:8081/` | a copy taken on 2026-12-01 |
| 3.0, being built (`PLAN.md`) | `IFMA v3.0`, this repository | `http://127.0.0.1:8082/` | its own copy |

Start either with `python app.py` in its folder. They can run at the same time.

**The idea:** you are always inside one racing series, and every season of it is one click away. A series is seen whole on one grid: every constructor (or driver) down the side, every season across, each cell the place they finished in the colours they wore.

**Two sides.** The reading pages are the app. The Workshop (the button at the top right) is where the record is entered and put right; every reading page has one quiet "Edit" link to the form behind it.

## 2. What was built on 2026-12-01

Four stages, one commit each, every commit after the checks passed.

| Stage | What | Commit |
|---|---|---|
| 1 | The new front becomes the whole reading side: engine makers, staff, eras and rules, timeline, compare, glossary added; penalty points and bans, fastest laps and super wins carried over; the Workshop's frame and first forms | `bb2922e` |
| 2 | Every list and form of the record rebuilt by hand: drivers, constructors, season entries, circuits, staff, engine makers, series and eras, contracts and loans, rounds, stories and papers | `8cc680f` |
| 3 | The season desk, ending a season, carrying a grid, entering results, the bulk grids, Data health, Settings, Export | `3628c61` |
| 4 | What 2.0 no longer uses removed: the 1.6 templates, stylesheets, fonts, the dropped look's files and its switch; the documents rewritten | this commit |

## 3. What waits for you

| # | What | Why it is yours |
|---|---|---|
| A | Open 2.0 and judge it: the two themes, a series, a season, a driver, then the Workshop and one form | You have seen only the first preview pages. A look judged late gets built twice. |
| B | Read the rulings in `docs/forza-world-2.md` | Seven choices were made while you were away, such as dropping the picture galleries and the country chips. Each can be reversed. |
| C | Say whether 2.0 replaces 1.6 | Until you do, 1.6 stays as it is and nothing is zipped, renamed or deleted. |
| D | An exe, if you want one | `IFMA.exe` in the 1.6 folder is 1.6. Building one for 2.0 needs PyInstaller on your Windows machine. |

## 4. Not done, on purpose

- **Phone widths.** The pages reflow below 760 px but were checked only at desktop widths.
- **Badges and circuit maps.** They can be uploaded; the reading pages do not draw them yet. The record holds none.
- **Old code that only tests still call** is left in `app.py`. It is correct; nothing shows it.
- **No push.** Everything is committed locally. There is no remote copy.

## 3.0, stage by stage

Built in this repository by the plan in `PLAN.md`, one pull request a stage.

| Stage | What | State |
|---|---|---|
| 0 | Port 8082, version 3.0, the championship colours, upright headings, the two car pictures | Pull request open, waiting for Sam |
| 1 | The front: the frame with six doors, the series switch and Race control; Home; Championships with the leagues; a championship | Pull request open, waiting for Sam |
| 2 | The Paddock: six lists (Drivers, CEOs, Directors, Constructors, Manufacturers, Circuits) in two views, and the five pages behind them | Pull request open, waiting for Sam |
| 3 | Seasons and time: a season with the title fight to drag and the Grid, a round, the Timeline in two zooms | Pull request open, waiting for Sam |
| 4 | The Hall of fame: the dark room, the wall of champions, twenty-six records as plaques in four groups with their full tables, the champions and leaders tables | Pull request open, waiting for Sam |
| 5 | The Newsroom: one feed of every post, the papers as accounts, each paper's cover in its own style, the names most mentioned, filters, a page for each paper, the post on driver, constructor and season pages | Pull request open, waiting for Sam |
| 6 | Race control: every Workshop page under `/race-control`; the Overview; the Driver market in place of the contracts list; the Newsdesk with the lead pin and the papers' covers; Settings with a jump list; the desk's staff check; posts linking people and manufacturers | Pull request open, waiting for Sam |
| 7 | Contracts and corrections (`PLAN.md` 4.13, added 2026-12-05): a contract's rounds, cars per team, replacing a wrong driver, a driver's posts held, a league move that asks, the Newsdesk by year | Agreed; starts after stage 6, on Sam's word |
| 8 | Finish: what is left of 2.0's pages removed, the documents, every check on a copy of the real database | Not started |

## 5. Ideas kept for later

Each is yours to start.

- A print or share view of a season's final table.
- The constructors' standing names (Legendary to Newcomer) shown on their pages; Settings keeps the names, nothing draws them.
- Qualifying and pole entry for eras that switch them on: the results screen already asks, the reading pages show little of it.
- A third series, to prove the app holds more than two.
