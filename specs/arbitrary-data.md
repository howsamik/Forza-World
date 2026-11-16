# Values that were not typed by hand — 2026-09-15

Some fields in `ifma.db` were filled by a script rather than by the user,
so that features which had nothing to work on could be seen working.
**This is fiction and it is in the real database.** It is recorded three
ways so it cannot quietly become history:

1. **In the data.** Every such value has a row in `data_note` naming the
   table, the row, the column, why, and the date.
2. **In the app.** `/health` → *Loose ends* → **"Invented values still
   in the database"** counts them, and names this file.
3. **In one command.** `python clear_arbitrary.py --apply` puts every
   arbitrary value back and forgets it. Run it without `--apply` first;
   it lists what it would undo.

## Two kinds, and the difference matters

| kind | meaning | removed by default? |
|---|---|---|
| `derived` | Read off something **you already wrote** — a season's own rule sheet — and copied into the field the app reads. Transcription, not invention. | **No.** `--derived` also reverts these. |
| `arbitrary` | Invented so a feature had something to work on. | **Yes.** |

## What was written on 2026-09-15

### Derived — 18 values

`season.fl_points` on **Formula X seasons 2–18**.

Each of those seasons carries `Fastest lap points: On` in its own
`extra_rules` rule sheet, while `season.fl_points` — the column
`compute_standings` actually reads — was `0` on all 31 seasons. So the
fastest-lap point was written down as applying and was being scored as
worth nothing. Formula X S1 says `Off` and was already correct.

**Formula X S19** is the eighteenth: it has 24 real fastest laps, its
rule sheet says nothing either way, and the user confirmed on
2026-09-15 that S19 did award the point. That makes it a stated fact
rather than a guess, so it moved from `arbitrary` to `derived`.

This was a live scoring bug, not a cosmetic one. It changed **no
champion** in either standings — verified on a copy before writing — but
it moved the winning total on twelve Formula X seasons by 1–7 points.

### Derived — the GP-Sprint corrections (3 more)

Told by the user on 2026-09-15, and written over what was recorded:

- **GP-Sprint season 2 → year 3, season 3 → year 4.** They were recorded
  in years 2 and 3, as though the series ran continuously alongside
  Formula X. It did not: season 1 came *before* Formula X existed, then
  there was a gap while drivers were scarce, then seasons 2 and 3 back to
  back in years 3 and 4 before the series was abandoned.
- **Formula S season 5 → y12 Q3 – y13 Q2**, recorded as y12 Q1 – y13 Q4.

Also structural, and not in the ledger because it is not a field value:
Formula S gained a third era, **"Formula S - Early era" (seasons 4–5)** —
the revival that had to let established drivers in because there were not
enough rookies. All three eras now carry that history in their own rules
text.

~~**Still open: GP-Sprint season 1 belongs in year 0**~~ — settled: years
are stored from 1 and shown from 0 (`docs/model.md`), and nothing orders
years by `id` (the last two queries that did were fixed on 2026-11-16).

### Arbitrary — 566 values (31 left since 2026-11-16)

**2026-11-16: the 535 invented fastest laps are gone.** `import_recorded.py`
set them back to "no fastest lap" and deleted their notes, and put the
codex's fastest-lap points per driver per season in their place
(`docs/standings.md`, "Recorded figures"). The 31 season summaries below
are what remains. The lap paragraph below is kept as the record of what
was done on 2026-09-15.


- **`season.summary` on all 31 seasons.** Every season's summary was
  blank, so the timeline's hover card — the tethered panel that is the
  point of the Seasons lens — read "No summary written for this season
  yet." every time. The *facts* in each line are real, read off that
  season's own standings before anything was typed: champion, margin,
  win count, constructors' champion, round count, era. The *prose* is
  invented. No pronouns are used for any driver, because the database
  does not record how anyone refers to themselves and a name is always
  correct. Overwrite any of them on the season's edit form and delete
  the note.
- **`race_result.fastest_lap` on 535 rounds.** 536 of 560 rounds had no
  fastest lap, so "super win" counted 3 across twenty years while
  appearing on the championship hub, in the glossary and on every season
  page, and the Fastest Lapper award was empty on 30 of 31 seasons.

  One classified finisher per round was given the lap, picked as
  `finishers[(round_number - 1) % len(finishers)]` — deterministic, so a
  re-run picks the same driver, and spread across the finishing order
  rather than always the winner. The one round with no results at all
  (Formula X S20 has no calendar) was skipped.

  Effect: super wins went 3 → 54.

## What was written on 2026-09-17

### Derived — 42 manufacturer countries

