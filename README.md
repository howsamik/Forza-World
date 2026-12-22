<p align="center">
  <img src="screenshots/home-day.webp" alt="Forza World home page in Day mode" width="100%">
</p>

<h1 align="center">Forza World</h1>

<p align="center">
  <b>A home for the racing championships you run in a game.</b><br>
  Results in, history out: standings, titles, careers, records, a timeline and a newsroom, worked out for you.
</p>

<p align="center">
  <a href="https://github.com/howsamik/Forza-World/releases/latest"><b>Download for Windows</b></a> ·
  <a href="#getting-started">Getting started</a> ·
  <a href="#features">Features</a> ·
  <a href="#a-quick-tour">Tour</a> ·
  <a href="#faq">FAQ</a>
</p>

<p align="center">
  <img alt="Version 3.1" src="https://img.shields.io/badge/version-3.1-d7263d">
  <img alt="SQLite" src="https://img.shields.io/badge/database-SQLite-0f80cc">
  <img alt="Runs offline" src="https://img.shields.io/badge/runs-offline-1f9d55">
</p>

> Every screenshot in this README shows an **invented demo world**: Apex Formula, Apex Junior and their drivers and teams are made up for the pictures.

---

## Contents

- [What it is](#what-it-is)
- [Features](#features)
- [A quick tour](#a-quick-tour)
- [Getting started](#getting-started)
- [Your first season](#your-first-season)
- [Words the app uses](#words-the-app-uses)
- [Your data is safe](#your-data-is-safe)
- [Versions](#versions)
- [FAQ](#faq)
- [Credits](#credits)

## What it is

Forza World started as a large Excel workbook that kept the history of a racing world raced in Forza: championships, seasons, results, drivers, teams and the stories around them. It grew into an app.

You enter what happened on track. The app works out everything that follows from it: points, standings with countback, titles, licence points, penalty points and bans, career figures and all-time records. Then it lays the whole world out as one place to read, from a single round up to every championship on one timeline.

- **Local and private.** One program and one database file (`ifma.db`) on your own computer. No account, no server, no internet.
- **Built for a world, not a single series.** Drivers, teams and engine makers move between championships, and every page follows them across all of them.
- **Not tied to one game.** It was made for Forza leagues, but anything with championships, seasons and race results fits.

## Features

### Read the record

| | |
|---|---|
| **Home** | World figures, a card per championship with its car, its league and its reigning champions, a slim timeline, the next rounds and the latest headlines. |
| **Championships** | Every championship in its league (Masterclass down to Experimental). Drag a championship between leagues to reorder the ladder. |
| **A championship** | Champions of every season in their liveries, its timeline, constructors and drivers season by season, circuits, points records, eras and rules. |
| **A season** | The full results grid, a **title fight graph you can drag round by round** with the standings beside it, the constructors' table, the grid with arrivals and departures, awards, stewards, the calendar and the season's news. |
| **A round** | The classification, fastest lap, penalties, and both tables as they stood after it. |
| **Paddock** | One list design for drivers, CEOs, Technical Directors, constructors, manufacturers and circuits. Sort any column, filter by nationality, and switch between **Figures** and a **Career** view that shows every season in the team's colours. |
| **Profiles** | A driver's career strip, season-by-season results, numbers, contracts and every post that names them. A constructor's lineage across renames and takeovers. A manufacturer's customers across every series. |
| **Timeline** | Every championship on the world's years, banded by era, in two zooms. Click a season for its overview. |
| **Hall of fame** | The one dark room: a wall of champions and the records as plaques (all time, single season, title margins, constructor podiums), each with its full table. |
| **Newsroom** | Every post in one feed, each paper with its own cover and colour, and the most mentioned names. A driver or team named in a post links to its page. |
| **Compare** | Two drivers or two constructors side by side, in one championship or across all of them. |

### Run the world

Everything you change happens in **Race control**, behind one button at the top right.

- **Season desk:** build the calendar, enter results, end a season with a preview of what will change, and re-open it if you need to.
- **Fast results entry:** type the car numbers in finishing order. Retirements, disqualifications, fastest lap and penalties go on the same screen.
- **Driver market:** a card per team with its seats. Sign, move or release drivers in place, with the free agents beside the board. Replacements for chosen rounds, reserves and loans are supported.
- **Carry the grid:** start a new season with last season's teams and line-ups in one step.
- **Newsdesk:** write posts, manage the papers and pin each paper's lead headline.
- **Data health:** what is missing, what contradicts itself, and a link to put each one right.
- **Bulk entry:** fill liveries, circuit details, lap counts and fastest laps across the whole record in one sitting.
- **Export:** a safe copy of the database, or every table as CSV in a zip.

### The rules engine

- **Points schemes per era**, with any season able to change a rule for itself.
- **Countback** for drivers level on points (most wins, then most seconds, and so on); drivers level on everything share the place.
- **Super wins**, fastest lap points and pole positions, each set per era and season.
- **Super Licence points** and **penalty points with bans**, from an editable offence catalogue.
- **Crown Championships** (both titles to one team in one season) recognised and marked.
- **Your own records respected.** Where a figure you recorded disagrees with what the results add up to, the app shows its own figure and flags the difference instead of hiding it.
- An optional **money layer** (budgets, salaries, sponsors, loans, prizes) stays switched off until you want it.

### Comfort

- **Quick to move around.** Pages swap in place without reloading, start loading when the pointer rests on a link, and a page already seen comes back at once.
- **Day and Night** themes, switched at the top right.
- **Search everything** with <kbd>/</kbd>: drivers, people, teams under every name they raced as, circuits, seasons and papers.
- **Arrow keys** step to the previous or next season or round.
- **A series switch** narrows lists, the timeline, the Hall of fame and the newsroom to one championship, and stays set as you move around.
- **Every championship has its own colour**, and the car pictures take that colour automatically.

## A quick tour

<table>
<tr>
<td width="50%"><img src="screenshots/championship.webp" alt="A championship page"><br>
<b>A championship.</b> Champions in their liveries, constructors and drivers season by season, circuits, records, eras and rules.</td>
<td width="50%"><img src="screenshots/season.webp" alt="A season page"><br>
<b>A season.</b> The results grid with podiums, fastest laps and retirements, followed by the draggable title fight.</td>
</tr>
<tr>
<td><img src="screenshots/paddock-career-night.webp" alt="The drivers list, career view, Night mode"><br>
<b>Paddock, career view.</b> Every driver against every year, in the colours of the team they drove for. Shown in Night.</td>
<td><img src="screenshots/driver.webp" alt="A driver profile"><br>
<b>A driver.</b> Figures, career strip, season by season, licence points and the news.</td>
</tr>
<tr>
<td><img src="screenshots/timeline.webp" alt="The timeline, seasons zoom"><br>
<b>Timeline.</b> Every season of every championship, with its champions, on one strip of years.</td>
<td><img src="screenshots/hall-of-fame.webp" alt="The Hall of fame"><br>
<b>Hall of fame.</b> The wall of champions and the records as plaques.</td>
</tr>
<tr>
<td><img src="screenshots/newsroom.webp" alt="The newsroom"><br>
<b>Newsroom.</b> One feed, a cover for each paper, and the names most mentioned.</td>
<td><img src="screenshots/driver-market.webp" alt="Race control, driver market"><br>
<b>Driver market.</b> Seats per team, free agents beside the board, arrivals and departures.</td>
</tr>
<tr>
<td colspan="2"><img src="screenshots/home-night.webp" alt="Home in Night mode"><br>
<b>Day and Night.</b> One look in two themes.</td>
</tr>
</table>

## Getting started

### Windows

1. Download `IFMA-v3.1-windows.zip` from the [latest release](https://github.com/howsamik/Forza-World/releases/latest) and unzip it anywhere.
2. Double-click **`IFMA.exe`**. Forza World opens in a window of its own.
3. Close the window when you are done. The app stops by itself shortly after.

Keep `IFMA.exe` and the `_internal` folder beside it together: the app runs from both. The window is Microsoft Edge in app mode, opened as a guest: it uses no Edge profile, signs in to nothing and keeps no browsing data. Every Windows 10 and 11 computer has Edge; where it is missing, your default browser opens the app instead.

Windows SmartScreen may warn that the app is unrecognised, because the exe is not signed. Click **More info**, then **Run anyway**.

The download comes with an **empty world**, ready for your first championship.

### Upgrading from an earlier version

Copy your existing `ifma.db` and your `uploads` folder beside the new `IFMA.exe`, in place of the empty ones, and start the app. On the first start it takes a snapshot of the file, then brings it up to date for the new version. Your results, people and teams stay as they were.

## Your first season

1. **Race control → The record → Championships:** create a championship, choose its league, car and colour.
2. **Add an era:** its points scheme and rules. Every season inside it inherits them.
3. **Add a season** to the era, then its **calendar** of circuits.
4. **Add constructors and drivers**, then fill each team's seats in the **Driver market**.
5. **Enter results** round by round: type the car numbers in finishing order.
6. **End the season** when the last round is in. The app shows exactly what will change before it does, and you can re-open the season later.

From then on the season page, the profiles, the timeline and the Hall of fame update themselves.

## Words the app uses

The app keeps a small, exact vocabulary. The app's own **Glossary** has every term.

| Term | Meaning |
|---|---|
| **Constructor** | A team's permanent identity, across every rename, takeover and series. |
| **Season entry** | One season of a constructor: that year's name, livery, engine, car and line-up. |
| **Era** | A run of seasons under one car, one points scheme and one set of rules. |
| **League** | The level a championship races at: Masterclass, Professional, Extra, 4th League, Experimental. |
| **Crown Championship** | Both titles, drivers' and constructors', won by one team in one season. Never just one title. |
| **Super win** | A win with the fastest lap, unless the season's rule says otherwise. |
| **Technical Director** | The senior engineer of a team, listed beside its CEO. |

## Your data is safe

- **Snapshots on every start.** A copy of `ifma.db` goes into `backups/`, and the newest twenty are kept. Snapshots you name yourself are never pruned.
- **Derived, not stored.** Standings, titles, records and careers are rebuilt from the results, so correcting a result corrects everything that follows from it.
- **Forms write only what you change.** Opening a form and saving it untouched leaves the database exactly as it was. Every form in the app is tested for this.
- **Big changes are previewed.** Ending a season or carrying a grid shows what will happen first, and can be undone.
- **One copy at a time.** Starting the app while it is open opens another window onto the running copy; a second copy never touches the same database.

## Versions

| Version | What changed |
|---|---|
| **3.1** | A window of its own, a quicker start, and pages that change in place instead of reloading. Pictures for 22 kinds of car. |
| 3.0 | World first: seven doors, a series switch, the Paddock, the Hall of fame, a real newsroom and Race control. |
| 2.0 | Designed again from nothing: a new look, Day and Night, hand-built forms. |
| 1.6 | The last of the original app that replaced the Excel workbook. |

Everything that changed, version by version, is in the [changelog](CHANGELOG.md). This repository starts with 3.1; earlier versions are not offered here.

## FAQ

**Does it need the internet?**
No. It runs entirely on your computer.

**Where is my data?**
In `ifma.db`, next to `IFMA.exe`, with the pictures you add in the `uploads` folder beside it. Copy both to back up or move your world.

**Can I use it for a game other than Forza?**
Yes. Nothing in the app depends on the game. Car pictures and circuit names are whatever you give them.

**Does it run on macOS or Linux?**
No. The download is for Windows 10 and 11.

**Can I run it next to an older version?**
Yes. Each version has its own port and its own folder with its own `ifma.db`.

**I opened the app and my world is gone.**
You almost certainly started a copy in another folder. Look for the `ifma.db` beside the copy you normally use. The `backups/` folder holds the last twenty snapshots.

## Credits

- Typeface: [Archivo](https://github.com/Omnibus-Type/Archivo) by The Archivo Project Authors (Omnibus-Type), under the SIL Open Font License (`_internal/static/fw/archivo-LICENSE.txt` in the download).
- Car pictures generated with ChatGPT.
- Built with [Flask](https://flask.palletsprojects.com/) and SQLite.

This repository holds the releases of Forza World. The source code is not published, and all rights are reserved.

Forza World is a fan project. It is not made, endorsed or supported by Microsoft, Turn 10 Studios or Playground Games; Forza is a trademark of Microsoft. Car and brand names belong to their owners.
