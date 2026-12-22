## Forza World 3.1

Forza World now opens in a window of its own and feels like a program instead of a web page. Behind that: quicker pages, pictures for every kind of car, and a long list of repairs found by testing the whole app from the outside and from the inside.

### Download

**Windows:** download `IFMA-v3.1-windows.zip` below, unzip it and double-click `IFMA.exe`.
Windows may warn that the app is unrecognised because it is not signed: click **More info**, then **Run anyway**.
Keep `IFMA.exe` and the `_internal` folder together: the app needs both.

### Upgrading

From an earlier version: copy your `ifma.db` and your `uploads` folder beside the new `IFMA.exe`, in place of the empty ones, and start the app. The first start takes a snapshot of your database, then brings it up to date. Your results, people and teams stay as they were.

### What's new since 3.0

**A window of its own.** No address bar, no tabs, no browser. It starts in about two seconds, remembers its size and Day or Night, and the app stops by itself once you close it. It uses the Microsoft Edge that comes with Windows, as a guest, so it signs in to nothing. Without Edge, your default browser opens instead.

**Quicker pages.** Pages change in place instead of loading from scratch, and pages you have seen are kept ready until something is saved.

**Cars and logos.** Twenty-two kinds of car, each with a picture that takes your championship's colour: single-seaters, a Le Mans hypercar, GT3 cars, Group B and modern rally cars, a trophy truck, a time attack car, a drift car and more. A championship, an era and a season can each have a car type or a picture of its own, and a championship can have a logo.

**Changing teams in mid-season.** A driver who races for two teams in one season now stands beneath both, with the points scored for each. For the title and a Crown Championship, the driver counts for the team they scored the most points for.

### Safer to work in

- Every form asks before you leave it with something typed and not saved.
- A results page left open from before a save no longer overwrites the round. It says so and keeps what you typed.
- "Edit results" opens the round you are looking at.
- A season's year far past the last one is refused, and so is a second season with the same number.
- Messages after a save appear where you are looking.
- Back never shows a page from before your last save.
- Undoing a driver replacement stops when it would leave results without a contract.
- A delete that is refused names what is in the way.
- A licence total includes the super wins on record, and every change to the rules or the points recounts it at once.

### Under the hood

- 798 automated tests, up from 720. Every season's final table was compared before and after the repairs, and none changed.
- Far fewer questions to the database on the heavy pages.

### Known limitations

- The window's title bar says "[Guest]". Edge adds that.
- Phone-sized screens have not been checked.
- The money layer (budgets, salaries, sponsors, loans) is still switched off by default.
- The download is for Windows 10 and 11 only.
