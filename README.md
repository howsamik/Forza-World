<p align="center">
  <img src="docs/screenshots/home-day.webp" alt="Forza World: the home page, in Day">
</p>

# Forza World

**The record of IFMA, the International Forza Motorsports Association.**

Forza World is the history of a racing world raced in Forza: its championships,
seasons, rounds and results, its drivers, constructors, manufacturers and
circuits, and the papers that wrote about all of it. The app works out the
standings, the titles, the records and the careers from the results, and lays
the whole world out as one place to read.

It runs on your own computer. There is no account, no server and no internet:
the app is one program, and the world is one file, `ifma.db`.

When 3.0 was cut, the world held two championships, Formula X and Formula S:
31 seasons, 559 races, 99 drivers, 42 constructors, 46 circuits, and 477 posts
from five papers.

**[Download for Windows](https://github.com/howsamik/Forza-World/releases/latest)** ·
[A tour](#a-tour) ·
[Start it](#start-it) ·
[How it is made](#how-it-is-made) ·
[The words](#the-words)

---

## A tour

Seven doors along the top: Home, Championships, Paddock, Timeline, Hall of
fame, Newsroom, and Race control, where the record is entered. The series
switch (All, Formula X, Formula S) narrows a list, the timeline, the Hall of
fame, the newsroom and Compare to one championship, and stays set as you move
around. Formula X is red, Formula S green, and an Endurance series will be
blue.

<table>
<tr>
<td width="50%"><img src="docs/screenshots/championship-day.webp" alt="A championship"><br>
<b>A championship.</b> Its champions, its timeline, its constructors and drivers
season by season, its circuits, records, eras and rules.</td>
<td width="50%"><img src="docs/screenshots/season-day.webp" alt="A season"><br>
<b>A season.</b> The results, the title fight round by round, the constructors,
the grid with who arrived and who left, awards, stewards, the calendar and the
news.</td>
</tr>
<tr>
<td><img src="docs/screenshots/paddock-drivers-night.webp" alt="The Paddock's drivers, in Night"><br>
<b>Paddock.</b> Drivers, CEOs, Technical Directors, constructors,
manufacturers and circuits, each as figures or as a career across the seasons.
Here in Night.</td>
<td><img src="docs/screenshots/driver-day.webp" alt="A driver"><br>
<b>A driver.</b> Figures, the career on the world's years in the colours of
the team, season by season, and every post that names them.</td>
</tr>
<tr>
<td><img src="docs/screenshots/timeline-day.webp" alt="The timeline"><br>
<b>Timeline.</b> Every championship on the world's years, banded by era, in
two zooms.</td>
<td><img src="docs/screenshots/hall-of-fame.webp" alt="The Hall of fame"><br>
<b>Hall of fame.</b> The dark room: the wall of champions, and the records as
plaques with their full tables.</td>
</tr>
<tr>
<td><img src="docs/screenshots/newsroom-day.webp" alt="The newsroom"><br>
<b>Newsroom.</b> Every post as one feed, the papers with their covers, and the
names most mentioned. A name in a post links to its page.</td>
<td><img src="docs/screenshots/compare-day.webp" alt="Compare"><br>
<b>Compare.</b> Two drivers or two constructors side by side, in one
championship or across all of them, with the seasons they shared.</td>
</tr>
<tr>
<td><img src="docs/screenshots/driver-market-day.webp" alt="Race control: the driver market"><br>
<b>Race control.</b> Where the record is kept: the seasons and their desks,
results entry, the driver market, the newsdesk, data health, export and
settings.</td>
<td><img src="docs/screenshots/home-night.webp" alt="Home, in Night"><br>
<b>Day and Night.</b> One look in two themes, switched at the top right.
Press <kbd>/</kbd> anywhere to search; the arrow keys step to the season or
round beside the open one.</td>
</tr>
</table>

## Start it

### On Windows

1. Download `IFMA-v3.0-windows.zip` from
   [the latest release](https://github.com/howsamik/Forza-World/releases/latest)
   and unzip it.
2. Double-click `IFMA.exe`. A window opens, and your browser opens the app at
   <http://127.0.0.1:8082/>. Close the window to stop the app.

Windows may say it protected your PC, because the exe is not signed: click
**More info**, then **Run anyway**.

The folder comes with an empty world. To open your own, put your `ifma.db`
beside `IFMA.exe` in place of the empty one. The first start of 3.0 on a
database from an earlier version takes a snapshot, then adds the few columns
3.0 needs. Every start keeps a snapshot in `backups`, the newest twenty.

### From the source, on any system

With Python 3 (it is checked with 3.13):

```
pip install -r requirements.txt
python app.py
```

The app opens your browser at <http://127.0.0.1:8082/>. It looks for `ifma.db`
beside `app.py` and will not start without one, so that a copy in the wrong
folder never looks like a world that has lost every season. To begin a new,
empty world, start it once with `IFMA_NEW_DB=1` set. `IFMA_PORT` starts it on
another port, and `IFMA_NO_BROWSER=1` keeps the browser closed.

## How it is made

- **Flask, SQLite and Jinja2.** No framework, no build step, nothing to
  compile. Flask is the only thing the app needs (`requirements.txt`).
- **Derived, not stored.** Standings, titles, records, careers and licence
  points are rebuilt from the results, so a corrected result corrects
  everything that follows from it.
- **Places level on points go by countback**, most wins first, then most
  seconds, and so on.
- **Nothing invented.** A value nobody chose is left empty, and an empty part
  of a page says why it is empty.
- **The model:** year, championship, era, season, round, result. A
  constructor is a lineage across every rename and both series, and enters
  each season with that season's livery, engine, car and line-up.
- **Checked before every commit:** `python check.py` runs the linter, compiles
  every template, and runs the 755 tests. Among them, every page is opened on a
  small world and on an empty one, and every edit form is saved back untouched
  and must leave the database exactly as it was.
- **The exe** is built on GitHub's Windows machines for every release
  (`.github/workflows/windows-exe.yml`): `check.py` runs there too, then
  `release.py` makes the release folder, starts a copy of it and opens its
  pages before anything is zipped.

## Versions

| Version | What it is | Port |
|---|---|---|
| 1.6 | The last of the original app, which replaced a large Excel workbook. Ends at `d4bb0d0`. | 8080 |
| 2.0 | The app designed again from nothing: Archivo, Day and Night. Ends at `2f9c3be`. | 8081 |
| 3.0 | World first: no page locks you inside one series. Built in nine stages by [`PLAN.md`](PLAN.md). | 8082 |

Each version keeps its own folder and its own `ifma.db`, so all three can be
open at once. The addresses of 1.6 and 2.0 still work in 3.0: each forwards
to the page that replaced it.

## The words

The world has its own vocabulary, and the app keeps to it. A few of the words,
in short; the app's Glossary (`/glossary`) has them all.

- **Crown Championship:** both titles in one season, the drivers' champion
  racing for the team that also won the constructors'. It never means one
  title.
- **Constructor (lineage):** the permanent identity of a team, across every
  rename and both series.
- **Season entry:** one season of a lineage, with that season's livery, engine
  maker, car and line-up.
- **Super win:** a win with the fastest lap of the race, unless the season's
  rule says otherwise.
- **League:** the level a championship races at, Masterclass down to
  Experimental.

## The documents

| | |
|---|---|
| [`PLAN.md`](PLAN.md) | The plan 3.0 was built to: every page, what it shows and where each part comes from. |
| [`ROADMAP.md`](ROADMAP.md) | Where 3.0 stands, on one page. |
| [`FEATURES.md`](FEATURES.md) | Every feature, marked Built, Partial or Missing. |
| [`docs/`](docs) | How each area works and why: the model, standings, seasons, licence and penalty points, rules, the design, data, the build. |
| [`CLAUDE.md`](CLAUDE.md) | The standing rules of the code, read first by every session that works on it. |
