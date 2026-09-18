# Values that were not typed by hand — 2026-09-15

Some fields in `ifma.db` were filled by a script rather than by the user,
so that features which had nothing to work on could be seen working.
**This is fiction and it is in the real database.** It is recorded three
ways so it cannot quietly become history:

1. **In the data.** Every such value has a row in `data_note` naming the
   table, the row, the column, why, and the date.
2. **In the app.** `/health` → *Contradictions* → **"Invented values still
   in the database"** counts them, and links here.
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

**Still open: GP-Sprint season 1 belongs in year 0**, and sits in year 1.
See the note in the session record — the calendar is numbered from 1 and
fifteen queries order years by `id`, so a year 0 needs a decision first.

### Arbitrary — 566 values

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

## Replacing it with the real thing

Entering a real fastest lap over an invented one does **not** clear the
note — the app does not know you meant to correct it. Either:

- run `clear_arbitrary.py --apply` first, then enter the real ones; or
- delete the notes you have superseded:
  `DELETE FROM data_note WHERE table_name='race_result' AND row_id IN (…);`

`/health` keeps counting until the notes are gone, which is the point.