`manufacturer.country`, a column added that day so the manufacturers list
could filter by country like every other list. Nothing in the imported
data carried a country, so the user said: *"Fill them by real-world
origin, unknown ask me."* That makes each value a fact the user stated
rather than something invented, which is why they are `derived` - and
`clear_arbitrary.py` leaves them alone unless it is given `--derived`.

**Origin, not today's owner.** MG, Lotus and Volvo are British, British
and Swedish, although all three are Chinese-owned now. Apollo is taken to
be Apollo Automobil, the German hypercar maker.

| country | manufacturers |
|---|---|
| Japan | Honda, Infiniti, Lexus, Mazda, Mitsubishi, Nissan, Subaru, Toyota, Yamaha |
| Germany | Apollo, Audi, BMW, Mercedes, Opel, Porsche, Volkswagen |
| United Kingdom | Aston Martin, Caterham, Cosworth, Jaguar, Lotus, MG, McLaren |
| Italy | Alfa Romeo, Ferrari, Fiat-Abarth, Lamborghini, Lancia, Maserati |
| France | Citroën, Peugeot, Renault |
| United States | Cadillac, Exomotive, Ford |
| South Korea | Hyundai, Kia |
| Sweden | Koenigsegg, Volvo |
| Austria | KTM |
| Denmark | Zenvo |
| Spain | Cupra |

Backed up first to
`backups/ifma-20260917-153844-before-manufacturer-countries.db`.

### Derived — the two IFMA marques (2 more)

Velocity-Technologies and Quadra are IFMA's own and have no real-world
origin, so they were put to the user, who chose on 2026-09-18 to give each
the country of the team it supplied: **Velocity-Technologies → Germany**
(Velocity Racing's in-house engine) and **Quadra → Japan** (the Quadra
team, its only customer).

**Unspecified stays empty** by the same decision: it is a placeholder
standing in for an unknown engine on 14 teams from 10 countries, so it has
no origin to record.

## What was written on 2026-09-18

### Derived — the 18 rule sheets, as era presets (167 values)

Formula X seasons 1–18 each carried a freeform rule sheet in the free
note. When eras became presets, the user asked for the rules to leave the
note and become the new switches, buttons and numbers. Each sheet is kept
word for word in [rule-sheets-2026-09-18.md](rule-sheets-2026-09-18.md),
and the database was backed up first
(`backups/ifma-20260918-121624-before-rule-sheets.db`).

**How a preset was chosen.** For every rule and every spec field, an era
takes the value most of its seasons' sheets give; a tie goes to the
earliest season. A season stores only where its sheet differs from that
— 95 era values and 20 season departures. Points scoring the same way,
over every season in the era. Nothing was invented: every value is a
sheet's own, and every one has a `derived` row in `data_note`.

**Translations, all stated by the user or by the sheet itself.**
"Brake systems" is ABS. "Big Crash DNF (100%)" is Damage DNF. "Braking
only", "Braking Only" and the typo "Breaking only" are one option. "Car
restrictions" splits at its " - " into engine configuration and forced
induction, kept in the sheet's own words (`NA`, `default TT`, `Race TT`,
`Race TT + AL`). `15'' wheels, 8 gears` is the disc size and the gearbox;
a gearbox of `-` or `~` is not recorded. "Generation" restates the era and
was dropped. Four values the user's options did not name, decided by the
user: **3-Round Elimination** qualifying (S5–S11) counts as *Full*;
**Partially-Fixed** weather (S2–S5) counts as *Fixed*; S1's **Fixed**
qualifying roll is *None*; S16's **Unlimited** races per day is left
unspecified.

**Stability Control** is not on the user's list of rules but every sheet
records it, so it was added to the catalogue as an ordinary rule — it can
be removed in Settings.

**One correction, made the same day.** GEN 1's gearbox first came out as
"8 gears" because the vote ignored S1 and S2's `-`. Counted properly the
era records none; S3 and S4 keep "8 gears" as their own
(`backups/ifma-20260918-121731-before-gearbox-fix.db`).

**What it changed, and what it did not.** Standings are identical in all
31 seasons. One switch moved: Formula X S20's fastest-lap point, which
was only the old column's default and now follows GEN 5's "Yes" — S20 has
no races, so no score moved. Every free note is now empty; anything a
sheet said that no rule holds would have stayed in it.

**Undoing it** is restoring the backup above. `clear_arbitrary.py
--derived` knows the rule tables, but the import also cleared values
that repeated their era, which that script cannot put back.

## Replacing it with the real thing

Entering a real fastest lap over an invented one does **not** clear the
note — the app does not know you meant to correct it. Either:

- run `clear_arbitrary.py --apply` first, then enter the real ones; or
- delete the notes you have superseded:
  `DELETE FROM data_note WHERE table_name='race_result' AND row_id IN (…);`

`/health` keeps counting until the notes are gone, which is the point.
