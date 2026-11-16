# Your rulings for 3D, 2026-11-16

**Answered the same day.** 1: restore (written). 2: name every one and go
over them (answered one by one the same evening: 14 written behind
`backups/ifma-20261116-201153-before-3d-shared-places.db`; 2.9, 2.10 and 2.13
asked again). 3: yes (written). 4: name every one and check. 5: Freeroam is a
weather condition, the weather was not preset (in the glossary now); name
every one. 6: the real marque, Alfa Romeo (written). 7: name every one and
go over them. 8: write now; no version bump: 1.5 is out and boxed, 1.6 is
the version being built. The instances are in `specs/rulings-3d-instances.md`.
Written behind the snapshot `backups/ifma-20261116-175857-before-3d-dan-stories-alfa.db`.

Plan package 3D: the questions on Data health that only you can answer. For
each, what the database and your documents say, what I recommend, and what
it would change. Everything here was looked up or tried on a copy of
`ifma.db`; nothing has been written. Answer by number ("1 yes, 2 as
recommended, 4b no ...").

Data health today: 65 records disagree, 17 places are shared, 1 round has
no winner, 16 stories are dated early, 15 posts overlap.

---

## 1. Samuel Dan's missing win, Formula X season 5 round 3

The round has eleven results and no winner: eight retirements, then 2nd
(Matthew Stevens), 3rd (Andrew Merimen, Cyclone Fox) and 4th (John Macak).
Samuel Dan, Cyclone Fox's other driver that season, has no row in it at all.

| For the win | Against |
|---|---|
| The teams' history gives Cyclone Fox 2 wins and 5 podiums that season; the results give 1 and 4 | The codex's points table has the same hole, so no season total contains it |
| The roster gives Dan 32 career wins; the results give 31 | The roster gives Dan 80 podiums, which the results match today; with the win they would give 81 |
| The codex's driver-value table pays Dan 500,000 for race 3, what it pays for his race 1 win | |

**Tried on a copy:** Dan's season goes from 82 to 106 points and from 13th
to 6th; Derrxe, Yakushev, Csuz, Thomas, Elliot Higgins, Merimen and Stevens
each drop one place. No title changes. Cyclone Fox goes from 180 to 204
points, ahead of Raven Racing (203), which settles the typed 5th place in
that season. Four disagreements close, one opens (Dan's podiums).

**Recommendation: restore the win** (Dan, 1st, for Cyclone Fox). Three
sources for it, one against.

## 2. The 17 shared places

Your codex records each race as points per driver, not places. In each of
these rounds two drivers carry the same points and one place is empty, so
one of the two finished in the empty place. No document says which.
Neither choice changes a title in any of them.

| Round | Shared | Drivers | Empty | Changes a final place? |
|---|---|---|---|---|
| FX S2 R18 | 8th | Brychta Gonval, Richard Kantorak | 5th | no |
| FX S6 R10 | 8th | Chris Brownlee, Mark Gemers | 9th | no |
| FX S6 R20 | 8th | Matthew Stevens, Mateo Riccu | 9th | no |
| FX S6 R28 | 7th | Darius Kucej, Damian Walker | 6th | no |
| FX S10 R10 | 11th | Chris Brownlee, Ramon Pooken | 10th | no |
| FX S11 R10 | 5th | Darius Kucej, Joe Leech | 4th | if Leech: he and Kucej swap 6th/7th |
| FX S12 R10 | 8th | Ramon Pooken, Karim Ali | 7th | no |
| FX S14 R7 | 11th | Mark Gemers, Ramon Pooken | 12th | no |
| FX S15 R24 | 9th | Matthew Stevens, Elliot Higgins | 6th | if Stevens: he goes 5th to 3rd, Antonelli and Kucej drop one |
| FX S16 R10 | 12th | Joe Leech, Sukar Jaka | 13th | no |
| FX S16 R12 | 7th | Matthew Stevens, Oliver Bearman | 8th | if Stevens: he and Samuel Dan swap 11th/12th |
| FX S17 R4 | 6th | Lacy Sixth, Pascal Wehrlein | 7th | no |
| FX S18 R20 | 8th | Andrew Merimen, Oliver Bearman | 9th | no |
| FS S7 R9 | 7th | Max Goodspeed, Oliver Kollar | 5th | if Goodspeed: he and Kollar swap 16th/17th |
| FS S9 R4 | 10th | Logan Sargeant, Peter Ridzon | 11th | if Sargeant: he and Thayakaran swap 12th/13th |
| FS S10 R12 | 7th | Mate Raikönnen, Kalle Rovanperä | 8th | no |
| FS S10 R12 | 10th | Nick Andrew, Teo Ascari | 11th | no |

**Recommendation:** settle the ones you remember (name the driver who took
the empty place). Leave the rest as recorded: they match your codex, and
picking a driver by a rule would invent who was ahead, which the house rule
"a value nobody chose is not a value" forbids. They stay on Data health
until you rule (see question 7).

## 3. The 16 Formula S stories dated a year early

Stories #939 to #947 belong to GP-Sprint season 2 and #948 to #954 to
season 3. On 2026-09-15 you said those seasons ran in years 3 and 4, not 2
and 3, and the seasons were moved (`specs/arbitrary-data.md`). Their
stories were not, so they still read years 2 and 3. Your codex prints the
stories beside the season's leaderboard, with no date of their own.

**Recommendation: move the 16 stories to their season's year** (season 2's
to year 3, season 3's to year 4).

## 4. The 15 overlapping posts

**a. Ten are the same person in the same role at the same team, one post
inside another:** Anton Kuzsak (Velocity Racing CEO, Y2–Y3 inside Y1–Y4),
Charles Ascari (Formula Ferrari, Y1–Y2 inside Y1–Y4), Christian Horner
(RedBull, Y1–Y3 inside Y1–Y5), Fred Vasseur (AlphaTauri, two identical Y1
posts), Martin Masotti (Raven, Y11 inside Y7–Y16), Robert Kubica (Renault
Sport, Y11 inside Y10–Y17), Ross Brawn (House Lotus, Y11–Y12 and Y14–Y15
inside Y8–Y16), Samuel Dan (CycloneFox, Y1 inside Y1–Y9), Zak Brown (McLaren,
Y15 inside Y7–Y17).

**Recommendation: delete the inner post of each pair** and keep the longer
one, unless an inner post marks something (a second stint after leaving).

**b. Five are one person in two roles at once, CEO and engineer:** Henry
Vanderwell (Vanwall, Y5–Y7), and Ross Brawn four times (Everest Y1; House
Lotus, where his engineer post Y8–Y15 runs beside three CEO posts).

**Recommendation: allowed.** One person can run a team and engineer it.
Data health would then count only same-role overlaps.

## 5. The weather, written 25 ways

| Write it as | Now written |
|---|---|
| Clear | Clear (100) |
| Overcast | Overcast (39) |
| Cloudy | Cloudy (1) |
| Light rain | Light Rain (28), L. Rain (23), Light rain (2) |
| Heavy rain | Heavy Rain (15), H. Rain (13), Heavy rain (1) |
| Storm | Storm (15) |
| Gale | Gale (24) |
| Fog | Fog (14) |
| Sandstorm | Sandstorm (5) |
| Post-rain | Cloudy-Post (2), Cloudy PostR (2), Cloudy Post (2), and, if you agree, Clear PostR (1), Clear P-Rain (1) |
| Freeroam | Freeroam (15) |
| Clear, with the time of day moved to its own field | Clear - Dawn (6), Clear - Sunset (5), Clear - Eve (2), Clear / Evening (1), Clear - Night (1) |
| nothing: the round is marked cancelled | Canceled (1, the cancelled FX S6 R25) |

241 rounds have no weather and stay empty.

**Recommendation: apply the table.** Two sub-questions: (a) are "Clear
PostR" and "Clear P-Rain" post-rain like the cloudy ones (I think so)? (b)
is "Freeroam" a weather, or a kind of round that belongs elsewhere?

## 6. "Alpha Romeo"

One lineage, raced in Formula S seasons 8 to 11. Your codex writes the
team "Alpha Romeo" 26 times and "Alfa Romeo" twice; the manufacturer in the
app is "Alfa Romeo".

**Recommendation: keep "Alpha Romeo"** as the team's name in your world,
unless you meant the real marque.

## 7. The 65 records that disagree

| Lines | What they are | Recommendation |
|---|---|---|
| 4 | Settled by question 1 (Dan's wins, Cyclone Fox's S5 wins, podiums and place) | follow question 1 |
| 1 | Alpine's typed 5th over Lotus on 229 points each: countback agrees with the typed place (two wins to one) | my check is too strict; I fix it, no ruling needed |
| 1 | Lacy Sixth's podiums, 25 on record and 15 here: the roster's line carries Joe Leech's figures (6 wins, 25 podiums) | keep the app's |
| 2 | Vanwall's season 14, history 3 wins and 5 podiums, results 1 and 3: the history repeats its own season 13 line word for word | keep the app's |
| 2 | Formula X seasons 3 and 4: more codex fastest-lap points than rounds (21 in 20, 24 in 21). Their final tables still match the codex | keep the codex's (it decides those seasons' points) |
| 6 | Season 9 podiums (Lotus, Raven, Vanwall: one each) and Lotus's sixth win. No document explains them (headline #646 is about older races; see the next row) | your sheets, or keep the app's |
| 4 | Season 1 (Ferrari's points 194 to 192 and podiums, McLaren, AlphaTauri): the import placed an 18-point result by rank that the season's scale had no slot for; and headline #646, published in year 9, says a commission reviewing old races denied AlphaTauri 2 podiums and Richard Kantorak his only win | your sheets, or keep the app's |
| 2 | Season 13 Vanwall podiums (5 to 8), season 15 McLaren podiums (23 to 24) | your sheets, or keep the app's |
| 43 | Drivers' careers: wins (Jodie Higgins 51/53, Macak 44/45, Stevens 30/31, Ivanicova 18/19), podiums, retirements and fastest laps that differ by 1 to 4. No document explains them | keep the app's |

**Then the question that decides what a ruling does: when you rule "keep
the app's figure" on a line, should its "!" go?**

**Recommendation: yes.** A mark is an open question; a ruled line is
closed. It would leave the pages, stay listed on "Records that disagree"
under "Ruled", with your ruling and its date, and come back if either
figure later changes. The same would serve a shared place you decide to
leave as recorded.

## 8. When these land: 1.6.1?

Questions 1, 3, 4a, 5 and 6 change data; 4b and 7 change code. The data
can be written now, behind a snapshot. The code needs a rebuilt exe.

**Recommendation:** write the data as soon as you answer; cut 1.6.1 when
the code for 4b and 7 is done. That is a version bump, so 1.6 goes to you
as a zip and the folder becomes `IFMA v1.6.1`.

---

After 3D: round 3 of the plan's questions (the new look, section 7), then
Stage 4.
