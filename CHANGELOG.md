# Changelog

What changed in Forza World, newest first. The downloads are under [Releases](https://github.com/howsamik/Forza-World/releases).

## 3.1 (22 December 2026)

Forza World opens in a window of its own and feels like a program instead of a web page. Behind that: quicker pages, pictures for every kind of car, and a long list of repairs found by testing the whole app from the outside and from the inside.

**A window of its own.** No address bar, no tabs, no browser. It starts in about two seconds, remembers its size and Day or Night, and the app stops by itself once you close it. It uses the Microsoft Edge that comes with Windows, as a guest, so it signs in to nothing. Without Edge, your default browser opens instead.

**Quicker pages.** Pages change in place instead of loading from scratch, and pages you have seen are kept ready until something is saved.

**Cars and logos.** Twenty-two kinds of car, each with a picture that takes your championship's colour: single-seaters, a Le Mans hypercar, GT3 cars, Group B and modern rally cars, a trophy truck, a time attack car, a drift car and more. A championship, an era and a season can each have a car type or a picture of its own, and a championship can have a logo.

**Changing teams in mid-season.** A driver who races for two teams in one season now stands beneath both, with the points scored for each. For the title and a Crown Championship, the driver counts for the team they scored the most points for.

**Safer to work in.**

- Every form asks before you leave it with something typed and not saved.
- A results page left open from before a save no longer overwrites the round. It says so and keeps what you typed.
- "Edit results" opens the round you are looking at.
- A season's year far past the last one is refused, and so is a second season with the same number.
- Messages after a save appear where you are looking.
- Back never shows a page from before your last save.
- Undoing a driver replacement stops when it would leave results without a contract.
- A delete that is refused names what is in the way.
- A licence total includes the super wins on record, and every change to the rules or the points recounts it at once.

**Under the hood**

- 798 automated tests, up from 720. Every season's final table was compared before and after the repairs, and none changed.
- Far fewer questions to the database on the heavy pages.

**Known limitations**

- The window's title bar says "[Guest]". Edge adds that.
- Phone-sized screens have not been checked.
- The money layer (budgets, salaries, sponsors, loans) is still switched off by default.
- The download is for Windows 10 and 11 only.

## 3.0 (13 December 2026)

The biggest update since the app replaced the old Excel workbook. 3.0 is built around the whole world instead of one series: every page follows drivers, teams and engine makers across every championship they raced in, and a series switch narrows things down when you want just one.

**Seven doors.** Home, Championships, Paddock, Timeline, Hall of fame, Newsroom and Race control, with search on `/` from anywhere.

**Home and Championships.** A card per championship with its car, league and reigning champions; the timeline as a strip; the next rounds; the latest headlines. The leagues ladder is back, with drag and drop.

**Championship and season pages.** Champions of every season in their liveries, constructors and drivers season by season, eras and rules. A season page with the full results grid, a **title fight graph you drag round by round** with the standings following it, the grid with arrivals and departures, stewards, awards, the calendar and the season's news.

**Paddock.** One list for drivers, CEOs, Technical Directors, constructors, manufacturers and circuits: sortable figures, a nationality filter, and a career view with every season in the team's colours. New profile pages for constructors (lineages across renames and takeovers) and manufacturers (customers across every series).

**Timeline.** Every championship on one strip of years, banded by era, in two zooms, with a season overview on click.

**Hall of fame.** A dark room with a wall of champions and every record as a plaque: all time, single season, title margins and constructor podiums.

**Newsroom.** A real feed. Each paper has its own cover and colour, posts link the drivers and teams they name, and the most mentioned names sit beside the feed. Posts now also show on the pages of the drivers, teams and seasons they mention.

**Race control.** Everything you change, in one place:
- an Overview of what is running and what needs attention
- a **Driver market** that replaces the long contracts list: a card per team, seats changed in place, free agents beside the board, replacements for chosen rounds
- a **Newsdesk** for posts and papers, with pinned lead headlines
- the season desk, results entry, bulk entry, data health, export and tidier settings

**Compare.** Two drivers or two constructors side by side, now counting fastest laps, super wins, retirements and best finish.

**Look.** Calmer, with colour only where it means something: each championship has its own colour, and the car pictures take it automatically. Results use plain ink, grey and medals. Day and Night throughout.

## Before 3.0

- **2.0** (December 2026): designed again from nothing, with a new look, Day and Night, and forms built by hand.
- **1.6** (November 2026): the last of the original app that replaced the Excel workbook.
