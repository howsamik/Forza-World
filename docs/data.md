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

**Invented data is written down, not remembered.** Some fields were
filled by a script so a feature had something to work on. Placeholder
data looks exactly like real data six months later, so every such value
gets a row in `data_note` — table, row, column, why, date — in one of two
kinds. `derived` was read off something the user already wrote (a
season's own rule sheet) and copied into the field the app reads;
`arbitrary` is fiction. `/health` counts the arbitrary ones under
"Invented values still in the database" and links to
`specs/arbitrary-data.md`; `clear_arbitrary.py --apply` puts every one
back. Anything that invents a value must log it the same way, or the
count lies. See `specs/arbitrary-data.md` for what is in there now.

**Correcting the user's own data: word boundaries, and know when to
stop.** The 2026-09-10 pass fixed six marque spellings (`Maseratti`,
`VolksWagen`, `Alpha Romeo`, `Infinity`, `KIA`, `Citroen`) and 31 rows of
prose across `news_log`, `franchise.history` and `championship`. Two
lessons. Every replacement is anchored with ``: the reported typo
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
