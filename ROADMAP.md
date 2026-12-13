# Forza World 3.0: where it stands

For Sam. Written on 2026-12-06 by Claude, at the end of stage 8, the last stage of `PLAN.md`. One page: what 3.0 is, how it was built, what waits for you, what could come next. The design and every ruling are in `docs/forza-world.md`.

**Keeping it true.** When something here changes, this page changes the same day.

## 1. What 3.0 is

One app for three jobs, the world first: read the record (Championships, Paddock, Timeline, Hall of fame), follow the story (Newsroom), and run it (Race control). Home stands in front of all three. A series switch (All, Formula X, Formula S) narrows a list, the timeline, the hall, the newsroom and Compare, and stays set as you move around. Formula X is red, Formula S green, an Endurance series will be blue.

| | Folder | Address | Database |
|---|---|---|---|
| 1.6, frozen | `IFMA v1.6` | `http://127.0.0.1:8080/` | its own `ifma.db` |
| 2.0, frozen | `IFMA v2.0` | `http://127.0.0.1:8081/` | its own copy |
| 3.0 | `IFMA v3.0`, this repository | `http://127.0.0.1:8082/` | its own copy |

Start any of them with `python app.py` in its folder. They can run at the same time, and nothing done in one reaches the others.

## 2. How it was built

Nine stages, one pull request each, every one shown to you in Day and Night beside 1.6 and 2.0 before the next began. Each branch started from the one before. You merged stages 0 to 7 into `main` on 2026-12-06 (pull request 8 carried them all), and stage 8 the same day (pull request 9).

| Stage | What | Pull request |
|---|---|---|
| 0 | Port 8082, version 3.0, the championship colours, upright headings, the two car pictures | [1](https://github.com/howsamik/Forza-World/pull/1) |
| 1 | The front: the frame with six doors, the series switch and Race control; Home; Championships with the leagues; a championship | [2](https://github.com/howsamik/Forza-World/pull/2) |
| 2 | The Paddock: six lists (Drivers, CEOs, Directors, Constructors, Manufacturers, Circuits) in two views, and the five pages behind them | [3](https://github.com/howsamik/Forza-World/pull/3) |
| 3 | Seasons and time: a season with the title fight to drag and the Grid, a round, the Timeline in two zooms | [4](https://github.com/howsamik/Forza-World/pull/4) |
| 4 | The Hall of fame: the dark room, the wall of champions, twenty-six records as plaques, the champions and leaders tables | [5](https://github.com/howsamik/Forza-World/pull/5) |
| 5 | The Newsroom: the feed, the papers as accounts, the covers, Most mentioned, a page for each paper, the post on the pages it names | [6](https://github.com/howsamik/Forza-World/pull/6) |
| 6 | Race control: every Workshop page under `/race-control`; the Overview; the Driver market; the Newsdesk; Settings with a jump list; the staff check | [7](https://github.com/howsamik/Forza-World/pull/7) |
| 7 | Contracts and corrections: a contract's rounds, cars per team, replacing a wrong driver, posts held, a league move that asks, substitutions, seats #1 and #2 | [8](https://github.com/howsamik/Forza-World/pull/8) |
| 8 | The finish: Compare in the new frame (beside the hall, the switch with All), what was left of 2.0 removed, the documents, every check on a copy of your database | [9](https://github.com/howsamik/Forza-World/pull/9) |

## 3. What waits for you

| # | What | Why it is yours |
|---|---|---|
| A | Look at the whole: the tour of screenshots in `stage-8/` of the project's files, or open 3.0 | Every stage was judged alone; the finish is the first look at all of it together. |
| B | Publish the release `release-v3.0` on GitHub | Only you can: this project's sessions may not create a release or push a tag. Once it is published, GitHub's Windows machine builds `IFMA.exe`, checks it, and attaches `IFMA-v3.0-windows.zip` to it, in about half an hour. |
| C | Put the 3.0 exe beside your database | Your yes of 2026-12-06: `IFMA.exe` is built on GitHub's Windows machines, checked there (every test, then a copy of the release folder started and its pages opened), and attached to the release `release-3.0` as `IFMA-v3.0-windows.zip` once you publish it (B). The README is written for GitHub. Copying the exe into `IFMA v3.0`, zipping 2.0 for your archive and the folder's name stay on your machine (`docs/build.md`). |
| D | The first start of 3.0 on your own database | It adds the columns stages 6 and 7 named, links the six people who are also drivers (your word of 2026-12-06), and takes a snapshot first. Every later start changes nothing. |

## 4. Not done, on purpose

- **Phone widths.** The pages reflow below 760 px but were checked only at desktop widths.
- **Pictures.** Nine of the eleven car types have no picture yet (`PLAN.md` section 7, with a brief for Astra). Logos, maps and covers show drawn stand-ins until something is uploaded.
- **Old code that only tests called** went from `app.py` after stage 8, by your yes of 2026-12-06, in a pull request of its own: 1.6's reading-page functions and four handlers no page posted to, with their 37 tests (`docs/tests-removed-2.0.md`). Compare then gained super wins, fastest laps, best finish and retirements, counted as the Paddock counts them.
- **Still open from the plan** (`PLAN.md` section 11): longest-name matching in the Newsroom, a custom order for a list, a page of its own for a season entry, the colours of championships after Endurance.

## 5. Ideas kept for later

Each is yours to start.

- A print or share view of a season's final table.
- The constructors' standing names (Legendary to Newcomer) shown on their pages; Settings keeps the names, nothing draws them.
- Qualifying and pole entry for eras that switch them on: the results screen already asks, the reading pages show little of it.
- A third series, to prove the app holds more than two.

## Before 3.0: 2.0 (2026-12-01)

2.0 was the app designed again from nothing, built in four stages in one day (commits `bb2922e`, `8cc680f`, `3628c61`, `2f9c3be`): the reading side with a series grid, every form rebuilt by hand, the season tools, bulk entry, Data health and Settings. You judged it a downgrade from 1.6 on 2026-12-04, and 3.0 was planned from both.
