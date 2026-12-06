# The data: what was imported, corrected and invented

Open this before correcting stored data, importing anything, inventing a value, or touching the newsroom's stories.

Moved here from `CLAUDE.md` on 2026-11-16, word for word unless a line says otherwise. The reasons are the point: each rule below was written after the thing it forbids had happened.

---

**Pictures attach to a championship or a season, never both.** One
`gallery_image` table with two nullable parents and a `CHECK
((championship_id IS NULL) <> (season_id IS NULL))`, so "exactly one
owner" is a property of the schema rather than a rule each route has to
remember. The timeline reads them as its wallpaper and falls back to the
drawn car blueprint, which is a finished state and not a degraded one.

**A category is not a masthead.** `news_category` says what a story is
about (transfer, record, scandal); `news_channel` says which magazine ran
it. They are independent, and `news_log` carries both. The imported stories
all have `category_tag = 'info'`, so `seed_channels.py` files them by
keywords in the description instead — the only signal that exists.

**The newsstand skips non-headlines.** The codex import once left 36 rows
whose description was a bare number, a stray `True`/`False`, a dangling
"Manufacturer points:" label or a circuit name — two results tables read
as stories. They were deleted on 2026-09-09 (copies in
`../IFMA-backups/2026-09-09-news/`), and `is_headline()` stays on the
newsstand as the guard, because otherwise a masthead leads with "374".

**The names in a story are read, not stored** (3.0, stage 5). The
Newsroom links every driver and constructor a story names by matching the
text against the names in the record when the page is drawn
(`fw_data._segments`, longest name first). Nothing is written to `news_log`:
a renamed team or a new driver is picked up by the next page, and a story
that spells a name its own way simply links nothing
(`docs/forza-world-2.md`, The Newsroom).

**The user's own records go in through `import_recorded.py`** (2026-11-16).
Three sources, each replaced whole on every run, in one transaction:

- `codex`: fastest-lap points per driver per *finished* Formula X season,
  read by `verify_codex.fx_fastest_lap_points`. A season still running is
  left to its rounds.
- `drivers`: the roster in `docs_data/drivers.json`, Formula X careers up to
  season 19. The roster's header names its columns in an order its rows do
  not follow; the rows carry, after podiums, licence points from Formula S,
  the licence total, fastest laps, retirements (checked against the
  retirement stories; review finding R15). `parse_drivers.py` follows the
  rows, and repairs the two rows that lost a space beside a separator
  (Samuel Dan's "15- 1st x32", Eric Villenueve's "0 -15"). "Nikolas Karkels"
  in the roster is Nicolas Karkels.
- `teams`: `docs_data/seasons.json`, wins, podiums and points per team per
  finished Formula X season. A name written differently from the season
  entry's is placed by the start of the name and listed in the report to be
  checked; a name that fits no entry, or two, is reported and left out.

The same run takes out every fastest lap logged as invented (`data_note`,
kind `arbitrary`, `race_result.fastest_lap`) and its note, then rebuilds
every total. The invented season summaries stay. Without `--apply` the whole
run happens on a temporary copy and only the report comes back; with it, a
labelled snapshot is taken first. A second run changes nothing.

