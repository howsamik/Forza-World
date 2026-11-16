# Penalties and bans

Open this before touching penalty points, the catalogue of offences, thresholds or bans.

Moved here from `CLAUDE.md` on 2026-11-16, word for word unless a line says otherwise. The reasons are the point: each rule below was written after the thing it forbids had happened.

---

**Penalty points are a tally, not a deduction.** `race_result.penalty`
is the reason in free text; `race_result.penalty_pts` is the number the
table totals. They sit in their own column beside the fastest-lap points
and change nobody's championship points, because nothing in the recorded
history says they ever did. Both columns appear only when the season
switches them on.

**A penalty is a catalogue entry, and the points follow from it.** A
penalty used to be free text with a number typed beside it, which lets
one offence be worth two points in one round and three in the next with
nothing to say which was meant. `penalty_kind` is the list the user
writes — name, points, description, archivable — and a result names one
through `race_result.penalty_kind_id`. `race_result.penalty` survives as
a free-text note for the circumstances.

`race_result.penalty_pts` is a **snapshot**, taken when the result is
saved, not a lookup through the catalogue. Editing a tariff must not
rewrite a season that has already been raced — a raced season is a
record, not a query — and the settings card says so in as many words.
The entry grid still lets the number be typed over for a one-off that
differs from the tariff; whatever is in the field is what is stored.

**`season.penalty_threshold` bans, and the ban is reported rather than
enforced.** Reach the threshold during a season and you miss the next
season *of that championship*: `season_neighbours()` finds the next
season that EXISTS, not the next number, so a gap in the numbering
cannot swallow a ban or serve it twice. `season_bans()` is who this
season bans; `season_ban_list()` is who is banned from it;
`banned_but_racing()` is the overlap with who actually holds a contract,
which the season page says in a banner and `/health` counts. Nothing
refuses to save a contract: the app declining a signing because of a
threshold typed last month is a worse afternoon than a line of text that
can be read and overruled. A season with no threshold still tallies
penalties, it just never bans.

**In an era whose penalty points last a year, the tally is a ledger, not a
season total.** `era.penalty_rolling` is the era's own switch - not a
catalogue rule, because it joins the era's seasons together and so no single
season can depart from it - and `penalty_ledger(season_id)` is the one place
that knows what it means. A point earned in round q of the season before
counts in this season through round `min(q, rounds)` and is gone after it
(the user's examples: S19 R7 expires in S20 before round 8; S16 R24 with a
20-round S17 expires after S17's final round), so it never outlives the
season after its own. `live` is what stands going into the NEXT round, and
nothing carried stands in a finished season.

**Reaching the threshold wipes the points when THAT SEASON ENDS, and each
threshold reached is one season's ban** - the user's rule, 2026-10-05: "the
driver always finishes the season ... but can't race the next", and reaching
it more than once bans for "the exact amount of seasons as the amount of
reached thresholds". Nothing is wiped mid-season, so the standing total
keeps mounting and the second threshold is at twice the first: `bans` is the
most thresholds the standing total has held (`standing // threshold`) at any
round where the driver was GIVEN points - given, because a ban is earned,
not inherited. The wipe is that a driver with `bans` in the season before
carries nothing in; the ledger reads the previous season's ledger for it, so
it holds down a run of seasons. `season_bans()` gives `seasons` (the ban's
length), `misses_all` (the seasons missed, as far as they exist) and
`misses` (the first); `season_ban_list()` looks back as many seasons as a
ban can run and says which season of it is being `serving`. The ban's length
is the ban rule, not part of the option: it counts the same in an era that
wipes points every season. With the switch off the ledger is otherwise the
season's own tally. `season_penalty_tally()` stays
"this season's own offences"; anything that asks "is he over the limit" or
"what stands against him" reads the ledger. It is cached in `g` and dropped
by `invalidate_standings()`.