**Sam's fastest laps go in round by round through `import_laps.py`**
(2026-12-05: "this is data I have, just not in the database yet"; yes to an
import, beside the manual tick on a round's results and the Workshop's
Bulk entry, Fastest laps). He sends a season's laps a round at a time; each
list is checked against the results, then kept in
`docs_data/source/fastest-laps.csv` (championship, season, round, the
driver's full name, a note). A row goes in only when its round is on the
calendar and not cancelled and the driver named has a result in it under
exactly that name; anything else is reported and left out. A round that
records someone else's lap is changed and the report names whom. It is
plan, preview, apply, record, undo: without `--apply` the whole run is on
a temporary copy; with it, a labelled snapshot first and an undo file
beside it (`ifma-<stamp>-undo-import-laps.json`), which `--undo FILE`
reads, as a dry run and then with `--apply`. Undo puts back each round's
holders and any note that called a lap invented, and leaves a round whose
lap was changed since as it is. The report lists every driver's and
constructor's points and place that move, the licence totals, the seasons
whose laps and super wins can now be counted, and the differences with
Sam's records that are settled, new or changed. Once a season's rounds all
record their lap, they decide its fastest-lap points; the codex's totals
are then only checked (`engine.fl_points_on_record`). Seasons 1 to 3 of
Formula X, run on a copy on 2026-12-05: one point moves (Elliot Higgins in
season 3, where the codex gives 21 laps for 20 rounds), no place, no
licence; 7 of the roster's fastest-lap differences settle, 2 appear.

**3D, the user's rulings on 2026-11-16, written the same day** behind the
snapshot `backups/ifma-20261116-175857-before-3d-dan-stories-alfa.db`, each
field with a `data_note` of kind `derived` naming its ruling: Samuel Dan's
win in Formula X season 5 round 3 restored (the round had no winner; the
teams' history, the roster and the codex's value table give him it); the 16
GP-Sprint season 2 and 3 stories moved to their seasons' years; "Alpha
Romeo" written as the real marque, Alfa Romeo, in its seven places. The
rest of 3D is gone over instance by instance: `specs/rulings-3d-instances.md`.
The shared places followed that evening, behind
`backups/ifma-20261116-201153-before-3d-shared-places.db`: the user placed the
two drivers in fourteen of them (each moved result carries a `data_note`), so
those rounds no longer follow the codex's points, which gave both the same.
**Freeroam** is a weather condition: the weather was not preset (the user,
2026-11-16; in the glossary).

**Invented data is written down, not remembered.** Some fields were
filled by a script so a feature had something to work on. Placeholder
data looks exactly like real data six months later, so every such value
gets a row in `data_note` — table, row, column, why, date — in one of two
kinds. `derived` was read off something the user already wrote (a
season's own rule sheet) and copied into the field the app reads;
`arbitrary` is fiction. `/health` counts the arbitrary ones under
"Invented values still in the database", in Loose ends, and names
`specs/arbitrary-data.md`; `clear_arbitrary.py --apply` puts every one
back. Anything that invents a value must log it the same way, or the
count lies. See `specs/arbitrary-data.md` for what is in there now.

**Correcting the user's own data: word boundaries, and know when to
stop.** The 2026-09-10 pass fixed six marque spellings (`Maseratti`,
`VolksWagen`, `Alpha Romeo`, `Infinity`, `KIA`, `Citroen`) and 31 rows of
prose across `news_log`, `franchise.history` and `championship`. Two
lessons. Every replacement is anchored with `\b`: the reported typo
"alot" matched only inside **Salot** — Leon Jean-Pierre Salot — and a
loose replace would have renamed a person. And check before believing a
report: "Vermilion" is spelled correctly, "tragical" is a real word, and
"Constructor's Championship" is grammatical; none were changed.

Staff nationality was first filled for 41 of 79, on two grounds only — the
person is an unambiguous real-world motorsport figure, or they share a
name with a driver already in this database, in which case the driver's
nationality is used because that is the user's own data. The other 38 were
invented characters, left unset at the time because naming their countries
would have been fiction. **The user has since set them: all 79 have had a
nationality since before 2026-09-18.** (This paragraph said "do not finish
them" until 2026-11-16, two months after they were finished.) The rule that
survives: do not fill a blank about the user's world with a guess.

An appointment's role may legitimately differ from the person's listed
role — an engineer made team principal. The staff profile now says
"also served as", rather than leaving two contradictory labels on one
screen. It is not a validation error.

## Replacing a driver entered by mistake (3.0 stage 7)

When a season's results name the wrong driver, Race control's "Replace a
driver" moves them to the right one for the whole season or for chosen rounds
(`docs/forza-world-2.md`, stage 7). It follows plan, preview, apply, record,
undo: the preview runs the real change in a savepoint; apply snapshots the
database first and records in `driver_replacement` every row it changed with
its value before; Undo restores each value still as the replacement left it.
It is the one correction of the record the app makes in bulk, and it changes
only what the preview listed: results, the contract, a lap record set in those
rounds, the season's recorded figures (whole season only) and the posts left
ticked.

A post's text changes only where it names the wrong driver in full, and the
possessive follows the new name: "Higgins'" for a name ending in s,
"Thayakaran's" otherwise (Sam, 2026-12-06: the common rule, not every rule of
English). When the right driver's own number is carried by another driver
in those rounds, their fallback number is used, or one is asked for and
kept on the driver; the undo takes a number it gave off again.
