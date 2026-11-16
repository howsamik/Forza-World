# IFMA — MASTER DATA CODEX

**International Forza Motorsports Association — complete consolidated dataset**

Compiled 04 September 2026 · **Formula X Season 19 and Formula S Season 11 results added 05 September 2026**. This single file contains *every* data point from all four source files, merged and organised. It is the authoritative offline record of the IFMA universe and is designed to be readable by both humans and AI assistants.

## Source manifest

| # | Source file | What it contributes |
|---|---|---|
| 1 | `International_Forza_Motorsports_Assotiation.xlsx` | Racing Central (championship & manufacturer hierarchy), Formula X team stats, driver stats, circuits, regulations, news/lore, Formula S |
| 2 | `FormulaX_-_only_race_seasons.xlsx` | Season 1–19 race-by-race driver values/earnings, per-race points, constructor standings |
| 3 | `Formula_XS_-_teams_history.docx` | Full team narratives + 207 per-team-per-season records (CEO, engineer, drivers, engine, car, results) |
| 4 | `Formula_XS_-_drivers__history.docx` | Driver line-ups per team per season, S1–S20 |

## Reading notes

- Tables preserve the original spreadsheet column letters where no header existed, so any value can be traced back to its exact source cell.
- Backtick flags such as `DNF`, `MVD`, `DisQ`, `DNQ`, `SavedMVD` were encoded as **cell fill colours** in the original spreadsheets. They have been decoded into text here so nothing is lost when the colour formatting is stripped.
- Status legends changed between seasons (e.g. purple meant *DisQ* in Season 1, *DNS* in Season 10, *DNQ* in Season 17). Each season's legend was read from that season's own sheet, so the flags are season-accurate.
- Blank separator columns and rows from the originals have been dropped; no values were.
- **Season 19 of Formula X is complete as of this revision.** Race results were supplied as finishing positions and converted with the championship scale 25/18/15/12/10/8/6/5/4/3/2/1, plus 1 point per fastest lap. A `FL` suffix in the Season 19 race grid marks the fastest lap of that race; a win carrying `FL` is a Super Win. All derived figures — championship and constructor totals, quarter/half/three-quarter splits, career wins, podiums, fastest laps, Crown Championships and circuit lap records — were recomputed from that grid and reconciled against the Season 19 news board.
- **Season 11 of Formula S is complete as of this revision.** That grid was supplied as points already awarded on the 25/18/15/12/10/8/6/5/4/3/2/1 scale. Constructor standings, the driver leaderboard, engine-manufacturer totals, team accomplishment records, strikes and per-driver Formula S career records were recomputed from it. Round 4 at Mulegé classified only nine finishers (twelve starters, three retirements), so no points were awarded for P10–P12 in that race — this is correct, not a gap in the data.
- **Racing Central Champion Points were brought up to date in this revision.** The table was current only through Formula X Season 17 and Formula S Season 10, so Formula X Seasons 18 and 19 and Formula S Season 11 were all added. Points follow the Masterclass League scale in Part I (1st 100, 2nd 60, 3rd 40, 4th 25, 5th 20, 6th 15, 7th 12, 8th 10, 9th 5, 10th 2, 11th 1, 12th 0), with a Crown Championship overriding the position award at 150; Formula S uses its own independent scale (1st 10, 2nd 6, 3rd 2). The method was validated against the untouched history — it reproduces Ferrari's 922 and McLaren's 890 exactly.
- **Known inconsistency, carried forward, not introduced here:** Yamaha's Champion Points differ between the two places they are recorded — the horizontal row in Part I Block 2 and the ranked list in Block 6 — by 10 points (65 vs 75 after this update, 40 vs 50 before it). Both were incremented correctly from their own base; which base is right needs a ruling.

---

## Table of contents

- **Part I** — Racing Central: championships, categories, manufacturers
- **Part II** — Formula X: regulations, circuits, driver stats, team stats
- **Part III** — Formula X: news & lore archive
- **Part IV** — Formula S
- **Part V** — Season-by-season race data (Seasons 1–19)
- **Part VI** — Team histories: narratives & per-season records
- **Part VII** — Driver line-ups by season

---

# Part I — Racing Central

### Racing Central — championships, categories & manufacturers

_The master hierarchy: every championship, every racing category, and the manufacturer/car roster for each._

> Source grid: 115 rows x 90 cols - 8 data block(s).


**Block 1 — sheet rows 1–29**

| A | D | G | J | M | P | S | V | W | Y | Z | AB | AC | AE | AF | AH | AI | AK | AL |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Formula X & Formula S | Endurance racing categories: |  |  |  |  |  | Rally and Other Categories: |  |  |  |  |  |  |  |  |  |  |  |
|  | Hypercars: | GTM: | GTO: | GTS: | HyperE: | SuperE: | RallyWorld1 |  | RallyWorld2 |  | RallyWorld3 |  | Rally Raid |  | SpeedBoats |  | Extreme E |  |
| HW - Badtotheblade X999 | Apollo - IE | Aston Martin - Vulcan AMR Pro | Acura - NSX | Alpine - A110 | Automobili Pininfarina - Battista | Audi - RS e-tron | Rally Monsters category |  | Retro Rally Category |  | Classic Rally Category |  | Custom |  | Custom |  | Extreme E manufacturer |  |
| HW - Badtotheblade S2998 | Aston Martin - Valkyrie AMR Pro, Valhalla | BMW - M8 GTE | Alfa Romeo - 8C | Alfa Romeo - 4C | Lotus - Evija | BMW - i4 eDrive40 | Audi | Sport Quattro S1 | Audi | Sport Quattro | Abarth | Fiat 131 | Alumicraft | Trick Truck #6165 | Alumicraft | Class 10 Race Car | Extreme E | Odyssey 21 |
|  | Czinger - 21C | Brabham - BT62 | Ascari - KZ1R | Aston Martin - Vantage S | NIO - EP9 | Cupra - Urban Rebel | Exomotive | Exocet Offroad | Citroen | BX4TC | Alpine | A110 1600S | Ford | Ranger T6 |  |  |  |  |
|  | Ferrari - FXX K, FXX k Evo, La Ferrari | Cadillac - #3 | Aston Martin - Vantage, Vantage GT12, Vanquish | Audi - TTRS '20 | Raesr - Taychon Speed | Ford - Mustang Mach-E | Ford | Racing Puma FE | Ford | Escort RS | Ford | GT70 |  | Rockstar F-150 #11 |  |  |  |  |
|  | Ford - GTLM | Chevrolet - #3 | ATS - GT | Cadillac - CTS-V | Rimac - Nevera | Hyundai - N Vision 74 |  | M-Sport Fiesta RS |  | Racing Puma |  | Escort RS1600 | Honda | Ridgeline Baja |  |  |  |  |
|  | Gordon Murray - T50 | Ferrari - #62, #25 | Audi - R8 | Ferrari - 360 Challenge Stradale |  | Italdesign - Davinci |  | Focus RS #4 | Lancia | Delta S4 |  | Escort RS1800 | Jimco | Fastball Racing Spec #240 |  |  |  |  |
|  | Henessy - Venom F5 | Ford - #25 | BMW - M8 | Ford - Mustang GT 24, Darkhorse |  | Kia - EV6 GT |  | RS200 Evo |  | Delta HF |  | Escort MK1 | Local Motors | Rally Fighter |  |  |  |  |
|  | Italdesign - Zerouno | Hyundai - #98 Elantra N | Cadillac - CT4, CT5 | Honda - Civic Type R 18 |  | Lucid - Air Sapphire |  | Rahal Letterman LR Fiesta #14 |  | 037 Stradale |  | Escort MK2 | Mini | X-Raid JCWorks Buggy |  |  |  |  |
|  | Jaguar - CX75 | Lamborghini - #63 | Corvette - ERay, Z06 | Hyundai - Veloster N |  | Porsche - Mission R, Taycan Turbo S | Forsberg R | Nissan Safari 370Z | Mazda | 323 GT-R | Lancia | Strator HF Stradale |  | XRaid All4 Racing Countryman |  |  |  |  |
|  | Koenigsegg - 1:1, Agera RS, Regera, Jesko | Lexus - #14 | Dodge - Viper ACR '16 | Infinity - Q60 |  | XPeng - P7 | Honda | Civic Coupe '16 | Mitsubishi | Evo III | Mini | Cooper S | Nissan | Pickup #24 |  |  |  |  |
|  | KTM - Xbow GT2 | Lynk & Co. - #100 | Ferrari - 488, 296 GTB, SF90 | Jaguar - XKR-S GT |  |  | Hoonigan | Escort RS Cosworth V2 |  | Evo VI | Renault | 8 Gordini | Porsche | Macan LPR |  |  |  |  |
|  | Lamborghini - SCV12, Veneno, SVJ, Centenatio | Mazda - RX-8 #99 | Ford - GT '17 | Lamborghini - Galardo Sypder |  |  |  | Escort Cosworth Group A |  | Galant VR-4 | Volvo | 242 Turbo Evolution | RJ Anderson | Polaris RZR-Rockstar #37 |  |  |  |  |
|  | Maserati - MC12 | McLaren - 620R | Infinity - Q60 | Lancia - 037 |  |  |  | Escort RS1800 | Nissan | Pulsar GTI-R |  |  |  | Polaris Pro-4 Truck #37 |  |  |  |  |
|  | McLaren - Senna, Sabre, Speedtail | Mercedes - GT3 | Jaguar - F-Type R | Lexus - RCF Track Edition |  |  |  | Focus RS RX (Gym9) | Peugeot | 205 Turbo 16 |  |  | Toyota | T100 #1 |  |  |  |  |
|  | Mercedes - AMG One | MG - #20 | KTM - Xbow GT4 | Lotus - Exige Cup 430 |  |  |  | Focus RS RX (Gym10) | Renault | 5 Turbo |  |  |  |  |  |  |  |  |
|  | Mosler - MT900 GT3 | Mitsubishi - #1 | Lamborghini - Revuelto, Huracan STO, Evo | Lynk & Co. - Cyan 03 |  |  |  | RS200 Evolution | Subaru | Legacy RS |  |  |  |  |  |  |  |  |
|  | Pagani - Huayra R, Zonda R | Nissan - Ultimaniac | Lexus - LFA, LC500, RCF | Maserati - Gran Turismo S |  |  | MG | Metro 6R4 |  | Impreza 22B |  |  |  |  |  |  |  |  |
|  | Porsche - 918 Spyder | Porsche - #70, 911 GT3R, 911 RSR, GT3 R '23 | Lotus - Emira | Mazda - RX8 |  |  | Opel | Manta 400 | Toyota | Cellica ST185 |  |  |  |  |  |  |  |  |
|  | Radical - RXC Turbo |  | Maserati - Grand Turismo S | Mercedes - SL 65 Black series |  |  | Peugeot | 207 Super 2000 |  | Cellica ST205 |  |  |  |  |  |  |  |  |
|  | Saleen - S7 LM |  | McLaren - P1, 650 coupe, 720S | MG - MG7 |  |  | Porsche | Rothsport Racing 911 #65 |  |  |  |  |  |  |  |  |  |  |
|  | GTA - Spano |  | Mercedes - GT Black | Nissan - Z Nismo |  |  |  | Prodrive Rally Raid 959 #185 |  |  |  |  |  |  |  |  |  |  |
|  | Ultima - Evolution |  | MG - MG6 XPower | Porsche - Cayman GTS |  |  |  | 911 Rallye |  |  |  |  |  |  |  |  |  |  |
|  | Lykan - Hypersport |  | Nissan - GTR R35 Nismo | Renault - Clio RS |  |  | Subaru | WRX STI ARX |  |  |  |  |  |  |  |  |  |  |
|  | Zenvo - TSRS |  | Porsche - GT3 RS '23, Carrera GT | Subaru - BRZ |  |  | VolksWagen | Andretti Beatle #34 |  |  |  |  |  |  |  |  |  |  |
|  |  |  | Saleen - S1 | Toyota - GT86 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  |  | Toyota - GR Supra | TVR - Griffith |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  |  | TVR - Cerbera Speed |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |


**Block 2 — sheet rows 33–39**

| Manufacturer: | Alpha Romeo | Apollo | Aston Martin | Audi | BMW | Cadillac | Caterham | Citroen | Cosworth | Cupra | Exomotive | Ferrari | Fiat-Abarth | Ford | Honda | Hyundai | Infinity | Jaguar | KIA | Koenigsegg | KTM | Lamborghini | Lancia | Lexus | Lotus | Maseratti | Mazda | McLaren | Mercedes | MG | Mitsubishi | Nissan | Opel | Peugeot | Porsche | Quadra | Renault | Subaru | Toyota | Velocity-Technologies | VolksWagen | Volvo | W Motors | Yamaha | Zenvo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Origin: | Italy | Italy | Great Britain | Germany | Germany | USA | Great Britain | France | Great Britain | Spain |  | Italy | Italy | USA | Japan | South Korea | Japan | Great Britain | South Korea | Sweden | Austria | Italy | Italy | Japan | Great Britain | Italy | Japan | Great Britain | Germany | Great Britain | Japan | Japan | Germany | France | Germany | USA | France | Japan | Japan | Netherlands | Germany | Sweden | United Arab Emirates | Japan | Denmark |
| Budget: | 10000000 | 10000000 | 442000000 | 231000000 | 208000000 | 24000000 | -4000000 | 10000000 | 2000000 | 190000000 | 10000000 | 917000000 | 10000000 | 68000000 | 564000000 | 10000000 | 63000000 | 22000000 | 10000000 | 10000000 | 18000000 | 489000000 | 26000000 | 111000000 | 621000000 | 30000000 | 107000000 | 990000000 | 55000000 | 10000000 | 36000000 | 71000000 | 10000000 | 10000000 | 456000000 | 10000000 | 173000000 | 110000000 | 131000000 | 386000000 | 21000000 | 10000000 | 10000000 | 43000000 | 10000000 |
| Manuf. Sign-Fee: | 100000 | 100000 | 3000000 | 2000000 | 2300000 | 200000 | 100000 | 100000 | 100000 | 1600000 | 100000 | 9200000 | 100000 | 400000 | 5900000 | 100000 | 400000 | 200000 | 100000 | 100000 | 100000 | 4200000 | 100000 | 800000 | 5900000 | 200000 | 900000 | 8300000 | 500000 | 100000 | 200000 | 700000 | 100000 | 100000 | 3500000 | 100000 | 1800000 | 1000000 | 1100000 | 3600000 | 100000 | 100000 | 100000 | 500000 | 100000 |
| Champion Points: | 0 | 0 | 340 | 230 | 253 | 28 | 6 | 0 | 210 | 161 | 0 | 1132 | 0 | 46 | 607 | 0 | 42 | 36 | 0 | 0 | 10 | 417 | 11 | 98 | 550 | 18 | 106 | 890 | 132 | 0 | 24 | 76 | 0 | 0 | 487 | 0 | 231 | 95 | 126 | 360 | 7 | 0 | 0 | 65 | 0 |
| Competes in: (Currently) |  |  | Formula X | Formula X | Formula X |  | Formula S |  | Formula X |  |  | Formula X |  | Formula S |  |  |  |  |  |  |  |  |  | Le Monde Horizon - Ultra Cup | Formula X |  | Formula S | Formula X | Formula X |  | Le Monde Horizon - Ultra Cup | Formula S |  |  | Formula X |  |  |  |  |  |  |  |  | Formula X |  |
|  |  |  |  |  |  |  |  |  |  |  |  | Le Monde Horizon - Ultra Cup |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Le Monde Horizon - Ultra Cup |  | Le Monde Horizon - Ultra Cup |  |  |  |  |  | Le Monde Horizon - Ultra Cup |  |  |  |  |  |  |  |  |  |  |


**Block 3 — sheet rows 44–45**

| Trophies: | 🥈🥈🥉🥉 (FX) | 🥇🥇 (RetroRally) | 🏅 (FX) | 🥇 (FX) | 🏅🏅🏅🥇🥈🥈🥉🥉 (FX) | 🏅🏅🥇🥈🥈🥉 (FX) | 🥇🥇🥈🥉 (FX) | 🏅🥈🥈🥈🥉🥉🥉 (FX) | 🏅🏅🥈🥈🥈🥈🥉🥉🥉🥉🥉🥉 (FX) | 🥈 (LMH UC) | 🥉 (RetroRally) | 🏅🥇🥈🥈 (FX) | 🥉🥉 (RetroRally) | 🥇🥈 (RetroRally) | 🏅🥈🥈🥉 (FX) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|  |  |  |  |  | 🥉 (LMH UC) |  |  |  |  |  |  | 🏆 (LMH Ultra Cup) |  |  |  |


**Block 4 — sheet rows 50–50**

| Most Succesful Drivers: | Matus800 (4x FX WDC) | Adaqxdd (LMH UC - 2nd) | GeekBoy (LMH UC winner) |
|---|---|---|---|


**Block 5 — sheet rows 56–57**

| Competed in: (past) | RetroRally | Formula S | Formula X | Formula X | RetroRally | Formula X | Formula X | Formula X | Formula X | Formula X | RetroRally | Formula X | Formula X | Formula X | RetroRally | RetroRally | RetroRally | RetroRally | Formula X | Formula X | Formula X | Formula S |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|  |  |  | Formula S |  | Formula X | RetroRally |  |  |  |  |  |  | Formulal S | RetroRally |  |  | Formula X |  | RetroRally |  |  |  |


**Block 6 — sheet rows 63–109**

| 1 | 1132 | Ferrari | MANUFACTURER VALUE CALCULATIONS: | G | H | I | J | K | 💎 - The Stellar Ring |
|---|---|---|---|---|---|---|---|---|---|
| 2 | 890 | McLaren | Special Prizes |  |  |  |  |  | 👑 - Solar Crown |
| 3 | 607 | Honda | The Stellar Ring |  | + 210mil. |  | 400 Champion pts. | (pts. override) (money added) | 🏆 - UltraCup |
| 4 | 550 | Lotus | The Solar Crown |  | + 60mil. |  | 150 Champion pts. |  | 📀 - Golden Plaque de Horizon |
| 5 | 487 | Porsche | Crown Championship |  | + 60mil. |  | 150 Champion pts. |  | 🏅 - Crown Championship / LUTH Crown |
| 6 | 417 | Lamborghini | LUTH Golden Plaque |  | + 90mil. |  | 200 Champion pts. |  | 🥇 - 1st Place |
| 7 | 360 | Velocity-Technologies | The Celestial Medal |  | + 30mil. |  | 100 Champion pts. |  | 🥈 - 2nd Place |
| 8 | 340 | Aston Martin | Le Monde Horizon Ultra Cup |  | + 30mil. |  | 80 Champion pts. |  | 🥉 - 3rd Place |
| 9 | 253 | BMW | Masterclass League |  | Proffesional League |  | Extra League |  |  |
| 10 | 231 | Renault | 1st | 90mil. | 1st | 50mil. | 1st | 30mil. |  |
| 11 | 230 | Audi | 2nd | 70mil. | 2nd | 40mil. | 2nd | 22mil. |  |
| 12 | 210 | Cosworth | 3rd | 60mil. | 3rd | 30mil. | 3rd | 17mil. |  |
| 13 | 161 | Cupra | 4th | 40mil. | 4th | 20mil. | 4th | 12mil. |  |
| 14 | 132 | Mercedes | 5th | 30mil. | 5th | 15mil. | 5th | 10mil. |  |
| 15 | 126 | Toyota | 6th | 20mil. | 6th | 10mil. | 6th | 8mil. |  |
| 16 | 106 | Mazda | 7th | 12mil | 7th | 8mil. | 7th | 6mil. |  |
| 17 | 98 | Lexus | 8th | 8mil. | 8th | 6mil. | 8th | 5mil. |  |
| 18 | 95 | Subaru | 9th | 6mil. | 9th | 5mil. | 9th | 4mil. |  |
| 19 | 76 | Nissan | 10th | 3mil. | 10th | 3mil. | 10th | 2mil. |  |
| 20 | 75 | Yamaha | 11th | 1mil. | 11th | 2mil. | 11th | 1.5mil. |  |
| 21 | 46 | Ford | 12th | --- | 12th | 1mil. | 12th | 1mil. |  |
| 22 | 42 | Infinity | 13th | --- | 13th | 0mil. | 13th | 0.5mil |  |
| 23 | 36 | Jaguar | 14th | --- | 14th | --- | 14th | 0.2mil. |  |
| 24 | 28 | Cadillac | 15th | --- | 15th | --- | 15th | 0mil. |  |
| 25 | 24 | Mitsubishi | Champion Points |  | Champion Points |  | Champion Points |  |  |
| 26 | 18 | Maserati | 1st | 100 | 1st | 50 | 1st | 30 |  |
| 27 | 11 | Lancia | 2nd | 60 | 2nd | 35 | 2nd | 25 |  |
| 28 | 10 | KTM | 3rd | 40 | 3rd | 25 | 3rd | 20 |  |
| 29 | 7 | Volkswagen | 4th | 25 | 4th | 18 | 4th | 12 |  |
| 30 | 6 | Caterham | 5th | 20 | 5th | 15 | 5th | 10 |  |
| 31 | 0 | Alpha Romeo | 6th | 15 | 6th | 10 | 6th | 8 |  |
| 32 | 0 | Apollo | 7th | 12 | 7th | 8 | 7th | 5 |  |
| 33 | 0 | Citroen | 8th | 10 | 8th | 5 | 8th | 3 |  |
| 34 | 0 | Fiat-Abarth | 9th | 5 | 9th | 3 | 9th | 2 |  |
| 35 | 0 | Hyundai-Genesis | 10th | 2 | 10th | 1 | 10th | 1 |  |
| 36 | 0 | KIA | 11th | 1 | 11th | 0 | 11th | 0 |  |
| 37 | 0 | Koenigsegg | 12th | 0 | 12th | --- | 12th | --- |  |
| 38 | 0 | MG | 13th | --- | 13th | --- | 13th | --- |  |
| 39 | 0 | Opel | 14th | --- | 14th | --- | 14th | --- |  |
| 40 | 0 | Peugeot | 15th | --- | 15th | --- | 15th | --- |  |
| 41 | 0 | Quadra | Racing Categories: |  | Racing Categories: |  | Racing Categories: |  |  |
| 42 | 0 | Volvo | Formula X |  | Le Monde Horizon |  | Rally Trials |  |  |
| 43 | 0 | W Motors | Le Monde Horizon FULL |  | Rally World |  | SuperKarts |  |  |
| 44 | 0 | Exomotive | Le Ultimate Tour de Horizon |  | Formula S (independant scoring) |  | SpeedBoat Championship |  |  |
| 45 | 0 |  | The Goliath 50 |  | Extreme E |  | Le Monde Horizon: GTS |  |  |
| 46 | 0 |  |  |  | The Celestial Race |  | Le Monde Horizon: Open |  |  |
|  | Champion Pts: | Manufacturers: |  |  | The Grand Sprint |  |  |  |  |


**Block 7 — sheet rows 111–113**

| 1st Joining fee: 10mil. | 1st Joining fee: 7mil. | 1st Joining fee: 5mil. |
|---|---|---|
| Present manuf. New Gen entry fee: 5mil. | Present manuf. New Gen entry fee: 4mil. | Present manuf. New Gen entry fee: 3mil. |
| Returning manuf. entry fee: 8mil. | Returning manuf. New Gen entry fee: 6mil. | Returning manuf. New Gen entry fee: 4mil. |


**Block 8 — sheet rows 115–115**

| Mid-Gen Entry fee: 3mil. | Mid-Gen Entry fee: 2mil. | Mid-Gen Entry fee: 1mil. |
|---|---|---|


---

# Part II — Formula X reference data

### Formula X — regulations & rules by season

_Per-season ruleset: difficulty, assists, damage model, tyres, car spec, generation, plus reference car specs._

> Source grid: 40 rows x 40 cols - 2 data block(s).


**Block 1 — sheet rows 1–22**

| Regulation Rules: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Difficulty: | Unbeatable | Unbeatable | Unbeatable | Unbeatable | Unbeatable | Unbeatable | Unbeatable | Unbeatable | Unbeatable | Unbeatable | Unbeatable | Unbeatable | Unbeatable | Unbeatable | Unbeatable | Unbeatable | Unbeatable | Unbeatable |
| Traction Control: | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | On | Off | Off |
| Stability Control: | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | On | Off | Off |
| Brake systems: | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | On | Off | Off |
| Launch Control: | Off | On | On | On | On | On | On | On | On | On | On | On | On | On | On | On | On | On |
| Damage: | Off | Cosmetic | Simulated | Cosmetic | Cosmetic | Cosmetic | Cosmetic | Cosmetic | Cosmetic | Cosmetic | Cosmetic | Damage Points | Damage Points | Damage Points | Damage Points | Damage Points | Damage Points | Damage Points |
| Tyres: | Default Slick | Default Slick | Default Slick | Default Slick | Default Slick | Default Slick/Wet | Default Slick/Wet | Default Slick/Wet | Default Slick/Wet | Default Slick | Default Slick | Default Slick/Wet | Default Slick/Wet | Default Slick/Wet | Default Slick/Wet | Default Slick/Wet | Default Slick/Wet | Default Slick/Wet |
| Car restrictions: | 3.6L V8 - NA | 3.6L V8 - NA | 3.6L V8 - NA | 3.6L V8 - NA | 6.0L V12 - NA | 6.0L V12 - NA | 6.0L V12 - NA | 4.7L V12 - default TT | 4.7L V12 - default TT | 4.7L V12 - default TT | 4.7L V12 - default TT | 4.7L V12 - Race TT | 4.7L V12 - Race TT | 4.7L V12 - Race TT | 4.7L V12 - Race TT | ~.~L V12 - Race TT | 4.7L V12 - Race TT + AL | 4.7L V12 - Race TT + AL |
|  | 889hp | 889hp | 889hp | 889hp | 845hp | 845hp | 845hp | 900hp | 900hp | 1000hp | 1000hp | 1150hp | 1150hp | 1150hp | 1150hp | Unrestricted hp | 1060hp | 1060hp |
|  | 15'' Wheels, - gears | 15'' wheels, - gears | 15'' wheels, 8 gears | 15'' wheels, 8 gears | 15'' wheels, 8 gears | 15'' wheels, 8 gears | 15'' wheels, 8 gears | 15'' wheels, 8 gears | 15'' wheels, 8 gears | 15'' wheels, 8 gears | 15'' wheels, 8 gears | 15'' wheels, ~ gears | 15'' wheels, ~ gears | 15'' wheels, ~ gears | 15'' wheels, ~ gears | 15'' wheels, ~ gears | 17'' wheels, 8 gears | 17'' wheels, 8 gears |
| Generation: | GEN 1 | GEN 1 | GEN 1 | GEN 1 | GEN 2 | GEN 2 | GEN 2 | GEN 3 | GEN 3 | GEN 3 | GEN 3 | GEN 4 | GEN 4 | GEN 4 | GEN 4 | GEN 4 Evo | GEN 5 | GEN 5 |
| Rewind: | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off |
| Driving Line: | Braking only | Breaking only | Braking Only | Braking Only | Braking Only | Braking Only | Braking Only | Braking Only | Braking Only | Braking Only | Braking Only | Off | Off | Off | Off | Off | Off | Off |
| Big Crash DNF (100%): | Off | Off | On | Off | Off | Off | Off | Off | Off | Off | Off | On | On | On | On | On | On | On |
| Qualification roll: | Fixed | Rolled | Rolled | Rolled | 3-Round Elimination | 3-Round Elimination | 3-Round Elimination | 3-Round Elimination | 3-Round Elimination | 3-Round Elimination | 3-Round Elimination | Full Qualifying | Full Qualifying | Full Qualifying | Full Qualifying | Full Qualifying | Full Qualifying | Full Qualifying |
| HUD Map: | On | On | On | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | On | Off | Off |
| HUD Speedometer: | On | On | On | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off | Off |
| Fastest lap points: | Off | On | On | On | On | On | On | On | On | On | On | On | On | On | On | On | On | On |
| Race/day | 1 | 1 | 1 | 2 | 3 | 1 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | Unlimited | 2 | 2 |
| Maximum allowed teams: | 9 | 10 | 10 | 11 | 10 | 10 | 11 | 11 | 11 | 10 | 10 | 10 | 10 | 10 | 10 | 12 | 11 | 10 |
| Weather Conditions | Freeroam | Partially-Fixed | Partially-Fixed | Partially-Fixed | Partially-Fixed | Rolled | Rolled | Rolled | Rolled | Rolled | Rolled | Rolled | Rolled | Rolled | Rolled | Rolled | Rolled | Rolled |


**Block 2 — sheet rows 25–40**

| A | E | G | I | L | N | P | R | T | V | X | Z | AB | AD | AF | AH | AJ | AL | AN |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Reference specs of cars driven by Samuel Dann |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Samue Dan no longer raced past season 17, this is only a placeholder reference spec |
| Team name: | CycloneFox Motorsport | CycloneFox Motorsport | CycloneFox Motorsport | CycloneFox Motorsport | CycloneFox Motorsport | NEOM CycloneFox MS | NEOM CycloneFox MS | NEOM CycloneFox MS | NEOM MS - CycloneFox | Lotus Formula X | Lotus Formula X | Lotus Formula X | Lotus Formula X | Lotus Formula X | Lotus Formula X | Raven Racing | NEOM Audi Sport | Season 18 |
| Current car name: | CF1 | CF2 | CF3 | CF4 | CF50 | CF51 | CF52 | CF80 | CF81 | Type-03 | Type-04 | Type-05 | Type-06 | Type-07 | Type-08 | RR16 | Q-Tron 17 | - |
| Horsepower: | 889hp | 889hp | 889hp | 889hp | 845hp | 845hp | 845hp | 900hp | 900hp | 1000hp | 1000hp | 1150hp | 1150hp | 1150hp | 1150hp | 1191hp | 1059hp | 1059hp |
| Torque: | 593 N/m | 593 N/m | 593 N/m | 593 N/m | 586 N/m | 586 N/m | 586 N/m | 633 N/m | 633 N/m | 705 N/m | 706 N/m | 817 N/m | 817 N/m | 817 N/m | 817 N/m | 846 N/m | 750 N/m |  |
| Transmission: | 7 gears | 9 gears | 8 gears | 8 gears | 8 gears | 8 gears | 8 gears | 8 gears | 8 gears | 8 gears | 8 gears | 4 gears | 4 gears | 4 gears | 4 gears | 4 gears | 8 gears | 8 gears |
| Maximal achieved top speed: | 339 kph | 350 kph | 342 kph | 345 kph | 343 kph | 341 kph | 339 kph | 349 kph | 353 kph | 361 kph | 356 kph | 370 kph | 367 kph | 363 kph | 366 kph | 372 kph | 362 kph |  |
| Maximal theoretical top speed: | 330 kph | 338 kph | 332 kph | 335 kph | 332.7 kph | 331.1 kph | 330.5 kph | 339.9 kph | 343.6 kph | 342.9 kph | 343.1 kph | 360.2 kph | 358.2 kph | 357.4 kph | 359.7 kph |  |  |  |
| Forced induction: | Naturally aspirated | Naturally aspirated | Naturally aspirated | Naturally aspirated | Naturally aspirated | Naturally aspirated | Naturally aspirated | Twin-Turbo | Twin-Turbo | Twin-Turbo | Twin-Turbo | Race Twin-Turbo | Race Twin-Turbo | Race Twin-Turbo | Race Twin-Turbo | Race Twin-Turbo | Race Twin-Turbo + Anti Lag | Race Twin-Turbo + Anti Lag |
| Engine type: | V8 | V8 | V8 | V8 | V12 | V12 | V12 | V12 | V12 | V12 | V12 | V12 | V12 | V12 | V12 | V12 | V12 | V12 |
| Engine displacement: | 3.6L | 3.6L | 3.6L | 3.6L | 6.0L | 6.0L | 6.0L | 4.7L | 4.7L | 4.7L | 4.7L | 4.7L | 4.7L | 4.7L | 4.7L | 6.0L | 4.7L | 4.7L |
| Overall weight: | 705kg | 709kg | 707kg | 707kg | 738kg | 720kg | 720kg | 736kg | 736kg | 770kg | 745kg | 780kg | 772kg | 772kg | 776kg | 775kg | 762kg |  |
| Rims: | OZ Racing F1 Deep | OZ Racing F1 | OZ Racing F1 | OZ Racing F1 | Work Ryver S005 | Speedline Corse F1 | Speedline Corse F1 | Volk Racing Turbofan | Volk Racing Turbofan | Volk Racing Turbofan | OZ Racing F1 | Rotiform EMA | OZ Racing F1 | Speedline Corse F1 | ADV.1 ADV8R Track Spec SC |  | HRE Vintage 935 |  |
| Rim diameter: | 15'' wheels | 15'' wheels | 15'' wheels | 15'' wheels | 15'' wheels | 15'' wheels | 15'' wheels | 15'' wheels | 15'' wheels | 15'' wheels | 15'' wheels | 15'' wheels | 15'' wheels | 15'' wheels | 15'' wheels | 15'' wheels | 17'' wheels | 17'' wheels |
| Power unit codename: | Vortex1 | Vortex2 | Vortex3 | Vortex4 | L1 | L2 | L3 | L4 | Thunder1 | Eyra3 | Nyra | Lyre | Lyre-X | Lyre-X2 | Onrey | Claw: Model Eevo | Revv1a | - |
| Manufacturer: | Velocity-Technologies | Velocity-Technologies | Velocity-Technologies | Velocity-Technologies | Lexus | Lexus | Lexus | Lexus | Cadillac | Lotus | Lotus | Lotus | Lotus | Lotus | Lotus | Audi | Audi | - |


### Formula X — circuits

_Every circuit: difficulty, type, conditions, length, laps, lap records, contract status._

> Source grid: 76 rows x 26 cols - 2 data block(s).


**Block 1 — sheet rows 1–70**

| Circuit Name: | C | # in calendar: | Race difficulty: | Type: | Introduced in: | Pitlane type: | Conditions: | Time of day: | Length: | # of Laps: | Fastest lap by + Season: | Fastest lap: | Quali time: | Most wins / or most recent winner if no one driver has most wins: | Contract until: | GP ID Tag: |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Vermilion Design: Mesa Motorway v3 |  | 1 | Very Hard 5/5 | Closed outdoor circuit | S17.. | Trackside | Clear-Overc-HRain-Gale | Sunset | 5.3km | 14 | John Macak - S17 | 1:16.136 | - | Chris Brownlee | Season 20 | Vermilion3 |
| White Dunes Circuit |  | 2 | Medium 2/5 | Open outdoor circuit | S1..S7, S10.. | Dedicated-lane | Clear-Overc-LRain-Gale | Night | 5.5km | 13 | Logan Sargeant - S16 | 1:08.327 | - | Kimi Antonelli - 3 | Season 20 | White Dunes |
| Butterfly Circuit |  | 3 | Hard 4/5 | Semi street circuit | S6..S8, S10.. | Trackside | Clear-LRain-HRain-Fog | Afternoon | 6.3km | 12 | Matthew Stevens - S17 | 1:26.819 | - | John Macak - 5 | Season 20 | Butterfly |
| Circuito Internacional de Mulegé |  | 4 | Very Hard 5/5 | Street circuit | S1.. | Dedicated-lane | Overc-LRain-HRain-Clear | Afternoon | 4.5km | 16 | Andrew Merimen - S13 | 1:20.330 | - | Matthew Stevens - 4 | Season 20 | Mulegé Int. |
| Badlands Circuit Nacionale |  | 5 | Very Hard 5/5 | Closed outdoor circuit | S3..S7, S9.. | Trackside | Sand-LRain-Storm-Clear | Afternoon | 4.7km | 15 | Elliot Higgins - S17 | 1:30.619 | - | Jodie Higgins - 4 | Season 20 | Badlands |
| Horizon Ring |  | 6 | Medium 2/5 | Closed outdoor circuit | S1.. | Trackside | Clear-Overc-LRain-Gale | Afternoon | 5.3km | 14 | Matthew Stevens - S13 | 1:25.890 | - | Jodie Higgins - 6 | Season 20 | Horizon |
| Nordbakken Twincross Raceway |  | 7 | Medium+ 3/5 | Closed outdoor circuit | S1..S9, S15.. | Trackside | Clear-LRain-HRain-Fog | Afternoon | 4.1km | 18 | Jodie Higgins - S19 | 1:00.278 | - | Darius Kucej - 2 | Season 20 | Nordbakken |
| The Canyon Giant Raceway |  | 8 | Medium 2/5 | Open outdoor circuit | S6..S7, S13.. | Trackside | Clear-Overc-LRain-Fog | Afternoon | 15.6km | 6 | Jodie Higgins - S19 | 3:14.368 | - | Matthew Stevens - 3 | Conditioned | Canyon Giant |
| Ares Speedway |  | 9 | Hard 4/5 | Open outdoor circuit | S1.. | Trackside | Clear-Overc-LRain-Gale | Afternoon | 5.9km | 12 | Jodie Higgins - S15 | 1:17.497 | - | Jodie Higgins - 2 | Season 20 | Ares |
| Grand Lluvia Ring |  | 10 | Medium 2/5 | Open outdoor circuit | S1.. | Trackside | Overc-LRain-Storm-Clear | Afternoon | 7.5km | 10 | Darius Kucej - S16 | 1:44.809 | - | Jodie Higgins - 4 | Season 20 | Grand Lluvia |
| Velocity Valley Circuit |  | 11 | Hard 4/5 | Closed outdoor circuit | S1.. | Trackside | Clear-LRain-Storm-Gale | Afternoon | 6.0km | 12 | Jodie Higgins - S19 | 1:10.336 | - | Mateo Riccu/Samuel Dan - 3 | Season 20 | Velocity |
| Neo-Airen City Street Circuit |  | 12 | Medium 2/5 | Street circuit | S12.. | Dedicated-lane | Clear-LRain-Storm-Clear* | Sunset / *Dawn | 4.1km | 18 | (improved from S14) Samuel Dan - S16 | 0:53.813 | - | John Macak - 2 | Season 20 | Neo-Airen City |
| Martinhall Racetrack |  | 13 | Hard 4/5 | Semi street circuit | S6.. | Dedicated-lane | Clear-LRain-HRain-Fog | Afternoon | 6.6km | 11 | Bruno Senna - S19 | 1:48.525 | - | Mateo Riccu - 3 | Season 20 | Martinhall |
| Phoenixville Autodrome |  | 14 | Hard 4/5 | Open outdoor circuit | S6.. | Trackside | Clear-CloudyP-LRain-Gale | Afternoon | 6.1km | 12 | Samuel Dan - S16 | 1:29.014 | - | Theo Thomas - 3 | Season 20 | Phoenixville |
| Silverwood Ring |  | 15 | Hard 4/5 | Open outdoor circuit | S1.. | Dedicated-lane | Clear-Fog-HRain-Clear* | Afternoon / *Evening | 6.2km | 12 | Kamui Kobayashi - S19 | 1:29.361 | - | Mateo Riccu - 2 | Season 20 | Silverwood |
| Circuito de Mexico |  | 16 | Hard 4/5 | Street circuit | S1, S12.. | Dedicated-lane | Clear-Fog-LRain-Gale | Afternoon | 4.9km | 15 | Andrew Merimen - S17 | 1:21.214 | - | Matthew Stevens - 2 | Season 20 | México GP |
| F. Alonso International Speedway |  | 17 | Medium+ 3/5 | Open outdoor circuit | S16.. | Dedicated-lane | Overc-LRain-HRain-Clear | Afternoon | 9.9km | 10 | Kimi Antonelli - S16 | 1:58.679 | - | Pascal Wehrlein | Season 20 | FA Speedway |
| Greenstone Circuit |  | 18 | Medium+ 3/5 | Open outdoor circuit | S1.. | Trackside | Overc-LRain-HRain-Clear | Afternoon | 5.6km | 13 | Kimi Antonelli - S17 | 1:24.952 | - | John Macak - 3 | Season 19 | Greenstone |
| Aurora Bay Circuit |  | 19 | Medium+ 3/5 | Closed outdoor circuit | S1.. | Dedicated-lane | Clear-LRain*-HRain-Clear* | Evening / *Dawn | 5.3km | 14 | Matthew Stevens - S16 | 1:11.402 | - | Samuel Dan - 4 | Season 20 | Aurora Bay |
| NEOM: The Line |  | 20 | Easy 1/5 | Street circuit | S1..S7, S16.. | Dedicated-lane | Gale-Overc-HRain-Clear | Dawn | 22.5km | 5 | Lacy Sixth - S16 | 4:04.235 | - | Jodie Higgins - 2 | Season 18 | The Line |
| Guanajuato Street Circuit |  | 21 | Hard 4/5 | Street circuit | S1.. | Dedicated-lane | Clear-Overc-HRain-Gale | Night | 5.0km | 14 | Darius Kucej - S3 | 1:26.305 | - | John Macak - 2 | Season 20 | Guanajuato |
| Stellar Circuit |  | 22 | Medium+ 3/5 | Closed outdoor circuit | S1.. | Dedicated-lane | Overc-LRain-Storm-Clear | Afternoon | 7.4km | 10 | Joe Leech - S13 | 1:33.681 | - | John Macak - 3 | Season 20 | Stellar GP |
| Mirai Racecourse |  | 23 | Easy 1/5 | Semi street circuit | S7.. | Trackside | Clear-LRain-HRain*-Clear* | Evening / *Afternoon | 4.4km | 16 | Chris Brownlee - S18 | 1:06.269 | - | Darius Kucej - 2 | Season 20 | Mirai RC |
| Lotus Ring |  | 24 | Medium 2/5 | Open outdoor circuit | S1.. | Trackside | Clear-LRain-Fog-Gale | Dawn | 5.7km | 13 | Kimi Antonelli - S18 | 1:23.602 | - | Samuel Dan - 3 | Season 20 | Lotus Ring |
| Vermilion Design: Mesa Motorway v2 |  | - | Hard 4/5 | Closed outdoor circuit | S10..S16 | Trackside | Clear-Overc-HRain-Gale | Sunset | 4.4km | 16 | Oliver Bearman - S16 | 1:05.839 | - | Theo Thomas | Season 16 | Vermilion2 |
| Alcanzar las Nubes Hillclimb Circuit |  | - | Very Hard 5/5 | Open outdoor circuit | S13..S15 | Trackside | Clear-Fog-LRain-Gale | Afternoon | 9.8km | 8 | Jodie Higgins - S14 | 3:17.915 | - | Mateo Riccu - 2 | Season 15 | Las Nubes |
| Metro Street Circuit |  | - | Very Hard 5/5 | Street circuit | S7..S15 | Dedicated-lane | Overcast-LRain-HRain-Clear | Evening | 6.1km | 12 | Darius Kucej - S14 | 1:40.160 | - | Jodie Higgins - 2 | Season 15 | Metro |
| Sahara Loop |  | - | Easy 1/5 | Open outdoor circuit | S1..S14 | Open Pitlane | Sand-Overc-LRain-Clear | Late Afternoon | 6.0km | 12 | Taylor Stevio - S14 | 1:15.969 | - | Jodie Higgins - 5 | Season 14 | Sahara Loop |
| The ZeroOne50 Stadium Oval |  | - | Hard 4/5 | Stadium circuit | S2..S12 | No Pitlane | Clear-CloudyP-LRain-Gale | Late Afternoon | 1.2km | 50 | Darius Kucej - S4 | 0:11.286 | - | Matthew Stevens - 2 | Season 12 | ZeroOne50 |
| Circuit Grand Calderring |  | - | Medium 2/5 | Open outdoor circuit | S6..S9, S12 | No Pitlane | Sand-LRain-HRain-Clear | Afternoon | 17.4km | 5 | Samuel Dan - S9 | 3:33.535 | - | Mateo Riccu - 2 | Season 12 | CalderRing |
| Aairen City Street Circuit |  | - | Easy 1/5 | Street circuit | S1..S11 | No Pitlane | Overcast-LRain-Storm-Clear | Sunset | 4.1km | 10 | Mateo Riccu - S10 | 0:47.865 | - | Jodie Higgins - 2 | Season 11 | Airen City |
| Circuito Sunny Hills de Mexico |  | - | Very Hard 5/5 | Street circuit | S2..S11 | No Pitlane | Clear-LRain-HRain-Fog | Dawn | 6.7km | 10 | Mark Gemers - S9 | 2:16.951 | - | Jodie Higgins - 3 | Season 11 | Sunny Hills |
| Vermilion Design: Mesa Motorway |  | - | Easy 1/5 | Open outdoor circuit | S1..S9 | No Pitlane | Clear-CloudyP-HRain-Gale | Morning | 4.3km | 10 | Samuel Dan - S4 | 1:01.945 | - | Elliot Higgins - 2 | Season 9 | Vermilion |
| Nexus Islands Circuit |  | - | No rating | Closed outdoor circuit | S1 | No Pitlane | - | Afternoon | - | 10 | John Macak - S1 | 1:13.869 | - | John Macak | Season 1 | Nexus |
| iON Works Circuit |  | - | No rating | Closed outdoor circuit | S4..S7 | No Pitlane | Clear-Overc-LRain-Gale | Afternoon | 6.1km | 10 | Mateo Riccu - S7 | 1:31.734 | - | Jodie Higgins - 3 | Season 7 | iOn Works |
| Flat Island Circuit |  | - | No rating | Open outdoor circuit | S7 | No Pitlane | Freeroam | Afternoon | 4.6km | 10 | Jodie Higgins - S7 | 1:12.880 | - | Darius Kucej | Season 7 | Flat Island |
| F. Alonso Hyperspeed Circuit |  | - | Medium 2/5 | Open outdoor circuit | S6..S11 | No Pitlane | Freeroam - Storm season | Freeroam | 9.3km | 10 | Charles Csuz - S10 | 1:51.132 | - | Mateo Riccu - 3 | Season 11 | FA HyperCircuit |
| Night City Panoramatica Raceway |  | TBA | No rating | Street circuit | - | TBD | - | - | - | - | - | - | - | - | - | Night City |
| Ray Aspen Motorway |  | TBA | No rating | Closed outdoor circuit | - | TBD | - | - | - | - | - | - | - | - | - | Ray Aspen |
| Circuito de Mexico v2 |  | TBA | No rating | Street circuit | - | Dedicated-lane | Clear-Fog-LRain-Gale | Afternoon | 5.0km | 14 | - | - | - | - | - | México GP 2 |
|  |  |  |  |  |  |  |  |  |  |  | improved means the driver beat a record which was their own |  |  |  |  |  |
| Current # of Fastest laps: |  | # of circuits per each type: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Jodie Higgins | 6 | Open outdoor circuit |  | 14 |  |  |  |  |  |  |  |  |  |  |  |  |
| Samuel Dan | 4 | Closed outdoor circuit |  | 10 |  |  |  |  |  |  |  |  |  |  |  |  |
| Darius Kucej | 4 | Street circuit |  | 10 |  |  |  |  |  |  |  |  |  |  |  |  |
| Matthew Stevens | 3 | Semi street circuit |  | 3 |  |  |  |  |  |  |  |  |  |  |  |  |
| Kimi Antonelli | 3 | Stadium circuit |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  |
| John Macak | 2 | Total circuits: |  | 37 |  |  |  |  |  |  |  |  |  |  |  |  |
| Mateo Riccu | 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Andrew Merimen | 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Oliver Bearman | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Mark Gemers | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Joe Leech | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Taylor Stevio | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Logan Sargeant | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Lacy Sixth | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Charles Csuz | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Elliot Higgins | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Chris Brownlee | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Bruno Senna | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Kamui Kobayashi | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Anthon Kubica | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Samuel Derrxe | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Andrea Ivanicova | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Anton Yakushev | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Ramon Pooken | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Nathalie Cruz | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Eric Villenueve | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Theo Thomas | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Karim Ali | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Samuel Kollar | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

**Block 2 — sheet rows 76–76**

| A |
|---|
| Drivers with 0 had previously held a Fastest lap on some circuit |


### Formula X — driver stats

_Career records for every driver plus per-season championship finishing positions. Includes active and retired rosters._

> Source grid: 96 rows x 33 cols - 2 data block(s).


**Block 1 — sheet rows 1–51**

| ⛰️ | # | Drivers: | Gamertags: | Top WDC finish: | Super Wins: | Top race finish: | # of podiums: | Super license pts: | J | Fastest Laps: | # of DNFs: | Driver value: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 🇨🇿 | #97 | John Macak |  |  1. x2  | 12 | 1. x44 | 99 | 1 | 571 | 32 | 3 | 34900000 | 4 | 2 | 14 | 6 | 4 | 14 | 13 | 8 | 15 | 6 | 5 | 4 | 3 | 1 | 1 | 2 | 10 | 3 | 3 |  |
| 🇮🇹 | #12 | Kimi Antonelli |  |  1.  | 4 | 1. x16 | 44 | 16 | 253 | 10 | 1 | 22100000 | / | / | / | / | / | / | / | / | / | / | / | 7 | 7 | 6 | 4 | 3 | 7 | 1 | 4 |  |
| 🇬🇧 | #14 | Jodie Higgins |  | 1. x5 | 9 | 1. x51 | 107 | 1 | 636 | 36 | 5 | 34200000 | 6 | 1 | 3 | 1 | 1 | 1 | 7 | 7 | 7 | / | / | 2 | 11 | 8 | 6 | 7 | 16 | 2 | 1 |  |
| 🇸🇰 | #20 | Matthew Stevens |  |  1.  | 4 | 1. x30 | 94 | - | 411 | 19 | 4 | 14900000 | 10 | 12 | 9 | 5 | 13 | 11 | 10 | 12 | 14 | 7 | 1 | 5 | 4 | 4 | 5 | 11 | 2 | 13 | 6 |  |
| 🇩🇪 | #3 | Andrew Merimen |  |  2.  | - | 1. x17 | 66 | - | 304 | 22 | 4 | 13600000 | 2 | 4 | 13 | 7 | 12 | 9 | 11 | 9 | 8 | 13 | 4 | 14 | 5 | 3 | 8 | 10 | 3 | 6 | 9 |  |
| 🇬🇧 | #16 | Lacy Sixth |  |  1.  | - |  1. x6  | 25 | 17 | 121 | 7 | 3 | 5300000 | / | / | / | / | / | / | / | / | / | / | / | / | / | / | 12 | 1 | 8 | 8 | 18 |  |
| 🇿🇦 | #45 | Theo Thomas |  |  2.  | - |  1. x19  | 54 | 13 | 242 | 12 | 3 | 5800000 | / | / | / | / | 10 | 7 | 2 | 5 | 4 | 12 | 8 | 10 | 8 | 14 | 16 | 6 | 12 | 19 | 16 |  |
| 🇯🇵 | #7 | Charles Csuz |  |  2. x3  | 2 |  1. x12  | 65 | 12 | 297 | 21 | 3 | 5900000 | 7 | 8 | 2 | 2 | 8 | 8 | 4 | 6 | 2 | 9 | 15 | 8 | 12 | 7 | 14 | 17 | 15 | 16 | 15 |  |
| 🇵🇱 | #83 | Anthon Kubica |  |  4.  | - | 1. x7 | 13 | 20 | 86 | 4 | 0 | 8000000 | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | 4 | 12 | 5 |  |
| 🇩🇪 | #94 | Pascal Wehrlein |  |  5.  | - | 1. x4 | 13 | 53 | 108 | 5 | 1 | 7100000 | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | 5 | 7 | 10 |  |
| 🇪🇸 | #41 | Carlos Alonso |  |  9.  | - |  1. x2  | 5 | 16 | 36 | 0 | 0 | 5700000 | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | 9 | 14 |  |
| 🇩🇪 | #6 | Mark Rosberg |  | 7. | - |  1. x1  | 9 | 20 | 50 | 0 | 2 | 6400000 | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | 10 | 7 |  |
| 🇯🇵 | #10 | Kamui Kobayashi |  |  14.  | - | 1. x2 | 4 | 31 | 44 | 4 | 0 | 3600000 | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | 14 | 17 |  |
| 🇳🇿 | #30 | Liam Lawson |  | 9. | x | 2. x3 | 5 | 16 | 23 | 1 | 2 | 3000000 | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | 15 | 9 | 20 | / |  |
| 🇮🇹 | #46 | Valentino Rossi |  |  8.  | - |  1. x1  | 10 | 25 | 53 | 3 | 1 | 3900000 | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | 8 | 13 | 15 | 13 |  |
| 🇨🇦 | #17 | Joe Leech |  | 5. | - | 1. x6 | 25 | - | 66 | 5 | 5 | 2000000 | / | / | / | / | 19 | 18 | 18 | 20 | 16 | 10 | 7 | 13 | 10 | 16 | 17 | 9 | 20 | 5 | / |  |
| 🇬🇧 | #87 | Oliver Bearman |  |  11.  | - |  1. x2  | 7 | 28 | 44 | 2 | 2 | 2200000 | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | 16 | 11 | 17 | 19 |  |
| 🇬🇧 | #11 | Chris Brownlee |  |  4. x2  | 2 | 1. x17 | 48 | - | 176 | 16 | 5 | 7300000 | 18 | 15 | 4 | 10 | 5 | 6 | 9 | 18 | 18 | 19 | 17 | 12 | 18 | 12 | 11 | 20 | 18 | 4 | 8 |  |
| 🇬🇧 | #5 | Elliot Higgins |  |  5.  | - |  1. x10  | 27 | 2 | 90 | 12 | 6 | 3300000 | 16 | 10 | 5 | 8 | 11 | 13 | 15 | 15 | 17 | 16 | 14 | 18 | 17 | 15 | 18 | / | 17 | 11 | 20 |  |
| 🇨🇿 | #72 | Samuel W. Moon |  | 11. | x | 3. | 1 | 25 | 29 | 0 | 0 | 3000000 | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | 11 |  |
| 🇧🇷 | #27 | Bruno Senna |  | 2. | 1 | 1. x6 | 13 | 20 | 94 | 2 | 3 | 10600000 | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | 6 | / | 2 |  |
| 🇯🇵 | #55 | Hoki Hoshi |  | 22. | x | 6. x3 | 0 | 3 | 3 | 0 | 2 | 400000 | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | 23 | / | / | 22 |  |
| 🇬🇧 | #23 | Jaan Mardenborough |  | 21. | x | 3. | 1 | 20 | 22 | 0 | 1 | 1200000 | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | 21 |  |
| 🇩🇪 | #47 | Mick Schumacher |  | 12. | x | 2. | 1 | 29 | 32 | 0 | 1 | 2800000 | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | 12 |  |
| 🇮🇩 | #35 | Yuwan Thayakaran |  | x | x | x | 0 | 15 | 15 | 0 | 0 | 3000000 | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / |  |  |
| 🇫🇮 | #7 | Mate Raikönnen |  | x | x | x | 0 | 16 | 16 | 0 | 0 | 3000000 | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / |  |  |
| 🇺🇸 | #2 | Logan Sargeant |  | 21. | x | 5. x1 | 0 | 11 | 11 | 1 | 0 | 1700000 | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | 21 | / | / |  |  |
| - | #X | RETIRED  -------- |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 🇨🇿 | #9 | Mark Gemers |  | 1. x2 | 4 | 1. x22 | 69 | 9 | 353 | 18 | 4 | 5900000 | / | / | 1 | 3 | 2 | 4 | 6 | 13 | 1 | 4 | 9 | 9 | 16 | 9 | 13 | 13 | 21 | 18 | X | X |
| 🇨🇭 | #8 | Darius Kucej |  | 1. | 3 | 1. x27 | 91 | 8 | 449 | 26 | 0 | 17100000 | 3 | 3 | 10 | 11 | 2 | 3 | 5 | 2 | 6 | 11 | 6 | 20 | 9 | 10 | 3 | 5 | 1 | X | X | X |
| 🇸🇰 | #86 | Samuel Dan |  | 1. x2 | 15 | 1. x32 | 80 | 4 | 449 | 72 | 4 | 14500000 | 1 | 6 | 20 | 4 | 6 | 16 | 16 | 16 | 9 | 5 | 11 | 3 | 1 | 2 | 2 | 12 | 14 | X | X | X |
| 🇸🇰 | #25 | Andrea Ivanicova |  | 2. x2 | 2 | 1. x18 | 49 | 6 | 247 | 9 | 2 | 6100000 | / | / | / | / | / | / | 17 | 3 | 3 | 2 | 10 | 11 | 2 | 5 | 9 | 14 | 19 | X | X | X |
| 🇺🇦 | #51 | Anton Yakushev |  | 3. | - | 1. x9 | 47 | - | 165 | 8 | 3 | 0 | 13 | 11 | 6 | 9 | 9 | 10 | 3 | 4 | 10 | 8 | 19 | 16 | 13 | 13 | 15 | 19 | 22 | X | X | X |
| 🇪🇸 | #81 | Mateo Riccu |  | 1. x4 | 11 | 1. x45 | 100 | 7 | 568 | 31 | 2 | 28600000 | 11 | 7 | / | / | 15 | 2 | 1 | 1 | 5 | 1 | 2 | 1 | 6 | 11 | 7 | 4 | X | X | X | X |
| 🇪🇸 | #59 | Ramon Pooken |  | 10. x2 | - | 1. x2 | 24 | - | 55 | 10 | 3 | 100000 | / | / | 11 | 17 | 14 | / | 12 | 10 | 13 | 15 | 12 | 15 | 13 | 19 | 10 | 18 | X | X | X | X |
| 🇮🇳 | #62 | Sukar Jaka |  | 22. | x | 6. x1 | 0 | 2 | 2 | 0 | 0 | 1400000 | / | / | / | / | / | / | / | / | / | / | / | / | / | / | / | 22 | X | X | X | X |
| 🇮🇹 | #75 | Taylor Stevio |  | 17. | x | 3. x1 | 1 | 17 | 13 | 2 | 3 | 0 | / | / | / | / | / | / | / | / | / | / | / | / | / | 17 | 19 | 24 | X | X | X | X |
| 🇸🇾 | #44 | Karim Ali |  | 6. | - | 1. x6 | 14 | - | 38 | 6 | 3 | 2000000 | / | / | / | 18 | 18 | / | 22 | 17 | 12 | 18 | 18 | 6 | 14 | 18 | X | X | X | X | X | X |
| 🇺🇸 | #19 | Samuel Derrxe |  | 7. | - | 1. x1 | 16 | - | 24 | 6 | 3 | 2000000 | / | / | / | 13 | 7 | 15 | 14 | 14 | 22 | 14 | 13 | 19 | 19 | 20 | X | X | X | X | X | X |
| 🇦🇺 | #31 | Eric Villenueve |  | 5. | - | 1. x3 | 14 | - | 15 | 4 | 0 | 2000000 | / | 5 | 12 | 19 | / | 17 | / | 19 | 19 | 20 | 16 | 17 | 20 | X | X | X | X | X | X | X |
| 🇮🇳 | #60 | Samuel Frinz |  | 3. x2 | - | 1. x14 | 40 | - | 171 | 11 | 3 | 10000000 | 12 | 20 | 7 | 15 | / | 5 | 8 | 11 | 11 | 3 | 3 | X | X | X | X | X | X | X | X | X |
| 🇸🇰 | #83 | Simon Dunco |  | 5. | - | 1. x2 | 7 | - | 9 | 4 | 1 | 200000 | 5 | 17 | 18 | 21 | / | / | 20 | / | / | 17 | 20 | X | X | X | X | X | X | X | X | X |
| 🇧🇪 | #36 | Natalie Cruz |  | 8. | - | 1. x3 | 8 | - | 29 | 4 | 2 | 0 | 8 | 16 | 8 | 16 | 16 | 12 | / | 22 | 20 | X | X | X | X | X | X | X | X | X | X | X |
| 🇨🇿 | #79 | Vitek Vencl |  | 14. | x | 2. x1 | 4 | - | 3 | 1 | 3 | 0 | / | / | 16 | 14 | / | 19 | / | 21 | 21 | X | X | X | X | X | X | X | X | X | X | X |
| 🇺🇸 | #34 | Damian Walker |  | 12. | x | 2. x1 | 4 | - | 0 | 1 | 1 | 0 | / | 18 | / | 12 | 17 | 20 | 19 | X | X | X | X | X | X | X | X | X | X | X | X | X |
| 🇸🇰 | #13 | Nico Karkels |  | 14. | x | 3. x3 | 3 | - | 0 | 3 | 1 | 0 | 14 | 14 | 15 | 20 | 20 | / | 21 | X | X | X | X | X | X | X | X | X | X | X | X | X |
| 🇮🇪 | #57 | Samuel Kollar |  | 9. | - | 1. x3 | 5 | - | 15 | 1 | 1 | 0 | 9 | 13 | 17 | 22 | X | X | X | X | X | X | X | X | X | X | 20 | X | X | X | X | X |
| 🇭🇺 | #32 | Richard Kantorak |  | 14. | x | 3. x1 | 1 | - | 0 | 2 | 4 | 0 | 15 | 19 | 19 | X | X | X | X | X | X | X | X | X | X | X | X | X | X | X | X | X |
| 🇷🇺 | #53 | Brychta Gonval |  | 9. | - | 1. x1 | 5 | - | 16 | 0 | 0 | 0 | 17 | 9 | X | X | X | X | X | X | X | X | X | X | X | X | X | X | X | X | X | X |
| ⛰️ | # | Drivers: |  | Top WDC finish: | Super Wins: | Top race finish: | # of podiums: | gained in Formula S | Gained in Formula X + Formula S combined | Fastest Laps: | # of DNFs: | Driver value: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |


**Block 2 — sheet rows 53–96**

| A | Drivers that reached 300+ points/season: | Drivers that reached 250+ points/season: | Drivers that reached 200+ points/season: | M | DRIVER PB POINTS SCORED | P |
|---|---|---|---|---|---|---|
| 1 | Mateo Riccu - 556 (S7) | Jodie Higgins - 294 (S6) | Mateo Riccu - 249 (S8, S12) | 1 | Mateo Riccu | 556 (S7) |
| 2 | John Macak - 432 (S15) | Matthew Stevens - 288 (S17) | Mateo Riccu - 238 (S10) | 2 | John Macak | 432 (S15) |
| 3 | Jodie Higgins - 344 (S5) | Samuel Dann - 285 (S1) | Charles Csuz - 236 (S7) | 3 | Jodie Higgins | 344 (S5) |
| 4 | Matthew Stevens - 342 (S11) | Mateo Riccu - 268 (S6) | Darius Kucej - 233 (S8) | 4 | Matthew Stevens | 342 (S11) |
| 5 | Darius Kucej - 310 (S17) | Kimi Antonelli - 266 (S18) | Samuel Dann - 231 (S13) | 5 | Darius Kucej | 310 (S17) |
| 6 | Theo Thomas - 308 (S7) | Darius Kucej - 265 (S6) | Samuel Frinz - 227 (S6) | 6 | Theo Thomas | 308 (S7) |
| 7 | John Macak - 300 (S14) | Mark Gemers - 259 (S6) | Andrea Ivanicova - 224 (S10) | 7 | Samuel Dan | 285 (S1) |
| 8 |  | Jodie Higgins - 257 (S18) | Mateo Riccu - 222 (S11) | 8 | Kimi Antonelli | 266 (S18) |
| 9 |  | Jodie Higgins - 253 (S4) | Samuel Dann - 221 (S14) | 9 | Mark Gemers | 259 (S6) |
| 10 |  | Anton Yakushev - 250 (S7) | Andrea Ivanicova - 220 (S13) | 10 | Anton Yakushev | 250 (S7) |
| 11 |  |  | Lacy Sixth - 215 (S16) | 11 | Charles Csuz | 236 (S7) |
| 12 |  |  | Samuel Frinz - 214 (S11) | 12 | Samuel Frinz | 227 (S6) |
| 13 |  |  | Mark Gemers - 211 (S9) | 13 | Andrea Ivanicova | 224 (S10) |
| 14 |  |  | Andrew Merimen - 211 (S11) | 14 | Lacy Sixth | 215 (S16) |
| 15 |  |  | Andrea Ivanicova - 209 (S8) | 15 | Andrew Merimen | 211 (S11) |
| 16 |  |  | Andrew Merimen - 209 (S14) | 16 | Chris Brownlee | 191 (S6) |
| 17 |  |  | Samuel Frinz - 206 (S10) | 17 | Joe Leech | 159 (S18) |
| 18 |  |  | John Macak - 206 (S16) | 18 | Anthon Kubica | 155 (S17) |
| 19 |  |  | Charles Csuz - 204 (S9) | 19 | Pascal Wehrlein | 153 (S17) |
| 20 |  |  | Darius Kucej - 201 (S7) | 20 | Bruno Senna | 149 (S17) |
| 21 |  |  | Samuel Dann - 201 (S15) | 21 | Elliot Higgins | 146 (S3) |
| 22 |  |  | Mark Gemers - 200 (S3, S7) | 22 | Karim Ali | 144 (S12) |
| 23 |  |  | John Macak - 200 (S13) | 23 | Carlos Alonso | 134 (S18) |
| 24 |  |  | Matthew Stevens - 200 (S14) | 24 | Ramon Pooken | 131 (S12) |
|  |  |  |  | 25 | Valentino Rossi | 125 (S16) |
|  |  |  |  | 26 | Liam Lawson | 125 (S17) |
|  |  |  |  | 27 | Mark Rosberg | 124 (S18) |
|  |  |  |  | 28 | Simon Dunco | 120 (S1) |
|  |  |  |  | 29 | Eric Villenueve | 120 (S2) |
|  |  |  |  | 30 | Oliver Bearman | 117 (S17) |
|  |  |  |  | 31 | Natalie Cruz | 114 (S1) |
|  |  |  |  | 32 | Kamui Kobayashi | 109 (S18) |
|  |  |  |  | 33 | Samuel Derrxe | 106 (S5) |
|  |  |  |  | 34 | Samuel Kollar | 103 (S1) |
|  |  |  |  | 35 | Brychta Gonval | 101 (S2) |
|  |  |  |  | 36 | Damian Walker | 94 (S4) |
|  |  |  |  | 37 | Vitek Vencl | 87 (S4) |
|  |  |  |  | 38 | Taylor Stevio | 86 (S14) |
|  |  |  |  | 39 | Nicolas Karkels | 74 (S2) |
|  |  |  |  | 40 | Richard Kantorak | 62 (S1) |
|  |  |  |  | 41 | Logan Sargeant | 43 (S16) |
|  |  |  |  | 42 | Sukar Jaka | 39 (S16) |
|  |  |  |  | 43 | Hoki Hoshi | 28 (S16) |


### Formula X — team stats

_Per-team-per-season records and team career totals._

> Source grid: 513 rows x 45 cols - 8 data block(s).


**Block 1 — sheet rows 1–28**

| ⛰️ | All Standalone Teams: | Crown Champ.: | Super Wins: | Race wins: | Podiums: | 1-2 finishes: | Double podiums: | Team budget: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 🇮🇹 | Formula Ferrari | 4 | 13 | 74 | 202 | 12 | 29 | 179.0 | 5 | 9 | 4 | 7 | 8 | 1 | 1 (CC) | 2 | 4 | 1 (CC) | 2 | 1 (CC) | 4 | 4 | 3 | 3 | 4 | 1 (CC) | 2 |  |
| 🇬🇧 | House Lotus | 2 | 9 | 53 | 123 | 8 | 12 | 225.4 | - | - | - | - | - | - | - | 4 | 3 | 2 | 6 | 2 | 1 (CC) | 3 | 2 | 11 | 10 | 2 | 1 (CC) |  |
| 🇬🇧 | McLaren XRace | 2 | 16 | 78 | 201 | 11 | 25 | 247.9 | 3 | 8 | 2 | 2 | 3 | 3 | 5 | 5 | 5 | 3 | 3 | 3 | 3 | 1 (CC) | 1 (CC) | 2 | 2 | 3 | 3 |  |
| 🇬🇧 | Everest Motorsport | 1 | 5 | 41 | 142 | 11 | 17 | 254.8 | 4 | 1 | 5 | 5 | 4 | 8 | 8 | 9 | 10 | 6 | 1 (CC) | 4 | 2 | 2 | 4 | 6 | 1 | 4 | 6 |  |
| 🇬🇧 | Jaguar | 1 | 0 | 9 | 25 | 2 | 2 | 143.1 | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | 1 (CC) | 5 | 5 | 11 |  |
| 🇯🇵 | Nihon Design Yamaha | - | 0 | 3 | 18 | 0 | 0 | 31.4 | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | 5 | 9 | 6 | 8 |  |
| 🇫🇷 | Renault Sport | - | 0 | 4 | 13 | 1 | 2 | 19.4 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 4 |  |
| 🇫🇷 | Alpine | - | 0 | 10 | 33 | 0 | 1 | (transferred) | - | - | - | - | - | - | - | 10 | 9 | 8 | 5 | 9 | 9 | 9 | 7 | 10 | 7 | 7 |  |  |
| 🇯🇵 | Honda | - | 0 | 1 | 2 | 0 | 0 | 17.1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 9 |  |
| 🇯🇵 | Mugen 無限 | - | 0 | 3 | 11 | 0 | 1 | 26.0 | - | - | - | - | - | - | - | 11 | 11 | - | - | - | - | - | - | 9 | 6 | 8 |  |  |
| 🇩🇪 | Audi Sport | - | - | 1 | 11 | 0 | 1 | 38.0 | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | 8 | 9 | 5 |  |
| 🇬🇧 | Aston Martin | - | 1 | 28 | 99 | 1 | 7 | 43.8 | - | - | - | - | - | 5 | 2 | 3 | 2 | 4 | 7 | 7 | 8 | 7 | 5 | 4 | 3 | 10 | 10 |  |
| 🇩🇪 | Mercedes-Benz Autosport | - | 0 | 2 | 9 | 0 | 0 | (bankrupt) | - | - | - | - | - | - | - | - | - | - | - | - | 10 | 8 | 9 | 8 | 11 | - |  |  |
| 🇩🇪 | Raven Racing | - | 2 | 19 | 79 | 1 | 5 | (sold) | 7 | 6 | 3 | 4 | 6 | 6 | 6 | 8 | 8 | 7 | 8 | 6 | 6 | 5 | 6 | 7 | - | - |  |  |
| 🇬🇧 | Vanwall Racing | 0 | 5 | 26 | 81 | 2 | 8 | 51.1 | - | - | - | - | 2 | 4 | 3 | 1 | 1 | 5 | 4 | 8 | 5 | 6 | 10 | 12 | - | - |  |  |
| 🇩🇪 | Toyota BMW Motorsports | - | 0 | 2 | 4 | 0 | 0 | (bankrupt) | - | - | - | - | - | - | - | - | - | - | - | - | - | - | 8 | - | - | - |  |  |
| 🇯🇵 | Toyota | - | 0 | 3 | 13 | 0 | 0 | (transferred) | - | - | - | - | - | - | - | - | - | - | - | 5 | 7 | 10 | - | - | - | - |  |  |
| 🇬🇧 | Team Stellaris | 2 | 5 | 46 | 95 | 3 | 8 | 5.4 | 8 | 3 | 1 | 1 (CC) | 1 (CC) | 2 | 4 | 6 | 7 | 10 | 9 | 10 | - | - | - | - | - | - | 7 |  |
| 🇺🇸 | Cyclone Fox Motorsport | 1 | 11 | 24 | 67 | 3 | 7 | 3.4 | 1 (CC) | 2 | 9 | 3 | 5 | 7 | 7 | 7 | 6 | 9 | 10 | - | - | - | - | - | - | - |  |  |
| 🇺🇸 | Blaze Point | - | 0 | 2 | 10 | 0 | 0 | (sold) | - | - | - | 8 | 7 | 9 | 11 | - | - | - | - | - | - | - | - | - | - | - |  |  |
| 🇩🇪 | VW I.D. Racing Team | - | - | 0 | 0 | 0 | 0 | (bankrupt) | - | - | - | - | - | - | 10 | - | - | - | - | - | - | - | - | - | - | - |  |  |
| 🇫🇷 | Racing Endstone Renault Automotive | - | - | 0 | 0 | 0 | 0 | (sold) | - | - | - | - | - | - | 9 | - | - | - | - | - | - | - | - | - | - | - |  |  |
| 🇫🇷 | Endstone Automotive | - | 0 | 3 | 15 | 0 | 0 | (sold) | - | 7 | 7 | 9 | 10 | 10 | - | - | - | - | - | - | - | - | - | - | - | - |  |  |
| 🇦🇹 | RedBull Racing | - | 0 | 3 | 13 | 0 | 0 | 6.0 | 9 | 5 | 8 | 10 | 9 | - | - | - | - | - | - | - | - | - | - | - | - | - |  |  |
| 🇩🇪 | Velocity Racing | - | 0 | 5 | 28 | 0 | 1 | (sold) | 2 | 4 | 6 | 6 | - | - | - | - | - | - | - | - | - | - | - | - | - | - |  |  |
| 🇺🇸 | PulseX | - | 0 | 1 | 2 | 0 | 0 | (bankrupt) | - | 10 | 10 | 11 | - | - | - | - | - | - | - | - | - | - | - | - | - | - |  |  |
| 🇮🇹 | Alpha Tauri | - | - | 0 | 4 | 0 | 0 | (sold) | 6 | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - |  |  |


**Block 2 — sheet rows 30–59**

| 🏁 | Driver lineups per team: | Season 1: | F | Season 2: | H | Season 3: | J | K | Season 4: | M | Season 5: | O | Season 6: | Q | Season 7: | S | Season 8: | U | Season 9: | W | Season 10: | Y | Season 11: | AA | Season 12: | AC | Season 13: | AE | Season 14: | AG | Season 15: | AI | Season 16: | AK | Season 17: | AM | Season 18: | AO | Season 19: | AQ | Season 20: | AS |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Formula Ferrari | Natalie Cruz | Samuel Frinz | Natalie Cruz | Samuel Frinz | Natalie Cruz |  | Samuel Frinz | Natalie Cruz | Samuel Frinz | Natalie Cruz | Mateo Riccu | Mateo Riccu | Samuel Frinz | Mateo Riccu | Samuel Frinz | Mateo Riccu | Samuel Frinz | Mateo Riccu | Samuel Frinz | Mateo Riccu | Samuel Frinz | Mateo Riccu | Samuel Frinz | Mateo Riccu | Jodie Higgins | Mateo Riccu | Jodie Higgins | Jodie Higgins | Kimi Antonelli | Jodie Higgins | Kimi Antonelli | Kimi Antonelli | Jodie Higgins | Kimi Antonelli | John Macak | Kimi Antonelli | John Macak | Kimi Antonelli | John Macak | Kimi Antonelli | John Macak |
| 2 | House Lotus | - | - | - | - | - |  | - | - | - | - | - | - | - | - | - | Andrea Ivanicova | Karim Ali | Andrea Ivanicova | Karim Ali | Andrea Ivanicova | Samuel Dan | Andrea Ivanicova | Samuel Dan | Andrea Ivanicova | Samuel Dan | Andrea Ivanicova | Samuel Dan | Andrea Ivanicova | Samuel Dan | Andrea Ivanicova | Samuel Dan | Mark Gemers | Hoki Hoshi | Mark Gemers | Jodie Higgins | Jodie Higgins | Mark Gemers | Jodie Higgins | Andrew Merimen | Jodie Higgins | Andrew Merimen |
| 3 | McLaren XR | Samuel Kollar | Matthew Stevens | Samuel Kollar | Matthew Stevens | Matthew Stevens |  | Mark Gemers | Mark Gemers | Matthew Stevens | Mark Gemers | Matthew Stevens | Mark Gemers | Matthew Stevens | Mark Gemers | Matthew Stevens | Mark Gemers | John Macak | Mark Gemers | John Macak | Mark Gemers | John Macak | Mark Gemers | John Macak | Mark Gemers | John Macak | John Macak | Joe Leech | John Macak | Darius Kucej | John Macak | Darius Kucej | John Macak | Darius Kucej | Darius Kucej | Bruno Senna | Joe Leech | Chris Brownlee | Bruno Senna | Chris Brownlee | Bruno Senna |  |
| 4 | Everest Motorsport | John Macak | Brychta Gonval | John Macak | Elliot Higgins | John Macak |  | Elliot Higgins | John Macak | Elliot Higgins | John Macak | Elliot Higgins | John Macak | Eric Villenueve | John Macak | Samuel Derrxe | Matthew Stevens | Samuel Derrxe | Matthew Stevens | Samuel Derrxe | Matthew Stevens | Karim Ali | Matthew Stevens | Andrew Merimen | Matthew Stevens | Andrew Merimen | Matthew Stevens | Andrew Merimen | Matthew Stevens | Andrew Merimen | Matthew Stevens | Andrew Merimen | Matthew Stevens | Andrew Merimen | Matthew Stevens | Andrew Merimen | Andrew Merimen | Mark Rosberg | Mark Rosberg | Elliot Higgins |  |  |
| 5 | Jaguar | - | - | - | - | - |  | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | Theo Thomas | Lacy Sixth | Lacy Sixth | Theo Thomas | Lacy Sixth | Pascal Wehrlein | Lacy Sixth | Hoki Hoshi |  | Yuwan Thayakaran |
| 6 | Nihon Design Racing | - | - | - | - | - |  | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | Valentino Rossi | Andrea Ivanicova | Valentino Rossi | Andrea Ivanicova | Valentino Rossi | Carlos Alonso | Valentino Rossi | Carlos Alonso | Valentino Rossi | Carlos Alonso |
| 7 | Renault Sport | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | Anthon Kubica | Matthew Stevens | Anthon Kubica | Matthew Stevens |
| 8 | Honda | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | Kamui Kobayashi | Oliver Bearman | Kamui Kobayashi |  |
| 9 | Audi Sport | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | Samuel Dan | Charles Csuz | Charles Csuz | Theo Thomas | Pascal Wehrlein | Samuel W. Moon | Pascal Wehrlein | Samuel W. Moon |
| 10 | Aston Martin | - | - | - | - | - | - | - | - | - | - | - | Anton Yakushev | Theo Thomas | Theo Thomas | Anton Yakushev | Theo Thomas | Anton Yakushev | Theo Thomas | Anton Yakushev | Theo Thomas | Anton Yakushev | Theo Thomas | Anton Yakushev | Theo Thomas | Chris Brownlee | Theo Thomas | Chris Brownlee | Mateo Riccu | Theo Thomas | Mateo Riccu | Charles Csuz | Mateo Riccu | Liam Lawson | Liam Lawson | Pascal Wehrlein | Liam Lawson | Elliot Higgins | Theo Thomas | Jaan Mardenborough |  |  |
| - | Team Stellaris | Jodie Higgins | Elliot Higgins | Jodie Higgins | Chris Brownlee | Jodie Higgins |  | Chris Brownlee | Jodie Higgins | Chris Brownlee | Jodie Higgins | Chris Brownlee | Jodie Higgins | Chris Brownlee | Jodie Higgins | Chris Brownlee | Jodie Higgins | Chris Brownlee | Jodie Higgins | Chris Brownlee | Chris Brownlee | Elliot Higgins | Chris Brownlee | Elliot Higgins | Elliot Higgins | Samuel Derrxe | - | - | - | - | - | - | - | - | - | - | - | - | Charles Csuz | Mick Schumacher | Charles Csuz |  |
| - | Vanwall Racing | - | - | - | - | - | - | - | - | - | Darius Kucej | Anton Yakushev | Darius Kucej | Elliot Higgins | Darius Kucej | Charles Csuz | Darius Kucej | Charles Csuz | Darius Kucej | Charles Csuz | Darius Kucej | Charles Csuz | Darius Kucej | Charles Csuz | Darius Kucej | Charles Csuz | Darius Kucej | Charles Csuz | Charles Csuz | Taylor Stevio | Samuel Kollar | Taylor Stevio | Taylor Stevio | Sukar Jaka | - | - | - | - | - | - | - | - |
| - | Alpha Tauri | Simon Dunco | Richard Kantorak | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - |
| - | Pulse X | - | - | Simon Dunco | Richard Kantorak | Simon Dunco |  | Richard Kantorak | Simon Dunco | Samuel Kollar | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - |
| - | VW I.D. Racing Team | - | - | - | - | - | - | - | - | - | - | - | - | - | Simon Dunco | Damian Walker | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - |
| - | CycloneFox Motorsports | Samuel Dan | Andrew Merimen | Samuel Dan | Andrew Merimen | Samuel Dan |  | Andrew Merimen | Samuel Dan | Andrew Merimen | Samuel Dan | Andrew Merimen | Samuel Dan | Andrew Merimen | Samuel Dan | Andrew Merimen | Samuel Dan | Andrew Merimen | Samuel Dan | Andrew Merimen | Andrew Merimen | Simon Dunco | Simon Dunco | Karim Ali | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - |
| - | Toyota | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | Joe Leech | Karim Ali | Mark Gemers | Karim Ali | Karim Ali | Samuel Derrxe | - | - | - | - | - | - | - | - | - | - | - | - |
| - | Toyota BMW Motorsports | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | Theo Thomas | Lacy Sixth | - | - | - | - | - | - | - | - | - | - |
| - | Endstone Automotive | - | - | Eric Villenueve | Damian Walker | Eric Villenueve |  | Vitek Vencl | Eric Villenueve | Damian Walker | Joe Leech | Damian Walker | Joe Leech | Damian Walker | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - |
| - | Racing Renault Endstone Automotive | - | - | - | - | - | - | - | - | - | - | - | - | - | Joe Leech | Andrea Ivanicova | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - |
| - | Alpine | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | Joe Leech | Eric Villenueve | Joe Leech | Eric Villenueve | Joe Leech | Eric Villenueve | Joe Leech | Eric Villenueve | Anton Yakushev | Eric Villenueve | Anton Yakushev | Eric Villenueve | Anton Yakushev | Ramon Pooken | Anton Yakushev | Ramon Pooken | Anton Yakushev | Ramon Pooken | Anton Yakushev | Anthon Kubica | Anthon Kubica | Matthew Stevens | - | - | - | - |
| - | Mugen Lexus 無限 | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | Oliver Bearman | Chris Brownlee | Oliver Bearman | Chris Brownlee | - | - | - | - | - | - |
| - | Mugen Honda 無限 | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | Oliver Bearman | Kamui Kobayashi | - | - | - | - |
| - | Blaze Point | - | - | - | - | - | - | - | Samuel Derrxe | Karim Ali | Samuel Derrxe | Karim Ali | Samuel Derrxe | Vitek Vencl | Nicolas Karkels | Karim Ali | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - |
| - | Team Mugen | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | Natalie Cruz | Vitek Vencl | Natalie Cruz | Vitek Vencl | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - |
| - | Raven Racing | Mateo Riccu | Nicolas Karkels | Mateo Riccu | Nicolas Karkels | Charles Csuz |  | Ramon Pooken | Charles Csuz | Ramon Pooken | Charles Csuz | Theo Thomas | Charles Csuz | Natalie Cruz | Ramon Pooken | Elliot Higgins | Ramon Pooken | Elliot Higgins | Ramon Pooken | Elliot Higgins | Ramon Pooken | Samuel Derrxe | Ramon Pooken | Samuel Derrxe | Ramon Pooken | Kimi Antonelli | Ramon Pooken | Kimi Antonelli | Mark Gemers | Chris Brownlee | Mark Gemers | Chris Brownlee | Charles Csuz | Samuel Dan | - | - | - | - | - | - | - | - |
| - | RedBull Racing | Charles Csuz | Chris Brownlee | Charles Csuz | Brychta Gonval | Nicolas Karkels |  | Samuel Kollar | Nicolas Karkels | Vitek Vencl | Nicolas Karkels | Ramon Pooken | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - |
| - | Mercedes-Benz Autosport | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | Elliot Higgins | Samuel Derrxe | Elliot Higgins | Joe Leech | Elliot Higgins | Joe Leech | Joe Leech | Logan Sargeant | Joe Leech | Elliot Higgins | - | - | - | - | - | - |
| - | Velocity Racing | Darius Kucej | Anton Yakushev | Darius Kucej | Anton Yakushev | Darius Kucej |  | Anton Yakushev | Darius Kucej | Anton Yakushev | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - |


**Block 3 — sheet rows 62–63**

| GEN 1 - V8 era | GEN 2 - early Naturally Aspirated V12 era | H | GEN 3 - Heavy Twin-Turbo V12 era | GEN 4 - Max spec V12 era | GEN 4 EVO - Limitless | GEN 5 - Blown Turbo V12 era |
|---|---|---|---|---|---|---|
|  |  | THE EXTENDED SEASONS (28-30races) |  |  |  |  |


**Block 4 — sheet rows 65–371**

| 1 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Team name: | Ferrari | Ferrari | Ferrari | Ferrari | Formula Ferrari | Formula Ferrari | Formula Ferrari | Formula Ferrari | Formula Ferrari | Formula Ferrari | Formula Ferrari | Formula Ferrari | Formula Ferrari | Formula Ferrari | Formula Ferrari | Formula Ferrari | Formula Ferrari | Formula Ferrari | Formula Ferrari |  |
| 1 | Team CEO: | Charles Ascari | Charles Ascari | Charles Ascari | Charles Ascari | Antonio Giovinazzi | Antonio Giovinazzi | Antonio Giovinazzi | Antonio Giovinazzi | Antonio Giovinazzi | Antonio Giovinazzi | Antonio Giovinazzi | Antonio Giovinazzi | Antonio Giovinazzi | Antonio Giovinazzi | Antonio Giovinazzi | Antonio Giovinazzi | Antonio Giovinazzi | Antonio Giovinazzi | Mateo Riccu |  |
| 1 | Head of Engineering: | Claudio Lombardi | Claudio Lombardi | Claudio Lombardi | Claudio Lombardi | Claudio Lombardi | Gianpiero Lambiasse | Gianpiero Lambiasse | Gianpiero Lambiasse | Gianpiero Lambiasse | Gianpiero Lambiasse | Gianpiero Lambiasse | Gianpiero Lambiasse | Gianpiero Lambiasse | Gianpiero Lambiasse | Gianpiero Lambiasse | Gianpiero Lambiasse | Gianpiero Lambiasse | Andréas De Tomassi | Andréas De Tomassi |  |
| 1 | Engine supplier: | Ferrari | Ferrari | Ferrari | Ferrari | Ferrari | Ferrari | Ferrari | Ferrari | Ferrari | Ferrari | Ferrari | Ferrari | Ferrari | Ferrari | Ferrari | Ferrari | Ferrari | Ferrari | Ferrari |  |
| 1 | Enine model: | FlareDrive1 | FlareDrive2 | FlareDrive3 | FlareDrive4 | FlareEvo1 | FlareEvo2 | FlareEvo3 | Flare2Evo1 | Flare2Evo2 | Flare2Evo3+ | Flare2Evo4+ | NexxtDrive1 | NexxtDrive2 | NexxtDrive3 | NexxtDrive4 | ND5-Saturn | ND6-Saturn | ND7-Saturn | ND8-Saturn |  |
| 1 | Car model name: | FFX1 | FFX2 | FFX3 | FFX4 | FFXevo1 | FFXevo2 | FFXevo3 | FFXE1 | FFXE2 | FFXE3 | FFXE4 | FFXE5 | FFXE6 | FFXE7 | FFXE8 | FFXE ''FlameGod'' | FF-17 | FF-18 | FF-19 |  |
| 1 | Wins scored: | 1 | 1 | 3 | 1 | 1 | 5 | 18 | 3 | 3 | 8 | 3 | 7 | 3 | 2 | 3 | 4 | 1 | 4 | 0 |  |
| 1 | Podiums scored: | 2 | 3 | 5 | 3 | 4 | 18 | 27 | 14 | 8 | 15 | 18 | 16 | 7 | 9 | 10 | 9 | 8 | 15 | 0 |  |
| 1 | Championship finish: | 5 | 9 | 4 | 7 | 8 | 1 | 1 | 2 | 4 | 1 | 2 | 1 | 4 | 4 | 3 | 3 | 4 | 1 | - |  |
| 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 2 | Team name: | AlphaTauri |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Team CEO: | Fred Vasseur |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Head of Engineering: | Laurent Mekies |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Engine supplier: | Jaguar |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Enine model: | Scar001 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Car model name: | AT01 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Wins scored: | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Podiums scored: | 4 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Championship finish: | 6 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 2 | Team name: |  | PulseX | PulseX | PulseX | - | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Team CEO: |  | Jules Bianchi | Jules Bianchi | Jules Bianchi | - | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Head of Engineering: |  | Oliver Oaks | Oliver Oaks | Oliver Oaks | - | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Engine supplier: |  | VolksWagen | VolksWagen | VolksWagen | - | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Enine model: |  | FVW-1 | FVW-2 | FVW-3 | - | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Car model name: |  | PX01 | PX02 | PX03 | - | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Wins scored: |  | 1 | 0 | 0 | - | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Podiums scored: |  | 2 | 0 | 0 | - | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Championship finish: |  | 10 | 10 | 11 | - | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 2 | Team name: |  |  |  |  |  |  | VW I.D. Racing Team |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Team CEO: |  |  |  |  |  |  | Oscar Thompson |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Head of Engineering: |  |  |  |  |  |  | Laurent Mekies |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Engine supplier: |  |  |  |  |  |  | VolksWagen |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Enine model: |  |  |  |  |  |  | FVW-4twc |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Car model name: |  |  |  |  |  |  | ID7x |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Wins scored: |  |  |  |  |  |  | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Podiums scored: |  |  |  |  |  |  | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Championship finish: |  |  |  |  |  |  | 10 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 2 | Team name: |  |  |  |  |  |  |  | Lotus Formula X | Lotus Formula X | Lotus Formula X | Lotus Formula X | Lotus Formula X | Lotus Formula X | Lotus Formula X | Lotus Formula X | Lotus Formula X | Lotus Formula X | House Lotus | House Lotus |  |
| 2 | Team CEO: |  |  |  |  |  |  |  | Ross Brawn | Ross Brawn | Ross Brawn | Ross Brawn | Ross Brawn | Ross Brawn | Ross Brawn | Ross Brawn | Ross Brawn | David Palmer | Martin Masotti | Martin Masotti |  |
| 2 | Head of Engineering: |  |  |  |  |  |  |  | Ross Brawn | Ross Brawn | Ross Brawn | Ross Brawn | Ross Brawn | Ross Brawn | Ross Brawn | Ross Brawn | Ricciardo Serra | Ricciardo Serra | Adrian Newey | Adrian Newey |  |
| 2 | Engine supplier: |  |  |  |  |  |  |  | Lotus Engines | Lotus Engines | Lotus Engines | Lotus Engines | Lotus Engines | Lotus Engines | Lotus Engines | Lotus Engines | Lotus Engines | Lotus Engines | Cosworth | Cosworth |  |
| 2 | Enine model: |  |  |  |  |  |  |  | Eyra1 | Eyra2 | Eyra3 | Nyra | Lyre | Lyre-X | Lyre-X2 | Onrey | Aurey | Wyrtron | CERSa | CERSb |  |
| 2 | Car model name: |  |  |  |  |  |  |  | Type-01 | Type-02 | Type-03 | Type-04 | Type-05 | Type-06 | Type-07 | Type-08 | Type-09 | Type-10 | LOTUS-18A | LOTUS-18B |  |
| 2 | Wins scored: |  |  |  |  |  |  |  | 4 | 5 | 7 | 1 | 4 | 9 | 4 | 2 | 1 | 0 | 6 | 0 |  |
| 2 | Podiums scored: |  |  |  |  |  |  |  | 9 | 11 | 14 | 5 | 12 | 15 | 15 | 11 | 2 | 2 | 12 | 0 |  |
| 2 | Championship finish: |  |  |  |  |  |  |  | 4 | 3 | 2 | 6 | 2 | 1 | 3 | 2 | 11 | 10 | 2 | - |  |
| 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 3 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 3 | Team name: | McLaren | McLaren | McLaren | McLaren | McLaren | McLaren FXRT | McLaren FXRT | McLaren FXRT | McLaren FXRT | McLaren FXRT | McLaren FXRT | McLaren FXRT | McLaren FXRT | McLaren FXRT | McLaren FXRT | McLaren FXRT | McLaren FXRT | McLaren XR | McLaren XR |  |
| 3 | Team CEO: | Ron Dennis | Ron Dennis | Ron Dennis | Ron Dennis | Ron Dennis | Ron Dennis | Zak Brown | Zak Brown | Zak Brown | Zak Brown | Zak Brown | Zak Brown | Zak Brown | Zak Brown | Zak Brown | Zak Brown | Zak Brown | Andrea Stella | Andrea Stella |  |
| 3 | Head of Engineering: | Mika Häkkinen | Mika Häkkinen | Mika Häkkinen | Mika Häkkinen | Mika Häkkinen | Mika Häkkinen | Mika Häkkinen | Mika Häkkinen | Mika Häkkinen | Ian L'Rannt | Ian L'Rannt | Ian L'Rannt | Ian L'Rannt | Ian L'Rannt | Ian L'Rannt | Ian L'Rannt | Ian L'Rannt | Ian L'Rannt | Ian L'Rannt |  |
| 3 | Engine supplier: | McLaren Engines | McLaren Engines | McLaren Engines | McLaren Engines | McLaren Engines | McLaren Engines | McLaren Engines | McLaren Engines | McLaren Engines | McLaren Engines | McLaren Engines | McLaren Engines | McLaren Engines | McLaren Engines | McLaren Engines | McLaren Engines | McLaren Engines | Mercedes | Mercedes |  |
| 3 | Enine model: | V8GT1 | V8GT2 | V8GT3 | V8GT4 | V12GT1 | V12GT2 | V12GT3 | ML12-TT1 | ML12-TT2 | ML-12ATBS1 | ML-12ATBS2 | ML-12.1 Max | ML-12.2 Max | ML-12.3 Max | ML-12.4 Max | MLE-12C-S1600M | MLE-V12BTTa | EQX-e18 | EQX-e19 |  |
| 3 | Car model name: | MCL1 | MCL2 | MCL3 | MCL4 | MCL5 | MCL6 | MCL7 | MCL8 | MCL9 | MCL10 | MCL11 | MCL12 | MCL13 | MCL14 | MCL15 | MCL16 | MCL17 | MCL-XR | MCL-XR/2 |  |
| 3 | Wins scored: | 1 | 2 | 4 | 2 | 4 | 5 | 2 | 1 | 4 | 4 | 2 | 3 | 3 | 8 | 15 | 3 | 7 | 4 | 0 |  |
| 3 | Podiums scored: | 5 | 4 | 13 | 8 | 10 | 11 | 9 | 8 | 9 | 11 | 5 | 11 | 13 | 15 | 23 | 14 | 18 | 7 | 0 |  |
| 3 | Championship finish: | 3 | 8 | 2 | 2 | 3 | 3 | 5 | 5 | 5 | 3 | 3 | 3 | 3 | 1 | 1 | 2 | 2 | 3 | - |  |
| 3 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 4 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 4 | Team name: | Everest Motorsport | Everest Motorsport | Everest Motorsport | Everest Motorsport | Everest Motorsport | Everest Motorsport | Everest Motorsport | Everest Motorsport | Everest Motorsport | Everest Motorsport | Everest Motorsport | Everest Motorsport | Everest Motorsport | Everest Motorsport | Everest Motorsport | Everest Motorsport | Everest Motorsport | Everest Motorsport | Everest Motorsport |  |
| 4 | Team CEO: | Nico Rosberg | Nico Rosberg | Nico Rosberg | Nico Rosberg | Nico Rosberg | Nico Rosberg | Nico Rosberg | Nico Rosberg | Nico Rosberg | Mika Häkkinen | Mika Häkkinen | Mika Häkkinen | Mika Häkkinen | Mika Häkkinen | Mika Häkkinen | Carlo Franchi | Carlo Franchi | Carlo Franchi | Carlo Franchi |  |
| 4 | Head of Engineering: | Ross Brawn | Ross Brawn | Ross Brawn | Ross Brawn | Jonas Coleman | Jonas Coleman | Jonas Coleman | Frederic LaRossa | Frederic LaRossa | Frederic LaRossa | Frederic LaRossa | Frederic LaRossa | Frederic LaRossa | Frederic LaRossa | Andréas De Tomassi | Andréas De Tomassi | Andréas De Tomassi | Mark Williams | Fritz Hanstein |  |
| 4 | Engine supplier: | Cupra | Cupra | Cupra | Cupra | Mazda | Mazda | Mazda | Porsche | Porsche | Porsche | Porsche | Porsche | Porsche | Porsche | Porsche | Porsche | Porsche | Porsche | Porsche |  |
| 4 | Enine model: | Solstice 1 | Solstice 2 | Solstice 3 | Solstice 4 | RenesisE1000 | RenesisE1100 | RenesisE1200 | Mission1-12tt | Mission2-12tt | Mission3-12tt | Mission4-12tt | Mission5-12tt | Mission6-12tt | Mission7-12tt | Mission8-12tt | Mission9-12tt | MissionX-12tt | Mission11-12tt | Mission12-12tt |  |
| 4 | Car model name: | EVM1 | EVM2 | EVM3 | EVM4 | EVM5 | EVM6 | EVM7 | EVM8 | EVM9 | EVM10 | EVMII | EVM12 | EVM13 | EVM14 | EVM15 | EVM16 | EVM17 | EVM18 | EVM19 |  |
| 4 | Wins scored: | 2 | 2 | 4 | 3 | 0 | 0 | 0 | 1 | 0 | 0 | 11 | 3 | 1 | 4 | 1 | 3 | 8 | 1 | 0 |  |
| 4 | Podiums scored: | 8 | 8 | 8 | 6 | 7 | 0 | 3 | 4 | 2 | 6 | 22 | 9 | 12 | 13 | 7 | 6 | 17 | 7 | 0 |  |
| 4 | Championship finish: | 4 | 1 | 5 | 5 | 4 | 8 | 8 | 9 | 10 | 6 | 1 | 4 | 2 | 2 | 4 | 6 | 1 | 4 | - |  |
| 4 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 5 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 5 | Team name: | Cyclone Fox Motorsport | Cyclone Fox Motorsport | Cyclone Fox Motorsport | Cyclone Fox Motorsport | Cyclone Fox Motorsport | NEOM Cyclone Fox Motorsport | NEOM Cyclone Fox Motorsport | NEOM Cyclone Fox Motorsport | NEOM Motorsport - CycloneFox | CycloneFox Cadillac | CycloneFox Cadillac |  |  |  |  |  |  |  |  |  |
| 5 | Team CEO: | Samuel Dan | Samuel Dan | Samuel Dan | Samuel Dan | Samuel Dan | Samuel Dan | Samuel Dan | Samuel Dan | Samuel Dan | Michael Andretti | Michael Andretti |  |  |  |  |  |  |  |  |  |
| 5 | Head of Engineering: | Frederic LaRossa | Frederic LaRossa | Frederic LaRossa | Frederic LaRossa | Frederic LaRossa | René Luvring | René Luvring | René Luvring | René Luvring | George Garett | George Garett |  |  |  |  |  |  |  |  |  |
| 5 | Engine supplier: | Velocity-Tec | Velocity-Tec | Velocity-Tec | Velocity-Tec | Lexus | Lexus | Lexus | Lexus | Cadillac | Cadillac | Cadillac |  |  |  |  |  |  |  |  |  |
| 5 | Enine model: | Vortex1 | Vortex2 | Vortex3 | Vortex4 | L1 | L2 | L3 | L4 | Thunder1 | Thunder2 | Thunder3 |  |  |  |  |  |  |  |  |  |
| 5 | Car model name: | CF1 | CF2 | CF3 | CF4 | CF50 | CF51 | CF52 | CF80 | CF81 | CF82 | CF83 |  |  |  |  |  |  |  |  |  |
| 5 | Wins scored: | 10 | 2 | 1 | 4 | 2 | 1 | 0 | 1 | 1 | 2 | 0 |  |  |  |  |  |  |  |  |  |
| 5 | Podiums scored: | 19 | 7 | 2 | 10 | 5 | 5 | 3 | 5 | 9 | 4 | 0 |  |  |  |  |  |  |  |  |  |
| 5 | Championship finish: | 1 | 2 | 9 | 3 | 5 | 7 | 7 | 7 | 6 | 9 | 10 |  |  |  |  |  |  |  |  |  |
| 5 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 2 | Team name: |  |  |  |  |  |  |  |  |  |  |  | Toyota | Toyota | Toyota |  |  |  |  |  |  |
| 2 | Team CEO: |  |  |  |  |  |  |  |  |  |  |  | Makeo Wanato | Makeo Wanato | Makeo Wanato |  |  |  |  |  |  |
| 2 | Head of Engineering: |  |  |  |  |  |  |  |  |  |  |  | Ido Takada | Ido Takada | Ido Takada |  |  |  |  |  |  |
| 2 | Engine supplier: |  |  |  |  |  |  |  |  |  |  |  | Toyota | Toyota | Toyota |  |  |  |  |  |  |
| 2 | Enine model: |  |  |  |  |  |  |  |  |  |  |  | GT-1 | GT-2 | GT-3 |  |  |  |  |  |  |
| 2 | Car model name: |  |  |  |  |  |  |  |  |  |  |  | TGT1 | TGT2 | TGT3 |  |  |  |  |  |  |
| 2 | Wins scored: |  |  |  |  |  |  |  |  |  |  |  | 2 | 1 | 0 |  |  |  |  |  |  |
| 2 | Podiums scored: |  |  |  |  |  |  |  |  |  |  |  | 8 | 4 | 1 |  |  |  |  |  |  |
| 2 | Championship finish: |  |  |  |  |  |  |  |  |  |  |  | 5 | 7 | 10 |  |  |  |  |  |  |
| 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 2 | Team name: |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Toyota BMW Motorsport |  |  |  |  |  |
| 2 | Team CEO: |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Kazuki Nakajima |  |  |  |  |  |
| 2 | Head of Engineering: |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Ido Takada |  |  |  |  |  |
| 2 | Engine supplier: |  |  |  |  |  |  |  |  |  |  |  |  |  |  | BMW |  |  |  |  |  |
| 2 | Enine model: |  |  |  |  |  |  |  |  |  |  |  |  |  |  | M315s |  |  |  |  |  |
| 2 | Car model name: |  |  |  |  |  |  |  |  |  |  |  |  |  |  | MK.IV |  |  |  |  |  |
| 2 | Wins scored: |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 2 |  |  |  |  |  |
| 2 | Podiums scored: |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 4 |  |  |  |  |  |
| 2 | Championship finish: |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 8 |  |  |  |  |  |
| 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 2 | Team name: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Jaguar | Jaguar | Jaguar | Jaguar |  |
| 2 | Team CEO: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Gerhard Hill | Gerhard Hill | Gerhard Hill | Gerhard Hill |  |
| 2 | Head of Engineering: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Ido Takada | Ido Takada | Ido Takada | John Barnard |  |
| 2 | Engine supplier: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | BMW | BMW | Jaguar | Jaguar |  |
| 2 | Enine model: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | M416rs | M517 | JE18A | JE18B |  |
| 2 | Car model name: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | X-Type | X-Type MK.II | X-Type MK.III | X-Type MK.IV |  |
| 2 | Wins scored: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 5 | 3 | 1 | 0 |  |
| 2 | Podiums scored: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 12 | 7 | 7 | 0 |  |
| 2 | Championship finish: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 5 | 5 | - |  |
| 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 6 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 6 | Team name: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Yamaha Racing | Yamaha Racing | Yamaha Racing | Nihon Design Yamaha |  |
| 6 | Team CEO: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Fernando Alonso | Fernando Alonso | Fernando Alonso | Fernando Alonso |  |
| 6 | Head of Engineering: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Frederic LaRossa | Frederic LaRossa | Frederic LaRossa | Tsutomu Tomita |  |
| 6 | Engine supplier: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Yamaha | Yamaha | Yamaha | Yamaha |  |
| 6 | Enine model: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | SongBird M-Spec | SongBird2000bt | SongBird3000bt | SongBird4000bt |  |
| 6 | Car model name: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | YRX-16 | YRX-17 | YRX-18 | ND-Y19 |  |
| 6 | Wins scored: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 0 | 2 | 0 |  |
| 6 | Podiums scored: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 6 | 3 | 7 | 0 |  |
| 6 | Championship finish: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 5 | 9 | 6 | - |  |
| 6 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 7 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 7 | Team name: | - | Endstone Automotive | Endstone Automotive | Endstone Automotive | Endstone Automotive | Endstone Automotive |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 7 | Team CEO: | - | Damian Walker | Damian Walker | Damian Walker | Damian Walker | Damian Walker |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 7 | Head of Engineering: | - | Ido Takada | Ido Takada | Ido Takada | Théo Pourschiere | Théo Pourschiere |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 7 | Engine supplier: | - | Toyota | Toyota | Toyota | Renault | Renault |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 7 | Enine model: | - | RZ-1 | RZ-2 | RZ-3 | A10-V12 | A11-V12 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 7 | Car model name: | - | Ender01 | Ender02 | Ender03 | ES5 | ES-A11 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 7 | Wins scored: | - | 2 | 1 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 7 | Podiums scored: | - | 7 | 5 | 2 | 1 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 7 | Championship finish: | - | 7 | 7 | 9 | 10 | 10 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 7 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 2 | Team name: |  |  |  |  |  |  | Racing Endstone Renault Autom. |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Team CEO: |  |  |  |  |  |  | James Piquet |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Head of Engineering: |  |  |  |  |  |  | Otmar Szafnauer |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Engine supplier: |  |  |  |  |  |  | Renault |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Enine model: |  |  |  |  |  |  | A12-V12 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Car model name: |  |  |  |  |  |  | ERA-712 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Wins scored: |  |  |  |  |  |  | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Podiums scored: |  |  |  |  |  |  | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Championship finish: |  |  |  |  |  |  | 9 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 2 | Team name: |  |  |  |  |  |  |  | Alpine | Alpine | Alpine | Alpine | Alpine | Alpine | Alpine | Alpine | Alpine | Alpine | Alpine |  |  |
| 2 | Team CEO: |  |  |  |  |  |  |  | James Piquet | James Piquet | Robert Kubica | Robert Kubica | Robert Kubica | Robert Kubica | Robert Kubica | Robert Kubica | Robert Kubica | Robert Kubica | Leon Jean-Pierre Salot |  |  |
| 2 | Head of Engineering: |  |  |  |  |  |  |  | Otmar Szafnauer | Otmar Szafnauer | Laurent Mekies | Laurent Mekies | Laurent Mekies | Laurent Mekies | Laurent Mekies | Laurent Mekies | Laurent Mekies | Yuri Vikennen | Yuri Vikennen |  |  |
| 2 | Engine supplier: |  |  |  |  |  |  |  | Renault | Renault | Renault | Renault | Renault | Renault | Renault | Renault | Renault | Renault | Renault |  |  |
| 2 | Enine model: |  |  |  |  |  |  |  | A1000-HTT | A1100-HTT | A2000-ATT | A2100-ATT | A3000-MTT | A3100-MTT | A3200-MTT | A3300-MTT | A4800-MTT | A5000-BTT | A5100-BTT |  |  |
| 2 | Car model name: |  |  |  |  |  |  |  | A38 | A39 | A410 | A411 | A512 | A513 | A514 | A515 | A616 | A717 | A718 |  |  |
| 2 | Wins scored: |  |  |  |  |  |  |  | 0 | 0 | 1 | 2 | 0 | 0 | 1 | 0 | 0 | 2 | 4 |  |  |
| 2 | Podiums scored: |  |  |  |  |  |  |  | 0 | 0 | 4 | 7 | 2 | 3 | 2 | 3 | 2 | 5 | 5 |  |  |
| 2 | Championship finish: |  |  |  |  |  |  |  | 10 | 9 | 8 | 5 | 9 | 9 | 9 | 7 | 10 | 7 | 7 |  |  |
| 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 2 | Team name: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Renault Sport |  |
| 2 | Team CEO: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Leon Jean-Pierre Salot |  |
| 2 | Head of Engineering: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Frederic LaRossa |  |
| 2 | Engine supplier: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Renault |  |
| 2 | Enine model: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | A5200-BTT |  |
| 2 | Car model name: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | R19 |  |
| 2 | Wins scored: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |  |
| 2 | Podiums scored: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |  |
| 2 | Championship finish: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | - |  |
| 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 8 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 8 | Team name: |  |  |  | Blaze Point | Blaze Point | Blaze Point | Blaze Point |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 8 | Team CEO: |  |  |  | Lawrence Baretto | Lawrence Baretto | Lawrence Baretto | Lawrence Baretto |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 8 | Head of Engineering: |  |  |  | Denis Chevrier | Denis Chevrier | Denis Chevrier | Denis Chevrier |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 8 | Engine supplier: |  |  |  | KTM | Maserati | Maserati | Maserati |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 8 | Enine model: |  |  |  | VikingV8-100 | Tourer1 | Tourer2 | Tourer3 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 8 | Car model name: |  |  |  | BP1 | BP2 | BP3 | BP4 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 8 | Wins scored: |  |  |  | 2 | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 8 | Podiums scored: |  |  |  | 5 | 4 | 1 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 8 | Championship finish: |  |  |  | 8 | 7 | 9 | 11 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 8 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 2 | Team name: |  |  |  |  |  |  |  | Team Mugen | Team Mugen |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Team CEO: |  |  |  |  |  |  |  | Satoru Nakajima | Satoru Nakajima |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Head of Engineering: |  |  |  |  |  |  |  | Naoki Tokunaga | Naoki Tokunaga |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Engine supplier: |  |  |  |  |  |  |  | Mazda | Mazda |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Enine model: |  |  |  |  |  |  |  | R12a | R12b |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Car model name: |  |  |  |  |  |  |  | M08 | M09 |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Wins scored: |  |  |  |  |  |  |  | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Podiums scored: |  |  |  |  |  |  |  | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Championship finish: |  |  |  |  |  |  |  | 11 | 11 |  |  |  |  |  |  |  |  |  |  |  |
| 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 2 | Team name: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Mugen Lexus 無限 | Mugen Lexus 無限 | Mugen Honda 無限 |  |  |
| 2 | Team CEO: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Satoru Nakajima | Satoru Nakajima | Satoru Nakajima |  |  |
| 2 | Head of Engineering: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Ayao Komatsu | Ayao Komatsu | Ayao Komatsu |  |  |
| 2 | Engine supplier: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Lexus | Lexus | Honda |  |  |
| 2 | Enine model: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | L7 | L8 | CXR-1000 |  |  |
| 2 | Car model name: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | M16 | M17 | MH-18 |  |  |
| 2 | Wins scored: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 1 | 1 |  |  |
| 2 | Podiums scored: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 3 | 3 | 5 |  |  |
| 2 | Championship finish: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 9 | 6 | 8 |  |  |
| 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 2 | Team name: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Honda |  |
| 2 | Team CEO: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Ayao Komatsu |  |
| 2 | Head of Engineering: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Ido Takada |  |
| 2 | Engine supplier: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Honda |  |
| 2 | Enine model: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | CXR-2000 |  |
| 2 | Car model name: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | H-19 |  |
| 2 | Wins scored: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |  |
| 2 | Podiums scored: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |  |
| 2 | Championship finish: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | - |  |
| 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 2 | Team name: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | NEOM Audi Sport | NEOM Audi Sport | Audi Sport |  |
| 2 | Team CEO: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Felix Rastt | Felix Rastt | James Vowles |  |
| 2 | Head of Engineering: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Bruno Famin | Bruno Famin | Jonathan Wheatly |  |
| 2 | Engine supplier: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Audi | Audi | Audi |  |
| 2 | Enine model: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Revv1a | Revv1b | Revv2a |  |
| 2 | Car model name: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Q-Tron17 | Q-Tron18 | RQ19 |  |
| 2 | Wins scored: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 | 0 |  |
| 2 | Podiums scored: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 3 | 3 | 0 |  |
| 2 | Championship finish: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 8 | 9 | - |  |
| 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 9 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 9 | Team name: | Raven Racing | Raven Racing | Raven Racing | Raven Racing | Raven Racing | Raven Racing | Raven Racing | Raven Racing | Raven Racing | Raven Racing | Raven Racing | Raven Racing | Raven Racing | Raven Racing | Raven Racing | Raven Racing |  |  |  |  |
| 9 | Team CEO: | Sir William Dawes | Sir William Dawes | Sir William Dawes | Sir William Dawes | Sir William Dawes | Sir William Dawes | Martin Masotti | Martin Masotti | Martin Masotti | Martin Masotti | Martin Masotti | Martin Masotti | Martin Masotti | Martin Masotti | Martin Masotti | Martin Masotti |  |  |  |  |
| 9 | Head of Engineering: | James Vowles | James Vowles | James Vowles | James Vowles | James Vowles | James Vowles | James Vowles | Charlie Whiting | Charlie Whiting | Charlie Whiting | Charlie Whiting | Yuri Vikennen | Yuri Vikennen | Yuri Vikennen | Yuri Vikennen | Yuri Vikennen |  |  |  |  |
| 9 | Engine supplier: | Lotus Engines | Lotus Engines | Lotus Engines | Lotus Engines | BMW | BMW | BMW | BMW | BMW | Lexus | Lexus | Audi | Audi | Audi | Audi | Audi |  |  |  |  |
| 9 | Enine model: | Wrath 1 | Wrath 2 | Wrath 3 | Wrath 4 | M10 | M11 | M12 | M20 | M21 | L5 | L6 | Claw: Model A | Claw: Model B | Claw: Model C | Claw: Model D | Claw: Model Eevo |  |  |  |  |
| 9 | Car model name: | RR1 | RR2 | RR3 | RR4 | RR5 | RR6 | RR7 | RR8 | RR9 | RR10 | RR11 | RR12 | RR13 | RR14 | RR15 | RR16 |  |  |  |  |
| 9 | Wins scored: | 1 | 2 | 2 | 2 | 1 | 0 | 0 | 2 | 1 | 0 | 0 | 3 | 2 | 1 | 0 | 2 |  |  |  |  |
| 9 | Podiums scored: | 4 | 4 | 9 | 9 | 4 | 4 | 3 | 6 | 2 | 4 | 5 | 5 | 7 | 5 | 6 | 4 |  |  |  |  |
| 9 | Championship finish: | 7 | 6 | 3 | 4 | 6 | 6 | 6 | 8 | 8 | 7 | 8 | 6 | 6 | 5 | 6 | 7 |  |  |  |  |
| 9 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 10 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 10 | Team name: | RedBull Racing | RedBull Racing | RedBull Racing | RedBull Racing | RedBull Racing |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 10 | Team CEO: | Christian Horner | Christian Horner | Christian Horner | Christian Horner | Christian Horner |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 10 | Head of Engineering: | Pierre Waché | Pierre Waché | Pierre Waché | Pierre Waché | Pierre Waché |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 10 | Engine supplier: | Infinity | Infinity | Infinity | Infinity | Infinity |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 10 | Enine model: | IFM-1 | IFM-2 | IFM-3 | IFM-4 | IFM-5xii |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 10 | Car model name: | RB1 | RB2 | RB3 | RB4 | RB5 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 10 | Wins scored: | 0 | 2 | 1 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 10 | Podiums scored: | 1 | 7 | 1 | 2 | 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 10 | Championship finish: | 9 | 5 | 8 | 10 | 9 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 10 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 2 | Team name: |  |  |  |  |  | Aston Martin RedBull Racing | Aston Martin RedBull Racing | Aston Martin RedBull Racing | Aston Martin RedBull Racing | Aston Martin RedBull Racing | Aston Martin RedBull Racing | Aston Martin RedBull Racing | Aston Martin RedBull Racing | Aston Martin RedBull Racing | Aston Martin RedBull Racing | Aston Martin RedBull Racing | Aston Martin RedBull Racing | Aston Martin RedBull Racing | Aston Martin |  |
| 2 | Team CEO: |  |  |  |  |  | Christian Horner | Christian Horner | Christian Horner | Christian Horner | Christian Horner | Christian Horner | Christian Horner | Christian Horner | Christian Horner | Christian Horner | Christian Horner | Christian Horner | Christian Horner | Gianpiero Lambiasse |  |
| 2 | Head of Engineering: |  |  |  |  |  | John Barnard | Adrian Newey | Adrian Newey | Adrian Newey | Adrian Newey | Adrian Newey | Adrian Newey | Adrian Newey | Adrian Newey | Adrian Newey | Adrian Newey | Adrian Newey | Jonas Coleman | Jonas Coleman |  |
| 2 | Engine supplier: |  |  |  |  |  | Aston Martin | Aston Martin | Aston Martin | Aston Martin | Aston Martin | Aston Martin | Aston Martin | Aston Martin | Aston Martin | Aston Martin | Aston Martin | Aston Martin | Aston Martin | Aston Martin |  |
| 2 | Enine model: |  |  |  |  |  | AM:V12-001 | AM:V12-002 | AM:V12-003 | AM:V12-004 | AM:V12-005 | AM:V12-006 | AM:V12-007 | AM:V12-008 | AM:V12-009 | AM:V12-010 | AM:V12-011 | AM:V12-012 | AM:V12-013 | AM:V12-014 |  |
| 2 | Car model name: |  |  |  |  |  | AMR-RB6 | AMR-RB7 | AMR-RB8 | AMR-RB9 | AMR-RB10 | AMR-RB11 | AMR-RB12 | AMR-RB13 | AMR-RB14 | AMR-RB15 | AMR-RB16 | AMR-RB17 | AMR-RB18 | AMR-19 |  |
| 2 | Wins scored: |  |  |  |  |  | 4 | 5 | 2 | 2 | 1 | 1 | 2 | 2 | 2 | 1 | 3 | 2 | 1 | 0 |  |
| 2 | Podiums scored: |  |  |  |  |  | 12 | 22 | 8 | 9 | 6 | 3 | 5 | 2 | 6 | 6 | 10 | 6 | 4 | 0 |  |
| 2 | Championship finish: |  |  |  |  |  | 5 | 2 | 3 | 2 | 4 | 7 | 7 | 8 | 7 | 5 | 4 | 3 | 10 | - |  |
| 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 2 | Team name: |  |  |  |  |  |  |  |  |  |  |  |  | Mercedes-Benz Autosport | Mercedes-Benz Autosport | Mercedes-Benz Autosport | Mercedes-Benz Autosport | Mercedes-Benz Autosport |  |  |  |
| 2 | Team CEO: |  |  |  |  |  |  |  |  |  |  |  |  | Luciano Partacini | Luciano Partacini | Luciano Partacini | Luciano Partacini | Luciano Partacini |  |  |  |
| 2 | Head of Engineering: |  |  |  |  |  |  |  |  |  |  |  |  | Herman Tiller | Herman Tiller | Herman Tiller | Herman Tiller | Herman Tiller |  |  |  |
| 2 | Engine supplier: |  |  |  |  |  |  |  |  |  |  |  |  | Mercedes | Mercedes | Mercedes | Mercedes | Mercedes |  |  |  |
| 2 | Enine model: |  |  |  |  |  |  |  |  |  |  |  |  | QX600 | QX700 | QX800 | QX800+ | EQX-1017 |  |  |  |
| 2 | Car model name: |  |  |  |  |  |  |  |  |  |  |  |  | W01 | W02 | W03 | W04 | W05 |  |  |  |
| 2 | Wins scored: |  |  |  |  |  |  |  |  |  |  |  |  | 0 | 1 | 0 | 1 | 0 |  |  |  |
| 2 | Podiums scored: |  |  |  |  |  |  |  |  |  |  |  |  | 1 | 3 | 1 | 4 | 0 |  |  |  |
| 2 | Championship finish: |  |  |  |  |  |  |  |  |  |  |  |  | 10 | 8 | 9 | 8 | 11 |  |  |  |
| 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 2 | Team name: |  |  |  |  | Vanwall Racing | Vanwall Racing | Vanwall Racing | Vanwall Racing | Vanwall Racing | Vanwall Racing | Vanwall Racing | Vanwall Racing | Vanwall Racing | Vanwall Racing | Vanwall Racing | Vanwall Racing |  |  |  |  |
| 2 | Team CEO: |  |  |  |  | Henry Vanderwell | Henry Vanderwell | Henry Vanderwell | Darius Kucej | Darius Kucej | Darius Kucej | Darius Kucej | Darius Kucej | Jensen Howard | Jensen Howard | Jensen Howard | Jensen Howard |  |  |  |  |
| 2 | Head of Engineering: |  |  |  |  | Henry Vanderwell | Henry Vanderwell | Henry Vanderwell | Jonas Coleman | Jonas Coleman | Jonas Coleman | Jonas Coleman | Jonas Coleman | Jonas Coleman | Jonas Coleman | Jonas Coleman | Hans Gunstein |  |  |  |  |
| 2 | Engine supplier: |  |  |  |  | Lamborghini | Lamborghini | Lamborghini | Lamborghini | Lamborghini | Lamborghini | Lamborghini | Lamborghini | Lamborghini | Lamborghini | Lamborghini | Ford |  |  |  |  |
| 2 | Enine model: |  |  |  |  | Flow12-1 | Flow12-2 | Flow12-3 | Pasante12-1 | Pasante12-2 | Pasante12-3a | Pasante12-4a | Massio12-1 | Massio12-2 | Massio12-3 | Massio12-4 | CRV12a |  |  |  |  |
| 2 | Car model name: |  |  |  |  | Vanderwell 950 | Vanderwell 951 | Vanderwell 952 | Vanderwell 953 | Vanderwell 954 | Vanderwell 955 | Vanderwell 956 | Vanderwell 957 | Vanderwell 958 | Vanderwell 959 | Vanderwell 960 | Vanderwell 980 |  |  |  |  |
| 2 | Wins scored: |  |  |  |  | 1 | 4 | 2 | 7 | 5 | 1 | 2 | 0 | 3 | 1 | 0 | 0 |  |  |  |  |
| 2 | Podiums scored: |  |  |  |  | 11 | 10 | 12 | 14 | 12 | 7 | 4 | 4 | 5 | 3 | 0 | 0 |  |  |  |  |
| 2 | Championship finish: |  |  |  |  | 2 | 4 | 3 | 1 | 1 | 5 | 4 | 8 | 5 | 6 | 10 | 12 |  |  |  |  |
| 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 11 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 11 | Team name: | Stellaris | Stellaris | Stellaris | Stellaris Racing | Stellaris GPRT | Stellaris GPRT | Stellaris GPRT | Stellaris GPRT | Stellaris GPRT | Stellaris GPRT | Stellaris GPRT | Stellaris Mercedes |  |  |  |  |  |  | Team Stellaris |  |
| 11 | Team CEO: | Andrea Stella | Andrea Stella | Andrea Stella | Andrea Stella | Jodie Higgins | Jodie Higgins | Jodie Higgins | Jodie Higgins | Jodie Higgins | Jodie Higgins | Jodie Higgins | Luciano Partacini |  |  |  |  |  |  | Nico Rosberg |  |
| 11 | Head of Engineering: | Ido Takada | Adrian Newey | Adrian Newey | Adrian Newey | Adrian Newey | Adrian Newey | Michael Trondheim | Michael Trondheim | Michael Trondheim | Michael Trondheim | Michael Trondheim | Herman Tiller |  |  |  |  |  |  | Luca Tyrell |  |
| 11 | Engine supplier: | Toyota | Honda | Honda | Honda | Honda | Honda | Honda | Honda | Honda | Mercedes | Mercedes | Mercedes |  |  |  |  |  |  | Toyota |  |
| 11 | Enine model: | AE-1 | S1000 | S1001 | S1002 | S2000 | S2001 | S2002 | S3000 | S3001 | EX160 | EX170 | QX500 |  |  |  |  |  |  | GR700a |  |
| 11 | Car model name: | STE10 | STE11 | STE12 | STE13 | STE20 | STE21 | STE22 | STE30 | STE31 | STE32 | STE33 | STE40 |  |  |  |  |  |  | ST-1 |  |
| 11 | Wins scored: | 2 | 4 | 2 | 7 | 12 | 8 | 4 | 3 | 2 | 0 | 2 | 0 |  |  |  |  |  |  | 0 |  |
| 11 | Podiums scored: | 5 | 7 | 10 | 12 | 15 | 20 | 11 | 4 | 7 | 1 | 3 | 0 |  |  |  |  |  |  | 0 |  |
| 11 | Championship finish: | 8 | 3 | 1 | 1 | 1 | 2 | 4 | 6 | 7 | 10 | 9 | 10 |  |  |  |  |  |  | - |  |
| 11 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 12 | Season: | Season 1 | Season 2 | Season 3 | Season 4 | Season 5 | Season 6 | Season 7 | Season 8 | Season 9 | Season 10 | Season 11 | Season 12 | Season 13 | Season 14 | Season 15 | Season 16 | Season 17 | Season 18 | Season 19 | Season 20 |
| 12 | Team name: | Velocity Racing | Velocity Racing | Velocity Racing | Velocity Racing |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 12 | Team CEO: | Anton Kuzsak | Anton Kuzsak | Anton Kuzsak | Anton Kuzsak |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 12 | Head of Engineering: | Jonas Coleman | Jonas Coleman | Jonas Coleman | Jonas Coleman |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 12 | Engine supplier: | Veocity-Tec | Velocity-Tec | Velocity-Tec | Velocity-Tec |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 12 | Enine model: | Vortex1 | Vortex2 | Vortex3 | Vortex4 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 12 | Car model name: | VR1 | VR2 | VR3 | VR4 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 12 | Wins scored: | 2 | 1 | 2 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 12 | Podiums scored: | 8 | 8 | 7 | 6 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 12 | Championship finish: | 2 | 4 | 6 | 6 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |


**Block 5 — sheet rows 373–405**

| A | Points: | Manufacturers: | Best result: | Crown Championships: | Super Wins: | Wins: | Podiums: | Working with: | J | K | L | M | N | O | P |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 6007 | Ferrari Motors | 1st (x4) | 4 | 13 | 71 | 191 | Formula Ferarri | Season 1... |  |  |  |  |  |  |
| 2 | 4946 | McLaren Engines | 1st (x2) | 2 | 13 | 70 | 184 | McLaren FXRT | Season 1... Season 17 |  |  |  |  |  |  |
| 3 | 3823 | Lotus Engines | 1st | 1 | 5 | 44 | 120 | Raven Racing | Season 1... Season 4 | Lotus Formula X | Season 8... Season 17 |  |  |  |  |
| 4 | 3448 | Porsche | 1st (x2) | 1 | 3 | 33 | 105 | Everest Motorsport | Season 8... |  |  |  |  |  |  |
| 5 | 3372 | Aston Martin | 2nd (x2) | - | 1 | 28 | 97 | Aston Martin | Season 6... |  |  |  |  |  |  |
| 6 | 3099 | Lamborghini | 1st (x2) | 0 | 5 | 25 | 79 | Vanwall Racing | Season 5... Season 15 |  |  |  |  |  |  |
| 7 | 2874 | Honda Powertrains | 1st (x3) | 2 | 5 | 40 | 95 | Stellaris GPRT | Season 2... Season 9 | Mugen Honda 無限 | Season 18... |  |  |  |  |
| 8 | 2313 | Renault | 5th | - | 0 | 10 | 33 | Endstone Automotive | Season 5... Season 6 | Racing E.R.A. | Season 7 | Alpine | Season 8... Season 18 | Renault Sport | Season 19... |
| 9 | 1975 | Velocity-Technologies | 1st | 1 | 8 | 21 | 60 | CycloneFox Motorsport | Season 1... Season 4 | Velocity Racing | Season 1... Season 4 |  |  |  |  |
| 10 | 1849 | BMW | 1st | 1 | 0 | 14 | 42 | Raven Racing | Season 5... Season 9 | Toyota BMW Motorsport | Season 15 | Jaguar | Season 16... 17 |  |  |
| 11 | 1564 | Lexus | 5th | - | 2 | 6 | 33 | NEOM CycloneFox Motorsport | Season 5... Season 8 | Raven Racing | Season 10... Season 11 | Mugen Lexus 無限 | Season 16... Season 17 |  |  |
| 12 | 1518 | Audi | 5th | - | 1 | 8 | 33 | Raven Racing | Season 12...  Season 16 | NEOM Audi Sport | Season 17... |  |  |  |  |
| 13 | 1515 | Mercedes | 3rd | - | 1 | 8 | 20 | Stellaris GPRT | Season 10... Season 12 | Mercedes-Benz Autosport | Season 13.. Season 17 | McLaren FXRT | Season 18... |  |  |
| 14 | 1198 | Toyota | 5th | - | 0 | 8 | 30 | Stellaris | Season 1 | Endstone Automotive | Season 2... Season 4 | Toyota | Season 12... Season 14 |  |  |
| 15 | 923 | Cupra | 1st | 0 | 1 | 11 | 30 | Everest Motorsport | Season 1... Season 4 |  |  |  |  |  |  |
| 16 | 786 | Mazda | 4th | - | 0 | 0 | 10 | Everest Motorsport | Season 5... Season 7 | Team Mugen | Season 8... Season 9 |  |  |  |  |
| 17 | 734 | Infinity | 5th | - | 0 | 3 | 13 | RedBull Racing | Season 1... Season 5 |  |  |  |  |  |  |
| 18 | 624 | Yamaha | 5th | - | - | 3 | 16 | Yamaha | Season 16... |  |  |  |  |  |  |
| 19 | 594 | Cadillac | 6th | - | 1 | 3 | 13 | CycloneFox Cadillac | Season 9... Season 11 |  |  |  |  |  |  |
| 20 | 455 | Jaguar | 6th | - | 0 | 1 | 11 | Alpha Tauri | Season 1 | Jaguar | Season 18... |  |  |  |  |
| 21 | 373 | Maserati | 7th | - | 0 | 0 | 5 | Blaze Point | Season 5... Season 7 |  |  |  |  |  |  |
| 22 | 345 | Volkswagen | 10th (x3) | - | 0 | 1 | 2 | PulseX | Season 2... Season 4 | Volkswagen I.D. Racing Team | Season 7 |  |  |  |  |
| 23 | 337 | Cosworth | 2nd | - | 3 | 6 | 12 | House Lotus | Season 18... |  |  |  |  |  |  |
| 24 | 149 | KTM | 8th | - | 0 | 2 | 5 | Blaze Point | Season 4 |  |  |  |  |  |  |
| 25 | 56 | Ford | 12th | - | - | 0 | 0 | Vanwall Racing | Season 16 | RedBull Racing? | Season 20... |  |  |  |  |
| 26 |  | Caterham | - | - | - | 0 | 0 |  |  |  |  |  |  |  |  |
| 27 |  | Nissan | - | - | - | 0 | 0 |  |  |  |  |  |  |  |  |
| 28 |  | Quarda | - | - | - | 0 | 0 |  |  |  |  |  |  |  |  |
| 29 |  | Mahindra | - | - | - | 0 | 0 |  |  |  |  |  |  |  |  |
| 30 |  | Alpha Romeo | - | - | - | 0 | 0 |  |  |  |  |  |  |  |  |
| 31 |  | Boeing | - | - | - | 0 | 0 |  |  |  |  |  |  |  |  |
| 32 |  | Citroen | - | - | - | 0 | 0 |  |  |  |  |  |  |  |  |


**Block 6 — sheet rows 407–442**

| 🏅 | Technical Director: | WCC Achievements: | WDC Achievements: | Wins: | Podiums: | Experience rating: | Working with: | K | L | M | N | O | P | Q | R | S | T | U |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|  | Gianpiero Lambiasse | 🥇🥇🥇🥇🥈🥈🥉🥉 | 🥇🥇🥇🥇🥈🥈🥈🥉🥉🥉 | 60 | 159 | 10/10 - Legend | Formula Ferarri | Season 6... Season 17 |  |  |  |  |  |  |  |  |  |  |
|  | Adrian Newey | 🥇🥇🥇🥈🥈🥈🥉🥉🥉 | 🥇🥇🥇🥇🥈🥉🥉 | 55 | 147 | 10/10 - Legend | Stellaris GPRT | Season 2... Season 6 | Aston Martin RedBull Racing | Season 7... Season 17 | House Lotus | Season 18... |  |  |  |  |  |  |
|  | Ross Brawn | 🥇🥇🥈🥈🥈🥉🥉 | 🥇🥈🥈🥈🥈🥈🥉🥉🥉 | 48 | 124 | 10/10 - Legend | Everest Motorsport | Season 1... Season 4 | Lotus Formula X | Season 8... Season 16 |  |  |  |  |  |  |  |  |
|  | Frederic LaRossa | 🥇🥇🥈🥈🥈🥉 | 🥇🥇🥈🥉 | 40 | 120 | 9/10 - Professional | CycloneFox Motorsport | Season 1... Season 5 | Everest Motorsport | Season 8... Season 14 | Yamaha | Season 16... Season 18 |  |  |  |  |  |  |
|  | Ian L'Rannt | 🥇🥇🥈🥈🥉🥉🥉🥉 | 🥇🥇🥇🥈🥉🥉 | 45 | 110 | 9/10 - Professional | McLaren FXRT | Season 10... |  |  |  |  |  |  |  |  |  |  |
|  | Jonas Coleman | 🥇🥇🥈 | 🥈🥈🥉🥉 | 24 | 88 | 8/10 - Expert | Velocity Racing | Season 1... Season 4 | Everest Motorsport | Season 5... Season 7 | Vanwall Racing | Season 8... Season 15 | Aston Martin RedBull Racing | Season 18... |  |  |  |  |
|  | Mika Häkkinen | 🥈🥈🥉🥉🥉 | 🥇🥇🥈🥉 | 25 | 77 | 8/10 - Expert | McLaren | Season 1... Season 9 |  |  |  |  |  |  |  |  |  |  |
|  | Ido Takada | 🥇 | 🥇 | 18 | 55 | 7/10 - Advanced | Stellaris | Season 1 | Endstone Automotive | Season 2... Season 4 | Toyota | Season 12... Season 14 | Toyota BMW Motorsport | Season 15 | Jaguar | Season 16... Season 18 | 無限 Honda | Season 19... |
|  | Andréas De Tomassi | 🥇 | 🥈🥉 | 19 | 30 | 7/10 - Advanced | Everest Motorsport | Season 15... Season 17 | Formula Ferarri | Season 18... |  |  |  |  |  |  |  |  |
|  | James Vowles | 🥉 | 🥈🥈 | 8 | 37 | 6/10 - Experienced | Raven Racing | Season 1... Season 7 |  |  |  |  |  |  |  |  |  |  |
|  | Henry Vanderwell | 🥈🥉 | 🥈🥉 | 7 | 33 | 6/10 - Experienced | Vanwall Racing | Season 5... Season 7 |  |  |  |  |  |  |  |  |  |  |
|  | Yuri Vikennen | - | - | 10 | 32 | 5/10 - Above Average | Raven Racing | Season 12...  Season 16 | Alpine | Season 17... Season 19 |  |  |  |  |  |  |  |  |
|  | Michael Trondheim | - | - | 11 | 26 | 5/10 - Above Average | Stellaris GPRT | Season 7... Season 11 |  |  |  |  |  |  |  |  |  |  |
|  | Laurent Mekies | - | - | 4 | 27 | 4/10 - Standard | Alpha Tauri | Season 1 | VW I.D. Racing Team | Season 7 | Alpine | Season 10... Season 16 |  |  |  |  |  |  |
|  | René Luvring | - | - | 3 | 22 | 4/10 - Standard | NEOM CycloneFox Motorsport | Season 6... Season 9 |  |  |  |  |  |  |  |  |  |  |
|  | Claudio Lombardi | - | - | 7 | 17 | 4/10 - Standard | Ferarri | Season 1... Season 5 |  |  |  |  |  |  |  |  |  |  |
|  | John Barnard | - | - | 4 | 12 | 4/10 - Standard | Aston Martin RedBull Racing | Season 6 | Jaguar | Season 19... |  |  |  |  |  |  |  |  |
|  | Charlie Whiting | - | - | 3 | 17 | 3/10 - Decent | Raven Racing | Season 8... Season 11 |  |  |  |  |  |  |  |  |  |  |
|  | Pierre Waché | - | - | 3 | 13 | 3/10 - Decent | RedBull Racing | Season 1... Season 5 |  |  |  |  |  |  |  |  |  |  |
|  | Dennis Chevrier | - | - | 2 | 10 | 3/10 - Decent | Blaze Point | Season 4... Season 7 |  |  |  |  |  |  |  |  |  |  |
|  | Herman Tiller | - | - | 2 | 9 | 3/10 - Decent | Stellaris Mercedes | Season 12 | Mercedes-Benz Autosport | Season 13.. Season 17 |  |  |  |  |  |  |  |  |
|  | Ayao Komatsu | - | - | 2 | 6 | 3/10 - Decent | Mugen Lexus 無限 | Season 16... Season 17 | Mugen Honda 無限 | Season 18... |  |  |  |  |  |  |  |  |
|  | Théo Pourchiere | - | - | 0 | 1 | 3/10 - Decent | Endstone Automotive | Season 5... Season 6 |  |  |  |  |  |  |  |  |  |  |
|  | George Garett | - | - | 2 | 4 | 2/10 - Inexperienced | CycloneFox Cadillac | Season 10... Season 11 |  |  |  |  |  |  |  |  |  |  |
|  | Riacciardo Serra | - | - | 1 | 4 | 2/10 - Inexperienced | Lotus Formula X | Season 16... Season 17 |  |  |  |  |  |  |  |  |  |  |
|  | Bruno Famin | - | - | 0 | 3 | 2/10 - Inexperienced | NEOM Audi Sport | Season 17... Season 18 |  |  |  |  |  |  |  |  |  |  |
|  | Oliver Oaks | - | - | 1 | 2 | 2/10 - Inexperienced | PulseX | Season 2... Season 4 |  |  |  |  |  |  |  |  |  |  |
|  | Naoki Tokunaga | - | - | 0 | 0 | 2/10 - Inexperienced | Team Mugen | Season 8... Season 9 |  |  |  |  |  |  |  |  |  |  |
|  | Otmar Szafnauer | - | - | 0 | 0 | 2/10 - Inexperienced | Racing E.R.A. | Season 7 | Alpine | Season 8... Season 9 |  |  |  |  |  |  |  |  |
|  | Hans Gunstein | - | - | 0 | 0 | 1/10 - Rookie | Vanwall Racing | Season 15 |  |  |  |  |  |  |  |  |  |  |
|  | Mark Williams | - | - | 0 | 0 | 1/10 - Rookie | Everest Motorsport | Season 18... |  |  |  |  |  |  |  |  |  |  |
|  | Ray Martin | - | - | 0 | 0 | 1/10 - Rookie |  |  |  |  |  |  |  |  |  |  |  |  |
|  | Jonathan Wheatly | - | - | 0 | 0 | 1/10 - Rookie | Audi Sport | Season 19... |  |  |  |  |  |  |  |  |  |  |
|  | Tsutomu Tomita | - | - | 0 | 0 | 1/10 - Rookie |  |  |  |  |  |  |  |  |  |  |  |  |
|  | Luca Tyrell | - | - | 0 | 0 | 1/10 - Rookie | Team Stellaris | Season 19... |  |  |  |  |  |  |  |  |  |  |


**Block 7 — sheet rows 444–482**

| 🏅 | Team CEO: | WCC Achievements: | WDC Achievements: | Founded team: | Working with: | I | J | K |
|---|---|---|---|---|---|---|---|---|
|  | Andrea Stella | 🥇🥇🥉 | 🥇🥇🥉 | Stellaris | Stellaris | Season 1... Season 4 | McLaren XR | Season 18... |
|  | Anton Kuszak | 🥈 | 🥉🥉 | Velocity Racing | Velocity Racing | Season 1... Season 4 |  |  |
|  | Antonio Giovinazzi | 🥇🥇🥇🥇🥈🥈🥉🥉 | 🥇🥇🥇🥇🥈🥈🥈🥉🥉🥉 | - | Formula Ferarri | Season 5... |  |  |
|  | Ayao Komatsu | - | - | 無限 Honda 🔴 | 無限 Honda | Season 19... |  |  |
|  | Carlo Franchi | 🥇 | 🥈🥉 | - | Everest Motorsport | Season 16... |  |  |
|  | Damian Walker | - | - | Endstone Automotive | Endstone Automotive | Season 2... Season 6 |  |  |
|  | Darius Kucej | 🥇🥇 | 🥈🥈 | - | Vanwall Racing | Season 8... Season 12 |  |  |
|  | David Palmer | - | - | - | Lotus Formula X | Season 17 |  |  |
|  | Felix Rastt | - | - | Audi Sport | NEOM Audi Sport | Season 17... Season 18 |  |  |
|  | Fernando Alonso | - | - | Yamaha Racing | Yamaha Racing | Season 16... |  |  |
|  | Fred Vasseur | - | - | Alpha Tauri | Alpha Tauri | Season 1 |  |  |
|  | Gerhard Hill | 🥇 | 🥇 | Jaguar | Jaguar | Season 16... |  |  |
|  | Henry Vanderwell | 🥈🥉 | 🥈🥉 | Vanwall Racing | Vanwall Racing | Season 5... Season 7 |  |  |
|  | Charles Ascari | - | - | Ferrari | Ferarri | Season 1... Season 4 |  |  |
|  | Christian Horner | 🥈🥈🥉🥉 | 🥈🥉 | RedBull Racing | RedBull Racing | Season 1... Season 5 | Aston Martin RedBull Racing | Season 6... |
|  | James Piquet | - | - | Alpine | Racing E.R.A. | Season 7 | Alpine | Season 8... Season 9 |
|  | Jensen Howard | - | - | - | Vanwall Racing | Season 13...Season 16 |  |  |
|  | Jodie Higgins | 🥇🥈 | 🥇🥇 | - | Stellaris GPRT | Season 5... Season 11 |  |  |
|  | Jonathan Wheatly | - | - | - |  |  |  |  |
|  | Jules Bianchi | - | - | Pulse X | PulseX | Season 2... Season 4 |  |  |
|  | Kazuki Nakajima | - | - | Toyota BMW Motorsport | Toyota BMW Motorsport | Season 15 |  |  |
|  | Laurent Mekies | - | - |  | Aston Martin RedBull Racing | Season 19... |  |  |
|  | Lawrence Baretto | - | - | Blaze Point | Blaze Point | Season 4... Season 7 |  |  |
|  | Leon Jean-Pierre Salot | - | - |  | Alpine | Season 18... |  |  |
|  | Luciano Partacini | - | - | Mercedes-Benz Autosport | Stellaris Mercedes | Season 12 | Mercedes-Benz Autosport | Season 13.. Season 17 |
|  | Makeo Wanato | - | - | Toyota | Toyota | Season 12... Season 14 |  |  |
|  | Martin Masotti | - | - | - | Raven Racing | Season 7...  Season 16 | House Lotus | Season 18... |
|  | Michael Andretti | - | - | - | CycloneFox Cadillac | Season 9... Season 11 |  |  |
|  | Mika Häkkinen | 🥇🥈🥈 | 🥇🥉 | - | Everest Motorsport | Season 10... Season 15 |  |  |
|  | Nico Rosberg | 🥇🥉 | 🥈🥈🥈 | Everest Motorsport | Everest Motorsport | Season 1... Season 9 | Team Stellaris | Season 19... |
|  | Oscar Thompson | - | - | VW I.D. Racing Team | VW I.D. Racing Team | Season 7 |  |  |
|  | Robert Kubica | - | - |  | Alpine | Season 10... Season 17 |  |  |
|  | Ron Dennis | 🥈🥈🥉🥉🥉 | 🥇🥈🥉 | McLaren | McLaren | Season 1... Season 6 |  |  |
|  | Ross Brawn | 🥇🥈🥈🥈🥉🥉 | 🥇🥈🥈🥈🥈🥉🥉🥉 | Lotus Formula X | Lotus Formula X | Season 8... Season 16 |  |  |
|  | Samuel Dan | 🥇🥈🥉 | 🥇🥈 | CycloneFox Motorsport | CycloneFox Motorsport | Season 1... Season 9 |  |  |
|  | Satoru Nakajima | - | - | Team Mugen | Team Mugen | Season 8... Season 9 | Mugen Honda 無限 | Season 16... |
|  | Sir William Dawes | 🥉 | 🥈🥈 | Raven Racing | Raven Racing | Season 1... Season 6 |  |  |
|  | Zak Brown | 🥇🥇🥈🥈🥉🥉🥉🥉 | 🥇🥇🥇🥇🥈🥉🥉 | - | McLaren FXRT | Season 7... Season 17 |  |  |


**Block 8 — sheet rows 484–513**

| A | Teams that reached 500+ points/season: | Teams that reached 400+ points/season: | Teams that reached 300+ points/season: | M | TEAM PB POINTS SCORED | P |
|---|---|---|---|---|---|---|
| 1 | Formula Ferrari - 753 (S7) | Formula Ferrari - 495 (S6) | Lotus Formula X - 394 (S10) | 1 | Formula Ferrari | 753 (S7) |
| 2 | McLaren FXRT - 606 (S15) | Stellaris GPRT - 485 (S6) | Vanwall Racing - 387 (S8) | 2 | McLaren XR | 606 (S15) |
| 3 | Aston Martin RedBull Racing - 558 (S7) | Stellaris GPRT - 477 (S5) | McLaren FXRT - 380 (S6) | 3 | Aston Martin RedBull Racing | 558 (S7) |
| 4 | Everest Motorsport - 553 (S11) | Everest Motorsport - 473 (S17) | Velocity Racing - 374 (S6) | 4 | Everest Motorsport | 553 (S11) |
| 5 |  | McLaren FXRT - 459 (S17) | Stellaris Racing - 365 (S4) | 5 | Stellaris GPRT | 485 (S6) |
| 6 |  | Lotus Formula X - 451 (S13) | Vanwall Racing - 364 (S9) | 6 | Lotus Formula X | 451 (S13) |
| 7 |  | Formula Ferrari - 446 (S12) | Stellaris GPRT - 361 (S7) | 7 | Cyclone Fox Motorsport | 440 (S1) |
| 8 |  | Formula Ferrari - 444 (S10, S18) | Everest Motorsport - 359 (S13) | 8 | Vanwall Racing | 437 (S7) |
| 9 |  | Cyclone Fox Motorsport - 440 (S1) | Jaguar - 357 (S16) | 9 | Jaguar | 357 (S16) |
| 10 |  | Vanwall Racing - 437 (S7) | Formula Ferrari - 353 (S8) | 10 | House Lotus | 337 (S18) |
| 11 |  | Formula Ferrari - 436 (S11) | McLaren FXRT - 351 (S7, S16) | 11 | Toyota | 274 (S12) |
| 12 |  | McLaren FXRT - 424 (S14) | House Lotus - 337 (S18) | 12 | Raven Racing | 266 (S12) |
| 13 |  |  | McLaren FXRT - 336 (S10) | 13 | Yamaha Racing | 233 (S18) |
| 14 |  |  | Aston Martin RedBull Racing - 329 (S8) | 14 | Velocity Racing | 232 (S2) |
| 15 |  |  | Lotus Formula X - 328 (S15) | 15 | Alpine | 229 (S11 / S18) |
| 16 |  |  | Formula Ferrari - 323 (S15) | 16 | RedBull Racing | 213 (S2) |
| 17 |  |  | McLaren XR - 323 (S18) | 17 | Mugen 無限 | 205 (S18) |
| 18 |  |  | Aston Martin RedBull Racing - 318 (S9) | 18 | Cyclone Fox Cadillac | 190 (S10) |
| 19 |  |  | Aston Martin RedBull Racing - 317 (S6) | 19 | Mercedes-Benz Autosport | 190 (S14) |
| 20 |  |  | McLaren FXRT - 327 (S13) | 20 | Toyota BMW Motorsport | 190 (S15) |
| 21 |  |  | Lotus Formula X - 314 (S9) | 21 | AlphaTauri | 182 (S1) |
| 22 |  |  | Formula Ferrari - 311 (S16) | 22 | Audi Sport | 176 (S18) |
| 23 |  |  | Everest Motorsport - 310 (S15) | 23 | Endstone Automotive | 175 (S2) |
| 24 |  |  | Stellaris - 309 (S3) | 24 | Blaze Point | 164 (S5) |
| 25 |  |  | Formula Ferrari - 307 (S9) | 25 | Racing E.R.A. | 115 (S7) |
| 26 |  |  | Lotus Formula X - 305 (S12) | 26 | Pulse X | 108 (S2) |
| 27 |  |  | McLaren FXRT - 302 (S9) | 27 | Team Mugen | 97 (S9) |
| 28 |  |  | McLaren / McLaren FXRT - 301 (S3, S12) | 28 | VW I.D. Racing Team | 78 (S7) |
|  |  |  |  |  | included some major team rebrands |  |


---

# Part III — Formula X news & lore archive

_The complete chronological lore stream. Season headers appear as they do in the source._


### Pre-Season 1

- Mark Gemersis replaced by Brychta Gonval last minutes before the start of Season 1
- Cyclone Fox Motorsport switches engine supplier - Jaguar to custom made ones from Velocity-Technologies , ahead of season 1

### Season 1

- Samuel Dan is the very first Formula X World champion, for the winning team - Cyclone Fox Motorsport
- Troubles at Nexus GP cause it to be remove from the calendar and possibly replaced by a new track
- Chris Brownlee has had the worst start to a championship of all
- The racing couple is split - Elliot Higgins leaves Stellaris and joins Everest Motorsport - Says it's better for the competetiveness of the sport
- Chris Brownlee is the #2 driver for Stellaris starting in S2
- Brychta Gonval joins RedBull Racing as their #2 driver
- AlphaTauri's engine supplier - Jaguar - is in financial trouble even after team finishing 6th in the championship.
- VolksWagen is looking into buying out AlphaTauri and changing the team name to PulseX

### Season 2

- New team joins Formula X championship - Endstone Automotive
- Damian Walker and Eric Villenueve are the new drivers to race for Endstone Automotive
- AlphaTauri officialy renames to PulseX
- Jodie Higgins wins The Second Season of Formula X World Driver's Championship
- A sad day for John Macak, who lost the Championship title by 4 points, in the last Race of the season
- Brychta Gonval leaves Formula X after season 2
- Damian Walker is in debt after finishing 18th of 20 drivers, and is prohibited from starting in Season 3
- Mateo Riccu leaves Formula X, says his FX journey wasn't as fortunate as expected, but may return to the sport once he regains passion for it

### Season 3

- Whole new driver line-ups for RedBull Racing and Raven Racing
- Samuel Kollar leaves Mclaren and is the #2 driver for RedBull Racing
- Charles Csuz and Nicolas Karkels swap places in team seats
- Mark Gemers signs as the #2 driver for McLaren
- Reserve driver - Vitek Vencl drives instead of Damian Walker for Endstone
- Unbelieveable performance from a rookie driver Mark Gemers - winning The Season 3 Formula X World Driver's Championship
- Demage is off the ruleset for the next season as it caused chaos among the drivers and constructors
- Richard Kantorak is out of any fundings for his terrible performance and inapropriate behaviour
- Richard Kantorak is banned from Formula X, due to bad on track behaviur, being in huge debt (2mil.) and overall poor performance
- Samuel Kollar thinks of switching to PulseX for season 4

### Season 4

- Team Stellaris renames to 'Stellaris Racing'
- Blaze Point is the newest team joing The Formula X Championship, partnering with KTM
- Samuel Derrxe and Karim Ali are the two new rookie drivers racing for Blaze Point
- Mark Gemers is the #1 driver for McLaren in S4
- Samuel Kollar is underperforming - is it the car to blame?
- 5 drivers in debt, will championship go back to 9 team layout?
- PulseX has to withdraw from Formula X for lack of funds and having no drivers
- Jodie Higgins wins her second Formula X World Driver's Championship
- Samuel Kollar retires from Formula X
- There is a lack of drivers, new drivers are desperately needed
- Ramon Pooken joins RedBull Racing from Season 5
- Velocity Technologies announce their leave from Formula X after failing to become competitive again, and the team facilities are sold to Henry Vanderwell
- Velocity Racing becomes Vanwall Racing and accuires engines from Lamborghini

### Season 5

- Team Stellaris Racing renames once again to 'Stellaris Grand Prix Racing Team'
- Team Ferrari renames to 'Formula Ferrari'
- It's the start of the V12 era and many teams are switching their engine manufacturers
- New Driver Theo Thomas joins Raven Racing, replacing Ramon Pooken
- Mateo Riccu comes from retirement to Ferrari as their #2 driver
- New Driver Joe Leech joins Endstone Automotive, replacing Eric Villenueve
- Underdog team BlazePoint is showing great results as they aim for the midfield position
- Jodie Higgins sets a new record for most consecutive wins (9)
- Jodie Higgins wins her third Formula X World Driver's Championship
- Two drivers - Darius Kucej, and Mark Gemers have been both awarded the second place after finishing with the exact amount of points
- Karim Ali's value (debt) buyout is unsuccessful due to low Blaze Point's funds
- Who will return next season? 3 possible drivers out of 5! Eric Villenueve, Samuel Frinz, Vitek Vencl
- Big driver value changes coming in next season! Will we finally see smaller drivers rise?
- RedBull to acquire new engine supplier for next season. Team renames to RedBull Aston Martin Racing
- Sponsor NEOM is going to take a huge role in developing next CF51 car, and joins in the team name - NEOM Cyclone Fox Team
- Mateo Riccu is the #1 driver for Formula Ferrari for next season
- Season 6 will see the introduction of up to 7 NEW racing circuits, and will be the longest championship yet - 28 races!
- New regulations for tyres in S6! Drivers are finally getting wet tyre compounds

### Season 6

- Mclaren renames to 'McLaren Formula X Racing Team'
- Anton Yakushev leaves Vanwall Racing and joins Aston Martin Redbull Racing alongside Theo Thomas - a rookie from team Raven Racing
- Elliot Higgins leaves Everest Motorsport and joins Vanwall Racing as their #2 driver
- Eric Villenueve is back and drives for Everest Motorsport in the #2 seat
- Huge driver value changes had been made! We shoud expect the driver values to be more leveled from now on.
- A GP limit is being set for season 8 onwards - only 24 races per season!
- Tracks will now have to secure their place in the calendar, by signing a single/multi-season contract
- Nathalie Cruz leaves Ferrari and drives for Raven Racing
- Vitek Vencl drives for BlazePoint as their reserve driver
- Jodie Higgins claims her fourth Formula X Driver's Championship title
- NEOM CycloneFox Motorsport is falling behind in development - the results their car is bringing are below average
- PulseX is on the edge of bankrupcy, will they manage to return?
- PulseX annouce they're discussing their return to Formula X in future seasons
- Will AlphaTauri return to Formula X? Further PulseX discussions suggest the return of the 11th team with their original technical director - Laurent Mekies
- Karim Ali, Ramon Pooken, and Simon Dunco are rumored to return
- 2 new street circuit are being prepared for season 7, making it the longest season of all - 30 races
- Another round of huge driver value changes coming in S7!
- Season 7 will have 11 team layout
- Samuel Derrxe drives for Everest Motorsport as their 2nd driver starting in Season 7
- Damian Walker says he wants to retire after one last attempt in a new team, as he sells his share at Endstone

### Season 7

- Nicolas Karkels drives for Blaze Point along with Karim Ali
- Charles Csuz nearly bankrupts the entire team of Raven Racing - the team can't afford him any longer
- Elliot Higgins is kicked out of Vanwall Racing, as they sign Charles Csuz to acompany Darius Kucej
- Ramon Pooken returns to Raven Racing, where he will be joined by Elliot Higgins
- Andrea Ivanicova is the new rookie driver racing for a refreshed team - Racing E.R.A.
- PulseX kind of returns under a different name. Being fully bought by Volkswagen, the team is now 'VW ID Racing Team'
- Simon Dunco and Damian Walker are the drivers for VW ID Racing Team
- Blaze Point's performance is reaching a new low
- New Teams would like to join Formula X championship in season 8 - Lotus, Team Mugen, Iron Lynx Corsa, ApolloGP, Koenigsegg FX
- The commision does not allow for 12 team championships for season 8. Current teams will either have to be bought or drop out
- Teams that will likely drop out or be bought till the start of season 9: VW ID Racing Team, Racing E.R.A. , Blaze Point, Raven Racing
- Unless VW I.D. Racing Team ranks in the top6, the team will meet its demise this season
- Lotus Racing and Team Mugen were approved to join Formula X, if any teams are to withdraw, or will be up for buyout
- 3 drivers that will likely drop out after Season 7: Nicolas Karkels, Karim Ali, Simon Dunco
- Damian Walker passes in a tragical accident in round 29 at the Flat Island GP - the circuit is immediately banned from Formula X
- Due to this season being the longest and most difficult, negative driver values can be reset and paid by teams' choice - up to -1mil.
- Mateo Riccu wins The Season 7 Formula X World Driver's Championship in a dominant faship, scoring the most points ever!
- Formula Ferrari scores the highest amount of points ever as a team and becomes the World Constructors' Champion!
- BlazePoint withdraws from Formula X
- Alpine and Renault fully buy Endstone Automotive facilities
- Championship prize shares redestributed more accordingly between mid-field finishers due to more drivers having increased value
- Simon Dunco leaves racing in Formula X, signs only as a Reserve Driver for NEOM CycloneFox Motorsport
- Matthew Stevens leaves McLaren to be the #1 driver for Everest Motorsport
- PulseX / VW ID Racing Team went fully bankrupt and withdraws from Formula X

### Season 8

- Nathalie Cruz is back and is a #1 driver for a Mazda-powered rookie team - Team Mugen
- Darius Kucej takes the role of a CEO of Vanwall Racing after the unfortunate passing of Henry Vanderwell
- Andrea Ivanicova showed great performance last season at Racing E.R.A. and joins team Lotus - a returning manufacturer
- John Macak reunites with Mark Gemers at McLaren, after being split right before the start of season 1, when racing for Everest Motorsport
- Eric Villenueve comes back to his first team after a troubled attempt at Everest Motorsport
- Darius Kucej is the 3rd driver ever to score 4+ wins in a row
- Stellaris GPRT is dropping significantly to last place, quarter standings show bad results
- Andrea Ivanicova scores her first podium, and the first podium finish for team Lotus
- Season 8 to 15 uses alternative Prizepool for Constructors
- Darius Kucej and Vanwall Racing are still able to secure their long-awaited first WDC and WCC if things go well
- Mateo Riccu wins his second World Driver's Championship for Formula Ferrari
- Henry Vanderwell's dream has been realised as Vanwall Racing manages to claim their first ever World Constructor's Championship!
- A World champion Samuel Dan speaks about his troubled relationship with his team - ''The V8 era was ours, and I guess now it's time to move on and make room for newcomers''
- After hearing many complaints from its own drivers about Cyclone Fox Motorsport' performance, the team is on the way to bring the fastest car yet!
- Cyclone Fox switches it's engine manufacturer right before the Rule changing season 10 - from LEXUS to Cadillac
- NEOM Cyclone Fox Motorsport renames to NEOM Motorsport - CycloneFox to get the required money for the manufacturer change

### Season 9

- Teams will have the same driver lineup from past season for the first time ever!
- NEOM Motorsport - CycloneFox uses all its money on engine development. Technical director René Luvring says that if this does not go as they plan, it might be the end for the team
- The commision reviews old races - denies 2 podiums from AlphaTauri, Richard Kantorak is denied his only win
- After reviewing older races, AlphaTauri no longer has WCC podium, McLaren placed 3rd, Everest MS 4th, Ferrari 5th, AlphaTauri now 6th
- Vitek Vencl retires from Formula X after Season 9
- Nathalie Cruz retires from FormulaX after Season 9
- Is it luck, or misfortune? Vanwall Racing claims it's second WCC in a row, with none of their drivers wining the WDC title
- Mark Gemers wins the Season 9 Formula X World Driver's Championship for McLaren in a miraculously lucky season!
- Team Mugen announces its leave from Formula X
- Jodie Higgins says farewell to Stellaris as she leaves the team to keep them from bankrupcy, and goes into retirement
- Audi joins Raven Racing Team as their engine supplier from Season 12

### Season 10

- Mia Kayes is the new rookie driver joining FX
- Elliot Higgins is reunited with his starter team - Stellaris GPRT
- Andrew Merimen is now the #1 driver for CycloneFox Cadillac
- Samuel Dan joins team Lotus as their #2 driver
- Samuel Frinz announces his plans for retirement after Season 11
- This season's car will near 1000hp at 770kg - we will likely see some records be broken
- McLaren is doing very bad financialy - they are down to thier last 2mil., they made a risky move by signing contract with Mark Gemers for season 10
- CycloneFox Cadillac reaches value below 1mil., Samuel Dan - founder of CycloneFox Motorsport is preparing the team for Cadillac's full buyout
- Alpine drops all the way down to 100k in value
- This season may be the season of demise for a number of teams - Alpine, CycloneFox Cadillac, McLaren FXRT, Stellaris GPRT, Raven Racing, Everest Motorsport
- Rumors are going around that Circuito de México may return to the calendar after 10 seasons!
- Huge regulation changes have been setup, introducing new Super Licence into the Championship
- Mia Kayes is denied her entry in Formula X due to not having enough Super licence points
- White Dunes, Horizon Ring, and Aurora Bay circuits will be the first tracks to implement in-race demage rules and DNFs
- Simon Dunco drives for CycloneFox Cadillac as their reserve driver instead of Mia Kayes
- Simon Dunco unbelieveably wins his second ever GP in the new layout of Vermilion Design: Mesa Motorway
- Unbelieveable news continue as Joe Leech wins his first ever Grand Prix in an Alpine, being it his first ever podium!
- Alpine places 2nd in the quarter-season standings
- Lotus and Ferrari are chasing the Constructers title after a promising half season standings - separated by only 4 points
- Lotus overtakes Ferrari in the points after Round 15, Andrea Ivanicova leads the Championship after round 16 at the Greenstone Circuit, however, Ferrari still manages to hold their position in the 3rd Quarter of the season
- Alpine on a descend, mainly because of their inconsistency in race pace
- After Andreas' disqualification, Mateo Riccu becoms the Season 10's Formula X World Driver's Champion
- Formula Ferrari manages to keep their position in the leaderboard and wins the Season 10 FX World Constructer's Championship, and with it their 2nd Crown Championship!
- CycloneFox Cadillac can't afford Andrew Merimen for upcoming season - the team loses their remaining hopes as their second long-lasting driver departs

### Season 11

- Andrew Merimen joins Everest Motorsport as their #2 driver
- Karim Ali swaps places with Andrew Merimen and drives for CycloneFox Cadillac as their #2 driver for season 11
- Kimi Antonelli wins the Formula S championship, qualifies for racing in Formula X, and will drive for Raven Racing in season 12
- Lotus Formula X starts the season with highly rushed and underdeveloped car
- It's Everest and Raven 1, 2 in the team standings at the start of the season!
- Stellaris GPRT is making comeback with 2 consecutive P1 finishes as a team
- Mateo Riccu scores the 100th podium for Formula Ferrari in the 6th round of the 11th season at the Martinhall Racetrack
- Jodie Higgins is rumored to make a surprising return, this time driving for Formula Ferrari alongside Mateo Riccu
- Joe Leech and Eric Villenueve score Alpine's first double podium at Horizon Ring, the 15th round of season 11
- Matthew Stevens comfortably wins the Season 11 Formula X World Drivers' Championship
- Everest Motorsport takes the World Constructors' Championship win without any close competition, this season for the second time in team's history!
- Samuel Frinz retires from Formula X after driving 10 seasons for Ferrari, scoring 14 wins, 40 total podium finishes, and 2 WDC podiums
- Simon Dunco retires once again, due to insufficient Super Licence points, after a horible season
- CycloneFox has insufficient funds to enter develpment of next season's car
- Team Cyclone Fox Cadillac is up for buyout
- Stellaris GPRT extends the partnership with Mercedes Powertrains - team renames to Stellaris Mercedes

### Season 12

- CycloneFox Motorsport and Cadillac facilities are bought, team renames to Toyota and signs Ido Takada as their Head of Engineering
- Joe Leech is the #1 driver for Toyota, with Taiger as his teammate
- Two multiple World Champions in one team, as Jodie Higgins drives for Formula Ferrari in Season 12 as their #2 driver, alongside Mateo Riccu
- Anton Yakushev joins Alpine as a #1 driver in a gamble to score higher positions in future seasons
- Samuel Derrxe drives for Stellaris Mercedes, after being replaced by Kimi Antonelli in Raven Racing
- Chris Brownlee is the #2 driver for Aston Martin RedBull Racing
- This season - Wet tyres return, Crash points are introduced to all races, Full Qualifying Format is used, driveline is off, BigCrash DNF is on, and engines are unlocked for maximum power, gear regulation is removed, backups are rebalanced, and Formula S becomes a junior championship!
- Circuito de Mexico returns to the calendar!
- Darius Kucej - CEO of Vanwall Racing and the #1 driver for the team, plans to resign from position of a CEO
- Lotus extends Andrea's contract until the end of Season 15
- The ZeroOne50 Stadium oval circuit, and the Grand Calderring will be featured for the last time - this season - due to not being complient with the new regulations, having no damage points and pitstops
- Raven Racing take their first win since Season 9, with their new engine manufacturer - Audi
- Joe Leech takes 2nd place at Mulegé Internacional, while Kimi Antonelli scores his first podium finish right in his 3rd race in Formula X
- Mateo Riccu scores the 50th win for Ferrari in the 6th round of the 12th season at the Martinhall Racetrack - a second record broken at this circuit!
- This season sees the tightest battle between the top5 drivers ever!
- Fastest laps now save drivers value comepletely!
- It's a race for the 2nd team in history to score 100 podiums - McLaren FXRT with 95 podium is closest to achieve this!
- Darius Kucej leaves Vanwall Racing as their #1 driver and CEO at the end of Season 12
- Kamui Kobayashi - a Formula S driver discussing the return of the Japanese team - Team Mugen
- Christian Horner disappointed with the pace of Aston Martin Redbull Racing in the past 2 seasons
- Karim Ali wins the first Grand Prix for Toyota at the Badlands Circuit
- Mateo Riccu wins after an intense battle with his teammate, the Season 12 Formula X World Drivers' Championship, equalling the record of 4 titles held by his teammate Jodie Higgins!
- Formula Ferrari claims the third Crown victory of the Season 12 Formula X World Constructors' Championship with their drivers placed P1 and P2 for the first time in Formula X history!
- McLaren FXRT is the 2nd team to score 100+ podiums! Milestone was reached in Round 24 of the 12th season at the Lotus Ring
- Toyota finishes 5th in the Constructors's championship, beating both Raven Racing and Aston Martin RedBull Racing in the final race
- Toyota drops Mia Kayes as their junior driver

### Season 13

- A new track joins the calendar! - Alcanzar las Nubes Hillclimb circuit with difficulty rating of 5
- Samuel Dan, John Macak, and Charles Csuz extend their contracts
- Joe Leech signs a single-year contract with McLaren FXRT as their #2 driver to fill the seat until Darius Kucej joins the team
- Mark Gemers signs a contract with Toyota as their #1 driver
- Darius Kucej steps down as CEO of Vanwall Racing, and in his place comes Jensen Howard
- Stellaris GPRT is sold to Mercedes inc. - Team takes the name: Mercedes-Benz Autosport
- Kimi Antonelli scores the first Super Win of his and his team's career!
- Silverwood Ring is the first circuit to extend its Contract until Season 20
- One of the longest remaining Lap records has been broken! - Lap time at Circuito International de Mulegé set by Charles Csuz in season 3 was 1:23.640 - it has been broken by Andrew Merimen in season 13 with a time of 1:20.330
- Even though Mark Gemers didn't have high hopes for Toyota, they quickly signed him for another season, being now massively in debt only hoping to win the money back at the season's end
- Samuel Dan takes the Season 13 Formula X World Drivers' Championship victory, today for the second time since his debut championship win in season 1
- Lotus Formula X wins the Season 13 Formula X Constructers' Championship for the very first time with their drivers placed P1 and P2, the second time in FX history, right after Ferrari the season before
- Toyota's risk of signing Mark Gemers before the end of Season 13 doesn't seem to work out. Team is out of funds.

### Season 14

- Toyota is forced to terminate Mark Gemer's contract for Season 14
- Mark Gemers signs for Raven Racing as their #1 driver
- Chris Brownlee drivers for Raven Racing in the next season
- Mateo Riccu joins THeo Thomas in Aston Martin in the next season
- Kimi Antonelli signs a 2-season contract with Ferrari
- Toyota takes 10mil. € in loans to keep their position in the championship
- Ramon Pooken leaves Raven Racing after 7 seasons and joins Alpine until the end of Season 15
- Karim Ali is now the #1 driver for Toyota with his #2 teammate - Samuel Derrxe
- Joe Leech joins Mercedes-Benz Autosport
- The controversial winner of Season 5 Formula S Championship - Taylor Stevio - signs with Vanwall Racing as their #2 driver
- Taylor Stevio collects all the luck while others stuggle with engine issues, and climbs to the podium at the opening round of the season
- Kimi Antonelli scores a Super Win in the 6th round at the White Dunes circuit, scoring Ferraris 11th Super Win - matching the all-time record held by CycloneFox Motorsport
- Aurora Bay Circuit is the second track to lock their position in the calendar until season 20
- John Macak equals Mistyforest in Super Wins (5)
- Matthew Stevens and Andrew Merimen finish 1-2 in Mirai Racecource GP (round 12 of Season 14) and make Team Everest Motorsport reach 100 podiums as the 3rd team in history
- New fee regulations are going to be implemented in Season 16 - The GEN 4 Evo
- Chaos in the last 2 races (Metro GP / Phoenixville GP) - championship contending drivers suffer engine issues, which allowed Anton Yakushev (Alpine), and Theo Thomas (Aston Martin RBR) to win!
- Vanwall Racing terminates contract with Charles Csuz for Season 15 to save budget, and sign Karim Ali instead
- Raven Racing drops Pascal Wehrlein as their junior driver
- Raven Racing extends contracts for Mark Gemers and Chris Brownlee
- Chris Brownlee and Mark Gemers score first ever 1-2 finish for Raven Racing in Round 22 of Season 14 at the Alcanzar las Nubes Hillclimb Circuit
- John Macak wins the Season 14 Formula X World Drivers' Championship after many years of trying, after a failed attempt at the title back in Season 2 with Everest Motorsport, he did it!
- McLaren's dream is finally realized, as they win the Season 14 Formula X World Constructers' Championship, and proudly claim the Crown Championship title
- Charles Csuz reunited with RedBull Racing and Aston Martin, although under a different name now, to be there alongside Mateo Riccu as their #2 driver
- Samuel Derrxe recieves a 2-season race ban for having 12 Penalty Points, and being in debt
- Karim Ali's contract with Vanwall Racing falls apart as he recieves a 1 season race ban for being in debt
- Everest Motorsport director of engineering Frederic LaRossa leaves the team

### Season 15

- A new face in the engineering department - Andréas De Tomassi is the new technical director at Everest Motorsport
- Aston Martin RedBull Racing spends nearly all of their budget on driver line-up - team value is dropped down to 3.5mil. €
- Samuel Kollar is signed to Vanwall Racing as their #1 driver after 10 seasons of absence
- Alpine's funds are down to 0€
- Toyota stays in Formula X, but renames to Toyota BMW Motorsport, undergoes massive management changes with Kazuki Nakajima, son of Satoru Nakajima (Team Mugen CEO) in the head lead role, and BMW as their engine supplier
- Lotus Formula X develops a completely new engine with a different construction than the standard first developed by Ferrari, which leads to a stunning sound
- Season 16 changes its Team capacity restriction to 12 teams!
- Lacy Sixth joins Formula X and will be driving for Toyota BMW Motorsport
- Sahara Loop desert circuit leaves calendar due to its difficulty to adapt to new regulations
- Castello GP returns with a huge makeover under a new name - Nordbakken Twincross Raceway
- It is the start of the season, and Andrea Ivanicova leads Samuel Dan in a wonderful 1-2 finish comeback for Lotus Formula X
- Chaos at Mexico GP - issue with walls and barriers concern the Comission of Racing
- Chaos repeats in Circuit Mulege International, with multiple drivers DNF
- The Canyon Giant Raceway Grand Prix is cancelled due to the dangers of the track - points are given to drivers according to their qualification position
- In the turn of events at The Canyon Giant GP, John Macak scored the pole position, and thus the 10th Super Win, and 50th win for McLaren FXRT in round 11 of Season 15 of Formula X World Championship
- Another lap record from the V8 era was broken - this second longest remaining lap record in Nordbakken Twincross Raceway scored by Samuel Dan in Season 3 with time 1:04.175, was smashed by Darius Kucej from McLaren in Season 15 and set a time of 1:00.998
- John Macak scores 11th Super Win for McLaren FXRT in round 15 at the Neo-Airen GP
- John Macak's record streak of 10 consecutive wins is broken by a crash in Stellar Grand Prix
- McLaren FXRT scores their 150th and 151st podium in Formula X in the 22nd Round at the Alcanzar Las Nubes Hillclimb circuit
- John Macak and Darius Kucej are on the top steps once again, but with one more race to come, will McLaren be the first team to break the 600pts barrier in the non-extended seasons?
- John Macak wins his second World Drivers' Championship title in a row for McLaren FXRT
- McLaren FXRT wins for the second season in a row the Crown World Constructers' Championship
- Mika Häkkinen leaves Everest Motorsport as their CEO for many successful seasons, in his place comes Carlo Franchi
- Ross Brawn says he's tired of managing the team and working on updates on the car, that's why he decided to remove himself from the car development area
- Ricciardo Serra is the new head of engineering
- Samuel Kollar and Elliot Higgins are denied participation in Season 16 of Formula X World Championship for being in debt

### Season 16

- The season opens with a contract and a mutual agreement between the teams to allow 12 teams under a condition, that whoever places last, will be out the next season! - All teams agreed with this
- Yamaha Racing joins the championship after winning in Formula S, with Frederic LaRossa as the director of engineering, and Fernando Alonso as the team principal
- Oliver Bearman and Valentino Rossi join Formula X
- Liam Lawson joins Aston Martin RedBull Racing as their #2 driver
- Audi extends contract with Raven Racing by one more season
- Team Mugen is revived from dead, with the team's original director Satoru Nakajima, powered by Lexus
- Charles Csuz returns to Raven Racing after 10 seasons, and partners 2x World Champion Samuel Dan
- It is confirmed! Raven Racing races its last season before a takeover of Audi Sport in Season 17
- Felix Rastt will be the CEO of the new Audi Sport Team
- Mark Gemers signs for Lotus Formula X in Season 16
- Logan Sargeant joins Mercedes-Benz Autosport to substitute for Elliot Higgins
- Sukar Jaka drives for Vanwall Racing as their #2 driver - Is Vanwall making a mistake by signing an unexperienced driver?
- Vanwall Racing partners with Ford to develop their Evo Engine in Season 16
- A minor change in the Points System - The 3rd place now recieves 15 points, instead of 16
- Lotus' junior driver Hoki Hoshi joins the team in Formula X
- Theo Thomas and Lacy Sixth score a 1-2 finish for a rookie team Jaguar in their first ever race!
- A first ever podium for Team Mugen - Satoru Nakajima celebrates this monumental event with driver Chris Brownlee who finished 3rd at The White Dunes Circuit
- Formula S champion Taylor Stevio gets disqualified for violating car regulation rules and dangerous on-track behaviour
- Everest Motorsport is back in pace after the first round of upgrades with a Super Win and a 1-2 finish for their team!
- Taylor Stevio acumulated 12 penalty points (10 in Round 8 - Canyon Giant) and will be denied a race seat in the next season
- Ross Brawn leaves Lotus Formula X - a team he built, at the end of the season. Saying "It's sad to leave something I built behind, but I can't be apart of the all the internal chaos"
- David Palmer becomes the new CEO of Lotus Formula X
- Samuel Dan claims a Super Win at NeoAiren City GP for Raven Racing - their first win of the season
- Sukar Jaka recieves his 12th penalty point (in round 13 - Martinhall) which gets him a ban from racing in the next season
- Darius Kucej - former Vanwall Racing CEO - describes team Vanwall Racing as a ''sinking ship'' after he and Charles Csuz left the team, and that ''Nobody wants to race for them, which is unfortunate given their long history of achievements.''
- Mateo Riccu scores the first Super Win for Aston Martin RedBull Racing in round 16 of the 16th season at the Velocity Valley Circuit
- Jaguar's lead is now down to 1 point after round 16, with John Macak (120) catching up to Lacy Sixth (128)
- Aston Martin RedBull Racing is in their best form since Season 9, and only 6 points behind the Constructors' Championship leader after round 16
- Vanwall Racing's Ford engine turnes out to be exrtremely underdeveloped and underpowered
- Vanwall Racing is preparing for the departure from competing in Formula X - they are dropping their junior programme, and stopped working on upgrades
- Mateo Riccu claims his 100th podium in round 22 of Season 16 at the Stellar Grand Prix
- Lacy Sixth wins the Season 16 World Drivers' Championship
- Jaguar manages to hold onto the lead and win the World Constructors' Championship
- Ramon Pooken retires from racing after 12 full seasons, racing prominantly for Raven Racing, then 1 season for RedBull Racing, and towards the end of his carreer for Alpine. He managed to score 2 wins - at Lotus GP (S8), and Neo-Airen GP (S12), and a notable 24 podiums
- Mateo Riccu retires from racing after a very successful career, having battled with champions such as Jodie Higgins, Samuel Dan, Mark Gemers, John Macak, and now Lacy Sixth, with 4 WDC, 11 Super Wins, 45 Wins, and 100 podiums - all as the most successful Ferarri Driver
- An extremely unfortunate manufacturer change, inexperienced drivers, and financial mismanagement - Vanwall Racing, a team with a long legacy of winning in Formula X is ordered according to the contract to shut down fascilities and leave Formula X World Championship

### Season 17

- The season opens with another contract and a mutual agreement between the teams to allow 11 teams under a condition, that whoever places last, will be out the next season! - All teams agreed with this
- Jodie Higgins signs for Lotus Formula X
- John Macak drives for Ferarri until Season 19
- McLaren sign a temporary rookie Bruno Senna to compete in this season alongside Darius Kucej
- Elliot Higgins is back to drive for Mercedes-Benz Autosport
- Pascal Wehrlein joins the Championship driving for Aston Martin RedBull Racing for this season
- Anthon Kubica is the other new rookie, and drives in Alpine under his fathers guidance
- Mark Rosberg is a reserve driver for Everest Motorsport
- Raven Racing is sold Audi, and the team becomes Audi Sport
- Alpine is on the verge of collapse as their debts deepen
- Mugen CEO Satoru Nakajima confirms partnership with engine manufacturer Honda, who will return after 9 seasons for Season 18 and onwards
- Adrian Newey hints at a potential leave from the Aston Martin RedBull Racing team
- Audi attract sponsor NEOM and becomes the title sponsor for the team
- Gianpierro Lambiasse also plans to retire from Ferrari Works Team
- Only one week until the season starts - a season with the closest competition yet, and the most being at stake - a place the next championships!
- The season has started with a win for Darius Kucej (McLaren), and Valentino Rossi and Matthew Stevens on the podium, Liam Lawson being disqualified after his car had illegal modifications
- At round 2 of the 17th season, team McLaren FXRT had passed team Formula Ferrari in wins and podiums, thanks to a podium from Darius Kucej and a win from the team's rookie driver Bruno Senna
- The battle is on between Matthew Stevens and Darius Kucej! Only 6 points separate the two drivers going into the final round of the first half of the season!
- After a back and forth with his rival, Matthew Stevens manages to hold on to the lead for the half season and 3Quarter season standings, now with 8 points ahead of Darius Kucej
- Kimi Antonelli smashes the oldest lap record still in FX with a time of 1:24.952 at round 18 at the Greenstone Circuit - a lap record set by Chris Brownlee way back in Season 2: 1:29.137
- Charles Csuz scores the first podium for NEOM Audi Sport at round 19 at the Greenstone Circuit
- Darius Kucej wins the Season 17 World Drivers' Championship
- Matthew Stevens and Andrew Merimen join forces for the last time to claim the World Constructers' Championship trophy for Everest Motorsport in the last race at the Lotus GP, scoring a 1-2 finish and a fastest lap
- The same way it was in season 16, the last placed team is ordered to leave the championship - this time it is Mercedes-Benz Autosport who leave with 2 wins, 9 podiums and 5 seasons of racing
- Darius Kucej announces that he achieved his long time goal of becoming a champion and retires from racing in Formula X, with 3 Super Wins, 27 wins, 91 podiums, and 26 fastest laps
- Following Darius Kucej, Samuel Dan leaves Formula X, the only driver to date to win a championships with 2 different teams. He scored the highest amount of Super wins (15), 32 wins, 80 podiums, and enormous 72 fastest laps with 8 fastest lapper awards
- Bruno Senna's unexpected promising results keep him a door open at team McLaren, even though he has to withdraw from racing in the next season
- Robert Kubica steps down as the CEO of Alpine
- The internal struggles at Lotus Formula X team continue, as a result, both David Palmer the CEO, and Ricciardo Serra the Technical Director leave the team
- Gianpierro Lambiasse leaves Formula Ferrari as the most successful engineer at this time
- Anton Yakushev retires from racing after struggling at Alpine. During his career, he scored 1 WDC podium, 9 wins, 47 podiums, and 8 fastest laps, having raced for 17 seasons
- Chris Brownlee gets to race for McLaren in their emergency driver search after Kucej annouced his leave
- Joe Leech receives a 1 season race ban for being 1.3mil. € in debt
- Zak Brown steps down as the CEO of McLaren FXRT

### Season 18

- Andréas de Tomassi joins Formula Ferrari as their Technical Director
- Andrea Stella is the new CEO for McLaren FXRT
- Martin Masotti takes the role of a CEO at Lotus, and plans to make huge overhauls to the team
- After many seasons at Aston Martin, Adrian Newey decides to leave the team despite their recent improvements, to reunite with his first winning driver - MistyForest at the Lotus team
- Leon Jean-Pierre Salot is the CEO of Alpine
- Mark Williams joins Everest Motorsport as the Head of Engineering
- Jaguar decides to work on their own engine and cancel the partnership with BMW
- Honda returnes to Formula X after 9 seasons in partnership with Mugen, team renames to Mugen Honda 無限
- Martin Masotti announces that Lotus Engines programme is officially ended, as he proudly welcomes Cosworth, this time as a sole engine manufacturer, back to Formula X
- Lotus Formula X enters the new season as House Lotus after many team renovations under Martin Masotti's leadership
- Renowned engineer Jonas Coleman joins Aston Martin RedBull Racing team as their head of engineering
- McLaren CEO Andrea Stella embraces changes within the team and renames the team to McLaren XR ([Formula]X Race)
- After the departure of Mercedes, and the rebrand of McLaren, the team switches to Mercedes power units
- Elliot Higgins continues driving in Formula X with Aston Martin RedBull Racing
- A shoking twist - Matthew Stevens joins Alpine. Will this unexpected move bring them success with the new management?
- A historical reevaluation of racing results! Andrea Ivanicova was disqualified from Lotus Grand Prix in Season 10, that means she loses the World Champion title, which now goes to Mateo Riccu, making him the second ever 4-time World Champion!
- Andrea Ivanicova leaves Formula X after hearing the terrible reevaluation news
- Joe Leech has been pardoned and signs a contract with McLaren XR
- The biggest value change has been implemented since S5!
- Chris Brownlee wins the season opener, and for the first time in his career leads the world championship!
- Kamui Kobayashi scores a podium in his first race with Mugen Honda
- Lotus is back on the top step of the podium with Jodie Higgins in round 4!
- Jodie Higgins leads the championship after Q1 with a 15 point gap to John Macak
- It was a podium at round 3, now a win at round 7 for Carlos Alonso!
- Matthew Stevens seemd to be struggling at Alpine since the start of the season, but has now pulled a win at Canyon Giant out of nowhere, being it his third win at that circuit in a row!
- A sentence no one would believe a few seasons back. Alpine is on the rise! Anthon Kubica won the 10th round at Grand Lluvia Circuit.
- It's official! RedBull Racing and Aston Martin part ways at the end of the season!
- Jodie Higgins scores the 100th podium for Lotus in the 11th round at the Velocity Valley circuit, making Lotus the 4th team in history to achieve such feat!
- Pascal Wehrlein score his first win for team Jaguar after facing many setbacks in the first half of the season
- Chris Brownlee scores his first ever Super Win in round 13 of the 18th season at Martinhall Circuit for McLaren XRace
- Mark Rosberg comes 3rd for his first podium, after half a season of bad luck, in round 14 at the Phoenixville Autodrome Circuit, and later scores his first win in round 21 at the Guanajuato GP
- In the last rounds, Kimi Antonelli pulls an increadible performance and manages to overtake Jodie Higgins in points in the last race to win the Season 18 Formula X World Drivers' Championship title for the first time!
- Formula Ferrari earns their 4th Crown Championship thanks to Kimi Antonelli and John Macak, and their 5th WCC!
- To the staff's surprise, Chris Brownlee is awarded the Fastest Lapper award as he places 4th, with his teammate Joe Leech in 5th to outperform expectations - the decision to pick only 1 driver for the next season will be extremely difficult!
- Carlos Alonso was the rookie of the season, having placed 9th overall!

### Season 19

- Jodie Higgins extends her contract with House Lotus until season 20
- Mark Gemers does not extend his contract with Lotus and the 2x World Champion retires, scoring 4 Superwins, 22 wins, 69 podiums, and 18 Fastest laps
- Renault decides to double down on the team Alpine's recent "success" and decides to go all in and renames to Renault Sport
- Honda buys all the facilities of Mugen and become a factory team entry for the first time under the name of Honda
- Mika Häkkinen and Nico Rosberg join their efforts to revive one of the giants - Stellaris
- RedBull fully leaves Aston Martin, while they now become the soverign factory team
- Gianpierro Lambiasse becomes the CEO of Aston Martin Racing
- Franz Hanstein replaces Mark Williams at Everest Motorsport
- Ayao Komatsu is the CEO of the new team Honda, and they sign Ido Takada as their Technical Director
- Jaguar signs John Barnard as their head of engineering
- Frederic LaRossa switches teams and partners with Renault Sport
- Nihon Design Yamaha signs a rookie engineer Tsutomu Tomita in an attempt to be more Japanese-oriented
- While Audi loses its title sponsor NEOM, they do a slight rebrand with James Vowles as a new CEO, and Johnatan Wheatly as their Technical Director
- Nico Rosberg becomes the CEO of the revived Team Stellaris
- Team Stellaris partners with Toyota once again after 18 seasons
- Luca Tyrell, a rookie engineer steps up to be the new Head of Engineering for Team Stellaris
- The internal rivalries at Jaguar led to Pascal Wehrlein leaving the team
- Audi's new confident rebrand and restructure attracted Pascal Wehrlein as he sign a 2 season deal with them
- Samuel William Moon is promoted from the Audi Academy and signs with the team until Season 20
- Valentino Rossi and Carlos Alonso extend their contracts with Nihon Design Yamaha
- Bruno Senna returns to McLaren and signs a multi-season contract
- Renault Sport extends contracts with both of their drivers, this time paying Matthew Stevens a full contract price
- Hoki Hoshi returns to Formula X and is now a #2 driver for Jaguar
- Alpine plans on entering Formula S series
- McLaren made their decision and signed Chris Brownlee for the next season, which means, that Joe Leech has no seat for the next season
- Joe Leech decides to retire from Formula X, leaving a 14-season-long, troubled yet beautiful career behind, extracting maximum out of every backmarker car and earning a total of 6 wins and 25 podiums
- Andrew Merimen joins House Lotus for the next 2 seasons
- Elliot Higgins returns to Everest Motorsport
- Jaan Mardenborough is called up to Aston Martin Racing alongside a returning Theo Thomas
- Charles Csuz joins Team Stellaris along with a rookie Mick Schumacher
- Jaan Mardenborough is the #2 driver for Aston Martin Racing
- On the circuit Bruno Senna achieved his maiden win back in season 17, he now achieves his first Super Win
- Kobayashi scores the first win for Honda's standalone team in round 4 at the Mulegé GP
- Current championship leader Jodie Higgins scores a SuperWin at round 8 at the Canyon Giant and equals Mateo Riccus record of 45 career wins
- Anthon Kubica leads Matthew Stevens in Renault Sport's first ever 1-2 finish in round 11 at the Velocity Valley Circuit
- Theo Thomas grabs a podium at Velocity Valley after a tough first half of the season, Aston Martin still in last place
- Jodie Higgins is the second driver in history of the sport to achieve 100 podium finishes - she secured this stat by winning round 14 at the Phoenixville circuit
- At the same time as Jodie Higgins' achievement, John Macak's P2 at Phoenixville was a 200th podium for Formula Ferrari
- In round 14 of season 19, the current championship leader and a 4x WDC Jodie Higgins already has more points than a Lacy Sixth scored total in his championship season
- Stellaris is back on the podium for the first time since season 11 as Charles Csuz scores a P2 in round 15 at the Silverwood GP
- House Lotus is the 3rd team in history to achieve 50 wins
- Lacy Sixth is disqualified from the race after comission reviewed changes made to his car
- Jodie Higgins is on a record breaking streak - this time being the first driver ever to achieve 50 wins
- Chris Brownlee wins the Stellar GP, and with that scores McLaren's 200th podium as they become the 2nd team in history to achieve this
- Jodie Higgins made it and claimed her 5th Formula X World Drivers' Championship title after a tough battle last season, the pairing of her with Adrian Newey paid off
- House Lotus wins the Season 19 Formula X World Constructers' Championship, and bring home their 2nd Crown Championship
- John Macak retires from the sport as a 2x World Champion, as the 2nd highest SuperLicene scoring driver of all time, with 12 SuperWins, 44 wins, 99 podiums, and 32 Fastest Laps
---

# Part IV — Formula S

### Formula S

_The feeder championship: teams, drivers, races and standings._

> Source grid: 768 rows x 27 cols - 19 data block(s).


**Block 1 — sheet rows 1–12**

| Formula S World Championship - Extra League | TEAMS QUALIFIED FOR FORMULA X CHAMPIONSHIP | K | TEAMS PRIORITY WAITLIST: |
|---|---|---|---|
| Formula S monoposts must be classed max at S2-998, with a V8 engine configuration | CycloneFox Team | 1 | Silvæ Racing |
| If team wins, they may join Formula X Championship, but must participate in minimum of 2 seasons (in use from S10) | Renault | 2 | SoleStar |
| ...or get combined 600 points and finish 2nd at least once | Raven Racing | 3 | Vanwall Racing |
| ...or comply under the rules of FX on joining an FX-WC | Team Lotus | 4 | Volkermann |
| MAX 12 TEAMS - Teams that currently race in Formula X cannot Race in Formula S (in use from S10) | Toyota GR Racing | 5 | 47 Samurai Team - 四十七士 (Shijūshichishi) |
| If team places in 10th or less, they earn a strike - 3 strikes and the team is out of Formula S | Nissan Nismo | 6 | Sträthorn |
| Max 10 tracks, two of which hosting two rounds | Quadra | 7 | Porsche Rennsport Design |
| New / Junior drivers only! | Yamaha Racing | 8 | Tenkai Zero Racing |
| Long-contracted Formula X drivers, and Formula S WDCs cannot race in next seasons of Formula S | Reeves ARCH Racing | 9 | Raikönnen Corse |
| FS races alongside FX at the same time: FS races at the same circuit just before FX race starts there |  | 10 |  |
| /\ /\ /\ canonically |  |  |  |


**Block 2 — sheet rows 14–58**

| A | TEAMS ACCOMPLISHMENTS: | C | D | Points per Season | Seasons racing | Participating in | Strikes: | Team backer/CEO: |
|---|---|---|---|---|---|---|---|---|
| 1 | 🥇🥇🥈🥉 | 1307 | Nissan Nismo | 145.2222222 | 9 | Season 3.. |  | Tajihiro Nataru |
| 2 | 🥇🥇🥈🥉 | 960 | Quadra | 137.1428571 | 7 | Season 5.. |  | James Steward |
| 3 | 🥉🥉🥉🥉 | 918 | Apollo GP | 114.75 | 8 | Season 4.. | 1 | Richard Nawland |
| 4 | 🥈🥈🥈 | 722 | Team 6Sense | 120.3333333 | 6 | Season 6.. |  | Mark Webber |
| 5 |  | 665 | Ghost Team Koenigsegg | 95 | 7 | Season 5.. | 1 | Christian van Koenigsegg |
| 6 | 🥈🥉 | 631 | Team Lotus | 105.1666667 | 6 | Season 2.. Season 7 | 2 | Ross Brawn |
| 7 | 🥈🥉 | 555 | Audi Sport | 111 | 5 | Season 4.. Season 8 |  | Felix Rastt |
| 8 | 🥇🥉 | 552 | Renault | 138 | 4 | Season 1.. Season 4 |  | Robert Kubica |
| 9 | 🥈🥈 | 510 | Toyota GR Racing | 127.5 | 4 | Season 2.. Season 5 |  | Tsutomu Tomita |
| 10 | 🥇 | 503 | Alpha Romeo | 125.75 | 4 | Season 8.. |  | Antonio Giovinazzi |
| 11 | 🥇🥇 | 472 | Raven Racing | 157.3333333 | 3 | Season 2.. Season 4 |  | Martin Masotti |
| 12 | 🥇🥈 | 444 | Reeves ARCH Racing | 148 | 3 | Season 9... |  | Keanu Reeves |
| 13 | 🥉 | 383 | Velocity Koenigsegg | 127.6666667 | 3 | Season 2.. Season 4 |  | Anton Kuszak |
| 14 |  | 335 | Onyx Competition | 83.75 | 4 | Season 8.. | 2 | Kyle Johnson |
| 15 |  | 301 | Hoonigan | 60.2 | 5 | Season 6.. Season 10 | OUT | Ken Block |
| 16 |  | 300 | RedBull Racing | 100 | 3 | Season 1.. Season 3 |  | Christian Horner |
| 17 | 🥉 | 281 | Magma Genesis | 140.5 | 2 | Season 10... |  | Liam Browning |
| 18 |  | 273 | McLaren FSRT | 91 | 3 | Season 5.. Season 7 |  | Zak Brown |
| 19 |  | 250 | Williams | 62.5 | 4 | Season 8.. | OUT | Tom Williams |
| 20 | 🥇 | 244 | CycloneFox Team | 244 | 1 | Season 1 |  | Samuel Dan |
| 21 | 🥇 | 232 | Yamaha Racing | 232 | 1 | Season 7 |  | Fernando Alonso |
| 22 |  | 167 | Ferrari | 83.5 | 2 | Season 1.. Season 2 |  | Charles Ascari |
| 23 |  | 165 | Team Cyan | 55 | 3 | Season 2.. Season 4 | OUT | Oscar Thompson |
| 24 | 🥈 | 160 | Dark Ravens | 160 | 1 | Season 1 |  | Sir William Dawes |
| 25 |  | 133 | Blaze Point | 44.33333333 | 3 | Season 2.. Season 4 | OUT | Lawrence Baretto |
| 26 |  | 131 | SabreTxch Motorsport Movements | 65.5 | 2 | Season 10... | 1 | Nico Rosberg |
| 27 |  | 128 | Waveform+ Racing | 42.66666667 | 3 | Season 1.. Season 3 | OUT | David Messner |
| 28 |  | 123 | Monster AMG Racing | 123 | 1 | Season 5 |  | Toto Wolff |
| 29 |  | 99 | YonTenRei | 49.5 | 2 | Season 5.. Season 6 | OUT | Kazuki Nakajima |
| 30 |  | 98 | Everest Motorsport | 98 | 1 | Season 1 |  | Ross Brawn |
| 31 |  | 98 | Rayfield | 98 | 1 | Season 11... |  | Kiro Atanera |
| 32 |  | 68 | AlphaTauri | 68 | 1 | Season 1 |  | Fred Vasseur |
| 33 |  | 46 | Mercedes-AMG | 46 | 1 | Season 1 | 1 | Toto Wolff |
| 34 |  | - | Raikönnen Corse | - | - | - |  | Kimi Raikonnen |
| 35 |  | - | Volkermann | - | - | - |  | Richard Volkermann |
| 36 |  | - | SoleStar | - | - | - |  | Damian Walker |
| 37 |  | - | Porsche RennSport Design | - | - | - |  | Fritz Hanstein |
| 38 |  | - | Silvæ Racing | - | - | - |  | Michael Schumacher |
| 39 |  | - | 47 Samurai Team - 四十七士 | - | - | - |  | Yensen Takemura |
| 40 |  | - | Tenkai Zero Racing | - | - | - |  |  |
| 41 |  | - | Sträthorn | - | - | - |  |  |
| 42 |  | - | Vanwall Racing | - | - | - |  | Henry Vanderwell |
|  |  |  |  |  |  |  |  | red-italic = now in FX only |
|  |  |  |  |  |  |  |  | red = present in both FS and FX |


**Block 3 — sheet rows 60–61**

| K |
|---|
| black = in FS only |
| gray-italic = were or will be in FS, or non-present anywhere |


**Block 4 — sheet rows 63–134**

| Achievements: | # | Driver: | Raced in seasons: | Season finishes: | Gained SL Points: | Raced for teams: | I | J | K | L | Driver class: |
|---|---|---|---|---|---|---|---|---|---|---|---|
|  | #10 | Juju Noda | 10... | 11, 7 | 5 | Williams | Nissan Nismo |  |  |  | Formula S: Class of Season 9 |
| 🥇 | #10 | Kamui Kobayashi | 5... 9 | 8, 7, 7, 12, 1 | 31 | Apollo GP |  |  |  |  | Formula S: Class of Season 5 |
|  | #10 | Peter Ridzon | 4... 9 | 19, 18, 13, 19, 17, 19 | 0 | Team Cyan | YonTenRei | Hoonigan | Nissan Nismo | Williams | Formula S: Class of Season 4 |
|  | #11 | Chris Brownlee | 1... 3 | 14, 10, 14 | - | RedBull Racing | Team Cyan |  |  |  | GP-Sprint: 1st Class |
| 🥇 | #12 | Kimi Antonelli | 4 | 1 | 16 | Raven Racing |  |  |  |  | Formula S: Class of Season 4 |
|  | #12 | Nick Andrew | 5... | 7, 16, 11, 19, 18, 8, 15 | 7 | Nissan Nismo | Hoonigan | Onyx Competition |  |  | Formula S: Class of Season 5 |
|  | #13 | Nicolas Karkels | 1 | 8 | - | Waveform+ Racing |  |  |  |  | GP-Sprint: 1st Class |
|  | #14 | Jodie Higgins | 1... 4 | 5, 4, 4, 11 | 1 | Renault |  |  |  |  | GP-Sprint: 1st Class |
|  | #15 | Teo Ascari | 10... | 15, 10 | 2 | Magma Genesis |  |  |  |  | Formula S: Class of Season 10 |
| 🥇 | #16 | Lacy Sixth | 6 | 1 | 17 | Audi Sport |  |  |  |  | Formula S: Class of Season 6 |
|  | #16 | Christopher Hasse | 11... | 4 | 8 | Nissan Nismo |  |  |  |  | Formula S: Class of Season 11 |
|  | #17 | Joe Leech | 5 | 20 | 0 | Team Lotus |  |  |  |  | Formula S: Class of Season 5 |
|  | #17 | Sha Ymo | 5... 6 | 14, 19 | 0 | YonTenRei |  |  |  |  | Formula S: Class of Season 5 |
|  | #18 | Sir John Geilver | 4... 7 | 15, 11, 20, 12 | 1 | Audi Sport | McLaren |  |  |  | Formula S: Class of Season 4 |
|  | #19 | Samuel Derrxe | 2... 3 | 13, 19 | - | Blaze Point | Waveform+ Racing |  |  |  | GP-Sprint: 2nd Class |
|  | #2 | Logan Sargeant | 7... | 6, 10, 12, 12, 21 | 11 | Team 6Sense | Onyx Competition | SabreTxch Movements |  |  | Formula S: Class of Season 7 |
|  | #20 | Matthew Stevens | 1... 3 | 18, 15, 9 | - | Waveform+ Racing | Team Cyan | Velocity Koenigsegg |  |  | GP-Sprint: 1st Class |
|  | #22 | Ruben Manuel Fangio | 10... | 17, 20 | 0 | Alpha Romeo |  |  |  |  | Formula S: Class of Season 10 |
|  | #23 | Jaan Mardenborough | 6... | 5, 8, 15, 9, 5 | 20 | Team 6Sense | Nissan Nismo |  |  |  | Formula S: Class of Season 6 |
| 🥈 | #24 | Bruno Senna | 8, 10 | 6, 2 | 20 | Onyx Competition | ARCH Racing |  |  |  | Formula S: Class of Season 8 |
|  | #25 | Andrea Ivanicova | 2... 4 | 6, 5, 5 | 6 | Team Lotus |  |  |  |  | GP-Sprint: 2nd Class |
|  | #27 | Enzo Afarina | 9... | 14, 22, 23 | 1 | Onyx Competition | Hoonigan | Williams |  |  | Formula S: Class of Season 9 |
| 🥇🥉 | #3 | Andrew Merimen | 1... 3 | 3, 1, 12 | - | Renault |  |  |  |  | GP-Sprint: 1st Class |
|  | #3 | Franz Hermann | 10... | 14, 8 | 7 | SabreTxch Movements | ARCH Racing |  |  |  | Formula S: Class of Season 10 |
|  | #30 | Liam Lawson | 4... 7 | 7, 6, 6, 13 | 16 | Apollo GP |  |  |  |  | Formula S: Class of Season 4 |
|  | #31 | Eric Villenueve | 2... 3 | 18, 20 | - | Blaze Point | Team Cyan |  |  |  | GP-Sprint: 2nd Class |
|  | #32 | Richard Kantorak | 1 | 10 | - | Ferrari |  |  |  |  | GP-Sprint: 1st Class |
|  | #33 | Max Goodspeed | 6... | 10, 16, 8, 7, 6, 11 | 9 | Quadra |  |  |  |  | Formula S: Class of Season 6 |
|  | #34 | Damian Walker Jr. | 8... | 16, 11, 20, 12 | 5 | Koenigsegg Ghost FS | Williams | Team 6Sense | Rayfield |  | Formula S: Class of Season 8 |
|  | #35 | Yuwan Thayakaran | 5... | 9, 8, 20, 4, 13, 16 | 15 | Koenigsegg Ghost FS | Ghost Team Koenigsegg |  |  |  | Formula S: Class of Season 5 |
|  | #36 | Natalie Cruz | 1 | 13 | - | Ferrari |  |  |  |  | GP-Sprint: 1st Class |
|  | #37 | Michael Andretti | 9... | 17, 23, 24 | 0 | Apollo GP |  |  |  |  | Formula S: Class of Season 9 |
|  | #4 | Daniel Dann | 6... | 9, 5, 7, 15, 18, 6 | 17 | McLaren FSRT | Audi Sport | Ghost Team Koenigsegg |  |  | Formula S: Class of Season 6 |
| 🥈 | #41 | Carlos Alonso | 8... 9 | 9, 2 | 16 | Onyx Competition | Alpha Romeo |  |  |  | Formula S: Class of Season 8 |
|  | #43 | Lia Block | 6... | 14, 15, 18, 5, 19, 22 | 9 | Hoonigan | Onyx Competition |  |  |  | Formula S: Class of Season 6 |
|  | #44 | Karim Ali | 2... 4 | 14, 15, 17 | 0 | Raven Racing | Blaze Point |  |  |  | GP-Sprint: 2nd Class |
| 🥈 | #45 | Theo Thomas | 2... 3, 4 | 7, 13, 2 | 13 | RedBull Racing | Quadra |  |  |  | GP-Sprint: 2nd Class |
| 🥇 | #46 | Valentino Rossi | 6... 7 | 4, 1 | 25 | Team Lotus | Yamaha |  |  |  | Formula S: Class of Season 6 |
| 🥇 | #47 | Mick Schumacher | 8... | 5, 8, 1 | 29 | Nissan Nismo |  |  |  |  | Formula S: Class of Season 8 |
|  | #5 | Elliot Higgins | 1... 3, 5 | 16, 11, 11, 10 | 2 | Mercedes-AMG | Team Cyan | Nissan | Toyota GR Racing |  | GP-Sprint: 1st Class |
| 🥈 | #51 | Anton Yakushev | 1... 4 | 15, 2, 7, 12 | 0 | Mercedes-AMG | Velocity Koenigsegg |  |  |  | GP-Sprint: 1st Class |
|  | #53 | Brychta Gonval | 1 | 17 | - | Everest Motorsport |  |  |  |  | GP-Sprint: 1st Class |
|  | #55 | Hoki Hoshi | 4... 7, 10 | 14, 16, 11, 14, 21 | 3 | Team Lotus | SabreTxch Movements |  |  |  | Formula S: Class of Season 4 |
|  | #57 | Oliver Kollar | 4... 7 | 13, 13, 18, 17 | 2 | Audi Sport | Quadra | Audi Sport | Team Lotus |  | Formula S: Class of Season 4 |
|  | #57 | Samuel Kollar | 1 | 12 | - | RedBull Racing |  |  |  |  | GP-Sprint: 1st Class |
|  | #59 | Ramon Pooken | 2... 3 | 19, 8 | - | Waveform+ Racing | RedBull Racing |  |  |  | GP-Sprint: 2nd Class |
| 🥈 | #6 | Mark Rosberg | 7... 8 | 4, 2 | 20 | Audi Sport | Team 6Sense |  |  |  | Formula S: Class of Season 7 |
|  | #60 | Samuel Frinz | 1... 2 | 6, 17 | - | Alpha Tauri | Ferrari |  |  |  | GP-Sprint: 1st Class |
|  | #61 | Scott Mansell | 8... | 13, 4, 7, 19 | 13 | Alpha Romeo | Team 6Sense |  |  |  | Formula S: Class of Season 8 |
|  | #61 | Ron Mesiac | 4... 5 | 10, 12 | 2 | Nissan | Audi Sport |  |  |  | Formula S: Class of Season 4 |
|  | #62 | Sukar Jaka | 2... 7 | 16, 18, 18, 15, 15, 18 | 2 | Waveform+ Racing | Renault | Monster AMG Racing | Team 6Sense | Audi Sport | GP-Sprint: 2nd Class |
|  | #66 | Isaac Hadjar | 9... | 10, 13, 18 | 3 | Quadra |  |  |  |  | Formula S: Class of Season 9 |
|  | #68 | Felix xQc | 6 | 17 | 0 | YonTenRei |  |  |  |  | Formula S: Class of Season 6 |
|  | #69 | Kalle Rovanperä | 10... | 4, 5 | 15 | Magma Genesis |  |  |  |  | Formula S: Class of Season 10 |
| 🥈 | #7 | Charles Csuz | 1... 4 | 7, 5, 16, 2 | 12 | Dark Ravens | Raven Racing | Toyota GR Racing |  |  | GP-Sprint: 1st Class |
| 🥉 | #7 | Mate Raikonnen | 8... | 11, 6, 3, 9 | 17 | Alpha Romeo |  |  |  |  | Formula S: Class of Season 8 |
| 🥉 | #72 | Samuel William Moon | 5... 10 | 4, 12, 10, 14, 3, 10 | 25 | Monster AMG Racing | Koenigsegg Ghost FS | Audi Sport | ARCH Racing |  | Formula S: Class of Season 5 |
| 🥇 | #75 | Taylor Stevio | 4... 5 | 16, 1 | 17 | Team Cyan | Nissan Nismo |  |  |  | Formula S: Class of Season 4 |
| 🥉🥉 | #8 | Darius Kucej | 1... 4 | 4, 3, 3, 4 | 8 | CycloneFox Team | Toyota GR Racing |  |  |  | GP-Sprint: 1st Class |
| 🥇🥈 | #81 | Mateo Riccu | 1... 4 | 2, 9, 1, 6 | 7 | Dark Ravens | Ferrari | Raven Racing |  |  | GP-Sprint: 1st Class |
| 🥉🥉 | #83 | Anthon Kubuca | 7... 8 | 3, 3 | 20 | Yamaha | Apollo GP |  |  |  | Formula S: Class of Season 7 |
|  | #83 | Simon Dunco | 1 | 9 | - | Alpha Tauri |  |  |  |  | GP-Sprint: 1st Class |
| 🥇 | #86 | Samuel Dan | 1... 4 | 1, 9, 6, 8 | 4 | CycloneFox Team | Team Lotus | Apollo GP |  |  | GP-Sprint: 1st Class |
| 🥈 | #87 | Oliver Bearman | 4... 7 | 9, 5, 2, 9 | 28 | Velocity Koenigsegg | Koenigsegg Ghost FS | Nissan Nismo |  |  | Formula S: Class of Season 4 |
| 🥈🥉 | #9 | Mark Gemers | 2... 4 | 20, 2, 3 | 9 | Toyota GR Racing | Nissan |  |  |  | GP-Sprint: 2nd Class |
|  | #9 | Mia Kayes | 3... 5 | 17, 20, 19 | 0 | Blaze Point | Toyota GR Racing |  |  |  | GP-Sprint: 3rd Class |
|  | #93 | Mahaveer Raghunathan | 8... 10 | 20, 20, 24 | 0 | Williams | Hoonigan | Apollo GP |  |  | Formula S: Class of Season 8 |
| 🥇🥈🥉🥉 | #94 | Pascal Wehrlein | 5... 8 | 3, 3, 2, 1 | 53 | Audi Sport | Quadra |  |  |  | Formula S: Class of Season 5 |
| 🥉 | #95 | Christian Vanderwell | 10... | 9, 3 | 13 | Williams | Team 6Sense |  |  |  | Formula S: Class of Season 10 |
|  | #97 | John Macak | 1... 3, 5 | 11, 12, 10, 17 | 1 | Everest Motorsport | Velocity Koenigsegg | McLaren |  |  | GP-Sprint: 1st Class |
|  | #99 | Ugo Ugochukwu | 9 | 16 | 0 | ARCH Racing |  |  |  |  | Formula S: Class of Season 9 |
| 🥇 | #25 | Alex Arnoux | 11... | 1 | 18 | Apollo GP |  |  |  |  | Formula S: Class of Season 11 |
| 🥈 | #28 | Luca Novulari | 11... | 2 | 14 | ARCH Racing |  |  |  |  | Formula S: Class of Season 11 |
|  | #70 | Daniel Kristensen | 11... | 13 | 1 | Williams |  |  |  |  | Formula S: Class of Season 11 |
|  | #55 | Ian Vandenberg | 11... | 14 | 1 | Rayfield |  |  |  |  | Formula S: Class of Season 11 |
|  | #42 | Samuel Van Koenigsegg | 11... | 16 | 1 | Ghost Team Koenigsegg |  |  |  |  | Formula S: Class of Season 11 |
|  | #9 | Leonard Nish | 11... | 17 | 0 | SabreTxch Movements |  |  |  |  | Formula S: Class of Season 11 |


**Block 5 — sheet rows 136–157**

| GP- Sprint | C | D | Rush Mountain - Round 1 | Rush Mountain - Round 2 | Rush Mountain - Round 3 | The Line | Seaside GP - Round 1 | Seaside GP - Round 2 | Mexico GP - Round 1 | Mexico GP - Round 2 | Mulege Int. Circuit | Seaside - Round 3 | O |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Season 1 | Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Championship end result: |
| CycloneFox Team | #N/A | Samuel Dan | 20 | 20 | 20 | 20 | 20 | 20 | 10 | 14 | 3 | 20 | 167 |
|  | #N/A | Darius Kucej | 12 | 2 | 14 | - | 5 | - | 16 | 6 | 16 | 6 | 77 |
| Mercedes-AMG | #N/A | Elliot Higgins | - | - | - | - | 3 | - | 6 | - | 12 |  | 21 |
|  | #N/A | Anton Yakushev | 3 | - | - | - | - | - | 12 | 10 | - |  | 25 |
| Dark Ravens | #N/A | Charles Csuz | 16 | - | 5 | 16 | - | 5 | 4 | 5 | - | 4 | 55 |
|  | #N/A | Mateo Riccu | 5 | 1 | 3 | 14 | 16 | 8 | 20 | 16 | 10 | 12 | 105 |
| RedBull Racing | #N/A | Samuel Kollar | 14 | - | 8 | - | 1 | 4 | - | - | 5 | 10 | 42 |
|  | #N/A | Chris Brownlee | 6 | 4 | 4 | 10 | - | 3 | 5 | 2 | 4 |  | 38 |
| Renault | #N/A | Andrew Merimen | - | 5 | 12 | 5 | 14 | 10 | 2 | 12 | 20 | 1 | 81 |
|  | #N/A | Jodie Higgins | 4 | - | - | 2 | 2 | 6 | 8 | 20 | 14 | 16 | 72 |
| Ferrari | #N/A | Natalie Cruz | 8 | 12 | 10 | 4 | - | - | - | - | - | 8 | 42 |
|  | #N/A | Richard Kantorak | 10 | 14 | 2 | - | - | - | 1 | - | 2 | 14 | 43 |
| Everest Motorsport | #N/A | John Macak | - | 10 | - | 6 | 10 | 2 | 14 | - | 1 |  | 43 |
|  | #N/A | Brychta Gonval | 2 | 3 | 6 | 1 | 4 | - | - | 3 | - | 2 | 21 |
| Waveform+ Racing | #N/A | Nicolas Karkels | - | 16 | - | 3 | 12 | 16 | - | - | 8 |  | 55 |
|  | #N/A | Matthew Stevens | 1 | - | 1 | - | - | 1 | - | 8 | - |  | 11 |
| AlphaTauri | #N/A | Simon Dunco | - | 6 | - | 12 | 8 | 14 | - | 1 | - | 3 | 44 |
|  | #N/A | Samuel Frinz | - | 8 | 16 | 8 | 6 | 12 | 3 | 4 | 6 | 5 | 68 |
| - | - | - | - | - | - | - | - | - | - | - | - | - | - |
|  | - | - | - | - | - | - | - | - | - | - | - | - | - |


**Block 6 — sheet rows 159–177**

| B | Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: | H | GP Sprint Racing Leaderboard: | Points | Wins | Podiums |
|---|---|---|---|---|---|---|---|---|---|---|
|  | #N/A | CycloneFox Team | 167 | 77 | 244 | 1 | Samuel Dan | 167 | 7 | 8 |
| strike 1 | #N/A | Mercedes-AMG | 21 | 25 | 46 | 2 | Mateo Riccu | 105 | 1 | 4 |
|  | #N/A | Dark Ravens | 55 | 105 | 160 | 3 | Andrew Merimen | 81 | 1 | 2 |
|  | #N/A | RedBull Racing | 42 | 38 | 80 | 4 | Darius Kucej | 77 | 0 | 3 |
|  | #N/A | Renault | 81 | 72 | 153 | 5 | Jodie Higgins | 72 | 1 | 3 |
|  | #N/A | Ferrari | 42 | 43 | 85 | 6 | Samuel Frinz | 68 | 0 | 1 |
|  | #N/A | Everest Motorsport | 43 | 55 | 98 | 7 | Charles Csuz | 55 | 0 | 2 |
|  | #N/A | Waveform+ Racing | 11 | 44 | 55 | 8 | Nicolas Karkels | 55 | 0 | 2 |
|  | #N/A | AlphaTauri | 68 | 0 | 68 | 9 | Simon Dunco | 44 | 0 | 1 |
|  | - | - | - | - | - | 10 | Richard Kantorak | 43 | 0 | 2 |
|  |  |  |  |  |  | 11 | John Macak | 43 | 0 | 1 |
|  |  |  |  |  |  | 12 | Samuel Kollar | 42 | 0 | 1 |
|  |  |  |  |  |  | 13 | Natalie Cruz | 42 | 0 | 0 |
|  |  |  |  |  |  | 14 | Chris Brownlee | 38 | 0 | 0 |
|  |  |  |  |  |  | 15 | Anton Yakushev | 25 | 0 | 0 |
|  |  |  |  |  |  | 16 | Elliot Higgins | 21 | 0 | 0 |
|  |  |  |  |  |  | 17 | Brychta Gonval | 21 | 0 | 0 |
|  |  |  |  |  |  | 18 | Mattew Stevens | 11 | 0 | 0 |


**Block 7 — sheet rows 180–201**

| GP- Sprint | C | D | Rush Mountain - Round 1 | Rush Mountain - Round 2 | Circuito de México | Mulege Int. Circuit | Airen City - Round 1 | Airen City - Round 2 | Guanajuato Circuit | Aurora Bay - Round 1 | Aurora Bay - Round 2 | Silverwood Ring | O |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Season 2 | Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Championship end result: |
| Team Lotus | #N/A | Samuel Dan | 4 | 6 | 18 | 16 | 10 | - | 8 | - | - | - | 62 |
|  | 3 | Andrea Ivanicova | 5 | - | - | - | - | - | 25 | 25 | 25 | 1 | 81 |
| Velocity Koenigsegg | 13 | John Macak | - | - | 16 | 4 | - | - | - | 3 | 5 | 10 | 38 |
|  | #N/A | Anton Yakushev | 25 | 8 | 3 | 8 | 6 | 25 | 12 | 12 | 1 | 2 | 102 |
| Raven Racing | #N/A | Charles Csuz | 12 | 16 | 10 | 3 | 8 | 5 | 10 | - | 12 | 12 | 88 |
|  | #N/A | Karim Ali | 3 | 2 | - | 2 | - | 8 | 6 | - | 8 | 5 | 34 |
| RedBull Racing | #N/A | Theo Thomas | 8 | 3 | 8 | - | 16 | 1 | 16 | 1 | 6 | 6 | 65 |
|  | #N/A | Chris Brownlee | 16 | 18 | - | - | 2 | 18 | - | - | - | 4 | 58 |
| Renault | #N/A | Andrew Merimen | 18 | 12 | 25 | 6 | 18 | 16 | 5 | 2 | 4 | 25 | 131 |
|  | #N/A | Jodie Higgins | 10 | 5 | 4 | 18 | 25 | - | 3 | 4 | 18 | 3 | 90 |
| Ferrari | #N/A | Mateo Riccu | 6 | 1 | - | - | 5 | - | 4 | 18 | 10 | 18 | 62 |
|  | #N/A | Samuel Frinz | - | - | 12 | - | - | 3 | - | 5 | - | - | 20 |
| Team Cyan | #N/A | Elliot Higgins | 2 | 25 | 1 | - | 12 | 12 | - | - | - | - | 52 |
|  | #N/A | Mattehw Stevens | 1 | - | 5 | 10 | - | 4 | - | 8 | - | - | 28 |
| Waveform+ Racing | 17 | Ramon Pooken | - | - | 2 | - | - | - | 1 | 6 | 2 | - | 11 |
|  | #N/A | Sukar Jaka | - | - | 6 | 12 | - | 6 | - | - | 3 | - | 27 |
| Toyota GR Racing | #N/A | Darius Kucej | - | 4 | - | 25 | 4 | - | 18 | 16 | 16 | 16 | 99 |
|  | #N/A | Mark Gemers | - | - | - | - | - | - | - | - | - | - | 0 |
| Blaze Point | #N/A | Eric Villenueve | - | 10 | - | 1 | 1 | 2 | - | - | - | - | 14 |
|  | 14 | Samuel Derrxe | - | - | - | 5 | 3 | 10 | 2 | 10 | - | 8 | 38 |


**Block 8 — sheet rows 203–226**

| B | Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: | H | GP Sprint Racing Leaderboard: | Points | Wins | Podiums | NEWS BOARD: |
|---|---|---|---|---|---|---|---|---|---|---|---|
|  | #N/A | Team Lotus | 62 | 81 | 143 | 1 | Andrew Merimen | 131 | 2 | 5 | Renault is off to a great start to the season |
|  | #N/A | Velocity Koenigsegg | 38 | 102 | 140 | 2 | Anton Yakushev | 102 | 2 | 2 | Elliot Higgins claims the victory, after Samuel Dan hit the barrier in lap 13/20 |
|  | #N/A | Raven Racing | 88 | 34 | 122 | 3 | Darius Kucej | 99 | 1 | 5 | Circuit de Mexico is once again being raced on, and may even return to official FX calendar |
|  | #N/A | RedBull Racing | 65 | 58 | 123 | 4 | Jodie Higgins | 90 | 1 | 3 | The first 1-2 finish in histoy of GP-Sprints is claimed by Renault drivers Jodie Higgins and Andrew Merimen |
|  | #N/A | Renault | 131 | 90 | 221 | 5 | Charles Csuz | 88 | 0 | 1 | A Formula X World Driver's Champion - Mark Gemers, has not managed to start even once this GP-Sprint season |
|  | #N/A | Ferrari | 62 | 20 | 82 | 6 | Andrea Ivanicova | 81 | 3 | 3 | Andrea Ivanicova scores 3  wins in a row! |
|  | 6 | Team Cyan | 52 | 28 | 80 | 7 | Theo Thomas | 65 | 0 | 2 | Andrea Ivanicova's win streak ended in the last lap of Silverwood when another driver crashed into her causing her to spin out of control and out of track |
| strike 1 | #N/A | Waveform+ Racing | 11 | 27 | 38 | 8 | Mateo Riccu | 62 | 0 | 2 | Andrew Merimen wins the Season 2 Formula GP-Sprint Driver's Championship |
|  | #N/A | Toyota GR Racing | 99 | 0 | 99 | 9 | Samuel Dan | 62 | 0 | 2 | Renault wins as a Constructor |
| strike 1 | #N/A | Blaze Point | 14 | 38 | 52 | 10 | Chris Brownlee | 58 | 0 | 3 |  |
|  |  |  |  |  |  | 11 | Elliot Higgins | 52 | 1 | 1 |  |
| Rookies: |  | Replacement drivers: | backup drivers: |  |  | 12 | John Macak | 38 | 0 | 1 |  |
| Andrea Ivanicova |  | BuzzinCrib | Anton Yakushev | 2 |  | 13 | Samuel Derrxe | 38 | 0 | 0 |  |
| Karim Ali |  | DonjoewonSong | Charles Csuz | 3 |  | 14 | Karim Ali | 34 | 0 | 0 |  |
| Theo Thomas |  | Black Flaming | Theo Thomas | 3 |  | 15 | Matthew Stevens | 28 | 0 | 0 |  |
| Sukar Jaka |  | Mia | Jodie Higgins | 2 |  | 16 | Sukar Jaka | 27 | 0 | 0 |  |
| Samuel Derrxe |  |  | Mateo Riccu | 3 |  | 17 | Samuel Frinz | 20 | 0 | 0 |  |
| Ramon Pooken |  |  | Andrea Ivanicova | 3 |  | 18 | Eric Villenueve | 14 | 0 | 0 |  |
|  |  |  | Darius Kucej | 2 |  | 19 | Ramon Pooken | 11 | 0 | 0 |  |
|  |  |  | Ramon Pooken | 1 |  | 20 | Mark Gemers | 0 | 0 | 0 |  |
|  |  |  | Matthew Stevens |  |  |  |  |  |  |  |  |
|  |  |  | Samuel Derrxe |  |  |  |  |  |  |  |  |
|  |  |  | Andrew Merimen | 2 |  |  |  |  |  |  |  |


**Block 9 — sheet rows 229–250**

| GP- Sprint | C | D | Rush Mountain - Round 1 | Rush Mountain - Round 2 | Circuito de México | Mulege Int. Circuit | Airen City | Guanajuato Circuit | Horizon Ring | Aurora Bay - Round 1 | Aurora Bay - Round 2 | Silverwood Ring | O |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Season 3 | Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Championship end result: |
| Renault | #N/A | Andrew Merimen | - | - | - | - | - | 8 | 4 | 12 | 10 | - | 34 |
|  | #N/A | Jodie Higgins | 16 | 1 | - | - | 12 | - | 10 | 18 | 16 | 12 | 85 |
| Team Lotus | #N/A | Samuel Dan | 25 | - | 6 | 16 | - | - | - | - | - | 25 | 72 |
|  | #N/A | Andrea Ivanicova | - | - | - | - | 18 | 16 | - | 16 | 12 | 18 | 80 |
| Velocity Koenigsegg | #N/A | Anton Yakushev | 1 | - | 2 | 18 | 6 | - | 16 | 3 | 25 | - | 71 |
|  | 5 | Matthew Stevens | 12 | 25 | 3 | - | 8 | 10 | - | 4 | - | - | 62 |
| RedBull Racing | #N/A | Theo Thomas | - | 6 | . | - | - | 12 | - | 10 | 2 | 4 | 34 |
|  | #N/A | Ramon Pooken | 5 | 5 | 16 | - | 16 | 3 | 18 | 1 | - | - | 64 |
| Raven Racing | #N/A | Charles csuz | 6 | 8 | - | - | - | - | - | - | 8 | - | 22 |
|  | #N/A | Mateo Riccu | 4 | 10 | 18 | 10 | 4 | 25 | 8 | 25 | 18 | 16 | 138 |
| Toyota GR Racing | #N/A | Darius Kucej | 10 | 16 | 10 | 12 | 1 | 18 | 25 | - | - | - | 92 |
|  | 6 | John Macak | - | 12 | 25 | 5 | 10 | - | - | - | - | 10 | 62 |
| Nissan | #N/A | Elliot Higgins | - | - | 5 | 25 | - | 5 | - | 5 | - | 3 | 43 |
|  | #N/A | Mark Gemers | 18 | 18 | - | - | 25 | - | 12 | 8 | 5 | 8 | 94 |
| Team Cyan | #N/A | Chris Brownlee | 8 | 4 | - | 8 | - | 6 | - | 2 | 4 | 2 | 34 |
|  | 12 | Eric Villenueve | - | 3 | - | 2 | 3 | 1 | 3 | - | 1 | 1 | 14 |
| Blaze Point | #N/A | Karim Ali | 2 | 2 | - | 1 | 2 | - | 5 | 6 | 6 | 6 | 30 |
|  | #N/A | Mia Kayes | - | - | 8 | - | 5 | 4 | 2 | - | - | - | 19 |
| Waveform+ Racing | #N/A | Sukar Jaka | 3 | - | 1 | 6 | - | - | 6 | - | 3 | - | 19 |
|  | #N/A | Samuel Derrxe | - | - | 4 | 4 | - | 2 | 1 | - | - | 5 | 16 |


**Block 10 — sheet rows 252–276**

| B | Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: | H | GP Sprint Racing Leaderboard: | Points | Wins | Podiums | NEWS BOARD: |
|---|---|---|---|---|---|---|---|---|---|---|---|
|  | #N/A | Renault | 34 | 85 | 119 | 1 | Mateo Riccu | 138 | 2 | 5 | Mark Gemers scores his first GP-Sprint win |
|  | #N/A | Team Lotus | 72 | 80 | 152 | 2 | Mark Gemers | 94 | 1 | 3 | Toyota GR Racing is climbing to the top, aiming for a place in Formula X |
|  | #N/A | Velocity Koenigsegg | 71 | 62 | 133 | 3 | Darius Kucej | 92 | 1 | 3 | A new team - Nissan is doing remarkable, with Mark Gemers leading the championship after Round 5 |
| OUT | #N/A | RedBull Racing | 34 | 64 | 98 | 4 | Jodie Higgins | 85 | 0 | 3 | Raven Racing and Mateo Riccu recalim their lead in Round 9 |
|  | #N/A | Raven Racing | 22 | 138 | 160 | 5 | Andrea Ivanicova | 80 | 0 | 4 | Mateo Riccu is The GP-Sprint Season 3 World Champion! winning Raven Racing their first championship |
|  | #N/A | Toyota GR Racing | 92 | 62 | 154 | 6 | Samuel Dan | 72 | 2 | 3 | Waveform+ Racing is out of the championship for getting the second last place strike |
|  | #N/A | Nissan | 43 | 94 | 137 | 7 | Anton Yakushev | 71 | 1 | 3 | Toyota GR Racing has qualified to enter Formula X Championship if a place is available |
| strike 1 | #N/A | Team Cyan | 34 | 14 | 48 | 8 | Ramon Pooken | 64 | 0 | 3 |  |
|  | #N/A | Blaze Point | 30 | 19 | 49 | 9 | Matthew Stevens | 62 | 1 | 1 |  |
| strike 2 | #N/A | Waveform+ Racing | 19 | 16 | 35 | 10 | John Macak | 62 | 1 | 1 |  |
|  |  |  |  |  |  | 11 | Elliot Higgins | 43 | 1 | 1 |  |
| Rookies: |  | Replacement drivers: | backup drivers: |  |  | 12 | Andrew Merimen | 34 | 0 | 0 |  |
| Mia Kayes |  | BuzzinCrib | Darius Kucej | 3 |  | 13 | Theo Thomas | 34 | 0 | 0 |  |
|  |  | DonjoewonSong | Matthew Stevens | 3 |  | 14 | Chris Brownlee | 34 | 0 | 0 |  |
|  |  | Black Flaming | Mateo Riccu | 3 |  | 15 | Karim Ali | 30 | 0 | 0 |  |
|  |  | Futurevoice | Ramon Pooken | 3 |  | 16 | Charles Csuz | 22 | 0 | 0 |  |
|  |  |  | Jodie Higgins | 3 |  | 17 | Mia Kayes | 19 | 0 | 0 |  |
|  |  |  | Mark Gemers | 1 |  | 18 | Sukar Jaka | 19 | 0 | 0 |  |
|  |  |  | Chris Brownlee | 1 |  | 19 | Samuel Derrxe | 16 | 0 | 0 |  |
|  |  |  | Karim Ali | 3 |  | 20 | Ericc Villenueve | 14 | 0 | 0 |  |
|  |  |  | Sukar Jaka | 1 |  |  |  |  |  |  |  |
|  |  |  | Andrea Ivanicova | 1 |  |  |  |  |  |  |  |
|  |  |  | Theo Thomas | 2 |  |  |  |  |  |  |  |
|  |  |  | Andrew Merimen | 1 |  |  |  |  |  |  |  |


**Block 11 — sheet rows 278–299**

| B | C | D | Rush Mountain - Round 1 | Rush Mountain - Round 2 | Mexico GP - Round 1 | Mulege Int. Circuit | Martinhall Racetrack | Guanajuato Circuit | Horizon Ring | Aurora Bay | Mexico GP - Round 2 | Silverwood Ring | O | R | T |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Season 4 | Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Championship end result: |  |  |
| Raven Racing | #N/A | Mateo Riccu | 25 | 25 | 18 | - | - | - | - | - | - | 8 | 76 | Teams' junior drivers: |  |
|  | #N/A | Kimi Antonelli | - | - | 10 | 10 | - | 8 | 18 | 18 | 25 | 25 | 114 | Vanwall Racing | Taylor Stevio |
| Toyota GR Racing | #N/A | Darius Kucej | 4 | 18 | 25 | 16 | 2 | - | 12 | 12 | - | - | 89 | Formula Ferrari | Oliver Bearman |
|  | #N/A | Charles Csuz | 18 | 8 | 3 | 25 | 4 | 16 | 10 | 1 | 4 | 6 | 95 | Lotus Formula X | Hoki Hoshi |
| Team Lotus | #N/A | Andrea Ivanicova | 2 | 1 | 12 | 5 | 25 | 2 | 8 | - | 18 | 4 | 77 | McLaren FXRT | Sir John Geilver |
|  | #N/A | Hoki Hoshi | - | 5 | - | - | 18 | - | - | 16 | - | - | 39 | Aston Martin RedBull Racing | Liam Lawson |
| Nissan | 4 | Mark Gemers | 6 | 12 | 16 | - | 6 | 12 | 5 | 25 | 5 | 5 | 92 | Raven Racing | Kimi Antonelli |
|  | 6 | Ron Mesiac | - | - | 6 | 12 | - | 18 | 1 | 3 | 10 | 12 | 62 | Everest Motorsport | Oliver Kollar |
| Velocity Koenigsegg | #N/A | Anton Yakushev | 8 | 3 | 1 | 6 | 10 | - | 6 | 10 | 2 | - | 46 | CycloneFox Cadillac | Mia Kayes |
|  | 5 | Oliver Bearman | - | 4 | - | - | - | 25 | 25 | - | - | 10 | 64 | Alpine | Sukar Jaka |
| Renault | #N/A | Jodie Higgins | 16 | - | - | - | 12 | 10 | - | 8 | 6 | - | 52 | Stellaris GPRT | Peter Ridzon |
|  | #N/A | Sukar Jaka | - | - | - | 2 | 1 | - | - | - | 1 | 3 | 7 | Toyota GR Racing | Nick Andrew |
| Apollo GP | #N/A | Samuel Dan | - | 16 | 8 | 1 | - | - | 16 | - | 12 | 16 | 69 | Nissan |  |
|  | #N/A | Liam Lawson | 12 | 2 | - | 3 | 16 | 6 | 2 | - | 16 | 18 | 75 | Renault |  |
| Blaze Point | #N/A | Karim Ali | 10 | - | - | - | - | 3 | - | 6 | 8 | 1 | 28 | Apollo GP |  |
|  | #N/A | Mia Kayes | - | - | - | 4 | - | - | - | - | - | - | 4 | Blaze Point | Sha Ymo |
| Team Cyan | #N/A | Taylor Stevio | 1 | 10 | - | 8 | 8 | - | - | 2 | - | 2 | 31 | Team Cyan |  |
|  | #N/A | Peter Ridzon | - | - | 2 | - | 3 | 1 | - | - | - | - | 6 | Audi Sport | Ron Mesiac |
| Audi Sport | #N/A | Sir John Geilver | 5 | 6 | 5 | - | - | 5 | 4 | 5 | 3 | - | 33 |  |  |
|  | #N/A | Oliver Kollar | 3 | - | 4 | 18 | 5 | 4 | 3 | 4 | - | - | 41 |  |  |


**Block 12 — sheet rows 301–326**

| B | Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: | H | Leaderboard: | Points | Wins | Podiums | Super Licence Points: | NEWS BOARD: |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
|  | #N/A | Renault | 52 | 7 | 59 | 1 | Kimi Antonelli | 114 | 2 | 4 | 16 | New teams are joining Formula S - Audi Sport and Apollo GP |
|  | #N/A | Team Lotus | 77 | 39 | 116 | 2 | Charles Csuz | 95 | 1 | 3 | 12 | Top 3 rookies as of the first third of the season - Liam Lawson, Taylor Stevio, Kimi Antonelli |
|  | #N/A | Velocity Koenigsegg | 46 | 64 | 110 | 3 | Mark Gemers | 92 | 1 | 2 | 9 | Mateo Riccu dominates the first third of the season! |
|  | #N/A | Apollo GP | 69 | 75 | 144 | 4 | Darius Kucej | 89 | 1 | 3 | 8 | Oliver Kollar is the first rookie to take podium - at the Mulege International Circuit |
|  | #N/A | Raven Racing | 76 | 114 | 190 | 5 | Andrea Ivanicova | 77 | 1 | 2 | 6 | Oliver Bearman is the first rookie to win a Grand Prix - at the Guanajuato Circuit |
|  | #N/A | Toyota GR Racing | 89 | 95 | 184 | 6 | Mateo Riccu | 76 | 2 | 3 | 7 | 3 drivers (K. Antonelli, Darius Kucej, Charles Csuz) go into the final round with the exact amount of points (89) |
|  | #N/A | Nissan | 92 | 62 | 154 | 7 | Liam Lawson | 75 | - | 3 | 4 | Kimi Antonelli wins the Formula S World Championship and successfuly qualifies for Formula X |
| strike 2 | #N/A | Team Cyan | 31 | 6 | 37 | 8 | Samuel Dan | 69 | - | 3 | 4 | Velocity Koenigsegg leaves Formula S |
| strike 2 | #N/A | Blaze Point | 28 | 4 | 32 | 9 | Oliver Bearman | 64 | 2 | 2 | 4 | Nissan qualifies for racing in Formula X if places open up |
|  | #N/A | Audi Sport | 33 | 41 | 74 | 10 | Ron Mesiac | 62 | - | 1 | 1 | Team Cyan, and Blaze Point are out! |
|  |  |  |  |  |  | 11 | Jodie Higgins | 52 | - | 1 | 1 |  |
| Rookies: |  | Replacement drivers: | Replaced drivers: | Backup drivers: |  | 12 | Anton Yakushev | 46 | - | - | 0 |  |
| Kimi Antonelli |  | Merimen | Peter Ridzon | Jodie Higgins | 3 | 13 | Oliver Kollar | 41 | - | 1 | 1 |  |
| Hoki Hoshi |  | BuzzinCrib | HokiHoshi | Andrea Ivanicova |  | 14 | Hoki Hoshi | 39 | - | 2 | 2 |  |
| Ron Mesiac |  | Rexik | Oli Bearman | Anton Yakushev | 3 | 15 | Sir John Geilver | 33 | - | - | 0 |  |
| Oliver Bearman |  | Pooki | Liam Lawson | MAteo Riccu | 1 | 16 | Taylor Stevio | 31 | - | - | 0 |  |
| Liam Lawson |  | BlackPantha | Kimi Antonelli | Darius Kucej | 1 | 17 | Karim Ali | 28 | - | - | 0 |  |
| Taylor Stevio |  | Spawnpoint | Stevio | Mark Gemers | 1 | 18 | Sukar Jaka | 7 | - | - | 0 |  |
| Peter Ridzon |  | Ericship | Sir Johny | Liam Lawson | 3 | 19 | Peter Ridzon | 6 | - | - | 0 |  |
| Sir John Geilver |  | BlackFlaming | Oli Kollar | Sukar Jaka |  | 20 | Mia Kayes | 4 | - | - | 0 |  |
| Oliver Kollar |  | MythicalHiro | Mesiac | Mia Kayes | 1 |  |  |  |  |  |  |  |
|  |  | FutureVoice | rand. | Sir John Geilver | 3 |  |  |  |  |  |  |  |
|  |  | DonJoewonSong | rand. | Charles Csuz | 1 |  |  |  |  |  |  |  |
|  |  | Cement | rand. | Ron Mesiac | 3 |  |  |  |  |  |  |  |
|  |  | SamDotExe | rand. | Hoki Hoshi | 2 |  |  |  |  |  |  |  |


**Block 13 — sheet rows 328–349**

| B | C | D | Rush Mountain - Round 1 | Rush Mountain - Round 2 | Mexico GP | Mulege Int. Circuit | Martinhall Racetrack | Guanajuato Circuit | Mirai Racecouse - Round 1 | Aurora Bay | Mirai Racecouse - Round 2 | Silverwood Ring | O | R | T | U |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Season 5 | Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Championship end result: |  |  |  |
| Quadra | #N/A | Theo Thomas | - | 1 | 12 | 3 | 18 | 12 | 25 | - | 25 | 5 | 101 | Teams' junior drivers: |  | All juniors: |
|  | 7 | Oliver Kollar | - | - | - | 12 | - | 1 | 16 | 12 | - | - | 41 | Vanwall Racing | Taylor Stevio | Nick Andrew |
| Toyota GR Racing | #N/A | Elliot Higgins | - | 8 | - | 25 | - | 2 | 3 | 8 | 8 | 2 | 56 | Formula Ferrari | Oliver Bearman | Daniel Dann |
|  | #N/A | Mia Kayes | 6 | 5 | - | 4 | - | - | 2 | - | - | - | 17 | Lotus Formula X | Hoki Hoshi | Hoki Hoshi |
| Nissan Nismo | #N/A | Taylor Stevio | 18 | 12 | 3 | 16 | 4 | 18 | 18 | 25 | 2 | 16 | 132 | McLaren FXRT | Sir John Geilver | Kamui Kobayashi |
|  | #N/A | Nick Andrew | - | - | 16 | 5 | 8 | - | 8 | 10 | 3 | 12 | 62 | Aston Martin RedBull Racing | Liam Lawson | Liam Lawson |
| Apollo GP | 4 | Liam Lawson | 2 | 4 | 4 | - | 25 | 25 | - | - | - | 4 | 64 | Raven Racing | Pascal Wehrlein | Ron Mesiac |
|  | #N/A | Kamui Kobayashi | - | 6 | 25 | 18 | 3 | 5 | 1 | - | - | - | 58 | Everest Motorsport | Samuel W. Moon | Mia Kayes |
| Team Lotus | #N/A | Joe Leech | - | - | - | - | - | - | - | - | 1 | - | 1 | Alpine | Sukar Jaka | Oliver Bearman |
|  | #N/A | Hoki Hoshi | 12 | - | 8 | - | 6 | - | - | 6 | - | 3 | 35 | Mercedes-Benz | Peter Ridzon | Oliver Kollar |
| Monster AMG Racing | #N/A | Samuel William Moon | 25 | - | 5 | 8 | 16 | 10 | - | 4 | 16 | 1 | 85 | Toyota |  | Pascal Wehrlein |
|  | #N/A | Sukar Jaka | - | 25 | - | - | 2 | - | 5 | - | 6 | - | 38 |  |  | Peter Ridzon |
| Audi Sport | #N/A | Pascal Wehrlein | 3 | 18 | 6 | - | 10 | - | 12 | 16 | 5 | 18 | 88 | Quadra |  | Sha Ymo |
|  | #N/A | Ron Mesiac | - | - | 18 | 2 | 1 | - | - | - | 12 | 10 | 43 | Monster AMG Racing |  | Sir John Geilver |
| Koenigsegg Ghost FS | #N/A | Oliver Bearman | - | 3 | 2 | - | 5 | 16 | 4 | 18 | - | 25 | 73 | Nissan Nismo | Nick Andrew | Samuel W. Moon |
|  | #N/A | Yuwan Thayakaran | 10 | 16 | 1 | 1 | - | 3 | 6 | 2 | 10 | 8 | 57 | Apollo GP | Kamui Kobayashi | Sukar jaka |
| Yontenrei | #N/A | Sha Ymo | 5 | 10 | - | 6 | - | - | 10 | 5 | 4 | - | 40 | YonTenRei | Sha Ymo | Felix xQc |
|  | #N/A | Peter Ridzon | 8 | - | - | - | 12 | 4 | - | - | - | - | 24 | Koenigsegg Ghost FX | Yuwan Thay. | Yuwan Thay. |
| McLaren | #N/A | John Macak | 16 | - | - | - | - | 6 | - | 1 | - | 6 | 29 | Audi Sport | Ron Mesiac |  |
|  | #N/A | Sir John Geilver | 1 | - | 10 | 10 | - | 8 | - | 3 | 18 | - | 50 |  |  |  |


**Block 14 — sheet rows 351–385**

| B | Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: | H | Leaderboard: | Points | Wins | Podiums | Super Licence Points: | NEWS BOARD: |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
|  | #N/A | Quadra | 101 | 41 | 142 | 1 | Taylor Stevio | 132 | 1 | 6 | 17 | Season 5 of Formula S will not have fixed date start |
|  | #N/A | Toyota GR Racing | 56 | 17 | 73 | 2 | Theo Thomas | 101 | 2 | 3 | 13 | New teams entered Formula S: Quadra, Monster AMG Racing, Koenigseg Ghost FX, Yontenrei and McLaren |
|  | #N/A | Nissan Nismo | 132 | 62 | 194 | 3 | Pascal Wehrlein | 88 | - | 3 | 9 | After two rounds, Monster AMG Racing leads the championship having 2 wins back to back |
|  | #N/A | Apollo GP | 64 | 58 | 122 | 4 | Samuel William Moon | 85 | 1 | 3 | 8 | It is a first win and a double podium for team Quadra, scored in the 7th round at Mirai Racecource |
| Strike 1 | #N/A | Team Lotus | 1 | 35 | 36 | 5 | Oliver Bearman | 73 | 1 | 3 | 7 | Nissan claims the first victory by Stevio, who extends his championship lead past 110 points |
|  | #N/A | Monster AMG Racing | 85 | 38 | 123 | 6 | Liam Lawson | 64 | 2 | 2 | 6 | Taylor Stevio wins the Season 5 Formula S World Championship with the most overpowered car; Nissan Nismo being the winning constructor, but his WDC is noted as highly controversial |
|  | #N/A | Audi Sport | 88 | 43 | 131 | 7 | Nick Andrew | 62 | - | 1 | 2 | Ron Mesiac and Mia Kayes leave the Formula S championship |
|  | #N/A | Koenigsegg Ghost FS | 73 | 57 | 130 | 8 | Kamui Kobayashi | 58 | 1 | 2 | 4 |  |
| Strike 1 | #N/A | Yontenrei | 40 | 24 | 64 | 9 | Yuwan Thayakaran | 57 | - | 1 | 1 |  |
|  | #N/A | McLaren | 29 | 50 | 79 | 10 | Elliot Higgins | 56 | 1 | 1 | 2 |  |
|  |  |  |  |  |  | 11 | Sir John Geilver | 50 | - | 1 | 1 |  |
| Rookies: |  | Replacement drivers: | Replaced drivers: | Backup drivers: |  | 12 | Ron Mesiac | 43 | - | 1 | 1 |  |
| Nick Andrew |  | Matus800 | Taylor Stevio | Pascal Wehrlein | 3 | 13 | Oliver Kollar | 41 | - | 1 | 1 |  |
| Kamui Kobayashi |  | MistyForest | Liam Lawson | Liam Lawson | 2 | 14 | Sha Ymo | 40 | - | - | 0 |  |
| Samuel Moon |  | Gejmr | Sir Johny Geilver | Taylor Stevio | 4 | 15 | Sukar Jaka | 38 | 1 | 1 | 2 |  |
| Pascal Wehrlein |  | LuminaryBerry | Oliver Bearman | Hoki Hoshi | 1 | 16 | Hoki Hoshi | 35 | - | - | 0 |  |
| Yuwan Thayakaran |  | Axar | xxxx | Samuel William Moon | 2 | 17 | John Macak | 29 | - | 1 | 1 |  |
| Sha Ymo |  | Adaqxdd | Hoki Hoshi |  |  | 18 | Peter Ridzon | 24 | - | - | 0 |  |
|  |  | Rexik | Ron Mesiac |  |  | 19 | Mia Kayes | 17 | - | - | 0 |  |
|  |  | Cement | --- |  |  | 20 | Joe Leech | 1 | - | - | 0 |  |
|  |  | BlackPanthaa | --- |  |  |  |  |  |  |  |  |  |
|  |  | MrFort | Kamui Kobayashi |  |  |  |  |  |  |  |  |  |
|  |  | Merimen | Pascal Wehrlein |  |  |  |  |  |  |  |  |  |
|  |  | PlayingSouls | Nick Andrew |  |  |  |  |  |  |  |  |  |
|  |  | DonJoewonSong | --- |  |  |  |  |  |  |  |  |  |
|  |  | BuzzinCrib | Peter Ridzon |  |  |  |  |  |  |  |  |  |
|  |  | Pooki | Mia |  |  |  |  |  |  |  |  |  |
|  |  | SamDotExe | Oliver Kollar | --- = present on the grid |  |  |  |  |  |  |  |  |
|  |  | MythicalHiro | --- | xxxx = not present - find replacement |  |  |  |  |  |  |  |  |
|  |  | Ericship | Sha Ymo |  |  |  |  |  |  |  |  |  |
|  |  | Spawnpoint | Yuwan Thayakaran |  |  |  |  |  |  |  |  |  |
|  |  | Taiger4488 | xxxx |  |  |  |  |  |  |  |  |  |
|  |  | Sukar Jaka | Sukar Jaka |  |  |  |  |  |  |  |  |  |
|  |  | StorableGoat | Samuel William Moon |  |  |  |  |  |  |  |  |  |


**Block 15 — sheet rows 388–447**

| B | C | D | Rush Mountain - Round 1 | Rush Mountain - Round 2 | Mexico GP | Mulege Int. Circuit | Martinhall Racetrack | Guanajuato Circuit | Mirai Racecouse - Round 1 | Aurora Bay | Mirai Racecouse - Round 2 | Silverwood Ring | O | R | T | U |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Season 6 | Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Championship end result: |  |  |  |
| Nissan Nismo | #N/A | Nick andrew | - | 6 | - | DNF | - | 6 | 1 | 2 | - | 6 | 21 | Teams' junior drivers: |  | All juniors: |
|  | #N/A | Oli Bearman | 25 | 25 | 8 | DNF | 25 | 8 | - | 10 | 2 | 1 | 104 | Vanwall Racing |  | AR12 |
| Quadra | #N/A | Pascal Wehrlein | 18 | - | 12 | - | - | 1 | 25 | 18 | 16 | 10 | 100 | Formula Ferrari | Oli Bearman | Daniel Dann |
|  | #N/A | Max Goodspeed | 5 | 2 | 10 | DNF | 10 | - | 6 | 1 | 12 | - | 46 | Lotus Formula X | Hoki Hoshi | Hoki Hoshi |
| Audi Sport | #N/A | Lacy Sixth | 12 | 3 | 25 | DNF | - | 25 | 16 | 12 | 25 | - | 118 | McLaren FXRT | Sir John Geilver | Jaan Marden. |
|  | #N/A | Oliver Kollar | - | - | 2 | - | - | 12 | - | 3 | - | - | 17 | Aston Martin RedBull Racing | Liam Lawson | Kamui Kobayashi |
| Koenigsegg Ghost FS | #N/A | Yuwan Thayakaran | 4 | - | 16 | DNF | 2 | 10 | 10 | - | - | 18 | 60 | Raven Racing |  | Lacy Sixth |
|  | #N/A | Samuel William Moon | 1 | 4 | - | 25 | - | - | 8 | - | - | - | 38 | Everest Motorsport | Samuel W. Moon | Lia Block |
| Apollo GP | #N/A | Kamui Kobayashi | 16 | - | 18 | - | 18 | - | - | 6 | - | 5 | 63 | Alpine | Sukar Jaka | Liam Lawson |
|  | #N/A | Liam Lawson | - | 18 | 4 | - | 6 | 3 | 4 | 25 | 6 | - | 66 | Mercedes-Benz | Peter Ridzon | Max Goodspeed |
| McLaren | #N/A | Sir John Geilver | - | - | 1 | - | 4 | - | - | - | 3 | 3 | 11 | Toyota |  | Oliver Bearman |
|  | #N/A | Daniel Dann | - | - | - | DNF | 16 | 4 | 5 | 8 | - | 25 | 58 |  |  | Oliver Kollar |
| Yontenrei | #N/A | Sha Ymo | 8 | - | - | DNF | 1 | - | - | - | - | 8 | 17 |  |  | Pascal Wehrlein |
|  | #N/A | Felix xQc | - | 1 | - | DNF | 3 | - | - | - | 10 | 4 | 18 | Hoonigan | Lia Block | Peter Ridzon |
| Team Lotus | #N/A | Hoki Hoshi | - | 16 | 6 | - | 12 | - | 3 | 4 | 1 | 2 | 44 | Quadra | Pascal Wehrlein | Sha Ymo |
|  | #N/A | Valentino Rossi | 6 | 5 | 5 | DNF | - | 18 | 12 | 16 | 8 | 12 | 82 | Team 6Sense |  | Sir John Geilver |
| Team 6Sense | #N/A | Jaan Mardenborough | 3 | 12 | - | DNF | - | 16 | 18 | - | 5 | 16 | 70 | Nissan Nismo |  | Samuel W. Moon |
|  | #N/A | Sukar Jaka | 2 | 10 | - | - | 8 | 2 | - | - | - | - | 22 | Apollo GP | Kamui Kobayashi | Sukar jaka |
| Hoonigan | #N/A | Lia Block | - | - | - | DNF | 5 | - | 2 | - | 18 | - | 25 | YonTenRei | Sha Ymo | Valentino Rossi |
|  | #N/A | Peter Ridzon | 10 | 8 | 3 | - | - | 5 | - | 5 | 4 | - | 35 | Koenigsegg Ghost FX | Yuwan Thay. | Felix xQc |
|  |  |  |  |  |  |  |  |  |  |  |  |  |  | Audi Sport | Lacy Sixth | Yuwan Thay. |
| Engine manufacturer: | Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: |  | Leaderboard: | Points | Wins | Podiums | Super Licence Points: |  | NEWS BOARD: |  |  |  |
| Nissan | #N/A | Nissan Nismo | 21 | 104 | 125 | 1 | Lacy Sixth | 118 | 3 | 4 | 17 |  | Oliver Bearman wins the first two races back-to-back, scoring 4 Super Licence Points, and getting himself access to Formula X already |  |  |  |
| Nissan | #N/A | Quadra | 100 | 46 | 146 | 2 | Oliver Bearman | 104 | 3 | 3 | 14 |  | In Round 4 at the Mulegé International Circuit, only 1 driver finished the race - Samuel William Moon |  |  |  |
| Maserati | #N/A | Audi Sport | 118 | 17 | 135 | 3 | Pascal Wehrlein | 100 | 1 | 4 | 11 |  | Lacy Sixth wins the Season 6 Formula S World Drivers' Championship |  |  |  |
| BMW | #N/A | Koenigsegg Ghost FS | 60 | 38 | 98 | 4 | Valentino Rossi | 82 | - | 2 | 6 |  | Oliver Bearman, Pascal Wehrlein, and Liam Lawson all score enough Super Licence points to qualify for Formula X |  |  |  |
| BMW | #N/A | Apollo GP | 63 | 66 | 129 | 5 | Jaan Mardenborough | 70 | - | 3 | 6 |  |  |  |  |  |
| Maserati | #N/A | McLaren | 11 | 58 | 69 | 6 | Liam Lawson | 66 | 1 | 2 | 5 |  |  |  |  |  |
| Nissan | #N/A | Yontenrei | 17 | 18 | 35 | 7 | Kamui Kobayashi | 63 | - | 3 | 4 |  |  |  |  |  |
| Maserati | #N/A | Team Lotus | 44 | 82 | 126 | 8 | Yuwan Thayakaran | 60 | - | 2 | 3 |  |  |  |  |  |
| BMW | #N/A | Team 6Sense | 70 | 22 | 92 | 9 | Daniel Dann | 58 | 1 | 2 | 3 |  |  |  |  |  |
| BMW | #N/A | Hoonigan | 25 | 35 | 60 | 10 | Max Goodspeed | 46 | - | - | 0 |  |  |  |  |  |
|  |  |  |  |  |  | 11 | Hoki Hoshi | 44 | - | 1 | 1 |  |  |  |  |  |
| Rookies: |  | Replacement drivers: | Replaced drivers: | Backup drivers: |  | 12 | Samuel William Moon | 38 | 1 | 1 | 2 |  |  |  |  |  |
| Max Goodspeed |  | Matus800 | Lacy Sixth | Pascal Wehrlein | 3 | 13 | Peter Ridzon | 35 | - | - | 0 |  |  |  |  |  |
| Lacy Sixth |  | MistyForest | Liam Lawson | Jaan Mardenborough | 2 | 14 | Lia Block | 25 | - | 1 | 1 |  |  |  |  |  |
| Daniel Dann |  | Gejmr | Sir Johny | Liam Lawson | 1 | 15 | Sukar Jaka | 22 | - | - | 0 |  |  |  |  |  |
| Felix xQc |  | LuminaryBerry | Oliver Bearman | Oliver Bearman | 2 | 16 | Nick Andrew | 21 | - | - | 0 |  |  |  |  |  |
| Valentino Rossi |  | Adaqxdd | HokiHoshi | Valentino Rossi | 2 | 17 | Felix xQc | 18 | - | - | 0 |  |  |  |  |  |
| Jaan Mardenborough |  | Rexik | Jaan Mardenborough | Sir Johny | 2 | 18 | Oliver Kollar | 17 | - | - | 0 |  |  |  |  |  |
| Lia Block |  | Cement | Valentino Rossi | Hoki Hoshi | 1 | 19 | Sha Ymo | 17 | - | - | 0 |  |  |  |  |  |
|  |  | BlackPanthaa | Daniel Dann | Max Goodspeed | 3 | 20 | Sir John Geilver | 11 | - | - | 0 |  |  |  |  |  |
|  |  | MrFort | Kamui Kobayashi | Storable Goat | 2 |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Merimen | Pascal Wehrlein | Lacy Sixth | 3 |  |  |  |  |  |  |  |  |  |  |  |
|  |  | PlayingSouls | AR12 | Sukar Jaka | 1 |  | Allocated engine maker: | Engine model: | Manufacturer Wins: | Manufacturer Podiums: | Manufacturer points: | Manufacturer's requirements: |  |  |  |  |
|  |  | BuzzinCrib | Peter Ridzon |  |  | 3 | Nissan | Radion | 4 | 7 | 306 | Japanese team / Finish in Top5 previous season |  |  |  |  |
|  |  | Pooki | Lia Block |  |  | 2 | BMW | MS610 | 2 | 12 | 319 | Finish in Top6 in past 2 seasons / At least 1 Driver from team scored 2+ SLPs in previous season |  |  |  |  |
|  |  | SamDotExe | Oliver Kollar |  |  | 1 | Maserati | SilverShot 06 | 4 | 9 | 330 | Team present in Formula X / Rookie Driver |  |  |  |  |
|  |  | MythicalHiro | Max Goodspeed |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Ericship | Sha Ymo |  |  | True | *Formula S Engine Manufacturers need to be P15+ in Racing Central Leaderboard |  |  |  |  |  |  |  |  |  |
|  |  | Spawnpoint | Yuwan Thayakaran | xxxx = not present - find replacement |  | True | *Formula S Engine Manufacturers are rewarded: P1 = 7mil.€, P2 = 4mil.€, P3 = 2mil.€ |  |  |  |  |  |  |  |  |  |
|  |  | Sukar Jaka | Sukar Jaka |  |  | True | *Formula S Engine Manufacturers are rewarded 50% Extra League points |  |  |  |  |  |  |  |  |  |
|  |  | StorableGoat | Samuel Moon |  |  | True | *Formula S Engine Manufacturers cannot be present in Formula X Championship and Formula S Championship at the same time |  |  |  |  |  |  |  |  |  |
|  |  | BlackFlaming | xQc |  |  | True | *Formula S Engine Manufacturer can choose 4th team if they (as manufacturer) pay 3mil. € |  |  |  |  |  |  |  |  |  |
|  |  | Axar | xxxx |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | DonJoewonSong | xxxx |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Taiger4488 | xxxx |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Stevio | xxxx |  |  |  |  |  |  |  |  |  |  |  |  |  |


**Block 16 — sheet rows 449–508**

| B | C | D | Rush Mountain - Round 1 | Mexico GP | Neo-Airen City - Round 1 | Martinhall Racetrack | Phoenixville Autodronme | Guanajuato Circuit | Neo-Airen City - Round 2 | Mirai Racecourse | Rush Mountain - Round 2 | Lotus Ring | O | R | T | U |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Season 7 | Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Championship end result: | Teams' junior drivers: |  | All juniors: |
| Quadra | #N/A | Pascal Wehrlein | 5 | 4 | 18 | - | - | - | 18 | 18 | 16 | 25 | 104 | Vanwall Racing |  | Anthon Kubica |
|  | #N/A | Max Goodspeed | - | 2 | 6 | 3 | - | - | 8 | - | 6 | 1 | 26 | Formula Ferrari | Oli Bearman | Nick Andrew |
| Audi Sport | #N/A | Mark Rosberg | 2 | 6 | 4 | 18 | 18 | - | 25 | 1 | 18 | 3 | 95 | Lotus Formula X | Hoki Hoshi | Daniel Dann |
|  | #N/A | Sukar Jaka | - | - | - | - | 5 | 2 | 6 | - | - | 8 | 21 | McLaren FXRT | Daniel Dann | Hoki Hoshi |
| Apollo GP | #N/A | Kamui Kobayashi | - | - | 12 | 8 | - | 10 | 16 | 16 | 8 | - | 70 | Aston Martin RedBull Racing | Liam Lawson | Jaan Marden. |
|  | 2 | Liam Lawson | 4 | - | - | 6 | 4 | 16 | - | 5 | - | - | 35 | Raven Racing |  | Kamui Kobayashi |
| Team Lotus | #N/A | Hoki Hoshi | 8 | 10 | - | 1 | 1 | - | - | 10 | 2 | - | 32 | Everest Motorsport | Samuel W. Moon | Lia Block |
|  | #N/A | Oliver Kollar | - | 12 | - | - | - | - | - | 8 | 6 | - | 26 | Alpine | Anthon Kubica | Liam Lawson |
| Nissan Nismo | #N/A | Oliver Bearman | - | 16 | - | 16 | 2 | - | 2 | - | - | 16 | 52 | Mercedes-Benz Autosport | Sukar Jaka | Logan Sargeant |
|  | #N/A | Peter Ridzon | - | 5 | - | - | - | 3 | 4 | - | 5 | - | 17 |  |  | Mark Rosberg |
| Koenigsegg Ghost FS | #N/A | Yuwan Thayakaran | 1 | - | 3 | - | - | - | - | 6 | - | 5 | 15 |  |  | Max Goodspeed |
|  | #N/A | Samuel William Moon | 3 | 8 | 10 | 5 | 3 | 12 | - | - | - | - | 41 |  |  | Oliver Bearman |
| Team 6Sense | #N/A | Jaan Mardenborough | 25 | - | 8 | 4 | 10 | - | 3 | - | 3 | 6 | 59 | Teams' Primary Driver: |  | Oliver Kollar |
|  | #N/A | Logan Sargeant | 12 | 3 | 25 | - | 25 | 4 | - | 4 | - | - | 73 | Quadra | Pascal Wehrlein | Pascal Wehrlein |
| McLaren FSRT | #N/A | Daniel Dann | - | 18 | 16 | 10 | - | 8 | - | 12 | 12 | 12 | 88 | Team 6Sense | Jaan Mardenb. | Peter Ridzon |
|  | #N/A | Sir John Geilver | 10 | - | 5 | - | 12 | 5 | 1 | - | DSQ | 4 | 37 | Nissan Nismo | Oli Bearman | Sir John Geilver |
| Hoonigan | #N/A | Lia Block | 6 | - | - | 2 | 8 | 1 | 12 | - | - | 2 | 31 | Apollo GP | Kamui Kobayashi | Samuel W. Moon |
|  | #N/A | Nick Andrew | - | 1 | 1 | - | 6 | 6 | 10 | 3 | 4 | 10 | 41 | Yamaha Racing | Valentino Rossi | Sukar jaka |
| Yamaha Racing | #N/A | Valentino Rossi | 18 | 25 | 2 | 25 | - | 18 | - | 25 | - | 18 | 131 | Koenigsegg Ghost FX | Yuwan Thay. | Valentino Rossi |
|  | #N/A | Anthon Kubica | 16 | - | - | 12 | 16 | 25 | 5 | 2 | 25 | - | 101 | Audi Sport | Mark Rosberg | Yuwan Thay. |
|  |  |  |  |  |  |  |  |  |  |  |  |  |  | Hoonigan | Lia Block | New prospects: |
| Engine manufacturer: | Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: |  | Leaderboard: | Points | Wins | Podiums | Super Licence Points: |  |  | McLaren FXRT | Daniel Dann | Dam Walker Jr. |
| Yamaha | #N/A | Quadra | 104 | 26 | 130 | 1 | Valentino Rossi | 131 | 3 | 6 | 19 |  |  | Lotus Formula X | Hoki Hoshi | Scott Mansell |
| Yamaha | #N/A | Audi Sport | 95 | 21 | 116 | 2 | Pascal Wehrlein | 104 | 1 | 5 | 14 |  | NEWS BOARD: |  |  |  |
| BMW | #N/A | Apollo GP | 70 | 35 | 105 | 3 | Anthon Kubica | 101 | 2 | 4 | 12 |  | New Engine Manufacturer joins Formula S - Yamaha |  |  |  |
| Nissan | #N/A | Team Lotus | 32 | 26 | 58 | 4 | Mark Rosberg | 95 | 1 | 4 | 9 |  | We've got a few new rookies: Mark Rosberg, Logan Sargeant, Anthon Kubica |  |  |  |
| Nissan | #N/A | Nissan Nismo | 52 | 17 | 69 | 5 | Daniel Dann | 88 | - | 2 | 5 |  | Jaan Mardenborough wins the season opener! |  |  |  |
| BMW | #N/A | Koenigsegg Ghost FS | 15 | 41 | 56 | 6 | Logan Sargeant | 73 | 2 | 2 | 6 |  | Valentino Rossi leads rookie Anthon Kubica to a wonderful double podium finish for the rookie team and manufacturer! |  |  |  |
| BMW | #N/A | Team 6Sense | 59 | 73 | 132 | 7 | Kamui Kobayashi | 70 | - | 2 | 3 |  | This season's rookie Logan Sargeant wins the 3rd Round of Formula S World Championship, as the first rookie this season |  |  |  |
| BMW | #N/A | McLaren FSRT | 88 | 37 | 125 | 8 | Jaan Mardenborough | 59 | 1 | 1 | 3 |  | It's a 3 way battle into the last Round between leading Valentino Rossi (113), Anthony Kubica (101), and Mark Rosberg (92) |  |  |  |
| Nissan | #N/A | Hoonigan | 31 | 41 | 72 | 9 | Oliver Bearman | 52 | - | 3 | 3 |  | Valentino Rossi Wins the Season 7 of Formula S World Drivers' Championship with his team Yamaha Racing claiming the Constructers' title |  |  |  |
| Yamaha | #N/A | Yamaha Racing | 131 | 101 | 232 | 10 | Samuel William Moon | 41 | - | - | 0 |  | Yamaha Racing leaves Formula S to compete in Formula X |  |  |  |
|  |  |  |  |  |  | 11 | Nick Andrew | 41 | - | - | 0 |  |  |  |  |  |
| Rookies: |  | Replacement drivers: | Replaced drivers: | Backup drivers: |  | 12 | Sir John Geilver | 37 | - | - | 0 |  |  |  |  |  |
| Mark Rosberg |  | Matus800 | Mark Rosberg | Anthony Kubica | 2 | 13 | Liam Lawson | 35 | - | 1 | 1 |  |  |  |  |  |
| Logan Sargeant |  | MistyForest | Liam Lawson | Liam Lawson | 2 | 14 | Hoki Hoshi | 32 | - | - | 0 |  |  |  |  |  |
| Anthon Kubica |  | Gejmr | Sir Johny | Oliver Bearman | 2 | 15 | Lia Block | 31 | - | - | 0 |  |  |  |  |  |
|  |  | LuminaryBerry | Oliver Bearman | Logan Sargeant | 1 | 16 | Max Goodspeed | 26 | - | - | 0 |  |  |  |  |  |
|  |  | Adaqxdd | HokiHoshi | Pascal Wehrlein | 1 | 17 | Oliver Kollar | 26 | - | - | 0 |  |  |  |  |  |
|  |  | Rexik | Jaan Mardenborough | Daniel Dann | 2 | 18 | Sukar Jaka | 21 | - | - | 0 |  |  |  |  |  |
|  |  | Cement | Valentino Rossi | Valentino Rossi | 3 | 19 | Peter Ridzon | 17 | - | - | 0 |  |  |  |  |  |
|  |  | BlackPanthaa | Daniel Dann | Mark Rosberg | 3 | 20 | Yuwan Thayakaran | 15 | - | - | 0 |  |  |  |  |  |
|  |  | MrFort | Kamui Kobayashi | Max Goodspeed | 3 |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Merimen | Pascal Wehrlein | Jaan Mardenborough | 2 |  |  |  |  |  |  |  |  |  |  |  |
|  |  | PlayingSouls | AR12 |  |  |  | Allocated engine maker: | Engine model: | Manufacturer Wins: | Manufacturer Podiums: | Manufacturer points: | Manufacturer's requirements: |  |  |  |  |
|  |  | BuzzinCrib | Peter Ridzon |  |  | 3 | Nissan | Radion 2 | 0 | 3 | 199 | Japanese team / Have at least 1 driver that scored at least 1 SLP point |  |  |  |  |
|  |  | Pooki | Lia Block |  |  | 2 | BMW | MS620 | 3 | 8 | 418 | Team placed top 6 in past 2 seasons / Have at least 1 driver that scored 2+ SLPs in the previous season |  |  |  |  |
|  |  | SamDotExe | Oliver Kollar |  |  | 1 | Yamaha | Songbird-S7100 | 7 | 19 | 478 | Japanese team / Rookie team / Rookie driver |  |  |  |  |
|  |  | MythicalHiro | Max Goodspeed |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Ericship | Anthon Kubica |  |  | True | *Formula S Engine Manufacturers need to be P15+ in Racing Central Leaderboard |  |  |  |  |  |  |  |  |  |
|  |  | Spawnpoint | Yuwan Thayakaran | xxxx = not present - find replacement |  | True | *Formula S Engine Manufacturers cannot be present in Formula X Championship and Formula S Championship at the same time |  |  |  |  |  |  |  |  |  |
|  |  | Sukar Jaka | Sukar Jaka |  |  | True | *New Formula S Engine Manufacturers pay 5mil. € as entry fee |  |  |  |  |  |  |  |  |  |
|  |  | StorableGoat | Samuel Moon |  |  | True | *Formula S Engine Manufacturer can choose 4th team if they (as manufacturer) pay 3mil. €, or place highest in previous season's manufacturer standings |  |  |  |  |  |  |  |  |  |
|  |  | BlackFlaming | Logan Sargeant |  |  | True | *Teams present in FX and FS need to pay 10mil.€ fee for their spot |  |  |  |  |  |  |  |  |  |
|  |  | Axar | xxxx |  |  | True | *Formula S Engine Manufacturers are rewarded: P1 = 7mil.€, P2 = 4mil.€, P3 = 2mil.€ |  |  |  |  |  |  |  |  |  |
|  |  | DonJoewonSong | xxxx |  |  | True | *Formula S Engine Manufacturers are rewarded 50% Extra League points |  |  |  |  |  |  |  |  |  |
|  |  | Taiger4488 | xxxx |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Stevio | xxxx |  |  |  |  |  |  |  |  |  |  |  |  | ------ |


**Block 17 — sheet rows 510–661**

| B | C | D | Rush Mountain - Round 1 | Mexico GP | Neo-Airen City - Round 1 | Martinhall Racetrack | Phoenixville Autodronme | Guanajuato Circuit | Neo-Airen City - Round 2 | Mirai Racecourse | Rush Mountain - Round 2 | Silverwood Ring | O | P | Q | R | T | U | V | W | X | Z | AA |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Season 8 | Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Championship end result: |  |  | Teams' junior drivers: |  | All juniors: | Teams' Primary Driver: |  |  |  |  |
| Team 6Sense | #N/A | Mark Rosberg | 6 | 8 | 3 | 5 | 18 | 18 | 4 | 8 | 18 | 10 | 98 |  |  | Jaguar | Pascal Wehrlein | Anthon Kubica | Quadra |  | Pascal Wehrlein |  |  |
|  | #N/A | Logan Sargeant | 8 | 2 | 2 | 6 | - | 2 | 15 | - | 8 | 6 | 49 |  |  |  | Nick Andrew | Bruno Senna | Team 6Sense |  | Mark Rosberg |  |  |
| Quadra | #N/A | Pascal Wehrlein | 18 | 12 | 25 | 25 | 5 | 3 | - | 25 | 2 | 25 | 140 |  |  | Formula Ferrari | Mate Raikönnen | Damian Walker Jr. | Nissan Nismo |  | Jaan Mardenb. |  |  |
|  | #N/A | Max Goodspeed | - | 15 | 12 | - | 4 | - | - | 18 | 10 | - | 59 |  |  |  |  | Daniel Dann | Apollo GP |  | Kamui Kobayashi |  |  |
| Audi Sport | #N/A | Samuel William Moon | - | - | 10 | 18 | - | - | 10 | - | - | - | 38 |  |  | Lotus Formula X | Damian Walker Jr. | Jaan Marden. | Alpha Romeo |  | Mate Raikönnen |  |  |
|  | #N/A | Daniel Dann | - | - | 8 | 8 | - | 1 | 8 | 12 | 6 | 18 | 61 |  |  |  | Jaan Mardenb. | Carlos Alonso | Koenigsegg Ghost FS |  | Yuwan Thay. |  |  |
| Apollo GP | #N/A | Kamui Kobayashi | 3 | 6 | - | 15 | 12 | - | - | 10 | - | - | 46 |  |  | McLaren FXRT | Daniel Dann | Kamui Kobayashi | Audi Sport |  | Samuel Moon |  |  |
|  | #N/A | Anton Kubica | 12 | 4 | 15 | 2 | 8 | 12 | - | 15 | 12 | 8 | 88 |  |  |  | Bruno Senna | Lia Block | Hoonigan |  | Lia Block |  |  |
| Hoonigan | #N/A | Lia Block | 15 | - | 6 | - | - | - | - | - | 1 | - | 22 |  |  | Aston Martin RedBull Racing | Max Goodspeed | Logan Sargeant | Onyx Racing |  | Bruno Senna |  |  |
|  | #N/A | Nick Andrew | 10 | - | - | - | - | - | - | - | - | 2 | 12 |  |  |  |  | Mahaveer Ragh. | Williams Racing |  | Peter Ridzon |  |  |
| Nissan Nismo | #N/A | Jaan Mardenborough | - | 10 | - | - | 15 | - | 5 | - | - | 3 | 33 |  |  | NEOM Audi Sport | Samuel Moon | Mark Rosberg |  |  |  |  |  |
|  | #N/A | Mick Schumacher | - | 1 | - | 10 | 6 | 10 | 25 | 6 | 15 | 12 | 85 |  |  |  | Yuwan Thayakaran | Mate Raikönnen |  |  |  |  |  |
| Koenigsegg Ghost FS | #N/A | Damian Walker Jr. | - | 18 | - | - | 2 | 6 | DNF | - | - | 5 | 31 |  |  | Everest Motorsport | Mark Rosberg | Max Goodspeed |  |  |  |  |  |
|  | #N/A | Yuwan Thayakaran | 5 | 25 | 4 | 3 | 3 | - | 18 | 2 | 25 | - | 85 |  |  |  | Lia Block | Mick Schumacher |  |  |  |  |  |
| Alpha Romeo | #N/A | Mate Raikönnen | 25 | - | - | 4 | 1 | 5 | 6 | 3 | 3 | - | 47 |  |  | Alpine | Anthon Kubica | Nick Andrew |  |  |  |  |  |
|  | #N/A | Scott Mansell | 2 | 3 | - | 12 | 10 | 15 | DNF | DNF | - | 1 | 43 |  |  |  | Mahaveer Raghun. | Pascal Wehrlein |  |  |  |  |  |
| Onyx Competition | #N/A | Bruno Senna | - | 5 | 18 | - | 25 | 4 | - | 5 | 4 | 4 | 65 |  |  | Mercedes-Benz Autosport | Mick Schumacher | Peter Ridzon |  |  |  |  |  |
|  | #N/A | Carlos Alonso | - | - | 5 | - | - | 25 | - | 4 | - | 15 | 49 |  |  |  | Logan Sargeant | Samuel Moon |  |  |  |  |  |
| Williams | #N/A | Peter Ridzon | 4 | - | - | 1 | - | 8 | 12 | - | 5 | - | 30 |  |  | Yamaha Racing | Carlos Alonso | Scott Mansell |  |  |  |  |  |
|  | #N/A | Mahaveer Raghunathan | - | - | 1 | - | - | - | DNF | - | - | - | 1 |  |  |  | Peter Ridzon | Yuwan Thay. |  |  |  |  |  |
|  |  |  |  |  |  |  | lost media |  |  |  |  |  |  |  |  | Mugen Lexus 無限 | Scott Mansell | New prospects: |  |  |  |  |  |
| Engine manufacturer: | Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: |  | Leaderboard: | Points | Wins | Podiums | Super Licence Points: |  |  |  |  |  | Kamui Kobayashi | Ugo Ugochukwu |  |  |  |  |  |
| BMW | #N/A | Team 6Sense | 98 | 49 | 147 | 1 | Pascal Wehrlein | 140 | 4 | 5 | 19 |  |  |  |  |  |  | Enzo Atanari |  |  |  |  |  |
| Yamaha | #N/A | Quadra | 140 | 59 | 199 | 2 | Mark Rosberg | 98 | - | 3 | 11 |  | NEWS BOARD: |  |  |  |  | Michael Andretti |  |  |  |  |  |
| Yamaha | #N/A | Audi Sport | 38 | 61 | 99 | 3 | Anthon Kubica | 88 | - | 2 | 8 |  | New teams join FS Championship - Alpha Romeo, Onyx Competition, Williams Racing |  |  |  |  |  |  |  |  |  |  |
| Yamaha | #N/A | Apollo GP | 46 | 88 | 134 | 4 | Yuwan Thayakaran | 85 | 2 | 3 | 9 |  | New rookies joining this season - Scott Mansell, Mate Raikonnen, Damian Walker Jr., Mick Schumacher, Bruno Senna, Mahaveer Raghunathan, Carlos Alonso |  |  |  |  |  |  |  |  |  |  |
| BMW | #N/A | Hoonigan | 22 | 12 | 34 | 5 | Mick Schumacher | 85 | 1 | 2 | 6 |  | An exception is being made for Engine Manufacturers presence in FX and FS |  |  |  |  |  |  |  |  |  |  |
| Nissan | #N/A | Nissan Nismo | 33 | 85 | 118 | 6 | Bruno Senna | 65 | 1 | 2 | 5 |  | Mark Rosberg signs for Everest MS Academy, and will be racing for them in Season 8 |  |  |  |  |  |  |  |  |  |  |
| Yamaha | #N/A | Koenigsegg Ghost FS | 31 | 85 | 116 | 7 | Daniel Dann | 61 | - | 1 | 2 |  | Kubica drives for Apollo GP |  |  |  |  |  |  |  |  |  |  |
| Nissan | #N/A | Alpha Romeo | 47 | 43 | 90 | 8 | Max Goodspeed | 59 | - | 2 | 3 |  | Jaan Mardenborough drives for Nissan Nismo |  |  |  |  |  |  |  |  |  |  |
| BMW | #N/A | Onyx Competition | 65 | 49 | 114 | 9 | Carlos Alonso | 49 | 1 | 2 | 3 |  | Peter Ridzon drives for Williams |  |  |  |  |  |  |  |  |  |  |
| Nissan | #N/A | Williams Racing | 30 | 1 | 31 | 10 | Logan Sargeant | 49 | - | 1 | 1 |  | Samuel Moon signs with Audi Sport and joins their academy |  |  |  |  |  |  |  |  |  |  |
|  |  |  |  |  |  | 11 | Mate Raikönnen | 47 | 1 | 1 | 2 |  | Mate Raikönnen and Scott Mansell sign for Alpha Romeo team |  |  |  |  |  |  |  |  |  |  |
| Rookies: |  | Replacement drivers: | Replaced drivers: | Backup drivers: |  | 12 | Kamui Kobayashi | 46 | - | 1 | 3 | bonus for FL | In Season 8, Manufacturer requirements are made static |  |  |  |  |  |  |  |  |  |  |
| Scott Mansell |  | Matus800 | Mark Rosberg | Mark Rosberg | 2 | 13 | Scott Mansell | 43 | - | 1 | 1 |  | Season 8 gets the new Fastest Driver ruleset - driver with the highest amount of Fastest Laps will get extra 2 SLPs! |  |  |  |  |  |  |  |  |  |  |
| Damian Walker Jr. |  | MistyForest | Mick Schumacher | Scott Mansell | 3 | 14 | Samuel William Moon | 38 | - | 1 | 1 |  | Audi has an exception to be in Formula S this season, as they're joining Formula X in the next season! |  |  |  |  |  |  |  |  |  |  |
| Mick Schumacher |  | Gejmr | Mate Raikonnen | Mate Raikonnen | 4 | 15 | Jaan Mardenborough | 33 | - | 1 | 1 |  | Raikonnen wins in his first ever race in Formula S! |  |  |  |  |  |  |  |  |  |  |
| Mate Raikönnen |  | LuminaryBerry | Scott Mansell | Mick Schumacher | 4 | 16 | Damian Walker Jr. | 31 | - | 1 | 1 |  | Goodspeed finally claims a podium after 3 seasons! |  |  |  |  |  |  |  |  |  |  |
| Carlos Alonso |  | Adaqxdd | Bruno Senna | Pascal Wehrlein | 4 | 17 | Peter Ridzon | 30 | - | - | 0 |  | Yuwan Thayakaran wins his first GP! |  |  |  |  |  |  |  |  |  |  |
| Mahaveer Raghunathan |  | Rexik | Jaan Mardenborough | Jaan Mardeborough | 4 | 18 | Lia Block | 22 | - | 1 | 1 |  | Pascal Wehrlein finally wins the Season 8 Formula S World Drivers' Championship after 4 seasons of nearly missing it |  |  |  |  |  |  |  |  |  |  |
| Bruno Senna |  | Cement | Damian Walker Jr. | Bruno Senna | 4 | 19 | Nick Andrew | 12 | - | - | 0 |  | Quadra wins their 2nd WCC |  |  |  |  |  |  |  |  |  |  |
|  |  | BlackPanthaa | Daniel Dann | Anthon Kubica | 4 | 20 | Mahaveer Raghunathan | 1 | - | - | 0 |  | Engine manufacturers custom exceptions end by Season 8 |  |  |  |  |  |  |  |  |  |  |
|  |  | MrFort | Kamui Kobayashi | Daniel Dann | 3 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Merimen | Pascal Wehrlein | Carlos Alonso | 3 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | PlayingSouls | Carlos Alonso |  |  |  | Allocated engine maker: | Engine model: | Manufacturer Wins: | Manufacturer Podiums: | Manufacturer points: |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | BuzzinCrib | Peter Ridzon |  |  | 3 | Nissan | Radion 3 | 2 | 5 | 239 | Rookie team / Rookie line-up (at least 1 driver) / Team got a strike |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Pooki | Lia Block |  |  | 2 | BMW | MS630 | 2 | 9 | 295 | Team's driver is a junior for a FX WCC winning team |  |  |  |  |  |  |  |  |  |  |  |
|  |  | SamDotExe | Nick Andrew (AR12) |  |  | 1 | Yamaha | Songbird-S8100 | 6 | 16 | 548 | Team or driver has been on the WDC/WCC podium |  |  |  |  |  |  |  |  |  |  |  |
|  |  | MythicalHiro | Max Goodspeed |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Ericship | Anthon Kubica |  |  | True | *Formula S Engine Manufacturers need to be P15+ in Racing Central Leaderboard |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Spawnpoint | Yuwan Thayakaran | xxxx = not present - find replacement |  | True | *Formula S Engine Manufacturers cannot be present in Formula X Championship and Formula S Championship at the same time |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Sukar Jaka | Mahaveer Raghunathan |  |  | True | *New Formula S Engine Manufacturers pay 5mil. € as entry fee |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | StorableGoat | Samuel William Moon |  |  | True | *Formula S Engine Manufacturer can choose 4th team if they (as manufacturer) pay 3mil. €, or place highest in previous season's manufacturer standings |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | BlackFlaming | Logan Sargeant |  |  | True | *Formula S Engine Manufacturers are rewarded: P1 = 7mil.€, P2 = 4mil.€, P3 = 2mil.€ |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Axar | xxxx |  |  | True | *Formula S Engine Manufacturers are rewarded P1 = 10 Pts, P2 = 6Pts, P3 = 2Pts (Pro League independent scoring) |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | DonJoewonSong | xxxx |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Taiger4488 | xxxx |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Stevio | xxxx |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Hoki Hoshi | xxxx |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | GeekBoyCZ | xxxx |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ------ |  |  |
|  |  |  | Rush Mountain - Round 1 | Mexico GP | Neo-Airen City - Round 1 | Martinhall Racetrack | Phoenixville Autodronme | Guanajuato Circuit | Neo-Airen City - Round 2 | Mirai Racecourse | Rush Mountain - Round 2 | Silverwood Ring |  |  |  |  |  |  |  |  |  |  |  |
| Season 9 | Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Championship end result: |  |  | Teams' junior drivers: |  | All juniors: | Teams' Primary Driver: |  |  |  |  |
| Quadra | #N/A | Max Goodspeed | 6 | - | 4 | 5 | 25 | 4 | 6 | 12 | 10 | - | 72 |  |  | Jaguar |  | Carlos Alonso | Quadra |  | Max Goodspeed |  |  |
|  | #N/A | Isaac Hadjar | - | 3 | 2 | 15 | 2 | 18 | 12 | - | - | - | 52 |  |  |  | Nick Andrew | Damian Walker Jr. | Team 6Sense |  | Scott Mansell |  |  |
| Team 6Sense | #N/A | Scott Mansell | 3 | 18 | 5 | 12 | - | 3 | - | 25 | 12 | 10 | 88 |  |  | Formula Ferrari | Mate Raikönnen | Daniel Dann | Nissan Nismo |  | Jaan Mardenb. |  |  |
|  | #N/A | Logan Sargeant | - | - | 6 | 3 | 8 | 2 | - | - | - | 25.5 | 44.5 |  | extra +0.5 points for more podiums |  | Jaan Mardenb. | Enzo Afarina | Apollo GP |  | Kamui Kobayashi |  |  |
| Apollo GP | #N/A | Kamui Kobayashi | 12 | 15 | 25 | - | 18 | 15 | - | 10 | - | 15 | 110 |  |  | Lotus Formula X | Damian Walker Jr. | Jaan Marden. | Alpha Romeo |  | Mate Raikönnen |  |  |
|  | #N/A | Micheal Andretti | - | 8 | - | 8 | - | - | - | 4 | - | - | 20 |  |  |  | Michael Andretti | Kamui Kobayashi | Koenigsegg Ghost FS |  | Yuwan Thay. |  |  |
| Nissan Nismo | #N/A | Jaan Mardenborough | 8 | 5 | - | - | 6 | 6 | 25 | 8 | 5 | - | 63 |  |  | McLaren FXRT | Daniel Dann | Lia Block | Reeves ARCH Racing |  | Samuel Moon |  |  |
|  | #N/A | Mick Schumacher | - | 6 | 12 | - | 15 | - | 2 | - | 25 | 3.5 | 63.5 |  | extra +0.5 points for more podiums |  |  | Logan Sargeant | Hoonigan |  | Lia Block |  |  |
| Koenigsegg Ghost FS | #N/A | Daniel Dann | - | - | - | 18 | 12 | - | - | - | 3 | 6 | 39 |  |  | Aston Martin RedBull Racing | Max Goodspeed | Mahaveer Ragh. | Onyx Racing |  | Nick Andrew |  |  |
|  | #N/A | Yuwan Thayakaran | 2 | - | 8 | - | 3 | 5 | 3 | 15 | 8 | - | 44 |  |  |  | Isaac Hadjar | Mate Raikönnen | Williams Racing |  | Peter Ridzon |  |  |
| Onyx Competition | #N/A | Nick Andrew | 5 | - | - | - | 5 | - | - | - | 2 | - | 12 |  |  | NEOM Audi Sport | Samuel Moon | Max Goodspeed |  |  |  |  |  |
|  | #N/A | Enzo Afarina | - | 10 | 10 | - | 1 | - | - | 1 | - | 18 | 40 |  |  |  | Yuwan Thayakaran | Mick Schumacher |  |  |  |  |  |
| Alpha Romeo | #N/A | Mate Raikönnen | 10 | 12 | 15 | 6 | 10 | 8 | 10 | 5 | 1 | 4 | 81 |  |  | Everest Motorsport | Enzo Afarina | Michael Andretti |  |  |  |  |  |
|  | #N/A | Carlos Alonso | - | 4 | 18 | 25 | - | 10 | 15 | 2 | 18 | 12 | 104 |  |  |  | Lia Block | Nick Andrew |  |  |  |  |  |
| Hoonigan | #N/A | Lia Block | 18 | 1 | 1 | 2 | - | 12 | 18 | 18 | 6 | 8 | 84 |  |  | Alpine | Ugo Ugochukwu | Peter Ridzon |  |  |  |  |  |
|  | #N/A | Mahaveer Raghunathan | - | - | - | - | - | - | DSQ | - | - | - | 0 |  |  |  | Mahaveer Raghun. | Samuel Moon |  |  |  |  |  |
| Williams | #N/A | Peter Ridzon | DSQ | - | - | 3 | - | 1 | - | - | - | 5 | 9 |  |  | Mercedes-Benz Autosport | Mick Schumacher | Scott Mansell |  |  |  |  |  |
|  | #N/A | Damian Walker Jr. | 15 | - | - | 4 | 4 | - | 4 | 3 | 15 | 2 | 47 |  |  |  | Logan Sargeant | Ugo Ugochukwu |  |  |  |  |  |
| ARCH Racing | #N/A | Samuel William Moon | 25 | 25 | - | 10 | - | 25 | 5 | - | - | 1 | 91 |  |  | Yamaha Racing | Carlos Alonso | Yuwan Thaya. |  |  |  |  |  |
|  | #N/A | Ugo Ugochukwu | 4 | 2 | 3 | - | - | - | 8 | 6 | 4 | - | 27 |  |  |  | Peter Ridzon | New prospects: |  |  |  |  |  |
|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Mugen Lexus 無限 | Scott Mansell | Ruben M. Fangio |  |  |  |  |  |
| Engine manufacturer: | Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: |  | Leaderboard: | Points | Wins | Podiums | Super Licence Points: |  |  |  |  |  | Kamui Kobayashi | Christian Vanerwell |  |  |  |  |  |
| Nissan | #N/A | Quadra | 72 | 52 | 124 | 1 | Kamui Kobayashi | 110 | 1 | 5 | 17 | bonus for FL |  |  |  |  |  |  |  |  |  |  |  |
| Nissan | #N/A | Team 6Sense | 88 | 44.5 | 132.5 | 2 | Carlos Alonso | 104 | 1 | 4 | 13 |  | NEWS BOARD: |  |  |  |  |  |  |  |  |  |  |
| Ford | #N/A | Apollo GP | 110 | 20 | 130 | 3 | Samuel William Moon | 91 | 3 | 3 | 12 |  | New rookies this season: Ugo Ugochukwu, Enzo Afarina, Michael Andretti |  |  |  |  |  |  |  |  |  |  |
| Nissan | #N/A | Nissan Nismo | 63 | 63.5 | 126.5 | 4 | Scott Mansell | 88 | 1 | 2 | 7 |  | New team joins Formula S - Reeves ARCH Racing, directed by none other than Keanu Reeves himself |  |  |  |  |  |  |  |  |  |  |
| Nissan | #N/A | Koenigsegg Ghost FS | 39 | 44 | 83 | 5 | Lia Block | 84 | - | 3 | 6 |  | This sesaon, new engine manufacturers have joined - Ford and Cadillac |  |  |  |  |  |  |  |  |  |  |
| Cadillac | #N/A | Onyx Competition | 12 | 40 | 52 | 6 | Mate Raikönnen | 81 | - | 1 | 3 |  | Bruno Senna is promoted as a temporary rookie to the main McLaren FXRT team in Formula X |  |  |  |  |  |  |  |  |  |  |
| Cadillac | #N/A | Alpha Romeo | 81 | 104 | 185 | 7 | Max Goodspeed | 72 | 1 | 1 | 3 |  | Scott Mansell drives for Team 6Sense after Mark Rosberg's departure from the team |  |  |  |  |  |  |  |  |  |  |
| Ford | #N/A | Hoonigan | 84 | 0 | 84 | 8 | Mick Schumacher | 63.5 | 1 | 2 | 4 |  | Michael Andretti joins ApolloGP alongside a Formula S veteran Kamui Kobayashi |  |  |  |  |  |  |  |  |  |  |
| Ford | #N/A | Williams Racing | 9 | 47 | 56 | 9 | Jaan Mardenborough | 63 | 1 | 1 | 2 |  | Danii drives for Koenigsegg Ghost FS |  |  |  |  |  |  |  |  |  |  |
| Cadillac | #N/A | ARCH Racing | 91 | 27 | 118 | 10 | Isaac Hadjar | 52 | - | 2 | 2 |  | Nick Andrew leaves Hoonigan and joins Onyx Racing alongside rookie Enzo Atanari |  |  |  |  |  |  |  |  |  |  |
|  |  |  |  |  |  | 11 | Damian Walker Jr. | 47 | - | 2 | 2 |  | Carlos Alonso is the #2 driver for Alpha Romeo |  |  |  |  |  |  |  |  |  |  |
| Rookies: |  | Replacement drivers: | Replaced drivers: | Backup drivers: |  | 12 | Logan Sargeant | 44.5 | 1 | 1 | 2 |  | Mahaveer Raghunathan transfers his seat from Williams to Hoonigan |  |  |  |  |  |  |  |  |  |  |
| Enzo Afarina |  | Matus800 | Enzo Afarina | Mate Raikönnen | 3 | 13 | Yuwan Thayakaran | 44 | - | 1 | 1 |  | Damian Walker Jr. drives for Williams Racing |  |  |  |  |  |  |  |  |  |  |
| Ugo Ugochukwu |  | MistyForest | Mick Schumacher | Max Goodspeed | 4 | 14 | Enzo Afarina | 40 | - | 1 | 1 |  | Samuel William Moon and rookie driver Ugo Ugochukwu drive for the rookie team Reeves BERZERK Racing |  |  |  |  |  |  |  |  |  |  |
| Michael Andretti |  | Gejmr | Mate Raikönnen | Mick Schumacher | 3 | 15 | Daniel Dann | 39 | - | 1 | 1 |  | A new rule brews, that manufacturer teams present in Formula S will be the engine manuifacturers |  |  |  |  |  |  |  |  |  |  |
| Isaac Hadjar |  | LuminaryBerry | Scott Mansell | Jaan Mardenborough | 3 | 16 | Ugo Ugochukwu | 27 | - | - | 0 |  | Samuel Moon showcases a perfect drive by winning the 2 opening races |  |  |  |  |  |  |  |  |  |  |
|  |  | Adaqxdd | Isaac Hadjar | Isaac Hadjar | 3 | 17 | Michael Andretti | 20 | - | - | 0 |  | New team regulations allow 12 teams for next season |  |  |  |  |  |  |  |  |  |  |
|  |  | Rexik | Jaan Mardenborough | Lia Block | 3 | 18 | Nick Andrew | 12 | - | - | 0 |  | Kamui Kobayashi wins the Season 9 Formula S World Drivers' Championship with the least amount of points of all FS champions (110) |  |  |  |  |  |  |  |  |  |  |
|  |  | Cement | Damian Walker Jr. | Thayakaran | 3 | 19 | Peter Ridzon | 9 | - | - | 0 |  | Alpha Romeo wins the Formula S World Constructers' Championship under Antonio Giovinazzi's lead |  |  |  |  |  |  |  |  |  |  |
|  |  | BlackPanthaa | Daniel Dann | Carlos Alonso | 2 | 20 | Mahaveer Raghunathan | 0 | - | - | 0 |  | Introduction of the new Manufacturers' Championship will expand into 4 manufacturers |  |  |  |  |  |  |  |  |  |  |
|  |  | MrFort | Kamui Kobayashi | Scott Mansell | 2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Merimen | Ugo Ugochukwu | Damian Walker Jr. | 3 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | PlayingSouls | Carlos Alonso | Alonso | P1 |  | Allocated engine maker: | Engine model: | Manufacturer Wins: | Manufacturer Podiums: | Manufacturer points: |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | BuzzinCrib | Mahaveer Raghunathan | Moon | P2 | 2 | Cadillac | ThorEngine1000 | 4 | 9 | 386 | any / preferably rookie team or driver |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Pooki | Lia Block | Mansell | P3 | 3 | Ford | SkyTec:A | 1 | 10 | 270 | Team's driver is a junior for a FX WCC winning team |  |  |  |  |  |  |  |  |  |  |  |
|  |  | SamDotExe | Nick Andrew (AR12) | Raikönnen | P4 | 1 | Nissan | Radion 4 | 5 | 11 | 435 | Team or driver has been on the WDC/WCC podium |  |  |  |  |  |  |  |  |  |  |  |
|  |  | MythicalHiro | Max Goodspeed | Block | P5 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Ericship | Michael Andretti | /\ - top 5 in the last round that are not player |  | True | *Formula S Engine Manufacturers need to be P15+ in Racing Central Leaderboard, but must have above 10 Champion pts. |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Spawnpoint | Yuwan Thayakaran | xxxx = not present - find replacement |  | True | *Formula S Engine Manufacturers cannot be present in Formula X Championship and Formula S Championship at the same time |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Sukar Jaka | Peter Ridzon |  |  | True | *New Formula S Engine Manufacturers pay 20mil. € as entry fee - as a long term commitment contract |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | StorableGoat | Samuel William Moon |  |  | True | *Formula S Engine Manufacturer can choose 4th team if they (as manufacturer) pay 5mil. €, or place highest in previous season's manufacturer standings |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | BlackFlaming | Logan Sargeant |  |  | True | *Formula S Engine Manufacturers are rewarded: P1 = 10mil.€, P2 = 5mil.€, P3 = 3mil.€ |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Axar | xxxx |  |  | True | *Formula S Engine Manufacturers are rewarded P1 = 10 Pts, P2 = 6Pts, P3 = 2Pts (Pro League independent scoring) |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | DonJoewonSong | xxxx |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Taiger4488 | xxxx |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Stevio | xxxx |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | Hoki Hoshi | xxxx |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | GeekBoyCZ | xxxx |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ------/\ |  |  |
|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ------\/ |
|  |  |  | Rush Mountain - Round 1 | Mexico GP | Aurora Bay | Mulege Int. Circuit | Martinhall Racetrack | Neo-Airen City - Round 1 | Neo-Airen City - Round 2 | Rush Mountain - Round 2 | Phoenixville Autodronme | Mirai Racecourse | Guanajuato Circuit | Lotus Ring |  |  |  |  |  |  |  |  |  |
| Season 10 | Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Championship end result: |  | Teams' junior drivers: |  |  | All juniors: | Teams' Primary Driver: |  |  |
| Alpha Romeo | #N/A | Mate Raikönnen | 8 | 6 | 1 | 15 | - | - | 18 | 3 | 18 | 15 | 18 | 6 | 108 |  | Everest Motorsport |  | Enzo Afarina | Bruno Senna | Alpha Romeo | Mate Raikönnen | 1 |
|  | #N/A | Ruben Manuel Fangio | 6 | 8 | 8 | - | - | 8 | 4 | - | - | - | - | - | 34 |  |  |  | Lia Block | Damian Walker Jr. | Team 6Sense | Scott Mansell | 2 |
| Team 6Sense | #N/A | Scott Mansell | 3 | - | - | - | 4 | 5 | 25 | 6 | - | - | 5 | 15 | 63 |  | McLaren XR |  | Bruno Senna | Daniel Dann | Apollo GP | Michael Andretti | 3 |
|  | #N/A | Damian Walker Jr. | - | 5 | 4 | DNF | - | 2 | 10 | 4 | 1 | 3 | - | - | 29 |  |  |  | Daniel Dann | Enzo Afarina | Nissan Nismo | Jaan Mardenbor. | 4 |
| Apollo GP | #N/A | Michael Andretti | - | - | - | - | 3 | 3 | - | - | 5 | - | 2 | - | 13 |  | Aston Martin RedBull Racing |  | Max Goodspeed | Franz Hermann | Quadra | Max Goodspeed | 5 |
|  | #N/A | Mahaveer Raghunathan | DSQ | - | - | - | - | - | - | - | - | - | - | - | 0 |  |  |  | Isaac Hadjar | Hoki Hoshi | ARCH Racing | Sam W. Moon | 6 |
| Nissan Nismo | #N/A | Jaan Mardenborough | 18 | 2 | 2 | 3 | 15 | - | 1 | 25 | 15 | - | - | 8 | 89 |  | Formula Ferrari |  | Mate Raikönnen | Christian Vander. | Hoonigan | Lia Block | 7 |
|  | #N/A | Mick Schumacher | 12 | - | 25 | - | - | 25 | - | - | 10 | 18 | 25 | 25 | 140 |  |  |  | Jaan Mardenb. | Isaac Hadjar | Ghost Team | Yuwan Thayakar. | 8 |
| Quadra | #N/A | Max Goodspeed | - | 4 | 6 | 12 | 8 | 12 | - | 10 | 4 | - | 12 | 12 | 80 |  | Jaguar |  | Christian Vander. | Jaan Mardenbor. | Williams Racing | Christian Vander. | 9 |
|  | #N/A | Isaac Hadjar | 15 | 1 | 12 | 6 | 1 | - | 12 | - | - | - | - | - | 47 |  |  |  | Nick Andrew | Juju Noda | Onyx Racing | Nick Andrew | 10 |
| ARCH Racing | #N/A | Samuel William Moon | - | 10 | - | - | 10 | - | - | - | 25 | - | - | 4 | 49.5 |  | Mugen Honda 無限 |  | Scott Mansell | Kalle Rovanperä | SabreTxch Movements | Franz Hermann | 11 |
|  | #N/A | Bruno Senna | - | 25 | 3 | 25 | - | 18 | 8 | 15 | - | - | 4 | 18 | 116 |  |  |  |  | Lia Block | Magma Genesis | Teo Ascari | 12 |
| Hoonigan | #N/A | Lia Block | - | - | - | 18 | 5 | - | - | - | 6 | - | - | - | 29.5 |  | Alpine |  | Mick Schumacher | Logan Sargeant | New prospects: |  |  |
|  | #N/A | Enzo Afarina | - | - | - | 8 | - | - | 3 | - | - | 10 | 1 | - | 22 |  |  |  | Franz Hermann | Mahaveer Raghu. | Dane Stevenson |  |  |
| Ghost Team | #N/A | Daniel Dann | - | - | - | - | 6 | 10 | - | - | 8 | 8 | - | - | 32 |  | Audi Sport |  | Samuel William M. | Mate Raikönnen | Christopher Hasse |  |  |
|  | #N/A | Yuwan Thayakaran | 4 | 3 | - | DNF | - | - | 5 | - | - | 12 | 15 | - | 39 |  |  |  | Yuwan Thayakaran | Max Goodspeed | Leonard Nish |  |  |
| Williams | #N/A | Christian Vanderwell | - | 15 | - | 4 | 18 | - | - | 1 | - | 2 | 10 | 1 | 51 |  | Yamaha Racing |  | Ruben M. Fangio | Mick Schumacher | Erik Grazze |  |  |
|  | #N/A | Juju Noda | - | 18 | 15 | - | - | - | - | - | 3 | - | 3 | 10 | 49 |  |  |  |  | Michael Andretti | Ian Vandenberg |  |  |
| Onyx Competition | #N/A | Logan Sargeant | - | - | 10 | - | 25 | - | 6 | - | - | - | 6 | - | 47.5 |  | House Lotus |  | Damian Walker Jr. | Nick Andrew | Daniel Kristensen |  |  |
|  | #N/A | Nick Andrew | 25 | - | - | - | 2 | 6 | - | 12 | - | 6 | - | 2.5 | 53.5 |  |  |  | Michael Andretti | Ruben M. Fangio |  |  |  |
| SabreTxch Movements | #N/A | Hoki Hoshi | 5 | - | 5 | 10 | - | - | - | 2 | - | 1 | - | - | 23 |  |  |  |  | Samuel William M. |  |  |  |
|  | #N/A | Franz Hermann | - | - | - | 5 | - | 4 | 2 | 8 | 2 | 25 | - | - | 46 |  |  |  |  | Scott Mansell |  |  |  |
| Magma Genesis | #N/A | Teo Ascari | 10 | 12 | - | - | - | 1 | - | 5 | - | 4 | 8 | 3 | 43 |  |  |  |  | Teo Ascari |  |  |  |
|  | #N/A | Kalle Rovanperä | DNF | - | 18 | - | 12 | 15 | 15 | 18 | 12 | 5 | - | 6 | 101 |  |  |  |  | Yuwan Thayakar. |  |  |  |


**Block 18 — sheet rows 663–728**

| Engine manufacturer: | Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: | H | Available gamertags: | Drivers: | 10 chosen backups: | Showdown backups: | NEWS BOARD: | N | O | P | Q | T | V | W | X | Z | AA |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Caterham | #N/A | Alpha Romeo | 108 | 34 | 142 |  | Adaqxdd | Isaac Hadjar | Mick Schumacher - 2 | Mate Raikönnen | Welcome new rookies: Ruben Manuel Fangio, Christian Vanderwell, Franz Hermann, Juju Noda, and Teo Ascari |  |  |  |  |  |  |  |  |  |  |
| Nissan | #N/A | Team 6Sense | 63 | 29 | 92 |  | Axar | Christian Vanderwell | Yuwan Thayakaran - 2 | Kalle Rovanperrä | New rookie teams join Formula S: Magma Genesis and SabreTxch Motorsport Movements |  |  |  |  |  |  |  |  |  |  |
| Ford | #N/A | Apollo GP | 13 | 0 | 13 |  | BlackFlaming | Logan Sargeant | Scott Mansell - 3 | Max Goodspeed (6th) | We have some returning drivers this season - Hoki Hoshi, and Bruno Senna |  |  |  |  |  |  |  |  |  |  |
| Nissan | #N/A | Nissan Nismo | 89 | 140 | 229 |  | BlackPanthaa | Franz Hermann | Teo Ascari | Nick Andrew (7th) | Mazda is the first new engine manufacturer for Formula S |  |  |  |  |  |  |  |  |  |  |
| Nissan | #N/A | Quadra | 80 | 47 | 127 |  | BuzzinCrib | Damian Walker Jr. | Bruno Senna - 2 | Scott Mansell (9th) | Caterham is given an exeption to enter as a manufacturer and start production of engines for Formula S |  |  |  |  |  |  |  |  |  |  |
| Mazda | #N/A | ARCH Racing | 49.5 | 116 | 165.5 |  | Cement | Scott Mansell | Mate Raikönnen - 3 | /\ - top 5 available in the last round that are not player | Ugo Ugochukwu is dropped in favour of a new prospect Kalle Rovanperä |  |  |  |  |  |  |  |  |  |  |
| Ford | #N/A | Hoonigan | 29.5 | 22 | 51.5 |  | DonJoewonSong | Teo Ascari | Kalle Rovanperä - 2 |  | Both rookie Williams drivers Juju Noda and Christian Vanderwell score together a double podium in round 2 at the Mexico GP |  |  |  |  |  |  |  |  |  |  |
| Mazda | #N/A | Ghost Team Koenigsegg | 32 | 39 | 71 |  | Ericship | Michael Andretti | Christian Vanderwell |  | Kalle Rovanperrä shows increadible rookie results with 3 podiums in a row |  |  |  |  |  |  |  |  |  |  |
| Ford | #N/A | Williams Racing | 51 | 49 | 100 |  | GeekBoyCZ | Kalle Rovanperä | Jaan Mardenborough - 2 | /\ - all from top5 must be present at the last race | Jaan Mardenborough wins the Round 8 and thus earns enough SLPs to be eligible to race in Formula X |  |  |  |  |  |  |  |  |  |  |
| Mazda | #N/A | Onyx Competition | 47.5 | 53.5 | 101 |  | Gejmr | Mate Raikönnen | Max Goodspeed - 3 |  | Kalle Rovanperä is the new championship leader after Round 10, Bruno Senna now 1 point behind |  |  |  |  |  |  |  |  |  |  |
| Caterham | #N/A | SabreTxch Movements | 23 | 46 | 69 |  | Hoki Hoshi | Hoki Hoshi | Backups are chosen by selecting most promising drivers one-by-one | /\ - replacing drivers ranked from lowest | After Round 11, all top 3 drivers are from Class of Season 8! Schumacher, Raikonnen, Senna |  |  |  |  |  |  |  |  |  |  |
| Caterham | #N/A | Magma Genesis | 43 | 101 | 144 |  | LuminaryBerry | Max Goodspeed |  |  | Mick Schumacher wins the Season 10 Formula S World Championship with his team Nissan Nismo claiming the Constructers trophy |  |  |  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  | Matus800 | Bruno Senna |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  | Points | FS Leaderboard: | Wins | Podiums | Super Licence Points: |  | Merimen | xxxx |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 1 | 140 | Mick Schumacher | 4 | 5 | 19 |  | MistyForest | Mick Schumacher |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | 116 | Bruno Senna | 2 | 5 | 15 |  | MrFort | Daniel Dann |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 3 | 108 | Mate Raikönnen | 0 | 5 | 11 |  | MythicalHiro | Ruben Manuel Fangio |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 4 | 101 | Kalle Rovanperrä | 0 | 4 | 8 |  | PlayingSouls | Enzo Afarina | Rookies: | Promotees this season: |  |  |  |  |  |  |  |  |  |  |  |
| 5 | 89 | Jaan Mardenborough | 1 | 4 | 8 |  | Pooki | Lia Block | Ruben Manuel Fangio | Mick Schumacher |  |  |  |  |  |  |  |  |  |  |  |
| 6 | 80 | Max Goodspeed | 0 | 0 | 2 |  | Rexik | Jaan Mardenborough | Christian Vanderwell | Bruno Senna |  |  |  |  |  |  |  |  |  |  |  |
| 7 | 63 | Scott Mansell | 1 | 2 | 4 |  | SamDotExe | Nick Andrew | Franz Hermann | Jaan Mardenborough |  |  |  |  |  |  |  |  |  |  |  |
| 8 | 53 | Nick Andrew | 1 | 1 | 3 |  | Spawnpoint | Yuwan Thayakaran | Teo Ascari | Samuel William Moon |  |  |  |  |  |  |  |  |  |  |  |
| 9 | 51 | Christian Vanderwell | 0 | 2 | 2 |  | Stevio | Mahaveer Raghunathan | Kalle Rovanperä | Hoki Hoshi |  |  |  |  |  |  |  |  |  |  |  |
| 10 | 49.5 | Samuel William Moon | 1 | 1 | 2 |  | StorableGoat | Samuel William Moon | Juju Noda | Yuwan Thayakaran |  |  |  |  |  |  |  |  |  |  |  |
| 11 | 49 | Juju Noda | 0 | 2 | 2 |  | Sukar Jaka | Juju Noda |  | Ended their careers this season: | True | *Formula S Engine Manufacturers need to be >P15 in Racing Central Leaderboard, but must have above 10 Champ. pts. |  |  |  |  |  |  |  |  |  |
| 12 | 47.5 | Logan Sargeant | 1 | 1 | 2 |  | Taiger4488 | xxxx |  | Ugo Ugochukwu | True | *Formula S Engine Manufacturers cannot be present in FX Championship and FS Championship at the same time |  |  |  |  |  |  |  |  |  |
| 13 | 47 | Isaac Hadjar | 0 | 1 | 1 |  | - | xxxx |  | Mahaveer Raghunathan | True | *New Formula S Engine Manufacturers pay 20mil. € as entry fee - as a long term commitment contract |  |  |  |  |  |  |  |  |  |
| 14 | 46 | Franz Hermann | 1 | 1 | 2 |  | - | xxxx |  |  | True | *Present Formula S Engine Manufacturers pay 3mil. € as fee - to keep their place in the manufacturers' championship |  |  |  |  |  |  |  |  |  |
| 15 | 43 | Teo Ascari | 0 | 0 | 0 |  | - | xxxx |  |  | True | *Formula S Engine Manufacturers are rewarded: P1 = 10mil.€, P2 = 6mil.€, P3 = 4mil.€, P4 = 2mil.€ |  |  |  |  |  |  |  |  |  |
| 16 | 39 | Yuwan Thayakaran | 0 | 1 | 1 |  | - | xxxx |  |  | True | *Formula S Engine Manufacturers are rewarded P1 = 10 Pts, P2 = 6Pts, P3 = 2Pts (Pro League independent scoring) |  |  |  |  |  |  |  |  |  |
| 17 | 34 | Ruben Manuel Fangio | 0 | 0 | 0 |  |  | xxxx = random allocation |  |  |  | *Manufacturer sign-fees are ignored for this championship |  |  |  |  |  |  |  |  |  |
| 18 | 32 | Daniel Dann | 0 | 0 | 1 | bonus for FL | Allocated engine maker: | Engine model: | Manufacturer Wins: | Manufacturer Podiums: | Manufacturer points: |  |  |  |  |  |  |  |  |  |  |
| 19 | 29.5 | Lia Block | 0 | 1 | 1 | 2 | Caterham | C110 | 0 | 8 | 355 | Rookie team / driver (if none, then any team) |  |  |  |  |  |  |  |  |  |
| 20 | 29 | Damian Walker Jr. | 0 | 0 | 0 | 3 | Mazda | R11a | 5 | 9 | 337.5 | Any team |  |  |  |  |  |  |  |  |  |
| 21 | 23 | Hoki Hoshi | 0 | 0 | 0 | 4 | Ford | SkyTec-V | 0 | 5 | 164.5 | Team's driver is a junior for a FX WCC winning team |  |  |  |  |  |  |  |  |  |
| 22 | 22 | Enzo Afarina | 0 | 0 | 0 | 1 | Nissan | Radion 5 | 6 | 11 | 448 | Team or driver has been on the WDC/WCC podium |  |  |  |  |  |  |  |  |  |
| 23 | 13 | Michael Andretti | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 24 | 0 | Mahaveer Raghunathan | 0 | 0 | 0 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ------/\ |
|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ------\/ |
|  |  |  | Rush Mountain - Round 1 | Mexico GP | Aurora Bay | Mulege Int. Circuit | Martinhall Racetrack | Neo-Airen City - Round 1 | Neo-Airen City - Round 2 | Rush Mountain - Round 2 | Phoenixville Autodronme | Mirai Racecourse | Guanajuato Circuit | Lotus Ring |  |  |  |  |  |  |  |
| Season 11 | Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Championship end result: | Teams' junior drivers: |  | All juniors: | Teams' Primary Driver: |  |  |
| Nissan Nismo | 4 | Christopher Hasse | - | - | - | 15 | 18 | - | - | 12 | - | 18 | 10 | 15 | 88 | Everest Motorsport | Enzo Afarina | Christopher Hasse | Nissan Nismo | Noda | 1 |
|  | 7 | Juju Noda | 10 | - | 2 | - | - | - | 2 | 25 | 12 | 8 | - | 8 | 67 |  | Lia Block | Damian Walker Jr. | ARCH Racing | Hermann | 2 |
| ARCH Racing | 8 | Franz Hermann | - | 25 | - | DNF `DNF` | 2 | - | - | 15 | - | - | 18 | 3 | 63 | McLaren XR |  | Daniel Dann | Magma Genesis | Rovanperrä | 3 |
|  | 2 | Luca Novulari | 18 | - | 1 | 4 | 10 | 15 | - | - | - | 25 | - | 25 | 98 |  | Daniel Dann | Enzo Afarina | Alpha Romeo | Raikönnen | 4 |
| Magma Genesis | 5 | Kalle Rovanperä | 25 | 4 | 3 | 18 | - | - | - | 10 | - | - | - | 18 | 78 | Aston Martin | Max Goodspeed | Franz Hermann | Quadra | Goodspeed | 5 |
|  | 10 | Teo Ascari | 12 | - | - | DNF `DNF` | - | - | 15 | 18 | - | 6 | 2 | 6 | 59 |  | Isaac Hadjar | Daniel Kristensen | Onyx Racing | Andrew | 6 |
| Alpha Romeo | 9 | Mate Raikönnen | 2 | 8 | - | 12 | - | 6 | - | - | 10 | 3 | 15 | 5 | 61 | Formula Ferrari | Mate Raikönnen | Christian Vander. | Williams Racing | Afarina | 7 |
|  | 20 | Ruben Manuel Fangio | - | 1 | 6 | - | 6 | - | - | 6 | - | 5 | 1 | - | 25 |  |  | Isaac Hadjar | Team 6Sense | Mansell | 8 |
| Quadra | 11 | Max Goodspeed | - | 18 | - | 5 | - | 10 | 8 | 4 | - | - | 4 | 10 | 59 | Jaguar | Christian Vander. | Ian Vandenberg | Ghost Team | Dann | 9 |
|  | 18 | Isack Hadjar | - | - | 12 | DNF `DNF` | 5 | - | 12 | 3 | 1 | - | - | - | 33 |  | Nick Andrew | Juju Noda | SabreTxch Movements | Kristensen | 10 |
| Onyx Competition | 15 | Nick Andrew | 3 | - | - | 8 | 25 | 5 | 1 | 1 | 4 | - | - | - | 47 | Honda 無限 | Scott Mansell | Kalle Rovanperä | Apollo GP | Andretti | 11 |
|  | 22 | Lia Block | 4 | - | - | 6 | - | - | - | 5 | - | - | 6 | 1 | 22 |  |  | Lia Block | Rayfield | Vandenberg | 12 |
| Williams Racing | 23 | Enzo Afarina | 5 | - | 8 | - | - | 2 | - | - | - | - | - | - | 15 | Reanult Sport |  | Logan Sargeant | New prospects: |  |  |
|  | 13 | Daniel Kristensen | - | 5 | 5 | - | 4 | 18 | 6 | - | - | 10 | - | - | 48 |  | Franz Hermann | Erik Grazze |  |  |  |
| Team 6Sense | 19 | Scott Mansell | - | 10 | - | - | 1 | - | - | 2 | 15 | - | - | 4 | 32 | Audi Sport |  | Mate Raikönnen |  |  |  |
|  | 3 | Christian Vanderwell | - | 15 | 10 | 25 | - | 25 | 3 | - | - | 12 | 3 | 2 | 95 |  |  | Max Goodspeed |  |  |  |
| Ghost Team | 6 | Daniel Dann | 15 | - | 18 | - | 8 | 4 | 5 | - | 6 | 15 | - | - | 71 | Yamaha Racing | Ruben M. Fangio | Leonard Nish |  |  |  |
|  | 16 | Samuel Van Koenigsegg | 6 | - | - | - | - | - | 18 | - | 8 | - | 8 | - | 40 |  |  | Michael Andretti |  |  |  |
| SabreTxch Movements | 21 | Logan Sargeant | - | 6 | - | - | - | 1 | - | - | 5 | - | 12 | - | 24 | House Lotus | Damian Walker Jr. | Nick Andrew |  |  |  |
|  | 17 | Leonard Nish | 8 | 2 | 4 | 10 | - | 8 | 4 | - | 2 | - | - | - | 38 |  | Michael Andretti | Ruben M. Fangio |  |  |  |
| Apollo GP | 24 | Michael Andretti | - | - | - | - | - | - | - | - | - | 1 | - | - | 1 | Team Stellaris |  | Dane Stevenson |  |  |  |
|  | 1 | Alex Arnoux | - | 12 | 25 | - | 15 | - | 25 | 8 | 18 | - | 25 | 12 | 140 |  |  | Scott Mansell |  |  |  |
| Rayfield | 14 | Ian Vandenberg | 1 | - | 15 | - | 3 | 12 | 10 | - | 3 | 4 | - | - | 48 |  |  | Teo Ascari |  |  |  |
|  | 12 | Damian Walker Jr. | - | 3 | - | - | 12 | 3 | - | - | 25 | 2 | 5 | - | 50 |  |  | Alex Arnoux |  |  |  |


**Block 19 — sheet rows 730–768**

| Engine manufacturer: | Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: | Available gamertags: | Drivers: | 10 chosen backups: | Showdown backups: | NEWS BOARD: | N | AA |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mazda | 1 | ARCH Racing | 63 | 98 | 161 | Adaqxdd | Isaac Hadjar |  |  | Class of Season 11 welcomes 7 new drivers: Christopher Hasse, Leonard Nish, Samuel Van Koenigsegg, Ian Vandenberg, Luca Novulari, Daniel Kristensen, and Alex Arnoux |  |  |
| Nissan | 2 | Nissan Nismo | 88 | 67 | 155 | Axar | Christian Vanderwell |  |  | Nissan Nismo jumps to the top of the board with a all-new lineup with Christopher Hasse and Juju Noda |  |  |
| Ford | 3 | Apollo GP | 1 | 140 | 141 | BlackFlaming | Logan Sargeant |  |  | Arch also had their driver graduate and move to Formula X, so they announce Franz Hermann and Luca Novulari as their star pair |  |  |
| Mazda | 4 | Magma Genesis | 78 | 59 | 137 | BlackPanthaa | Franz Hermann |  |  | Magma Genesis, Alpha Romeo, and Quadra retain their drievr from Season 10 |  |  |
| Nissan | 5 | Team 6Sense | 32 | 95 | 127 | BuzzinCrib | Damian Walker Jr. |  |  | As Hoonigan parts ways with Formula S, it it Onyx who took young Lia Block under them, replacing Logan Sargeant |  |  |
| Mazda | 6 | Ghost Team Koenigsegg | 71 | 40 | 111 | Cement | Scott Mansell |  | /\ - top 5 available in the last round that are not player | The other Hoonigan refugee Enzo Afarina pairs with a rookie Daniel Kristensen at Williams |  |  |
| Ford | 7 | Rayfield | 48 | 50 | 98 | DonJoewonSong | Teo Ascari |  |  | Team 6Sense signs a promising last-year rookie Christian Vanderwell |  |  |
| Nissan | 8 | Quadra | 59 | 33 | 92 | Ericship | Michael Andretti |  |  | Ghost Team's owner's son, Samuel Van Koenigsegg takes the second seat at the team |  |  |
| Caterham | 9 | Alpha Romeo | 61 | 25 | 86 | GeekBoyCZ | Kalle Rovanperä |  | /\ - all from top5 must be present at the last race | SabreTxch signs Logan Sargeant and Leonard Nish |  |  |
| Caterham | 10 | Onyx Competition | 47 | 22 | 69 | Gejmr | Mate Raikönnen |  |  | Apollo GP retains Michael Andretti, and signs Alex Arnoux |  |  |
| Ford | 11 | Williams Racing | 15 | 48 | 63 | Hoki Hoshi |  | Backups are chosen by selecting most promising drivers one-by-one | /\ - replacing drivers ranked from lowest | There's a new team on the block: Rayfield and its drivers are Ian Vandenberg and Damian Walker Jr. |  |  |
| Caterham | 12 | SabreTxch Movements | 24 | 38 | 62 | LuminaryBerry | Max Goodspeed |  |  | Round 3 is over and we have seen 3 of our rookies stand on the podium, with our most recent winner Alex Arnoux |  |  |
|  |  |  |  |  |  | Matus800 |  |  |  | Rookie Alex Arnoux wins the Season 11 Formula S World Drivers' Championship |  |  |
|  | Points | FS Leaderboard: | Wins | Podiums | Super Licence Points: | Merimen | xxxx |  |  | Williams get their 3rd strike and are out for the next season |  |  |
| 1 | 140 | Alex Arnoux | 3 | 5 | 18 | MistyForest |  |  |  |  |  |  |
| 2 | 98 | Luca Novulari | 2 | 4 | 14 | MrFort | Daniel Dann |  |  |  |  |  |
| 3 | 95 | Christian Vanderwell | 2 | 3 | 11 | MythicalHiro | Ruben Manuel Fangio |  |  |  |  |  |
| 4 | 88 | Christopher Hasse | 0 | 4 | 8 | PlayingSouls | Enzo Afarina | Rookies: | Promotees this season: |  |  |  |
| 5 | 78 | Kalle Rovanperä | 1 | 3 | 7 | Pooki | Lia Block | Christopher Hasse | Alex Arnoux |  |  |  |
| 6 | 71 | Daniel Dann | 0 | 3 | 5 | Rexik |  | Leonard Nish | Daniel Dann |  |  |  |
| 7 | 67 | Juju Noda | 1 | 1 | 3 | SamDotExe | Nick Andrew | Samuel Van Koenigsegg |  |  |  |  |
| 8 | 63 | Franz Hermann | 1 | 3 | 5 | Spawnpoint |  | Ian Vandenberg |  |  |  |  |
| 9 | 61 | Mate Raikönnen | 0 | 1 | 1 | Stevio | Mahaveer Raghunathan | Luca Novulari |  |  |  |  |
| 10 | 59 | Teo Ascari | 0 | 2 | 2 | StorableGoat |  | Daniel Kristensen |  |  |  |  |
| 11 | 59 | Max Goodspeed | 0 | 1 | 1 | Sukar Jaka | Juju Noda | Alex Arnoux | Ended their careers this season: | False | *Formula S Engine Manufacturers need to be >P15 in Racing Central Leaderboard, but must have above 10 Champ. pts. |  |
| 12 | 50 | Damian Walker Jr. | 1 | 1 | 2 | Taiger4488 | xxxx |  | Michael Andretti | False | *Formula S Engine Manufacturers cannot be present in FX Championship and FS Championship at the same time |  |
| 13 | 48 | Daniel Kristensen | 0 | 1 | 1 | - | xxxx |  |  | False | *New Formula S Engine Manufacturers pay 20mil. € as entry fee - as a long term commitment contract |  |
| 14 | 48 | Ian Vandenberg | 0 | 1 | 1 | - | xxxx |  |  | False | *Present Formula S Engine Manufacturers pay 3mil. € as fee - to keep their place in the manufacturers' championship |  |
| 15 | 47 | Nick Andrew | 1 | 1 | 2 | - | xxxx |  |  | False | *Formula S Engine Manufacturers are rewarded: P1 = 10mil.€, P2 = 6mil.€, P3 = 4mil.€, P4 = 2mil.€ |  |
| 16 | 40 | Samuel Van Koenigsegg | 0 | 1 | 1 | - | xxxx |  |  | False | *Formula S Engine Manufacturers are rewarded P1 = 10 Pts, P2 = 6Pts, P3 = 2Pts (Pro League independent scoring) |  |
| 17 | 38 | Leonard Nish | 0 | 0 | 0 |  | xxxx = random allocation |  |  |  | *Manufacturer sign-fees are ignored for this championship |  |
| 18 | 33 | Isack Hadjar | 0 | 0 | 0 | Allocated engine maker: | Engine model: | Manufacturer Wins: | Manufacturer Podiums: | Manufacturer points: |  |  |
| 19 | 32 | Scott Mansell | 0 | 1 | 1 | Ford | SkyTec-K | 4 | 8 | 302 | Rookie team / driver (if none, then any team) |  |
| 20 | 25 | Ruben Manuel Fangio | 0 | 0 | 0 | Mazda | R11b | 4 | 16 | 409 | Any team |  |
| 21 | 24 | Logan Sargeant | 0 | 0 | 0 | Caterham | C120 | 1 | 2 | 217 | Any team |  |
| 22 | 22 | Lia Block | 0 | 0 | 0 | Nissan | Radion 6 | 3 | 10 | 374 | Team or driver has been on the WDC/WCC podium |  |
| 23 | 15 | Enzo Afarina | 0 | 0 | 0 |  |  |  |  |  |  |  |
| 24 | 1 | Michael Andretti | 0 | 0 | 0 |  |  |  |  |  |  | ------/\ |


---

# Part V — Season-by-season race data

Each season below contains up to three blocks, matching the original sheet layout:

1. **Driver values & earnings** — starting value, per-race value change, championship end payout, total earnings, closing value.
2. **Driver points** — the circuit played at each round, then per-race points and the season total.
3. **Constructor standings** — team, both drivers' points, and combined total.


## Season 1

> Source grid: 57 rows x 28 cols - 3 block(s).
>
> Colour legend for this season: **D9EAD3** = `SavedMVD`, **FFF2CC** = `MVD`, **D5A6BD** = `DisQ`, **B7B7B7** = `DNF`

### Season 1 — Driver values & earnings
_sheet rows 1–21_

| Rank: | Driver: | Starting value: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Championship end result: | Earnings: | Total value: | AB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1. | Samuel Dan | 5000000 | 500000 | 200000 | 300000 | 100000 | 300000 | 500000 | -100000 | 500000 | 500000 | 500000 | 200000 | 500000 | 500000 | 500000 | -100000 | 0 | 200000 | 0 `SavedMVD` | 500000 | 5000000 | 10600000 | 15600000 | Green = SavedMVD `SavedMVD` |
| 2. | John Macak | 5000000 | 0 | 0 | 200000 | -200000 `MVD` | -100000 `DisQ` | -200000 `DisQ` | -100000 | 0 | 100000 | 300000 | 300000 | 100000 | 200000 | -100000 `DisQ` | 500000 | -100000 `DisQ` | 500000 | -100000 `DisQ` | 0 | 3000000 | 4300000 | 9300000 | Yellow = MVD `MVD` |
| 3. | Andrew Merimen | 5000000 | -100000 | -100000 | 0 | 100000 | 200000 | 300000 | 500000 | 100000 | -100000 `MVD` | -100000 `DisQ` | 0 | 300000 | 0 `SavedMVD` | 0 | 0 | 0 | 100000 | -100000 | 300000 | 2000000 | 3400000 | 8400000 | Purple = DisQ `DisQ` |
| 4. | Darius Kucej | 5000000 | -100000 `DisQ` | 300000 | -100000 | 200000 | -100000 | 0 | -100000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | 100000 | 200000 | -100000 `MVD` | 300000 | -100000 `DisQ` | 300000 | 100000 | 200000 | 200000 | 1000000 | 2000000 | 7000000 | Grey = DNF `DNF` |
| 5. | Samuel Kollar | 5000000 | 300000 | -100000 `DisQ` | 100000 | -100000 `MVD` | 100000 | -100000 `DisQ` | 0 | -100000 `DisQ` | 0 | 0 | 100000 | -100000 `DisQ` | 300000 | -100000 `DisQ` | -200000 `DisQ` | 500000 | -100000 `DisQ` | -100000 `DisQ` | 0 | 800000 | 1200000 | 6200000 |  |
| 6. | Simon Dunco | 5000000 | 0 | -100000 `DisQ` | -100000 | 0 | 0 | -100000 | 300000 | -100000 `MVD` | 200000 | -100000 | -100000 `DisQ` | 0 | 100000 | -100000 `DisQ` | 0 | 200000 | -100000 `MVD` | 300000 | -100000 `MVD` | 600000 | 800000 | 5800000 |  |
| 7. | Natalie Cruz | 5000000 | 0 | -100000 | 100000 | -100000 `DisQ` | -200000 `DisQ` | 0 | -100000 `DisQ` | 100000 | -100000 `DisQ` | 100000 | 0 `SavedMVD` | 0 | -100000 `DisQ` | -100000 `DisQ` | 100000 | 100000 | -100000 `MVD` | 100000 | -100000 `MVD` | 400000 | 0 | 5000000 |  |
| 8. | Charles Csuz | 5000000 | 100000 | 0 | 0 | -100000 `DisQ` | -200000 `DisQ` | 100000 | 100000 | 200000 | 100000 | -100000 `DisQ` | 0 | -100000 | -100000 | 100000 | 100000 | -100000 `DisQ` | -200000 `DisQ` | 0 | -100000 `DisQ` | 200000 | 0 | 5000000 |  |
| 9. | Matthew Stevens | 5000000 | 200000 | -100000 `MVD` | -100000 `DisQ` | -100000 | 0 | -100000 `DisQ` | 100000 | 300000 | -100000 `MVD` | -100000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | 100000 | 200000 | 0 | 0 | -100000 `DisQ` | -200000 `DisQ` | 100000 | -200000 | 4800000 |  |
| 10. | Jodie Higgins | 5000000 | 0 | 500000 | -100000 `DisQ` | 0 | 500000 | -100000 `MVD` | 0 | -100000 `DisQ` | 300000 | -100000 `DisQ` | -200000 `DisQ` | 0 | -100000 `DisQ` | -100000 | 300000 | -100000 `MVD` | 300000 | -200000 `DisQ` | -300000 `DisQ` | 100000 | 600000 | 5600000 |  |
| 11. | Samuel Frinz | 5000000 | 100000 | -100000 `DisQ` | 0 | 300000 | -100000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 100000 | 500000 | -100000 `DisQ` | 0 | 0 | -1000000 `DNF` | -1000000 `DNF` | -100000 `DisQ` | -100000 | 100000 | 0 | -2000000 | 3000000 |  |
| 12. | Mateo Riccu | 5000000 | -100000 `DisQ` | 0 | -100000 `DisQ` | 500000 | -200000 `MVD` | -100000 `DisQ` | 200000 | -100000 `DisQ` | 0 | 0 | -100000 | 0 | 0 | 0 | 0 | -100000 | 0 | -100000 `DisQ` | 100000 | 0 | -100000 | 4900000 |  |
| 13. | Anton Yakushev | 5000000 | -100000 `DisQ` | -200000 `DisQ` | 500000 | -100000 `MVD` | -100000 `DisQ` | 100000 | -100000 `DisQ` | -100000 | -100000 | -100000 | -100000 | 100000 | 100000 | -100000 `SavedMVD` | -100000 `DisQ` | 0 | 0 | -100000 `DisQ` | -100000 | 0 | -600000 | 4400000 |  |
| 14. | Nico Karkels | 5000000 | -100000 `DisQ` | 100000 | -100000 `DisQ` | 0 | 0 | 200000 | -100000 `MVD` | -100000 `DisQ` | -100000 | -100000 | -100000 `DisQ` | -100000 | 0 | -100000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | 0 | -100000 `DisQ` | -100000 | -1100000 | 3900000 |  |
| 15. | Richard Kantorak | 5000000 | 0 | 0 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 0 | -100000 `DisQ` | 0 | 0 | 0 | 0 | -100000 `DisQ` | -1000000 `DNF` | 0 | -100000 `DisQ` | 100000 | -200000 `MVD` | 500000 | -100000 `MVD` | -200000 | -1800000 | 3200000 |  |
| 16. | Elliot Higgins | 5000000 | -100000 | 100000 | 0 | -100000 `DisQ` | 0 | -100000 | 0 | 0 | -100000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 0 | -100000 | -500000 | -2100000 | 2900000 |  |
| 17. | Brychta Gonval | 5000000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -400000 `DisQ` | 0 | -100000 `DisQ` | -100000 | -100000 `DisQ` | -200000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 200000 | -100000 `MVD` | -100000 `DisQ` | -200000 `DisQ` | 100000 | -100000 `DisQ` | -800000 | -3100000 | 1900000 |  |
| 18. | Chris Brownlee | 5000000 | -100000 `DisQ` | -200000 `DisQ` | 0 | -100000 `DisQ` | 100000 | -100000 `DisQ` | -200000 `DisQ` | -100000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -400000 `DisQ` | -100000 | 0 | -100000 `DisQ` | -1000000 | -3500000 | 1500000 |  |
| 19. | - | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | - | 0 | 0 |  |
| 20. | - | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | - | 0 | 0 |  |

### Season 1 — Driver points per race
_sheet rows 24–45_

| B | C | Silverwood | Desert Ring | Stellar Circuit | Copper Mesa | Ares | Cyan City | Mulegé Int. | Castello | White Dunes | Grand Lluvia | Mexico | Seaside GP | Horizon | Velocity | Nexus | The Line | Greenstone | Guanajuato | Lotus | W |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Championship end result: |
| 1 | Samuel Dan | 20 | 14 | 16 | 12 | 16 | 20 | 8 | 20 | 20 | 20 | 14 | 20 | 20 | 20 | 2 | 4 | 14 | 5 | 20 | 285 |
| 2 | Andrew Merimen | 2 | 1 | 3 | 10 | 14 | 16 | 20 | 12 | 3 | - | 6 | 16 | 5 | 8 | 3 | 6 | 12 | 2 | 16 | 155 |
| 3 | Darius Kucej | - | 16 | 2 | 14 | 2 | 6 | - | 4 | - | - | 12 | 14 | 6 | 16 | - | 16 | 10 | 20 | 14 | 152 |
| 4 | John Macak | 6 | 8 | 14 | 1 | - | - | 2 | 3 | 10 | 16 | 16 | 12 | 14 | - | 20 | - | 20 | - | 8 | 150 |
| 5 | Simon Dunco | 5 | - | 1 | 8 | 8 | 2 | 16 | 8 | 14 | 2 | - | 8 | 10 | - | 8 | 14 | 5 | 6 | 5 | 120 |
| 6 | Jodie Higgins | 3 | 20 | - | 4 | 20 | 5 | 3 | - | 16 | - | - | 5 | - | 2 | 16 | 5 | 16 | - | - | 115 |
| 7 | Charles Csuz | 12 | 5 | 6 | - | - | 10 | 10 | 14 | 12 | - | 4 | 1 | 2 | 12 | 10 | - | - | 12 | - | 110 |
| 8 | Natalie Cruz | 8 | 2 | 12 | - | - | 4 | - | 10 | - | 10 | 5 | 3 | - | - | 12 | 10 | 6 | 18 | 6 | 106 |
| 9 | Samuel Kollar | 16 | - | 10 | 3 | 12 | - | 5 | - | 4 | 4 | 10 | - | 16 | - | - | 20 | - | - | 3 | 103 |
| 10 | Matthew Stevens | 14 | 3 | - | 2 | 5 | - | 12 | 16 | 8 | - | 8 | - | - | 10 | 14 | 8 | 3 | - | - | 103 |
| 11 | Mateo Riccu | - | 6 | - | 20 | 1 | - | 14 | - | 5 | 6 | 1 | 6 | 4 | 6 | 6 | 2 | 8 | - | 10 | 95 |
| 12 | Samuel Frinz | 10 | - | 8 | 16 | - | 3 | - | - | - | 12 | 20 | - | 3 | 3 | DNF `DNF` | DNF `DNF` | - | 1 | 12 | 88 |
| 13 | Anton Yakushev | - | - | 20 | 6 | - | 12 | - | 2 | 2 | 1 | 2 | 10 | 12 | 1 | - | 3 | 4 | - | 2 | 77 |
| 14 | Nico Karkels | - | 12 | - | 5 | 3 | 14 | 6 | - | 1 | 14 | - | 2 | 8 | - | 4 | - | - | 3 | - | 72 |
| 15 | Richard Kantorak | 4 | 4 | - | - | - | 8 | - | 5 | 6 | 3 | 3 | - | DNF `DNF` | 4 | - | 12 | 1 | 8 | 4 | 62 |
| 16 | Elliot Higgins | 1 | 10 | 4 | - | 4 | 1 | 4 | 6 | - | 8 | - | - | - | 5 | - | - | - | 4 | 1 | 48 |
| 17 | Brychta Gonval | - | - | - | - | 6 | - | 1 | - | - | 5 | - | - | - | 14 | 5 | - | - | 14 | - | 45 |
| 18 | Chris Brownlee | - | - | 5 | - | 10 | - | - | 1 | - | - | - | 4 | - | - | - | - | 2 | 10 | - | 32 |
| - | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | - |
| - | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | - |

### Season 1 — Constructor standings
_sheet rows 47–57_

| Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: |
|---|---|---|---|---|
| 1 | CycloneFox Motorsport | 285 `SavedMVD` | 155 `SavedMVD` | 440 `SavedMVD` |
| 2 | Velocity Racing | 152 `SavedMVD` | 77 `SavedMVD` | 229 `SavedMVD` |
| 3 | McLaren | 103 `SavedMVD` | 103 `SavedMVD` | 206 `SavedMVD` |
| 4 | Everest Motorsport | 150 `SavedMVD` | 45 `SavedMVD` | 195 `SavedMVD` |
| 5 | Ferrari | 106 `SavedMVD` | 88 `SavedMVD` | 194 `SavedMVD` |
| 6 | Alpha Tauri | 120 `SavedMVD` | 62 `SavedMVD` | 182 `SavedMVD` |
| 7 | Raven Racing | 95 `SavedMVD` | 72 `SavedMVD` | 167 `SavedMVD` |
| 8 | Stellaris | 115 `SavedMVD` | 48 `SavedMVD` | 163 `SavedMVD` |
| 9 | RedBull Racing | 110 `SavedMVD` | 32 `SavedMVD` | 142 `SavedMVD` |
| 10 | - | - `SavedMVD` | - `SavedMVD` | 0 `SavedMVD` |


## Season 2

> Source grid: 57 rows x 28 cols - 3 block(s).
>
> Colour legend for this season: **D9EAD3** = `SavedMVD`, **FFF2CC** = `MVD`, **D5A6BD** = `DNQ`, **B7B7B7** = `DNF`

### Season 2 — Driver values & earnings
_sheet rows 1–21_

| Rank: | Driver: | Starting value: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Championship end result: | Earnings: | Total value: | AB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Samuel Dan | 15600000 | 0 | 0 | 200000 | 100000 | -200000 `MVD` | 0 | 0 | 0 | -100000 | -100000 `DNQ` | -200000 `DNQ` | -300000 `DNQ` | 100000 | -100000 `DNQ` | -200000 `DNQ` | 500000 | 0 `SavedMVD` | -100000 `DNQ` | 300000 | 600000 | 500000 | 16100000 | Green = SavedMVD `SavedMVD` |
| 2 | John Macak | 9100000 | 100000 | 500000 | -200000 `MVD` | -100000 `DNQ` | 300000 | -100000 `MVD` | 0 | -100000 `DNQ` | 300000 | 300000 | 100000 | -100000 `DNQ` | 0 | 0 | 0 | 300000 | 500000 | -100000 `DNQ` | 0 | 3000000 | 4700000 | 13800000 | Yellow = MVD `MVD` |
| 5 | Andrew Merimen | 8400000 | 500000 | 300000 | 0 `SavedMVD` | 100000 | -100000 `MVD` | -100000 `DNQ` | -200000 `DNQ` | 200000 | 100000 | 100000 | -100000 `DNQ` | -200000 `DNQ` | 200000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 0 | -1000000 `DNF` | 1000000 | 600000 | 9000000 | Purple = DNQ `DNQ` |
| 4 | Darius Kucej | 7000000 | 0 | 0 | 0 | -100000 `DNQ` | 200000 | -100000 `DNQ` | 300000 | -100000 `DNQ` | -200000 `DNQ` | 0 | 300000 | 100000 | -100000 `MVD` | -100000 `DNQ` | 100000 | 200000 | 100000 | 300000 | 100000 | 2000000 | 3000000 | 10000000 | Grey = DNF `DNF` |
| 8 | Samuel Kollar | 6200000 | 0 | -100000 `DNQ` | 0 | 0 | 500000 | 100000 | -100000 | 0 | 0 | 0 | -100000 | 0 | -100000 `DNQ` | -200000 `DNQ` | -300000 `DNQ` | -400000 `DNQ` | -400000 `DNQ` | -400000 `DNQ` | 0 | 0 | -1500000 | 4700000 |  |
| 11 | Simon Dunco | 5800000 | 100000 | -100000 `DNQ` | -200000 `DNQ` | 0 | -100000 | -100000 `DNQ` | 500000 | 0 `SavedMVD` | -100000 | -100000 `DNQ` | -200000 `DNQ` | 100000 | -100000 `DNQ` | -200000 `DNQ` | -300000 `DNQ` | 0 | -100000 | -100000 `DNQ` | -200000 `DNQ` | -800000 | -2000000 | 3800000 | End result pay EQ |
| 12 | Nathalie Cruz | 5400000 | -100000 `DNQ` | -200000 `DNQ` | 500000 | -100000 | -100000 `DNQ` | -100000 | 200000 | -100000 `MVD` | -100000 `DNQ` | -200000 `DNQ` | 0 | 300000 | -100000 `MVD` | -100000 `DNQ` | -200000 `DNQ` | -300000 `DNQ` | -400000 `DNQ` | -400000 `DNQ` | 0 | -500000 | -2000000 | 3400000 | minimum = 100k |
| 7 | Charles Csuz | 5000000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -200000 `DNQ` | -300000 `DNQ` | 0 | -100000 `DNQ` | 100000 | -100000 `MVD` | 100000 | 0 | 200000 | -100000 `DNQ` | 500000 | 200000 | -100000 `MVD` | -100000 `DNQ` | 200000 | -100000 `DNQ` | 300000 | 300000 | 5300000 |  |
| 9 | Matthew Stevens | 4700000 | -100000 `DNQ` | 200000 | -100000 `DNQ` | -200000 `DNQ` | 100000 | -100000 `DNQ` | -200000 `DNQ` | -300000 `DNQ` | 100000 | 500000 | -100000 `DNQ` | -200000 `DNQ` | -300000 `DNQ` | 0 | -100000 | 0 | -100000 `DNQ` | -100000 | 300000 | 0 | -700000 | 4000000 |  |
| 3 | Jodie Higgins | 5500000 | 300000 | 100000 | 100000 | -200000 `MVD` | 0 | 500000 | -100000 `DNQ` | 500000 | -100000 `DNQ` | -200000 `DNQ` | 0 | 0 | 0 | 300000 | -100000 `MVD` | -100000 | -100000 `DNQ` | 500000 | 500000 | 5000000 | 6900000 | 12400000 |  |
| 18 | Samuel Frinz | 3000000 | -100000 `DNQ` | -200000 `DNQ` | -300000 `DNQ` | 0 | -100000 `DNQ` | 100000 | -100000 `DNQ` | -200000 `DNQ` | -300000 `DNQ` | -100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 0 | 0 | -100000 | 0 | -1000000 `DNF` | 0 | -2600000 | 400000 |  |
| 6 | Mateo Riccu | 4900000 | -100000 | -100000 `DNQ` | -200000 `DNQ` | 0 | -100000 `DNQ` | -200000 `DNQ` | 0 | 300000 | -100000 `MVD` | 0 | 0 | -100000 `DNQ` | 500000 | -100000 `DNQ` | 500000 | 100000 | 100000 | 0 | 0 | 400000 | 900000 | 5800000 |  |
| 13 | Anton Yakushev | 4400000 | 0 | -100000 `DNQ` | -200000 `DNQ` | -300000 `DNQ` | -400000 `DNQ` | -400000 `DNQ` | 100000 | -100000 `DNQ` | -200000 `DNQ` | 200000 | 200000 | 500000 | -100000 | 0 | 0 | 100000 | 0 | -100000 `DNQ` | -200000 `DNQ` | 0 | -1000000 | 3400000 |  |
| 15 | Nicolas Karkels | 3900000 | -100000 `DNQ` | -100000 | 0 | 0 | -100000 `DNQ` | 200000 | -100000 `MVD` | 100000 | 0 | -100000 `DNQ` | -200000 `DNQ` | 0 | -100000 | 100000 | -100000 `DNQ` | -200000 `DNQ` | -300000 `DNQ` | 0 | -100000 `DNQ` | 0 | -1100000 | 2800000 |  |
| 16 | Richard Kantorak | 3200000 | 0 | 0 | -100000 | 200000 | -100000 `DNQ` | -100000 | -100000 `DNQ` | -200000 `DNQ` | 0 | -100000 | -100000 | -100000 `DNQ` | 0 | -100000 | -100000 `DNQ` | -100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -1200000 | 2000000 |  |
| 14 | Elliot Higgins | 2900000 | -100000 | 0 | 0 | 300000 | 100000 | 0 | 0 | -100000 | -100000 `DNQ` | 0 | 100000 | -100000 `MVD` | -100000 `DNQ` | -100000 | 300000 | -100000 `DNQ` | 0 | -100000 | -100000 `DNQ` | 200000 | 100000 | 3000000 |  |
| 17 | Brychta Gonval | 1900000 | 200000 | 100000 | -100000 `DNQ` | -200000 `DNQ` | 0 | -100000 `DNQ` | -100000 | 0 | 500000 | -100000 `MVD` | -100000 `DNQ` | -100000 | 100000 | -100000 `DNQ` | -200000 `DNQ` | -300000 `DNQ` | 200000 | 100000 | -100000 `MVD` | 200000 | -100000 | 1800000 |  |
| 19 | Chris Brownlee | 1500000 | -100000 `DNQ` | -200000 `DNQ` | -300000 `DNQ` | -400000 `DNQ` | 0 | -100000 `DNQ` | -200000 `DNQ` | 0 | -100000 `DNQ` | -200000 `DNQ` | 0 | -100000 `DNQ` | 300000 | -100000 `MVD` | -100000 | -100000 `DNQ` | 0 | 100000 | 100000 | 0 | -1500000 | 0 |  |
| 10 | Eric Villenueve | 3000000 | -100000 `DNQ` | -100000 | 300000 | 500000 | -100000 `MVD` | 300000 | -100000 `DNQ` | -200000 `DNQ` | -300000 `DNQ` | -400000 `DNQ` | 500000 | -200000 `MVD` | -100000 `DNQ` | 100000 | 100000 | -100000 `MVD` | 300000 | -100000 `DNQ` | -200000 `DNQ` | 800000 | 900000 | 3900000 |  |
| 20 | Damian Walker | 3000000 | -100000 `DNQ` | -200000 `DNQ` | 100000 | -100000 | -100000 `DNQ` | 0 | 100000 | -100000 `DNQ` | 200000 | -100000 `DNQ` | -200000 `DNQ` | -300000 `DNQ` | -400000 `DNQ` | 200000 | -100000 `DNQ` | -200000 `DNQ` | -300000 `DNQ` | -400000 `DNQ` | -400000 `DNQ` | -1000000 | -3400000 | -400000 |  |

### Season 2 — Driver points per race
_sheet rows 24–45_

| B | C | Vermilion | Stellar | White Dunes | Mulegé Int. | ZeroOne | Horizon | Silverwood | Aurora Bay | Castello | Grand Lluvia | Mexico-Aire | Aairen City | Greenstone | Ares | Guanajuato | Lotus | Desert Ring | Velocity | The Line | W | Y | AB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Championship points: | Fastest lap points: | 1st place |
| 1 | Jodie Higgins | 16 | 10 | 10 | 1 | 6 | 20 | - | 20 | - | - | 6 | 6 | 4 | 16 | 4 | 2 | - | 20 | 20 | 162 | 1 | 2nd place |
| 2 | John Macak | 12 | 20 | 1 | - | 16 | 4 | 4 | - | 16 | 16 | 10 | - | 8 | 4 | 6 | 16 | 20 | - | 5 | 158 |  | 3rd place |
| 3 | Darius Kucej | 3 | 4 | 3 | - | 14 | - | 16 | - | - | 3 | 16 | 12 | 5 | - | 10 | 14 | 10 | 16 | 10 | 136 |  | Fastest lap |
| 4 | Andrew Merimen | 20 | 16 | 4 | 10 | 4 | - | - | 14 | 12 | 12 | - | - | 14 | - | 5 | - | 8 | 6 | DNF `DNF` | 126 | 1 | Grey = DNF `DNF` |
| 5 | Eric Villenueve | - | 1 | 16 | 20 | 3 | 16 | - | - | - | - | 20 | 1 | - | 10 | 12 | 5 | 16 | - | - | 120 |  |  |
| 6 | Samuel Dan | 6 | 8 | 14 | 12 | 1 | 3 | 8 | 8 | 1 | - | - | - | 12 | - | - | 20 | 5 | - | 14 | 119 | 7 |  |
| 7 | Mateo Riccu | 2 | - | - | 3 | - | - | 5 | 16 | 4 | 5 | 3 | - | 20 | - | 20 | 12 | 12 | 8 | 6 | 116 |  |  |
| 8 | Charles Csuz | - | 3 | - | - | - | 8 | - | 10 | 5 | 10 | 8 | 14 | - | 20 | 14 | 6 | - | 14 | - | 112 |  |  |
| 9 | Brychta Gonval | 14 | 12 | - | - | 5 | - | 1 | 6 | 20 | 8 | - | 2 | 10 | - | - | - | 14 | 5 | 4 | 101 |  |  |
| 10 | Elliot Higgins | 1 | 6 | 6 | 16 | 12 | 6 | 6 | 2 | - | 4 | 12 | 5 | - | 1 | 16 | - | 3 | 1 | - | 97 |  |  |
| 11 | Anton Yakushev | 5 | - | - | - | - | - | 12 | - | - | 14 | 14 | 20 | 2 | 5 | 8 | 10 | 6 | - | - | 96 |  |  |
| 12 | Matthew Stevens | - | 14 | - | - | 10 | - | - | - | 10 | 20 | - | - | - | 6 | 1 | 4 | - | 2 | 16 | 83 |  |  |
| 13 | Samuel Kollar | 8 | - | 8 | 4 | 20 | 12 | 2 | 3 | 3 | 6 | 2 | 4 | - | - | - | - | - | - | 8 | 81 | 1 |  |
| 14 | Nicolas Karkels | - | 2 | 5 | 5 | - | 14 | 3 | 12 | 8 | - | - | 8 | 1 | 12 | - | - | - | 3 | - | 74 | 1 |  |
| 15 | Chris Brownlee | - | - | - | - | 8 | - | - | 4 | - | - | 4 | - | 16 | 8 | 2 | - | 4 | 12 | 12 | 72 | 2 |  |
| 16 | Nathalie Cruz | - | - | 20 | 2 | - | 2 | 14 | 5 | - | - | 5 | 16 | 3 | - | - | - | - | - | 3 | 71 | 1 |  |
| 17 | Simon Dunco | 10 | - | - | 6 | 2 | - | 20 | 1 | 2 | - | - | 10 | - | - | - | 3 | 2 | - | - | 58 | 2 |  |
| 18 | Damian Walker | - | - | 12 | - | - | 5 | 10 | - | 14 | - | - | - | - | 14 | - | - | - | - | - | 55 |  |  |
| 19 | Richard Kantorak | 4 | 5 | 2 | 14 | - | 1 | - | - | 6 | 2 | 1 | - | 6 | 2 | - | 1 | - | 5 | - | 50 | 1 |  |
| 20 | Samuel Frinz | - | - | - | 8 | - | 10 | - | - | - | 1 | - | 3 | - | 3 | 3 | 8 | 1 | 4 | DNF `DNF` | 43 | 2 |  |

### Season 2 — Constructor standings
_sheet rows 47–57_

| Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: |
|---|---|---|---|---|
| 1 | Everest Motorsport | 158 `SavedMVD` | 97 `SavedMVD` | 255 `SavedMVD` |
| 2 | CycloneFox Motorsport | 119 `SavedMVD` | 126 `SavedMVD` | 245 `SavedMVD` |
| 3 | Stellaris | 162 `SavedMVD` | 72 `SavedMVD` | 234 `SavedMVD` |
| 4 | Velocity Racing | 136 `SavedMVD` | 96 `SavedMVD` | 232 `SavedMVD` |
| 5 | RedBull Racing | 112 `SavedMVD` | 101 `SavedMVD` | 213 `SavedMVD` |
| 6 | Raven Racing | 116 `SavedMVD` | 74 `SavedMVD` | 190 `SavedMVD` |
| 7 | Endstone Automotive | 120 `SavedMVD` | 55 `SavedMVD` | 175 `SavedMVD` |
| 8 | McLaren | 81 `SavedMVD` | 83 `SavedMVD` | 164 `SavedMVD` |
| 9 | Ferrari | 71 `SavedMVD` | 43 `SavedMVD` | 114 `SavedMVD` |
| 10 | PulseX | 58 `SavedMVD` | 50 `SavedMVD` | 108 `SavedMVD` |


## Season 3

> Source grid: 57 rows x 29 cols - 3 block(s).
>
> Colour legend for this season: **D9EAD3** = `SavedMVD`, **FFF2CC** = `MVD`, **D5A6BD** = `DisQ`, **B7B7B7** = `DNF`

### Season 3 — Driver values & earnings
_sheet rows 1–21_

| Rank: | Driver: | Starting value: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Championship end result: | Earnings: | Total value: | AC |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 | Samuel Dan | 16100000 | -100000 | -100000 | 500000 | 0 `SavedMVD` | -100000 `DisQ` | -1000000 `DNF` | -100000 `DisQ` | -100000 | -100000 | -100000 `DisQ` | -200000 `DisQ` | 0 `SavedMVD` | -100000 | -100000 | -1000000 `DNF` | -100000 | 0 | -100000 | -100000 | -100000 | -3000000 | -6000000 | 10100000 | Green = SavedMVD `SavedMVD` |
| 2 | John Macak | 13800000 | 100000 | -100000 `MVD` | 0 | 100000 | 500000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -400000 `DisQ` | -400000 `DisQ` | -400000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -400000 `DisQ` | 200000 | -100000 | -2400000 | 11400000 | Yellow = MVD `MVD` |
| 7 | Andrew Merimen | 9000000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -400000 `DisQ` | -400000 `DisQ` | 0 | 0 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | 0 | 200000 | 100000 | 100000 | 100000 | -100000 `MVD` | 0 | 0 | -1900000 | 7100000 | Purple = DisQ `DisQ` |
| 6 | Darius Kucej | 10000000 | -100000 `DisQ` | 100000 | 0 | -100000 | 0 | 0 | -100000 | -100000 `DisQ` | -200000 `DisQ` | 0 | -100000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -400000 `DisQ` | 200000 | -100000 `MVD` | 0 | 500000 | -100000 `MVD` | 200000 | -900000 | 9100000 | Grey = DNF `DNF` |
| 16 | Samuel Kollar | 4700000 | -100000 `DisQ` | 500000 | 100000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -400000 `DisQ` | -400000 `DisQ` | -400000 `DisQ` | -400000 `DisQ` | 100000 | -100000 `DisQ` | 0 | 0 | 0 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -400000 `DisQ` | -400000 `DisQ` | 0 | -3100000 | 1600000 |  |
| 19 | Simon Dunco | 3800000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -400000 `DisQ` | -400000 `DisQ` | 0 | 0 | 100000 | 0 | 100000 | -100000 `MVD` | 0 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -100000 | -1000000 `DNF` | 0 | -100000 `DisQ` | -200000 `DisQ` | 0 | -3300000 | 500000 | End result pay EQ |
| 10 | Nathalie Cruz | 3400000 | -100000 `DisQ` | 100000 | -100000 | 0 | 0 | 100000 | -100000 `DisQ` | 200000 | -100000 `MVD` | -100000 `DisQ` | 100000 | 0 | -100000 | -100000 `DisQ` | 500000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 0 | 100000 | 300000 | 100000 | 3500000 | in debt |
| 5 | Charles Csuz | 5300000 | 0 | 0 | 300000 | -100000 `DisQ` | -100000 | -100000 `DisQ` | 100000 | 500000 | 300000 | -100000 `MVD` | 300000 | -100000 `DisQ` | 500000 | 300000 | -100000 `DisQ` | 0 | 200000 | -100000 `MVD` | 100000 | -100000 | 3000000 | 4800000 | 10100000 |  |
| 11 | Matthew Stevens | 4000000 | 0 | 200000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -400000 `DisQ` | -400000 `DisQ` | 100000 | -100000 `MVD` | 200000 | -100000 `DisQ` | 500000 | -100000 `MVD` | 200000 | -100000 | -100000 `DisQ` | -200000 `DisQ` | 200000 | -100000 `DisQ` | -200000 `DisQ` | 200000 | -800000 | 3200000 |  |
| 1 | Jodie Higgins | 12400000 | 0 | -100000 `DisQ` | 200000 | -100000 `MVD` | 100000 | 100000 | -100000 `MVD` | 0 | 200000 | -200000 `MVD` | 500000 | 100000 | 100000 | -100000 `MVD` | -100000 `DisQ` | 0 | 0 | 0 | 100000 | 0 | 2000000 | 2700000 | 15100000 |  |
| 18 | Samuel Frinz | 400000 | 100000 | 0 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -400000 `DisQ` | 0 | 0 | 0 | 500000 | -100000 `DisQ` | -200000 `DisQ` | 0 | -100000 `DisQ` | 0 | 100000 | 300000 | 500000 | -100000 `MVD` | -100000 `DisQ` | 400000 | 300000 | 700000 |  |
| 12 | Ramon Pooken | 3000000 | 0 | 0 | -100000 `DisQ` | 0 | -100000 | 0 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 0 | 200000 | 300000 | -100000 `DisQ` | 0 | -100000 `DisQ` | 0 | 0 | -100000 `DisQ` | 0 | 100000 | 0 | -500000 | 2500000 |  |
| 9 | Anton Yakushev | 3400000 | 300000 | -100000 | 0 | 200000 | 100000 | 500000 | 300000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -400000 `DisQ` | 0 | 300000 | -100000 `DisQ` | 100000 | -100000 `DisQ` | -200000 `DisQ` | 100000 | -100000 `MVD` | -100000 `DisQ` | 600000 | 800000 | 4200000 |  |
| 15 | Nicolas Karkels | 2800000 | -100000 `DisQ` | 0 | 0 | 100000 | -100000 `MVD` | -100000 `DisQ` | 100000 | -100000 `DisQ` | -200000 `DisQ` | 100000 | -100000 `DisQ` | 100000 | 0 `SavedMVD` | -100000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | -100000 | -100000 `DisQ` | -200000 `DisQ` | 0 | -1100000 | 1700000 |  |
| 20 | Richard Kantorak | 2000000 | 0 | -100000 `DisQ` | 0 | 0 | 0 | -100000 `DisQ` | -100000 | -100000 `DisQ` | -200000 `DisQ` | 0 | 0 | -1000000 `DNF` | -100000 `DisQ` | -100000 | 0 | 0 | -1000000 `DNF` | -100000 `DisQ` | -1000000 `DNF` | -100000 `DisQ` | 0 | -4000000 | -2000000 |  |
| 8 | Elliot HIggins | 3000000 | -100000 `DisQ` | 300000 | -100000 `DisQ` | 0 | 0 | 200000 | 500000 | 0 | -100000 | -100000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | 500000 | -100000 `DisQ` | 300000 | -100000 `MVD` | 0 | -100000 `DisQ` | 500000 | 800000 | 2100000 | 5100000 |  |
| 3 | Mark Gemers | 3000000 | 500000 | -100000 `DisQ` | 100000 | 500000 | 300000 | -100000 `MVD` | 0 | 0 | 100000 | 300000 | -200000 `MVD` | -100000 `DisQ` | 200000 | -100000 `DisQ` | 100000 | 0 | 500000 | 300000 | 200000 | -100000 `DisQ` | 5000000 | 7400000 | 10400000 |  |
| 13 | Chris Brownlee | 0 | -100000 `DisQ` | -200000 `DisQ` | 0 | 300000 | 200000 | 300000 | -100000 `DisQ` | 0 | 0 | -100000 | -100000 `DisQ` | 200000 | -100000 `DisQ` | 100000 | 300000 | 500000 | 100000 | -100000 `DisQ` | 300000 | -100000 `DisQ` | 1000000 | 2400000 | 2400000 |  |
| 14 | Eric Villenueve | 3900000 | -100000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -400000 `DisQ` | -400000 `DisQ` | 200000 | -100000 | 500000 | -100000 `MVD` | -100000 `DisQ` | 0 | 100000 | 0 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -400000 `DisQ` | -400000 `DisQ` | 300000 | 0 | -2100000 | 1800000 |  |
| 17 | Vitek Vincl | 3000000 | 200000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -400000 `DisQ` | -100000 | -100000 `DisQ` | 300000 | 100000 | -100000 `DisQ` | 0 | -100000 `DisQ` | 0 | 100000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -400000 `DisQ` | -400000 `DisQ` | 0 | 0 | -2100000 | 900000 |  |

### Season 3 — Driver points per race
_sheet rows 24–45_

| B | C | Vermilion | Mulege Int | White Dunes | Ares | Aairen City | Castello | Stellar | ZeroOne | Horizon | Grand Lluvia | Mexico-Aire | Aurora bay | Badlands | Silverwood | Greenstone | Velocity | The Line | Guanajuato | Sahara | Lotus | X | Z | AA | AC |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Championship end result: | Fastest lap points: |  |  |
| 1 | Mark Gemers | 20 | - | 10 | 20 | 16 | 8 | 6 | 5 | 12 | 16 | 1 | - | 14 | - | 12 | 6 | 20 | 16 | 14 | 4 | 200 |  |  | 1st place |
| 2 | Charles Csuz | 6 | 5 | 16 | - | 1 | - | 12 | 20 | 16 | 8 | 16 | - | 20 | 16 | - | 3 | 14 | 5 | 12 | 2 | 174 | 2 |  | 2nd place |
| 3 | Jodie Higgins | 8 | - | 14 | 4 | 10 | 12 | 5 | 3 | 14 | 1 | 20 | 10 | 12 | 3 | - | 8 | 5 | 6 | 10 | 8 | 155 | 2 |  | 3rd place |
| 4 | Chris Brownlee | - | - | 4 | 16 | 14 | 16 | - | 8 | 3 | 2 | - | 14 | - | 12 | 16 | 20 | 12 | - | 16 | - | 154 | 1 |  | Fastest lap |
| 5 | Elliot HIggins | - | 16 | - | 8 | 5 | 14 | 20 | 6 | 2 | - | 6 | - | - | 20 | - | 16 | 4 | 8 | - | 20 | 147 | 2 | < team had more wins/podiums than team with equal points = +1 point | Grey = DNF `DNF` |
| 6 | Anton Yakushev | 16 | 2 | 3 | 14 | 12 | 20 | 16 | - | - | - | - | 8 | 16 | - | 10 | - | - | 10 | 5 | - | 132 |  |  |  |
| 7 | Samuel Frinz | 12 | 8 | - | - | - | - | 8 | 4 | 8 | 20 | - | - | 6 | - | 5 | 12 | 16 | 20 | 3 | - | 127 | 5 |  |  |
| 8 | Nathalie Cruz | - | 10 | 1 | 5 | 6 | 10 | - | 14 | 4 | - | 12 | 3 | 2 | - | 20 | - | - | - | 6 | 12 | 105 |  |  |  |
| 9 | Matthew Stevens | 3 | 14 | - | - | - | - | - | 10 | 5 | 14 | - | 20 | 5 | 14 | 2 | - | - | 14 | - | - | 101 |  |  |  |
| 10 | Darius Kucej | - | 12 | 6 | 2 | 3 | 4 | 1 | - | - | 5 | 2 | - | - | - | - | 14 | 8 | 3 | 20 | 5 | 86 | 1 |  |  |
| 11 | Ramon Pooken | 4 | 4 | - | 3 | 2 | 3 | - | - | - | 4 | 14 | 16 | - | 4 | - | 4 | 6 | - | 8 | 10 | 82 |  |  |  |
| 12 | Eric Villenueve | 2 | - | - | - | - | - | 14 | 2 | 20 | 6 | - | 5 | 10 | 6 | - | - | - | - | - | 16 | 81 |  |  |  |
| 13 | Andrew Merimen | - | - | - | - | - | 6 | 4 | - | - | - | 5 | - | - | 8 | 14 | 10 | 10 | 12 | 4 | 6 | 79 |  |  |  |
| 14 | John Macak | 10 | 3 | 2 | 10 | 20 | - | - | - | - | - | - | 4 | - | - | 8 | - | - | - | - | 14 | 72 | 1 |  |  |
| 15 | Nicolas Karkels | - | 6 | 5 | 12 | 4 | - | 10 | - | - | 10 | - | 12 | 3 | - | 6 | - | - | 2 | - | - | 71 | 1 |  |  |
| 16 | Vitek Vincl | 14 | - | - | - | - | 2 | - | 16 | 10 | - | 4 | - | 8 | 10 | - | - | - | - | - | 3 | 67 |  |  |  |
| 17 | Samuel Kollar | - | 20 | 12 | - | - | - | - | - | - | - | 10 | - | 4 | 5 | 3 | - | - | - | - | - | 54 |  |  |  |
| 18 | Simon Dunco | - | - | - | - | - | 5 | 3 | 12 | 6 | 12 | 3 | 6 | - | - | - | 2 | DNF `DNF` | 4 | - | - | 53 |  |  |  |
| 19 | Richard Kantorak | 5 | - | 8 | 6 | 8 | - | 2 | - | - | 3 | 8 | DNF `DNF` | - | 2 | 4 | 5 | DNF `DNF` | - | DNF `DNF` | - | 52 | 1 |  |  |
| 20 | Samuel Dan | 1 | 1 | 20 | 1 | - | DNF `DNF` | - | 1 | 1 | - | - | 2 | 1 | 1 | DNF `DNF` | 1 | 3 | 1 | 2 | 1 | 42 | 5 |  |  |

### Season 3 — Constructor standings
_sheet rows 47–57_

| Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: |
|---|---|---|---|---|
| 1 | Stellaris | 155 `SavedMVD` | 154 `SavedMVD` | 309 `SavedMVD` |
| 2 | McLaren | 101 `SavedMVD` | 200 `SavedMVD` | 301 `SavedMVD` |
| 3 | Raven Racing | 174 `SavedMVD` | 82 `SavedMVD` | 256 `SavedMVD` |
| 4 | Ferrari | 105 `SavedMVD` | 127 `SavedMVD` | 232 `SavedMVD` |
| 5 | Everest Motorsport | 72 `SavedMVD` | 147 `SavedMVD` | 219 `SavedMVD` |
| 6 | Velocity Racing | 86 `SavedMVD` | 132 `SavedMVD` | 218 `SavedMVD` |
| 7 | Endstone Automotive | 81 `SavedMVD` | 67 `SavedMVD` | 148 `SavedMVD` |
| 8 | RedBull Racing | 71 `SavedMVD` | 54 `SavedMVD` | 125 `SavedMVD` |
| 9 | CycloneFox Motorsport | 42 `SavedMVD` | 79 `SavedMVD` | 121 `SavedMVD` |
| 10 | PulseX | 53 `SavedMVD` | 52 `SavedMVD` | 105 `SavedMVD` |


## Season 4

> Source grid: 62 rows x 30 cols - 3 block(s).
>
> Colour legend for this season: **D9EAD3** = `SavedMVD`, **FFF2CC** = `MVD`, **D5A6BD** = `DisQ`, **B7B7B7** = `DNF`, **E06666** = `Penalty`

### Season 4 — Driver values & earnings
_sheet rows 1–23_

| Rank: | Driver: | Starting value: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Championship end result: | Earnings: | Total value: | AD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Jodie Higgins `Penalty` | 15100000 | 0 | 500000 | 500000 | 300000 | -100000 `DisQ` | 0 | 100000 | 100000 | 100000 | 500000 | -100000 `DisQ` | 300000 | -100000 `DisQ` | -200000 `DisQ` | 200000 | -100000 `MVD` | 0 | 300000 | 500000 | 500000 | -100000 `DisQ` | 5000000 | 8200000 | 23300000 `Penalty` | Green = SavedMVD `SavedMVD` |
| 2 | Charles Csuz `Penalty` | 10100000 | -100000 | 0 | -100000 | 100000 | -100000 `MVD` | 0 | 200000 | -100000 `MVD` | -100000 `DisQ` | 300000 | -100000 `DisQ` | 500000 | 0 `SavedMVD` | -100000 `DisQ` | 500000 | 100000 | -100000 `DisQ` | 200000 | -100000 `MVD` | 0 | 300000 | 3000000 | 4300000 | 14400000 `Penalty` | Yellow = MVD `MVD` |
| 3 | Mark Gemers `Penalty` | 10400000 | 100000 | 100000 | -100000 `DisQ` | 100000 | 0 | 100000 | 300000 | -100000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 500000 | 500000 | 100000 | -100000 `DisQ` | 0 | -100000 `DisQ` | 100000 | -100000 `MVD` | -100000 `DisQ` | 2000000 | 2700000 | 13100000 `Penalty` | Purple = DisQ `DisQ` |
| 4 `Penalty` | John Macak `Penalty` | 11400000 | -100000 `DisQ` | -200000 `DisQ` | 0 | -100000 `DisQ` | 100000 | -100000 `DisQ` | -100000 | 500000 | -100000 `DisQ` | -200000 `DisQ` | 200000 | -100000 `MVD` | -100000 | -100000 `DisQ` | 0 | 0 | 200000 | -100000 `MVD` | 0 | 100000 | 500000 | 600000 | 900000 | 12300000 `Penalty` | Grey = DNF `DNF` |
| 5 `Penalty` | Samuel Dan `Penalty` | 10100000 | 500000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | -100000 | 200000 | -100000 `DisQ` | 0 | 100000 | -100000 `DisQ` | 200000 | -100000 `DisQ` | 500000 | 100000 | -100000 `DisQ` | -200000 `DisQ` | 200000 | 100000 | 1000000 | 1300000 | 11400000 `Penalty` |  |
| 6 `Penalty` | Darius Kucej `Penalty` | 9100000 | 0 | 300000 | -100000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 100000 | 0 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -300000 `DisQ` | 300000 | 100000 | -100000 `MVD` | -100000 `DisQ` | -200000 `DisQ` | -100000 | -100000 `DisQ` | 100000 | 0 | -1300000 | 7800000 `Penalty` | End result pay EQ |
| 7 `Penalty` | Andrew Merimen `Penalty` | 7100000 | 0 | 200000 | 200000 | -100000 `DisQ` | -100000 `DisQ` | -200000 `DisQ` | 500000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 100000 | -100000 `DisQ` | 300000 | 100000 | -100000 `DisQ` | -200000 `DisQ` | 500000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 0 | 400000 | 300000 | 7400000 `Penalty` | minimum = 100k |
| 8 `Penalty` | Elliot Higgins `Penalty` | 5100000 | 100000 | -100000 `MVD` | -100000 `DisQ` | 0 | 500000 | -100000 `MVD` | 0 | 0 | -100000 `DisQ` | 0 | 100000 | -100000 | 200000 | 0 `SavedMVD` | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 100000 | -100000 `DisQ` | -200000 `DisQ` | 0 | 300000 | -100000 | 5000000 `Penalty` |  |
| 9 `Penalty` | Mattew Stevens `Penalty` | 3200000 | 300000 | 0 `SavedMVD` | -100000 `DisQ` | 200000 | -100000 `DisQ` | 100000 | -100000 `MVD` | -100000 `DisQ` | -200000 `DisQ` | 0 | -100000 `DisQ` | 100000 | -100000 `DisQ` | -200000 `DisQ` | 300000 | 200000 | -100000 `DisQ` | 0 | 100000 | -100000 `DisQ` | 200000 | 800000 | 1100000 | 4300000 `Penalty` |  |
| 10 `Penalty` | Anton Yakushev `Penalty` | 4200000 | 200000 | -200000 `MVD` | 300000 | -100000 | 300000 | -100000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 100000 | -100000 `DisQ` | 0 | -100000 `DisQ` | -100000 | 0 | 300000 | -100000 `DisQ` | 0 | -100000 `DisQ` | 0 | -100000 `DisQ` | 200000 | -200000 | 4000000 `Penalty` |  |
| 14 `Penalty` | Ramon Pooken `Penalty` | 2500000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -300000 `DisQ` | 200000 | -100000 `MVD` | -100000 | 0 | -100000 `DisQ` | 200000 | -100000 `MVD` | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 0 | 0 | -100000 `DisQ` | -200000 `DisQ` | 200000 | -100000 `DisQ` | -200000 `DisQ` | 0 | -1900000 | 600000 `Penalty` |  |
| 11 `Penalty` | Chris Brownlee `Penalty` | 2400000 | -100000 `DisQ` | 0 | -100000 `DisQ` | 500000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -300000 `DisQ` | 0 | 0 | 500000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -100000 | 100000 | 300000 | 0 `SavedMVD` | -100000 `DisQ` | 100000 | -100000 `DisQ` | 200000 | -300000 | 2100000 `Penalty` |  |
| 12 `Penalty` | Samuel Derrxe `Penalty` | 3000000 | -100000 `DisQ` | -200000 `DisQ` | 0 | -100000 `DisQ` | -100000 `DisQ` | 300000 | -100000 `DisQ` | 200000 | -100000 `DisQ` | -100000 | 0 | 200000 | -200000 `MVD` | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -300000 `DisQ` | 500000 | -100000 `MVD` | -100000 `DisQ` | -200000 `DisQ` | 0 | -1100000 | 1900000 `Penalty` |  |
| 13 `Penalty` | Nathalie Cruz `Penalty` | 3500000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 0 | 0 | 500000 | 100000 | -100000 `DisQ` | -100000 | 100000 | -100000 | -100000 `DisQ` | 100000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -1000000 `DNF` | -100000 `DisQ` | -100000 | -100000 `DisQ` | 0 | -500000 | -2600000 | 900000 `Penalty` |  |
| 15 `Penalty` | Damian Walker `Penalty` | 1500000 | -100000 `DisQ` | -200000 `DisQ` | 0 | 0 | -100000 `DisQ` | -200000 `DisQ` | 0 | -100000 `DisQ` | 100000 | 0 | 0 | 0 | 0 | 100000 | 0 | -100000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 300000 | -100000 | 0 | -1000000 | 500000 `Penalty` |  |
| 16 `Penalty` | Nicolas Karkels `Penalty` | 1700000 | 0 | 0 | 0 | 0 | -100000 `DisQ` | -100000 | -100000 `DisQ` | -100000 | -100000 `DisQ` | -200000 `DisQ` | -100000 | -100000 `DisQ` | -200000 `DisQ` | 0 | 0 | 0 | 100000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 0 | 0 | -1600000 | 100000 `Penalty` |  |
| 17 `Penalty` | Karim Ali `Penalty` | 3000000 | -100000 `DisQ` | -200000 `DisQ` | 0 | -100000 `DisQ` | 0 | -100000 `DisQ` | 0 | 0 | 500000 | -100000 `DisQ` | -200000 `DisQ` | 0 | -100000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | -1000000 `DNF` | -100000 | 0 | 0 | -100000 `DisQ` | -1000000 | -2900000 | 100000 `Penalty` |  |
| 18 `Penalty` | Eric Villenueve `Penalty` | 1800000 | -100000 | -100000 | 100000 | -100000 `DisQ` | -100000 | -100000 `DisQ` | -200000 `DisQ` | 300000 | 0 | 0 | -100000 `DisQ` | -200000 `DisQ` | 0 | 0 | -100000 `DisQ` | -200000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -300000 `DisQ` | 0 | -1800000 | 0 |  |
| 19 `Penalty` | Vitek Vencl `Penalty` | 900000 | -100000 `DisQ` | -200000 `DisQ` | 100000 | -100000 `DisQ` | 100000 | -100000 `MVD` | 0 | -100000 `DisQ` | 300000 | -200000 `MVD` | 300000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -300000 `DisQ` | -300000 `DisQ` | -300000 `DisQ` | 0 | 0 | 0 | -100000 | 0 | -1600000 | -700000 |  |
| 20 `Penalty` | Samuel Frinz `Penalty` | 700000 | 0 | 100000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 200000 | -100000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -300000 `DisQ` | 100000 | -100000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 100000 | 300000 | -200000 `MVD` | 0 | -200000 | -1900000 | -1200000 |  |
| 21 `Penalty` | Samuel Kollar `Penalty` | 1600000 | -100000 `DisQ` | -200000 `DisQ` | -100000 | -100000 | -100000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | 0 | 0 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | 0 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -300000 `DisQ` | 0 | -3000000 | -1400000 |  |
| 22 `Penalty` | Simon Dunco `Penalty` | 500000 | -100000 `DisQ` | -200000 `DisQ` | -300000 `DisQ` | -300000 `DisQ` | -300000 `DisQ` | -300000 `DisQ` | -300000 `DisQ` | -300000 `DisQ` | -100000 | -100000 `DisQ` | 0 | -100000 | 0 | 0 | -100000 | -100000 | 0 | 0 | -100000 `DisQ` | 0 | -100000 `DisQ` | 0 | -2800000 | -2300000 |  |

### Season 4 — Driver points per race
_sheet rows 25–48_

| B | C | Vermilion | Mulege Int. | White Dunes | Ares | Aairen City | Castello | Stellar | ZeroOne | Horizon | Grand Lluvia | Mexico-Aire | Aurora Bay | Badlands | Silverwood | Greenstone | Velocity | The Line | Guanajuato | Sahara | iOnWorks | Lotus | Y | AA | AB | AD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Championship end result: | Fastest lap points: |  |  |
| 1 | Jodie Higgins | 4 | 24 | 24 | 18 | - | 8 | 12 | 10 | 10 | 24 | - | 18 | - | - | 16 | 8 | 8 | 18 | 24 | 24 | - | 253 | 3 |  | 1st place |
| 2 | Charles Csuz | 1 | 3 | 2 | 12 | 5 | 3 | 16 | 5 | - | 18 | - | 24 | 6 | - | 24 | 10 | - | 16 | 8 | 6 | 18 | 180 | 3 |  | 2nd place |
| 3 | Mark Gemers | 12 | 12 | - | 10 | 8 | 12 | 18 | - | 5 | - | - | - | 24 | 24 | 10 | - | 6 | - | 10 | 4 | - | 157 | 2 |  | 3rd place |
| 4 | Samuel Dan | 24 | - | - | - | 6 | - | - | 1 | 16 | - | 6 | 10 | - | 16 | - | 24 | 10 | - | - | 16 | 12 `Penalty` | 146 | 5 |  | Fastest lap |
| 5 | Matthew Stevens | 18 | 6 | - | 16 | - | 10 | 3 | - | - | 5 | - | 12 | - | - | 18 | 16 | - | 6 | 12 | - | 16 | 139 | 1 |  | Grey = DNF `DNF` |
| 6 | John Macak | - | - | 6 | - | 10 | - | 1 | 24 | - | - | 16 | 3 | 2 | - | 5 | 4 `Penalty` | 16 | 4 | 6 | 10 | 24 | 131 |  |  | Red = Penalty `Penalty` |
| 7 | Andrew Merimen | 8 | 16 | 16 | - | - | - | 24 | - | - | - | 10 | - | 18 | 12 | - | - | 24 | - | - | - | 3 | 131 |  |  |  |
| 8 | Elliot Higgins | 10 | 4 | - | 6 | 24 | 4 | 6 | 8 | - | 8 | 12 | 2 | 16 | 6 | - | - | - | 10 | - | - | 6 | 124 | 2 |  |  |
| 9 | Anton Yakushev | 16 | 1 | 18 | 2 `Penalty` | 18 | 2 | - | - | - | 10 | - | 6 | - | 1 | 8 | 18 | - | 8 | - | 8 | - | 116 |  |  |  |
| 10 | Chris Brownlee | - | 8 | - | 24 | - | - | - | - | 4 | 6 | 24 | - | - | - | 1 | 12 | 18 | 2 | - | 12 | - | 112 | 1 |  |  |
| 11 | Darius Kucej | 3 | 18 | - | 8 | - | - | - | 12 | 8 | - | - | - | - | 18 | 12 | 5 | - | - | 2 | - | 10 | 97 | 1 |  |  |
| 12 | Damian Walker | - | - | 8 | 5 | - | - | 5 | - | 12 | 4 | 8 | 8 | 8 | 10 | 4 | 2 `Penalty` | - | - | - | 18 | 2 | 94 |  |  |  |
| 13 | Samuel Derrxe | - | - | 5 | - | - | 18 | - | 16 | - | 2 | 4 | 16 | 1 | - | - | - | - | 24 | 4 | - | - | 91 | 1 | < team had more wins/podiums than team with equal points = +1 point |  |
| 14 | Vitek Vencl | - | - | 10 | - | 12 | 5 | 8 | - | 18 | 1 | 18 | - | - | - | - | - | - | 3 | 5 | 5 | 1 `Penalty` | 87 | 1 |  |  |
| 15 | Samuel Frinz | 6 | 10 | - | - | - | 16 | - | 4 | - | - | - | - | 10 | 2 | - | - | - | 12 | 18 | 1 | 5 | 85 | 1 |  |  |
| 16 | Nathalie Cruz | - | - | - | 4 | 3 | 24 | 10 | - | 2 | 12 | 2 | - | 12 | - | - | - | DNF `DNF` | - | 1 | - | 8 | 79 | 1 |  |  |
| 17 | Ramon Pooken | - | - | - | - | 16 | 6 | 2 | 3 | - | 16 | 5 | - | - | - | 6 | 6 | - | - | 16 | - | - | 76 |  |  |  |
| 18 | Karim Ali | - | - | 4 | - | 4 | - | 4 | 6 | 24 | - | - | 4 | - | 5 | - | - | DNF `DNF` | 1 | 3 | 2 `Penalty` | - | 58 | 1 |  |  |
| 19 | Eri Villenueve | 2 | 2 | 12 | - | 1 | - | - | 18 | 6 | 3 | - | - | 3 | 4 | - | - | 3 `Penalty` | - | - | - | - | 54 |  |  |  |
| 20 | Nicolas Karkels | 5 | 5 | 3 | 3 | - | 1 | - | 2 | - | - | 1 | - | - | 3 | 3 | 3 | 12 | - | - | - | 4 | 46 | 1 |  |  |
| 21 | Simon Dunco | - | - | - | - | - | - | - | - | 1 `Penalty` | - | 3 | 1 | 5 | 8 | 2 | 1 `Penalty` | 5 `Penalty` | 5 | - | 3 | - | 34 |  |  |  |
| 22 | Samuel Kollar | - | - | 1 `Penalty` | 1 | 2 | - | - | - | 3 | - | - | 5 | 4 | - | - | - | 4 `Penalty` | - | - | - | - | 20 |  |  |  |

### Season 4 — Constructor standings
_sheet rows 51–62_

| Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: |
|---|---|---|---|---|
| 1 | Stellaris Racing | 253 `SavedMVD` | 112 `SavedMVD` | 365 `SavedMVD` |
| 2 | McLaren | 157 `SavedMVD` | 139 `SavedMVD` | 296 `SavedMVD` |
| 3 | CycloneFox Motorsport | 146 `SavedMVD` | 131 `SavedMVD` | 277 `SavedMVD` |
| 4 | Raven Racing | 180 `SavedMVD` | 76 `SavedMVD` | 256 `SavedMVD` |
| 5 | Everest Motorsport | 131 `SavedMVD` | 124 `SavedMVD` | 255 `SavedMVD` |
| 6 | Velocity Racing | 97 `SavedMVD` | 116 `SavedMVD` | 213 `SavedMVD` |
| 7 | Ferrari | 79 `SavedMVD` | 85 `SavedMVD` | 164 `SavedMVD` |
| 8 | Blaze Point | 91 `SavedMVD` | 58 `SavedMVD` | 149 `SavedMVD` |
| 9 | Endstone Automotive | 54 `SavedMVD` | 94 `SavedMVD` | 148 `SavedMVD` |
| 10 | RedBull Racing | 46 `SavedMVD` | 87 `SavedMVD` | 133 `SavedMVD` |
| 11 | PulseX | 34 `SavedMVD` | 20 `SavedMVD` | 54 `SavedMVD` |


## Season 5

> Source grid: 62 rows x 30 cols - 3 block(s).
>
> Colour legend for this season: **D9EAD3** = `SavedMVD`, **FFF2CC** = `MVD`, **D5A6BD** = `DisQ`, **B7B7B7** = `DNF`, **E06666** = `Penalty`

### Season 5 — Driver values & earnings
_sheet rows 1–23_

| Rank (champ): | Rank: | Driver: | Starting value: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Championship end result: | Earnings: | Total value: | AD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Jodie Higgins `Penalty` | 23300000 | -100000 `DisQ` | 0 | -1000000 `DNF` | 0 | 0 | 100000 | 100000 | 500000 | 500000 | -200000 `MVD` | 200000 | 100000 | 500000 | 500000 | 500000 | 500000 | 500000 | 300000 | 500000 | 500000 | 500000 | 5000000 | 9500000 | 32800000 `Penalty` | Green = SavedMVD `SavedMVD` |
| 2 | 2 | Mark Gemers `Penalty` | 13100000 | 100000 | 500000 | -1000000 `DNF` | 500000 | -100000 `MVD` | 0 | 500000 | -100000 | -100000 `DisQ` | -100000 `DisQ` | 100000 | 0 | -100000 `DisQ` | -100000 `DisQ` | 0 | 200000 | -100000 `DisQ` | 200000 | 300000 | -200000 `MVD` | 200000 | 3000000 | 3700000 | 16800000 `Penalty` | Yellow = MVD `MVD` |
| 2 | 5 | Darius Kucej `Penalty` | 7800000 | 100000 | 200000 | -100000 `DisQ` | 300000 | 500000 | -100000 `MVD` | 0 | -100000 | 300000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 300000 | -100000 `DisQ` | 300000 | -100000 `DisQ` | 500000 | 200000 | 100000 | 100000 | 3000000 | 5000000 | 12800000 `Penalty` | Purple = DisQ `DisQ` |
| 4 | 4 `Penalty` | John Macak `Penalty` | 12300000 | 0 | -100000 `DisQ` | 100000 | -100000 `DisQ` | 300000 | -100000 `MVD` | 300000 | 200000 | -100000 `MVD` | 300000 | -100000 `DisQ` | 200000 | -100000 `DisQ` | -100000 | -100000 `DisQ` | 100000 | -100000 `DisQ` | 0 | -100000 `DisQ` | -100000 `DisQ` | 100000 | 1000000 | 1500000 | 13800000 `Penalty` | Grey = DNF `DNF` |
| 5 | 12 `Penalty` | Chris Brownlee `Penalty` | 2100000 | 0 | 0 | -1000000 `DNF` | 0 | -100000 `DisQ` | -100000 | 0 | 100000 | 100000 | -100000 `MVD` | 500000 | -100000 `DisQ` | -100000 `DisQ` | 100000 | -100000 `DisQ` | -100000 `DisQ` | 0 | 0 | -100000 `DisQ` | 200000 | 300000 | 800000 | 300000 | 2400000 `Penalty` |  |
| 6 | 6 `Penalty` | Samuel Dan `Penalty` | 11400000 | 500000 | -100000 `DisQ` | 500000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 100000 | -100000 `DisQ` | 0 | 300000 | 200000 | -100000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 600000 | 700000 | 12100000 `Penalty` | End result pay EQ |
| 7 | 15 `Penalty` | Samuel Derrxe `Penalty` | 1900000 | -100000 `DisQ` | -100000 `DisQ` | -1000000 `DNF` | -100000 `DisQ` | -100000 `DisQ` | 300000 | -100000 `DisQ` | 0 | -100000 `DisQ` | 200000 | -100000 `MVD` | 300000 | -100000 `MVD` | 0 | 0 | 0 | 0 | 100000 | -100000 `DisQ` | -100000 `DisQ` | 0 | 400000 | -700000 | 1200000 `Penalty` | minimum = 100k |
| 8 | 3 `Penalty` | Charles Csuz `Penalty` | 14400000 | 300000 | -100000 `MVD` | -100000 `DisQ` | -100000 | 100000 | -100000 `DisQ` | 100000 | 300000 | -100000 `MVD` | -100000 `DisQ` | 100000 | -100000 `MVD` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | 100000 | -100000 `DisQ` | -100000 `DisQ` | 300000 | -100000 | 14300000 `Penalty` |  |
| 9 | 10 `Penalty` | Anton Yakushev `Penalty` | 4000000 | 0 | 300000 | -1000000 `DNF` | -100000 `DisQ` | -100000 `DisQ` | 100000 | -100000 `DisQ` | 0 | 200000 | -100000 `MVD` | 0 | -100000 `DisQ` | 0 | 0 | 300000 | -100000 `DisQ` | -100000 | -100000 `DisQ` | 0 | -100000 `DisQ` | -100000 `DisQ` | 200000 | -900000 | 3100000 `Penalty` |  |
| 10 | 13 `Penalty` | Theo Thomas `Penalty` | 3000000 | -100000 `DisQ` | -100000 `DisQ` | -1000000 `DNF` | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 | 0 | 0 | -100000 | 0 | 500000 | -100000 `DisQ` | -100000 `DisQ` | 100000 | -100000 `MVD` | 100000 | -100000 | 0 | 300000 | -100000 | 200000 | -900000 | 2100000 `Penalty` |  |
| 11 | 9 `Penalty` | Elliot Higgins `Penalty` | 5000000 | 0 | -100000 | -100000 `DisQ` | -100000 `DisQ` | 0 | 0 | -100000 `DisQ` | 0 | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | 100000 | -100000 `MVD` | 200000 | -100000 `MVD` | 300000 | -100000 `DisQ` | 100000 | -100000 `DisQ` | 0 | 0 | -400000 | 4600000 `Penalty` |  |
| 12 | 7 `Penalty` | Andrew Merimen `Penalty` | 7400000 | -100000 | -100000 | 200000 | 0 `SavedMVD` | 100000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 100000 | -100000 `DisQ` | 100000 | 100000 | -100000 `DisQ` | 0 | -100000 | 0 | 0 | -100000 `DisQ` | 100000 | -200000 `MVD` | 0 | -500000 | 6900000 `Penalty` |  |
| 13 | 11 `Penalty` | Matthew Stevens `Penalty` | 4300000 | -100000 `DisQ` | -100000 `DisQ` | 300000 | -100000 `MVD` | 200000 | 500000 | -100000 `MVD` | -100000 `DisQ` | 0 | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | 100000 | -100000 `MVD` | -100000 `DisQ` | -100000 `DisQ` | -1000000 `DNF` | -100000 `DisQ` | 0 | -100000 `DisQ` | 0 | -1200000 | 3100000 `Penalty` |  |
| 14 | 18 `Penalty` | Ramon Pooken `Penalty` | 1500000 | -100000 | 0 | -1000000 `DNF` | 100000 | -100000 `MVD` | -100000 `DisQ` | 200000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 300000 | -100000 `MVD` | 0 | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | -100000 `DisQ` | 0 | 0 | -100000 `DisQ` | 0 | -1600000 | -100000 |  |
| 15 | 8 `Penalty` | Mateo Riccu `Penalty` | 5800000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 200000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 500000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 200000 | -100000 `MVD` | 0 | 0 | -100000 `DisQ` | -200000 | -900000 | 4900000 `Penalty` |  |
| 16 | 17 `Penalty` | Nathalie Cruz `Penalty` | 1500000 | 200000 | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | -100000 `DisQ` | 0 | 100000 | -100000 `DisQ` | 0 | -100000 | -100000 | -100000 | -100000 `DisQ` | 100000 | -100000 `DisQ` | -100000 | 0 | -100000 | -100000 `DisQ` | 0 | 0 | -900000 | 600000 `Penalty` |  |
| 17 | 16 `Penalty` | Damian Walker `Penalty` | 1500000 | -100000 `DisQ` | 100000 | -100000 `DisQ` | 200000 | 0 | -100000 | -100000 `DisQ` | 0 | 100000 | -100000 `DisQ` | 0 | -100000 `DisQ` | 0 | 0 | 0 | -100000 | -100000 `DisQ` | -100000 `DisQ` | -100000 | -100000 `DisQ` | -100000 `DisQ` | 0 | -800000 | 700000 `Penalty` |  |
| 18 | 20 `Penalty` | Karim Ali `Penalty` | 100000 | -100000 `DisQ` | 100000 | -1000000 `DNF` | 100000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 | 0 | -100000 `DisQ` | -100000 | 200000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 | 0 | 0 | -2100000 | -2000000 |  |
| 19 | 14 `Penalty` | Joe Leech `Penalty` | 3000000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 | -100000 `DisQ` | 0 | -100000 `DisQ` | 0 | 0 | -100000 `DisQ` | -100000 `DisQ` | -100000 | -100000 | -100000 `DisQ` | 100000 | -100000 `MVD` | 100000 | 0 | 0 | 0 | 0 | -1100000 | 1900000 `Penalty` |  |
| 20 | 19 `Penalty` | Nicolas Karkels `Penalty` | 1500000 | 0 | 0 | -1000000 `DNF` | -100000 | -100000 | 0 | -100000 | -100000 `DisQ` | -100000 | -100000 `DisQ` | -100000 | -100000 `DisQ` | 0 | 0 | -100000 | 0 | 100000 | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | 0 | -2100000 | -600000 |  |
| - | - `Penalty` | `Penalty` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | - | - `Penalty` |  |
| - | - `Penalty` | `Penalty` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | - | - `Penalty` |  |

### Season 5 — Driver points per race
_sheet rows 25–48_

| B | C | Vermilion | White Dunes | Velocity | Ares | Aairen City | Mulege Int. | Stellar | Aurora Bay | Horizon | Grand Lluvia | Castello | ZeroOne | Greenstone | Silverwood | Mexico-Aire | Badlands | iOnWorks | The Line | Guanajuato | Sahara | Lotus | Y | AA | AD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Championship end result: | Fastest lap points: |  |
| 1 | Jodie Higgins | - | 8 | DNF `DNF` | 8 | 8 | 12 | 12 | 24 | 24 | 1 | 16 | 12 | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 344 | 3 | 1st place |
| 5 | Chris Brownlee | 4 | 4 | DNF `DNF` | 5 | - | 1 | 8 | 12 | 12 | 5 | 24 | - | - | 12 | - | - | 8 | 4 | - | 16 | 18 | 133 |  | 2nd place |
| 2 | Mark Gemers | 10 | 24 | DNF `DNF` | 24 | 5 | 8 | 24 | 2 | - | - | 12 | 8 | - | - | 6 | 16 | - | 16 | 18 | 1 | 16 | 193 | 3 | 3rd place |
| 12 | Matthew Stevens | - | - | 18 | 4 | 16 | 24 | 5 | - | 6 | - | - | 3 | - | 10 | 5 | - | - | DNF `DNF` | - | 6 | - | 97 |  | Fastest lap |
| 13 | Samuel Dan | 24 | - |  | - | - | - | - | - | - | 12 | - | 6 | 18 | 16 | 2 `Penalty` | - | - | - | - | - | - | 82 | 4 | Grey = DNF `DNF` |
| 11 | Andrew Merimen | 1 | 1 | 16 | 3 | 10 | - | - | - | - | 10 | - | 10 | 10 | - | 8 | 2 | 3 | 8 | - | 12 | 1 | 98 | 3 | Red = Penalty `Penalty` |
| 7 | Charles Csuz | 18 | 6 | - | 2 | 12 | - | 10 | 18 | 4 | - | 10 | 5 | - | - | - | - | 6 | - | 12 | - | - | 104 | 1 |  |
| 9 | Theo Thomas | - | - | DNF `DNF` | - | - | 5 | 2 | 4 | 8 | 2 | 3 | 24 | - | - | 10 | 4 | 12 | 2 | 3 | 18 | 2 | 99 |  |  |
| 4 | John Macak | 6 | - | 12 | - | 18 | - | 18 | 16 | 5 | 18 | - | 16 | - | 2 | - | 10 | - | 6 | - | - | 10 | 137 |  |  |
| 10 | Elliot Higgins | 3 | 2 | - | - | 4 | 6 | - | 5 | - | - | 6 | - | 12 | 4 | 16 | 6 | 18 | - | 10 | - | 6 | 99 | 1 |  |
| 3 | Darius Kucej | 12 | 16 | - | 18 | 24 | 4 | 6 | 1 | 18 | - | - | - | - | 18 | - | 18 | - | 18 | 16 | 10 | 12 | 193 | 2 |  |
| 8 | Anton Yakushev | 5 | 18 | DNF `DNF` | - | - | 10 | - | 8 | 16 | 4 | 5 | - | 5 | 5 | 18 | - | 2 | - | 6 | - | - | 104 | 2 |  |
| 16 | Nathalie Cruz | 16 | - | - | 6 | - | - | 3 | 10 | - | 8 | 2 | 2 | 1 | - | 12 | - | 1 | 3 | 2 | - | 4 | 70 |  |  |
| 15 | Mateo Riccu | - | - | - | - | - | 16 | - | - | - | 24 | - | - | - | - | - | - | 16 | 5 | 8 | 8 | - | 77 |  |  |
| 20 | Joe Leech | - | - | - | - | 1 `Penalty` | - | 4 | - | 3 | 3 | - | - | 2 | 1 | - | 12 | 4 | 0 | 5 | 5 | 5 | 45 |  |  |
| 17 | Damian Walker | - | 10 | - | 16 | 3 | 2 | - | 3 | 10 | - | 8 | - | 3 | 8 | 3 | 1 | - | - | 1 | - | - | 69 | 1 |  |
| 6 | Samuel Derrxe | - | - | DNF `DNF` | - | - | 18 | - | 7 | - | 16 | 4 | 18 | 8 | 3 | 4 | 8 | 5 | 12 | - | - | 3 | 106 |  |  |
| 18 | Karim Ali | - | 12 | DNF `DNF` | 10 | - | - | - | - | 2 | 6 | - | 1 | 16 | - | - | - | - | - | - | 2 | 8 | 58 | 1 |  |
| 19 | Nicolas Karkels | 8 | 3 | DNF `DNF` | 1 `Penalty` | 2 | 3 | 1 | - | 1 `Penalty` | - | 1 | - | 6 | 6 | 1 | 3 | 10 | - | - | 3 | - | 49 |  |  |
| 14 | Ramon Pooken | 2 | 5 | - | 12 | 6 | - | 16 | - | - | - | 18 | 4 | 4 | - | - | 5 | - | - | 4 | 4 | - | 80 |  |  |
| - | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | - |  |  |
| - | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | - |  |  |

### Season 5 — Constructor standings
_sheet rows 51–62_

| Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: |
|---|---|---|---|---|
| 1 | Stellaris GPRT | 344 `SavedMVD` | 133 `SavedMVD` | 477 `SavedMVD` |
| 3 | McLaren | 193 `SavedMVD` | 97 `SavedMVD` | 290 `SavedMVD` |
| 6 | Cyclone Fox Motorsport | 82 `SavedMVD` | 98 `SavedMVD` | 180 `SavedMVD` |
| 5 | Raven Racing | 104 `SavedMVD` | 99 `SavedMVD` | 203 `SavedMVD` |
| 4 | Everest Motorsport | 137 `SavedMVD` | 99 `SavedMVD` | 236 `SavedMVD` |
| 2 | Vanwall Racing | 193 `SavedMVD` | 104 `SavedMVD` | 297 `SavedMVD` |
| 8 | Formula Ferrari | 70 `SavedMVD` | 77 `SavedMVD` | 147 `SavedMVD` |
| 10 | Endstone Automotive | 45 `SavedMVD` | 69 `SavedMVD` | 114 `SavedMVD` |
| 7 | Blaze Point | 106 `SavedMVD` | 58 `SavedMVD` | 164 `SavedMVD` |
| 9 | RedBull Racing | 49 `SavedMVD` | 80 `SavedMVD` | 129 `SavedMVD` |
| - | - | - `SavedMVD` | - `SavedMVD` | - `SavedMVD` |


## Season 6

> Source grid: 62 rows x 38 cols - 3 block(s).
>
> Colour legend for this season: **D9EAD3** = `SavedMVD`, **FFF2CC** = `MVD`, **D5A6BD** = `DisQ`, **B7B7B7** = `DNF`, **E06666** = `Penalty`

### Season 6 — Driver values & earnings
_sheet rows 1–23_

| Rank (ch.): | Rank: | Driver: | Starting value: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Race 25: | Race 26: | Race 27: | Race 28: | Championship end result: | Earnings: | Total value: | AL |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Jodie Higgins `Penalty` | 32800000 | -200000 | 0 | -100000 `DisQ` | -100000 | -200000 | 300000 | 500000 | -200000 | 500000 | 500000 | -100000 | 0 | 300000 | -100000 `DisQ` | -100000 | 500000 | -100000 `DisQ` | -100000 | 300000 | 500000 | -200000 | 300000 | -100000 `MVD` | 200000 | - | 200000 | 500000 | -100000 `DisQ` | 5000000 | 7900000 | 40700000 `Penalty` | Green = SavedMVD `SavedMVD` |
| 2 | 6 | Mateo Riccu `Penalty` | 4900000 | -100000 `DisQ` | 300000 | -100000 `DisQ` | 200000 | 300000 | 200000 | 0 | 500000 | 300000 | 200000 | -100000 `MVD` | 0 | -100000 `DisQ` | 500000 | 200000 | 100000 | 0 | -100000 `DisQ` | 0 | 0 | 0 | 500000 | -100000 `DisQ` | 0 | - | 0 | 0 | 100000 | 3000000 | 5800000 | 10700000 `Penalty` | Yellow = MVD `MVD` |
| 3 | 3 | Darius Kucej `Penalty` | 12800000 | -100000 | -100000 `DisQ` | 100000 | -200000 `MVD` | -100000 `DisQ` | 500000 | 200000 | -100000 | 0 | 100000 | -100000 `DisQ` | 500000 | -100000 `MVD` | 100000 | -100000 `DisQ` | 300000 | 500000 | 300000 | 0 | 200000 | -100000 `MVD` | 0 | 300000 | -200000 `MVD` | - | 100000 | 0 | 0 | 2000000 | 4000000 | 16800000 `Penalty` | Purple = DisQ `DisQ` |
| 4 | 2 `Penalty` | Mark Gemers `Penalty` | 16800000 | -100000 | 0 | 300000 | -100000 `DisQ` | 0 | 100000 | 0 `SavedMVD` | 0 | 200000 | -100000 `MVD` | -100000 | 200000 | 500000 | 300000 | -100000 `MVD` | 100000 | 0 `SavedMVD` | 0 | 100000 | -100000 `DisQ` | -100000 | 200000 | -100000 `DisQ` | 500000 | - | -100000 | -100000 `DisQ` | 500000 | 1000000 | 3000000 | 19800000 `Penalty` | Grey = DNF `DNF` |
| 5 | 10 `Penalty` | Samuel Frinz `Penalty` | 1500000 | -100000 `DisQ` | 500000 | 500000 | 100000 | 200000 | -100000 `DisQ` | 100000 | 300000 | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | 100000 | 200000 | 300000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 0 | 100000 | 200000 | -100000 | 200000 | -100000 `DisQ` | - | 0 | 0 | 0 | 800000 | 2600000 | 4100000 `Penalty` |  |
| 6 | 9 `Penalty` | Chris Brownlee `Penalty` | 2400000 | -100000 `DisQ` | 0 | 200000 | 300000 | 100000 | -100000 `DisQ` | 300000 | -100000 `DisQ` | 0 | 0 | 500000 | -100000 `DisQ` | 0 | -100000 `DisQ` | 500000 | 200000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | - | 300000 | -100000 `MVD` | 300000 | 600000 | 2000000 | 4400000 `Penalty` | End result pay EQ |
| 7 | 11 `Penalty` | Theo Thomas `Penalty` | 2100000 | 300000 | 0 | -100000 `DisQ` | 500000 | -100000 `DisQ` | 0 | -100000 `DisQ` | -100000 `DisQ` | -100000 | 300000 | -100000 `DisQ` | 300000 | 0 | -100000 `DisQ` | -100000 `DisQ` | 0 | 100000 | 500000 | 500000 | -100000 `DisQ` | 0 | -100000 `DisQ` | 500000 | -100000 `DisQ` | - | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 400000 | 2000000 | 4100000 `Penalty` | minimum = 100k |
| 8 | 4 `Penalty` | Charles Csuz `Penalty` | 14300000 | -100000 `DisQ` | 0 | 0 | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | 200000 | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | 0 | 300000 | -100000 `DisQ` | -100000 `DisQ` | 100000 | 300000 | -100000 | 100000 | 300000 | - | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 300000 | 100000 | 14400000 `Penalty` |  |
| 9 | 8 `Penalty` | Andrew Merimen `Penalty` | 6900000 | -100000 `DisQ` | 200000 | -100000 `DisQ` | -100000 `DisQ` | 0 | 0 | -100000 `DisQ` | -100000 | 0 | 0 | 100000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | -100000 `DisQ` | 100000 | -100000 `MVD` | 0 | -100000 `DisQ` | 0 | -100000 `DisQ` | 100000 | - | 500000 | 300000 | -100000 `DisQ` | 200000 | 100000 | 7000000 `Penalty` | 1st place |
| 10 | 13 `Penalty` | Anton Yakushev `Penalty` | 3100000 | -100000 `DisQ` | 100000 | -100000 | 100000 | 0 | -100000 `DisQ` | -100000 `DisQ` | 200000 | -100000 `MVD` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 200000 | -100000 `MVD` | -100000 `DisQ` | -100000 `DisQ` | 200000 | -100000 `DisQ` | 200000 | 300000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 0 | - | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 200000 | -300000 | 2800000 `Penalty` | 2nd place |
| 11 | 14 `Penalty` | Matthew Stevens `Penalty` | 3100000 | 0 | -100000 `DisQ` | 100000 | 0 | 500000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 | -100000 `DisQ` | 0 | -100000 `DisQ` | 100000 | -100000 | -100000 `DisQ` | 0 | 500000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | - | -100000 | 200000 | -100000 `MVD` | 0 | -400000 | 2700000 `Penalty` | 3rd place |
| 12 | 21 `Penalty` | Nathalie Cruz `Penalty` | 600000 | 0 | 0 | -100000 `DisQ` | -100000 | -100000 `DisQ` | -100000 `DisQ` | 100000 | 100000 | -100000 `DisQ` | 100000 | -100000 `DisQ` | 0 | -100000 `DisQ` | 0 | 100000 | -100000 `DisQ` | -100000 `DisQ` | 100000 | -100000 `MVD` | 0 | -100000 `DisQ` | -100000 `DisQ` | -500000 `DNF` | -100000 `DisQ` | - | 0 | -100000 `DisQ` | 100000 | 0 | -1300000 | -700000 | Fastest lap |
| 13 | 12 `Penalty` | Elliot Higgins `Penalty` | 4600000 | 500000 | -500000 `DNF` | 0 | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 | 100000 | -100000 `DisQ` | -100000 `DisQ` | 0 | 0 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | 200000 | -100000 `DisQ` | -100000 `DisQ` | 100000 | 0 | -100000 `DisQ` | -100000 `DisQ` | - | 100000 | -100000 `DisQ` | -100000 `DisQ` | 0 | -1000000 | 3600000 `Penalty` | Grey = DNF `DNF` |
| 14 | 5 `Penalty` | John Macak `Penalty` | 13800000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | 0 | -100000 `DisQ` | -100000 | 100000 | -100000 `DisQ` | 0 | 0 | 0 | -100000 `DisQ` | -100000 `DisQ` | 0 | 0 | 100000 | 100000 | -1000000 `DNF` | 100000 | - | -100000 `DisQ` | 100000 | -100000 `DisQ` | 0 | -1900000 | 11900000 `Penalty` | Red = Penalty `Penalty` |
| 15 | 16 `Penalty` | Samuel Derrxe `Penalty` | 1500000 | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | 0 | 0 | 0 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 300000 | -100000 | -100000 `DisQ` | 0 | -100000 `DisQ` | 0 | 0 | 0 | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | 0 | 0 | - | -100000 `DisQ` | 100000 | 0 | 0 | -900000 | 600000 `Penalty` | DARK RED = DNF Penalty |
| 16 | 7 `Penalty` | Samuel Dan `Penalty` | 12100000 | 200000 | -100000 `DisQ` | -100000 | -100000 `DisQ` | -100000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | 100000 | -100000 `DisQ` | 0 | 0 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | - | -100000 `DisQ` | -100000 `DisQ` | 200000 | -200000 | -1800000 | 10300000 `Penalty` |  |
| 17 | 20 `Penalty` | Eric Villenueve `Penalty` | 1500000 | 0 | -100000 `DisQ` | -100000 | 0 | -100000 `DisQ` | -100000 | -100000 | 0 | -100000 `DisQ` | -100000 | 100000 | -100000 `MVD` | 0 | 0 | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | -100000 | -100000 `DisQ` | -100000 `DisQ` | 100000 | 100000 | -100000 `DisQ` | - | 0 | 0 | -100000 | -800000 | -2100000 | -600000 |  |
| 18 | 15 `Penalty` | Joe Leech `Penalty` | 1900000 | 100000 | -100000 `DisQ` | 0 | 0 | -100000 `DisQ` | 0 | 0 | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | 0 | 0 | 0 | 0 | -100000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | 0 | 0 | 0 | - | -100000 `DisQ` | -100000 | -100000 `DisQ` | 0 | -1200000 | 700000 `Penalty` |  |
| 19 | 22 `Penalty` | Vitek Vencl `Penalty` | 1500000 | 100000 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 0 | -100000 `DisQ` | -100000 `DisQ` | 0 | 100000 | 0 | -100000 | 0 | -100000 | -100000 | -100000 `DisQ` | 0 | -500000 `DNF` | -100000 | -100000 `DisQ` | -100000 | 0 | -100000 | -100000 `DisQ` | -100000 | - | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -500000 | -2600000 | -1100000 |  |
| 20 | 17 `Penalty` | Damian Walker `Penalty` | 1500000 | 0 | 0 | -100000 `DisQ` | 0 | 0 | 0 | -100000 `DisQ` | 0 | 0 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 | -100000 `DisQ` | 0 | 0 | 0 | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | -100000 `DisQ` | 0 | - | 0 | 0 | 0 | 0 | -1300000 | 200000 `Penalty` |  |
| - | 18 `Penalty` | - `Penalty` | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 `Penalty` |  |
| - | 19 `Penalty` | - `Penalty` | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 `Penalty` |  |

### Season 6 — Driver points per race
_sheet rows 25–49_

| B | C | Vermilion | White Dunes | Mulege | Aairen City | Ares | Castello | Badlands | Butterfly | Horizon | Grand Lluvia | Martinhall | Stellar | Aurora Bay | Velocity | FA Citcuit | iOn Works | Greenstone | Silverwood | Phoenixville | Calderring | ZeroOne | Mexico-Aire | The Line | Canyon Giant | Mirai | Guanajuato | Sahara | Lotus | AF | AH |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Race 25: | Race 26: | Race 27: | Race 28: | Championship end result: | Fastest lap points: |
| 1 | Jodie Higgins | 1 | 10 | - | 3 | 1 | 18 | 24 | 1 `Penalty` | 24 | 24 | 3 | 10 | 18 | - | 3 | 24 | - | 4 | 18 | 24 | 1 | 18 | 6 | 16 | Canceled `DNF` | 16 | 24 | - | 294 | 3 |
| 6 | Chris Brownlee | - | 3 | 16 | 18 | 12 | - | 18 | - | 2 | 5 | 24 | - | 6 | - | 24 | 16 | - | - | - | - | - | - | 5 | - | Canceled `DNF` | 18 | 5 | 18 | 191 | 1 |
| 3 | Darius Kucej | 4 | - | 12 | 2 | - | 24 | 16 | 4 | 6 | 12 | - | 24 | 5 | 12 | - | 18 | 24 | 18 | 10 | 16 | 5 | 6 | 18 | 2 | Canceled `DNF` | 10 | 8 | 6 | 265 | 3 |
| 13 | Elliot Higgins | 24 | DNF `DNF` | 3 | - | - | 4 | 2 | 10 | - | - | 6 | 5 | - | - | - | 8 | - | 16 | - | - | 10 | 8 | - | - | Canceled `DNF` | 12 | - | - | 109 | 1 |
| 4 | Mark Gemers | 3 | 6 | 18 | - | 10 | 12 | 6 | 8 | 16 | 5 | 2 | 16 | 24 | 18 | 5 | 12 | 5 | 6 | 12 | - | 3 | 16 | - | 24 | Canceled `DNF` | 4 | - | 24 | 259 | 4 |
| 11 | Matthew Stevens | 8 | - | 10 | 6 | 24 | - | - | - | - | - | - | - | 2 | - | 8 | - | 10 | 2 | - | 5 | 24 | - | - | - | Canceled `DNF` | 1 | 16 | 5 | 121 |  |
| 14 | John Macak | - | - | - | - | - | - | 5 | - | 10 | - | 4 | 12 | - | 6 | 6 | 5 | - | - | 6 | 8 | 12 `Penalty` | 12 | DNF `DNF` | 10 | Canceled `DNF` | - | 10 `Penalty` | - | 107 | 1 |
| 17 | Eric Villenueve | 6 | - | 1 | 4 | - | 1 | 1 | 3 `Penalty` | - | 1 `Penalty` | 12 | 2 | 3 `Penalty` | 3 | - | - | 3 | - | 1 | - | - | 10 | 10 | - | Canceled `DNF` | 5 | 2 | 1 | 69 |  |
| 16 | Samuel Dan | 16 | - | 4 | - | 4 | - | - | - | - | 2 | - | - | 10 | - | 12 | - | 8 | 5 | - | - | - | - | - | - | Canceled `DNF` | - | - | 16 | 83 | 6 |
| 9 | Andrew Merimen | - | 16 | - | - | 5 | 5 | - | 2 | 3 | 3 | 10 | - | - | - | 4 | - | - | 12 `Penalty` | 5 | 3 | - | 5 | - | 12 | Canceled `DNF` | 24 | 18 | - | 130 | 3 |
| 8 | Charles Csuz | - | 5 | 6 | - | - | 10 | - | - | 5 | - | 16 | - | - | 10 | - | 6 | 18 | - | - | 12 | 18 | 4 | 12 | 18 | Canceled `DNF` | - | - | - | 140 |  |
| 12 | Nathalie Cruz | 5 | 8 | - | 1 | - | - | 12 | 12 | - | 10 | - | 6 | - | 8 | 10 | - | - | 10 | 3 | 6 | - | - | DNF `DNF` | - | Canceled `DNF` | 8 | - | 12 | 112 | 1 |
| 15 | Samuel Derrxe | - | - | 8 | - | 6 | 8 | 3 | - | - | - | 18 | 1 | - | 4 | - | 3 | 4 | 8 | - | - | 4 | - | 3 | 8 | Canceled `DNF` | - | 12 | 4 | 94 |  |
| 19 | Vitek Vencl | 12 | - | - | - | 3 | - | - | 6 | 12 | 6 | 1 | 4 | 1 `Penalty` | 1 `Penalty` | - | 2 `Penalty` | DNF | 1 `Penalty` | - | 1 `Penalty` | 2 `Penalty` | 1 `Penalty` | - | 1 `Penalty` | Canceled `DNF` | - | - | 2 | 56 |  |
| 2 | Mateo Riccu | - | 18 | - | 16 | 18 | 16 | 8 | 24 | 18 | 16 | 5 | 8 | - | 24 | 16 | 10 | 6 | - | 4 | 5 | 6 | 24 | - | 6 | Canceled `DNF` | 3 | 4 | 10 | 268 | 3 |
| 5 | Samuel Frinz | - | 24 | 24 | 12 | 16 | - | 10 | 18 | - | - | 8 | - | 12 | 16 | 18 | - | - | - | 8 | 10 | 16 | 3 | 16 | - | Canceled `DNF` | 6 | 6 `Penalty` | 3 | 227 | 1 |
| 10 | Anton Yakushev | - | 12 | 2 | 10 | 8 | - | - | 16 | 4 | - | - | - | 16 | 5 | - | - | 16 | - | 16 | 18 | - | - | - | 5 | Canceled `DNF` | - | - | - | 128 |  |
| 7 | Theo Thomas | 18 | 4 | - | 24 | - | 2 | - | - | 1 | 18 | - | 18 | 8 | - | - | 4 | 12 | 24 | 24 | - | 8 | - | 24 | - | Canceled `DNF` | - | - | - | 189 |  |
| 18 | Joe Leech | 10 | - | 5 | 8 | - | 3 | 4 | - | - | 8 | - | 3 | 4 | 2 | 2 | 1 | - | - | - | 2 `Penalty` | - | 2 `Penalty` | 8 | 4 `Penalty` | Canceled `DNF` | - | 1 | - | 67 |  |
| 20 | Damian Walker | 2 | 2 | - | 5 | 2 | 6 | - | 5 | 8 `Penalty` | - | - | - | - | - | 1 | - | 2 | 3 | 2 | - | - | - | - | 3 `Penalty` | Canceled `DNF` | 2 | 3 | 6 | 52 |  |
| 21 | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Canceled `DNF` |  |  |  | 0 |  |
| 22 | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | Canceled `DNF` |  |  |  | 0 |  |
|  |  | Clear | Overcast | Gale | Clear | Light Rain | Overcast | Light Rain | Clear | Light Rain | Storm | Fog | Overcast | Gale | Clear | Freeroam | Light Rain | Overcast | Clear | Clear | Clear | Cloudy Post | Heavy Rain | Freeroam | Heavy Rain | Freeroam | Freeroam | Freeroam | Freeroam |  |  |

### Season 6 — Constructor standings
_sheet rows 51–62_

| Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: |
|---|---|---|---|---|
| 2 | Stellaris GPRT | 294 `SavedMVD` | 191 `SavedMVD` | 485 `SavedMVD` |
| 4 | Vanwall Racing | 265 `SavedMVD` | 109 `SavedMVD` | 374 `SavedMVD` |
| 3 | McLaren FXRT | 259 `SavedMVD` | 121 `SavedMVD` | 380 `SavedMVD` |
| 8 | Everest Motorsport | 107 `SavedMVD` | 69 `SavedMVD` | 176 `SavedMVD` |
| 7 | NEOM Cyclone Fox Motorsport | 83 `SavedMVD` | 130 `SavedMVD` | 213 `SavedMVD` |
| 6 | Raven Racing | 140 `SavedMVD` | 112 `SavedMVD` | 252 `SavedMVD` |
| 9 | Blaze Point | 94 `SavedMVD` | 56 `SavedMVD` | 150 `SavedMVD` |
| 1 | Formula Ferrari | 268 `SavedMVD` | 227 `SavedMVD` | 495 `SavedMVD` |
| 5 | Aston Martin RedBull Racing | 128 `SavedMVD` | 189 `SavedMVD` | 317 `SavedMVD` |
| 10 | Endstone Automotive | 67 `SavedMVD` | 52 `SavedMVD` | 119 `SavedMVD` |
| 11 | - | 0 `SavedMVD` | 0 `SavedMVD` | 0 `SavedMVD` |


## Season 7

> Source grid: 62 rows x 40 cols - 2 block(s).
>
> Colour legend for this season: **D9EAD3** = `SavedMVD`, **FFF2CC** = `MVD`, **D5A6BD** = `DNQ`, **B7B7B7** = `DNF`, **E06666** = `Penalty`

### Season 7 — Driver values & earnings
_sheet rows 1–23_

| Rank (ch.): | Rank: | Driver: | Starting value: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Race 25: | Race 26: | Race 27: | Race 28: | Race 29: | Race 30: | Championship end result: | Earnings: | Total value: | AN |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | Mateo Riccu | 10700000 | 300000 | 500000 | 500000 | 100000 | -100000 `DNQ` | 500000 | 100000 | -100000 `DNQ` | 300000 | 500000 | 500000 | 100000 | -100000 `DNQ` | 500000 | 500000 | 500000 | 500000 | 500000 | 500000 | 500000 | 500000 | 300000 | 500000 | 300000 | 200000 | 200000 | 200000 | 100000 | 100000 | 500000 | 5000000 | 14500000 | 25200000 `Penalty` | Green = SavedMVD `SavedMVD` |
| 2 | 6 | Theo Thomas | 4100000 | 500000 | 100000 | -100000 `DNQ` | 100000 | 300000 | 300000 | -100000 `MVD` | -100000 `DNQ` | -100000 `DNQ` | 200000 | 300000 | -100000 `DNQ` | 500000 | 0 | -100000 `DNQ` | 100000 | 300000 | -100000 `DNQ` | 300000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 100000 | 0 | 500000 | 200000 | 300000 | 100000 | 3000000 | 6200000 | 10300000 `Penalty` | Yellow = MVD `MVD` |
| 3 | 9 | Anton Yakushev | 2800000 | 0 | 0 | -100000 `DNQ` | 200000 | 0 | -100000 `DNQ` | 0 | 500000 | -100000 `DNQ` | 300000 | 200000 | 500000 | -100000 `MVD` | 100000 | -100000 `DNQ` | 0 | 200000 | -100000 `DNQ` | 200000 | -100000 `DNQ` | 300000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `DNQ` | 300000 | -100000 `DNQ` | 300000 | 2000000 | 4100000 | 6900000 `Penalty` | Purple = DNQ `DNQ` |
| 4 | 5 `Penalty` | Charles Csuz `Penalty` | 14400000 | -100000 `DNQ` | 200000 | -100000 | -100000 `DNQ` | 100000 | -100000 | 200000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 300000 | 300000 | 100000 | 300000 | 200000 | -300000 | 100000 | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | 200000 | 200000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 | 0 | -200000 | 1000000 | 1600000 | 16000000 `Penalty` | Grey = DNF `DNF` |
| 5 | 4 `Penalty` | Darius Kucej `Penalty` | 16800000 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 200000 | -100000 `DNQ` | 500000 | -100000 `DNQ` | 100000 | 100000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 | 0 | 300000 | 100000 | -100000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 100000 | 500000 | -100000 `DNQ` | 800000 | 1100000 | 17900000 `Penalty` |  |
| 6 | 3 `Penalty` | Mark Gemers `Penalty` | 19800000 | 200000 | -100000 `DNQ` | 300000 | 500000 | -100000 `DNQ` | -100000 `DNQ` | 300000 | 300000 | 500000 | 0 | -100000 `DNQ` | 0 | -300000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -200000 | 0 | 100000 | 0 | -1000000 `DNF` | 100000 | 0 | -100000 `DNQ` | -300000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 600000 | -200000 | 19600000 `Penalty` | End result pay EQ |
| 7 | 1 `Penalty` | Jodie Higgins `Penalty` | 40700000 | 0 | -200000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 | -100000 `DNQ` | 0 | -100000 | 0 | -100000 `DNQ` | -100000 `DNQ` | 200000 | -200000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -200000 | 200000 | 200000 | 500000 | -1000000 `DNF` | -200000 | -100000 `DNQ` | -100000 | 300000 | -100000 `MVD` | 200000 | 200000 | 400000 | -900000 | 39800000 `Penalty` | minimum = 100k |
| 8 | 11 `Penalty` | Samuel Frinz `Penalty` | 4000000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 500000 | -100000 `MVD` | 0 | 200000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 | 500000 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 100000 | 300000 | 0 `SavedMVD` | 100000 | -100000 `DNQ` | 500000 | -100000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 300000 | 1100000 | 5100000 `Penalty` |  |
| 9 | 12 `Penalty` | Chris Brownlee `Penalty` | 4400000 | 0 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | 0 | 0 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 200000 | -100000 `DNQ` | -100000 `DNQ` | 500000 | 500000 | -100000 `MVD` | 500000 | 100000 | 0 | 200000 | 400000 | 4800000 `Penalty` | 1st place |
| 10 | 13 `Penalty` | Matthew Stevens `Penalty` | 2700000 | 100000 | 0 | 200000 | 300000 | -100000 `DNQ` | 0 | 100000 | 100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 0 | 100000 | 0 | 100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 300000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 200000 | 300000 | 3000000 `Penalty` | 2nd place |
| 11 | 10 `Penalty` | Andrew Merimen `Penalty` | 7000000 | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 | 0 | -100000 `DNQ` | 0 | 100000 | -100000 | 100000 | -100000 `DNQ` | 0 | 200000 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 100000 | -100000 `MVD` | -100000 `DNQ` | 100000 | -100000 `MVD` | 0 | 0 | -100000 `DNQ` | 0 | -1200000 | 5800000 `Penalty` | 3rd place |
| 12 | 16 `Penalty` | Ramon Pooken `Penalty` | 1500000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 200000 | -100000 `DNQ` | 100000 | 200000 | -100000 `DNQ` | 0 | 200000 | -100000 `MVD` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -500000 `DNF` | 0 | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -1200000 | 300000 `Penalty` | Fastest lap |
| 13 | 7 `Penalty` | John Macak `Penalty` | 11900000 | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | 0 | -100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 100000 | -200000 | -100000 `DNQ` | 100000 | -100000 | 300000 | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `DNQ` | 0 | -200000 | -100000 | -200000 | 0 | -1800000 | 10100000 `Penalty` | Grey = DNF `DNF` |
| 14 | 17 `Penalty` | Samuel Derrxe `Penalty` | 1500000 | -100000 | 300000 | 0 | 0 | 100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 100000 | 0 | -500000 `DNF` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -1500000 | 0 | Red = Penalty `Penalty` |
| 15 | 14 `Penalty` | Elliot Higgins `Penalty` | 3600000 | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `MVD` | -100000 `DNQ` | 100000 | -100000 `MVD` | 100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `MVD` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | 0 | -1500000 | 2100000 `Penalty` | DARK RED = DNF Penalty |
| 16 | 8 `Penalty` | Samuel Dan `Penalty` | 10300000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 200000 | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -2000000 | 8300000 `Penalty` |  |
| 17 | 15 `Penalty` | Andrea Ivanicova `Penalty` | 3000000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -2100000 | 900000 `Penalty` |  |
| 18 | 18 `Penalty` | Joe Leech `Penalty` | 1500000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 | -100000 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | -1600000 | -100000 |  |
| 19 | 22 `Penalty` | Damian Walker `Penalty` | 200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | -500000 `DNF` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -2500000 | -2300000 |  |
| 20 | 19 `Penalty` | Simon Dunco `Penalty` | 1500000 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | -2000000 | -500000 |  |
| 21 | 21 `Penalty` | Nicolas Karkels `Penalty` | 1500000 | 0 | -100000 | 0 | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 | -100000 | -100000 `DNQ` | 0 | -100000 | 0 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | 0 | -2400000 | -900000 |  |
| 22 | 20 `Penalty` | Karim Ali `Penalty` | 1500000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 | 0 | 0 | 0 | 0 | -100000 `DNQ` | 0 | -2100000 | -600000 |  |

### Season 7 — Driver points per race
_sheet rows 25–62_

| B | C | Vermilion | White Dunes | Mulege | Aairen City | Ares | Castello | Badlands | Butterfly | Horizon | Grand Lluvia | Martinhall | Stellar | Aurora Bay | Velocity | FA Citcuit | iOn Works | Greenstone | Silverwood | Phoenixville | Calderring | ZeroOne | Mexico-Aire | The Line | Canyon Giant | Mirai | Guanajuato | Sahara | Metro | Sun Island | Lotus | AH | AJ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Race 25: | Race 26: | Race 27: | Race 28: | Race 29: | Race 30: | Championship end result: | Fastest lap points: |
| 7 | Jodie Higgins | 6 | 2 | - | - | 6 | - | 5 | - | 10 | 5 | 8 | - | - | 16 | 3 | - | - | 10 | 2 | 16 | 16 | 25 | DNF `DNF` | 3 | - | 5 | 18 | 8 `Penalty` | 16 | 16 | 199 | 3 |
| 9 | Chris Brownlee | 3 | 8 | - | 8 | - | - | - | 3 | - | - | - | 2 | 8 | 3 | 6 | 6 | - | - | - | - | - | 16 | - | - | 25 | 25 | 4 | 25 | 12 | 8 | 162 |  |
| 1 | Mateo Riccu | 18 | 25 | 25 | 10 | - | 25 | 12 | - | 18 | 25 | 25 | 12 | - | 25 | 25 | 25 | 25 | 25 | 25 | 25 | 25 | 18 | 25 | 18 | 16 | 16 | 16 | 10 | 10 | 25 | 556 | 7 |
| 8 | Samuel Frinz | 5 | - | - | - | 25 | 6 | 8 | 16 | - | 8 | - | - | 2 | 25 | 8 | - | 3 | - | 10 | 18 | 5 | 12 | - | 25 | 2 | 12 | - | - | - | 6 | 197 | 1 |
| 6 | Mark Gemers | 16 | - | 18 | 25 | - | - | 18 | 18 | 25 | 10 | - | 10 | 1 | - | - | - | - | - | 3 | 10 `Penalty` | 12 | 10 | DNF `DNF` | 12 | 10 | - | 1 `Penalty` | - | - | - | 200 | 1 |
| 10 | Matthew Stevens | 12 | 3 | 16 | 18 | - | 3 | 10 | 12 `Penalty` | - | 4 `Penalty` | - | - | 6 | - | 5 | 5 `Penalty` | 10 | 4 | 12 | - | 2 | - | 18 | 8 | - | - | - | - | - | 2 | 151 | 1 |
| 5 | Darius Kucej | - | 10 | 10 | - | 16 | - | 25 | - | 12 | 12 | 12 | - | - | 6 | 10 | 18 | 12 `Penalty` | 5 | 6 | - | - | 3 | - | - | - | 6 | - | 12 | 25 | - | 201 | 1 |
| 4 | Charles Csuz | - | 16 | 5 | - | 12 | 5 | 16 | - | 8 | - | 6 | 18 | 18 | 12 | 18 | 16 | 1 | 12 | - | 12 `Penalty` | - | - | 16 | 16 | - | - | 10 | 5 | 8 | 3 | 236 | 3 |
| 2 | Theo Thomas | 25 | 12 | - | 12 | 18 | 18 | 3 | - | - | 16 | 18 | - | 25 | 8 | - | 12 | 18 | - | 18 | 8 | - | - | - | 6 | 12 | 8 | 25 | 16 | 18 | 12 | 308 |  |
| 3 | Anton Yakushev | 8 | 6 | - | 16 | 4 | - | 6 | 25 | - | 18 | 16 | 25 | 3 | 10 | - | 8 | 16 | - | 16 | - | 18 | - | - | - | - | 18 | - | 18 | - | 18 | 250 | 1 |
| 14 | Elliot Higgins | - | - | 12 | 4 | - | 12 | 4 | 10 `Penalty` | - | 3 | - | 4 | - | - | - | 4 | - | 2 | 4 | 6 | - | - | - | 10 | 4 | - | - | - | - | 10 | 90 | 1 |
| 12 | Ramon Pooken | - | 5 | - | 1 | 5 | 2 | - | - | 16 | - | 10 | 16 | - | 5 | 16 | 3 | 6 | - | - | - | 6 | 6 | DNF `DNF` | 4 | - | - | 12 | - | - | 5 | 119 | 1 |
| 16 | Samuel Dan | - | - | 8 | - | 8 | 16 | - | 2 `Penalty` | - | - | - | - | 16 | - | - | - | - | 8 | - | - | - | - | - | - | 8 | - | - | - | - | - | 69 | 3 |
| 11 | Andrew Merimen | - | 4 | - | - | - | - | - | 4 | 2 | 6 `Penalty` | - | 6 | 12 | 2 | 12 | - | 5 `Penalty` | 16 | - | 5 `Penalty` | 8 | - | 12 | 5 | - | 10 | 5 | 6 | 6 | - | 127 | 1 |
| 13 | John Macak | - | - | 3 | - | - | 4 | - | 6 | 3 | - | 5 | - | 10 | 1 | - | 10 | 4 | 18 | - | 3 | - | 4 | - | - | 18 | - | 6 | 1 `Penalty` | 4 | 1 | 104 | 3 |
| 15 | Samuel Derrxe | 1 | 18 | 6 | 5 | 10 | - | - | 5 | 5 | 2 | 4 | 8 | - | - | - | - | - | - | 5 | - | 10 | 5 | DNF `DNF` | - | - | - | - | 3 | - | - | 88 | 1 |
| 21 | Nicolas Karkels | 4 | 1 `Penalty` | 2 | - | 1 | - | - | - | - | - | 1 | 1 | - | - | - | 1 `Penalty` | - | 1 `Penalty` | 1 | - | 3 `Penalty` | 1 | 6 | - | 5 | 2 | - | - | - | - | 30 |  |
| 22 | Karim Ali | 2 | - | - | - | 3 `Penalty` | - | 1 | - | 4 `Penalty` | - | - | 3 `Penalty` | - | - | - | - | - | - | - | 1 `Penalty` | - | 2 | - | - | 1 `Penalty` | 3 | 2 | 2 `Penalty` | 5 | - | 29 |  |
| 18 | Joe Leech | 10 | - | - | 3 | - | 8 | 2 | - | 1 `Penalty` | 1 | 2 | - | 4 | - | 4 `Penalty` | 2 `Penalty` | - | 3 | - | 4 | 1 | - | - | - | 3 | 1 | - | 4 | 3 | - | 56 |  |
| 17 | Andrea Ivanicova | - | - | - | 6 | - | 10 | - | 8 | - | - | - | - | - | 4 | - | - | 8 | 6 | 8 | - | - | - | DNF `DNF` | - | - | - | 8 | - | - | - | 59 | 1 |
| 20 | Simon Dunco | - | - | 4 | 2 | 2 | - | - | 1 `Penalty` | - | - | - | - | 5 `Penalty` | - | 2 | - | - | - | - | - | - | - | 10 | 1 `Penalty` | - | 4 | - | - | 2 | 4 | 37 |  |
| 19 | Damian Walker | - | - | 1 `Penalty` | - | - | 1 `Penalty` | - | - | 6 `Penalty` | - | 3 | 5 | - | - | 1 | - | 2 | - | - | 2 `Penalty` | 4 `Penalty` | 8 | - | 2 `Penalty` | 6 `Penalty` | - | - | - | DNF `DNF` | - | 41 |  |
|  |  | Gale | Overcast | Overcast | L. Rain | L. Rain | L. Rain | Storm | Overcast | Gale | Storm | H. Rain | Clear | Gale | H. Rain | Freeroam | Clear | L. Rain | Clear | Gale | Clear | Clear | L. Rain | Clear | H. Rain | H. Rain | Overcast | L. Rain | H. Rain | Clear | Freeroam |  |  |
|  |  |  |  |  |  |  |  |  |  |  |  | lost media |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 4 | Stellaris GPRT | 199 `SavedMVD` | 162 `SavedMVD` | 361 `SavedMVD` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 1 | Formula Ferrari | 556 `SavedMVD` | 197 `SavedMVD` | 753 `SavedMVD` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 5 | McLaren FXRT | 200 `SavedMVD` | 151 `SavedMVD` | 351 `SavedMVD` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 3 | Vanwall Racing | 201 `SavedMVD` | 236 `SavedMVD` | 437 `SavedMVD` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 2 | Aston Martin RedBull Racing | 308 `SavedMVD` | 250 `SavedMVD` | 558 `SavedMVD` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 6 | Raven Racing | 90 `SavedMVD` | 119 `SavedMVD` | 209 `SavedMVD` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 7 | NEOM Cyclone Fox Motorsport | 69 `SavedMVD` | 127 `SavedMVD` | 196 `SavedMVD` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 8 | Everest Motorsport | 104 `SavedMVD` | 88 `SavedMVD` | 192 `SavedMVD` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 11 | Blaze Point | 30 `SavedMVD` | 29 `SavedMVD` | 59 `SavedMVD` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 9 | Racing ERA | 56 `SavedMVD` | 59 `SavedMVD` | 115 `SavedMVD` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 10 | VW ID Racing Team | 37 `SavedMVD` | 41 `SavedMVD` | 78 `SavedMVD` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |


## Season 8

> Source grid: 86 rows x 34 cols - 4 block(s).
>
> Colour legend for this season: **D9EAD3** = `SavedMVD`, **FFF2CC** = `MVD`, **D5A6BD** = `DNQ`, **B7B7B7** = `DNF`, **E06666** = `Penalty`

### Season 8 — Driver values & earnings
_sheet rows 1–23_

| Rank (ch.): | Rank: | Driver: | Starting value: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Championship end result: | Earnings: | Total value: | AH |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | Mateo Riccu | 25200000 | 200000 | 200000 | 300000 | -100000 `MVD` | -100000 `DNQ` | -100000 | -100000 `DNQ` | 500000 | -200000 | 0 | 300000 | 200000 | -100000 `DNQ` | 0 | 500000 | 200000 | -100000 `DNQ` | 500000 | -300000 | -300000 | -100000 `DNQ` | -100000 `DNQ` | 200000 | 300000 | 5000000 | 6800000 | 32000000 `Penalty` | Green = SavedMVD `SavedMVD` |
| 2 | 3 | Darius Kucej | 17900000 | -100000 | -300000 | 500000 | 500000 | 500000 | 500000 | -200000 `MVD` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 200000 | 0 | -100000 `DNQ` | -100000 | -100000 `DNQ` | 500000 | 200000 | -100000 `MVD` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 200000 | 500000 | -100000 `DNQ` | 3000000 | 4900000 | 22800000 `Penalty` | Yellow = MVD `MVD` |
| 3 | 11 | Andrea Ivanicova | 1500000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `DNQ` | -100000 `DNQ` | 200000 | 0 | -100000 `DNQ` | 500000 | 500000 | 500000 | 200000 | 0 | -100000 `DNQ` | 100000 | -100000 `DNQ` | 200000 | 0 | 100000 | -100000 `DNQ` | -100000 `DNQ` | 200000 | 2000000 | 3900000 | 5400000 `Penalty` | Purple = DNQ `DNQ` |
| 4 | 8 `Penalty` | Anton Yakushev `Penalty` | 6900000 | -100000 `DNQ` | -100000 | -200000 | 100000 | 100000 | -200000 | -100000 `DNQ` | -100000 `DNQ` | 100000 | 500000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 300000 | -300000 `MVD` | 100000 | 300000 | 100000 | 100000 | -100000 `DNQ` | 200000 | 100000 | -100000 `DNQ` | 0 | 1000000 | 1400000 | 8300000 `Penalty` | Grey = DNF `DNF` |
| 5 | 6 `Penalty` | Theo Thomas `Penalty` | 10300000 | 0 | 500000 | -100000 `DNQ` | -100000 `DNQ` | 200000 | 100000 | 0 | 0 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 | -100000 `DNQ` | -100000 | 0 | 100000 | -200000 | -100000 | -100000 `DNQ` | 300000 | -200000 `MVD` | -100000 `DNQ` | 800000 | 900000 | 11200000 `Penalty` |  |
| 6 | 5 `Penalty` | Charles Csuz `Penalty` | 16000000 | 300000 | -100000 `MVD` | -100000 `DNQ` | -100000 | -300000 | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -200000 | -100000 `DNQ` | 0 | 0 | 100000 | 200000 | -100000 `DNQ` | 100000 | -100000 `DNQ` | 500000 | 200000 | -100000 `DNQ` | -100000 `DNQ` | 300000 | -200000 | 600000 | 400000 | 16400000 `Penalty` | End result pay EQ |
| 7 | 1 `Penalty` | Jodie Higgins `Penalty` | 39800000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 | 100000 | 0 | -100000 | -300000 | -200000 | -100000 `DNQ` | 0 | 500000 | -100000 | -100000 `DNQ` | 100000 | 0 | 500000 | 100000 | 0 | 400000 | -100000 | 39700000 `Penalty` | In debt |
| 8 | 7 `Penalty` | John Macak `Penalty` | 10100000 | -100000 | -100000 | -100000 `DNQ` | 0 | -200000 | 300000 | 500000 | -100000 `DNQ` | 200000 | -300000 | 100000 | -100000 | 0 | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 | -200000 | -100000 `DNQ` | -100000 `DNQ` | 300000 | 100000 | -100000 `MVD` | 0 | 300000 | 100000 | 10200000 `Penalty` |  |
| 9 | 10 `Penalty` | Andrew Merimen `Penalty` | 5800000 | 100000 | -100000 `DNQ` | 100000 | 300000 | -100000 `MVD` | -100000 `DNQ` | 100000 | -100000 `DNQ` | 500000 | -100000 `DNQ` | 0 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 | 0 | 300000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 200000 | 400000 | 6200000 `Penalty` | 1st place |
| 10 | 15 `Penalty` | Ramon Pooken `Penalty` | 1500000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 100000 | 0 | 300000 | -100000 `DNQ` | -100000 | 0 | 0 | 0 | 0 | -100000 `DNQ` | 300000 | 100000 | 0 | -100000 | -100000 `DNQ` | -100000 | 500000 | 200000 | 300000 | 1800000 `Penalty` | 2nd place |
| 11 | 12 `Penalty` | Samuel Frinz `Penalty` | 5100000 | -100000 `DNQ` | 0 | 0 | 0 | -100000 `DNQ` | 100000 | 200000 | -100000 `MVD` | -100000 `DNQ` | 200000 | -100000 `MVD` | 300000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | 0 | -100000 `DNQ` | 0 | -500000 | 4600000 `Penalty` | 3rd place |
| 12 | 14 `Penalty` | Matthew Stevens `Penalty` | 3000000 | -100000 `DNQ` | -100000 `DNQ` | 200000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | 300000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 500000 | -100000 `DNQ` | 100000 | 0 `SavedMVD` | 0 | -200000 | 2800000 `Penalty` | Fastest lap |
| 13 | 4 `Penalty` | Mark GEmers `Penalty` | 19600000 | -100000 | 300000 | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | 300000 | -100000 `DNQ` | -100000 `DNQ` | -300000 | -100000 `DNQ` | 200000 | -400000 `MVD` | -100000 `DNQ` | 300000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -1200000 | 18400000 `Penalty` | Grey = DNF `DNF` |
| 14 | 17 `Penalty` | Samuel Darrxe `Penalty` | 1500000 | -100000 `DNQ` | 100000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | -100000 `DNQ` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 0 | -500000 | 1000000 `Penalty` | Red = Penalty `Penalty` |
| 15 | 16 `Penalty` | Elliot Higgins `Penalty` | 2100000 | 500000 | -100000 `MVD` | 0 | 200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `MVD` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 | -100000 `DNQ` | -100000 | 0 | -400000 | 1700000 `Penalty` | DARK RED = DNF Penalty |
| 16 | 9 `Penalty` | Samuel Dan `Penalty` | 8300000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 100000 | 200000 | -100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 300000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 100000 | 0 | -700000 | 7600000 `Penalty` |  |
| 17 | 18 `Penalty` | Karim Ali `Penalty` | 1500000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 500000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -700000 | 800000 `Penalty` |  |
| 18 | 13 `Penalty` | Chris Brownlee `Penalty` | 4800000 | -100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 500000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | 200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -800000 | -1800000 | 3000000 `Penalty` |  |
| 19 | 19 `Penalty` | Eric Villenueve `Penalty` | 1500000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 0 | -100000 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 100000 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -1100000 | 400000 `Penalty` |  |
| 20 | 20 `Penalty` | Joe Leech `Penalty` | 1500000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 | 0 | -100000 `DNQ` | 0 | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | -1500000 | 0 `Penalty` |  |
| 21 | 21 `Penalty` | Vitek Vencl `Penalty` | 1500000 | -100000 `DNQ` | 100000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -1500000 | 0 `Penalty` |  |
| 22 | 22 `Penalty` | Nathalie Cruz `Penalty` | 1500000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 | -100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -1500000 | 0 `Penalty` |  |

### Season 8 — Driver points per race
_sheet rows 25–49_

| B | C | Vermilion | Mexico-Aire | Martinhall | Ares | Butterfly | Greenstone | Silverwood | ZeroOne | Metro | Mulege Int. | Castello | Grand Lluvia | Stellar | Aurora Bay | FA Citcuit | Phoenixville | Airen City | Horizon | Calderring | Mirai | Guanajuato | Sahara | Velocity | Lotus | AB | AD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Championship end result: | Fastest lap points: |
| 1 | Mateo Riccu | 16 | 16 | 18 | 8 | - | 4 | - | 25 | 3 | 6 | 18 | 16 | - | 10 | 25 | 16 | - | 25 | 2 | 1 | - | - | 16 | 18 | 249 | 6 |
| 11 | Samuel Frinz | - | 8 | 4 | 3 | - | 12 | 16 | 4 | - | 16 | 5 | 18 | - | 2 | - | 4 | - | 6 | - | - | - | 2 | 4 | - | 104 |  |
| 5 | Theo Thomas | 8 | 25 | - | - | 16 | 10 | 8 | 8 | 6 | 8 | - | - | 18 | 4 | - | 2 | 8 | 10 | 1 | 2 | - | 18 | 2 | - | 158 | 4 |
| 4 | Anton Yakushev | - | 3 | 1 | 10 | 12 | 1 | - | - | 12 | 25 | - | - | - | 18 | 1 | 12 | 18 | 12 | 12 | - | 16 | 10 | - | 8 | 171 |  |
| 2 | Darius Kucej | 5 | 1 | 25 | 25 | 25 | 25 | 4 | - | - | - | 16 | 10 | - | 5 | - | 25 | 16 | 8 | - | - | - | 16 | 25 | - | 233 | 2 |
| 6 | Charles Csuz | 18 | 6 | - | 4 | 2 | 5 | - | - | - | 3 | - | 6 | 8 | 12 | 16 | - | 12 | - | 25 | 16 | - | - | 18 | 3 | 154 |  |
| 7 | Jodie Higgins | 6 | - | - | - | - | 3 | - | - | 5 | 12 | 8 | 4 | 1 | 3 | - | 10 | 25 | 5 | - | 12 | 8 | 25 | 12 | 10 | 150 | 1 |
| 18 | Chris Brownlee | 1 | - | 3 | - | - | - | 2 | - | 1 | - | - | - | - | 25 | 12 | - | - | 16 | - | - | - | - | 8 | 5 | 73 |  |
| 13 | Mark Gemers | 4 | 18 | 5 | - | - | - | 12 | 18 | - | - | 1 | - | 16 | 1 | - | 18 | - | - | - | - | - | 4 | - | - | 98 | 1 |
| 8 | John Macak | 2 | 4 | - | 6 | 1 | 18 | 25 | - | 16 | 1 | 12 | 3 | 6 | - | 10 | - | 2 | 1 | - | - | 18 | 12 | 5 | 6 | 148 |  |
| 10 | Ramon Pooken | - | - | - | - | - | 8 | - | 12 | 4 | 18 | - | 1 | 2 | 6 | 6 | 5 | - | 18 | 10 | 8 | 1 | - | 1 | 25 | 127 | 2 |
| 15 | Elliot Higgins | 25 | 2 | 2 | 16 | - | - | - | 2 | - | 4 | 10 | - | - | - | 18 | 3 | 3 | - | - | - | 5 | 1 | - | 1 | 93 | 1 |
| 16 | Samuel Dan | - | - | - | 5 | 10 | 16 | 3 | - | - | 5 | - | - | 10 | - | - | - | 6 | - | 18 | - | 6 | - | - | 12 | 93 | 2 |
| 9 | Andrew Merimen | 12 | - | 10 | 18 | 3 | - | 10 | - | 25 | - | 4 | 5 | 5 | - | - | 8 | - | 2 | 3 | 18 | - | 5 | - | - | 128 |  |
| 12 | Matthew Stevens | - | - | 16 | 12 | - | - | - | 10 | 18 | - | 2 | - | - | - | - | - | 5 | - | - | - | 25 | - | 10 | 2 | 101 | 1 |
| 14 | Samuel Derrxe | - | 12 | 8 | - | - | - | 18 | - | - | 2 | 6 | 2 | - | 8 | 2 | 6 | 4 | 4 | 4 | 6 | - | 8 | - | 4 | 95 | 1 |
| 20 | Joe Leech | 3 | - | - | 1 | 8 | - | 5 | 1 | - | - | - | 8 | 4 | - | 3 | - | - | - | 8 | - | - | 6 | 6 | - | 54 | 1 |
| 19 | Eric Villenueve | - | - | 6 | - | 5 | 2 | 1 | 5 | 2 | - | - | 12 | - | - | 5 | - | - | - | 6 | 10 | 4 | 3 | - | - | 61 |  |
| 3 | Andrea Ivanicova | 10 | - | - | - | 18 | - | - | 16 | 8 | - | 25 | 25 | 25 | 16 | 8 | - | 10 | - | 16 | 4 | 12 | - | - | 16 | 209 |  |
| 17 | Karim Ali | - | 5 | - | - | 4 | - | - | - | 10 | 10 | - | - | 12 | - | - | - | - | - | 5 | 25 | 10 | - | - | - | 83 | 2 |
| 22 | Nathalie Cruz | - | - | - | 2 | 6 | 6 | - | 3 | - | - | 3 | - | 3 | - | 4 | 1 | 1 | - | - | 5 | 3 | - | 3 | - | 40 |  |
| 21 | Vitek Vencl | - | 10 | 12 | - | - | - | 6 | 6 | - | - | - | - | - | - | - | - | - | 3 | - | 3 | 2 | - | - | - | 42 |  |
|  |  | Cloudy Post | L. Rain | Fog | Cloudy Post | Fog | L. Rain | L. Rain | Gale | L. Rain | L. Rain | Clear | Overcast | Storm | Clear | Freeroam | L. Rain | L. Rain | Overcast | Clear | Clear | Clear | Sandstorm | H. Rain | Clear |  |  |

### Season 8 — Constructor standings
_sheet rows 51–73_

| Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: | H | Quarter-season standings: | K | N | Half-season standings: | Q | T | 3Quarter-season standings: | W | AA | Season finale standings: | AD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | Formula Ferrari | 249 `SavedMVD` | 104 `SavedMVD` | 353 `SavedMVD` | 1 | Darius Kucej | /\ 4 | 1 | Darius Kucej | -- | 1 | Mateo Riccu | /\ 1 | 1 | Mateo Riccu | -- |
| 3 | Aston Martin RedBull Racing | 158 `SavedMVD` | 171 `SavedMVD` | 329 `SavedMVD` | 2 | Mateo Riccu | \/ 1 | 2 | Mateo Riccu | -- | 2 | Darius Kucej | \/ 1 | 2 | Darius Kucej | -- |
| 1 | Vanwall Racing | 233 `SavedMVD` | 154 `SavedMVD` | 387 `SavedMVD` | 3 | Theo Thomas | \/ 1 | 3 | Andrea Ivanicova | /\ 8 | 3 | Andrea Ivanicova | -- | 3 | Andrea Ivanicova | -- |
| 6 | Stellaris GPRT | 150 `SavedMVD` | 73 `SavedMVD` | 223 `SavedMVD` | 4 | Elliot Higgins | /\ 11 | 4 | Theo Thomas | \/ 1 | 4 | Theo Thomas | -- | 4 | Anton Yakushev | /\ 1 |
| 5 | McLaren FXRT | 98 `SavedMVD` | 148 `SavedMVD` | 246 `SavedMVD` | 5 | Andrew Merimen | /\ 6 | 5 | John Macak | /\ 3 | 5 | Anton Yakushev | /\ 3 | 5 | Theo Thomas | \/ 1 |
| 8 | Raven Racing | 127 `SavedMVD` | 93 `SavedMVD` | 220 `SavedMVD` | 6 | Charles Csuz | \/ 2 | 6 | Andrew Merimen | \/ 1 | 6 | John Macak | \/ 1 | 6 | Charles Csuz | /\ 4 |
| 7 | NEOM Cyclone Fox Motorsport | 93 `SavedMVD` | 128 `SavedMVD` | 221 `SavedMVD` | 7 | Samuel Dan | /\ 9 | 7 | Samuel Frinz | /\ 5 | 7 | Andrew Merimen | \/ 1 | 7 | Jodie Higgins | /\ 5 |
| 9 | Everest Motorsport | 101 `SavedMVD` | 95 `SavedMVD` | 196 `SavedMVD` | 8 | John Macak | /\ 5 | 8 | Anton Yakushev | /\ 5 | 8 | Samuel Frinz | \/ 1 | 8 | John Macak | \/ 2 |
| 10 | Alpine | 54 `SavedMVD` | 61 `SavedMVD` | 115 `SavedMVD` | 9 | Mark Gemers | \/ 3 | 9 | Elliot Higgins | \/ 5 | 9 | Mark Gemers | /\ 1 | 9 | Andrew Merimen | \/ 2 |
| 4 | Lotus Formula X | 209 `SavedMVD` | 83 `SavedMVD` | 292 `SavedMVD` | 10 | Matthew Stevens | -- | 10 | Mark Gemers | \/ 1 | 10 | Charles Csuz | /\ 3 | 10 | Ramon Pooken | /\ 3 |
| 11 | Team Mugen | 40 `SavedMVD` | 42 `SavedMVD` | 82 `SavedMVD` | 11 | Andrea Ivanicova | /\ 6 | 11 | Matthew Stevens | \/ 1 | 11 | Elliot Higgins | \/ 2 | 11 | Samuel Frinz | \/ 4 |
|  |  |  |  |  | 12 | Samuel Frinz | \/ 4 | 12 | Samuel Derrxe | /\ 3 | 12 | Jodie Higgins | /\ 4 | 12 | Matthew Stevens | /\ 3 |
|  |  |  |  |  | 13 | Anton Yakushev | \/ 10 | 13 | Charles Csuz | \/ 7 | 13 | Ramon Pooken | /\ 1 | 13 | Mark Gemers | \/ 4 |
|  |  |  |  |  | 14 | Vitek Vencl | x | 14 | Ramon Pooken | /\ 7 | 14 | Samuel Derrxe | \/ 2 | 14 | Samuel Derrxe | -- |
|  |  |  |  |  | 15 | Samuel Derrxe | \/ 1 | 15 | Samuel Dan | \/ 8 | 15 | Matthew Stevens | \/ 4 | 15 | Elliot Higgins | \/ 4 |
|  |  |  |  |  | 16 | Nathalie Cruz | x | 16 | Jodie Higgins | /\ 4 | 16 | Chris Brownlee | /\ 6 | 16 | Samuel Dan | /\ 1 |
|  |  |  |  |  | 17 | Eric Villenueve | x | 17 | Vitek Vencl | \/ 3 | 17 | Samuel Dan | \/ 2 | 17 | Karim Ali | /\ 1 |
|  |  |  |  |  | 18 | Joe Leech | -- | 18 | Eric Villenueve | \/ 1 | 18 | Karim Ali | /\ 1 | 18 | Chris Brownlee | \/ 2 |
|  |  |  |  |  | 19 | Karim Ali | /\ 3 | 19 | Karim Ali | -- | 19 | Eric Villenueve | \/ 1 | 19 | Eric Villenueve | -- |
|  |  |  |  |  | 20 | Jodie Higgins | \/ 13 | 20 | Joe Leech | \/ 2 | 20 | Vitek Vencl | \/ 3 | 20 | Joe Leech | /\ 1 |
|  |  |  |  |  | 21 | Ramon Pooken | \/ 9 | 21 | Nathalie Cruz | \/ 5 | 21 | Joe Leech | \/ 1 | 21 | Vitek Vencl | \/ 1 |
|  |  |  |  |  | 22 | Chris Brownlee | \/ 13 | 22 | Chris Brownlee | -- | 22 | Nathalie Cruz | \/ 1 | 22 | Nathalie Cruz | -- |

### Season 8 — Additional data
_sheet rows 75–86_

| H | Quarter-season standings: | K | N | Half-season standings: | Q | T | 3Quarter-season standings: | W | AA | Season finale standings: | AD |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Vanwall Racing `SavedMVD` | /\ 2 | 1 | Formula Ferrari `SavedMVD` | /\ 1 | 1 | Formula Ferrari `SavedMVD` | -- | 1 | Vanwall Racing | /\ 1 |
| 2 | Formula Ferrari `SavedMVD` | \/ 1 | 2 | Vanwall Racing `SavedMVD` | \/ 1 | 2 | Vanwall Racing `SavedMVD` | -- | 2 | Formula Ferrari | \/ 1 |
| 3 | Aston Martin RB Racing `SavedMVD` | \/ 1 | 3 | Aston Martin RB Racing `SavedMVD` | -- | 3 | Aston Martin RB Racing `SavedMVD` | -- | 3 | Aston Martin RB Racing | -- |
| 4 | NEOM Cyclone Fox MS `SavedMVD` | /\ 3 | 4 | McLaren FXRT `SavedMVD` | /\ 1 | 4 | Lotus Formula X `SavedMVD` | /\ 1 | 4 | Lotus Formula X `SavedMVD` | -- |
| 5 | McLaren FXRT `SavedMVD` | -- | 5 | Lotus Formula X `SavedMVD` | /\ 3 | 5 | McLaren FXRT `SavedMVD` | \/ 1 | 5 | McLaren FXRT `SavedMVD` | -- |
| 6 | Raven Racing `SavedMVD` | -- | 6 | NEOM Cyclone Fox MS `SavedMVD` | \/ 2 | 6 | Raven Racing `SavedMVD` | /\ 2 | 6 | Stellaris GPRT `SavedMVD` | /\ 2 |
| 7 | Everest Motorsport `SavedMVD` | /\ 1 | 7 | Everest Motorsport `SavedMVD` | -- | 7 | NEOM Cyclone Fox MS `SavedMVD` | \/ 1 | 7 | NEOM Cyclone Fox MS `SavedMVD` | -- |
| 8 | Lotus Formula X `SavedMVD` | x | 8 | Raven Racing `SavedMVD` | \/ 2 | 8 | Stellaris GPRT `SavedMVD` | /\ 3 | 8 | Raven Racing `SavedMVD` | \/ 2 |
| 9 | Team Mugen `SavedMVD` | x | 9 | Alpine `SavedMVD` | /\ 1 | 9 | Everest Motorsport `SavedMVD` | \/ 2 | 9 | Everest Motorsport `SavedMVD` | -- |
| 10 | Alpine `SavedMVD` | \/ 1 | 10 | Team Mugen `SavedMVD` | \/ 1 | 10 | Alpine `SavedMVD` | \/ 1 | 10 | Alpine `SavedMVD` | -- |
| 11 | Stellaris GPRT `SavedMVD` | \/ 7 | 11 | Stellaris GPRT `SavedMVD` | -- | 11 | Team Mugen `SavedMVD` | \/ 1 | 11 | Team Mugen `SavedMVD` | -- |


## Season 9

> Source grid: 86 rows x 34 cols - 4 block(s).
>
> Colour legend for this season: **D9EAD3** = `SavedMVD`, **FFF2CC** = `MVD`, **D5A6BD** = `DNQ`, **B7B7B7** = `DNF`, **E06666** = `Penalty`

### Season 9 — Driver values & earnings
_sheet rows 1–23_

| Rank (ch.): | Rank: | Driver: | Starting value: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Championship end result: | Earnings: | Total value: | AH |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | Mark Gemers | 18400000 | -300000 | 200000 | 300000 | -200000 `MVD` | 500000 | -100000 `MVD` | 0 | 300000 | -100000 `DNQ` | 500000 | 500000 | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `DNQ` | 0 | 100000 | -100000 `DNQ` | -200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 200000 | 5000000 | 6200000 | 24600000 `Penalty` | Green = SavedMVD `SavedMVD` |
| 2 | 5 | Charles Csuz | 16400000 | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | 300000 | -100000 `DNQ` | -100000 `DNQ` | 500000 | 200000 | -300000 | 0 | 100000 | 300000 | 500000 | 200000 | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | 200000 | 300000 | -100000 | -100000 | -300000 | 3000000 | 4000000 | 20400000 `Penalty` | Yellow = MVD `MVD` |
| 3 | 7 | Andrea Ivanicova | 5400000 | -100000 | -100000 `DNQ` | 200000 | 100000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | 300000 | -100000 `DNQ` | -100000 `DNQ` | 500000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 500000 | 500000 | 500000 | 200000 | 300000 | 2000000 | 3900000 | 9300000 `Penalty` | Purple = DNQ `DNQ` |
| 4 | 6 `Penalty` | Theo Thomas `Penalty` | 11200000 | -100000 `DNQ` | 300000 | -100000 `MVD` | -100000 `DNQ` | 0 | 100000 | -100000 `MVD` | 100000 | -100000 | 0 | 0 | -100000 | 200000 | -100000 `DNQ` | 300000 | 500000 | 200000 | -200000 `MVD` | -100000 `DNQ` | -100000 `DNQ` | 0 | 100000 | 100000 | -100000 `DNQ` | 1000000 | 1700000 | 12900000 `Penalty` | Grey = DNF `DNF` |
| 5 | 2 `Penalty` | Mateo Riccu `Penalty` | 32000000 | -100000 | -100000 | -300000 | -100000 `DNQ` | 200000 | -100000 `DNQ` | -300000 | -300000 | -100000 | -100000 `DNQ` | 300000 | -100000 `DNQ` | -300000 | -100000 `DNQ` | 500000 | 100000 | 0 | -100000 | 500000 | -100000 `DNQ` | 1000000 | -200000 `MVD` | 500000 | -100000 `MVD` | 800000 | 1400000 | 33400000 `Penalty` |  |
| 6 | 4 `Penalty` | Darius Kucej `Penalty` | 22800000 | -100000 `DNQ` | -100000 `DNQ` | 500000 | -100000 `DNQ` | -100000 `DNQ` | -300000 | 500000 | -200000 `MVD` | -100000 `DNQ` | 200000 | -100000 `DNQ` | 0 | -200000 | 0 | -100000 `DNQ` | 0 | 300000 | 500000 | 100000 | -100000 `DNQ` | -300000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 600000 | 600000 | 23400000 `Penalty` | End result pay EQ |
| 7 | 1 `Penalty` | Jodie Higgins `Penalty` | 39700000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -300000 | 200000 | -200000 | 0 | 500000 | -100000 `DNQ` | 200000 | -100000 `DNQ` | -100000 | 200000 | -100000 `MVD` | 300000 | 500000 | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -200000 | -100000 | 400000 | 200000 | 39900000 `Penalty` | In debt |
| 8 | 11 `Penalty` | Andrew Merimen `Penalty` | 6200000 | 200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | 100000 | -100000 `DNQ` | 200000 | 300000 | 100000 | -100000 | -100000 `DNQ` | 0 | -100000 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 200000 | -200000 `SavedMVD` | 100000 | -200000 | -100000 `DNQ` | 100000 | 300000 | 100000 | 6300000 `Penalty` |  |
| 9 | 10 `Penalty` | Samuel Dan `Penalty` | 7600000 | 300000 | -100000 `DNQ` | 100000 | -100000 | -100000 `DNQ` | -100000 `DNQ` | 200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 500000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 | -100000 | -100000 `DNQ` | 300000 | 100000 | -100000 `DNQ` | 200000 | -100000 `DNQ` | -100000 `DNQ` | 200000 | 300000 | 7900000 `Penalty` | 1st place |
| 10 | 9 `Penalty` | Anton Yakushev `Penalty` | 8300000 | -100000 `DNQ` | 500000 | -100000 `DNQ` | -100000 `DNQ` | 200000 | -100000 `DNQ` | -200000 | -100000 `DNQ` | -200000 | -100000 | 0 | 0 | -100000 `DNQ` | -100000 | 0 | 0 | 100000 | 300000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 | 300000 | -100000 `DNQ` | 200000 | 0 | 8300000 `Penalty` | 2nd place |
| 11 | 12 `Penalty` | Samuel Frinz `Penalty` | 4600000 | 0 | -100000 `DNQ` | 100000 | 300000 | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `DNQ` | -100000 `DNQ` | 0 | 100000 | 200000 | -200000 `MVD` | 100000 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 100000 | -100000 `MVD` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 | 4500000 `Penalty` | 3rd place |
| 12 | 15 `Penalty` | Karim Ali `Penalty` | 1500000 | 500000 | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 500000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 300000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 300000 | -100000 `DNQ` | 0 | 0 | 100000 | 1600000 `Penalty` | Fastest lap |
| 13 | 16 `Penalty` | Ramon Pooken `Penalty` | 1800000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | 100000 | -100000 `DNQ` | 100000 | 200000 | -100000 `MVD` | 0 | 0 | -100000 `DNQ` | 200000 | 0 | 0 | -100000 `DNQ` | 0 | -700000 | 1100000 `Penalty` | Grey = DNF `DNF` |
| 14 | 13 `Penalty` | Matthew Stevens `Penalty` | 2800000 | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | 0 | 300000 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 200000 | -100000 `DNQ` | 100000 | 0 | 100000 | -100000 `DNQ` | 0 | 0 | -500000 | 2300000 `Penalty` | Red = Penalty `Penalty` |
| 15 | 8 `Penalty` | John Macak `Penalty` | 10200000 | 0 | -100000 | 0 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 100000 | -200000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -200000 | 0 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 500000 | 0 | -1000000 | 9200000 `Penalty` | DARK RED = DNF Penalty |
| 16 | 18 `Penalty` | Joe Leech `Penalty` | 1500000 | 100000 | -100000 `MVD` | -100000 `DNQ` | 100000 | 100000 | 0 | 0 | 0 | 0 | -100000 `DNQ` | 0 | 0 | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | 0 | -600000 | 900000 `Penalty` |  |
| 17 | 17 `Penalty` | Elliot Higgins `Penalty` | 1700000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 500000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | -700000 | 1000000 `Penalty` |  |
| 18 | 14 `Penalty` | Chris Brownlee `Penalty` | 3000000 | -100000 `DNQ` | 0 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -1100000 | 1900000 `Penalty` |  |
| 19 | 19 `Penalty` | Eric Villenueve `Penalty` | 1500000 | 0 | 100000 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | 0 | -100000 `DNQ` | 100000 | 0 | -1000000 | 500000 `Penalty` |  |
| 20 | 21 `Penalty` | Nathalie Cruz `Penalty` | 1000000 | 100000 | 0 | -100000 `DNQ` | -100000 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | 0 | 0 | -100000 `DNQ` | 0 | -1400000 | -400000 |  |
| 21 | 22 `Penalty` | Vitek Vencl `Penalty` | 1000000 | 0 | 100000 | -100000 `DNQ` | 0 | 100000 | -100000 `MVD` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -500000 `DNF` | -100000 `DNQ` | -100000 `DNQ` | -100000 | -500000 `DNF` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | 0 | -2400000 | -1400000 |  |
| 22 | 20 `Penalty` | Samuel Derrxe `Penalty` | 1500000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -1500000 | 0 `Penalty` |  |

### Season 9 — Driver points per race
_sheet rows 25–49_

| B | C | Vermilion | Mexico-Aire | Martinhall | Ares | Badlands | Greenstone | Silverwood | ZeroOne | Metro | Mulege Int. | Castello | Grand Lluvia | Stellar | Aurora Bay | FA Citcuit | Phoenixville | Airen City | Horizon | Calderring | Mirai | Guanajuato | Sahara | Velocity | Lotus | AB | AD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Championship end result: | Fastest lap points: |
| 6 | Darius Kucej | - | - | 25 | - | - | 1 | 25 | 4 | - | 16 | - | 10 | 3 | 10 | - | 6 | 18 | 25 | 12 | - | 2 | - | - | - | 160 | 3 |
| 2 | Charles Csuz | - | - | 4 | - | 18 | - | - | 25 | 16 | 2 | 10 | 12 | 18 | 25 | 16 | - | - | 12 | - | 16 | 18 | 5 | 5 | 1 | 204 | 1 |
| 5 | Mateo Riccu | 5 | 4 | 2 | 16 | - | 8 | - | 2 | 5 | - | 18 | - | 2 | - | 25 | 12 | 8 | 5 | 25 | - | 12 | 4 | 25 | 6 | 185 | 1 |
| 11 | Samuel Frinz | 3 | - | 10 | 18 | - | - | 18 | - | - | 3 | 12 | 16 | 1 | 12 | - | 4 | 4 | - | 10 | 3 | - | - | 8 | - | 122 |  |
| 4 | Theo Thomas | - | 18 | 8 | - | 6 | 10 | 5 | 12 | 3 | 5 | 8 | 4 | 16 | - | 18 | 25 | 16 | 2 | - | - | 8 | 10 | 12 | - | 187 | 1 |
| 10 | Anton Yakushev | - | 25 | - | - | 16 | - | 1 | - | 1 | 6 | 6 | 6 | - | 3 | 8 | 5 | 10 | 18 | - | - | 6 | 2 | 18 | - | 131 |  |
| 3 | Andrea Ivanicova | 1 | - | 16 | 10 | 8 | - | - | - | 10 | 18 | - | - | 25 | - | - | - | - | - | - | 25 | 25 | 25 | 16 | 18 | 198 | 1 |
| 12 | Karim Ali | 25 | 1 | - | - | - | 25 | 6 | - | - | - | - | 18 | 8 | - | - | - | - | 3 | - | - | 3 | 18 | - | 8 | 116 | 1 |
| 1 | Mark Gemers | 2 | 16 | 18 | 4 | 25 | 6 | 10 | 18 | - | 25 | 25 | - | - | 18 | - | 10 | 12 | - | 3 | - | - | - | - | 16 | 211 | 3 |
| 15 | John Macak | 6 | 3 | 5 | 8 | - | 5 | - | - | 12 | 1 | - | 5 | - | - | - | 1 | 5 | 8 | - | 5 | - | - | - | 25 | 91 | 2 |
| 7 | Jodie Higgins | - | - | - | - | 1 | 16 | 3 | 8 | 25 | - | 16 | - | 4 | 16 | 6 | 18 | 25 | - | 4 | - | - | - | 3 | 4 | 151 | 2 |
| 18 | Chris Brownlee | - | 6 | 6 | 6 | - | - | 8 | - | 4 | 4 | - | - | - | - | 2 | 8 | 6 | - | - | 18 | - | - | - | - | 69 | 1 |
| 9 | Samuel Dan | 18 | - | 12 | 3 | - | - | 16 | - | - | - | - | 25 | - | 8 | - | 3 | 2 | - | 18 | 12 | - | 16 | - | - | 137 | 4 |
| 8 | Andrew Merimen | 16 | - | - | - | 3 | 12 | - | 16 | 18 | 12 | 3 | - | 5 | 4 | 5 | - | - | 6 | 16 | 1 | 10 | 1 | - | 12 | 142 | 2 |
| 13 | Ramon Pooken | - | - | - | - | 5 | - | 12 | - | - | - | - | 1 | 12 | - | 12 | 16 | 3 | 4 | 5 | - | 16 | 6 | 4 | - | 96 |  |
| 17 | Elliot Higgins | - | 5 | - | 25 | - | - | 2 | - | - | 10 | 1 | 8 | - | - | 4 | 2 | 1 | - | 2 | 6 | - | - | 6 | 3 | 75 |  |
| 14 | Matthew Stevens | - | - | 1 | - | 4 | 18 | - | 5 | 8 | - | 2 | - | - | 6 | 3 | - | - | 16 | - | 10 | 4 | 12 | - | 5 | 94 |  |
| 22 | Samuel Derrxe | - | - | - | 5 | - | - | - | 10 | - | - | - | - | 6 | 5 | - | - | - | 10 | - | 2 | - | - | - | 2 | 41 | 1 |
| 16 | Joe Leech | 10 | 2 | - | 12 | 12 | 3 | - | 3 | 2 | - | 5 | 2 | 10 | - | - | - | - | - | 6 | 8 | - | - | 10 | - | 85 |  |
| 19 | Eric Villenueve | 4 | 12 | 3 | - | - | 4 | 4 | 1 | - | - | - | - | - | 1 | 10 | - | - | - | 8 | 4 | 5 | 3 | - | 10 | 69 |  |
| 20 | Nathalie Cruz | 12 | 8 | - | 1 | 2 | - | - | 6 | 6 | - | 4 | 3 | - | - | - | - | - | - | - | - | 1 | 8 | 2 | - | 53 |  |
| 21 | Vitek Vencl | 8 | 10 | - | 2 | 10 | 2 | - | - | - | 8 | - | - | - | 2 | DNF `DNF` | - | - | 1 | DNF `DNF` | - | - | - | 1 | - | 44 |  |
|  |  | Cloudy-Post | Freeroam | Light Rain | Light Rain | Storm | Overcast | Clear | Cloudy-Post | Clear | Light Rain | Light Rain | Overcast | Storm | Clear | Freeroam | Gale | Clear | Light Rain | Clear | Fog | Freeroam | Freeroam | Storm | Freeroam |  |  |

### Season 9 — Constructor standings
_sheet rows 51–73_

| Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: | H | Quarter-season standings: | K | N | Half-season standings: | Q | S | T | 3Quarter-season standings: | W | AA | Season finale standings: | AD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Vanwall Racing | 160 | 204 | 364 | 1 | Mark Gemers | /\ 12 | 1 | Mark Gemers | -- |  | 1 | Mark Gemers | -- | 1 | Mark Gemers | -- |
| 4 | Formula Ferrari | 185 | 122 | 307 | 2 | Karim Ali | /\ 15 | 2 | Charles Csuz | /\ 13 |  | 2 | Charles Csuz | -- | 2 | Charles Csuz | -- |
| 2 | Aston Martin RedBull Racing | 187 | 131 | 318 | 3 | Theo Thomas | /\ 2 | 3 | Darius Kucej | /\ 10 |  | 3 | Theo Thomas | /\ 3 | 3 | Andrea Ivanicova | /\ 8 |
| 3 | Lotus Formula X | 198 | 116 | 314 | 4 | Anton Yakushev | -- | 4 | Andrew Merimen | /\ 7 |  | 4 | Darius Kucej | \/ 1 | 4 | Theo Thomas | \/ 1 |
| 5 | McLaren FXRT | 211 | 91 | 302 | 5 | Joe Leech | /\ 15 | 5 | Samuel Frinz | /\ 5 |  | 5 | Jodie Higgins | /\ 4 | 5 | Mateo Riccu | /\ 1 |
| 7 | Stellaris GPRT | 151 | 69 | 220 | 6 | Mateo Riccu | \/ 5 | 6 | Theo Thomas | \/ 3 |  | 6 | Mateo Riccu | /\ 6 | 6 | Darius Kucej | \/ 2 |
| 6 | NEOM Motorsport - CycloneFox | 137 | 142 | 279 | 7 | Andrea Ivanicova | \/ 4 | 7 | Samuel Dan | /\ 1 |  | 7 | Anton Yakushev | /\ 4 | 7 | Jodie Higgins | \/ 2 |
| 8 | Raven Racing | 96 | 75 | 171 | 8 | Samuel Dan | /\ 8 | 8 | Karim Ali | \/ 6 |  | 8 | Samuel Frinz | \/ 3 | 8 | Andrew Merimen | /\ 1 |
| 10 | Everest Motorsport | 94 | 41 | 135 | 9 | Vitek Vencl | /\ 12 | 9 | Jodie Higgins | /\ 11 |  | 9 | Andrew Merimen | \/ 5 | 9 | Samuel Dan | /\ 1 |
| 9 | Alpine | 85 | 69 | 154 | 10 | Samuel Frinz | /\ 1 | 10 | Andrea Ivanicova | \/ 3 |  | 10 | Samuel Dan | \/ 3 | 10 | Anton Yakushev | \/ 3 |
| 11 | Team Mugen | 53 | 44 | 97 | 11 | Andrew Merimen | \/ 2 | 11 | Anton Yakushev | \/ 7 |  | 11 | Andrea Ivanicova | \/ 1 | 11 | Samuel Frinz | \/ 3 |
|  |  |  |  |  | 12 | Elliot Higgins | /\ 3 | 12 | Mateo Riccu | \/ 6 |  | 12 | Karim Ali | \/ 4 | 12 | Karim Ali | -- |
|  |  |  |  |  | 13 | Darius Kucej | \/ 11 | 13 | Elliot Higgins | \/ 1 |  | 13 | Ramon Pooken | /\ 8 | 13 | Ramon Pooken | -- |
|  |  |  |  |  | 14 | John Macak | \/ 6 | 14 | Joe Leech | \/ 9 |  | 14 | Matthew Stevens | /\ 4 | 14 | Matthew Stevens | -- |
|  |  |  |  |  | 15 | Charles Csuz | \/ 9 | 15 | John Macak | \/ 1 |  | 15 | John Macak | -- | 15 | John Macak | -- |
|  |  |  |  |  | 16 | Matthew Stevens | \/ 4 | 16 | Nathalie Cruz | /\ 2 |  | 16 | Joe Leech | \/ 2 | 16 | Joe Leech | -- |
|  |  |  |  |  | 17 | Eric Villenueve | /\ 2 | 17 | Vitek Vencl | \/ 8 |  | 17 | Elliot Higgins | \/ 4 | 17 | Elliot Higgins | -- |
|  |  |  |  |  | 18 | Nathalie Cruz | /\ 4 | 18 | Matthew Stevens | \/ 2 |  | 18 | Chris Brownlee | /\ 1 | 18 | Chris Brownlee | -- |
|  |  |  |  |  | 19 | Chris Brownlee | \/ 1 | 19 | Chris Brownlee | -- |  | 19 | Vitek Vencl | \/ 2 | 19 | Eric Villenueve | /\ 2 |
|  |  |  |  |  | 20 | Jodie Higgins | \/ 13 | 20 | Eric Villenueve | \/ 3 |  | 20 | Nathalie Cruz | \/ 4 | 20 | CrazyDoge | -- |
|  |  |  |  |  | 21 | Ramon Pooken | \/ 11 | 21 | Ramon Pooken | -- |  | 21 | Eric Villenueve | \/ 1 | 21 | Vitek Vencl | \/ 2 |
|  |  |  |  |  | 22 | Samuel Derrxe | \/ 8 | 22 | Samuel Derrxe | -- |  | 22 | Samuel Derrxe | -- | 22 | Samuel Derrxe | -- |

### Season 9 — Additional data
_sheet rows 75–86_

| H | Quarter-season standings: | K | N | Half-season standings: | Q | T | 3Quarter-season standings: | W | AA | Season finale standings: | AD |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Mclaren FXRT `SavedMVD` | /\ 4 | 1 | Mclaren FXRT `SavedMVD` | -- | 1 | Vanwall Racing `SavedMVD` | /\ 1 | 1 | Vanwall Racing | -- |
| 2 | Lotus Formula X `SavedMVD` | /\ 2 | 2 | Vanwall Racing `SavedMVD` | /\ 6 | 2 | Aston Martin RedBull Racing `SavedMVD` | /\ 3 | 2 | Aston Martin RedBull Racing | -- |
| 3 | Aston Martin RedBull Racing `SavedMVD` | -- | 3 | NEOM Motorsport - CycloneFox `SavedMVD` | /\ 2 | 3 | McLaren FXRT `SavedMVD` | \/ 2 | 3 | Lotus Formula X | /\ 4 |
| 4 | Formula Ferrari `SavedMVD` | \/ 2 | 4 | Formula Ferrari `SavedMVD` | -- | 4 | Formula Ferrari `SavedMVD` | -- | 4 | Formula Ferrari `SavedMVD` | -- |
| 5 | NEOM Motorsport - CycloneFox `SavedMVD` | /\ 2 | 5 | Aston Martin RedBull Racing `SavedMVD` | \/ 2 | 5 | NEOM Motorsport - CycloneFox `SavedMVD` | \/ 2 | 5 | McLaren FXRT `SavedMVD` | \/ 2 |
| 6 | Alpine `SavedMVD` | /\ 4 | 6 | Lotus Formula X `SavedMVD` | \/ 4 | 6 | Stellaris GPRT `SavedMVD` | /\ 1 | 6 | NEOM Motorsport - CycloneFox `SavedMVD` | \/ 1 |
| 7 | Team Mugen `SavedMVD` | /\ 4 | 7 | Stellaris GPRT `SavedMVD` | /\ 2 | 7 | Lotus Formula X `SavedMVD` | \/ 1 | 7 | Stellaris GPRT `SavedMVD` | \/ 1 |
| 8 | Vanwall Racing `SavedMVD` | \/ 7 | 8 | Team Mugen `SavedMVD` | \/ 1 | 8 | Raven Racing `SavedMVD` | /\ 2 | 8 | Raven Racing `SavedMVD` | -- |
| 9 | Stellaris GPRT `SavedMVD` | \/ 3 | 9 | Alpine `SavedMVD` | \/ 3 | 9 | Everest Motorsport `SavedMVD` | /\ 2 | 9 | Alpine `SavedMVD` | /\ 1 |
| 10 | Raven Racing `SavedMVD` | \/ 2 | 10 | Raven Racing `SavedMVD` | -- | 10 | Alpine `SavedMVD` | \/ 1 | 10 | Everest Motorsport `SavedMVD` | \/ 1 |
| 11 | Everest Motorsport `SavedMVD` | \/ 2 | 11 | Everest Motorsport `SavedMVD` | -- | 11 | Team Mugen `SavedMVD` | \/ 3 | 11 | Team Mugen `SavedMVD` | -- |


## Season 10

> Source grid: 99 rows x 37 cols - 3 block(s).
>
> Colour legend for this season: **D9EAD3** = `SavedValue (0€)`, **FFF2CC** = `MVD (MoveDown)`, **D5A6BD** = `DNS`, **B7B7B7** = `DNF`

### Season 10 — Driver values & earnings
_sheet rows 1–23_

| Rank (ch.): | Rank: | Driver: | Starting value: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Championship end result: | Earnings: | Total value: | AH | AJ | AK |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Mateo Riccu | 33400000 | 200000 | 300000 | -200000 `DNS` | 100000 | -200000 `DNS` | 300000 | 200000 | -200000 `DNS` | 0 | -100000 | -200000 `DNS` | 0 | -200000 `DNS` | 300000 | -200000 `DNS` | -200000 `DNS` | 200000 | 0 | -200000 `DNS` | -100000 | -100000 | 0 | 200000 | 200000 | 3000000 | 3100000 | 36500000 | Green = SavedValue (0€) `SavedValue (0€)` |  | Driver backup list: |
| 2 | 5 | Andrea Ivanicova | 9300000 | -100000 `DNS` | -200000 | -100000 | 500000 | -100000 `DNS` | 300000 | -100000 `DNS` | 100000 | 500000 | 100000 | 300000 | -200000 `MVD (MoveDown)` | 0 | -100000 | 500000 | -100000 `MVD (MoveDown)` | -200000 | 0 | -100000 `DNS` | 200000 | 500000 | 300000 | -100000 `DNS` | 200000 | 5000000 | 7100000 | 16400000 | Yellow = MVD (MoveDown) `MVD (MoveDown)` | 1 | LuminaryBerry |
| 3 | 10 | Samuel Frinz | 4500000 | 0 | 100000 | 0 | 0 | -100000 `DNS` | -100000 `DNS` | 500000 | -100000 `DNS` | -100000 `DNS` | 0 | 0 | -100000 `DNS` | -100000 `DNS` | -100000 `DNS` | -100000 `DNS` | 500000 | 500000 | -100000 `MVD (MoveDown)` | 0 | 500000 | -200000 `MVD (MoveDown)` | 0 | 200000 | 500000 | 2000000 | 3700000 | 8200000 | Purple = DNS `DNS` | 2 | BlackPanthaa |
| 4 | 2 | Mark Gemers `DNF` | 24600000 | -200000 `DNS` | -200000 | -200000 `DNS` | 0 | -200000 `DNS` | -100000 | -100000 | -300000 | 0 | -200000 `DNS` | -100000 | 100000 | 300000 | 200000 | 200000 | 200000 | -100000 `MVD (MoveDown)` | -200000 `DNS` | -200000 `DNS` | 200000 | 0 | 0 | -200000 `DNS` | -200000 `DNS` | 1000000 | -300000 | 24300000 | Grey = DNF `DNF` | 3 | Matus800 |
| 5 | 8 | Samuel Dan `DNF` | 7900000 | -100000 | -100000 `DNS` | -100000 | -100000 `DNS` | -100000 | -100000 `DNS` | -100000 | 500000 | 300000 | 0 `SavedValue (0€)` | -100000 `DNS` | 500000 | -100000 `DNS` | -100000 `DNS` | 100000 | 200000 | -100000 `MVD (MoveDown)` | -100000 `DNS` | -100000 `DNS` | 100000 | 300000 | 500000 | -100000 `DNS` | -100000 `DNS` | 800000 | 1800000 | 9700000 |  | 4 | Adka |
| 6 | 7 | John Macak `DNF` | 9200000 | 100000 | -100000 `DNS` | -100000 | -100000 `DNS` | -100000 `DNS` | -100000 | -100000 `DNS` | -100000 `DNS` | -100000 `DNS` | 500000 | -100000 | -100000 `DNS` | 200000 | -100000 `DNS` | 100000 | 0 | -100000 `DNS` | 500000 | 200000 | -200000 `MVD (MoveDown)` | -100000 `DNS` | -100000 `DNS` | 500000 | -100000 `DNS` | 600000 | 1000000 | 10200000 | End result pay EQ | 5 | Gejmr |
| 7 | 12 | Matthew Stevens `DNF` | 2300000 | 200000 | 100000 | -100000 `DNS` | 100000 | 100000 | -100000 `DNS` | -100000 `DNS` | 0 | 0 | -100000 `DNS` | 0 | 0 | 100000 | -100000 | -100000 `DNS` | -100000 `DNS` | 200000 | -100000 | 300000 | 0 | 200000 | 0 | 0 | -100000 `DNS` | 400000 | 800000 | 3100000 | In debt | 6 | Merimen |
| 8 | 9 | Anton Yakushev `DNF` | 8300000 | 100000 | -100000 `DNS` | 200000 | -100000 `DNS` | 200000 | -100000 `DNS` | 200000 | -100000 `MVD (MoveDown)` | -100000 `DNS` | -100000 | 100000 | -100000 | -100000 `DNS` | -100000 `DNS` | -100000 `DNS` | -100000 `DNS` | 100000 | -100000 `DNS` | 500000 | -100000 `DNS` | 0 | -100000 `DNS` | 0 | 0 | 300000 | 300000 | 8600000 |  | 7 | Spawnpoint |
| 9 | 4 | Charles Csuz `DNF` | 20400000 | 0 | -200000 `DNS` | -200000 `DNS` | -200000 `DNS` | 0 | -200000 `DNS` | -100000 | 0 | -100000 | 200000 | 300000 | -200000 `DNS` | -200000 `DNS` | 0 | 100000 | 0 | -200000 `DNS` | -200000 `DNS` | 0 | 0 | -200000 `DNS` | -200000 `DNS` | -200000 `DNS` | -200000 `DNS` | 200000 | -1800000 | 18600000 | 1st place | 8 | Pooki |
| 10 | 13 | Joe Leech `DNF` | 1500000 | -100000 | 0 | 100000 | -100000 `DNS` | 500000 | 200000 | -100000 | -100000 `DNS` | 0 | -100000 `DNS` | -100000 `DNS` | -100000 `DNS` | 0 | 0 | -100000 `DNS` | 100000 | 0 | -100000 `DNS` | 0 | -100000 `DNS` | -100000 `DNS` | 200000 | 100000 | 0 | 200000 | 300000 | 1800000 | 2nd place | 9 | DonJoewonSong |
| 11 | 3 | Darius Kucej `DNF` | 23400000 | -100000 | -200000 | -200000 `DNS` | 200000 | -100000 | 0 | -300000 | -200000 `DNS` | -200000 `DNS` | -200000 `DNS` | 100000 | -200000 `DNS` | 200000 | -100000 `MVD (MoveDown)` | -200000 `DNS` | -100000 | -200000 `DNS` | 100000 | -200000 `DNS` | -200000 `DNS` | -200000 `DNS` | -200000 `DNS` | 0 | 0 | 0 | -2500000 | 20900000 | 3rd place | 10 | Rexik |
| 12 | 6 | Theo Thomas `DNF` | 12900000 | -100000 | 100000 | -200000 `DNS` | -200000 | -100000 | -100000 | 0 | 200000 | -200000 `DNS` | -200000 `DNS` | -200000 `DNS` | -200000 `DNS` | -200000 `DNS` | -200000 `DNS` | -200000 | -200000 `DNS` | 0 | -200000 `DNS` | 0 | 0 | 0 | 0 | 0 | -200000 `DNS` | 0 | -2400000 | 10500000 | Grey = DNF `DNF` | 11 | Axar |
| 13 | 11 | Andrew Merimen `DNF` | 6300000 | -100000 `DNS` | -100000 `DNS` | 500000 | 0 `SavedValue (0€)` | 0 | 100000 | 100000 | 0 `SavedValue (0€)` | 200000 | -100000 `DNS` | -100000 `DNS` | -200000 | 0 | -100000 `DNS` | 0 | -100000 `DNS` | -100000 `DNS` | -100000 | -100000 `DNS` | -100000 `DNS` | -100000 `DNS` | -100000 | -100000 `DNS` | 0 | 0 | -600000 | 5700000 | DNF Penalty | 12 | FatDonkey |
| 14 | 14 | Samuel Derrxe `DNF` | 1500000 | -100000 `DNS` | -100000 `DNS` | 300000 | 0 | 300000 | -100000 `DNS` | -100000 `DNS` | 0 | -100000 `DNS` | 200000 | -100000 | 100000 | 100000 | -100000 `DNS` | 0 | -100000 `DNS` | -100000 `DNS` | -100000 `DNS` | 0 | -100000 `DNS` | 0 | -100000 `DNS` | -100000 | 0 | 0 | -300000 | 1200000 | Penalty | 13 | MythicalHiro |
| 15 | 15 | Ramon Pooken `DNF` | 1500000 | 0 | 0 | 0 | -100000 `DNS` | -100000 | 0 | -100000 `DNS` | 0 | 0 | 0 | 100000 | 300000 | -100000 `MVD (MoveDown)` | 0 | 0 | -100000 `DNS` | -100000 `DNS` | 0 | -100000 `DNS` | -100000 `DNS` | 100000 | -100000 `DNS` | -100000 `DNS` | 100000 | 0 | -400000 | 1100000 | Fastest Lap | 14 | Cement |
| 16 | 16 | Elliot Higgins `DNF` | 1500000 | -100000 `DNS` | 0 | -100000 `DNS` | 0 | 0 | 100000 | 100000 | -100000 `DNS` | -100000 `DNS` | -100000 `DNS` | -100000 `DNS` | 0 | -100000 `DNS` | 100000 | 0 | 0 | -100000 `DNS` | 100000 | 100000 | 0 | 0 | 0 | -100000 `DNS` | -100000 `DNS` | 0 | -500000 | 1000000 |  | 15 | PlayingSouls |
| 17 | 18 | Simon Dunco `DNF` | 1500000 | 500000 | -100000 `MVD (MoveDown)` | 0 | -100000 `DNS` | -100000 `DNS` | -100000 `DNS` | -100000 `DNS` | 100000 | -100000 `MVD (MoveDown)` | -100000 `DNS` | -100000 `DNS` | 0 | -100000 | 200000 | -100000 | -100000 | 0 | -100000 `DNS` | -100000 | -100000 `DNS` | -100000 `DNS` | -100000 | 0 | 0 | 0 | -800000 | 700000 |  | 16 | Taiger |
| 18 | 19 | Karim Ali `DNF` | 1600000 | -100000 `DNS` | 300000 | -100000 | -100000 `DNS` | -100000 `DNS` | -100000 | -100000 `DNS` | -100000 `DNS` | -100000 | 0 | 0 | 100000 | 0 `SavedValue (0€)` | -100000 `DNS` | -100000 `DNS` | 0 | 0 | 0 | -100000 `DNS` | 0 | -100000 `DNS` | -100000 `DNS` | 100000 | -100000 `DNS` | 0 | -900000 | 700000 |  |  |  |
| 19 | 17 | Chris Brownlee `DNF` | 1900000 | -100000 `DNS` | -100000 `DNS` | -100000 `DNS` | 0 | -100000 `DNS` | -100000 `DNS` | -100000 `DNS` | 200000 | 100000 | -100000 `MVD (MoveDown)` | 0 | -100000 `DNS` | 0 | -100000 `DNS` | 0 | 0 | 0 | 0 | 0 | -100000 `DNS` | -100000 `DNS` | 0 | 0 | -100000 | 0 | -900000 | 1000000 |  |  |  |
| 20 | 20 | Eric Villenueve `DNF` | 1500000 | -100000 `DNS` | -100000 `DNS` | 100000 | -100000 | 0 | 0 | 0 | -100000 `DNS` | -100000 `DNS` | 100000 | -100000 `DNS` | -100000 `DNS` | -100000 `DNS` | 0 | -100000 `DNS` | -100000 `DNS` | -100000 `DNS` | 300000 | -100000 `MVD (MoveDown)` | -100000 | 0 | -100000 `DNS` | -100000 `DNS` | 0 | 0 | -1000000 | 500000 |  |  |  |
|  | 21 | - `DNF` | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |  |  |  |
|  | 22 | - `DNF` | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |  |  |  |

### Season 10 — Driver points per race
_sheet rows 25–86_

| B | C | Vermilion2 | Airen City | Mulege Int. | Butterfly | White Dunes | Martinhall | Ares | ZeroOne | Badlands | Stellar GP | FA Citcuit | Grand Lluvia | Phoenixville | Metro | Horizon | Greenstone | Silverwood | Aurora Bay | Mexico-Aire | Mirai | Guanajuato | Sahara | Velocity | Lotus | AB | AD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rank: | Driver: | Round 1 | Round 2 | Round 3 | Round 4 | Round 5 | Round 6 | Round 7 | Round 8 | Round 9 | Round 10 | Round 11 | Round 12 | Round 13 | Round 14 | Round 15 | Round 16 | Round 17 | Round 18 | Round 19 | Round 20 | Round 21 | Round 22 | Round 23 | Round 24 | Championship end result: | Fastest lap points: |
| 11 | Darius Kucej | 5 | 3 | - | 18 | 5 | 6 | 2 | - | - | - | 16 | - | 18 | 6 | - | 4 | - | 16 | - | - | - | - | 6 | 10 | 115 |  |
| 9 | Charles Csuz | 6 | - | - | - | 10 | - | 5 | 8 | 6 | 18 | 25 | - | - | 8 | 16 | 12 | - | - | 8 | 12 | - | - | - | - | 136 | 2 |
| 12 | Theo Thomas | 4 | 16 | - | 3 | 4 | 5 | 8 | 18 | - | - | - | - | - | - | 3 | - | 10 | - | 12 | 8 | 6 | 10 | 8 | - | 115 |  |
| 8 | Anton Yakushev | 10 | - | 16 | - | 16 | - | 16 | 6 | - | 4 | 10 | 3 | - | - | - | - | 12 | - | 25 | - | 8 | - | 5 | 6 | 137 |  |
| 2 | Andrea Ivanicova | - | 1 | 2 | 25 | - | 18 | - | 12 | 25 | 12 | 18 | 2 | 5 | 4 | 25 | 6 | 1 | 8 | - | 16 | 25 | 18 | - | - | 224 | 1 |
| 5 | Samuel Dan | 2 | - | 3 | - | 2 | - | 3 | 25 | 18 | 1 | - | 25 | - | - | 12 | 16 | 6 | - | - | 10 | 18 | 25 | - | - | 170 | 4 |
| 1 | Mateo Riccu | 18 | 25 | - | 16 | - | 25 | 18 | - | 8 | 6 | - | 8 | - | 25 | - | - | 18 | 12 | - | 5 | 5 | 8 | 18 | 18 | 238 | 5 |
| 3 | Samuel Frinz | 8 | 12 | 5 | 8 | - | - | 25 | - | - | 8 | 8 | - | - | - | - | 25 | 25 | 6 | 3 | 25 | 1 | 6 | 16 | 25 | 206 |  |
| 4 | Mark Gemers | - | 4 | - | 10 | - | 4 | 4 | 1 | 12 | - | 5 | 16 | 25 | 18 | 18 | 18 | 8 | - | - | 18 | 12 | 12 | - | - | 185 |  |
| 7 | John Macak | 12 | - | 4 | - | - | 3 | - | - | - | 25 | 4 | - | 16 | - | 10 | 8 | - | 25 | 16 | 2 | - | - | 25 | - | 151 | 1 |
| 13 | Andrew Merimen | - | - | 25 | 2 | 8 | 10 | 12 | 2 | 16 | - | - | 1 | 8 | - | 8 | - | - | 2 | - | - | - | 2 | - | 8 | 106 | 2 |
| 17 | Simon Dunco | 25 | 2 | 8 | - | - | - | - | 10 | 2 | - | - | 5 | 1 | 16 | 1 | 1 | 4 | - | 1 | - | - | 1 | 4 | 2 | 84 | 1 |
| 19 | Chris Brownlee | - | - | - | 4 | - | - | - | 16 | 10 | 2 | 6 | - | 6 | - | 2 | 2 | 5 | 4 | 5 | - | - | 3 | 2 | 1 | 69 | 1 |
| 16 | Elliot Higgins | - | 5 | - | 5 | 3 | 12 | 10 | - | - | - | - | 6 | - | 12 | 6 | 3 | - | 10 | 10 | 3 | 2 | 5 | - | - | 93 | 1 |
| 15 | Ramon Pooken | 3 | 6 | 6 | - | 1 | 8 | - | 4 | 3 | 2 | 12 | 18 | 2 | 2 | 4 | - | - | 3 | - | - | 10 | - | - | 12 | 97 | 1 |
| 14 | Samuel Derrxe | - | - | 18 | 6 | 18 | - | - | 5 | - | 16 | 1 | 12 | 12 | - | 5 | - | - | - | 4 | - | 4 | - | 1 | 3 | 105 |  |
| 10 | Joe Leech | 1 | 8 | 12 | - | 25 | 16 | 1 | - | 4 | - | - | - | 4 | 5 | - | 10 | 3 | - | 6 | - | - | 16 | 10 | 5 | 127 | 1 |
| 20 | Eric Villenueve | - | - | 10 | 1 | 6 | 2 | 6 | - | - | 10 | - | - | - | 3 | - | - | - | 18 | 2 | 1 | 3 | - | - | 4 | 67 | 1 |
| 6 | Matthew Stevens | 16 | 10 | - | 12 | 12 | - | - | 3 | 5 | - | 3 | 4 | 10 | 1 | - | - | 16 | 1 | 18 | 4 | 16 | 4 | 3 | 16 | 155 | 1 |
| 18 | Karim Ali | - | 18 | 1 | - | - | 1 | - | - | 1 | 5 | 2 | 10 | 3 | - | - | 5 | 2 | 5 | - | 6 | - | - | 12 | - | 72 | 1 |
| 21 | - `DNF` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |  |
| 22 | - `DNF` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |  |
|  |  | H. Rain | Clear | H. Rain | Clear | Clear PostR | Clear | H. Rain | Gale | L. Rain | Overcast | Freeroam | Overcast | Clear | H. Rain | Clear | L. Rain | Clear | L. Rain | Clear | Fog | Freeroam | Sandstorm | Storm | Freeroam |  |  |
|  |  |  |  |  | lost media |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: |  |  | Quarter-season standings: |  |  |  |  |  | Half-season standings: |  |  |  |  |  | 3Quarter-season standings: |  |  |  |  |  |  | Season finale standings: |  |
| 5 | Vanwall Racing | 115 | 136 | 251 |  | 1 | Mateo Riccu |  | /\ 4 |  |  | 1 | Mateo Riccu |  | -- |  |  | 1 | Mateo Riccu |  | -- |  |  |  | 1 | Mateo Riccu | -- |
| 4 | Aston Martin RedBull Racing | 115 | 137 | 252 |  | 2 | Joe Leech |  | /\ 14 |  |  | 2 | Andrea Ivanicova |  | /\ 2 |  |  | 2 | Andrea Ivanicova |  | -- |  |  |  | 2 | Andrea Ivanicova | -- |
| 2 | Lotus Formula X | 224 | 170 | 394 |  | 3 | Matthew Stevens |  | /\ 11 |  |  | 3 | Samuel Dan |  | /\ 16 |  |  | 3 | Mark Gemers |  | /\ 10 |  |  |  | 3 | Samuel Frinz | /\ 1 |
| 1 | Formula Ferrari | 238 | 206 | 444 |  | 4 | Andrea Ivanicova |  | \/ 1 |  |  | 4 | Anton Yakushev |  | /\ 2 |  |  | 4 | Samuel Frinz |  | /\ 4 |  |  |  | 4 | Mark Gemers | \/ 1 |
| 3 | McLaren FXRT | 185 | 151 | 336 |  | 5 | Andrew Merimen |  | /\ 3 |  |  | 5 | Charles Csuz |  | /\ 13 |  |  | 5 | Samuel Dan |  | \/ 2 |  |  |  | 5 | Samuel Dan | -- |
| 9 | CycloneFox Cadillac | 106 | 84 | 190 |  | 6 | Anton Yakushev |  | /\ 4 |  |  | 6 | Andrew Merimen |  | \/ 1 |  |  | 6 | Charles Csuz |  | \/ 1 |  |  |  | 6 | John Macak | /\ 1 |
| 10 | Stellaris GPRT | 69 | 93 | 162 |  | 7 | Samuel Derrxe |  | /\ 15 |  |  | 7 | Samuel Derrxe |  | -- |  |  | 7 | John Macak |  | /\ 9 |  |  |  | 7 | Matthew Stevens | /\ 3 |
| 7 | Raven Racing | 97 | 105 | 202 |  | 8 | Darius Kucej |  | \/ 2 |  |  | 8 | Samuel Frinz |  | /\ 2 |  |  | 8 | Darius Kucej |  | /\ 6 |  |  |  | 8 | Anton Yakushev | /\ 3 |
| 8 | Alpine | 127 | 67 | 194 |  | 9 | Simon Dunco |  | x |  |  | 9 | Joe Leech |  | \/ 7 |  |  | 9 | Andrew Merimen |  | \/ 3 |  |  |  | 9 | Charles Csuz | \/ 3 |
| 6 | Everest Motorsport | 155 | 72 | 227 |  | 10 | Samuel Frinz |  | /\ 1 |  |  | 10 | Matthew Stevens |  | \/ 7 |  |  | 10 | Matthew Stevens |  | -- |  |  |  | 10 | Joe Leech | /\ 3 |
| 11 | - `DNF` | 0 | 0 | 0 |  | 11 | Theo Thomas |  | \/ 7 |  |  | 11 | Ramon Pooken |  | /\ 2 |  |  | 11 | Anton Yakushev |  | \/ 7 |  |  |  | 11 | Darius Kucej | \/ 3 |
|  |  |  |  |  |  | 12 | Elliot Higgins |  | /\ 5 |  |  | 12 | Theo Thomas |  | \/ 1 |  |  | 12 | Samuel Derrxe |  | \/ 5 |  |  |  | 12 | Theo Thomas | /\ 5 |
|  |  |  | Prev. season standings: |  |  | 13 | Ramon Pooken |  | -- |  |  | 13 | Mark Gemers |  | /\ 4 |  |  | 13 | Joe Leech |  | \/ 4 |  |  |  | 13 | Andrew Merimen | \/ 4 |
|  |  | 1 | Mark Gemers |  |  | 14 | Eric Villenueve |  | /\ 5 |  |  | 14 | Darius Kucej |  | \/ 6 |  |  | 14 | Simon Dunco |  | /\ 1 |  |  |  | 14 | Samuel Derrxe | \/ 2 |
|  |  | 2 | Charles Csuz |  |  | 15 | Karim Ali |  | \/ 3 |  |  | 15 | Simon Dunco |  | \/ 6 |  |  | 15 | Ramon Pooken |  | \/ 4 |  |  |  | 15 | Ramon Pooken | -- |
|  |  | 3 | Andrea Ivanicova |  |  | 16 | John Macak |  | \/ 1 |  |  | 16 | John Macak |  | -- |  |  | 16 | Elliot Higgins |  | /\ 1 |  |  |  | 16 | Elliot Higgins | -- |
|  |  | 4 | Theo Thomas |  |  | 17 | Mark Gemers |  | \/ 16 |  |  | 17 | Elliot Higgins |  | \/ 5 |  |  | 17 | Theo Thomas |  | \/ 5 |  |  |  | 17 | Simon Dunco | \/ 3 |
|  |  | 5 | Mateo Riccu |  |  | 18 | Charles Csuz |  | \/ 16 |  |  | 18 | Chris Brownlee |  | /\ 2 |  |  | 18 | Chris Brownlee |  | -- |  |  |  | 18 | Karim Ali | /\ 2 |
|  |  | 6 | Darius Kucej |  |  | 19 | Samuel Dan |  | \/ 10 |  |  | 19 | Karim Ali |  | \/ 4 |  |  | 19 | Eric Villenueve |  | /\ 1 |  |  |  | 19 | Chris Brownlee | \/ 1 |
|  |  | 7 | Jodie Higgins |  |  | 20 | Chris Brownlee |  | \/ 2 |  |  | 20 | Eric Villenueve |  | \/ 6 |  |  | 20 | Karim Ali |  | \/ 1 |  |  |  | 20 | Eric Villenueve | \/ 1 |
|  |  | 8 | Andrew Merimen |  |  | 21 | - |  |  |  |  | 21 | - |  |  |  |  | 21 | - |  |  |  |  |  | 21 | - |  |
|  |  | 9 | Samuel Dan |  |  | 22 | - |  |  |  |  | 22 | - |  |  |  |  | 22 | - |  |  |  |  |  | 22 | - |  |
|  |  | 10 | Anton Yakushev |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | 11 | Samuel Frinz |  |  |  | Quarter-season standings: |  |  |  |  |  | Half-season standings: |  |  |  |  |  | 3Quarter-season standings: |  |  |  |  |  |  | Season finale standings: |  |
|  |  | 12 | Karim Ali |  |  | 1 | Formula Ferrari `SavedValue (0€)` |  | /\ 3 |  |  | 1 | Formula Ferrari `SavedValue (0€)` |  | -- |  |  | 1 | Formula Ferrari `SavedValue (0€)` |  | -- |  |  |  | 1 | Formula Ferrari | -- |
|  |  | 13 | Ramon Pooken |  |  | 2 | Alpine `SavedValue (0€)` |  | /\ 7 |  |  | 2 | Lotus Formula X `SavedValue (0€)` |  | /\ 6 |  |  | 2 | Lotus Formula X `SavedValue (0€)` |  | -- |  |  |  | 2 | Lotus Formula X | -- |
|  |  | 14 | Matthew Stevens |  |  | 3 | CycloneFox Cadillac `SavedValue (0€)` |  | /\ 3 |  |  | 3 | Raven Racing `SavedValue (0€)` |  | /\ 3 |  |  | 3 | McLaren FXRT `SavedValue (0€)` |  | /\ 4 |  |  |  | 3 | McLaren FXRT | -- |
|  |  | 15 | John Macak |  |  | 4 | Aston Martin RedBull Racing `SavedValue (0€)` |  | \/ 2 |  |  | 4 | Aston Martin RedBull Racing `SavedValue (0€)` |  | -- |  |  | 4 | Vanwall Racing `SavedValue (0€)` |  | /\ 1 |  |  |  | 4 | Aston Martin RedBull Racing `SavedValue (0€)` | /\ 3 |
|  |  | 16 | Joe Leech |  |  | 5 | Everest Motorsport `SavedValue (0€)` |  | /\ 5 |  |  | 5 | Vanwall Racing `SavedValue (0€)` |  | /\ 2 |  |  | 5 | CycloneFox Cadillac `SavedValue (0€)` |  | /\ 1 |  |  |  | 5 | Vanwall Racing `SavedValue (0€)` | \/ 1 |
|  |  | 17 | Elliot Higgins |  |  | 6 | Raven Racing `SavedValue (0€)` |  | /\ 2 |  |  | 6 | CycloneFox Cadillac `SavedValue (0€)` |  | \/ 3 |  |  | 6 | Raven Racing `SavedValue (0€)` |  | \/ 3 |  |  |  | 6 | Everest Motorsport `SavedValue (0€)` | /\ 2 |
|  |  | 18 | Chris Brownlee |  |  | 7 | Vanwall Racing `SavedValue (0€)` |  | \/ 6 |  |  | 7 | McLaren FXRT `SavedValue (0€)` |  | /\ 2 |  |  | 7 | Aston Martin RedBull Racing `SavedValue (0€)` |  | \/ 3 |  |  |  | 7 | Raven Racing `SavedValue (0€)` | \/ 1 |
|  |  | 19 | Eric Villenueve |  |  | 8 | Lotus Formula X `SavedValue (0€)` |  | \/ 5 |  |  | 8 | Alpine `SavedValue (0€)` |  | \/ 6 |  |  | 8 | Everest Motorsport `SavedValue (0€)` |  | /\ 1 |  |  |  | 8 | Alpine `SavedValue (0€)` | /\ 1 |
|  |  | 20 | Nathalie Cruy |  |  | 9 | McLaren FXRT `SavedValue (0€)` |  | \/ 4 |  |  | 9 | Everest Motorsport `SavedValue (0€)` |  | \/ 4 |  |  | 9 | Alpine `SavedValue (0€)` |  | \/ 1 |  |  |  | 9 | CycloneFox Cadillac `SavedValue (0€)` | \/ 4 |
|  |  | 21 | Vitek Vencl |  |  | 10 | Stellaris GPRT `SavedValue (0€)` |  | \/ 3 |  |  | 10 | Stellaris GPRT `SavedValue (0€)` |  | -- |  |  | 10 | Stellaris GPRT `SavedValue (0€)` |  | -- |  |  |  | 10 | Stellaris GPRT `SavedValue (0€)` | -- |
|  |  | 22 | Samuel Derrxe |  |  | 11 | - `SavedValue (0€)` |  |  |  |  | 11 | - `SavedValue (0€)` |  |  |  |  | 11 | `SavedValue (0€)` |  |  |  |  |  | 11 | - `SavedValue (0€)` |  |

### Season 10 — Constructor standings
_sheet rows 88–99_

| D | E |
|---|---|
|  | Prev. season standings: |
| 1 | Vanwall Racing |
| 2 | Aston Martin RedBull Racing |
| 3 | Lotus Formula X |
| 4 | Formula Ferrari |
| 5 | McLaren FXRT |
| 6 | NEOM Motorsport - CycloneFox |
| 7 | Stellaris GPRT |
| 8 | Raven Racing |
| 9 | Alpine |
| 10 | Everest Motorsport |
| 11 | Team Mugen |


## Season 11

> Source grid: 99 rows x 37 cols - 3 block(s).
>
> Colour legend for this season: **D9EAD3** = `SavedMVD`, **FFF2CC** = `MVD`, **D5A6BD** = `DNQ`, **B7B7B7** = `DNF`

### Season 11 — Driver values & earnings
_sheet rows 1–23_

| Rank (ch.): | Rank: | Driver: | Starting value: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Championship end result: | Earnings: | Total value: | AH | AJ | AK |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 6 | Matthew Stevens | 3100000 | 500000 | -100000 `MVD` | 300000 | 300000 | 500000 | 500000 | 500000 | 0 | 100000 | 200000 | 300000 | 100000 | -100000 `DNQ` | 500000 | -100000 `DNQ` | 500000 | -100000 `DNQ` | -100000 `DNQ` | 500000 | 0 | 200000 | 300000 | 200000 | -100000 `MVD` | 5000000 | 9900000 | 13000000 | Green = SavedMVD `SavedMVD` |  | Driver backup list: |
| 2 | 1 | Mateo Riccu | 36500000 | -200000 `DNQ` | -200000 | -300000 | -200000 `DNQ` | 0 | 200000 | 100000 | 100000 | 300000 | -100000 `MVD` | 0 | -300000 | -200000 `DNQ` | -300000 | 200000 | -200000 `DNQ` | 200000 | 100000 | -200000 `DNQ` | 0 | 300000 | -200000 `DNQ` | 200000 | -200000 `DNQ` | 3000000 | 2100000 | 38600000 | Yellow = MVD `MVD` | 1 | Adka |
| 3 | 7 | Samuel Frinz | 8200000 | 300000 | -100000 `MVD` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -200000 | 300000 | -100000 `DNQ` | 200000 | -100000 `DNQ` | 100000 | -100000 `DNQ` | 200000 | 100000 | 0 | 300000 | -100000 `MVD` | 300000 | 200000 | 500000 | -100000 `MVD` | 0 | -100000 `DNQ` | 300000 | 2000000 | 3600000 | 11800000 | Purple = DNQ `DNQ` | 2 | Gejmr |
| 4 | 11 | Andrew Merimen `DNF` | 5700000 | 200000 | 0 | -100000 `DNQ` | 500000 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 500000 | -100000 `DNQ` | 500000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | 300000 | -100000 `DNQ` | 300000 | 500000 | 0 | 200000 | 1000000 | 3100000 | 8800000 | Grey = DNF `DNF` | 3 | PlayingSouls |
| 5 | 8 | John Macak `DNF` | 10200000 | 0 | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -200000 | 100000 | 100000 | 500000 | -100000 `DNQ` | 0 | 100000 | -100000 `MVD` | -200000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | 100000 | 200000 | 0 `SavedMVD` | -100000 | -100000 `DNQ` | 100000 | 800000 | 800000 | 11000000 |  | 4 | Matus800 |
| 6 | 3 | Darius Kucej `DNF` | 20900000 | -300000 | -200000 `DNQ` | 0 | -200000 `DNQ` | 0 | 0 | -200000 `DNQ` | 0 | -100000 `MVD` | 0 | -100000 `MVD` | 300000 | -100000 `MVD` | -200000 `DNQ` | -100000 | -200000 `DNQ` | -200000 `DNQ` | 300000 | -200000 `DNQ` | -300000 | -300000 | 100000 | -200000 `DNQ` | -200000 `DNQ` | 600000 | -1800000 | 19100000 | End result pay EQ | 5 | LuminaryBerry |
| 7 | 13 | Joe Leech `DNF` | 1800000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 200000 | -100000 `DNQ` | -100000 `DNQ` | 100000 | 0 | 300000 | 100000 | 200000 | -100000 `DNQ` | -100000 `DNQ` | 0 | 500000 | -100000 `DNQ` | 500000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | 400000 | 1200000 | 3000000 | In debt | 6 | Rexik |
| 8 | 9 | Theo Thomas `DNF` | 10500000 | -100000 `DNQ` | -100000 `DNQ` | 0 | 100000 | 200000 | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | 0 | 100000 | -100000 | 200000 | 100000 | 0 | 100000 | -100000 | 0 | -100000 `DNQ` | 500000 | -400000 `MVD` | 300000 | 0 | 10500000 |  | 7 | Pooki |
| 9 | 2 | Mark Gemers `DNF` | 24300000 | 0 | -200000 `DNQ` | -100000 | 0 | -300000 | 0 | -300000 | 300000 | -200000 `DNQ` | -200000 | -200000 `DNQ` | 100000 | -300000 | 200000 | -200000 `DNQ` | -100000 | -300000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 0 | 0 | -200000 `DNQ` | 0 | 200000 | -2400000 | 21900000 | 1st place | 8 | DonJoewonSong |
| 10 | 5 | Andrea Ivanicova `DNF` | 16400000 | -300000 | 0 | 100000 | -200000 `MVD` | -100000 | 0 | 0 | -200000 | -200000 `DNQ` | 200000 | -200000 `DNQ` | -100000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -100000 | -200000 `DNQ` | -200000 `DNQ` | 0 | -200000 `DNQ` | -200000 `DNQ` | 300000 | 200000 | -2400000 | 14000000 | 2nd place | 9 | Futurevoice |
| 11 | 10 | Samuel Dan `DNF` | 9700000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 300000 | -100000 `DNQ` | -100000 | -100000 `DNQ` | 100000 | 100000 | 200000 | 100000 | 0 | 0 | 100000 | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | 0 | -600000 | 9100000 | 3rd place | 10 | Spawnpoint |
| 12 | 14 | Ramon Pooken `DNF` | 1500000 | 0 | 300000 | 0 | 0 | 100000 | 0 | -100000 `DNQ` | -100000 | -100000 `DNQ` | 0 | -100000 | -100000 `DNQ` | 300000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | 100000 | 0 | -100000 `DNQ` | 0 | -300000 | 1200000 | Grey = DNF `DNF` | 11 | FatDonkey |
| 13 | 16 | Samuel Derrxe `DNF` | 1500000 | 0 | 200000 | -100000 `DNQ` | -100000 `DNQ` | 0 | 200000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 200000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 100000 | -100000 `DNQ` | 0 | -700000 | 800000 | DNF Penalty | 12 | BlackPanthaa |
| 14 | 15 | Elliot Higgins `DNF` | 1500000 | 100000 | 500000 | -100000 `DNQ` | -100000 | 300000 | -100000 `MVD` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -400000 | 1100000 | Penalty | 13 | Cement |
| 15 | 4 | Charles Csuz `DNF` | 18600000 | -200000 `DNQ` | -200000 `DNQ` | -300000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 0 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 200000 | -200000 `MVD` | -200000 | 0 | -200000 `DNQ` | -200000 | -100000 | 0 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -100000 | 0 | 0 | -3500000 | 15100000 | Fastest Lap | 14 | Axar |
| 16 | 17 | Eric Villenueve `DNF` | 1500000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 200000 | 100000 | 0 | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `MVD` | 0 | 100000 | -100000 `MVD` | 0 | -800000 | 700000 |  | 15 | Taiger |
| 17 | 18 | Chris Brownlee `DNF` | 1500000 | -100000 `DNQ` | -100000 | 500000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | 0 | 0 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 | -100000 | 0 | 0 | -100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -800000 | 700000 |  | 16 | MythicalHiro |
| 18 | 19 | Karim Ali `DNF` | 1500000 | 0 | 0 | 0 | 0 | -100000 `DNQ` | 100000 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 | 0 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | -900000 | 600000 |  |  |  |
| 19 | 12 | Anton Yakushev `DNF` | 8600000 | 0 | -100000 `DNQ` | -100000 | 0 | -1000000 `DNF` | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 | -100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -200000 | -100000 | 0 | -100000 | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 | 0 | -2800000 | 5800000 |  |  |  |
| 20 | 20 | Simon Dunco `DNF` | 1500000 | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `MVD` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 | -100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | 0 | -100000 `DNQ` | 100000 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | 0 | -1300000 | 200000 |  |  |  |
| - | 21 | - `DNF` | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |  |  |  |
| - | 22 | - `DNF` | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |  |  |  |

### Season 11 — Driver points per race
_sheet rows 25–86_

| B | C | Vermilion2 | Airen City | Mulegé Int. | Butterfly | White Dunes | Martinhall | Ares | ZeroOne50 | Badlands | Stellar GP | FA Citcuit | Grand Lluvia | Phoenixville | Metro | Horizon | Greenstone | Silverwood | Aurora Bay | México-Aire | Mirai RC | Guanajuato | Sahara Loop | Velocity | Lotus Ring | AB | AD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Championship end result: | Fastest lap points: |
| 2 | Mateo Riccu | - | 3 | 2 | - | 12 | 18 | 16 | 16 | 25 | 6 | 12 | 1 | - | 2 | 18 | - | 18 | 16 | - | 12 | 25 | - | 18 | - | 222 | 2 |
| 3 | Samuel Frinz | 18 | 5 | - | - | - | 1 | 18 | - | 16 | - | 10 | - | 16 | 10 | 8 | 18 | 5 | 18 | 16 | 25 | 6 | 5 | - | 18 | 214 | 1 |
| 10 | Andrea Ivanicova | 2 | 10 | 16 | 4 | 5 | 8 | 6 | 3 | - | 18 | - | 4 | - | - | - | - | - | 3 | - | - | 10 | - | - | 25 | 116 | 2 |
| 11 | Samuel Dan | - | - | - | - | - | - | 8 | 18 | - | 2 | - | 12 | 10 | 16 | 12 | 8 | 6 | 12 | - | 2 | - | - | 4 | - | 113 | 3 |
| 9 | Mark Gemers | 10 | - | 5 | 12 | 2 | 6 | 2 | 25 | - | 3 | - | 16 | 2 | 18 | - | 4 | 2 | - | - | - | 12 | 8 | - | 8 | 135 |  |
| 5 | John Macak | 8 | 12 | - | - | - | - | 1 | 10 | 12 | 25 | - | 8 | 12 | 5 | 1 | 12 | - | - | 12 | 16 | 8 | 4 | - | 10 | 157 | 1 |
| 8 | Theo Thomas | - | - | 8 | 10 | 16 | 4 | - | - | - | - | 4 | - | 6 | 12 | 3 | 16 | 10 | 8 | 10 | 3 | 5 | - | 25 | 1 | 142 | 1 |
| 19 | Anton Yakushev | 6 | - | 3 | 8 | DNF `DNF` | - | 3 | - | 2 | - | 2 | 2 | - | - | 6 | 1 | 4 | 6 | 4 | - | - | 12 | - | 4 | 64 | 1 |
| 6 | Darius Kucej | 1 | - | 12 | - | 8 | 12 | - | 12 | 6 | 10 | 6 | 25 | 8 | - | 5 | - | - | 25 | - | 1 | 1 | 16 | - | - | 148 |  |
| 15 | Axar | - | - | 1 | - | - | - | 12 | - | - | - | - | 18 | 4 | 3 | 10 | - | 3 | 5 | 8 | - | - | - | 5 | 12 | 82 | 1 |
| 1 | Matthew Stevens | 25 | 4 | 18 | 18 | 25 | 25 | 25 | 8 | 10 | 16 | 18 | 10 | - | 25 | - | 25 | - | - | 25 | 8 | 16 | 18 | 16 | 3 | 342 | 4 |
| 4 | Andrew Merimen | 16 | 8 | - | 25 | - | 3 | 4 | - | 8 | - | 25 | - | 25 | - | - | - | 12 | - | 18 | - | 18 | 25 | 8 | 16 | 211 |  |
| 12 | Ramon Pooken | 5 | 18 | 4 | 3 | 10 | 5 | - | 1 | - | 8 | 1 | - | 18 | - | - | 3 | - | - | - | 10 | - | 10 | 3 | - | 101 | 2 |
| 13 | Samuel Derrxe | 4 | 16 | - | - | 6 | 16 | - | - | 5 | - | 8 | - | 1 | - | - | - | 16 | - | 5 | - | - | 6 | 12 | - | 96 | 1 |
| 7 | Joe Leech | - | 2 | - | 16 | - | - | 10 | 5 | 18 | 10 | 16 | - | - | 6 | 25 | - | 25 | - | - | - | 4 | 3 | - | 6 | 147 | 1 |
| 16 | Eric Villenueve | - | - | - | 5 | 4 | - | - | - | - | - | - | 3 | - | - | 16 | 10 | 8 | - | - | 18 | 3 | 2 | 10 | 2 | 82 | 1 |
| 20 | Simon Dunco | - | - | 10 | 2 | - | - | - | 4 | 1 | 1 | - | - | 3 | 4 | 4 | 2 | - | 10 | 6 | 5 | - | - | 1 | - | 53 |  |
| 18 | Karim Ali | 3 | 6 | 6 | 6 | - | 10 | - | 6 | 4 | 4 | - | 5 | - | 1 | - | - | 1 | 4 | 3 | 6 | - | - | 2 | 5 | 72 |  |
| 17 | Chris Brownlee | - | 1 | 25 | - | 3 | - | - | 2 | 3 | - | 5 | 6 | 5 | 8 | - | 6 | - | 1 | 1 | 4 | 2 | 1 | - | - | 74 | 1 |
| 14 | Elliot Higgins | 12 | 25 | - | 1 | 18 | 2 | 5 | - | - | 5 | 3 | - | - | - | 2 | 5 | - | 2 | 2 | - | - | - | 6 | - | 88 |  |
| 21 | - `DNF` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |  |
| 22 | - `DNF` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |  |
|  |  | Heavy Rain | Clear | Overcast | Clear | Clear | Light Rain | Clear | Cloudy PostR | Sandstorm | Storm | Freeroam | Storm | Gale | Cloudy PostR | Clear | Overcast | Gale | Light Rain | Heavy Rain | Fog | Freeroam | Freeroam | Heavy Rain | Freeroam |  |  |
|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | lost media |  |  |  |  |  |  |  |  |  |  |
| Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: |  |  | Quarter-season standings: |  |  |  |  |  | Half-season standings: |  |  |  |  |  | 3Quarter-season standings: |  |  |  |  |  |  | Season finale standings: |  |
| 2 | Formula Ferrari | 222 | 214 | 436 |  | 1 | Matthew Stevens |  | /\ 6 |  |  | 1 | Matthew Stevens |  | -- |  |  | 1 | Matthew Stevens |  | -- |  |  |  | 1 | Matthew Stevens | -- |
| 5 | Lotus Formula X | 116 | 113 | 229 |  | 2 | Elliot Higgins |  | /\ 14 |  |  | 2 | Mateo Riccu |  | /\ 6 |  |  | 2 | Mateo Riccu |  | -- |  |  |  | 2 | Mateo Riccu | -- |
| 3 | McLaren FXRT | 135 | 157 | 292 |  | 3 | Andrew Merimen |  | /\ 10 |  |  | 3 | Darius Kucej |  | /\ 7 |  |  | 3 | Samuel Frinz |  | /\ 7 |  |  |  | 3 | Samuel Frinz | -- |
| 7 | Aston Martin RedBull Racing | 142 | 64 | 206 |  | 4 | Ramon Pooken |  | /\ 11 |  |  | 4 | Andrew Merimen |  | \/ 1 |  |  | 4 | Joe Leech |  | /\ 2 |  |  |  | 4 | Andrew Merimen | /\ 2 |
| 4 | Vanwall Racing | 148 | 82 | 230 |  | 5 | Andrea Ivanicova |  | \/ 4 |  |  | 5 | Mark Gemers |  | /\ 4 |  |  | 5 | Darius Kucej |  | \/ 2 |  |  |  | 5 | John Macak | /\ 4 |
| 1 | Everest Motorsport | 342 | 211 | 553 |  | 6 | Samuel Derrxe |  | /\ 8 |  |  | 6 | Joe Leech |  | /\ 10 |  |  | 6 | Andrew Merimen |  | \/ 2 |  |  |  | 6 | Darius Kucej | \/ 1 |
| 8 | Raven Racing | 101 | 96 | 197 |  | 7 | Theo Thomas |  | /\ 5 |  |  | 7 | Andrea Ivanicova |  | \/ 2 |  |  | 7 | Mark Gemers |  | \/ 2 |  |  |  | 7 | Joe Leech | \/ 3 |
| 6 | Alpine | 147 | 82 | 229 |  | 8 | Mateo Riccu |  | \/ 6 |  |  | 8 | John Macak |  | /\ 6 |  |  | 8 | Samuel Dan |  | /\ 7 |  |  |  | 8 | Theo Thomas | /\ 2 |
| 10 | CycloneFox Cadillac | 53 | 72 | 125 |  | 9 | Mark Gemers |  | \/ 5 |  |  | 9 | Elliot Higgins |  | \/ 7 |  |  | 9 | John Macak |  | \/ 1 |  |  |  | 9 | Mark Gemers | \/ 2 |
| 9 | Stellaris GPRT | 74 | 88 | 162 |  | 10 | Darius Kucej |  | /\ 1 |  |  | 10 | Samuel Frinz |  | /\ 3 |  |  | 10 | Theo Thomas |  | /\ 6 |  |  |  | 10 | Andrea Ivanicova | /\ 1 |
| 11 | - `DNF` | 0 | 0 | 0 |  | 11 | Karim Ali |  | /\ 7 |  |  | 11 | Ramon Pooken |  | \/ 7 |  |  | 11 | Andrea Ivanicova |  | \/ 4 |  |  |  | 11 | Samuel Dan | \/ 3 |
|  |  |  |  |  |  | 12 | Chris Brownlee |  | /\ 7 |  |  | 12 | Samuel Derrxe |  | \/ 6 |  |  | 12 | Elliot Higgins |  | \/ 3 |  |  |  | 12 | Ramon Pooken | /\ 1 |
|  |  |  | Prev. season standings: |  |  | 13 | Samuel Frinz |  | \/ 10 |  |  | 13 | Karim Ali |  | \/ 2 |  |  | 13 | Ramon Pooken |  | \/ 2 |  |  |  | 13 | Samuel Derrxe | /\ 1 |
|  |  | 1 | Mateo Riccu |  |  | 14 | John Macak |  | \/ 8 |  |  | 14 | Chris Brownlee |  | \/ 2 |  |  | 14 | Samuel Derrxe |  | \/ 2 |  |  |  | 14 | Elliot Higgins | \/ 2 |
|  |  | 2 | Andrea Ivanicova |  |  | 15 | Anton Yakushev |  | \/ 7 |  |  | 15 | Samuel Dan |  | /\ 5 |  |  | 15 | Chris Brownlee |  | \/ 1 |  |  |  | 15 | Axar | /\ 1 |
|  |  | 3 | Samuel Frinz |  |  | 16 | Joe Leech |  | \/ 6 |  |  | 16 | Theo Thomas |  | \/ 9 |  |  | 16 | Axar |  | /\ 1 |  |  |  | 16 | Eric Villenueve | /\ 2 |
|  |  | 4 | Mark Gemers |  |  | 17 | Simon Dunco |  | -- |  |  | 17 | Axar |  | /\ 2 |  |  | 17 | Karim Ali |  | \/ 4 |  |  |  | 17 | Chris Brownlee | \/ 2 |
|  |  | 5 | Samuel Dan |  |  | 18 | Eric Villenueve |  | /\ 2 |  |  | 18 | Anton Yakushev |  | \/ 3 |  |  | 18 | Eric Villenueve |  | /\ 2 |  |  |  | 18 | Karim Ali | \/ 1 |
|  |  | 6 | John Macak |  |  | 19 | Axar |  | \/ 10 |  |  | 19 | Simon Dunco |  | \/ 2 |  |  | 19 | Anton Yakushev |  | \/ 1 |  |  |  | 19 | Anton Yakushev | -- |
|  |  | 7 | Matthew Stevens |  |  | 20 | Samuel Dan |  | \/ 15 |  |  | 20 | Eric Villenueve |  | \/ 2 |  |  | 20 | Simon Dunco |  | \/ 1 |  |  |  | 20 | Simon Dunco | -- |
|  |  | 8 | Anton Yakushev |  |  | 21 | - |  |  |  |  | 21 | - |  |  |  |  | 21 | - |  |  |  |  |  | 21 | - |  |
|  |  | 9 | Charles Csuz |  |  | 22 | - |  |  |  |  | 22 | - |  |  |  |  | 22 | - |  |  |  |  |  | 22 | - |  |
|  |  | 10 | Joe Leech |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | 11 | Darius Kucej |  |  |  | Quarter-season standings: |  |  |  |  |  | Half-season standings: |  |  |  |  |  | 3Quarter-season standings: |  |  |  |  |  |  | Season finale standings: |  |
|  |  | 12 | Theo Thomas |  |  | 1 | Everest Motorsport `SavedMVD` |  | /\ 5 |  |  | 1 | Everest Motorsport `SavedMVD` |  | -- |  |  | 1 | Everest Motorsport `SavedMVD` |  | -- |  |  |  | 1 | Everest Motorsport | -- |
|  |  | 13 | Andrew Merimen |  |  | 2 | Raven Racing `SavedMVD` |  | /\ 5 |  |  | 2 | Formula Ferrari `SavedMVD` |  | /\ 2 |  |  | 2 | Formula Ferrari `SavedMVD` |  | -- |  |  |  | 2 | Formula Ferrari | -- |
|  |  | 14 | Samuel Derrxe |  |  | 3 | Stellaris GPRT `SavedMVD` |  | /\ 7 |  |  | 3 | McLaren FXRT `SavedMVD` |  | /\ 3 |  |  | 3 | McLaren FXRT `SavedMVD` |  | -- |  |  |  | 3 | McLaren FXRT | -- |
|  |  | 15 | Ramon Pooken |  |  | 4 | Formula Ferrari `SavedMVD` |  | \/ 3 |  |  | 4 | Vanwall Racing `SavedMVD` |  | /\ 5 |  |  | 4 | Vanwall Racing `SavedMVD` |  | -- |  |  |  | 4 | Vanwall Racing `SavedMVD` | -- |
|  |  | 16 | Elliot Higgins |  |  | 5 | Aston Martin Redbull Racing `SavedMVD` |  | \/ 1 |  |  | 5 | Lotus Formula X `SavedMVD` |  | /\ 2 |  |  | 5 | Lotus Formula X `SavedMVD` |  | -- |  |  |  | 5 | Alpine `SavedMVD` | /\ 1 |
|  |  | 17 | Simon Dunco |  |  | 6 | McLaren FXRT `SavedMVD` |  | \/ 3 |  |  | 6 | Stellaris GPRT `SavedMVD` |  | \/ 3 |  |  | 6 | Alpine `SavedMVD` |  | /\ 2 |  |  |  | 6 | Lotus Formula X `SavedMVD` | \/ 1 |
|  |  | 18 | Karim Ali |  |  | 7 | Lotus Formula X `SavedMVD` |  | \/ 5 |  |  | 7 | Raven Racing `SavedMVD` |  | \/ 5 |  |  | 7 | Raven Racing `SavedMVD` |  | -- |  |  |  | 7 | Aston Martin RedBull Racing `SavedMVD` | /\ 2 |
|  |  | 19 | Chris Brownlee |  |  | 8 | CycloneFox Cadillac `SavedMVD` |  | /\ 1 |  |  | 8 | Alpine `SavedMVD` |  | /\ 2 |  |  | 8 | Stellaris GPRT `SavedMVD` |  | \/ 2 |  |  |  | 8 | Raven Racing `SavedMVD` | \/ 1 |
|  |  | 20 | Eric Villenueve |  |  | 9 | Vanwall Racing `SavedMVD` |  | \/ 4 |  |  | 9 | Aston Martin RedBull Racing `SavedMVD` |  | \/ 4 |  |  | 9 | Aston Martin RedBull Racing `SavedMVD` |  | -- |  |  |  | 9 | Stellaris GPRT `SavedMVD` | \/ 1 |
|  |  | 21 | - |  |  | 10 | Alpine `SavedMVD` |  | \/ 2 |  |  | 10 | CycloneFox Cadillac `SavedMVD` |  | \/ 2 |  |  | 10 | CycloneFox Cadillac `SavedMVD` |  | -- |  |  |  | 10 | CycloneFox Cadillac `SavedMVD` | -- |
|  |  | 22 | - |  |  | 11 | - `SavedMVD` |  |  |  |  | 11 | - `SavedMVD` |  |  |  |  | 11 | - `SavedMVD` |  |  |  |  |  | 11 | - `SavedMVD` |  |

### Season 11 — Constructor standings
_sheet rows 88–99_

| D | E |
|---|---|
|  | Prev. season standings: |
| 1 | Formula Ferrari |
| 2 | Lotus Formula X |
| 3 | McLaren FXRT |
| 4 | Aston Martin RedBull Racing |
| 5 | Vanwall Racing |
| 6 | Everest Motorsport |
| 7 | Raven Racing |
| 8 | Alpine |
| 9 | CycloneFox Cadillac |
| 10 | Stellaris GPRT |
| 11 | - |


## Season 12

> Source grid: 99 rows x 37 cols - 4 block(s).
>
> Colour legend for this season: **D9EAD3** = `SavedMVD`, **FFF2CC** = `MVD`, **D5A6BD** = `DNQ`, **B7B7B7** = `DNF`

### Season 12 — Driver values & earnings
_sheet rows 1–23_

| Rank (ch.): | Rank: | Driver: | Starting value: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Championship end result: | Earnings: | Total value: | AH | AJ | AK |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Mateo Riccu | 38600000 | 100000 | -200000 `DNQ` | -100000 | 300000 | 0 | 300000 | -200000 `DNQ` | -300000 | -100000 | -200000 `DNQ` | -200000 `DNQ` | 200000 | -200000 `DNQ` | 300000 | -200000 `MVD` | 0 | 100000 | 200000 | 300000 | 300000 | -100000 `MVD` | -200000 `DNQ` | 100000 | -200000 `DNQ` | 5000000 | 5000000 | 43600000 | Green = SavedMVD `SavedMVD` |  | Driver backup list: |
| 2 | 2 | Jodie Higgins | 31900000 | 0 | -1000000 `DNF` | -300000 | 200000 | 100000 | -200000 `MVD` | 0 | -300000 | -200000 `DNQ` | 0 | 0 | 300000 | 0 | 200000 | 100000 | 300000 | -300000 | -200000 `DNQ` | 0 | -100000 | -200000 `DNQ` | -200000 `DNQ` | -300000 | -200000 `DNQ` | 3000000 | 700000 | 32600000 | Yellow = MVD `MVD` | 1 | Cement |
| 3 | 9 | Samuel Dan | 9100000 | 300000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -1000000 `DNF` | 0 | 500000 | 200000 | 100000 | 200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 `SavedMVD` | -100000 `DNQ` | -100000 `DNQ` | 500000 | -100000 `DNQ` | 200000 | 100000 | -100000 `DNQ` | 300000 | -100000 | -100000 `DNQ` | 2000000 | 2200000 | 11300000 | Purple = DNQ `DNQ` | 2 | MistyForest |
| 4 | 6 | John Macak `DNF` | 11000000 | 500000 | -200000 `MVD` | 0 | 200000 | -1000000 `DNF` | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `DNQ` | 100000 | 100000 | 200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `DNQ` | 100000 | 300000 | 1000000 | 900000 | 11900000 | Grey = DNF `DNF` | 3 | Axar |
| 5 | 7 | Matthew Stevens `DNF` | 13000000 | -200000 `DNQ` | 100000 | -300000 | -200000 | -100000 | 0 | -200000 `MVD` | 0 | 300000 | -200000 `DNQ` | 200000 | 0 | 300000 | -200000 `DNQ` | 200000 | -200000 `DNQ` | -200000 `DNQ` | -100000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -100000 | 800000 | -1100000 | 11900000 |  | 4 | Rexik |
| 6 | 15 | Karim Ali `DNF` | 1500000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 200000 | 100000 | -100000 `DNQ` | 300000 | 0 | -100000 | -100000 `DNQ` | 200000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 100000 | 500000 | -100000 `DNQ` | 0 | 100000 | -100000 | -100000 `DNQ` | 0 | 600000 | 1000000 | 2500000 | End result pay EQ | 5 | Adka |
| 7 | 13 | Kimi Antonelli `DNF` | 3000000 | -100000 `DNQ` | 0 | 200000 | 100000 | 500000 | -100000 `DNQ` | -100000 `DNQ` | 500000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 100000 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 400000 | 800000 | 3800000 | In debt | 6 | PlayingSouls |
| 8 | 5 | Charles Csuz `DNF` | 15100000 | -200000 `DNQ` | 200000 | -100000 `MVD` | -300000 | 0 `SavedMVD` | 200000 | -200000 `DNQ` | 0 | 100000 | -200000 | 0 | 0 `SavedMVD` | -300000 | 0 | -200000 `DNQ` | -200000 | -200000 `DNQ` | -200000 `DNQ` | 0 | -300000 | 0 | -200000 `DNQ` | -200000 `DNQ` | 0 | 300000 | -2000000 | 13100000 |  | 7 | BlackPanthaa |
| 9 | 3 | Mark Gemers `DNF` | 21900000 | -200000 `DNQ` | -200000 `DNQ` | -200000 | -200000 `DNQ` | -200000 `DNQ` | 0 | -200000 `DNQ` | -200000 `DNQ` | -200000 | 200000 | -200000 `MVD` | -100000 | 0 | -200000 `DNQ` | -200000 `DNQ` | 200000 | 200000 | -300000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 300000 | 300000 | 200000 | -2000000 | 19900000 | 1st place | 8 | Pooki |
| 10 | 10 | Theo Thomas `DNF` | 10500000 | -100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | 200000 | 500000 | 100000 | -100000 `MVD` | -200000 | 300000 | -300000 `MVD` | -100000 | 200000 | 100000 | -100000 `MVD` | 200000 | -300000 | 10200000 | 2nd place | 9 | MythicalHiro |
| 11 | 8 | Andrea Ivanicova `DNF` | 14000000 | -200000 `DNQ` | 0 | 300000 | 0 `SavedMVD` | -200000 `DNQ` | -200000 `DNQ` | 200000 | -200000 | -200000 `DNQ` | -200000 `DNQ` | 300000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 100000 | -200000 `DNQ` | 100000 | -100000 | -200000 `DNQ` | -200000 | -200000 | -200000 `DNQ` | -300000 | 0 | -2400000 | 11600000 | 3rd place | 10 | DonJoewonSong |
| 12 | 17 | Chris Brownlee `DNF` | 1500000 | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | 0 | 100000 | 0 | 500000 | -100000 `MVD` | 0 | 0 | 0 | 0 | -100000 `DNQ` | 100000 | 0 | 100000 | 100000 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | 100000 | 1600000 | Grey = DNF `DNF` | 11 | Matus800 |
| 13 | 14 | Joe Leech `DNF` | 3000000 | 0 | -100000 `DNQ` | 300000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | 0 | -100000 | 0 | 0 | 0 | -100000 | 0 | 0 | 300000 | 500000 | 0 | -100000 | 200000 | 0 | 300000 | 3300000 | DNF Penalty | 12 | LuminaryBerry |
| 14 | 11 | Andrew Merimen `DNF` | 8800000 | -100000 `DNQ` | 0 | 100000 | -300000 `MVD` | -100000 `DNQ` | 0 | 200000 | -100000 `DNQ` | 100000 | -100000 | 200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | 500000 | 300000 | -100000 `DNQ` | 0 | -200000 | 8600000 | Penalty | 13 | Kimi Antonelli |
| 15 | 16 | Ramon Pooken `DNF` | 1500000 | 100000 | 500000 | 100000 | 0 | -100000 `DNQ` | 0 `SavedMVD` | 0 | 0 | 0 | 0 | 0 | 0 | 100000 | 0 | -100000 | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 | 200000 | 0 | 0 | -100000 `DNQ` | 0 | 0 | 300000 | 1800000 | Fastest Lap | 14 | Gejmr |
| 16 | 12 | Anton Yakushev `DNF` | 5800000 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | 0 | 0 | 0 | 100000 | -100000 `MVD` | 0 | 200000 | 100000 | -100000 `DNQ` | 0 | 0 | -500000 | 5300000 |  | 15 | Merimen |
| 17 | 18 | Eric Villenueve `DNF` | 1500000 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 0 | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -900000 | 600000 |  | 16 | Taiger |
| 18 | 19 | Elliot Higgins `DNF` | 1500000 | 0 | 100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 100000 | -100000 `MVD` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | -100000 | -100000 `DNQ` | 0 | 100000 | 0 | -1000000 | 500000 |  |  |  |
| 19 | 20 | Samuel Derrxe `DNF` | 1500000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | -1200000 | 300000 |  |  |  |
| 20 | 4 | Darius Kucej `DNF` | 19100000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 0 | -1000000 `DNF` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -100000 | -200000 `DNQ` | 200000 | -200000 | 0 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 0 | -300000 | -200000 `DNQ` | -200000 | -1000000 | -5600000 | 13500000 |  |  |  |
|  | 21 | - `DNF` | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |  |  |  |
|  | 22 | - `DNF` | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |  |  |  |

### Season 12 — Driver points per race
_sheet rows 25–49_

| B | C | Vermilion2 | Neo-Airen | Mulegé Int. | Butterfly | White Dunes | Martinhall | Aurora Bay | Velocity | ZeroOne50 | Stellar GP | CalderRing | Grand Lluvia | Greenstone | Silverwood | Horizon | Metro | Phoenixville | Badlands | Ares | México GP | Guanajuato | Mirai RC | Sahara Loop | Lotus Ring | AB | AD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Championship end result: | Fastest lap points: |
| 5 | Matthew Stevens | - | 16 | 2 | 3 | 5 | 12 | 4 | 6 | 25 | - | 18 | 10 | 25 | - | 18 | - | - | 4 | - | - | - | - | - | 5 | 154 | 1 |
| 14 | Andrew Merimen | - | 5 | 10 | 1 | - | 8 | 16 | - | 10 | 2 | 16 | - | - | - | - | 12 | 4 | - | 2 | - | - | 25 | 18 | - | 129 |  |
| 1 | Mateo Riccu | 16 | - | 4 | 25 | 12 | 25 | - | 1 | 5 | - | - | 18 | - | 25 | 4 | 8 | 16 | 18 | 25 | 25 | 6 | - | 16 | - | 249 |  |
| 2 | Jodie Higgins | 8 | DNF `DNF` | 1 | 18 | 16 | 4 | 10 | 2 | - | 8 | 10 | 25 | 12 | 18 | 16 | 25 | 2 | - | 12 | 4 | - | - | 2 | - | 197 | 4 |
| 9 | Mark Gemers | - | - | 3 | - | - | 6 | - | - | 3 | 18 | 4 | 5 | 6 | - | - | 18 | 18 | 2 | - | - | - | - | 25 | 25 | 134 | 1 |
| 4 | John Macak | 25 | 2 | 8 | 16 | DNF `DNF` | - | - | 18 | - | 10 | 12 | 16 | - | - | - | 5 | - | 6 | - | - | 18 | - | 10 | 18 | 167 | 3 |
| 20 | Darius Kucej | - | - | - | 12 | DNF `DNF` | 3 | 1 | - | - | - | 5 | - | 18 | 3 | 8 | - | - | - | - | - | 8 | 2 | - | 3 | 63 |  |
| 8 | Charles Csuz | - | 18 | 6 | 2 | 4 | 18 | - | 8 | 16 | 3 | 8 | 1 | 2 | 12 | - | 3 | - | - | 6 | 2 | 12 | - | - | 12 | 135 | 2 |
| 11 | Andrea Ivanicova | - | 12 | 25 | 4 | - | - | 18 | 3 | - | - | 25 | - | - | - | - | 16 | - | 16 | 5 | - | 3 | 3 | - | 1 | 133 | 2 |
| 3 | Samuel Dan | 18 | - | - | - | DNF `DNF` | 5 | 25 | 16 | 12 | 16 | - | - | - | 4 | - | - | 25 | - | 16 | 10 | - | 18 | 3 | - | 172 | 4 |
| 16 | Anton Yakushev | 6 | 3 | - | - | 6 | - | 8 | 5 | - | - | - | - | - | 10 | 6 | 4 | 3 | 10 | 4 | 5 | 16 | 12 | - | 8 | 107 | 1 |
| 17 | Eric Villenueve | 5 | 4 | - | - | 18 | - | 2 | - | 6 | - | 6 | - | 8 | 6 | 12 | - | - | - | - | - | - | 10 | - | - | 78 | 1 |
| 10 | Theo Thomas | 2 | - | 5 | - | - | - | 3 | - | - | 4 | - | - | 5 | 16 | 25 | 10 | 5 | 1 | 18 | 1 | 4 | 16 | 12 | 6 | 134 | 1 |
| 12 | Chris Brownlee | 1 | - | - | - | 10 | - | 6 | 12 | 8 | 25 | 3 | 4 | 4 | 2 | 2 | - | 10 | 8 | 10 | 12 | - | 6 | 8 | - | 131 |  |
| 15 | Ramon Pooken | 12 | 25 | 12 | 5 | - | 1 | 5 | 4 | 4 | 5 | 2 | 2 | 10 | 5 | 1 | 1 | - | - | 1 | 16 | 5 | 8 | - | 2 | 127 | 1 |
| 7 | Kimi Antonelli | - | 8 | 16 | 10 | 25 | - | - | 25 | - | - | - | 12 | 3 | - | - | 6 | 8 | 12 | 8 | - | 2 | - | 4 | - | 139 |  |
| 18 | Elliot Higgins | 4 | 10 | - | 6 | - | 2 | - | 10 | 1 | - | - | 6 | - | 1 | - | - | 6 | 3 | - | 3 | 1 | - | 5 | 10 | 69 | 1 |
| 19 | Samuel Derrxe | 10 | - | - | - | 8 | 10 | - | - | 2 | 1 | - | 3 | - | - | 10 | - | - | - | - | 8 | - | 5 | 6 | - | 64 | 1 |
| 13 | Joe Leech | 3 | - | 18 | - | - | - | - | - | - | 12 | - | 8 | 1 | 8 | 5 | 2 | 1 | 5 | 3 | 18 | 25 | 4 | 1 | 16 | 130 |  |
| 6 | Karim Ali | - | 6 | - | 8 | - | 16 | 12 | - | 18 | 5 | 1 | - | 16 | - | 3 | - | 12 | 25 | - | 6 | 10 | 1 | - | 4 | 144 | 1 |
| 21 | - `DNF` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |  |
| 22 | - `DNF` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |  |
|  |  | Clear | L. Rain | L. Rain | L. Rain | Clear | Clear | Clear - Dawn | Clear | Clear | Clear | L. Rain | Overcast | Clear | L. Rain | Overcast | H. Rain | Gale | Clear | L. Rain | Fog | Clear | H. Rain | L. Rain | H. Rain |  |  |

### Season 12 — Constructor standings
_sheet rows 51–86_

| Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: | H | Quarter-season standings: | K | N | Half-season standings: | Q | T | 3Quarter-season standings: | W | AA | Season finale standings: | AD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 | Everest Motorsport | 154 | 129 | 283 | 1 | Mateo Riccu | /\ 1 | 1 | John Macak | /\ 3 | 1 | Jodie Higgins | /\ 2 | 1 | Mateo Riccu | /\ 1 |
| 1 | Formula Ferrari | 249 | 197 | 446 | 2 | Kimi Antonelli | x | 2 | Mateo Riccu | \/ 1 | 2 | Mateo Riccu | -- | 2 | Jodie Higgins | \/ 1 |
| 3 | McLaren FXRT | 134 | 167 | 301 | 3 | Ramon Pooken | /\ 9 | 3 | Jodie Higgins | /\ 3 | 3 | Matthew Stevens | /\ 1 | 3 | Samuel Dan | /\ 2 |
| 8 | Vanwall Racing | 63 | 135 | 198 | 4 | John Macak | /\ 1 | 4 | Matthew Stevens | /\ 4 | 4 | Kimi Antonelli | /\ 1 | 4 | John Macak | /\ 4 |
| 2 | Lotus Formula X | 133 | 172 | 305 | 5 | Charles Csuz | /\ 10 | 5 | Kimi Antonelli | \/ 3 | 5 | Samuel Dan | /\ 1 | 5 | Matthew Stevens | \/ 2 |
| 9 | Alpine | 107 | 78 | 185 | 6 | Jodie Higgins | x | 6 | Samuel Dan | /\ 7 | 6 | Karim Ali | /\ 6 | 6 | Karim Ali | -- |
| 7 | Aston Martin RedBull Racing | 134 | 131 | 265 | 7 | Andrea Ivanicova | /\ 3 | 7 | Andrea Ivanicova | -- | 7 | Andrea Ivanicova | -- | 7 | Kimi Antonelli | \/ 3 |
| 6 | Raven Racing | 127 | 139 | 266 | 8 | Matthew Stevens | \/ 7 | 8 | Charles Csuz | \/ 3 | 8 | John Macak | \/ 7 | 8 | Charles Csuz | /\ 1 |
| 10 | Stellaris Mercedes | 69 | 64 | 133 | 9 | Karim Ali | /\ 9 | 9 | Ramon Pooken | \/ 6 | 9 | Charles Csuz | \/ 1 | 9 | Mark Gemers | /\ 4 |
| 5 | Toyota | 130 | 144 | 274 | 10 | Eric Villenueve | /\ 6 | 10 | Chris Brownlee | /\ 8 | 10 | Chris Brownlee | -- | 10 | Theo Thomas | /\ 4 |
| 11 | - `DNF` | 0 | 0 | 0 | 11 | Samuel Derrxe | /\ 2 | 11 | Andrew Merimen | /\ 1 | 11 | Ramon Pooken | \/ 2 | 11 | Andrea Ivanicova | \/ 4 |
|  |  |  |  |  | 12 | Andrew Merimen | \/ 8 | 12 | Karim Ali | \/ 3 | 12 | Andrew Merimen | \/ 1 | 12 | Chris Brownlee | \/ 2 |
|  |  |  | Prev. season standings: |  | 13 | Samuel Dan | \/ 2 | 13 | Eric Villenueve | \/ 3 | 13 | Mark Gemers | /\ 3 | 13 | Joe Leech | /\ 3 |
|  |  | 1 | Matthew Stevens |  | 14 | Elliot Higgins | -- | 14 | Joe Leech | /\ 1 | 14 | Theo Thomas | /\ 6 | 14 | Andrew Merimen | \/ 2 |
|  |  | 2 | Mateo Riccu |  | 15 | Joe Leech | \/ 8 | 15 | Elliot Higgins | \/ 1 | 15 | Eric Villenueve | \/ 2 | 15 | Ramon Pooken | \/ 4 |
|  |  | 3 | Samuel Frinz |  | 16 | Darius Kucej | \/ 10 | 16 | Mark Gemers | /\ 3 | 16 | Joe Leech | \/ 2 | 16 | Anton Yakushev | /\ 1 |
|  |  | 4 | Andrew Merimen |  | 17 | Anton Yakushev | /\ 2 | 17 | Samuel Derrxe | \/ 6 | 17 | Anton Yakushev | /\ 1 | 17 | Eric Villenueve | \/ 2 |
|  |  | 5 | John Macak |  | 18 | Chris Brownlee | \/ 1 | 18 | Anton Yakushev | \/ 1 | 18 | Darius Kucej | /\ 1 | 18 | Elliot Higgins | /\ 1 |
|  |  | 6 | Darius Kucej |  | 19 | Mark Gemers | \/ 10 | 19 | Darius Kucej | \/ 3 | 19 | Elliot Higgins | \/ 4 | 19 | Samuel Derrxe | /\ 1 |
|  |  | 7 | Joe Leech |  | 20 | Theo Thomas | \/ 12 | 20 | Theo Thomas | -- | 20 | Samuel Derrxe | \/ 3 | 20 | Darius Kucej | \/ 2 |
|  |  | 8 | Theo Thomas |  | 21 | - |  | 21 | - |  | 21 | - |  | 21 | - |  |
|  |  | 9 | Mark Gemers |  | 22 | - |  | 22 | - |  | 22 | - |  | 22 | - |  |
|  |  | 10 | Andrea Ivanicova |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | 11 | Samuel Dan |  |  | Quarter-season standings: |  |  | Half-season standings: |  |  | 3Quarter-season standings: |  |  | Season finale standings: |  |
|  |  | 12 | Ramon Pooken |  | 1 | Formula Ferrari `SavedMVD` | /\ 1 | 1 | Formula Ferrari `SavedMVD` | -- | 1 | Formula Ferrari `SavedMVD` | -- | 1 | Formula Ferrari | -- |
|  |  | 13 | Samuel Derrxe |  | 2 | Raven Racing `SavedMVD` | /\ 6 | 2 | Lotus Formula X `SavedMVD` | /\ 1 | 2 | Lotus Formula X `SavedMVD` | -- | 2 | Lotus Formula X | -- |
|  |  | 14 | MythicalHiro |  | 3 | Lotus Formula X `SavedMVD` | /\ 2 | 3 | Raven Racing `SavedMVD` | \/ 1 | 3 | Everest Motorsport `SavedMVD` | /\ 1 | 3 | McLaren FXRT | /\ 2 |
|  |  | 15 | Axar |  | 4 | Vanwall Racing `SavedMVD` | -- | 4 | Everest Motorsport `SavedMVD` | /\ 1 | 4 | Raven Racing `SavedMVD` | \/ 1 | 4 | Everest Motorsport `SavedMVD` | \/ 1 |
|  |  | 16 | Elliot Higgins |  | 5 | Everest Motorsport `SavedMVD` | \/ 4 | 5 | McLaren FXRT `SavedMVD` | /\ 1 | 5 | McLaren FXRT `SavedMVD` | -- | 5 | Toyota `SavedMVD` | /\ 1 |
|  |  | 17 | Chris Brownlee |  | 6 | McLaren FXRT `SavedMVD` | \/ 3 | 6 | Vanwall Racing `SavedMVD` | \/ 2 | 6 | Toyota `SavedMVD` | /\ 1 | 6 | Raven Racing `SavedMVD` | \/ 2 |
|  |  | 18 | Karim Ali |  | 7 | Stellaris Mercedes `SavedMVD` | /\ 2 | 7 | Toyota `SavedMVD` | /\ 1 | 7 | Aston Martin RedBull Racing `SavedMVD` | /\ 1 | 7 | Aston Martin RedBull Racing `SavedMVD` | -- |
|  |  | 19 | Anton Yakushev |  | 8 | Toyota `SavedMVD` | x | 8 | Aston Martin RedBull Racing `SavedMVD` | /\ 2 | 8 | Vanwall Racing `SavedMVD` | \/ 2 | 8 | Vanwall Racing `SavedMVD` | -- |
|  |  | 20 | Simon Dunco |  | 9 | Alpine `SavedMVD` | \/ 3 | 9 | Stellaris Mercedes `SavedMVD` | \/ 2 | 9 | Alpine `SavedMVD` | /\ 1 | 9 | Alpine `SavedMVD` | -- |
|  |  | 21 | - |  | 10 | Aston Martin RedBull Racing `SavedMVD` | \/ 3 | 10 | Alpine `SavedMVD` | \/ 1 | 10 | Stellaris Mercedes `SavedMVD` | \/ 1 | 10 | Stellaris Mercedes `SavedMVD` | -- |
|  |  | 22 | - |  | 11 | - `SavedMVD` |  | 11 | - `SavedMVD` |  | 11 | - `SavedMVD` |  | 11 | - `SavedMVD` |  |

### Season 12 — Additional data
_sheet rows 88–99_

| D | E |
|---|---|
|  | Prev. season standings: |
| 1 | Everest Motorsport |
| 2 | Formula Ferrari |
| 3 | McLaren FXRT |
| 4 | Vanwall Racing |
| 5 | Lotus Formula X |
| 6 | Alpine |
| 7 | Aston Martin RedBull Racing |
| 8 | Raven Racing |
| 9 | Stellaris GPRT |
| 10 | CycloneFox Cadillac |
| 11 | - |


## Season 13

> Source grid: 99 rows x 37 cols - 4 block(s).
>
> Colour legend for this season: **D9EAD3** = `SavedMVD`, **FFF2CC** = `MVD`, **D5A6BD** = `DNQ`, **B7B7B7** = `DNF`

### Season 13 — Driver values & earnings
_sheet rows 1–23_

| Rank (ch.): | Rank: | Driver: | Starting value: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Championship end result: | Earnings: | Total value: | AH | AJ | AK |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | Samuel Dan | 11300000 | 500000 | -1000000 `DNF` | -100000 `DNQ` | -100000 `DNQ` | 500000 | 200000 | -1000000 `DNF` | -100000 | -100000 `DNQ` | 0 | 500000 | 800000 | -100000 `DNQ` | 100000 | -100000 `DNQ` | 300000 | -100000 `DNQ` | 500000 | -100000 `DNQ` | -100000 `DNQ` | 100000 | 100000 | -100000 `DNQ` | 500000 | 5000000 | 6100000 | 17400000 | Green = SavedMVD `SavedMVD` |  | Driver backup list: |
| 2 | 4 | Andrea Ivanicova | 11600000 | -100000 `DNQ` | 0 | 0 | 800000 | 0 `SavedMVD` | 300000 | 500000 | -100000 `DNQ` | 200000 | 100000 | -100000 `DNQ` | 100000 | 500000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 | 0 | -100000 | 200000 | 100000 | 200000 | 3000000 | 5200000 | 16800000 | Yellow = MVD `MVD` | 1 | Matus800 |
| 3 | 6 | John Macak | 11900000 | -100000 | 200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 `SavedMVD` | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `DNQ` | 0 | 200000 | 500000 | -100000 `DNQ` | 500000 | 300000 | -100000 `MVD` | 800000 | 100000 | -200000 | 100000 | 300000 | 2000000 | 4000000 | 15900000 | Purple = DNQ `DNQ` | 2 | Adka |
| 4 | 7 | Matthew Stevens `DNF` | 11900000 | 100000 | -100000 `DNQ` | 100000 | -300000 `MVD` | 300000 | -100000 `MVD` | 200000 | -200000 `MVD` | 300000 | -100000 `DNQ` | -100000 | 100000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | 0 `SavedMVD` | 300000 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 500000 | -100000 `DNQ` | 100000 | 1000000 | 1700000 | 13600000 | Grey = DNF `DNF` | 3 | DonJoewonSong |
| 5 | 10 | Andrew Merimen `DNF` | 8600000 | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 | 0 | -100000 | -100000 | 0 | -100000 `DNQ` | -100000 | 0 | 300000 | 100000 | 300000 | 200000 | -100000 | -100000 `DNQ` | -100000 `DNQ` | 300000 | 100000 | 200000 | 300000 | -100000 `DNQ` | -100000 `DNQ` | 800000 | 1700000 | 10300000 |  | 4 | Rexik |
| 6 | 1 | Mateo Riccu `DNF` | 43600000 | -200000 `DNQ` | 0 | 0 | -100000 | -100000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 200000 | -200000 `DNQ` | 0 | -100000 | -200000 `DNQ` | 0 | 100000 | -200000 `DNQ` | -200000 `DNQ` | 300000 | -200000 `DNQ` | 0 `SavedMVD` | -200000 `DNQ` | 500000 | -300000 | 600000 | -1100000 | 42500000 | End result pay EQ | 5 | Merimen |
| 7 | 13 | Kimi Antonelli `DNF` | 3800000 | -100000 | 0 | 1000000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 500000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `MVD` | -100000 | -100000 `DNQ` | -100000 | -100000 `DNQ` | 200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `MVD` | 400000 | 1000000 | 4800000 | In debt | 6 | Gejmr |
| 8 | 11 | Theo Thomas `DNF` | 10200000 | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | 100000 | 500000 | -100000 `MVD` | -100000 `DNQ` | -100000 | 500000 | -100000 `MVD` | -100000 | -100000 | 0 | -100000 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | -200000 | -100000 | 300000 | -100000 | 10100000 |  | 7 | Kimi Antonelli |
| 9 | 8 | Darius Kucej `DNF` | 13500000 | 200000 | 300000 | -300000 | 0 | 0 | -200000 `DNQ` | 0 | -200000 `DNQ` | -300000 | -100000 | -300000 | -200000 `DNQ` | -200000 `DNQ` | 300000 | -200000 `DNQ` | -200000 `DNQ` | -300000 | -100000 | -200000 `DNQ` | 200000 | -200000 `DNQ` | -300000 | -300000 | -200000 `DNQ` | 200000 | -2600000 | 10900000 | 1st place | 8 | BlackPanthaa |
| 10 | 14 | Joe Leech `DNF` | 3300000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 200000 | -100000 `MVD` | 300000 | 300000 | -100000 `MVD` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 200000 | 100000 | -200000 `MVD` | -100000 `DNQ` | 0 | 200000 | -100000 `MVD` | 200000 | -100000 | 3200000 | 2nd place | 9 | Axar |
| 11 | 2 | Jodie Higgins `DNF` | 32600000 | -200000 `DNQ` | -200000 | -200000 `DNQ` | 200000 | -400000 `MVD` | -200000 `DNQ` | -200000 `DNQ` | -100000 | 0 | 0 | -200000 `DNQ` | 100000 | -200000 `DNQ` | 0 | 0 | 300000 | -200000 `DNQ` | 0 | -200000 `DNQ` | 0 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 0 | -2500000 | 30100000 | 3rd place | 10 | PlayingSouls |
| 12 | 9 | Charles Csuz `DNF` | 13100000 | -200000 | -200000 `DNQ` | 100000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 0 | 100000 | -200000 `DNQ` | 0 | -200000 | 0 | 0 | 100000 | -200000 `DNQ` | -300000 | -200000 `DNQ` | 300000 | -200000 | -200000 `DNQ` | -200000 `DNQ` | 0 | -2700000 | 10400000 | Grey = DNF `DNF` | 11 | MythicalHiro |
| 13 | 12 | Anton Yaushev `DNF` | 5300000 | 0 | 300000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | 100000 | -100000 `DNQ` | 100000 | -100000 | 200000 | -100000 `MVD` | 0 | 0 | 100000 | -100000 `MVD` | -100000 `DNQ` | -100000 | -100000 | 0 | 0 | -100000 | 0 | -400000 | 4900000 | DNF Penalty | 12 | LuminaryBerry |
| 14 | 15 | Karim Ali `DNF` | 2500000 | -100000 `DNQ` | 0 | -100000 | 0 | 0 | 0 | 0 | -100000 `DNQ` | 500000 | 0 | 100000 | 0 | -100000 `DNQ` | 0 | 0 | 0 | 0 | -100000 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -200000 | 2300000 | Penalty | 13 | Cement |
| 15 | 16 | Ramon Pooken `DNF` | 1800000 | 0 | 0 | 0 | 0 | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 300000 | 0 | -100000 `DNQ` | 100000 | -100000 | 200000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -400000 | 1400000 | Fastest Lap | 14 | MistyForest |
| 16 | 5 | Mark Gemers `DNF` | 19900000 | 100000 | -200000 `DNQ` | -100000 | -200000 `DNQ` | 0 | -200000 | -200000 `DNQ` | 100000 | 0 | 100000 | -300000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 0 | -200000 `DNQ` | -300000 | -200000 `DNQ` | -200000 `DNQ` | 0 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -400000 | -3600000 | 16300000 |  | 15 | Taiger |
| 17 | 18 | Elliot Higgins `DNF` | 1500000 | 0 | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `MVD` | 100000 | -500000 `DNF` | 100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 | 0 | 0 | 100000 | 0 | -100000 `DNQ` | 300000 | 0 | -100000 `DNQ` | 0 | 0 | -900000 | 600000 |  | 16 | Ericship |
| 18 | 17 | Chris Brownlee `DNF` | 1600000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 100000 | 100000 | -100000 `MVD` | -100000 `DNQ` | 0 | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 100000 | 0 | -900000 | 700000 |  |  |  |
| 19 | 19 | Samuel Derrxe `DNF` | 1500000 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 100000 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | -1100000 | 400000 |  |  |  |
| 20 | 20 | Eric Villenueve `DNF` | 1500000 | -100000 `DNQ` | 0 | 0 | 200000 | -100000 `DNQ` | 0 `SavedMVD` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -1100000 | 400000 |  |  |  |
|  | 21 | - `DNF` | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |  |  |  |
|  | 22 | - `DNF` | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |  |  |  |

### Season 13 — Driver points per race
_sheet rows 25–49_

| B | C | Vermilion2 | México GP | Metro | Velocity | Sahara Loop | Ares | Phoenixville | Silverwood | Canyon Giant | Grand Lluvia | Mulegé Int. | Aurora Bay | Badlands | Mirai RC | Guanajuato | Horizon | Greenstone | Stellar GP | White Dunes | Butterfly | Neo-Airen | Martinhall | Las Nubes | Lotus Ring | AB | AD | AE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Championship end result: | Fastest lap points: | Penalty points: |
| 6 | Mateo Riccu | - | 12 | 10 | 5 | 5 | - | - | - | - | 18 | - | 8 | 5 | - | 12 | 16 | - | - | 25 | - | 3 | - | 25 | 2 | 148 | 2 | 1 |
| 11 | Jodie Higgins | - | 3 | - | 18 | 1 | - | - | 5 | 6 | 8 | - | 16 | - | 12 | 10 | 25 | - | 8 | - | 12 | - | - | - | - | 125 | 1 | 2 |
| 2 | Andrea Ivanicova | - | 6 | 8 | 25 | 4 | 18 | 25 | - | 16 | 12 | - | 12 | 25 | - | - | - | 12 | - | 4 | 5 | 2 | 16 | 12 | 16 | 220 | 2 | 1 |
| 1 | Samuel Dan | 25 | DNF `DNF` | - | - | 25 | 16 | DNF `DNF` | 4 | - | 6 | 25 | 25 | - | 10 | - | 18 | - | 25 | - | - | 12 | 12 | - | 25 | 231 | 3 | 3 |
| 3 | John Macak | 2 | 16 | - | - | - | - | - | 1 | - | - | 18 | - | 8 | 16 | 25 | - | 25 | 18 | 5 | 25 | 10 | 1 | 10 | 18 | 200 | 2 | 1 |
| 10 | Joe Leech | - | - | 5 | - | 16 | 5 | 18 | 18 | 4 | - | 4 | - | 1 | - | - | - | - | 16 | 12 | 1 | - | 4 | 16 | 5 | 127 | 2 |  |
| 4 | Matthew Stevens | 12 | - | 12 | 1 | 18 | 6 | 16 | 2 | 18 | - | 3 | 10 | 10 | - | - | 1 | 18 | - | 8 | 6 | - | 25 | - | 12 | 180 | 2 |  |
| 5 | Andrew Merimen | - | - | 18 | 3 | 6 | 2 | 3 | 6 | - | 3 | 8 | 18 | 12 | 18 | 16 | 3 | - | - | 18 | 10 | 16 | 18 | - | - | 179 | 1 | 5 |
| 16 | Mark Gemers | 16 | - | 4 | - | 10 | 3 | - | 16 | 12 | 16 | 2 | - | - | - | - | 10 | - | 2 | - | - | 6 | - | - | - | 97 |  | 4 |
| 14 | Karim Ali | - | 5 | 1 | 6 | 3 | 8 | 4 | - | 25 | 4 | 12 | 6 | - | 2 | 5 | 6 | 5 | 1 | - | 3 | 8 | - | 8 | - | 112 |  | 11 |
| 15 | Ramon Pooken | 6 | 2 | 3 | 2 | - | 12 | - | - | 8 | - | - | 4 | 2 | - | 18 | 8 | - | 10 | 1 | 16 | - | - | 6 | - | 98 |  | 4 |
| 7 | Kimi Antonelli | 1 | 8 | 25 | - | - | - | 5 | 25 | - | - | - | - | 18 | 5 | 2 | - | 2 | - | 16 | - | - | - | 18 | 6 | 134 | 3 | 1 |
| 8 | Theo Thomas | - | 10 | - | - | 12 | 25 | 6 | - | 2 | 25 | 6 | 3 | 4 | 8 | 4 | - | 8 | 6 | - | - | - | 10 | 1 | 3 | 134 | 1 | 1 |
| 18 | Chris Brownlee | 10 | - | - | 4 | - | - | 10 | 12 | 3 | - | 5 | 1 | - | - | - | - | 6 | 3 | 3 | - | 4 | - | 3 | 10 | 74 |  | 4 |
| 12 | Charles Csuz | 3 | - | 16 | - | - | - | - | - | - | 10 | 16 | - | 6 | 3 | 8 | 12 | 16 | - | 2 | - | 25 | 3 | - | - | 121 | 1 | 2 |
| 9 | Darius Kucej | 18 | 25 | 2 | 10 | 8 | - | 8 | - | 1 | 5 | 1 | - | - | 25 | - | - | 1 | 5 | - | 18 | - | 2 | 2 | - | 131 |  | 6 |
| 13 | Anton Yaushev | 8 | 18 | - | - | - | - | 12 | - | 10 | - | 10 | 2 | 16 | 6 | 3 | 5 | 10 | 4 | - | 2 | 1 | 8 | 4 | 1 | 121 | 1 | 2 |
| 20 | Eric Villenueve | - | 4 | 6 | 16 | - | 1 | - | 3 | - | 1 | - | - | - | 4 | 6 | - | 3 | - | - | 4 | 5 | 6 | - | - | 60 | 1 | 4 |
| 17 | Elliot Higgins | 5 | - | - | 12 | 2 | 10 | DNF `DNF` | 10 | - | 2 | - | - | - | 1 | 1 | 4 | 4 | 12 | 6 | - | 18 | 5 | - | 4 | 97 | 1 | 8 |
| 19 | Samuel Derrxe | 4 | - | - | 8 | - | 4 | - | 8 | 5 | - | - | 5 | 3 | - | - | 2 | - | - | 10 | 8 | - | - | 5 | 8 | 70 |  | 3 |
| 21 | - `DNF` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |  |  |
| 22 | - `DNF` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |  |  |
|  |  | Overcast | Clear | Light Rain | Light Rain | Light Rain | Light Rain | Clear | Gale | Light rain | Clear | Overcast | Clear - Sunset | Storm | Heavy Rain | Overcast | Gale | Light rain | Overcast | Clear - Night | Fog | Clear - Sunset | Clear | Clear - Sunset | Heavy Rain |  |  |  |

### Season 13 — Constructor standings
_sheet rows 51–86_

| Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: | H | Quarter-season standings: | K | N | Half-season standings: | Q | T | 3Quarter-season standings: | W | AA | Season finale standings: | AD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 | Formula Ferrari | 148 | 125 | 273 | 1 | Samuel Dan | /\ 2 | 1 | Andrea Ivanicova | /\ 1 | 1 | Samuel Dan | /\ 1 | 1 | Samuel Dan | -- |
| 1 | Lotus Formula X | 220 | 231 | 451 | 2 | Andrea Ivanicova | /\ 9 | 2 | Samuel Dan | \/ 1 | 2 | Andrea Ivanicova | \/ 1 | 2 | Andrea Ivanicova | -- |
| 3 | McLaren FXRT | 200 | 127 | 327 | 3 | Darius Kucej | /\ 17 | 3 | Matthew Stevens | /\ 1 | 3 | John Macak | /\ 14 | 3 | John Macak | -- |
| 2 | Everest Motorsport | 180 | 179 | 359 | 4 | Matthew Stevens | /\ 1 | 4 | Theo Thomas | /\ 1 | 4 | Matthew Stevens | \/ 1 | 4 | Matthew Stevens | -- |
| 7 | Toyota | 97 | 112 | 209 | 5 | Theo Thomas | /\ 5 | 5 | Mark Gemers | /\ 2 | 5 | Theo Thomas | \/ 1 | 5 | Andrew Merimen | /\ 1 |
| 6 | Raven Racing | 98 | 134 | 232 | 6 | Kimi Antonelli | /\ 1 | 6 | Darius Kucej | \/ 3 | 6 | Andrew Merimen | /\ 3 | 6 | Mateo Riccu | /\ 6 |
| 8 | Aston Martin RedBull Racing | 134 | 74 | 208 | 7 | Mark Gemers | /\ 2 | 7 | Karim Ali | /\ 8 | 7 | Jodie Higgins | /\ 6 | 7 | Kimi Antonelli | /\ 4 |
| 5 | Vanwall Racing | 121 | 131 | 252 | 8 | Mateo Riccu | \/ 7 | 8 | Joe Leech | /\ 4 | 8 | Darius Kucej | \/ 2 | 8 | Theo Thomas | \/ 3 |
| 9 | Alpine | 121 | 60 | 181 | 9 | Elliot Higgins | /\ 9 | 9 | Andrew Merimen | /\ 1 | 9 | Anton Yaushev | /\ 2 | 9 | Darius Kucej | \/ 1 |
| 10 | Mercedes-Benz Autosport | 97 | 70 | 167 | 10 | Andrew Merimen | /\ 4 | 10 | Kimi Antonelli | \/ 4 | 10 | Karim Ali | \/ 3 | 10 | Joe Leech | /\ 5 |
| 11 | - `DNF` | 0 | 0 | 0 | 11 | Eric Villenueve | /\ 6 | 11 | Anton Yaushev | /\ 2 | 11 | Kimi Antonelli | \/ 1 | 11 | Jodie Higgins | \/ 4 |
|  |  |  |  |  | 12 | Joe Leech | /\ 1 | 12 | Mateo Riccu | \/ 4 | 12 | Mateo Riccu | -- | 12 | Charles Csuz | /\ 2 |
|  |  |  | Prev. season standings: |  | 13 | Anton Yaushev | /\ 3 | 13 | Jodie Higgins | /\ 3 | 13 | Mark Gemers | \/ 8 | 13 | Anton Yaushev | \/ 4 |
|  |  | 1 | Mateo Riccu |  | 14 | Ramon Pooken | /\ 1 | 14 | Chris Brownlee | /\ 6 | 14 | Charles Csuz | /\ 1 | 14 | Karim Ali | \/ 4 |
|  |  | 2 | Jodie Higgins |  | 15 | Karim Ali | \/ 9 | 15 | Charles Csuz | /\ 2 | 15 | Joe Leech | \/ 7 | 15 | Ramon Pooken | /\ 1 |
|  |  | 3 | Samuel Dan |  | 16 | Jodie Higgins | \/ 14 | 16 | Elliot Higgins | \/ 7 | 16 | Ramon Pooken | /\ 2 | 16 | Mark Gemers | \/ 3 |
|  |  | 4 | John Macak |  | 17 | Charles Csuz | \/ 9 | 17 | John Macak | /\ 1 | 17 | Elliot Higgins | \/ 1 | 17 | Elliot Higgins | -- |
|  |  | 5 | Matthew Stevens |  | 18 | John Macak | \/ 14 | 18 | Ramon Pooken | \/ 4 | 18 | Chris Brownlee | \/ 4 | 18 | Chris Brownlee | -- |
|  |  | 6 | Karim Ali |  | 19 | Samuel Derrxe | -- | 19 | Samuel Derrxe | -- | 19 | Eric Villenueve | /\ 1 | 19 | Samuel Derrxe | /\ 1 |
|  |  | 7 | Kimi Antonelli |  | 20 | Chris Brownlee | \/ 8 | 20 | Eric Villenueve | \/ 9 | 20 | Samuel Derrxe | \/ 1 | 20 | Eric Villenueve | \/ 1 |
|  |  | 8 | Charles Csuz |  | 21 | - |  | 21 | - |  | 21 | - |  | 21 | - |  |
|  |  | 9 | Mark Gemers |  | 22 | - |  | 22 | - |  | 22 | - |  | 22 | - |  |
|  |  | 10 | Theo Thomas |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | 11 | Andrea Ivanicova |  |  | Quarter-season standings: |  |  | Half-season standings: |  |  | 3Quarter-season standings: |  |  | Season finale standings: |  |
|  |  | 12 | Chris Brownlee |  | 1 | Lotus Formula X `SavedMVD` | /\ 1 | 1 | Lotus Formula X `SavedMVD` | -- | 1 | Lotus Formula X `SavedMVD` | -- | 1 | Lotus Formula X | -- |
|  |  | 13 | Joe Leech |  | 2 | Vanwall Racing `SavedMVD` | /\ 6 | 2 | Everest Motorsport `SavedMVD` | /\ 1 | 2 | Everest Motorsport `SavedMVD` | -- | 2 | Everest Motorsport | -- |
|  |  | 14 | Andrew Merimen |  | 3 | Everest Motorsport `SavedMVD` | /\ 1 | 3 | Toyota `SavedMVD` | /\ 3 | 3 | McLaren FXRT `SavedMVD` | /\ 4 | 3 | McLaren FXRT | -- |
|  |  | 15 | Ramon Pooken |  | 4 | Raven Racing `SavedMVD` | /\ 2 | 4 | Aston Martin RedBull Racing `SavedMVD` | /\ 1 | 4 | Formula Ferrari `SavedMVD` | /\ 2 | 4 | Formula Ferrari `SavedMVD` | -- |
|  |  | 16 | Anton Yakushev |  | 5 | Aston Martin RedBull Racing `SavedMVD` | /\ 2 | 5 | Vanwall Racing `SavedMVD` | \/ 3 | 5 | Vanwall Racing `SavedMVD` | -- | 5 | Vanwall Racing `SavedMVD` | -- |
|  |  | 17 | Eric Villenueve |  | 6 | Toyota `SavedMVD` | \/ 1 | 6 | Formula Ferrari `SavedMVD` | /\ 1 | 6 | Toyota `SavedMVD` | \/ 3 | 6 | Raven Racing `SavedMVD` | /\ 2 |
|  |  | 18 | Elliot Higgins |  | 7 | Formula Ferrari `SavedMVD` | \/ 6 | 7 | McLaren FXRT `SavedMVD` | /\ 3 | 7 | Aston Martin RedBull Racing `SavedMVD` | \/ 3 | 7 | Toyota `SavedMVD` | \/ 1 |
|  |  | 19 | Samuel Derrxe |  | 8 | Alpine `SavedMVD` | /\ 1 | 8 | Raven Racing `SavedMVD` | \/ 4 | 8 | Raven Racing `SavedMVD` | -- | 8 | Aston Martin RedBull Racing `SavedMVD` | \/ 1 |
|  |  | 20 | Darius Kucej |  | 9 | Mercedes-Benz Autosport `SavedMVD` | x | 9 | Alpine `SavedMVD` | \/ 1 | 9 | Alpine `SavedMVD` | -- | 9 | Alpine `SavedMVD` | -- |
|  |  | 21 | - |  | 10 | McLaren FXRT `SavedMVD` | \/ 7 | 10 | Mercedes-Benz Autosport `SavedMVD` | \/ 1 | 10 | Mercedes-Benz Autosport `SavedMVD` | -- | 10 | Mercedes-Benz Autosport `SavedMVD` | -- |
|  |  | 22 | - |  | 11 | - `SavedMVD` |  | 11 | - `SavedMVD` |  | 11 | - `SavedMVD` |  | 11 | - `SavedMVD` |  |

### Season 13 — Additional data
_sheet rows 88–99_

| D | E |
|---|---|
|  | Prev. season standings: |
| 1 | Formula Ferrari |
| 2 | Lotus Formula X |
| 3 | McLaren FXRT |
| 4 | Everest Motorsport |
| 5 | Toyota |
| 6 | Raven Racing |
| 7 | Aston Martin RedBull Racing |
| 8 | Vanwall Racing |
| 9 | Alpine |
| 10 | Stellaris Mercedes |
| 11 | - |


## Season 14

> Source grid: 99 rows x 37 cols - 3 block(s).
>
> Colour legend for this season: **D9EAD3** = `SavedMVD`, **FFF2CC** = `MVD`, **D5A6BD** = `DNQ`, **B7B7B7** = `DNF`

### Season 14 — Driver values & earnings
_sheet rows 1–23_

| Rank (ch.): | Rank: | Driver: | Starting value: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Championship end result: | Earnings: | Total value: | AH | AJ | AK |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | John Macak | 15900000 | 200000 | -200000 `DNQ` | -200000 `DNQ` | 500000 | -100000 | 0 | 0 | 300000 | -100000 `MVD` | 500000 | 100000 | -200000 `DNQ` | 200000 | 200000 | 300000 | -100000 `MVD` | 300000 | -200000 `DNQ` | -300000 | 0 | 300000 | -200000 `DNQ` | -200000 `DNQ` | 300000 | 5000000 | 6400000 | 22300000 | Green = SavedMVD `SavedMVD` |  | Driver backup list: |
| 2 | 4 | Samuel Dan | 17400000 | 300000 | -200000 `DNQ` | 300000 | 100000 | 100000 | -200000 `DNQ` | -200000 `DNQ` | 0 `SavedMVD` | 0 | -200000 `DNQ` | -200000 `DNQ` | 100000 | 300000 | -200000 `DNQ` | 0 | 100000 | 200000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 100000 | -100000 `MVD` | 100000 | 3000000 | 2600000 | 20000000 | Yellow = MVD `MVD` | 1 | Rexik |
| 3 | 7 | Andrew Merimen | 10300000 | 0 | 200000 | -100000 | 0 | -100000 | 100000 | 300000 | 200000 | 300000 | 200000 | -1000000 `DNF` | 300000 | 100000 | 500000 | 100000 | 100000 | -100000 `DNQ` | -100000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 | 0 `SavedMVD` | 0 | 2000000 | 2800000 | 13100000 | Purple = DNQ `DNQ` | 2 | Merimen |
| 4 | 6 | Matthew Stevens `DNF` | 13600000 | 0 | -300000 | 0 | 0 | -100000 `MVD` | -200000 `DNQ` | 300000 | 200000 | 100000 | -300000 | 200000 | 300000 | -200000 `DNQ` | 0 | -200000 `DNQ` | 0 | -100000 | 0 | 0 | 300000 | -200000 `DNQ` | -300000 | -200000 `DNQ` | -200000 `DNQ` | 1000000 | 100000 | 13700000 | Grey = DNF `DNF` | 3 | LuminaryBerry |
| 5 | 5 | Andrea Ivanicova `DNF` | 16800000 | 0 | 0 | 0 | -200000 `DNQ` | -100000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -100000 | -100000 | 100000 | -200000 `DNQ` | 200000 | 100000 | -100000 `MVD` | -200000 `DNQ` | -100000 | 200000 | 0 | 300000 | -200000 `DNQ` | 800000 | -800000 | 16000000 |  | 4 | MistyForest |
| 6 | 12 | Kimi Antonelli `DNF` | 4800000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 1000000 | 200000 | -100000 `DNQ` | -100000 | 100000 | 100000 | 100000 | -100000 | -100000 | 300000 | 500000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 200000 | -100000 `DNQ` | -100000 `DNQ` | 100000 | 600000 | 1900000 | 6700000 | End result pay EQ | 5 | Axar |
| 7 | 10 | Charles Csuz `DNF` | 10400000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 100000 | 0 | 0 | 100000 | 100000 | 800000 | 100000 | -1000000 `DNF` | -100000 | 0 | 0 | -100000 `DNQ` | 0 `SavedMVD` | 0 | -100000 `DNQ` | 200000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 400000 | 0 | 10400000 | In debt | 6 | Kimi Antonelli |
| 8 | 2 | Jodie Higgins `DNF` | 30100000 | -100000 | 200000 | -100000 `MVD` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -300000 | -200000 | -200000 `DNQ` | 0 | -200000 `DNQ` | -200000 `DNQ` | 0 | 100000 | 0 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 100000 | -200000 `DNQ` | 0 | 0 | 200000 | 300000 | -2000000 | 28100000 |  | 7 | Gejmr |
| 9 | 8 | Mark Gemers `DNF` | 16300000 | -200000 `DNQ` | -200000 | -100000 | -200000 `DNQ` | 0 | -200000 `MVD` | -300000 | 0 | 0 | -200000 | -1000000 `DNF` | 0 | -100000 | 0 | -100000 | -300000 | 0 | -1000000 `DNF` | -300000 | -200000 `DNQ` | -200000 | 200000 | 100000 | 0 | 200000 | -4100000 | 12200000 | 1st place | 8 | Matus800 |
| 10 | 9 | Darius Kucej `DNF` | 10900000 | 0 | 500000 | -100000 | 300000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 100000 | -100000 | -100000 `DNQ` | -100000 `DNQ` | 200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 | -100000 `DNQ` | -200000 | 100000 | -100000 `DNQ` | 0 `SavedMVD` | 200000 | 100000 | 11000000 | 2nd place | 9 | PlayingSouls |
| 11 | 1 | Mateo Riccu `DNF` | 42500000 | -200000 `DNQ` | 0 | -200000 `DNQ` | -200000 `DNQ` | 0 `SavedMVD` | -300000 | 0 | -200000 | -200000 `DNQ` | 200000 | 300000 | -400000 `MVD` | -200000 | -200000 `DNQ` | -300000 | -200000 `DNQ` | -300000 | 100000 | -200000 | 200000 | 0 `SavedMVD` | -1000000 `DNF` | -300000 | -200000 `DNQ` | 0 | -3800000 | 38700000 | 3rd place | 10 | BlackPanthaa |
| 12 | 16 | Chris Brownlee `DNF` | 1500000 | -100000 | -100000 `DNQ` | 200000 | -100000 | -100000 `DNQ` | 100000 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 | 0 | -100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 0 | 500000 | 300000 | -100000 `DNQ` | 0 | -200000 | 1300000 | Grey = DNF `DNF` | 11 | DonJoewonSong |
| 13 | 13 | Anton Yakushev `DNF` | 4900000 | 0 | -100000 | 300000 | -200000 `MVD` | -100000 | -100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 500000 | 100000 | -100000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -600000 | 4300000 | DSQ Penalty | 12 | Adaqxdd |
| 14 | 11 | Theo Thomas `DNF` | 10100000 | -100000 `DNQ` | -100000 | -100000 `DNQ` | 0 | 300000 | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 `SavedMVD` | -100000 `DNQ` | 0 | -100000 `DNQ` | 100000 | 0 | 500000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -600000 | 9500000 | Penalty | 13 | Cement |
| 15 | 17 | Elliot Higgins `DNF` | 1500000 | -100000 `DNQ` | 0 | -100000 | -100000 `DNQ` | 500000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 | -300000 `DNF` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 300000 | 0 | 0 | 0 | 0 | 0 | 0 | -500000 | 1000000 | Fastest Lap | 14 | Stevio |
| 16 | 15 | Joe Leech `DNF` | 3200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 100000 | 300000 | -100000 `MVD` | 0 | -100000 `DNQ` | 0 | -500000 `DNF` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 100000 | -100000 `DNQ` | 0 | 0 | 0 | -200000 | -1300000 | 1900000 |  | 15 | MythicalHiro |
| 17 | 14 | Taylor Stevio `DNF` | 3000000 | 200000 | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 | 100000 | -100000 `MVD` | 100000 | -100000 `MVD` | 0 | -1000000 | 2000000 |  | 16 | Spawnpoint |
| 18 | 21 | Karim Ali `DNF` | 1500000 | -100000 `DNQ` | 100000 | -100000 `MVD` | 0 | -100000 `DNQ` | 200000 | -100000 `MVD` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -300000 `DNF` | 0 | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -1600000 | -100000 |  |  |  |
| 19 | 18 | Ramon Pooken `DNF` | 2300000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -300000 `DNF` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 100000 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -1600000 | 700000 |  |  |  |
| 20 | 22 | Samuel Derrxe `DNF` | 1500000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -300000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -1900000 | -400000 |  |  |  |
|  | 19 | - `DNF` | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |  |  |  |
|  | 20 | - `DNF` | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |  |  |  |

### Season 14 — Driver points per race
_sheet rows 25–86_

| B | C | Sahara Loop | Vermilion2 | Horizon | Ares | México GP | White Dunes | Mulegé Int. | Aurora Bay | Badlands | Grand Lluvia | Canyon Giant | Mirai RC | Greenstone | Velocity | Neo-Airen | Martinhall | Butterfly | Metro | Phoenixville | Guanajuato | Stellar GP | Las Nubes | Lotus Ring | Silverwood | AB | AD | AE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Championship end result: | Fastest lap points: | Penalty points: |
| 5 | Andrea Ivanicova | 12 | 12 | 10 | - | 4 | - | - | - | - | - | - | 5 | 4 | 16 | - | 18 | 16 | 6 | - | 5 | 18 | 12 | 25 | - | 163 |  |  |
| 2 | Samuel Dan | 25 | - | 25 | 16 | 16 | - | - | 4 | 6 | - | - | 16 | 25 | - | 12 | 16 | 18 | - | - | - | - | 16 | 6 | 16 | 221 | 4 | 2 |
| 4 | Matthew Stevens | 8 | 1 | 6 | 12 | 6 | - | 25 | 18 | 16 | 2 | 18 | 25 | - | 6 | - | 8 | 4 | 10 | 8 | 25 | - | 2 | - | - | 200 |  | 1 |
| 3 | Andrew Merimen | 2 | 16 | 4 | 6 | 2 | 10 | 18 | 16 | 18 | 16 | DNF `DNF` | 18 | 12 | 25 | 10 | 10 | - | 2 | 10 | - | - | 3 | 4 | 5 | 209 | 2 |  |
| 1 | John Macak | 18 | - | - | 25 | 5 | 8 | 12 | 25 | 8 | 25 | 16 | - | 18 | 18 | 25 | 6 | 25 | - | 2 | 10 | 25 | - | - | 25 | 300 | 4 |  |
| 10 | Darius Kucej | 5 | 25 | 3 | 18 | - | - | - | 5 | 12 | 4 | - | - | 16 | - | - | - | - | 18 | 4 | - | 1 | 10 | - | 1 | 124 | 2 | 2 |
| 8 | Jodie Higgins | 4 | 18 | 8 | - | - | - | - | 1 | 3 | - | 12 | - | - | 12 | 16 | 12 | - | - | - | 16 | - | 6 | 12 | 18 | 139 | 1 |  |
| 6 | Kimi Antonelli | 10 | - | - | - | - | 25 | 16 | - | 1 | 12 | 10 | 10 | 2 | 2 | 18 | 25 | - | - | - | - | 16 | - | - | 12 | 161 | 2 |  |
| 7 | Charles Csuz | - | 8 | - | 10 | 8 | 5 | 10 | 12 | 25 | 10 | DNF `DNF` | 4 | 8 | 8 | - | 4 | 6 | - | 16 | - | 5 | - | 8 | - | 149 | 2 | 1 |
| 17 | Taylor Stevio | 16 | - | 12 | - | - | - | 5 | - | - | - | - | 12 | - | - | - | - | 5 | 3 | - | 1 | 12 | 4 | 10 | 4 | 86 | 2 | 1 |
| 9 | Mark Gemers | - | 3 | 5 | - | 10 | 4 | 2 | 10 | 10 | 3 | DNF `DNF` | 8 | 5 | 10 | 5 | 2 | 12 | DNF `DNF` | 1 | - | 3 | 18 | 16 | 10 | 138 | 1 | 2 |
| 12 | Chris Brownlee | 1 | - | 16 | 1 | - | 12 | 4 | 8 | - | - | - | - | 6 | 1 | 4 | 1 | - | 5 | - | 8 | 6 | 25 | 18 | - | 116 |  |  |
| 18 | Karim Ali | - | 10 | 2 | 3 | - | 16 | 3 | - | - | - | DNF `DNF` | 2 | 10 | - | - | - | 3 | - | - | - | - | - | - | - | 49 |  | 1 |
| 20 | Samuel Derrxe | 6 | - | - | - | - | 6 | - | - | 4 | - | - | - | - | 4 | 1 | 5 | - | - | DSQ | 4 | - | - | - | 2 | 32 |  | 12 |
| 11 | Mateo Riccu | - | 6 | - | - | 3 | 1 | 8 | 3 | - | 18 | 25 | 1 | 3 | - | 2 | - | 1 | 16 | 3 | 18 | 8 | DNF `DNF` | 1 | - | 119 | 2 |  |
| 14 | Theo Thomas | - | 4 | - | 5 | 18 | 3 | - | - | - | 8 | - | - | 1 | - | 6 | - | 10 | 8 | 25 | - | - | - | - | 6 | 95 | 1 |  |
| 13 | Anton Yakushev | 3 | 2 | 18 | 2 | 1 | 2 | - | - | 5 | 5 | - | - | - | 3 | 8 | - | - | 25 | 12 | 2 | 10 | - | - | - | 98 |  |  |
| 19 | Ramon Pooken | - | - | - | 8 | - | - | 2 | - | 2 | - | DNF `DNF` | - | - | - | 3 | 3 | - | 12 | - | 3 | 2 | - | 5 | - | 40 |  |  |
| 15 | Elliot Higgins | - | 5 | 1 | - | 25 | - | - | 2 | - | 1 | DNF `DNF` | 6 | - | 5 | - | - | 2 | 4 | 18 | 6 | 4 | 5 | 2 | 8 | 95 | 1 | 3 |
| 16 | Joe Leech | - | - | - | 4 | 12 | 18 | 6 | 6 | - | 6 | DNF `DNF` | 3 | - | - | - | - | 8 | - | 6 | 12 | - | 8 | 3 | 3 | 95 |  |  |
| 21 | - `DNF` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |  |  |
| 22 | - `DNF` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |  |  |
|  |  | Clear | Heavy Rain | Light Rain | Light Rain | Fog | Light Rain | Heavy Rain | Light Rain | Sandstorm | Clear | Overcast | Heavy Rain | Light Rain | Clear P-Rain | Clear - Sunset | Light Rain | Clear | Overcast | Clear | Heavy Rain | Overcast | Clear - Dawn | Heavy Rain | Light Rain |  |  |  |
|  |  |  |  |  | lost media |  |  | lost media |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: |  |  | Quarter-season standings: |  |  |  |  |  | Half-season standings: |  |  |  |  |  | 3Quarter-season standings: |  |  |  |  |  |  | Season finale standings: |  |  |
| 3 | Lotus Formula X | 163 | 221 | 384 |  | 1 | Samuel Dan |  | -- |  |  | 1 | John Macak |  | /\ 1 |  |  | 1 | John Macak |  | -- |  |  |  | 1 | John Macak | -- |  |
| 2 | Everest Motorsport | 200 | 209 | 409 |  | 2 | John Macak |  | /\ 1 |  |  | 2 | Matthew Stevens |  | /\ 6 |  |  | 2 | Andrew Merimen |  | /\ 1 |  |  |  | 2 | Samuel Dan | /\ 1 |  |
| 1 | McLaren FXRT | 300 | 124 | 424 |  | 3 | Darius Kucej |  | /\ 6 |  |  | 3 | Andrew Merimen |  | /\ 1 |  |  | 3 | Samuel Dan |  | /\ 1 |  |  |  | 3 | Andrew Merimen | \/ 1 |  |
| 4 | Formula Ferrari | 139 | 161 | 300 |  | 4 | Andrew Merimen |  | /\ 1 |  |  | 4 | Samuel Dan |  | \/ 3 |  |  | 4 | Matthew Stevens |  | \/ 2 |  |  |  | 4 | Matthew Stevens | -- |  |
| 6 | Vanwall Racing | 149 | 86 | 235 |  | 5 | Andrea Ivanicova |  | \/ 3 |  |  | 5 | Charles Csuz |  | /\ 5 |  |  | 5 | Kimi Antonelli |  | /\ 1 |  |  |  | 5 | Andrea Ivanicova | /\ 3 |  |
| 5 | Raven Racing | 138 | 116 | 254 |  | 6 | Kimi Antonelli |  | /\ 1 |  |  | 6 | Kimi Antonelli |  | -- |  |  | 6 | Charles Csuz |  | \/ 1 |  |  |  | 6 | Kimi Antonelli | \/ 1 |  |
| 10 | Toyota | 49 | 32 | 81 |  | 7 | Joe Leech |  | /\ 3 |  |  | 7 | Darius Kucej |  | \/ 4 |  |  | 7 | Darius Kucej |  | -- |  |  |  | 7 | Charles Csuz | \/ 1 |  |
| 7 | Aston Martin RedBull Racing | 119 | 95 | 214 |  | 8 | Matthew Stevens |  | \/ 4 |  |  | 8 | Mateo Riccu |  | /\ 11 |  |  | 8 | Andrea Ivanicova |  | /\ 5 |  |  |  | 8 | Jodie Higgins | /\ 3 |  |
| 9 | Alpine | 98 | 40 | 138 |  | 9 | Elliot Higgins |  | /\ 8 |  |  | 9 | Mark Gemers |  | /\ 8 |  |  | 9 | Mark Gemers |  | -- |  |  |  | 9 | Mark Gemers | -- |  |
| 8 | Mercedes-Benz Autosport | 95 | 95 | 190 |  | 10 | Charles Csuz |  | /\ 2 |  |  | 10 | Joe Leech |  | \/ 3 |  |  | 10 | Mateo Riccu |  | \/ 2 |  |  |  | 10 | Darius Kucej | \/ 3 |  |
| 11 | - `DNF` | 0 | 0 | 0 |  | 11 | Karim Ali |  | /\ 3 |  |  | 11 | Taylor Stevio |  | /\ 2 |  |  | 11 | Jodie Higgins |  | /\ 1 |  |  |  | 11 | Mateo Riccu | \/ 1 |  |
|  |  |  |  |  |  | 12 | Jodie Higgins |  | \/ 1 |  |  | 12 | Jodie Higgins |  | -- |  |  | 12 | Anton Yakushev |  | /\ 5 |  |  |  | 12 | Chris Brownlee | /\ 3 |  |
|  |  |  | Prev. season standings: |  |  | 13 | Taylor Stevio |  | x |  |  | 13 | Andrea Ivanicova |  | \/ 8 |  |  | 13 | Theo Thomas |  | /\ 3 |  |  |  | 13 | Anton Yakushev | \/ 1 |  |
|  |  | 1 | Samuel Dan |  |  | 14 | Chris Brownlee |  | /\ 4 |  |  | 14 | Chris Brownlee |  | -- |  |  | 14 | Joe Leech |  | \/ 4 |  |  |  | 14 | Theo Thomas | \/ 1 |  |
|  |  | 2 | Andrea Ivanicova |  |  | 15 | Theo Thomas |  | \/ 7 |  |  | 15 | Elliot Higgins |  | \/ 6 |  |  | 15 | Chris Brownlee |  | \/ 1 |  |  |  | 15 | Elliot Higgins | /\ 2 |  |
|  |  | 3 | John Macak |  |  | 16 | Anton Yakushev |  | \/ 3 |  |  | 16 | Theo Thomas |  | \/ 1 |  |  | 16 | Taylor Stevio |  | \/ 5 |  |  |  | 16 | Joe Leech | \/ 2 |  |
|  |  | 4 | Matthew Stevens |  |  | 17 | Mark Gemers |  | \/ 1 |  |  | 17 | Anton Yakushev |  | \/ 1 |  |  | 17 | Elliot Higgins |  | \/ 2 |  |  |  | 17 | Taylor Stevio | \/ 1 |  |
|  |  | 5 | Andrew Merimen |  |  | 18 | Samuel Derrxe |  | /\ 1 |  |  | 18 | Karim Ali |  | \/ 7 |  |  | 18 | Karim Ali |  | -- |  |  |  | 18 | Karim Ali | -- |  |
|  |  | 6 | Mateo Riccu |  |  | 19 | Mateo Riccu |  | \/ 13 |  |  | 19 | Samuel Derrxe |  | \/ 1 |  |  | 19 | Ramon Pooken |  | /\ 1 |  |  |  | 19 | Ramon Pooken | -- |  |
|  |  | 7 | Kimi Antonelli |  |  | 20 | Ramon Pooken |  | \/ 5 |  |  | 20 | Ramon Pooken |  | -- |  |  | 20 | Samuel Derrxe |  | \/ 1 |  |  |  | 20 | Samuel Derrxe | -- |  |
|  |  | 8 | Theo Thomas |  |  | 21 | - |  |  |  |  | 21 | - |  |  |  |  | 21 | - |  |  |  |  |  | 21 | - |  |  |
|  |  | 9 | Darius Kucej |  |  | 22 | - |  |  |  |  | 22 | - |  |  |  |  | 22 | - |  |  |  |  |  | 22 | - |  |  |
|  |  | 10 | Joe Leech |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | 11 | Jodie Higgins |  |  |  | Quarter-season standings: |  |  |  |  |  | Half-season standings: |  |  |  |  |  | 3Quarter-season standings: |  |  |  |  |  |  | Season finale standings: |  |  |
|  |  | 12 | Charles Csuz |  |  | 1 | Lotus Formula X `SavedMVD` |  | -- |  |  | 1 | Everest Motorsport `SavedMVD` |  | /\ 2 |  |  | 1 | Everest Motorsport `SavedMVD` |  | -- |  |  |  | 1 | McLaren FXRT | /\ 1 |  |
|  |  | 13 | Anton Yaushev |  |  | 2 | McLaren FXRT `SavedMVD` |  | /\ 1 |  |  | 2 | McLaren FXRT `SavedMVD` |  | -- |  |  | 2 | McLaren FXRT `SavedMVD` |  | -- |  |  |  | 2 | Everest Motorsport | \/ 1 |  |
|  |  | 14 | Karim Ali |  |  | 3 | Everest Motorsport `SavedMVD` |  | \/ 1 |  |  | 3 | Lotus Formula X `SavedMVD` |  | \/ 2 |  |  | 3 | Lotus Formula X `SavedMVD` |  | -- |  |  |  | 3 | Lotus Formula X | -- |  |
|  |  | 15 | Ramon Pooken |  |  | 4 | Formula Ferrari `SavedMVD` |  | -- |  |  | 4 | Vanwall Racing `SavedMVD` |  | /\ 2 |  |  | 4 | Formula Ferrari `SavedMVD` |  | /\ 1 |  |  |  | 4 | Formula Ferrari `SavedMVD` | -- |  |
|  |  | 16 | Mark Gemers |  |  | 5 | Mercedes-Benz Autosport `SavedMVD` |  | /\ 5 |  |  | 5 | Formula Ferrari `SavedMVD` |  | \/ 1 |  |  | 5 | Vanwall Racing `SavedMVD` |  | \/ 1 |  |  |  | 5 | Raven Racing `SavedMVD` | /\ 2 |  |
|  |  | 17 | Elliot Higgins |  |  | 6 | Vanwall Racing `SavedMVD` |  | \/ 1 |  |  | 6 | Aston Martin RedBull Racing `SavedMVD` |  | /\ 3 |  |  | 6 | Aston Martin RedBull Racing `SavedMVD` |  | -- |  |  |  | 6 | Vanwall Racing `SavedMVD` | \/ 1 |  |
|  |  | 18 | Chris Brownlee |  |  | 7 | Raven Racing `SavedMVD` |  | \/ 1 |  |  | 7 | Raven Racing `SavedMVD` |  | -- |  |  | 7 | Raven Racing `SavedMVD` |  | -- |  |  |  | 7 | Aston Martin RedBull Racing `SavedMVD` | \/ 1 |  |
|  |  | 19 | Samuel Derrxe |  |  | 8 | Toyota `SavedMVD` |  | \/ 1 |  |  | 8 | Mercedes-Benz Autosport `SavedMVD` |  | \/ 3 |  |  | 8 | Mercedes-Benz Autosport `SavedMVD` |  | -- |  |  |  | 8 | Mercedes-Benz Autosport `SavedMVD` | -- |  |
|  |  | 20 | Eric Villenueve |  |  | 9 | Aston Martin RedBull Racing `SavedMVD` |  | \/ 1 |  |  | 9 | Toyota `SavedMVD` |  | \/ 1 |  |  | 9 | Alpine `SavedMVD` |  | /\ 1 |  |  |  | 9 | Alpine `SavedMVD` | -- |  |
|  |  | 21 | - |  |  | 10 | Alpine `SavedMVD` |  | \/ 1 |  |  | 10 | Alpine `SavedMVD` |  | -- |  |  | 10 | Toyota `SavedMVD` |  | \/ 1 |  |  |  | 10 | Toyota `SavedMVD` | -- |  |
|  |  | 22 | - |  |  | 11 | - `SavedMVD` |  |  |  |  | 11 | - `SavedMVD` |  |  |  |  | 11 | - `SavedMVD` |  |  |  |  |  | 11 | - `SavedMVD` |  |  |

### Season 14 — Constructor standings
_sheet rows 88–99_

| D | E |
|---|---|
|  | Prev. season standings: |
| 1 | Lotus Formula X |
| 2 | Everest Motorsport |
| 3 | McLaren FXRT |
| 4 | Formula Ferrari |
| 5 | Vanwall Racing |
| 6 | Raven Racing |
| 7 | Toyota |
| 8 | Aston Martin RedBull Racing |
| 9 | Alpine |
| 10 | Mercedes-Benz Autosport |
| 11 | - |


## Season 15

> Source grid: 99 rows x 37 cols - 3 block(s).
>
> Colour legend for this season: **D9EAD3** = `SavedMVD`, **FFF2CC** = `MVD`, **D5A6BD** = `DNQ`, **B7B7B7** = `DNF`

### Season 15 — Driver values & earnings
_sheet rows 1–23_

| Rank (ch.): | Rank: | Driver: | Starting value: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Championship end result: | Earnings: | Total value: | AH | AJ | AK |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | John Macak | 22300000 | -100000 | 100000 | 500000 | 300000 | 0 | -200000 `DNQ` | -1000000 `DNF` | 500000 | 300000 | -200000 `DNQ` | 500000 | 300000 | 300000 | 300000 | 500000 | 500000 | 300000 | 300000 | 300000 | 300000 | -200000 | 100000 | 300000 | -200000 `DNQ` | 5000000 | 8800000 | 31100000 | Green = SavedMVD `SavedMVD` |  | Driver backup list: |
| 2 | 4 | Samuel Dan | 20000000 | 200000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 300000 | 200000 | 0 | 0 | -100000 `MVD` | 100000 | -200000 `DNQ` | 100000 | -200000 | -300000 | -300000 | 0 | 0 | -200000 `DNQ` | 200000 | -200000 `DNQ` | -200000 `DNQ` | 0 | 100000 | -100000 | 3000000 | 1800000 | 21800000 | Yellow = MVD `MVD` | 1 | Kimi Antonelli |
| 3 | 5 | Darius Kucej | 11000000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | 100000 | -100000 `MVD` | 0 | -100000 `DNQ` | -100000 | 200000 | 300000 | -100000 `DNQ` | -100000 `DNQ` | 300000 | 300000 | -100000 `DNQ` | -100000 `DNQ` | 100000 | 300000 | 300000 | 200000 | 2000000 | 2900000 | 13900000 | Purple = DNQ `DNQ` | 2 | Rexik |
| 4 | 11 | Kimi Antonelli `DNF` | 6700000 | 100000 | 500000 | -1000000 `DNF` | 300000 | 100000 | -100000 | 0 | 0 | -100000 | 0 | 200000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 300000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -200000 | -100000 `DNQ` | 100000 | -100000 | 500000 | 1000000 | 900000 | 7600000 | Grey = DNF `DNF` | 3 | Spawnpoint |
| 5 | 7 | Matthew Stevens `DNF` | 13700000 | 0 | 0 | -1000000 `DNF` | 100000 | -100000 `MVD` | 0 | 300000 | -100000 `MVD` | -300000 | 0 | 200000 | 200000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 200000 | -100000 `MVD` | -200000 `DNQ` | -200000 `DNQ` | 0 | -200000 `DNQ` | -200000 `DNQ` | -100000 | -100000 | 800000 | -1400000 | 12300000 |  | 4 | Cement |
| 6 | 3 | Jodie Higgins `DNF` | 28100000 | 100000 | -300000 | -1000000 `DNF` | 0 | -300000 | 0 | -200000 `DNQ` | -200000 `DNQ` | 100000 | -200000 `DNQ` | -200000 `DNQ` | 0 | -200000 `DNQ` | -100000 | 100000 | -200000 `DNQ` | -200000 `DNQ` | -100000 | 0 | 200000 | 300000 | -200000 `DNQ` | -200000 `DNQ` | 0 `SavedMVD` | 600000 | -2200000 | 25900000 | End result pay EQ | 5 | Adaqxdd |
| 7 | 1 | Mateo Riccu `DNF` | 38700000 | -100000 | -200000 | 200000 | -200000 `DNQ` | -100000 | -200000 `DNQ` | -200000 `DNQ` | 100000 | 0 | -200000 `DNQ` | -200000 `DNQ` | 0 | -200000 `DNQ` | 100000 | -200000 `DNQ` | 100000 | -200000 `DNQ` | 0 | -100000 | -200000 `DNQ` | -200000 `DNQ` | 300000 | -200000 `MVD` | -300000 | 400000 | -1800000 | 36900000 | In debt | 6 | Matus800 |
| 8 | 8 | Andrew Merimen `DNF` | 13100000 | -300000 | 200000 | -200000 `DNQ` | 0 | -100000 | 0 | -1000000 `DNF` | -200000 `DNQ` | 200000 | 0 | 0 | -200000 `MVD` | -200000 `DNQ` | -200000 `DNQ` | -100000 | -200000 `DNQ` | -100000 | 0 | -200000 `DNQ` | -100000 | 0 | -300000 | 0 | -100000 `MVD` | 300000 | -2800000 | 10300000 |  | 7 | PlayingSouls |
| 9 | 6 | Andrea Ivanicova `DNF` | 16000000 | 300000 | 0 `SavedMVD` | -200000 `DNQ` | -200000 `DNQ` | 0 | -200000 `DNQ` | -200000 `DNQ` | 200000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -300000 | 0 | -200000 | 0 | -300000 | 100000 | -200000 | 0 | -200000 `DNQ` | 100000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 200000 | -2300000 | 13700000 | 1st place | 8 | Lacy Sixth |
| 10 | 16 | Ramon Pooken `DNF` | 1000000 | -100000 `DNQ` | -500000 `DNF` | -100000 `DNQ` | 100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 300000 | 0 | -100000 `DNQ` | 100000 | 100000 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | 100000 | 100000 | 200000 | -500000 | 500000 | 2nd place | 9 | Stevio |
| 11 | 15 | Chris Brownlee `DNF` | 1500000 | 0 | 0 | -500000 `DNF` | 0 | 300000 | 200000 | -500000 `DNF` | 0 | 0 | 0 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 0 | 0 | 0 | 200000 | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -800000 | 700000 | 3rd place | 10 | MythicalHiro |
| 12 | 14 | Lacy Sixth `DNF` | 3000000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | 500000 | 200000 | -100000 `MVD` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 300000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | 100000 | -100000 `DNQ` | -100000 | 0 | -100000 `DNQ` | 0 | -500000 | 2500000 | Grey = DNF `DNF` | 11 | LuminaryBerry |
| 13 | 10 | Mark Gemers `DNF` | 12200000 | -200000 `DNQ` | -200000 `DNQ` | -1000000 `DNF` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 200000 | -400000 `MVD` | 0 | -200000 `DNQ` | 0 | -300000 | -200000 `DNQ` | -100000 | -200000 `DNQ` | -100000 | -200000 `DNQ` | -300000 | 0 | 100000 | -200000 `MVD` | -100000 | 0 | 200000 | 0 | -3800000 | 8400000 | DNF Penalty | 12 | Axar |
| 14 | 9 | Charles Csuz `DNF` | 10400000 | -100000 `DNQ` | 100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 `SavedMVD` | -1000000 `DNF` | -100000 | 100000 | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 | -100000 | 200000 | -100000 `DNQ` | -100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 100000 | 0 | -1800000 | 8600000 | Penalty | 13 | BlackPanthaa |
| 15 | 13 | Anton Yakushev `DNF` | 4300000 | -100000 `DNQ` | 0 | 100000 | -200000 `MVD` | 200000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 300000 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -800000 | 3500000 | Fastest Lap | 14 | Gejmr |
| 16 | 12 | Theo Thomas `DNF` | 9500000 | 0 | -100000 `DNQ` | -1000000 `DNF` | -100000 `DNQ` | 0 `SavedMVD` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 500000 | -100000 `MVD` | -100000 `DNQ` | 100000 | 100000 | -100000 `DNQ` | 0 | -100000 | -100000 | -100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -1900000 | 7600000 |  | 15 | DonJoewonSong |
| 17 | 18 | Joe Leech `DNF` | 1900000 | -100000 `DNQ` | -100000 `DNQ` | 200000 | 0 | -100000 `DNQ` | 0 | -500000 `DNF` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | 100000 | 100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 | 0 | 0 | -1700000 | 200000 |  | 16 | MistyForest |
| 18 | 21 | Elliot Higgins `DNF` | 1500000 | 100000 | -100000 `DNQ` | -500000 `DNF` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -1700000 | -200000 |  |  |  |
| 19 | 17 | Taylor Stevio `DNF` | 2000000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -300000 `DNF` | -100000 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 | 0 | 0 | 0 | 0 | -100000 `DNQ` | 0 | -1600000 | 400000 |  |  |  |
| 20 | 22 | Samuel Kollar `DNF` | 1500000 | 0 | 0 | -500000 `DNF` | -100000 `DNQ` | -100000 `DNQ` | -100000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -2100000 | -600000 |  |  |  |
|  | 19 | - `DNF` | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |  |  |  |
|  | 20 | - `DNF` | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 | 0 |  |  |  |

### Season 15 — Driver points per race
_sheet rows 25–86_

| B | C | Velocity | Vermilion2 | Horizon | Ares | México GP | White Dunes | Mulegé Int. | Aurora Bay | Badlands | Grand Lluvia | Canyon Giant | Mirai RC | Greenstone | Nordbakken | Neo-Airen | Martinhall | Butterfly | Metro | Phoenixville | Guanajuato | Stellar GP | Las Nubes | Lotus Ring | Silverwood | AB | AD | AE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Championship end result: | Fastest lap points: | Penalty points: |
| 1 | John Macak | 5 | 16 | 25 | 25 | 12 | - | DNF `DNF` | 25 | 25 | - | 25 | 25 | 25 | 25 | 25 | 25 | 25 | 25 | 25 | 25 | 3 | 16 | 25 | - | 432 | 5 |  |
| 3 | Darius Kucej | - | - | - | - | - | - | 12 | 12 | 5 | 6 | - | 3 | 16 | 18 | - | - | 18 | 18 | - | - | 10 | 18 | 18 | 16 | 174 | 4 |  |
| 5 | Matthew Stevens | 6 | 10 | DNF `DNF` | 16 | 8 | 6 | 25 | 6 | 1 | 12 | 18 | 18 | - | - | - | 18 | 6 | - | - | 12 | - | - | 5 | 4 | 172 | 1 | 2 |
| 8 | Andrew Merimen | 1 | 18 | - | 8 | 4 | 12 | DNF `DNF` | - | 18 | 10 | 12 | 4 | - | - | 5 | - | 4 | 12 | - | 5 | 6 | 2 | 10 | 6 | 138 | 1 | 2 |
| 2 | Samuel Dan | 18 | - | - | - | 25 | 18 | 10 | 10 | 6 | 16 | - | 16 | 3 | 2 | 2 | 10 | 10 | - | 18 | - | - | 12 | 16 | 5 | 201 | 4 | 8 |
| 9 | Andrea Ivanicova | 25 | 8 | - | - | 6 | - | - | 18 | - | - | - | 2 | 6 | 3 | 12 | 1 | 16 | 3 | 10 | - | 16 | - | - | - | 127 | 1 | 3 |
| 4 | Kimi Antonelli | 12 | 25 | DNF `DNF` | 18 | 10 | 3 | 6 | 8 | 3 | 8 | 16 | - | 8 | - | 18 | - | - | - | - | 1 | - | 10 | 3 | 25 | 174 |  |  |
| 6 | Jodie Higgins | 16 | 2 | DNF `DNF` | 10 | 1 | 10 | - | - | 16 | - | - | 12 | - | 4 | 16 | - | - | 4 | 12 | 18 | 25 | - | - | 1 | 149 | 2 | 1 |
| 13 | Mark Gemers | - | - | DNF `DNF` | - | - | - | 18 | 1 | 8 | - | 8 | 1 | - | 5 | - | 4 | - | 1 | 8 | 16 | 4 | 4 | 6 | 18 | 102 |  | 6 |
| 11 | Chris Brownlee | 2 | 6 | DNF `DNF` | 5 | 18 | 16 | DNF `DNF` | 2 | 2 | 2 | 3 | - | 5 | - | 6 | 3 | 5 | 6 | 16 | - | 12 | - | - | - | 109 |  | 4 |
| 20 | Samuel Kollar | 3 | 4 | DNF `DNF` | - | - | 1 | 8 | - | - | 1 | - | - | 4 | - | 3 | - | 1 | - | 3 | 4 | - | - | - | - | 32 |  | 1 |
| 19 | Taylor Stevio | - | - | - | 4 | - | 5 | - | - | - | 4 | - | 8 | DNF `DNF` | 1 | 4 | 6 | - | - | 1 | 2 | 2 | 3 | 2 | - | 42 |  | 11 |
| 7 | Mateo Riccu | 4 | 3 | 18 | - | 5 | - | - | 16 | 12 | - | - | 10 | - | 16 | - | 16 | - | 8 | 5 | - | - | 25 | 4 | 2 | 146 | 2 |  |
| 14 | Charles Csuz | - | 12 | - | 6 | - | 4 | DNF `DNF` | 3 | 10 | - | 10 | - | - | - | 8 | 2 | 3 | 16 | - | 3 | - | 6 | - | 12 | 96 | 1 | 3 |
| 17 | Joe Leech | - | - | 16 | 3 | - | 8 | DNF `DNF` | - | - | - | 1 | - | - | - | 1 | - | 12 | 10 | - | 6 | - | - | 1 | 3 | 61 |  | 4 |
| 18 | Elliot Higgins | 10 | - | DNF `DNF` | - | 3 | - | - | - | 4 | 5 | 2 | 5 | - | - | - | 12 | - | 5 | - | - | 1 | - | - | 4 | 51 |  | 4 |
| 15 | Anton Yakushev | - | 5 | 12 | 1 | 16 | - | - | 5 | - | 3 | 4 | - | 2 | 6 | - | 5 | - | - | 6 | - | 18 | 8 | - | - | 91 |  | 2 |
| 10 | Ramon Pooken | - | DNF `DNF` | - | 12 | - | 2 | - | - | - | 18 | 5 | - | 10 | 8 | 10 | - | 8 | - | - | 8 | 8 | 5 | 12 | 10 | 117 | 1 | 2 |
| 16 | Theo Thomas | 8 | - | DNF `DNF` | - | 2 | - | - | - | - | 25 | 6 | - | 12 | 10 | - | 8 | 2 | 2 | 4 | - | 5 | - | - | - | 85 | 1 | 3 |
| 12 | Lacy Sixth | - | - | - | 2 | - | 25 | 16 | 4 | - | - | - | 6 | 18 | 12 | - | - | - | - | 2 | 10 | - | 1 | 8 | - | 105 | 1 |  |
| 21 | `DNF` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |  |  |
| 22 | `DNF` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |  |  |
|  |  | Clear | Heavy Rain | Gale | Light Rain | Fog | Clear | Heavy rain | Clear - Dawn | Sandstorm | Clear | Overcast | Clear | Clear | Clear | Light Rain | Heavy Rain | Fog | Overcast | Clear | Overcast | Clear | Clear - Dawn | Clear - Sunset | Gale |  |  |  |
|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | lost media |  |  |  |  |  |  |  |  |  |  |
| Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: |  |  | Quarter-season standings: |  |  |  |  |  | Half-season standings: |  |  |  |  |  | 3Quarter-season standings: |  |  |  |  |  |  | Season finale standings: |  |  |
| 1 | McLaren FXRT | 432 | 174 | 606 |  | 1 | John Macak |  | -- |  |  | 1 | John Macak |  | -- |  |  | 1 | John Macak |  | -- |  |  |  | 1 | John Macak | -- |  |
| 4 | Everest Motorsport | 172 | 138 | 310 |  | 2 | Kimi Antonelli |  | /\ 4 |  |  | 2 | Matthew Stevens |  | /\ 3 |  |  | 2 | Matthew Stevens |  | -- |  |  |  | 2 | Samuel Dan | /\ 1 |  |
| 2 | Lotus Formula X | 201 | 127 | 328 |  | 3 | Samuel Dan |  | \/ 1 |  |  | 3 | Samuel Dan |  | -- |  |  | 3 | Samuel Dan |  | -- |  |  |  | 3 | Darius Kucej | /\ 2 |  |
| 3 | Formula Ferrari | 174 | 149 | 323 |  | 4 | Chris Brownlee |  | /\ 8 |  |  | 4 | Kimi Antonelli |  | \/ 2 |  |  | 4 | Kimi Antonelli |  | -- |  |  |  | 4 | Kimi Antonelli | -- |  |
| 6 | Raven Racing | 102 | 109 | 211 |  | 5 | Matthew Stevens |  | \/ 1 |  |  | 5 | Andrew Merimen |  | /\ 1 |  |  | 5 | Darius Kucej |  | /\ 9 |  |  |  | 5 | Matthew Stevens | \/ 3 |  |
| 10 | Vanwall Racing | 32 | 42 | 74 |  | 6 | Andrew Merimen |  | \/ 3 |  |  | 6 | Mateo Riccu |  | /\ 4 |  |  | 6 | Andrew Merimen |  | \/ 1 |  |  |  | 6 | Jodie Higgins | /\ 3 |  |
| 5 | Aston Martin RedBull Racing | 146 | 96 | 242 |  | 7 | Andrea Ivanicova |  | \/ 2 |  |  | 7 | Jodie Higgins |  | /\ 1 |  |  | 7 | Mateo Riccu |  | \/ 1 |  |  |  | 7 | Mateo Riccu | -- |  |
| 9 | Mercedes-Benz Autosport | 61 | 51 | 112 |  | 8 | Jodie Higgins |  | -- |  |  | 8 | Andrea Ivanicova |  | \/ 1 |  |  | 8 | Andrea Ivanicova |  | -- |  |  |  | 8 | Andrew Merimen | \/ 2 |  |
| 7 | Alpine | 91 | 117 | 208 |  | 9 | Anton Yakushev |  | /\ 4 |  |  | 9 | Chris Brownlee |  | \/ 5 |  |  | 9 | Jodie Higgins |  | \/ 2 |  |  |  | 9 | Andrea Ivanicova | \/ 1 |  |
| 8 | Toyota BMW Motorsport | 85 | 105 | 190 |  | 10 | Mateo Riccu |  | /\ 1 |  |  | 10 | Lacy Sixth |  | /\ 2 |  |  | 10 | Lacy Sixth |  | -- |  |  |  | 10 | Ramon Pooken | /\ 4 |  |
| 11 | - `DNF` | 0 | 0 | 0 |  | 11 | Joe Leech |  | /\ 5 |  |  | 11 | Charles Csuz |  | /\ 2 |  |  | 11 | Chris Brownlee |  | \/ 2 |  |  |  | 11 | Chris Brownlee | -- |  |
|  |  |  |  |  |  | 12 | Lacy Sixth |  | x |  |  | 12 | Anton Yakushev |  | \/ 3 |  |  | 12 | Theo Thomas |  | /\ 1 |  |  |  | 12 | Lacy Sixth | \/ 2 |  |
|  |  |  | Prev. season standings: |  |  | 13 | Charles Csuz |  | \/ 6 |  |  | 13 | Theo Thomas |  | /\ 3 |  |  | 13 | Charles Csuz |  | \/ 2 |  |  |  | 13 | Mark Gemers | /\ 4 |  |
|  |  | 1 | John Macak |  |  | 14 | Ramon Pooken |  | /\ 5 |  |  | 14 | Darius Kucej |  | /\ 5 |  |  | 14 | Ramon Pooken |  | /\ 1 |  |  |  | 14 | Charles Csuz | \/ 1 |  |
|  |  | 2 | Samuel Dan |  |  | 15 | Elliot Higgins |  | -- |  |  | 15 | Ramon Pooken |  | \/ 1 |  |  | 15 | Anton Yakushev |  | \/ 3 |  |  |  | 15 | Anton Yakushev | -- |  |
|  |  | 3 | Andrew Merimen |  |  | 16 | Theo Thomas |  | \/ 2 |  |  | 16 | Mark Gemers |  | /\ 4 |  |  | 16 | Joe Leech |  | /\ 2 |  |  |  | 16 | Theo Thomas | \/ 4 |  |
|  |  | 4 | Matthew Stevens |  |  | 17 | Taylor Stevio |  | -- |  |  | 17 | Elliot Higgins |  | \/ 2 |  |  | 17 | Mark Gemers |  | \/ 1 |  |  |  | 17 | Joe Leech | \/ 1 |  |
|  |  | 5 | Andrea Ivanicova |  |  | 18 | Samuel Kollar |  | x |  |  | 18 | Joe Leech |  | \/ 7 |  |  | 18 | Elliot Higgins |  | \/ 1 |  |  |  | 18 | Elliot Higgins | -- |  |
|  |  | 6 | Kimi Antonelli |  |  | 19 | Darius Kucej |  | \/ 9 |  |  | 19 | Taylor Stevio |  | -- |  |  | 19 | Taylor Stevio |  | -- |  |  |  | 19 | Taylor Stevio | -- |  |
|  |  | 7 | Charles Csuz |  |  | 20 | Mark Gemers |  | \/ 11 |  |  | 20 | Samuel Kollar |  | -- |  |  | 20 | Samuel Kollar |  | -- |  |  |  | 20 | Samuel Kollar | -- |  |
|  |  | 8 | Jodie Higgins |  |  | 21 | - |  |  |  |  | 21 | - |  |  |  |  | 21 | - |  |  |  |  |  | 21 | - |  |  |
|  |  | 9 | Mark Gemers |  |  | 22 | - |  |  |  |  | 22 | - |  |  |  |  | 22 | - |  |  |  |  |  | 22 | - |  |  |
|  |  | 10 | Darius Kucej |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | 11 | Mateo Riccu |  |  |  | Quarter-season standings: |  |  |  |  |  | Half-season standings: |  |  |  |  |  | 3Quarter-season standings: |  |  |  |  |  |  | Season finale standings: |  |  |
|  |  | 12 | Chris Brownlee |  |  | 1 | Formula Ferrari `SavedMVD` |  | /\ 3 |  |  | 1 | McLaren FXRT `SavedMVD` |  | /\ 3 |  |  | 1 | McLaren FXRT `SavedMVD` |  | -- |  |  |  | 1 | McLaren FXRT | -- |  |
|  |  | 13 | Anton Yakushev |  |  | 2 | Lotus Formula X `SavedMVD` |  | /\ 1 |  |  | 2 | Everest Motorsport `SavedMVD` |  | /\ 1 |  |  | 2 | Everest Motorsport `SavedMVD` |  | -- |  |  |  | 2 | Lotus Formula X | /\ 1 |  |
|  |  | 14 | Theo Thomas |  |  | 3 | Everest Motorsport `SavedMVD` |  | \/ 1 |  |  | 3 | Lotus Formula X `SavedMVD` |  | \/ 1 |  |  | 3 | Lotus Formula X `SavedMVD` |  | -- |  |  |  | 3 | Formula Ferrari | /\ 1 |  |
|  |  | 15 | Elliot Higgins |  |  | 4 | McLaren FXRT `SavedMVD` |  | \/ 3 |  |  | 4 | Formula Ferrari `SavedMVD` |  | \/ 3 |  |  | 4 | Formula Ferrari `SavedMVD` |  | -- |  |  |  | 4 | Everest Motorsport `SavedMVD` | \/ 2 |  |
|  |  | 16 | Joe Leech |  |  | 5 | Aston Martin RedBull Racing `SavedMVD` |  | /\ 2 |  |  | 5 | Aston Martin RedBull Racing `SavedMVD` |  | -- |  |  | 5 | Aston Martin RedBull Racing `SavedMVD` |  | -- |  |  |  | 5 | Aston Martin RedBull Racing `SavedMVD` | -- |  |
|  |  | 17 | Taylor Stevio |  |  | 6 | Alpine `SavedMVD` |  | /\ 3 |  |  | 6 | Toyota BMW Motorsport `SavedMVD` |  | /\ 3 |  |  | 6 | Toyota BMW Motorsport `SavedMVD` |  | -- |  |  |  | 6 | Raven Racing `SavedMVD` | /\ 2 |  |
|  |  | 18 | Karim Ali |  |  | 7 | Raven Racing `SavedMVD` |  | \/ 2 |  |  | 7 | Raven Racing `SavedMVD` |  | -- |  |  | 7 | Alpine `SavedMVD` |  | /\ 1 |  |  |  | 7 | Alpine `SavedMVD` | -- |  |
|  |  | 19 | Ramon Pooken |  |  | 8 | Mercedes-Benz Autosport `SavedMVD` |  | -- |  |  | 8 | Alpine `SavedMVD` |  | \/ 2 |  |  | 8 | Raven Racing `SavedMVD` |  | \/ 1 |  |  |  | 8 | Toyota BMW Motorsport `SavedMVD` | \/ 2 |  |
|  |  | 20 | Samuel Derrxe |  |  | 9 | Toyota BMW Motorsport `SavedMVD` |  | x |  |  | 9 | Mercedes-Benz Autosport `SavedMVD` |  | \/ 1 |  |  | 9 | Mercedes-Benz Autosport `SavedMVD` |  | -- |  |  |  | 9 | Mercedes-Benz Autosport `SavedMVD` | -- |  |
|  |  | 21 | - |  |  | 10 | Vanwall Racing `SavedMVD` |  | \/ 4 |  |  | 10 | Vanwall Racing `SavedMVD` |  | -- |  |  | 10 | Vanwall Racing `SavedMVD` |  | -- |  |  |  | 10 | Vanwall Racing `SavedMVD` | -- |  |
|  |  | 22 | - |  |  | 11 | - `SavedMVD` |  |  |  |  | 11 | `SavedMVD` |  |  |  |  | 11 | - `SavedMVD` |  |  |  |  |  | 11 | - `SavedMVD` |  |  |

### Season 15 — Constructor standings
_sheet rows 88–99_

| D | E |
|---|---|
|  | Prev. season standings: |
| 1 | McLaren FXRT |
| 2 | Everest Motorsport |
| 3 | Lotus Formula X |
| 4 | Formula Ferrari |
| 5 | Raven Racing |
| 6 | Vanwall Racing |
| 7 | Aston Martin RedBull Racing |
| 8 | Mercedes-Benz Autosport |
| 9 | Alpine |
| 10 | Toyota |
| 11 | - |


## Season 16

> Source grid: 108 rows x 37 cols - 3 block(s).
>
> Colour legend for this season: **D9EAD3** = `SavedMVD`, **FFF2CC** = `MVD`, **D5A6BD** = `DNQ`, **B7B7B7** = `DNF`

### Season 16 — Driver values & earnings
_sheet rows 1–25_

| Rank (ch.): | Rank: | Driver: | Starting value: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Championship end result: | Earnings: | Total value: | AH | AJ | AK |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 9 | Lacy Sixth | 2500000 | 300000 | 100000 | 200000 | -100000 `DNQ` | -100000 `DNQ` | 500000 | 0 | 0 | 100000 | -100000 `DNQ` | 500000 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 200000 | 100000 | -100000 `DNQ` | 0 | 500000 | 0 | 300000 | 0 | 5000000 | 7100000 | 9600000 | Green = SavedMVD `SavedMVD` |  | Driver backup list: |
| 2 | 2 | John Macak | 31100000 | 100000 | -100000 `MVD` | 500000 | -1000000 `DNF` | -200000 `DNQ` | 0 | 0 | -200000 `DNQ` | -200000 `DNQ` | -200000 | -100000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 500000 | 200000 | 200000 | 100000 | -200000 `DNQ` | 0 | 200000 | -200000 `DNQ` | -200000 `DNQ` | 300000 | 3000000 | 1900000 | 33000000 | Yellow = MVD `MVD` | 1 | Rexik |
| 3 | 6 | Kimi Antonelli | 7600000 | -100000 `DNQ` | 500000 | -100000 `MVD` | -100000 `DNQ` | -100000 `DNQ` | 300000 | -200000 `MVD` | 0 | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `MVD` | 100000 | 800000 | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | 500000 | -100000 `DNQ` | 0 | 2000000 | 3200000 | 10800000 | Purple = DNQ `DNQ` | 2 | Kimi Antonelli |
| 4 | 1 | Mateo Riccu `DNF` | 36900000 | -200000 `DNQ` | -200000 `DNQ` | 0 | -1000000 `DNF` | -100000 | -200000 `DNQ` | 0 | -200000 `DNQ` | -200000 `DNQ` | 200000 | -200000 `DNQ` | -200000 `DNQ` | 200000 | 300000 | -1000000 `DNF` | 500000 | -200000 `DNQ` | -200000 `DNQ` | 300000 | -400000 `MVD` | -200000 `DNQ` | 100000 | -200000 `DNQ` | -200000 | 1000000 | -2300000 | 34600000 | Grey = DNF `DNF` | 3 | Matus800 |
| 5 | 5 | Darius Kucej `DNF` | 13900000 | -200000 `DNQ` | -200000 `DNQ` | 200000 | -200000 `DNQ` | 0 | 100000 | -200000 `DNQ` | -200000 `DNQ` | -100000 | 100000 | -200000 `DNQ` | 0 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 100000 | -200000 `DNQ` | -200000 `DNQ` | -100000 | -200000 `DNQ` | -100000 | 0 | 100000 | 100000 | 800000 | -1200000 | 12700000 |  | 4 | Gejmr |
| 6 | 11 | Theo Thomas `DNF` | 7600000 | 500000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `MVD` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `DNQ` | 0 `SavedMVD` | 500000 | 100000 | 600000 | 1200000 | 8800000 | End result pay EQ | 5 | Cement |
| 7 | 3 | Jodie Higgins `DNF` | 25900000 | -100000 | -200000 `DNQ` | 0 | -200000 `DNQ` | 300000 | -200000 `DNQ` | 0 `SavedMVD` | 0 | 0 | -200000 `DNQ` | 200000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 100000 | 0 | -200000 | 0 | 200000 | 400000 | -1500000 | 24400000 | In debt | 6 | Axar |
| 8 | 14 | Valentino Rossi `DNF` | 3000000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 200000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 500000 | 200000 | 200000 | 100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 300000 | 400000 | 3400000 |  | 7 | PlayingSouls |
| 9 | 19 | Joe Leech `DNF` | 1500000 | 0 | 300000 | 0 | 500000 | -100000 `MVD` | -100000 `DNQ` | 0 | -300000 `DNF` | -100000 `DNQ` | -100000 | -100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 100000 | 300000 | 200000 | -100000 `MVD` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 200000 | 100000 | 1600000 | 1st place | 8 | Lacy Sixth |
| 10 | 8 | Andrew Merimen `DNF` | 10300000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 100000 | 500000 | 300000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | 100000 | -100000 | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | 100000 | 200000 | -100000 | 10200000 | 2nd place | 9 | DonJoewonSong |
| 11 | 10 | Matthew Stevens `DNF` | 12300000 | -1000000 `DNF` | -200000 `DNQ` | -200000 `DNQ` | 0 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 500000 | -200000 | -200000 `DNQ` | -200000 `DNQ` | 0 | -200000 `DNQ` | -200000 | -200000 `DNQ` | 0 | -200000 `DNQ` | -200000 `DNQ` | 0 `SavedMVD` | 300000 | 100000 | 200000 | -200000 `DNQ` | -200000 `DNQ` | 0 | -2900000 | 9400000 | 3rd place | 10 | Oliver Bearman |
| 12 | 4 | Samuel Dan `DNF` | 21800000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 0 | 0 `SavedMVD` | -200000 | -200000 `DNQ` | -200000 `DNQ` | 0 `SavedMVD` | -200000 `DNQ` | -200000 `DNQ` | 500000 | -100000 `MVD` | 0 | -200000 `DNQ` | 0 | -200000 `DNQ` | 0 | 200000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 0 | 0 | -2200000 | 19600000 | Grey = DNF `DNF` | 11 | Valentino Rossi |
| 13 | 13 | Mark Gemers `DNF` | 8400000 | -100000 `DNQ` | -100000 `DNQ` | -100000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | 200000 | 100000 | -100000 `DNQ` | 0 | 100000 | -100000 `DNQ` | 500000 | -100000 `MVD` | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 | -100000 `DNQ` | 0 | -600000 | 7800000 | DSQ | 12 | Adaqxdd |
| 14 | 7 | Andrea Ivanicova `DNF` | 13700000 | -300000 | -300000 | -200000 `DNQ` | 0 | -200000 `DNQ` | -200000 `DNQ` | 200000 | -200000 | 200000 | 0 | -200000 | -300000 | -200000 `DNQ` | -200000 `DNQ` | 0 | -200000 `DNQ` | 0 | -100000 | 0 | -200000 `DNQ` | 0 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 0 | -3000000 | 10700000 | Penalty | 13 | BlackPantha |
| 15 | 15 | Liam Lawson `DNF` | 3000000 | 100000 | 0 | -100000 `DNQ` | 0 | 300000 | -100000 `DNQ` | -100000 `DNQ` | 200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `DNQ` | 100000 | 200000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -200000 | 2800000 | Fastest Lap | 14 | LuminaryBerry |
| 16 | 17 | Oliver Bearman `DNF` | 3000000 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 500000 | -100000 `DNQ` | 0 | 0 | 0 `SavedMVD` | -100000 `DNQ` | -500000 `DNF` | -100000 `DNQ` | 100000 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 100000 | -100000 | -100000 `DNQ` | 0 | -900000 | 2100000 |  | 15 | MistyForest |
| 17 | 12 | Charles Csuz `DNF` | 8600000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 | 100000 | 100000 | 0 | 200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 500000 | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -700000 | 7900000 |  | 16 | Merimen |
| 18 | 23 | Ramon Pooken `DNF` | 1500000 | 0 | -100000 `DNQ` | 0 | 300000 | -100000 `MVD` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 | -600000 | -1400000 | 100000 |  |  |  |
| 19 | 16 | Anton Yakushev `DNF` | 3500000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 100000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -1300000 | 2200000 |  |  |  |
| 20 | 22 | Chris Brownlee `DNF` | 1500000 | -100000 `DNQ` | 200000 | 0 | 200000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 `SavedMVD` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -1200000 | 300000 |  |  |  |
| 21 | 18 | Logan Sargeant `DNF` | 3000000 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 | 0 | 0 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 100000 | -100000 `DNQ` | 0 | -1300000 | 1700000 |  |  |  |
| 22 | 20 | Sukar Jaka `DNF` | 3000000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 | -100000 `DNQ` | 0 | -100000 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | 0 | -100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -1600000 | 1400000 |  |  |  |
| 23 | 21 | Hoki Hoshi `DNF` | 3000000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -300000 `DNF` | 0 | -100000 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | -2000000 | 1000000 |  |  |  |
| 24 | 24 | Taylor Stevio `DNF` | 1500000 | -100000 `DNQ` | -100000 | -100000 | 0 | -100000 | -100000 | -100000 `DNQ` | -300000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | -100000 | -300000 `DNF` | -100000 `DNQ` | 0 | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -2500000 | -1000000 |  |  |  |

### Season 16 — Driver points per race
_sheet rows 27–94_

| B | C | Vermilion2 | White Dunes | Butterfly | Mulegé Int. | Badlands | Mirai RC | Nordbakken | Canyon Giant | Ares | Grand Lluvia | México GP | Neo-Airen | Martinhall | Phoenixville | Horizon | Velocity | FA Speedway2 | Greenstone | Aurora Bay | The Line | Guanajuato | Stellar GP | Lotus Ring | Silverwood | AB | AD | AE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Championship end result: | Fastest lap points: | Penalty points: |
| 2 | John Macak | 15 | 6 | 25 | DNF `DNF` | - | 10 | 12 | - | - | 3 | 4 | - | - | - | 25 | 18 | 18 | 15 | - | 10 | 18 | - | - | 25 | 206 | 2 |  |
| 5 | Darius Kucej | - | - | 18 | - | 12 | 15 | - | - | 5 | 15 | - | 12 | - | - | - | 15 | - | - | 5 | - | 4 | 12 | 15 | 15 | 145 | 2 | 1 |
| 13 | Mark Gemers | - | - | 2 | 10 | - | - | 15 | 12 | - | 6 | 12 | - | 25 | 8 | - | - | 2 | - | 4 | - | 10 | - | 3 | - | 109 |  |  |
| 23 | Hoki Hoshi | - | - | - | - | - | - | - | - | - | - | 2 | - | - | - | DNF `DNF` | 3 | 1 | 2 | 8 | - | - | - | 8 | 4 | 28 |  | 6 |
| 3 | Kimi Antonelli | - | 25 | 5 | - | - | 18 | 2 | 5 | - | 12 | - | - | - | 18 | 5 | 12 | 25 | - | - | 12 | - | 25 | - | 5 | 170 | 1 |  |
| 7 | Jodie Higgins | 4 | - | 10 | - | 25 | - | 4 | 6 | 12 | - | 18 | - | - | - | - | - | - | - | - | 15 | 12 | 3 | 12 | 18 | 141 | 2 |  |
| 11 | Matthew Stevens | DNF `DNF` | - | - | 6 | - | - | - | 25 | 3 | - | - | 6 | - | 3 | - | 10 | - | - | 1 | 25 | 15 | 18 | - | - | 114 | 2 |  |
| 10 | Andrew Merimen | - | - | - | 5 | - | 12 | 25 | 18 | - | 8 | - | - | 12 | - | 10 | 2 | 3 | - | - | 3 | - | - | 5 | 12 | 115 |  | 1 |
| 4 | Mateo Riccu | - | - | 12 | DNF `DNF` | 4 | - | 10 | - | - | 18 | - | - | 18 | 25 | DNF `DNF` | 25 | - | - | 25 | 1 | - | 15 | - | 3 | 157 | 1 |  |
| 15 | Liam Lawson | 10 | 5 | - | 4 | 18 | - | - | 15 | - | - | - | 18 | - | 10 | 15 | - | 6 | - | 3 | - | - | - | - | - | 105 | 1 |  |
| 17 | Charles Csuz | 5 | - | - | - | - | 8 | - | - | 8 | 4 | 10 | 10 | 8 | 15 | - | - | - | 25 | - | - | 2 | - | - | - | 95 |  | 1 |
| 12 | Samuel Dan | - | - | - | 8 | 5 | 3 | - | - | 4 | - | - | 25 | 6 | 12 | - | 8 | - | 12 | 18 | - | - | - | - | 8 | 114 | 5 | 2 |
| 19 | Anton Yakushev | 12 | - | - | - | 8 | - | - | - | - | 5 | 6 | - | 5 | 2 | - | - | - | 6 | 10 | - | 5 | - | 4 | - | 64 | 1 | 5 |
| 18 | Ramon Pooken | 6 | - | 6 | 18 | 3 | 6 | - | 4 | - | - | - | 8 | 15 | - | - | - | - | 8 | 12 | - | - | 2 | - | 1 | 89 |  | 1 |
| 9 | Joe Leech | 3 | 18 | 4 | 25 | 2 | - | 3 | DNF `DNF` | - | 1 | 1 | - | - | 4 | - | 5 | 12 | 18 | 15 | 2 | - | 6 | - | - | 119 |  | 3 |
| 21 | Logan Sargeant | - | 3 | 3 | - | - | 2 | - | - | 1 | 2 | 5 | - | 3 | 5 | - | - | - | - | - | - | 3 | 5 | 10 | - | 43 | 1 | 2 |
| 24 | Taylor Stevio | - | 1 | 1 | 3 | 1 | 1 | - | DSQ | - | - | - | - | 1 | 1 | DNF `DNF` | - | 5 | 1 | - | - | - | - | 2 | - | 17 |  | 15 |
| 22 | Sukar Jaka | - | - | - | - | 6 | - | 1 | - | 2 | 1 | - | 2 | 4 | - | 8 | 1 | - | - | 2 | 6 | 6 | - | - | - | 39 |  | 13 |
| 6 | Theo Thomas | 25 | 10 | - | - | 10 | - | - | - | 15 | - | - | 3 | - | - | 18 | 6 | - | - | - | 18 | - | 1 | 25 | 10 | 142 | 1 |  |
| 1 | Lacy Sixth | 18 | 12 | 15 | - | - | 25 | 5 | 8 | 10 | - | 25 | 4 | - | 6 | - | - | 15 | 10 | - | 8 | 25 | 4 | 18 | 6 | 215 | 1 |  |
| 16 | Oliver Bearman | 8 | 4 | - | - | - | 5 | 6 | - | 25 | - | 8 | 6 | 2 | - | DNF `DNF` | - | 10 | 5 | - | 5 | - | 10 | 1 | - | 97 | 2 |  |
| 20 | Chris Brownlee | - | 15 | 8 | 15 | - | 4 | - | 10 | - | - | - | - | - | - | - | - | - | - | - | - | 1 | - | - | 2 | 57 | 2 |  |
| 8 | Valentino Rossi | - | 8 | - | - | 15 | - | 8 | - | 6 | 25 | 15 | 15 | 10 | - | 6 | - | 4 | 3 | - | 4 | - | - | 6 | - | 125 |  |  |
| 14 | Andrea Ivanicova | 2 | 2 | - | 12 | - | - | 18 | 3 | 18 | 10 | 3 | 1 | - | - | 12 | - | 8 | 4 | 6 | - | 8 | - | - | - | 107 |  |  |
|  |  | Overcast | Gale | Heavy Rain | Overcast | Clear | Clear | Clear | Clear | Gale | Overcast | Clear | Clear | Clear | Clear | Overcast | Clear | Overcast | Light Rain | Clear - Dawn | Clear | Overcast | Clear | Gale | Clear |  |  |  |
|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | lost media |  |  |  |  |  |  |  |  |  |  |  |
| Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: |  |  | Quarter-season standings: |  | Points: |  |  |  | Half-season standings: |  | Points: |  |  |  | 3Quarter-season standings: |  | Points: |  |  |  |  | Season finale standings: | Points: |  |
| 2 | McLaren FXRT | 206 | 145 | 351 |  | 1 | Lacy Sixth |  | 70 `DNF` |  |  | 1 | Lacy Sixth |  | 122 `DNF` | 52 |  | 1 | John Macak |  | 153 `DNF` | 77 |  |  | 1 | Lacy Sixth | 215 `DNF` | 62 |
| 11 | Lotus Formula X | 109 | 28 | 137 |  | 2 | John Macak |  | 57 `DNF` |  |  | 2 | Valentino Rossi |  | 92 `DNF` | 69 |  | 2 | Lacy Sixth |  | 153 `DNF` | 31 |  |  | 2 | John Macak | 206 `DNF` | 53 |
| 3 | Formula Ferrari | 170 | 141 | 311 |  | 3 | Joe Leech |  | 52 `DNF` |  |  | 3 | Jodie Higgins |  | 80 `DNF` | 41 |  | 3 | Kimi Antonelli |  | 128 `DNF` | 61 |  |  | 3 | Kimi Antonelli | 170 `DNF` | 42 |
| 6 | Everest Motorsport | 114 | 115 | 229 |  | 4 | Kimi Antonelli |  | 48 `DNF` |  |  | 4 | Darius Kucej |  | 79 `DNF` | 33 |  | 4 | Valentino Rossi |  | 115 `DNF` | 23 |  |  | 4 | Mateo Riccu | 157 `DNF` | 44 |
| 4 | Aston Martin RedBull Racing | 157 | 105 | 262 |  | 5 | Darius Kucej |  | 46 `DNF` |  |  | 5 | John Macak |  | 76 `DNF` | 19 |  | 5 | Mateo Riccu |  | 113 `DNF` | 69 |  |  | 5 | Darius Kucej | 145 `DNF` | 51 |
| 7 | Raven Racing | 95 | 114 | 209 |  | 6 | Theo Thomas |  | 45 `DNF` |  |  | 6 | Liam Lawson |  | 71 `DNF` | 33 |  | 6 | Liam Lawson |  | 102 `DNF` | 31 |  |  | 6 | Theo Thomas | 142 `DNF` | 55 |
| 10 | Alpine | 64 | 89 | 153 |  | 7 | Chris Brownlee |  | 42 `DNF` |  |  | 7 | Andrea Ivanicova |  | 69 `DNF` | 53 |  | 7 | Joe Leech |  | 96 `DNF` | 39 |  |  | 7 | Jodie Higgins | 141 `DNF` | 61 |
| 8 | Mercedes-Benz Autosport | 119 | 43 | 162 |  | 8 | Jodie Higgins |  | 39 `DNF` |  |  | 8 | Andrew Merimen |  | 68 `DNF` | 51 |  | 8 | Andrew Merimen |  | 95 `DNF` | 27 |  |  | 8 | Valentino Rossi | 125 `DNF` | 10 |
| 12 | Vanwall Racing | 17 | 39 | 56 |  | 9 | Ramon Pooken |  | 39 `DNF` |  |  | 9 | Kimi Antonelli |  | 67 `DNF` | 19 |  | 9 | Darius Kucej |  | 94 `DNF` | 15 |  |  | 9 | Joe Leech | 119 `DNF` | 23 |
| 1 | Jaguar | 142 | 215 | 357 |  | 10 | Liam Lawson |  | 38 `DNF` |  |  | 10 | Theo Thomas |  | 63 `DNF` | 18 |  | 10 | Charles Csuz |  | 93 `DNF` | 48 |  |  | 10 | Andrew Merimen | 115 `DNF` | 20 |
| 9 | Mugen Lexus 無限 | 97 | 57 | 154 |  | 11 | Valentino Rossi |  | 23 `DNF` |  |  | 11 | Oliver Bearman |  | 63 `DNF` | 45 |  | 11 | Andrea Ivanicova |  | 93 `DNF` | 24 |  |  | 11 | Matthew Stevens | 114 `DNF` | 60 |
| 5 | Yamaha Racing | 125 | 107 | 232 |  | 12 | Anton Yakushev |  | 20 `DNF` |  |  | 12 | Mark Gemers |  | 57 `DNF` | 45 |  | 12 | Mark Gemers |  | 92 `DNF` | 35 |  |  | 12 | Samuel Dan | 114 `DNF` | 26 |
|  |  |  |  |  |  | 13 | Oliver Bearman |  | 18 `DNF` |  |  | 13 | Joe Leech |  | 57 `DNF` | 5 |  | 13 | Samuel Dan |  | 88 `DNF` | 40 |  |  | 13 | Mark Gemers | 109 `DNF` | 17 |
|  |  |  |  |  |  | 14 | Andrew Merimen |  | 17 `DNF` |  |  | 14 | Chris Brownlee |  | 52 `DNF` | 10 |  | 14 | Theo Thomas |  | 87 `DNF` | 24 |  |  | 14 | Andrea Ivanicova | 107 `DNF` | 14 |
|  |  |  | Prev. season standings: |  |  | 15 | Samuel Dan |  | 17 `DNF` |  |  | 15 | Ramon Pooken |  | 51 `DNF` | 12 |  | 15 | Oliver Bearman |  | 81 `DNF` | 18 |  |  | 15 | Liam Lawson | 105 `DNF` | 3 |
|  |  | 1 | John Macak |  |  | 16 | Mateo Riccu |  | 16 `DNF` |  |  | 16 | Samuel Dan |  | 48 `DNF` | 31 |  | 16 | Jodie Higgins |  | 80 `DNF` | 0 |  |  | 16 | Oliver Bearman | 97 `DNF` | 16 |
|  |  | 2 | Samuel Dan |  |  | 17 | Andrea Ivanicova |  | 16 `DNF` |  |  | 17 | Charles Csuz |  | 45 `DNF` | 32 |  | 17 | Ramon Pooken |  | 74 `DNF` | 23 |  |  | 17 | Charles Csuz | 95 `DNF` | 2 |
|  |  | 3 | Darius Kucej |  |  | 18 | Charles Csuz |  | 13 `DNF` |  |  | 18 | Mateo Riccu |  | 44 `DNF` | 28 |  | 18 | Matthew Stevens |  | 54 `DNF` | 13 |  |  | 18 | Ramon Pooken | 89 `DNF` | 15 |
|  |  | 4 | Kimi Antonelli |  |  | 19 | Mark Gemers |  | 12 `DNF` |  |  | 19 | Matthew Stevens |  | 41 `DNF` | 35 |  | 19 | Chris Brownlee |  | 52 `DNF` | 0 |  |  | 19 | Anton Yakushev | 64 `DNF` | 19 |
|  |  | 5 | Matthew Stevens |  |  | 20 | Logan Sargeant |  | 9 `DNF` |  |  | 20 | Anton Yakushev |  | 32 `DNF` | 12 |  | 20 | Anton Yakushev |  | 45 `DNF` | 13 |  |  | 20 | Chris Brownlee | 57 `DNF` | 5 |
|  |  | 6 | Jodie Higgins |  |  | 21 | Taylor Stevio |  | 7 `DNF` |  |  | 21 | Logan Sargeant |  | 17 `DNF` | 8 |  | 21 | Logan Sargeant |  | 25 `DNF` | 8 |  |  | 21 | Logan Sargeant | 43 `DNF` | 18 |
|  |  | 7 | Mateo Riccu |  |  | 22 | Matthew Stevens |  | 6 `DNF` |  |  | 22 | Sukar Jaka |  | 12 `DNF` | 6 |  | 22 | Sukar Jaka |  | 25 `DNF` | 13 |  |  | 22 | Sukar Jaka | 39 `DNF` | 14 |
|  |  | 8 | Andrew Merimen |  |  | 23 | Sukar Jaka |  | 6 `DNF` |  |  | 23 | Taylor Stevio |  | 7 `DNF` | 0 |  | 23 | Taylor Stevio |  | 15 `DNF` | 8 |  |  | 23 | Hoki Hoshi | 28 `DNF` | 20 |
|  |  | 9 | Andrea Ivanicova |  |  | 24 | Hoki Hoshi |  | 0 `DNF` |  |  | 24 | Hoki Hoshi |  | 2 `DNF` | 2 |  | 24 | Hoki Hoshi |  | 8 `DNF` | 6 |  |  | 24 | Taylor Stevio | 17 `DNF` | 2 |
|  |  | 10 | Ramon Pooken |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | 11 | Chris Brownlee |  |  |  | Quarter-season standings: |  | Points: |  |  |  | Half-season standings: |  | Points: |  |  |  | 3Quarter-season standings: |  | Points: |  |  |  |  | Season finale standings: | Points: |  |
|  |  | 12 | Lacy Sixth |  |  | 1 | Jaguar `SavedMVD` |  | 115 `DNF` |  |  | 1 | Jaguar `SavedMVD` |  | 185 `DNF` | 70 |  | 1 | McLaren FXRT `SavedMVD` |  | 247 `DNF` | 92 |  |  | 1 | Jaguar | 357 `DNF` | 117 |
|  |  | 13 | Mark Gemers |  |  | 2 | McLaren FXRT `SavedMVD` |  | 103 `DNF` |  |  | 2 | Yamaha Racing `SavedMVD` |  | 161 `DNF` | 122 |  | 2 | Jaguar `SavedMVD` |  | 240 `DNF` | 55 |  |  | 2 | McLaren FXRT | 351 `DNF` | 104 |
|  |  | 14 | Charles Csuz |  |  | 3 | Formula Ferrari `SavedMVD` |  | 87 `DNF` |  |  | 3 | McLaren FXRT `SavedMVD` |  | 155 `DNF` | 52 |  | 3 | Aston Martin RedBull Racing `SavedMVD` |  | 215 `DNF` | 100 |  |  | 3 | Formula Ferrari | 311 `DNF` | 103 |
|  |  | 15 | Anton Yakushev |  |  | 4 | Mercedes-Benz Autosport `SavedMVD` |  | 61 `DNF` |  |  | 4 | Formula Ferrari `SavedMVD` |  | 147 `DNF` | 60 |  | 4 | Formula Ferrari `SavedMVD` |  | 208 `DNF` | 61 |  |  | 4 | Aston Martin RedBull Racing `SavedMVD` | 262 `DNF` | 47 |
|  |  | 16 | Theo Thomas |  |  | 5 | Mugen Lexus 無限 `SavedMVD` |  | 60 `DNF` |  |  | 5 | Aston Martin RedBull Racing `SavedMVD` |  | 115 `DNF` | 61 |  | 5 | Yamaha Racing `SavedMVD` |  | 208 `DNF` | 47 |  |  | 5 | Yamaha Racing `SavedMVD` | 232 `DNF` | 24 |
|  |  | 17 | Joe Leech |  |  | 6 | Alpine `SavedMVD` |  | 59 `DNF` |  |  | 6 | Mugen Lexus 無限 `SavedMVD` |  | 115 `DNF` | 55 |  | 6 | Raven Racing `SavedMVD` |  | 181 `DNF` | 88 |  |  | 6 | Everest Motorsport `SavedMVD` | 229 `DNF` | 80 |
|  |  | 18 | Elliot Higgins |  |  | 7 | Aston Martin RedBull Racing `SavedMVD` |  | 54 `DNF` |  |  | 7 | Everest Motorsport `SavedMVD` |  | 109 `DNF` | 86 |  | 7 | Everest Motorsport `SavedMVD` |  | 149 `DNF` | 40 |  |  | 7 | Raven Racing `SavedMVD` | 209 `DNF` | 28 |
|  |  | 19 | Taylor Stevio |  |  | 8 | Yamaha Racing `SavedMVD` |  | 39 `DNF` |  |  | 8 | Raven Racing `SavedMVD` |  | 93 `DNF` | 63 |  | 8 | Mugen Lexus 無限 `SavedMVD` |  | 133 `DNF` | 18 |  |  | 8 | Mercedes-Benz Autosport `SavedMVD` | 162 `DNF` | 41 |
|  |  | 20 | Samuel Kollar |  |  | 9 | Raven Racing `SavedMVD` |  | 30 `DNF` |  |  | 9 | Alpine `SavedMVD` |  | 83 `DNF` | 24 |  | 9 | Mercedes-Benz Autosport `SavedMVD` |  | 121 `DNF` | 47 |  |  | 9 | Mugen Lexus 無限 `SavedMVD` | 154 `DNF` | 21 |
|  |  | 21 | - |  |  | 10 | Everest Motorsport `SavedMVD` |  | 23 `DNF` |  |  | 10 | Mercedes-Benz Autosport `SavedMVD` |  | 74 `DNF` | 13 |  | 10 | Alpine `SavedMVD` |  | 119 `DNF` | 36 |  |  | 10 | Alpine `SavedMVD` | 153 `DNF` | 34 |
|  |  | 22 | - |  |  | 11 | Vanwall Racing `SavedMVD` |  | 13 `DNF` |  |  | 11 | Lotus Formula X `SavedMVD` |  | 59 `DNF` | 47 |  | 11 | Lotus Formula X `SavedMVD` |  | 100 `DNF` | 41 |  |  | 11 | Lotus Formula X `SavedMVD` | 137 `DNF` | 37 |
|  |  | 23 | - |  |  | 12 | Lotus Formula X `SavedMVD` |  | 12 `DNF` |  |  | 12 | Vanwall Racing `SavedMVD` |  | 19 `DNF` | 6 |  | 12 | Vanwall Racing `SavedMVD` |  | 40 `DNF` | 21 |  |  | 12 | Vanwall Racing | 56 `DNF` | 16 |
|  |  | 24 | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

### Season 16 — Constructor standings
_sheet rows 96–108_

| D | E |
|---|---|
|  | Prev. season standings: |
| 1 | McLaren FXRT |
| 2 | Lotus Formula X |
| 3 | Formula Ferrari |
| 4 | Everest Motorsport |
| 5 | Aston Martin RedBull Racing |
| 6 | Raven Racing |
| 7 | Alpine |
| 8 | Toyota BMW Motorsport |
| 9 | Mercedes-Benz Autosport |
| 10 | Vanwall Racing |
| 11 | - |
| 12 | - |


## Season 17

> Source grid: 101 rows x 41 cols - 3 block(s).
>
> Colour legend for this season: **D9EAD3** = `SavedMVD`, **FFF2CC** = `MVD`, **D5A6BD** = `DNQ`, **B7B7B7** = `DNF`

### Season 17 — Driver values & earnings
_sheet rows 1–23_

| Rank (ch.): | Rank: | Driver: | Starting value: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Championship end result: | Earnings: | Total value: | AL | AN | AO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | Darius Kucej | 12700000 | 300000 | 200000 | -200000 `DNQ` | 100000 | -100000 `MVD` | 300000 | 300000 | -200000 | 0 `SavedMVD` | 300000 | 100000 | 200000 | 0 | -200000 `DNQ` | 0 | -100000 | 200000 | 0 | 0 | 300000 | -100000 `MVD` | 100000 | -200000 `DNQ` | 100000 | 5000000 | 6400000 | 19100000 | Green = SavedMVD `SavedMVD` |  | Driver backup list: |
| 2 | 4 | Matthew Stevens | 9400000 | 200000 | -100000 `DNQ` | 0 `SavedMVD` | 500000 | 100000 | -100000 | 300000 | 800000 | 300000 | 300000 | 300000 | 800000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | 500000 | -100000 `DNQ` | 500000 | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `DNQ` | -100000 `DNQ` | 500000 | 3000000 | 7600000 | 17000000 | Yellow = MVD `MVD` | 1 | BlackPanthaa |
| 3 | 6 | Andrew Merimen | 10200000 | -100000 | 100000 | -100000 `DNQ` | -100000 | -100000 | -200000 | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | 100000 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 300000 | 100000 | -200000 `MVD` | 500000 | -100000 | 500000 | -100000 `MVD` | 200000 | 300000 | 2000000 | 2700000 | 12900000 | Purple = DNQ `DNQ` | 2 | LuminaryBerry |
| 4 | 13 | Anthon Kubica `DNF` | 3000000 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 100000 | 200000 | 0 | 0 | 500000 | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 `DNQ` | 200000 | -100000 `DNQ` | 500000 | 0 | -100000 | 1000000 | 1800000 | 4800000 | Grey = DNF `DNF` | 3 | Liam Lawson |
| 5 | 14 | Pascal Wehrlein `DNF` | 3000000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 300000 | -100000 `DNQ` | -100000 `DNQ` | 0 | 500000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 300000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | 500000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 200000 | -100000 `DNQ` | 100000 | 100000 | 800000 | 1600000 | 4600000 |  | 4 | Valentino Rossi |
| 6 | 15 | Bruno Senna `DNF` | 3000000 | -100000 `DNQ` | 500000 | 300000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | 200000 | 200000 | -100000 `MVD` | 0 | 500000 | -100000 `DNQ` | -300000 `DNF` | 200000 | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 0 | 0 | 600000 | 1300000 | 4300000 | End result pay EQ | 5 | Rexik |
| 7 | 7 | Kimi Antonelli `DNF` | 10800000 | -100000 `DNQ` | 0 `SavedMVD` | -100000 | 100000 | 500000 | -100000 `DNQ` | -100000 `DNQ` | 200000 | -100000 `DNQ` | 0 | 0 | 100000 | -100000 `DNQ` | 300000 | 100000 | -100000 `DNQ` | 100000 | 0 `SavedMVD` | 200000 | 100000 | -100000 `DNQ` | -100000 `DNQ` | -200000 | -100000 `DNQ` | 400000 | 900000 | 11700000 | In debt | 6 | Kimi Antonelli |
| 8 | 8 | Lacy Sixth `DNF` | 9600000 | 0 | -100000 | 500000 | 0 `SavedMVD` | -100000 `DNQ` | -100000 `DNQ` | -200000 | -100000 | 100000 | -100000 `DNQ` | 500000 | -100000 `DNQ` | -200000 | -100000 | -100000 `DNQ` | -100000 | -100000 `DNQ` | 200000 | -300000 `MVD` | 100000 | 100000 | 0 | -100000 `DNQ` | -100000 `DNQ` | 300000 | -100000 | 9500000 |  | 7 | Lacy Sixth |
| 9 | 16 | Liam Lawson `DNF` | 2800000 | -300000 `DNF` | 0 | 100000 | 300000 | 0 | 0 | 0 | -100000 `DNQ` | 100000 | 0 | 0 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | 100000 | 100000 | 0 | 200000 | 200000 | 3000000 | 1st place | 8 | DonJoewonSong |
| 10 | 1 | John Macak `DNF` | 33000000 | 0 `SavedMVD` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -100000 | -200000 `DNQ` | 200000 | -200000 `DNQ` | -200000 | 0 | -300000 | -200000 `DNQ` | 100000 | -200000 `DNQ` | -200000 `DNQ` | 100000 | -400000 `MVD` | 0 | 200000 | 0 | -200000 | -200000 | 0 | 200000 | -2400000 | 30600000 | 2nd place | 9 | Oliver Bearman |
| 11 | 18 | Oliver Bearman `DNF` | 2100000 | 100000 | -100000 `DNQ` | 200000 | -100000 | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 300000 | -300000 `DNF` | 0 | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | 100000 | 500000 | 0 | 0 | -100000 | 2000000 | 3rd place | 10 | Matus800 |
| 12 | 9 | Theo Thomas `DNF` | 8800000 | -100000 | 200000 | -300000 `MVD` | 0 | -100000 | 200000 | -100000 | -100000 `DNQ` | -200000 | 100000 | 0 | -100000 | 200000 | 500000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -600000 | 8200000 | Grey = DNF `DNF` | 11 | Cement |
| 13 | 17 | Valentino Rossi `DNF` | 3400000 | 300000 | 100000 | -100000 `DNQ` | 0 | 0 | 100000 | 200000 | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -600000 | 2800000 | DSQ Penalty | 12 | PlayingSouls |
| 14 | 5 | Samuel Dan `DNF` | 19600000 | -200000 `DNQ` | -200000 `DNQ` | -100000 | -200000 `DNQ` | -200000 `DNQ` | 0 | 0 | -200000 `DNQ` | -200000 `DNQ` | 0 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 0 | -200000 `DNQ` | 0 | -200000 `DNQ` | 0 | -200000 `MVD` | -200000 `DNQ` | -200000 `DNQ` | 200000 | -200000 `DNQ` | -200000 `DNQ` | 0 | -3100000 | 16500000 | Penalty | 13 | MistyForest |
| 15 | 11 | Charles Csuz `DNF` | 7900000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | 0 | 0 | -100000 `DNQ` | -100000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -1000000 `DNF` | -100000 | -100000 `DNQ` | 100000 | 300000 | -100000 `DNQ` | -100000 `DNQ` | 0 | 300000 | -100000 `DNQ` | 0 | -1900000 | 6000000 | Fastest Lap | 14 | Axar |
| 16 | 2 | Jodie Higgins `DNF` | 24400000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 0 | 200000 | -100000 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | -200000 | -200000 `DNQ` | -200000 `DNQ` | 100000 | -100000 `MVD` | -100000 | -200000 `DNQ` | -200000 `DNQ` | 0 | -200000 `DNQ` | -200000 `DNQ` | -200000 `DNQ` | 0 | -200000 | -3400000 | 21000000 |  | 15 | Gejmr |
| 17 | 19 | Elliot Higgins `DNF` | 2000000 | -100000 `DNQ` | 0 | -100000 `DNQ` | 100000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 | 0 | 0 | 0 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -1400000 | 600000 |  | 16 | Merimen |
| 18 | 20 | Chris Brownlee `DNF` | 2000000 | 100000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 100000 | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -300000 `DNF` | -300000 `DNF` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -1600000 | 400000 |  |  |  |
| 19 | 10 | Andrea Ivanicova `DNF` | 10700000 | 0 | -100000 `DNQ` | 0 | -100000 `DNQ` | 200000 | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -200000 | -100000 `DNQ` | -100000 | 0 | -1000000 `DNF` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -2600000 | 8100000 |  |  |  |
| 20 | 22 | Joe Leech `DNF` | 1600000 | -100000 `DNQ` | -100000 `DNQ` | 100000 | 0 | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -300000 `DNF` | -100000 `DNQ` | 0 | -100000 `DNQ` | 0 | -300000 `DNF` | -100000 `DNQ` | 0 | 0 | 0 | -1000000 | -2900000 | -1300000 |  |  |  |
| 21 | 12 | Mark Gemers `DNF` | 7800000 | 0 | -100000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -200000 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 `SavedMVD` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -1900000 | 5900000 |  |  |  |
| 22 | 21 | Anton Yakushev `DNF` | 2200000 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | 0 | 0 | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -100000 `DNQ` | -300000 `DNF` | -100000 | 0 | -100000 `DNQ` | 0 | -2200000 | 0 |  |  |  |

### Season 17 — Driver points per race
_sheet rows 25–86_

| B | C | Vermilion3 | White Dunes | Butterfly | Mulegé Int. | Badlands | I | Mirai RC | Nordbakken | Canyon Giant | Ares | Grand Lluvia | México GP | P | Neo-Airen City | Martinhall | Phoenixville | Horizon | Velocity | FA Speedway | W | Greenstone | Aurora Bay | The Line | Guanajuato | Stellar GP | Silverwood | Lotus Ring | AE | AF | AH | AI |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: |  | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: |  | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: |  | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: |  | Championship end result: | Fastest lap points: | Penalty points: |
| 8 | Lacy Sixth | 6 | 2 | 25 | 8 | - |  | - | 1 | 4 | 12 | - | 25 |  | - | 1 | 2 | - | 2 | - |  | 15 | 1 | 10 | 12 | 8 | - | - |  | 136 | 2 |  |
| 12 | Theo Thomas | 2 | 15 | 1 | 5 | 2 |  | 15 | 3 | - | 1 | 12 | - |  | 4 | 15 | 25 | - | 6 | - |  | - | - | - | 5 | - | - | - |  | 111 |  | 1 |
| 1 | Darius Kucej | 25 | 18 | - | 15 | 6 |  | 25 | 25 | 3 | 4 | 25 | 15 |  | 18 | 10 | - | 12 | 5 | 18 |  | 10 | 10 | 25 | 8 | 15 | - | 15 |  | 310 | 3 |  |
| 6 | Bruno Senna | - | 25 | 18 | - | - |  | - | - | 12 | 15 | 15 | 2 |  | 5 | 25 | - | DNF `DNF` | 15 | 5 |  | - | - | 3 | - | 4 | 2 | 3 |  | 149 |  | 1 |
| 7 | Kimi Antonelli | - | 1 | 3 | 10 | 25 |  | - | - | 15 | - | 6 | 5 |  | 10 | - | 18 | 10 | - | 10 |  | 3 | 15 | 12 | - | - | 1 | - |  | 146 | 2 | 1 |
| 10 | John Macak | 3 | - | - | - | - |  | 5 | - | 18 | - | 3 | 8 |  | 1 | - | 15 | - | - | 15 |  | 1 | 8 | 18 | 10 | 3 | 3 | 6 |  | 119 | 2 | 1 |
| 9 | Liam Lawson | DSQ | 6 | 12 | 18 | 4 |  | 6 | 4 | - | 10 | 4 | 3 |  | 2 | - | 5 | - | 12 | - |  | - | 2 | 5 | 4 | 12 | 12 | 4 |  | 125 |  | 4 |
| 5 | Pascal Wehrlein | - | - | - | 8 | 18 |  | - | - | 8 | 25 | - | 4 |  | - | 18 | 12 | - | - | 25 |  | - | - | - | 15 | - | 10 | 10 |  | 153 |  |  |
| 13 | Valentino Rossi | 18 | 12 | - | 3 | 8 |  | 12 | 15 | - | 8 | - | - |  | 6 | 5 | 1 | 8 | 4 | - |  | - | - | - | - | - | - | - |  | 101 | 1 | 1 |
| 19 | Andrea Ivanicova | 8 | - | 8 | - | 15 |  | - | 2 | - | - | - | 1 |  | - | 4 | 6 | DNF `DNF` | - | 8 |  | 6 | - | - | - | - | - | - |  | 58 |  | 1 |
| 2 | Matthew Stevens | 15 | - | 2 | 25 | 12 |  | 3 | 18 | 25 | 18 | 18 | 18 |  | 25 | 12 | - | - | 25 | - |  | 25 | - | - | 18 | - | - | 25 |  | 288 | 4 |  |
| 3 | Andrew Merimen | 4 | 10 | - | 2 | 3 |  | 1 | - | 10 | - | - | 12 |  | 8 | 8 | - | - | 18 | 12 |  | 2 | 25 | 4 | 25 | 5 | 15 | 18 |  | 185 | 3 |  |
| 20 | Joe Leech | - | - | 10 | 4 | 1 |  | - | - | - | 2 | - | - |  | - | - | - | DNF `DNF` | - | 3 |  | - | 6 | DNF `DNF` | - | 2 | 5 | 8 |  | 41 |  | 5 |
| 17 | Elliot Higgins | - | 8 | - | 12 | 5 |  | - | - | - | 6 | 1 | - |  | - | - | - | - | - | 1 |  | 4 | 3 | 8 | 6 | - | 8 | - |  | 63 | 1 | 3 |
| 11 | Oliver Bearman | 12 | - | 15 | 1 | - |  | - | 10 | - | - | 5 | - |  | - | 2 | - | 18 | DNF `DNF` | 2 |  | - | 12 | - | - | 10 | 25 | 5 |  | 117 |  |  |
| 18 | Chris Brownlee | 10 | 3 | - | - | - |  | 8 | 6 | 2 | - | - | - |  | 12 | - | - | 5 | - | 6 |  | 5 | - | DNF `DNF` | DNF `DNF` | - | - | 2 |  | 60 | 1 |  |
| 22 | Anton Yakushev | - | - | - | - | - |  | - | - | - | 3 | - | - |  | - | 3 | 4 | - | - | - |  | - | - | - | DNF `DNF` | 1 | 6 | - |  | 17 |  | 3 |
| 4 | Anthon Kubica | - | 5 | 4 | - | - |  | 4 | - | 6 | - | 8 | 10 |  | 15 | 6 | 8 | 25 | - | - |  | 18 | - | 15 | - | 25 | 4 | 1 |  | 155 | 1 |  |
| 21 | Mark Gemers | 5 | 4 | 6 | - | - |  | - | - | 1 | 5 | - | - |  | - | - | 3 | 6 | - | - |  | - | 5 | - | 3 | - | - | - |  | 39 | 1 | 3 |
| 16 | Jodie Higgins | - | - | - | - | 10 |  | 18 | 5 | - | - | - | - |  | 3 | - | - | 15 | 8 | 4 |  | - | - | 6 | - | - | - | 12 |  | 81 |  | 1 |
| 14 | Samuel Dan | - | - | 5 | - | - |  | 10 | 12 | - | - | 10 | - |  | - | - | 10 | - | 10 | - |  | 8 | 4 | - | - | 18 | - | - |  | 89 | 2 | 4 |
| 15 | Charles Csuz | - | - | - | - | - |  | 2 | 8 | 5 | - | 2 | 6 |  | - | - | - | DNF `DNF` | 3 | - |  | 12 | 18 | - | - | 6 | 18 | - |  | 81.5 | 1.5 `DNQ` |  |
|  |  | Clear | Overcast | Clear | Heavy Rain | Clear |  | Clear | Fog | Light Rain | Gale | Overcast | Clear |  | Clear | Clear | Overcast | Light Rain | Clear | Overcast |  | Clear | Clear - Eve | Cloudy | Clear | Clear | Clear | Gale |  |  | /\ bonus point for higher overall results |  |
|  |  |  |  |  |  |  |  |  |  | lost media |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: | Prediction: `DNF` |  |  | Quarter-season standings: |  | Points: |  |  |  |  | Half-season standings: |  | Points: |  |  |  |  | 3Quarter-season standings: |  | Points: |  |  |  |  |  | Season finale standings: | Points: |  |
| 5 | Jaguar | 136 | 111 | 247 | 6th | /\ 4 | 1 | Darius Kucej |  | 89 `DNF` |  |  | /\ 1 | 1 | Matthew Stevens |  | 182 `DNF` | 124 |  | -- | 1 | Matthew Stevens |  | 244 `DNF` | 62 |  |  |  | 1 | Darius Kucej | 310 `DNF` |  |
| 2 | McLaren FXRT | 310 | 149 | 459 | 2nd | /\ 9 | 2 | Matthew Stevens |  | 58 `DNF` |  |  | \/ 1 | 2 | Darius Kucej |  | 180 `DNF` | 91 |  | -- | 2 | Darius Kucej |  | 236 `DNF` | 56 |  |  |  | 2 | Matthew Stevens | 288 `DNF` |  |
| 4 | Formula Ferrari | 146 | 119 | 265 | 1st | /\ 5 | 3 | Valentino Rossi |  | 53 `DNF` |  |  | /\ 2 | 3 | Bruno Senna |  | 92 `DNF` | 49 |  | -- | 3 | Bruno Senna |  | 137 `DNF` | 45 |  |  |  | 3 | Andrew Merimen | 185 `DNF` |  |
| 3 | Aston Martin RedBull Racing | 125 | 153 | 278 | 4th | /\ 11 | 4 | Liam Lawson |  | 46 `DNF` |  |  | /\ 2 | 4 | Lacy Sixth |  | 84 `DNF` | 42 |  | /\ 2 | 4 | Kimi Antonelli |  | 118 `DNF` | 42 |  |  |  | 4 | Anthon Kubica | 155 `DNF` |  |
| 9 | Yamaha Racing | 101 | 58 | 159 | 5th | x | 5 | Bruno Senna |  | 43 `DNF` |  |  | \/ 2 | 5 | Valentino Rossi |  | 82 `DNF` | 29 |  | /\ 3 | 5 | Pascal Wehrlein |  | 118 `DNF` | 55 |  |  |  | 5 | Pascal Wehrlein | 153 `DNF` |  |
| 1 | Everest Motorsport | 288 | 185 | 473 | 3rd | \/ 5 | 6 | Lacy Sixth |  | 42 `DNF` |  |  | /\ 2 | 6 | Kimi Antonelli |  | 76 `DNF` | 36 |  | /\ 4 | 6 | Anthon Kubica |  | 110 `DNF` | 57 |  |  |  | 6 | Bruno Senna | 149 `DNF` |  |
| 11 | Mercedes-Benz Autosport | 41 | 63 | 104 | 11th | \/ 1 | 7 | Theo Thomas |  | 40 `DNF` |  |  | \/ 3 | 7 | Liam Lawson |  | 69 `DNF` | 23 |  | /\ 2 | 7 | Theo Thomas |  | 106 `DNF` | 46 |  |  |  | 7 | Kimi Antonelli | 146 `DNF` |  |
| 6 | Mugen Lexus 無限 | 117 | 60 | 177 | 9th | \/ 5 | 8 | Kimi Antonelli |  | 40 `DNF` |  |  | /\ 4 | 8 | Pascal Wehrlein |  | 63 `DNF` | 37 |  | \/ 4 | 8 | Lacy Sixth |  | 104 `DNF` | 20 |  |  |  | 8 | Lacy Sixth | 136 `DNF` |  |
| 7 | Alpine | 17 | 155 | 172 | 8th | /\ 5 | 9 | Andrea Ivanicova |  | 31 `DNF` |  |  | \/ 2 | 9 | Theo Thomas |  | 60 `DNF` | 20 |  | \/ 4 | 9 | Valentino Rossi |  | 101 `DNF` | 19 |  |  |  | 9 | Liam Lawson | 125 `DNF` |  |
| 10 | Lotus Formula X | 39 | 81 | 120 | 7th | /\ 6 | 10 | Oliver Bearman |  | 28 `DNF` |  |  | /\ 9 | 10 | Anthon Kubica |  | 53 `DNF` | 39 |  | /\ 1 | 10 | Andrew Merimen |  | 91 `DNF` | 40 |  |  |  | 10 | John Macak | 119 `DNF` |  |
| 8 | NEOM Audi Sport | 89 | 81.5 | 170.5 | 10th | \/ 4 | 11 | Jodie Higgins |  | 28 `DNF` |  |  | /\ 4 | 11 | Andrew Merimen |  | 51 `DNF` | 31 |  | \/ 4 | 11 | Liam Lawson |  | 86 `DNF` | 17 |  |  |  | 11 | Oliver Bearman | 117 `DNF` |  |
|  |  |  |  |  |  | x | 12 | Pascal Wehrlein |  | 26 `DNF` |  |  | \/ 2 | 12 | Oliver Bearman |  | 43 `DNF` | 15 |  | /\ 2 | 12 | John Macak |  | 70 `DNF` | 31 |  |  |  | 12 | Theo Thomas | 111 `DNF` |  |
|  |  |  | Prev. season standings: |  |  | x | 13 | Elliot Higgins |  | 26 `DNF` |  |  | /\ 1 | 13 | Chris Brownlee |  | 41 `DNF` | 20 |  | /\ 2 | 13 | Samuel Dan |  | 67 `DNF` | 29 |  |  |  | 13 | Valentino Rossi | 101 `DNF` |  |
|  |  | 1 | Lacy Sixth |  |  | /\ 6 | 14 | Chris Brownlee |  | 21 `DNF` |  |  | /\ 6 | 14 | John Macak |  | 39 `DNF` | 30 |  | \/ 2 | 14 | Oliver Bearman |  | 65 `DNF` | 22 |  |  |  | 14 | Samuel Dan | 89 `DNF` |  |
|  |  | 2 | John Macak |  |  | \/ 5 | 15 | Andrew Merimen |  | 20 `DNF` |  |  | /\ 3 | 15 | Samuel Dan |  | 38 `DNF` | 23 |  | /\ 1 | 15 | Jodie Higgins |  | 63 `DNF` | 27 |  |  |  | 15 | Charles Csuz | 81.5 `DNF` |  |
|  |  | 3 | Kimi Antonelli |  |  | \/ 7 | 16 | Joe Leech |  | 15 `DNF` |  |  | \/ 5 | 16 | Jodie Higgins |  | 36 `DNF` | 8 |  | /\ 1 | 16 | Andrea Ivanicova |  | 58 `DNF` | 24 |  |  |  | 16 | Jodie Higgins | 81 `DNF` |  |
|  |  | 4 | Mateo Riccu |  |  | \/ 4 | 17 | Mark Gemers |  | 15 `DNF` |  |  | \/ 8 | 17 | Andrea Ivanicova |  | 34 `DNF` | 3 |  | \/ 4 | 17 | Chris Brownlee |  | 58 `DNF` | 17 |  |  |  | 17 | Elliot Higgins | 63 `DNF` |  |
|  |  | 5 | Darius Kucej |  |  | \/ 6 | 18 | Samuel Dan |  | 15 `DNF` |  |  | \/ 5 | 18 | Elliot Higgins |  | 33 `DNF` | 7 |  | /\ 1 | 18 | Charles Csuz |  | 39 `DNF` | 15 |  |  |  | 18 | Chris Brownlee | 60 `DNF` |  |
|  |  | 6 | Theo Thomas |  |  | x | 19 | Anthon Kubica |  | 14 `DNF` |  |  | /\ 2 | 19 | Charles Csuz |  | 24 `DNF` | 22 |  | \/ 1 | 19 | Elliot Higgins |  | 38 `DNF` | 5 |  |  |  | 19 | Andrea Ivanicova | 58 `DNF` |  |
|  |  | 7 | Jodie Higgins |  |  | \/ 18 | 20 | John Macak |  | 9 `DNF` |  |  | \/ 3 | 20 | Mark Gemers |  | 21 `DNF` | 12 |  | -- | 20 | Mark Gemers |  | 31 `DNF` | 10 |  |  |  | 20 | Joe Leech | 41 `DNF` |  |
|  |  | 8 | Valentino Rossi |  |  | \/ 4 | 21 | Charles Csuz |  | 2 `DNF` |  |  | \/ 5 | 21 | Joe Leech |  | 17 `DNF` | 2 |  | -- | 21 | Joe Leech |  | 20 `DNF` | 3 |  |  |  | 21 | Mark Gemers | 39 `DNF` |  |
|  |  | 9 | Joe Leech |  |  | \/ 3 | 22 | Anton Yakushev |  | 0 `DNF` |  |  | -- | 22 | Anton Yakushev |  | 3 `DNF` | 3 |  | -- | 22 | Anton Yakushev |  | 10 `DNF` | 7 |  |  |  | 22 | Anton Yakushev | 17 `DNF` |  |
|  |  | 10 | Andrew Merimen |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | 11 | Matthew Stevens |  |  |  |  | Quarter-season standings: |  | Points: |  |  |  |  | Half-season standings: |  | Points: |  |  |  |  | 3Quarter-season standings: |  | Points: |  |  |  |  |  | Season finale standings: | Points: |  |
|  |  | 12 | Samuel Dan |  |  | /\ 1 | 1 | McLaren FXRT `SavedMVD` |  | 132 `DNF` |  |  | -- | 1 | McLaren FXRT `SavedMVD` |  | 272 `DNF` | 140 |  | -- | 1 | McLaren FXRT `SavedMVD` |  | 373 `DNF` | 101 |  |  |  | 1 | Everest Motorsport | 473 `DNF` |  |
|  |  | 13 | Mark Gemers |  |  | /\ 3 | 2 | Yamaha Racing `SavedMVD` |  | 84 `DNF` |  |  | /\ 2 | 2 | Everest Motorsport `SavedMVD` |  | 233 `DNF` | 155 |  | -- | 2 | Everest Motorsport `SavedMVD` |  | 335 `DNF` | 102 |  |  |  | 2 | McLaren FXRT | 459 `DNF` |  |
|  |  | 14 | Andrea Ivanicova |  |  | \/ 2 | 3 | Jaguar `SavedMVD` |  | 82 `DNF` |  |  | -- | 3 | Jaguar `SavedMVD` |  | 144 `DNF` | 62 |  | -- | 3 | Jaguar `SavedMVD` |  | 210 `DNF` | 66 |  |  |  | 3 | Aston Martin RedBull Racing | 278 `DNF` |  |
|  |  | 15 | Liam Lawson |  |  | /\ 2 | 4 | Everest Motorsport `SavedMVD` |  | 78 `DNF` |  |  | /\ 1 | 4 | Aston Martin RedBull Racing `SavedMVD` |  | 132 `DNF` | 60 |  | -- | 4 | Aston Martin RedBull Racing `SavedMVD` |  | 204 `DNF` | 72 |  |  |  | 4 | Formula Ferrari `SavedMVD` | 265 `DNF` |  |
|  |  | 16 | Oliver Bearman |  |  | \/ 1 | 5 | Aston Martin RedBull Racing `SavedMVD` |  | 72 `DNF` |  |  | \/ 3 | 5 | Yamaha Racing `SavedMVD` |  | 116 `DNF` | 32 |  | /\ 1 | 5 | Formula Ferrari `SavedMVD` |  | 188 `DNF` | 73 |  |  |  | 5 | Jaguar `SavedMVD` | 247 `DNF` |  |
|  |  | 17 | Charles Csuz |  |  | \/ 3 | 6 | Formula Ferrari `SavedMVD` |  | 49 `DNF` |  |  | -- | 6 | Formula Ferrari `SavedMVD` |  | 115 `DNF` | 66 |  | \/ 1 | 6 | Yamaha Racing `SavedMVD` |  | 159 `DNF` | 43 |  |  |  | 6 | Mugen Lexus 無限 `SavedMVD` | 177 `DNF` |  |
|  |  | 18 | Ramon Pooken |  |  | /\ 2 | 7 | Mugen Lexus 無限 `SavedMVD` |  | 49 `DNF` |  |  | -- | 7 | Mugen Lexus 無限 `SavedMVD` |  | 84 `DNF` | 35 |  | -- | 7 | Mugen Lexus 無限 `SavedMVD` |  | 123 `DNF` | 39 |  |  |  | 7 | Alpine `SavedMVD` | 172 `DNF` |  |
|  |  | 19 | Anton Yakushev |  |  | /\ 3 | 8 | Lotus Formula X `SavedMVD` |  | 43 `DNF` |  |  | /\ 2 | 8 | NEOM Audi Sport `SavedMVD` |  | 62 `DNF` | 45 |  | /\ 2 | 8 | Alpine `SavedMVD` |  | 120 `DNF` | 64 |  |  |  | 8 | NEOM Audi Sport `SavedMVD` | 170 `DNF` |  |
|  |  | 20 | Chris Brownlee |  |  | \/ 1 | 9 | Mercedes-Benz Autosport `SavedMVD` |  | 41 `DNF` |  |  | \/ 1 | 9 | Lotus Formula X `SavedMVD` |  | 57 `DNF` | 14 |  | \/ 1 | 9 | NEOM Audi Sport `SavedMVD` |  | 106 `DNF` | 44 |  |  |  | 9 | Yamaha Racing `SavedMVD` | 159 `DNF` |  |
|  |  | 21 | Sukar Jaka |  |  | x | 10 | NEOM Audi Sport `SavedMVD` |  | 17 `DNF` |  |  | /\ 1 | 10 | Alpine `SavedMVD` |  | 56 `DNF` | 42 |  | \/ 1 | 10 | Lotus Formula X `SavedMVD` |  | 94 `DNF` | 37 |  |  |  | 10 | Lotus Formula X `SavedMVD` | 120 `DNF` |  |
|  |  | 22 | Oliver Kollar |  |  | \/ 1 | 11 | Alpine `SavedMVD` |  | 14 `DNF` |  |  | \/ 2 | 11 | Mercedes-Benz Autosport `SavedMVD` |  | 50 `DNF` | 9 |  | -- | 11 | Mercedes-Benz Autosport `SavedMVD` |  | 58 `DNF` | 8 |  |  |  | 11 | Mercedes-Benz Autosport | 104 `DNF` |  |

### Season 17 — Constructor standings
_sheet rows 90–101_

| D | E |
|---|---|
|  | Prev. season standings: |
| 1 | Jaguar |
| 2 | McLaren FXRT |
| 3 | Formula Ferrari |
| 4 | Aston Martin RedBull Racing |
| 5 | Yamaha Racing |
| 6 | Everest Motorsport |
| 7 | Raven Racing |
| 8 | Mercedes-Benz Autosport |
| 9 | Mugen Lexus 無限 |
| 10 | Alpine |
| 11 | Lotus Formula X |


## Season 18

> Source grid: 103 rows x 35 cols - 2 block(s).
>
> Colour legend for this season: **B7B7B7** = `DNF`

### Season 18 — Driver values & earnings
_sheet rows 1–88_

| Rank (ch.): | Rank: | Driver: | Starting value: | E | DNFs: | DNS: | AvgP: | I | 3rd places: | 2nd places: | 1st places: | Super Wins: | P1 Balance: | Prizepool: | P | Q | Seasonal difference: | S | Total Value: | U | V | W | Drivers <3mil. value | Y | Drivers <7mil. value | AA | Drivers <14mil. value | AC | Drivers >14mil. value | AE | AF | AH | AI |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | Kimi Antonelli `DNF` | 11700000 |  |  | 2 | 5.22 |  | 1 | 6 | 3 | 1 | 0 | 5000000 |  |  | 9400000 |  | 21100000 |  |  |  | SWin | 1mil. | SWin | 1mil. | SWin | 1mil. | SWin |  | 500k |  |  |
| 2 | 2 | Jodie Higgins `DNF` | 21000000 |  |  | 7 | 4.05 |  | 4 | 1 | 5 | 2 | 0 | 3000000 |  |  | 5600000 |  | 26600000 |  |  |  | P1 | 500k | P1 | 500k | P1 | 500k | P1 |  | 300k |  |  |
| 3 | 1 | John Macak `DNF` | 30600000 |  |  | 7 | 5.47 |  | 3 | 1 | 1 |  | 0 | 2000000 |  |  | 2800000 |  | 33400000 |  |  |  | P2 | 300k | P2 | 300k | P2 | 300k | P2 |  | 200k |  |  |
| 4 | 10 | Chris Brownlee `DNF` | 1500000 |  |  | 7 | 6.76 |  |  | 1 | 2 | 2 | 0 | 1000000 |  |  | 4300000 |  | 5800000 |  |  |  | P3 | 100k | P3 | 100k | P3 | 100k | P3 |  | 100k |  |  |
| 5 | 16 | Joe Leech `DNF` | 2000000 |  |  | 3 | 7.09 |  | 1 | 1 | 1 |  | 0 | 800000 |  |  | 2700000 |  | 4700000 |  |  |  | AvgP | 200k | AvgP | 200k | AvgP | 100k | AvgP |  | 0k |  |  |
| 6 | 5 | Andrew Merimen `DNF` | 12900000 |  |  | 5 | 6.63 |  | 1 | 1 |  |  | 0 | 600000 |  |  | 1000000 |  | 13900000 |  |  |  | DNS | 0k | DNS | -100k | DNS | -100k | DNS |  | -100k |  |  |
| 7 | 8 | Pascal Wehrlein `DNF` | 4600000 |  | 1 | 12 | 4.63 |  | 1 | 3 | 1 |  | 0 | 400000 |  |  | 1600000 |  | 6200000 |  |  |  | DNF | -500k | DNF | -500k | DNF | -1mil. | DNF |  | -1mil. |  |  |
| 8 | 6 | Lacy Sixth `DNF` | 9500000 |  |  | 3 | 7.76 |  | 2 |  |  |  | 0 | 300000 |  |  | 600000 |  | 10100000 |  |  |  | P1 Balance | 0k | P1 Balance | -100k | P1 Balance | -100k | P1 Balance |  | -200k |  |  |
| 9 | 10 | Carlos Alonso `DNF` | 3000000 |  |  | 12 | 5.5 |  | 1 | 1 | 2 |  | 0 | 200000 |  |  | 2800000 |  | 5800000 |  |  |  | Driver backup list: |  |  |  |  |  |  |  |  |  |  |
| 10 | 13 | Mark Rosberg `DNF` | 3000000 |  | 1 | 12 | 5.54 |  | 2 | 2 | 1 |  | 0 | 200000 |  |  | 2200000 |  | 5200000 |  |  | 1 | Merimen |  |  | 1st place |  |  |  |  |  |  |  |
| 11 | 19 | Elliot Higgins `DNF` | 1500000 |  | 2 | 8 | 7.07 |  |  | 3 | 1 |  | 0 | 0 |  |  | 1400000 |  | 2900000 |  |  | 2 | DonJoewonSong |  |  | 2nd place |  |  |  |  |  |  |  |
| 12 | 14 | Anthon Kubica `DNF` | 4800000 |  |  | 11 | 6.76 |  |  |  | 2 |  | -800000 | 0 |  |  | 100000 |  | 4900000 |  |  | 3 | Kimi Antonelli |  |  | 3rd place |  |  |  |  |  |  |  |
| 13 | 4 | Matthew Stevens `DNF` | 17000000 |  | 1 | 12 | 6.27 |  | 1 |  | 2 |  | -2000000 | 0 |  |  | -2900000 |  | 14100000 |  |  | 4 | Cement (2) |  |  | Grey = DNF `DNF` |  |  |  |  |  |  |  |
| 14 | 14 | Kamui Kobayashi `DNF` | 3000000 |  |  | 12 | 6.66 |  | 1 | 1 | 1 |  | 0 | 0 |  |  | 1900000 |  | 4900000 |  |  | 5 | Lacy Sixth |  |  | DSQ Penalty |  |  |  |  |  |  |  |
| 15 | 17 | Valentino Rossi `DNF` | 2800000 |  | 1 | 13 | 5.9 |  | 1 | 2 |  |  | 0 | 0 |  |  | 1400000 |  | 4200000 |  |  | 6 | MistyForest |  |  | Penalty |  |  |  |  |  |  |  |
| 16 | 8 | Charles Csuz `DNF` | 6000000 |  |  | 11 | 6.69 |  |  | 1 |  |  | 0 | 0 |  |  | 200000 |  | 6200000 |  |  | 7 | Spawnpoint (2) |  |  | Fastest Lap |  |  |  |  |  |  |  |
| 17 | 18 | Oliver Bearman `DNF` | 2000000 |  |  | 10 | 6.85 |  | 2 |  |  |  | 0 | 0 |  |  | 1200000 |  | 3200000 |  |  | 8 | MythicalHiro |  |  |  |  |  |  |  |  |  |  |
| 18 | 12 | Mark Gemers `DNF` | 5900000 |  |  | 14 | 7.1 |  | 1 |  | 1 | 1 | -1000000 | 0 |  |  | -300000 |  | 5600000 |  |  | 9 | Axar |  |  |  |  |  |  |  |  |  |  |
| 19 | 7 | Theo Thomas `DNF` | 8200000 |  |  | 13 | 7.18 |  | 2 |  |  |  | 0 | 0 |  |  | -600000 |  | 7600000 |  |  | 10 | Pascal Wehrlein (2) |  |  |  |  |  |  |  |  |  |  |
| 20 | 20 | Liam Lawson `DNF` | 3000000 |  | 2 | 17 | 10.28 |  |  |  |  |  | 0 | 0 |  |  | -600000 |  | 2400000 |  |  | 11 | Mark Rosberg (2) |  |  |  |  |  |  |  |  |  |  |
| - | 21 | - `DNF` | 0 |  |  |  |  |  |  |  |  |  |  | 0 |  |  |  |  | 0 |  |  | 12 | Oliver Bearman |  |  |  |  |  |  |  |  |  |  |
| - | 21 | - `DNF` | 0 |  |  |  |  |  |  |  |  |  |  | 0 |  |  |  |  | 0 |  |  | 13 | Rexik |  |  |  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 14 | Valentino Rossi |  |  |  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 15 | Gejmr (2) |  |  |  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 16 | Liam Lawson (2) |  |  |  |  |  |  |  |  |  |  |
|  |  |  | Vermilion3 | White Dunes | Butterfly | Mulegé Int. | Badlands |  | Horizon | Nordbakken | Canyon Giant | Ares | Grand Lluvia | Velocity |  | Neo-Airen City | Martinhall | Phoenixville | Silverwood | México GP | FA Speedway |  | Greenstone | Aurora Bay | The Line | Guanajuato | Stellar GP | Mirai RC | Lotus Ring |  |  |  |  |
|  | Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: |  | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: |  | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: |  | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: |  | Championship end result: | Fastest lap points: | Penalty points: |
|  | 6 | Andrew Merimen | 10 | 5 | 6 | 12 | 18 |  | 10 | 3 | - | 1 | 15 | 10 |  | 12 | 5 | 5 | 5 | 6 | 3 |  | 5 | 12 | 5 | - | - | - | - |  | 150 | 2 | 1 |
|  | 10 | Mark Rosberg | - | - | 2 | - | - |  | DNF `DNF` | - | - | 2 | - | - |  | 2 | - | 15 | - | - | - |  | 18 | 5 | 18 | 25 | 10 | 12 | 15 |  | 124 |  |  |
|  | 5 | Joe Leech | 4 | 15 | 3 | 4 | 8 |  | 12 | 4 | 10 | 5 | 8 | 25 |  | 8 | 18 | 1 | 3 | 4 | 6 |  | - | 3 | - | 10 | - | 6 | 2 |  | 159 |  | 1 |
|  | 4 | Chris Brownlee | 25 | 1 | 5 | 3 | - |  | - | - | 3 | - | - | 1 |  | 18 | 25 | 6 | 12 | - | 8 |  | - | 10 | 8 | 1 | 4 | 25 | 4 |  | 164 | 5 | 1 |
|  | 20 | Liam Lawson | - | 6 | - | - | 3 |  | DNF `DNF` | DSQ | - | - | - | 5 |  | - | 2 | - | - | - | 1 |  | - | - | - | - | - | - | - |  | 17 |  | 15 |
|  | 11 | Elliot Higgins | DNF `DNF` | 18 | 18 | DNF `DNF` | 12 |  | - | - | - | 4 | - | 2 |  | - | 6 | 25 | 18 | 3 | - |  | 2 | - | 1 | 4 | 5 | 2 | - |  | 120 |  | 6 |
|  | 1 | Kimi Antonelli | 18 | 2 | - | 18 | 4 |  | 18 | 10 | 2 | 18 | 5 | 3 |  | 6 | - | 3 | 25 | 10 | 18 |  | 8 | 15 | 12 | 2 | 25 | 18 | 25 |  | 266 | 1 |  |
|  | 3 | John Macak | 12 | 25 | 10 | 6 | 6 |  | 15 | - | 15 | 3 | 18 | - |  | - | 3 | 4 | 8 | - | 15 |  | 12 | 4 | 10 | - | - | - | 10 |  | 178 | 2 |  |
|  | 8 | Lacy Sixth | 2 | 8 | 8 | 2 | 1 |  | 8 | 5 | 4 | - | 12 | 12 |  | 3 | 15 | 10 | 15 | - | 12 |  | - | 2 | 2 | 3 | 2 | 3 | 5 |  | 136 | 2 | 1 |
|  | 7 | Pascal Wehrlein | - | - | - | - | - |  | DNF `DNF` | 6 | - | - | - | - |  | 25 | 12 | 18 | - | - | 2 |  | 6 | 8 | 15 | 18 | 18 | 8 | - |  | 137 | 1 | 2 |
|  | 17 | Oliver Bearman | - | - | 12 | 15 | 5 |  | - | 8 | 8 | 6 | 1 | - |  | - | 8 | - | 2 | - | 5 |  | - | - | 5 | 15 | - | 5 | 1 |  | 96 |  | 1 |
|  | 14 | Kamui Kobayashi | 15 | 12 | 1 | 25 | - |  | - | - | - | 8 | 4 | 8 |  | - | - | - | - | 18 | - |  | 1 | - | - | - | 8 | 1 | 6 |  | 109 | 2 | 1 |
|  | 12 | Anthon Kubica | 3 | 3 | - | 5 | - |  | 5 | - | 5 | 12 | 25 | - |  | - | - | 12 | 4 | 1 | - |  | 25 | - | 4 | - | 12 | - | - |  | 117 | 1 |  |
|  | 13 | Matthew Stevens | - | - | - | - | 2 |  | - | - | 25 | 15 | - | 4 |  | 10 | - | - | - | 25 | 10 |  | 3 | DNF `DNF` | - | 8 | 1 | - | 8 |  | 112 | 1 | 2 |
|  | 16 | Charles Csuz | - | - | - | 8 | - |  | - | 2 | 6 | 10 | 6 | 6 |  | 1 | - | 8 | - | 5 | - |  | - | - | 6 | 12 | - | 10 | 18 |  | 98 |  |  |
|  | 19 | Theo Thomas | 8 | 4 | - | - | 15 |  | - | 15 | - | - | 10 | - |  | - | - | - | 6 | 2 | 4 |  | 4 | - | - | 6 | 3 | - | - |  | 78 | 1 | 2 |
|  | 15 | Valentino Rossi | - | - | 4 | - | 10 |  | DNF `DNF` | 12 | 18 | - | - | - |  | 4 | 10 | - | - | - | - |  | - | 18 | 3 | - | 15 | - | 3 |  | 99 | 2 |  |
|  | 9 | Carlos Alonso | - | - | 15 | - | - |  | - | 25 | 12 | - | 2 | 18 |  | - | - | 2 | - | 8 | 25 |  | 10 | 6 | - | 5 | 6 | - | - |  | 134 |  | 2 |
|  | 2 | Jodie Higgins | 5 | - | 25 | 10 | 25 |  | 25 | 18 | 1 | 25 | - | 15 |  | 15 | 1 | - | 10 | 12 | - |  | 15 | 25 | - | - | - | 15 | 12 |  | 257 | 3 | 2 |
|  | 18 | Mark Gemers | 6 | 10 | - | - | - |  | 6 | - | - | - | 3 | - |  | 5 | 4 | - | 1 | 15 | - |  | - | - | 25 | - | - | 4 | - |  | 80 | 1 |  |
|  | 21 | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |  |  |
|  | 22 | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |  |  |
|  |  |  | Clear | Gale | Clear | Clear | Clear |  | Light Rain | Light Rain | Fog | Gale | Storm | Storm |  | Storm | Heavy Rain | Gale | Clear - Eve | Clear | Overcast |  | Overcast | Clear - Dawn | Gale | Clear | Clear | Clear | Fog |  |  |  |  |
|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | lost media |  |  |  |  |  |  |  |  |
|  | Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: | Prediction: `DNF` |  |  | Quarter-season standings: |  | Points: |  |  |  |  | Half-season standings: |  | Points: |  |  |  |  | 3Quarter-season standings: |  | Points: |  |  |  |  |  | Season finale standings: | Points: |  |
|  | 4 | Everest Motorsport | 150 | 124 | 274 | 2 | /\ 15 | 1 | Jodie Higgins |  | 90 `DNF` |  |  | -- | 1 | Jodie Higgins |  | 166 `DNF` | 76 |  | -- | 1 | Jodie Higgins |  | 204 `DNF` | 38 |  |  |  | 1 | Kimi Antonelli | 266 `DNF` |  |
|  | 3 | McLaren XR | 159 | 164 | 323 | 4 | /\ 8 | 2 | John Macak |  | 75 `DNF` |  |  | -- | 2 | John Macak |  | 111 `DNF` | 36 |  | /\ 2 | 2 | Kimi Antonelli |  | 168 `DNF` | 64 |  |  |  | 2 | Jodie Higgins | 257 `DNF` |  |
|  | 10 | Aston Martin RedBull Racing | 17 | 120 | 137 | 10 | -- | 3 | Andrew Merimen |  | 61 `DNF` |  |  | /\ 4 | 3 | Joe Leech |  | 106 `DNF` | 60 |  | \/ 1 | 3 | John Macak |  | 154 `DNF` | 43 |  |  |  | 3 | John Macak | 178 `DNF` |  |
|  | 1 | Formula Ferrari | 266 | 178 | 444 | 1 | /\ 3 | 4 | Kimi Antonelli |  | 60 `DNF` |  |  | -- | 4 | Kimi Antonelli |  | 104 `DNF` | 44 |  | \/ 1 | 4 | Joe Leech |  | 138 `DNF` | 32 |  |  |  | 4 | Chris Brownlee | 164 `DNF` |  |
|  | 5 | Jaguar | 136 | 137 | 273 | 3 | X | 5 | Kamui Kobayashi |  | 54 `DNF` |  |  | \/ 2 | 5 | Andrew Merimen |  | 102 `DNF` | 41 |  | -- | 5 | Andrew Merimen |  | 133 `DNF` | 31 |  |  |  | 5 | Joe Leech | 159 `DNF` |  |
|  | 8 | Mugen Honda 無限 | 96 | 109 | 205 | 8 | /\ 11 | 6 | Elliot Higgins |  | 48 `DNF` |  |  | \/ 1 | 6 | Kamui Kobayashi |  | 75 `DNF` | 21 |  | /\ 2 | 6 | Lacy Sixth |  | 119 `DNF` | 52 |  |  |  | 6 | Andrew Merimen | 150 `DNF` |  |
|  | 7 | Alpine | 117 | 112 | 229 | 5 | /\ 13 | 7 | Joe Leech |  | 46 `DNF` |  |  | /\ 7 | 7 | Carlos Alonso |  | 72 `DNF` | 57 |  | -- | 7 | Carlos Alonso |  | 117 `DNF` | 45 |  |  |  | 7 | Pascal Wehrlein | 137 `DNF` |  |
|  | 9 | NEOM Audi Sport | 98 | 78 | 176 | 7 | /\ 10 | 8 | Chris Brownlee |  | 34 `DNF` |  |  | /\ 2 | 8 | Lacy Sixth |  | 67 `DNF` | 36 |  | /\ 2 | 8 | Chris Brownlee |  | 110 `DNF` | 53 |  |  |  | 8 | Lacy Sixth | 136 `DNF` |  |
|  | 6 | Yamaha Racing | 99 | 134 | 233 | 9 | /\ 2 | 9 | Oliver Bearman |  | 32 `DNF` |  |  | /\ 4 | 9 | Anthon Kubica |  | 59 `DNF` | 42 |  | /\ 4 | 9 | Elliot Higgins |  | 108 `DNF` | 54 |  |  |  | 9 | Carlos Alonso | 134 `DNF` |  |
|  | 2 | House Lotus | 257 | 80 | 337 | 6 | \/ 2 | 10 | Lacy Sixth |  | 31 `DNF` |  |  | \/ 2 | 10 | Chris Brownlee |  | 57 `DNF` | 23 |  | \/ 1 | 10 | Anthon Kubica |  | 101 `DNF` | 42 |  |  |  | 10 | Mark Rosberg | 124 `DNF` |  |
|  | 11 | - | 0 | 0 | 0 | - | /\ 1 | 11 | Theo Thomas |  | 28 `DNF` |  |  | /\ 8 | 11 | Matthew Stevens |  | 56 `DNF` | 54 |  | -- | 11 | Matthew Stevens |  | 95 `DNF` | 39 |  |  |  | 11 | Elliot Higgins | 120 `DNF` |  |
|  |  |  |  |  |  |  | /\ 9 | 12 | Mark Gemers |  | 22 `DNF` |  |  | \/ 3 | 12 | Oliver Bearman |  | 55 `DNF` | 23 |  | \/ 6 | 12 | Kamui Kobayashi |  | 94 `DNF` | 19 |  |  |  | 12 | Anthon Kubica | 117 `DNF` |  |
|  |  |  |  | Prev. season standings: |  |  | \/ 9 | 13 | Anthon Kubica |  | 17 `DNF` |  |  | \/ 7 | 13 | Elliot Higgins |  | 54 `DNF` | 8 |  | \/ 1 | 13 | Oliver Bearman |  | 70 `DNF` | 15 |  |  |  | 13 | Matthew Stevens | 112 `DNF` |  |
|  |  |  | 1 | Darius Kucej |  |  | X | 14 | Carlos Alonso |  | 15 `DNF` |  |  | \/ 3 | 14 | Theo Thomas |  | 53 `DNF` | 25 |  | /\ 3 | 14 | Pascal Wehrlein |  | 69 `DNF` | 38 |  |  |  | 14 | Kamui Kobayashi | 109 `DNF` |  |
|  |  |  | 2 | Matthew Stevens |  |  | \/ 2 | 15 | Valentino Rossi |  | 14 `DNF` |  |  | -- | 15 | Valentino Rossi |  | 50 `DNF` | 36 |  | \/ 1 | 15 | Theo Thomas |  | 69 `DNF` | 16 |  |  |  | 15 | Valentino Rossi | 99 `DNF` |  |
|  |  |  | 3 | Andrew Merimen |  |  | \/ 7 | 16 | Liam Lawson |  | 9 `DNF` |  |  | /\ 1 | 16 | Charles Csuz |  | 39 `DNF` | 31 |  | \/ 1 | 16 | Valentino Rossi |  | 60 `DNF` | 10 |  |  |  | 16 | Charles Csuz | 98 `DNF` |  |
|  |  |  | 4 | Anthon Kubica |  |  | \/ 2 | 17 | Charles Csuz |  | 8 `DNF` |  |  | /\ 3 | 17 | Pascal Wehrlein |  | 31 `DNF` | 31 |  | \/ 1 | 17 | Charles Csuz |  | 52 `DNF` | 13 |  |  |  | 17 | Oliver Bearman | 96 `DNF` |  |
|  |  |  | 5 | Pascal Wehrlein |  |  | X | 18 | Mark Rosberg |  | 2 `DNF` |  |  | \/ 6 | 18 | Mark Gemers |  | 30 `DNF` | 8 |  | -- | 18 | Mark Gemers |  | 50 `DNF` | 20 |  |  |  | 18 | Mark Gemers | 80 `DNF` |  |
|  |  |  | 6 | Bruno Senna |  |  | \/ 17 | 19 | Matthew Stevens |  | 2 `DNF` |  |  | \/ 3 | 19 | Liam Lawson |  | 14 `DNF` | 5 |  | /\ 1 | 19 | Mark Rosberg |  | 39 `DNF` | 33 |  |  |  | 19 | Theo Thomas | 78 `DNF` |  |
|  |  |  | 7 | Kimi Antonelli |  |  | \/ 15 | 20 | Pascal Wehrlein |  | 0 `DNF` |  |  | \/ 2 | 20 | Mark Rosberg |  | 6 `DNF` | 4 |  | \/ 1 | 20 | Liam Lawson |  | 17 `DNF` | 3 |  |  |  | 20 | Liam Lawson | 17 `DNF` |  |
|  |  |  | 8 | Lacy Sixth |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  |  | 9 | Liam Lawson |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  |  | 10 | John Macak |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  |  | 11 | Oliver Bearman |  |  |  |  | Quarter-season standings: |  | Points: |  |  |  |  | Half-season standings: |  | Points: |  |  |  |  | 3Quarter-season standings: |  | Points: |  |  |  |  |  | Season finale standings: | Points: |  |
|  |  |  | 12 | Theo Thomas |  |  | /\ 3 | 1 | Formula Ferrari |  | 135 `DNF` |  |  | -- | 1 | Formula Ferrari |  | 215 `DNF` | 80 |  | -- | 1 | Formula Ferrari |  | 322 `DNF` | 107 |  |  |  | 1 | Formula Ferrari | 444 `DNF` |  |
|  |  |  | 13 | Valentino Rossi |  |  | /\ 8 | 2 | House Lotus |  | 112 `DNF` |  |  | -- | 2 | House Lotus |  | 196 `DNF` | 84 |  | -- | 2 | House Lotus |  | 254 `DNF` | 58 |  |  |  | 2 | House Lotus | 337 `DNF` |  |
|  |  |  | 14 | Samuel Dan |  |  | /\ 3 | 3 | Mugen Honda 無限 |  | 86 `DNF` |  |  | /\ 1 | 3 | McLaren XR |  | 163 `DNF` | 83 |  | -- | 3 | McLaren XR |  | 248 `DNF` | 85 |  |  |  | 3 | McLaren XR | 323 `DNF` |  |
|  |  |  | 15 | Charles Csuz |  |  | \/ 2 | 4 | McLaren XR |  | 80 `DNF` |  |  | \/ 1 | 4 | Mugen Honda 無限 |  | 130 `DNF` | 44 |  | /\ 2 | 4 | Alpine |  | 196 `DNF` | 81 |  |  |  | 4 | Everest Motorsport | 274 `DNF` |  |
|  |  |  | 16 | Jodie Higgins |  |  | \/ 4 | 5 | Everest Motorsport |  | 63 `DNF` |  |  | /\ 4 | 5 | Yamaha Racing |  | 122 `DNF` | 93 |  | /\ 3 | 5 | Jaguar |  | 188 `DNF` | 90 |  |  |  | 5 | Jaguar | 273 `DNF` |  |
|  |  |  | 17 | Elliot Higgins |  |  | \/ 3 | 6 | Aston Martin RedBull Racing |  | 57 `DNF` |  |  | /\ 4 | 6 | Alpine |  | 115 `DNF` | 96 |  | \/ 1 | 6 | Yamaha Racing |  | 177 `DNF` | 55 |  |  |  | 6 | Yamaha Racing | 233 `DNF` |  |
|  |  |  | 18 | Chris Brownlee |  |  | /\ 1 | 7 | NEOM Audi Sport |  | 36 `DNF` |  |  | \/ 2 | 7 | Everest Motorsport |  | 108 `DNF` | 45 |  | -- | 7 | Everest Motorsport |  | 172 `DNF` | 64 |  |  |  | 7 | Alpine | 229 `DNF` |  |
|  |  |  | 19 | Andrea Ivanicova |  |  | \/ 3 | 8 | Jaguar |  | 31 `DNF` |  |  | -- | 8 | Jaguar |  | 98 `DNF` | 67 |  | \/ 4 | 8 | Mugen Honda 無限 |  | 164 `DNF` | 34 |  |  |  | 8 | Mugen Honda 無限 | 205 `DNF` |  |
|  |  |  | 20 | Joe Leech |  |  | -- | 9 | Yamaha Racing |  | 29 `DNF` |  |  | \/ 2 | 9 | NEOM Audi Sport |  | 92 `DNF` | 56 |  | /\ 1 | 9 | Aston Martin RedBull Racing |  | 125 `DNF` | 57 |  |  |  | 9 | NEOM Audi Sport | 176 `DNF` |  |
|  |  |  | 21 | Mark Gemers |  |  | \/ 3 | 10 | Alpine |  | 19 `DNF` |  |  | \/ 4 | 10 | Aston Martin RedBull Racing |  | 68 `DNF` | 11 |  | \/ 1 | 10 | NEOM Audi Sport |  | 121 `DNF` | 29 |  |  |  | 10 | Aston Martin RedBull Racing | 137 `DNF` |  |
|  |  |  | 22 | Anton Yakushev |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

### Season 18 — Driver points per race
_sheet rows 92–103_

| D | E |
|---|---|
|  | Prev. season standings: |
| 1 | Everest Motorsport |
| 2 | McLaren FXRT |
| 3 | Aston Martin RedBull Racing |
| 4 | Formula Ferrari |
| 5 | Jaguar |
| 6 | Mugen Lexus 無限 |
| 7 | Alpine |
| 8 | NEOM Audi Sport |
| 9 | Yamaha Racing |
| 10 | Lotus Formula X |
| 11 | Mercedes-Benz Autosport |


## Season 19

> Source grid: 103 rows x 35 cols - 4 block(s).
>
> Colour legend for this season: **B7B7B7** = `DNF` · `FL` suffix = fastest lap · `DSQ` = disqualified

### Season 19 — Driver values & earnings
_sheet rows 1–26_

| Rank (ch.): | Rank: | Driver: | Starting value: | DNFs: | DNS: | AvgP: | 3rd places: | 2nd places: | 1st places: | Super Wins: | P1 Balance: | Prizepool: | Seasonal difference: | Total Value: | W | Drivers <3mil. value | Y | Drivers <7mil. value | AA | Drivers <14mil. value | AC | Drivers >14mil. value | AF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | Jodie Higgins `DNF` | 26600000 | 1 | 3 | 2.60 | 2 | 4 | 9 | 2 | 0 | 5000000 | 7600000 | 34200000 |  | SWin | 1mil. | SWin | 1mil. | SWin | 1mil. | SWin | 500k |
| 2 | 6 | Bruno Senna `DNF` | 4300000 | 2 | 3 | 5.15 | 1 | 2 | 4 | 1 | 0 | 3000000 | 6300000 | 10600000 |  | P1 | 500k | P1 | 500k | P1 | 500k | P1 | 300k |
| 3 | 1 | John Macak `DNF` | 33400000 | 1 | 3 | 6.00 |  | 2 | 2 |  | 0 | 2000000 | 1500000 | 34900000 |  | P2 | 300k | P2 | 300k | P2 | 300k | P2 | 200k |
| 4 | 3 | Kimi Antonelli `DNF` | 21100000 |  | 10 | 4.35 | 3 | 3 | 1 |  | 0 | 1000000 | 1000000 | 22100000 |  | P3 | 100k | P3 | 100k | P3 | 100k | P3 | 100k |
| 5 | 7 | Anthon Kubica `DNF` | 4900000 |  | 13 | 4.36 | 2 | 1 | 3 |  | 0 | 800000 | 3100000 | 8000000 |  | AvgP | 200k | AvgP | 200k | AvgP | 100k | AvgP | 0k |
| 6 | 4 | Matthew Stevens `DNF` | 14100000 |  | 13 | 3.90 |  | 6 | 1 |  | 0 | 600000 | 800000 | 14900000 |  | DNS | 0k | DNS | -100k | DNS | -100k | DNS | -100k |
| 7 | 10 | Mark Rosberg `DNF` | 5200000 | 1 | 7 | 6.00 | 2 | 2 |  |  | 0 | 400000 | 1200000 | 6400000 |  | DNF | -500k | DNF | -500k | DNF | -1mil. | DNF | -1mil. |
| 8 | 8 | Chris Brownlee `DNF` | 5800000 |  | 12 | 5.00 | 2 | 1 | 1 |  | 0 | 300000 | 1500000 | 7300000 |  | P1 Balance | 0k | P1 Balance | -100k | P1 Balance | -100k | P1 Balance | -200k |
| 9 | 5 | Andrew Merimen `DNF` | 13900000 | 1 | 9 | 6.35 | 1 | 1 | 1 |  | 0 | 200000 | -300000 | 13600000 |  | Driver backup list: |  |  |  |  |  |  |  |
| 10 | 9 | Pascal Wehrlein `DNF` | 6200000 |  | 11 | 6.07 | 3 |  | 1 |  | 0 | 200000 | 900000 | 7100000 |  |  |  |  |  |  |  |  |  |
| 11 | 18 | Samuel William Moon `DNF` | 3000000 |  | 9 | 7.53 | 1 |  |  |  | 0 |  | 0 | 3000000 |  |  |  |  |  |  |  |  |  |
| 12 | 19 | Mick Schumacher `DNF` | 3000000 | 1 | 12 | 6.36 |  | 1 |  |  | 0 |  | -200000 | 2800000 |  |  |  |  |  |  |  |  |  |
| 13 | 15 | Valentino Rossi `DNF` | 4200000 |  | 12 | 7.58 | 1 |  |  |  | 0 |  | -300000 | 3900000 |  |  |  |  |  |  |  |  |  |
| 14 | 13 | Carlos Alonso `DNF` | 5800000 |  | 10 | 8.35 | 1 |  |  |  | 0 |  | -100000 | 5700000 |  |  |  |  |  |  |  |  |  |
| 15 | 11 | Charles Csuz `DNF` | 6200000 |  | 16 | 6.50 | 1 | 1 |  |  | 0 |  | -300000 | 5900000 |  |  |  |  |  |  |  |  |  |
| 16 | 12 | Theo Thomas `DNF` | 7600000 | 1 | 13 | 7.20 | 1 |  |  |  | 0 |  | -1800000 | 5800000 |  |  |  |  |  |  |  |  |  |
| 17 | 16 | Kamui Kobayashi `DNF` | 4900000 |  | 13 | 8.54 |  |  | 1 |  | 0 |  | -1300000 | 3600000 |  |  |  |  |  |  |  |  |  |
| 18 | 14 | Lacy Sixth `DNF` | 10100000 | 3 | 5 | 9.46 |  |  |  |  | 0 |  | -4800000 | 5300000 |  |  |  |  |  |  |  |  |  |
| 19 | 20 | Oliver Bearman `DNF` | 3200000 |  | 17 | 6.85 | 1 |  |  |  | 0 |  | -1000000 | 2200000 |  |  |  |  |  |  |  |  |  |
| 20 | 17 | Elliot Higgins `DNF` | 2900000 |  | 16 | 7.75 | 1 |  |  |  | 0 |  | 400000 | 3300000 |  |  |  |  |  |  |  |  |  |
| 21 | 21 | Jaan Mardenborough `DNF` | 3000000 | 1 | 18 | 7.20 | 1 |  |  |  | 0 |  | -1800000 | 1200000 |  |  |  |  |  |  |  |  |  |
| 22 | 22 | Hoki Hoshi `DNF` | 1000000 | 1 | 15 | 9.25 |  |  |  |  | 0 |  | -600000 | 400000 |  |  |  |  |  |  |  |  |  |
| - | 21 | - `DNF` | 0 |  |  |  |  |  |  |  |  |  |  | 0 |  |  |  |  |  |  |  |  |  |
| - | 22 | - `DNF` | 0 |  |  |  |  |  |  |  |  |  |  | 0 |  |  |  |  |  |  |  |  |  |

### Season 19 — Driver points per race
_sheet rows 28–50_

| Rank: | Driver: | Race 1: | Race 2: | Race 3: | Race 4: | Race 5: | Race 6: | Race 7: | Race 8: | Race 9: | Race 10: | Race 11: | Race 12: | Race 13: | Race 14: | Race 15: | Race 16: | Race 17: | Race 18: | Race 19: | Race 20: | Race 21: | Race 22: | Race 23: | Race 24: | Championship end result: | Fastest lap points: | Penalty points: |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Circuit: | — | Vermilion3 | White Dunes | Butterfly | Mulegé Int. | Badlands | Horizon | Nordbakken | Canyon Giant | Ares | Grand Lluvia | Velocity | Neo-Airen City | Martinhall | Phoenixville | Silverwood | México GP | FA Speedway | Greenstone | Aurora Bay | The Line | Guanajuato | Stellar GP | Mirai RC | Lotus Ring | — | — | — |
| Conditions: | — | Clear | Clear | Clear | Overcast | Storm | Light Rain | Fog | Clear | Clear | Overcast | Gale | Clear / Evening | Clear | Clear | Clear | Clear | Clear | Overcast | Clear | Clear | Clear | Storm | Light Rain | Light Rain | — | — | — |
| 1 | Jodie Higgins | 25 | 8 | 15 | DNF `DNF` | 10 FL | 25 | 18 FL | 25 FL | 10 FL | 25 FL | 4 FL | 25 | - | 25 | - | 18 | 15 | 25 | 18 | 18 | 25 | - | 25 | 12 FL | 378 | 7 |  |
| 2 | Bruno Senna | 18 | 25 FL | 8 | 12 | 2 | DNF `DNF` | DNF `DNF` | 3 | 25 | 10 | 10 | 8 | 6 FL | 2 | 25 | 2 | 12 | - | - | 25 | 15 | 6 | - | 18 | 234 | 2 |  |
| 3 | John Macak | DNF `DNF` | 10 | 25 | 18 | 25 | 10 | 4 | 2 | 5 | 3 | 5 | 6 FL | 2 | 18 FL | 12 | 8 | - | 6 | 10 | 4 FL | 12 | 10 | - | - | 198 | 3 |  |
| 4 | Kimi Antonelli | 4 | 18 | 18 FL | - | - | 15 | - | 15 | 1 | 18 | 12 | - | - | - | - | - | 25 | 12 | - | 12 | - | 8 | 15 | 8 | 182 | 1 |  |
| 5 | Anthon Kubica | 3 FL | 15 | - | 10 FL | 12 | 18 | 25 | - | - | 5 | 25 | - | - | - | - | - | - | - | 3 | - | - | 15 | - | 25 | 158 | 2 |  |
| 6 | Matthew Stevens | - | - | 4 | - | 18 | - | - | - | - | - | 18 | - | 18 | 4 | - | 25 | 18 | 18 | - | - | 10 | 18 | - | 6 | 157 |  |  |
| 7 | Mark Rosberg | 6 | 3 | 6 | 5 | - | DNF `DNF` | 8 | 10 | 15 | 8 | 6 | 18 | 3 | 6 | - | 15 | - | 8 | - | 6 | 18 | - | - | - | 141 |  |  |
| 8 | Chris Brownlee | 15 | - | 10 | 6 | 5 | - | 3 | - | 18 | 12 | - | 15 | - | - | 5 | - | 10 | - | 12 | - | - | 25 | - | - | 136 |  |  |
| 9 | Andrew Merimen | 2 | - | 12 | - | 15 | DNF `DNF` | - | 18 | - | - | - | 12 | 12 | - | 1 | 1 | 8 | 5 | 25 | 8 | - | 12 | 1 | - | 132 |  |  |
| 10 | Pascal Wehrlein | - | - | 5 | 15 | 6 | 5 FL | - | - | - | 4 | - | - | 25 | - | - | - | 5 FL | 10 | - | 15 | 2 FL | 4 | 12 FL | 15 | 127 | 4 |  |
| 11 | Samuel William Moon | - | - | 3 | - | - | 12 | 12 | 1 | 6 | - | - | 1 | 15 | 10 | 8 | 12 | - | 2 | 4 | - | 4 | - | 4 | 5 | 99 |  |  |
| 12 | Mick Schumacher | 12 | - | - | DNF `DNF` | 4 | - | 10 | 8 | 8 | - | - | - | 8 | 3 | - | - | - | - | 6 | - | - | 3 | 18 | 10 | 90 |  |  |
| 13 | Valentino Rossi | - | 2 | - | 4 | - | 6 | 15 | 12 | 2 | - | - | 10 | 10 | 5 | - | - | - | - | - | - | 3 | 5 | - | 3 | 77 |  |  |
| 14 | Carlos Alonso | 5 | - | - | - | 8 | 8 | - | - | - | - | 2 | 5 | 5 | 1 | 15 | 4 | 4 | - | - | 5 | - | 1 | 5 | 4 | 72 |  |  |
| 15 | Charles Csuz | - | 12 | - | - | 1 | - | - | - | - | 6 | 1 | - | - | - | 18 | - | 6 | 15 FL | - | - | - | - | 10 | - | 70 | 1 |  |
| 16 | Theo Thomas | - | 1 | 2 | - | - | - | DNF `DNF` | - | 12 | - | 15 | - | - | 8 | - | 5 | - | 4 | 8 FL | - | 8 | - | 6 | - | 70 | 1 |  |
| 17 | Kamui Kobayashi | - | 4 | - | 25 | - | - | - | - | 4 | 1 | - | 3 | - | - | 4 FL | 3 FL | 2 | - | 1 | 10 | - | - | 8 | - | 67 | 2 |  |
| 18 | Lacy Sixth | 10 | - | 1 | DNF `DNF` | - | DNF `DNF` | 6 | 6 | 3 | 2 | - | 2 | 1 | 12 | 2 | - | 1 | DSQ | - | DNF `DNF` | 6 | 2 FL | 3 | 1 | 59 | 1 |  |
| 19 | Oliver Bearman | - | 6 | - | - | - | - | - | - | - | 15 | 8 | - | 4 | - | - | 10 | - | 3 | - | - | 5 | - | - | - | 51 |  |  |
| 20 | Elliot Higgins | - | - | - | 8 | - | - | 5 | 5 | - | - | - | - | - | 15 | 6 | 6 | - | - | 2 | - | 1 | - | - | - | 48 |  |  |
| 21 | Jaan Mardenborough | - | 5 | - | - | - | - | - | 4 | - | - | - | - | - | - | 10 | - | - | - | 15 | DNF `DNF` | - | - | 2 | - | 36 |  |  |
| 22 | Hoki Hoshi | 8 | - | - | - | 3 | - | - | - | - | - | 3 | 4 | - | - | 3 | - | 3 | - | 5 | DNF `DNF` | - | - | - | 2 | 31 |  |  |
| 21 | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |  |  |
| 22 | - |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |  |  |

### Season 19 — Constructor standings
_sheet rows 52–88_

| Rank: | Team name: | Driver 1 points: | Driver 2 points: | Total points: | Prediction: `DNF` | | Quarter-season standings: | Points: | | Half-season standings: | Points: | | 3Quarter-season standings: | Points: | | Season finale standings: | Points: |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |  | lost media |  |  |  |  |  |  |  |  |  |
| 1 | House Lotus | 378 | 132 | 510 |  | 1 | John Macak | 88 `DNF` | 1 | Jodie Higgins | 196 `DNF` | 1 | Jodie Higgins | 279 `DNF` | 1 | Jodie Higgins | 378 `DNF` |
| 2 | Formula Ferrari | 182 | 198 | 380 |  | 2 | Jodie Higgins | 84 `DNF` | 2 | Bruno Senna | 122 `DNF` | 2 | Bruno Senna | 170 `DNF` | 2 | Bruno Senna | 234 `DNF` |
| 3 | McLaren XR | 234 | 136 | 370 |  | 3 | Bruno Senna | 66 `DNF` | 3 | Anthon Kubica | 115 `DNF` | 3 | John Macak | 161 `DNF` | 3 | John Macak | 198 `DNF` |
| 4 | Renault Sport | 158 | 157 | 315 |  | 4 | Anthon Kubica | 60 `DNF` | 4 | John Macak | 114 `DNF` | 4 | Kimi Antonelli | 139 `DNF` | 4 | Kimi Antonelli | 182 `DNF` |
| 5 | Audi Sport | 127 | 99 | 226 |  | 5 | Kimi Antonelli | 56 `DNF` | 5 | Kimi Antonelli | 102 `DNF` | 5 | Matthew Stevens | 123 `DNF` | 5 | Anthon Kubica | 158 `DNF` |
| 6 | Everest Motorsport | 141 | 48 | 189 |  | 6 | Chris Brownlee | 36 `DNF` | 6 | Mark Rosberg | 85 `DNF` | 6 | Mark Rosberg | 117 `DNF` | 6 | Matthew Stevens | 157 `DNF` |
| 7 | Team Stellaris | 70 | 90 | 160 |  | 7 | Pascal Wehrlein | 32 `DNF` | 7 | Chris Brownlee | 84 `DNF` | 7 | Anthon Kubica | 115 `DNF` | 7 | Mark Rosberg | 141 `DNF` |
| 8 | Nihon Design Yamaha | 77 | 72 | 149 |  | 8 | Andrew Merimen | 29 `DNF` | 8 | Andrew Merimen | 59 `DNF` | 8 | Chris Brownlee | 99 `DNF` | 8 | Chris Brownlee | 136 `DNF` |
| 9 | Honda | 67 | 51 | 118 |  | 9 | Kamui Kobayashi | 29 `DNF` | 9 | Valentino Rossi | 51 `DNF` | 9 | Andrew Merimen | 86 `DNF` | 9 | Andrew Merimen | 132 `DNF` |
| 10 | Aston Martin | 70 | 36 | 106 |  | 10 | Matthew Stevens | 22 `DNF` | 10 | Mick Schumacher | 42 `DNF` | 10 | Samuel William Moon | 82 `DNF` | 10 | Pascal Wehrlein | 127 `DNF` |
| 11 | Jaguar | 59 | 31 | 90 |  | 11 | Carlos Alonso | 21 `DNF` | 11 | Matthew Stevens | 40 `DNF` | 11 | Pascal Wehrlein | 77 `DNF` | 11 | Samuel William Moon | 99 `DNF` |
|  |  |  |  |  |  | 12 | Mark Rosberg | 20 `DNF` | 12 | Kamui Kobayashi | 37 `DNF` | 12 | Valentino Rossi | 66 `DNF` | 12 | Mick Schumacher | 90 `DNF` |
|  |  |  |  |  |  | 13 | Mick Schumacher | 16 `DNF` | 13 | Pascal Wehrlein | 36 `DNF` | 13 | Charles Csuz | 60 `DNF` | 13 | Valentino Rossi | 77 `DNF` |
|  |  |  |  |  |  | 14 | Samuel William Moon | 15 `DNF` | 14 | Samuel William Moon | 35 `DNF` | 14 | Carlos Alonso | 57 `DNF` | 14 | Carlos Alonso | 72 `DNF` |
|  |  |  |  |  |  | 15 | Charles Csuz | 13 `DNF` | 15 | Lacy Sixth | 30 `DNF` | 15 | Mick Schumacher | 53 `DNF` | 15 | Theo Thomas | 70 `DNF` |
|  |  |  |  |  |  | 16 | Valentino Rossi | 12 `DNF` | 16 | Theo Thomas | 30 `DNF` | 16 | Kamui Kobayashi | 48 `DNF` | 16 | Charles Csuz | 70 `DNF` |
|  |  |  |  |  |  | 17 | Lacy Sixth | 11 `DNF` | 17 | Oliver Bearman | 29 `DNF` | 17 | Theo Thomas | 47 `DNF` | 17 | Kamui Kobayashi | 67 `DNF` |
|  |  |  |  |  |  | 18 | Hoki Hoshi | 11 `DNF` | 18 | Carlos Alonso | 28 `DNF` | 18 | Lacy Sixth | 46 `DNF` | 18 | Lacy Sixth | 59 `DNF` |
|  |  |  |  |  |  | 19 | Elliot Higgins | 8 `DNF` | 19 | Charles Csuz | 20 `DNF` | 19 | Oliver Bearman | 46 `DNF` | 19 | Oliver Bearman | 51 `DNF` |
|  |  |  |  |  |  | 20 | Oliver Bearman | 6 `DNF` | 20 | Elliot Higgins | 18 `DNF` | 20 | Elliot Higgins | 45 `DNF` | 20 | Elliot Higgins | 48 `DNF` |
|  |  |  | Prev. season standings: |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  | 1 | Formula Ferrari |  |  | 1 | Formula Ferrari | 144 `DNF` | 1 | House Lotus | 255 `DNF` | 1 | House Lotus | 365 `DNF` | 1 | House Lotus | 510 `DNF` |
|  |  | 2 | House Lotus |  |  | 2 | House Lotus | 113 `DNF` | 2 | Formula Ferrari | 216 `DNF` | 2 | Formula Ferrari | 300 `DNF` | 2 | Formula Ferrari | 380 `DNF` |
|  |  | 3 | McLaren XR |  |  | 3 | McLaren XR | 102 `DNF` | 3 | McLaren XR | 206 `DNF` | 3 | McLaren XR | 269 `DNF` | 3 | McLaren XR | 370 `DNF` |
|  |  | 4 | Everest Motorsport |  |  | 4 | Renault Sport | 82 `DNF` | 4 | Renault Sport | 155 `DNF` | 4 | Renault Sport | 238 `DNF` | 4 | Renault Sport | 315 `DNF` |
|  |  | 5 | Jaguar |  |  | 5 | Audi Sport | 47 `DNF` | 5 | Everest Motorsport | 103 `DNF` | 5 | Everest Motorsport | 162 `DNF` | 5 | Audi Sport | 226 `DNF` |
|  |  | 6 | Yamaha Racing |  |  | 6 | Honda | 35 `DNF` | 6 | Nihon Design Yamaha | 79 `DNF` | 6 | Audi Sport | 159 `DNF` | 6 | Everest Motorsport | 189 `DNF` |
|  |  | 7 | Alpine |  |  | 7 | Nihon Design Yamaha | 33 `DNF` | 7 | Audi Sport | 71 `DNF` | 7 | Nihon Design Yamaha | 123 `DNF` | 7 | Team Stellaris | 160 `DNF` |
|  |  | 8 | Mugen Honda 無限 |  |  | 8 | Team Stellaris | 29 `DNF` | 8 | Honda | 66 `DNF` | 8 | Team Stellaris | 113 `DNF` | 8 | Nihon Design Yamaha | 149 `DNF` |
|  |  | 9 | NEOM Audi Sport |  |  | 9 | Everest Motorsport | 28 `DNF` | 9 | Team Stellaris | 62 `DNF` | 9 | Honda | 94 `DNF` | 9 | Honda | 118 `DNF` |
|  |  | 10 | Aston Martin RedBull Racing |  |  | 10 | Jaguar | 22 `DNF` | 10 | Jaguar | 48 `DNF` | 10 | Jaguar | 70 `DNF` | 10 | Aston Martin | 106 `DNF` |
|  |  | 11 | - |  |  | 11 | Aston Martin | 8 `DNF` | 11 | Aston Martin | 39 `DNF` | 11 | Aston Martin | 66 `DNF` | 11 | Jaguar | 90 `DNF` |

### Season 19 — Additional data
_sheet rows 92–103_

| D | E |
|---|---|
|  | Prev. season standings: |
| 1 | Formula Ferrari |
| 2 | House Lotus |
| 3 | McLaren XR |
| 4 | Everest Motorsport |
| 5 | Jaguar |
| 6 | Yamaha Racing |
| 7 | Alpine |
| 8 | Mugen Honda 無限 |
| 9 | NEOM Audi Sport |
| 10 | Aston Martin RedBull Racing |
| 11 | - |

---

# Part VI — Team histories

_Full narratives and per-team-per-season records, verbatim from the teams history document. Headings have been demoted one level to sit correctly under this part._

## Formula X Standalone teams:

- Formula Ferrari (before Ferrari)

- McLaren XRace (before McLaren, McLaren FXRT)

- Everest Motorsport

- House Lotus (before Lotus Formula X)

- Team Stellaris (before Stellaris, Stellaris Racing, Stellaris GPRT)

- Vanwall Racing

- Velocity Racing

- Cyclone Fox Motorsport (alt. names: NEOM Cyclone Fox Motorsport, NEOM Motorsport: Cyclone Fox, Cyclone Fox Cadillac)

- RedBull Racing

- Aston Martin Racing (before Aston Martin Redbull Racing)

- Team Mugen (later Mugen Lexus/Honda)

- Honda

- Endstone Automotive

- Racing Endstone Renault Automotive (also known as Racing E.R.A. “Era”)

- Alpine

- Renault Sport

- Blaze Point

- Jaguar

- Alpha Tauri

- Pulse X

- VW I.D. Racing Team

- Mercedes-Benz Autosport

- Toyota (later known as Toyota BMW Motorsports)

- Raven Racing

- Audi Sport (alt. name: NEOM Audi Sport)

- Nihon Design Yamaha (before Yamaha Racing)

## Formula S Standalone teams:

- Nissan Nismo (before Nissan)

- Quadra

- Apollo GP

- Team Lotus

- Team 6Sense

- Audi Sport

- Ghost Team Koenigsegg (before Koenigsegg Ghost FS)

- Renault

- Toyota GR Racing

- Raven Racing

- Alpha Romeo

- Velocity Koenigsegg

- Hoonigan

- RedBull Racing

- Reeves ARCH Racing

- McLaren FSRT (before McLaren)

- Onyx Competition

- CycloneFox Team

- Yamaha Racing

- Williams

- Ferrari

- Team Cyan

- Dark Ravens

- Magma Genesis

- Blaze Point

- Waveform+ Racing

- Monster AMG Racing

- YonTenRei

- Everest Motorsport

- SabreTxch Motorsport Movements

- AlphaTauri

- Mercedes-AMG

- Rayfield

- Raikönnen Corse

- Volkermann

- SoleStar

- Porsche RennSport Design

- Silvæ Racing

- 47 Samurai Team - 四十七士

- Tenkai Zero Racing

- Sträthorn

- Vanwall Racing

## Formula X teams' history:

### Formula Ferrari

(previously participated under the name: Ferrari)

In the turbulent, high-stakes ecosystem of Formula X—where teams fracture, rebrand, bankrupt, and vanish overnight—one entity has remained an immovable object. From the inaugural V8 races of Season 1 to the limitless extremes of the GEN 4 Evo and the blown-turbo V12s of today, Ferrari has never packed up its garage. Operating simply as "Ferrari" in the early days before their definitive Season 5 rebranding to "Formula Ferrari," the Maranello squad is the oldest continuous team in the sport, the benchmark of prestige, and the undisputed king of the Crown Championships.

To understand Formula X is to understand Ferrari. Their story is not one of overnight dominance, but of relentless, grinding evolution, punctuated by eras of absolute supremacy.

#### **The Foundation and the V8 Struggle (S1–S4)**

Under the early leadership of CEO Charles Ascari, Ferrari was a respected but ultimately mid-tier contender. During the opening four seasons of the V8 era, the grid was dictated by the likes of CycloneFox and McLaren. Ferrari relied on the steady, dependable pairing of Natalie Cruz and Samuel Frinz. Frinz, in particular, became the early soul of the team. Driving for Ferrari for a staggering ten seasons, Frinz carved out a reputation as the ultimate company man—a driver who could drag a midfield car into the points and occasionally onto the podium. Yet, despite their consistency, the ultimate prize eluded them. The team needed a spark.

#### **The Riccu Renaissance (S5–S12)**

That spark arrived in Season 5 alongside a wave of V12 engines and a fresh team moniker. Mateo Riccu, returning from a brief retirement, walked through the doors of Maranello and altered the trajectory of the franchise forever.

With Antonio Giovinazzi at the helm as CEO, Ferrari began a methodical ascent. Their first major breakthrough arrived in Season 6 when the team finally captured their maiden World Constructors' Championship. But it was the gruelling 30-race marathon of Season 7 that delivered their ultimate proof of concept: Riccu claimed his first World Drivers' Championship in dominant fashion, dragging Formula Ferrari to a successful Constructors' defence and securing their first "Crown."

Ferrari’s appetite was only growing. Season 10 brought their second Crown, confirmed after a historical reevaluation rightfully awarded Riccu his second title. By Season 12, Ferrari had evolved from a great team into an unstoppable juggernaut. In a masterstroke of driver market manipulation, they paired Riccu with his long-time rival, the legendary Jodie Higgins. The result was devastating. Riccu secured his fourth World Championship, equaling Higgins' all-time record, while the team claimed their third Crown in an unprecedented 1-2 championship finish. With Gianpierro Lambiasse architecting the cars from the pit wall, Ferrari’s Season 12 campaign remains one of the most terrifyingly perfect seasons in motorsport history.

#### **The Changing of the Guard (S14–S18)**

No dynasty lasts forever without reinvention. As Riccu eventually stepped away with 100 podiums and an immortalised legacy, Ferrari proved they were bigger than any single driver. The transition was seamless. Higgins took the mantle of lead driver, and in Season 14, the team signed a rookie prodigy who would define their next era: Kimi Antonelli.

The later seasons tested Ferrari’s resilience as grid parity increased and rivals launched fierce counter-offensives. In Season 17, Ferrari brought in double-world-champion John Macak to stabilise the lineup alongside Antonelli. However, at the end of that same season, the paddock was shocked by the departure of legendary engineer Gianpierro Lambiasse. Critics wondered if the crimson pillar was finally beginning to crack.

The response was swift and brutal. Hiring Andréas de Tomassi as Technical Director, Ferrari launched into Season 18 with a vengeance. In a season defined by unpredictable value crashes, Antonelli put on a masterclass, overcoming Higgins (now at House Lotus) in the final rounds to claim his first World Drivers' Championship. Bolstered by Macak's veteran consistency, Ferrari secured their 5th Constructors' title and their 4th Crown Championship.

#### **The Kingmaker Quirk**

A fascinating piece of paddock trivia is Maranello’s reputation as a "kingmaker" rather than a refuge for established royalty. Ferrari builds new champions—drivers like Mateo Riccu and Kimi Antonelli, who both secured their maiden titles in red. However, they rarely crown existing ones. Legendary champions who transferred to Ferrari later in their careers, such as Jodie Higgins and John Macak, have historically failed to capture another Drivers' title during their Maranello tenure. Instead, these veterans inevitably evolve into foundational pillars, securing crucial points for the Constructors' Championships while the younger prodigies take the individual glory.

#### **The Legacy**

Today, Formula Ferrari is not just a racing team; it is an institution. While rivals like Stellaris have died and been revived, and giants like Vanwall have collapsed under financial ruin, Ferrari’s garage has never gone dark. They are the standard-bearers—the team that survived the V8s, mastered the V12s, and broke the records. In Formula X, you can win races with anyone, but you only become a legend when you win in red.

#### Ferrari - Season 1 - 5th in WCC:

- Team CEO: 

- Charles Ascari

- Head of Engineering: 

- Claudio Lombardi

- Drivers:

- Natalie Cruz, Samuel Frinz

- Engine supplier: 

- Ferrari (factory support)

- Engine model: 

- Flare Drive1

- Car model name:

- FFX1

- Wins scored:

- 1

- Podiums scored:

- 2

- Points scored:

- 194

#### Ferrari - Season 2 - 9th in WCC:

- Team CEO: 

- Charles Ascari

- Head of Engineering: 

- Claudio Lombardi

- Drivers:

- Natalie Cruz, Samuel Frinz

- Engine supplier: 

- Ferrari (factory support)

- Engine model: 

- Flare Drive2

- Car model name:

- FFX2

- Wins scored:

- 1

- Podiums scored:

- 3

- Points scored:

- 114

#### Ferrari - Season 3 - 4th in WCC:

- Team CEO: 

- Charles Ascari

- Head of Engineering: 

- Claudio Lombardi

- Drivers:

- Natalie Cruz, Samuel Frinz

- Engine supplier: 

- Ferrari (factory support)

- Engine model: 

- Flare Drive3

- Car model name:

- FFX3

- Wins scored:

- 3

- Podiums scored:

- 5

- Points scored:

- 232

#### Ferrari - Season 4 - 7th in WCC:

- Team CEO: 

- Charles Ascari

- Head of Engineering: 

- Claudio Lombardi

- Drivers:

- Natalie Cruz, Samuel Frinz

- Engine supplier: 

- Ferrari (factory support)

- Engine model: 

- Flare Drive4

- Car model name:

- FFX4

- Wins scored:

- 1

- Podiums scored:

- 3

- Points scored:

- 164

#### Formula Ferrari - Season 5 - 8th in WCC:

- Team CEO: 

- Antonio Giovinazzi

- Head of Engineering: 

- Claudio Lombardi

- Drivers:

- Natalie Cruz, Mateo Riccu

- Engine supplier: 

- Ferrari (factory support)

- Engine model: 

- FlareEvo1

- Car model name:

- FFXevo1

- Wins scored:

- 1

- Podiums scored:

- 4

- Points scored:

- 147

#### Formula Ferrari - Season 6 - 1st in WCC:

- Team CEO: 

- Antonio Giovinazzi

- Head of Engineering: 

- Gianpiero Lambiasse

- Drivers:

- Mateo Riccu, Samuel Frinz

- Engine supplier: 

- Ferrari (factory support)

- Engine model: 

- FlareEvo2

- Car model name:

- FFXevo2

- Wins scored:

- 5

- Podiums scored:

- 18

- Points scored:

- 495

#### Formula Ferrari - Season 7 - 1st in WCC:

- Team CEO: 

- Antonio Giovinazzi

- Head of Engineering: 

- Gianpiero Lambiasse

- Drivers:

- Mateo Riccu, Samuel Frinz

- Engine supplier: 

- Ferrari (factory support)

- Engine model: 

- FlareEvo3

- Car model name:

- FFXevo3

- Wins scored:

- 18

- Podiums scored:

- 27

- Points scored:

- 753

#### Formula Ferrari - Season 8 - 2nd in WCC:

- Team CEO: 

- Antonio Giovinazzi

- Head of Engineering: 

- Gianpiero Lambiasse

- Drivers:

- Mateo Riccu, Samuel Frinz

- Engine supplier: 

- Ferrari (factory support)

- Engine model: 

- Flare2Evo1

- Car model name:

- FFXE1

- Wins scored:

- 3

- Podiums scored:

- 14

- Points scored:

- 353

#### Formula Ferrari - Season 9 - 4th in WCC:

- Team CEO: 

- Antonio Giovinazzi

- Head of Engineering: 

- Gianpiero Lambiasse

- Drivers:

- Mateo Riccu, Samuel Frinz

- Engine supplier: 

- Ferrari (factory support)

- Engine model: 

- Flare2Evo2

- Car model name:

- FFXE2

- Wins scored:

- 3

- Podiums scored:

- 8

- Points scored:

- 307

#### Formula Ferrari - Season 10 - 1st in WCC:

- Team CEO: 

- Antonio Giovinazzi

- Head of Engineering: 

- Gianpiero Lambiasse

- Drivers:

- Mateo Riccu, Samuel Frinz

- Engine supplier: 

- Ferrari (factory support)

- Engine model: 

- Flare2Evo3+

- Car model name:

- FFXE3

- Wins scored:

- 8

- Podiums scored:

- 15

- Points scored:

- 444

#### Formula Ferrari - Season 11 - 2nd in WCC:

- Team CEO: 

- Antonio Giovinazzi

- Head of Engineering: 

- Gianpiero Lambiasse

- Drivers:

- Mateo Riccu, Samuel Frinz

- Engine supplier: 

- Ferrari (factory support)

- Engine model: 

- Flare2Evo4+

- Car model name:

- FFXE4

- Wins scored:

- 3

- Podiums scored:

- 18

- Points scored:

- -

#### Formula Ferrari - Season 12 - 1st in WCC:

- Team CEO: 

- Antonio Giovinazzi

- Head of Engineering: 

- Gianpiero Lambiasse

- Drivers:

- Mateo Riccu, Jodie Higgins

- Engine supplier: 

- Ferrari (factory support)

- Engine model: 

- NexxtDrive1

- Car model name:

- FFXE5

- Wins scored:

- 7

- Podiums scored:

- 16

- Points scored:

- -

#### Formula Ferrari - Season 13 - 4th in WCC:

- Team CEO: 

- Antonio Giovinazzi

- Head of Engineering: 

- Gianpiero Lambiasse

- Drivers:

- Mateo Riccu, Jodie Higgins

- Engine supplier: 

- Ferrari (factory support)

- Engine model: 

- NexxtDrive2

- Car model name:

- FFXE6

- Wins scored:

- 3

- Podiums scored:

- 7

- Points scored:

- -

#### Formula Ferrari - Season 14 - 4th in WCC:

- Team CEO: 

- Antonio Giovinazzi

- Head of Engineering: 

- Gianpiero Lambiasse

- Drivers:

- Jodie Higgins, Kimi Antonelli

- Engine supplier: 

- Ferrari (factory support)

- Engine model: 

- NexxtDrive3

- Car model name:

- FFXE7

- Wins scored:

- 2

- Podiums scored:

- 9

- Points scored:

- -

#### Formula Ferrari - Season 15 - 3rd in WCC:

- Team CEO: 

- Antonio Giovinazzi

- Head of Engineering: 

- Gianpiero Lambiasse

- Drivers:

- Jodie Higgins, Kimi Antonelli

- Engine supplier: 

- Ferrari (factory support)

- Engine model: 

- NexxtDrive4

- Car model name:

- FFXE8

- Wins scored:

- 3

- Podiums scored:

- 10

- Points scored:

- -

#### Formula Ferrari - Season 16 - 3rd in WCC:

- Team CEO: 

- Antonio Giovinazzi

- Head of Engineering: 

- Gianpiero Lambiasse

- Drivers:

- Kimi Antonelli, Jodie Higgins

- Engine supplier: 

- Ferrari (factory support)

- Engine model: 

- ND5-Saturn

- Car model name:

- FFXE “FlameGod”

- Wins scored:

- 4

- Podiums scored:

- 9

- Points scored:

- -

#### Formula Ferrari - Season 17 - 4th in WCC:

- Team CEO: 

- Antonio Giovinazzi

- Head of Engineering: 

- Gianpiero Lambiasse

- Drivers:

- Kimi Antonelli, John Macak

- Engine supplier: 

- Ferrari (factory support)

- Engine model: 

- ND6-Saturn

- Car model name:

- FF-17

- Wins scored:

- 1

- Podiums scored:

- 8

- Points scored:

- -

#### Formula Ferrari - Season 18 - 1st in WCC:

- Team CEO: 

- Antonio Giovinazzi

- Head of Engineering: 

- Andréas De Tomassi

- Drivers:

- Kimi Antonelli, John Macak

- Engine supplier: 

- Ferrari (factory support)

- Engine model: 

- ND7-Saturn

- Car model name:

- FF-18

- Wins scored:

- 4

- Podiums scored:

- 15

- Points scored:

- -

#### Formula Ferrari - Season 19 - 2nd in WCC:

- Team CEO: 

- Mateo Riccu

- Head of Engineering: 

- Andréas De Tomassi

- Drivers:

- Kimi Antonelli, John Macak

- Engine supplier: 

- Ferrari (factory support)

- Engine model: 

- ND8-Saturn

- Car model name:

- FF-19

- Wins scored:

- 3

- Podiums scored:

- 11

- Points scored:

- 380
#### Formula Ferrari - Season 20 - XX in WCC:

- Team CEO: 

- Mateo Riccu

- Head of Engineering: 

- Andréas De Tomassi

- Drivers:

- Kimi Antonelli, John Macak???

- Engine supplier: 

- Ferrari (factory support)

- Engine model: 

- ND9-Saturn

- Car model name:

- FF-20

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

### House Lotus

(previously participated under the name Lotus Formula X)

Returning to the grid in Season 8 as "Lotus Formula X" before evolving into the revitalised "House Lotus" in Season 18, the British marque’s history is a turbulent saga of engineering genius, political chaos, and spectacular triumphs. In the high-stakes ecosystem of Formula X, they are the ultimate disrupters of the establishment.

#### **The Brawn Era and the Zenith (S8–S15)**

Directed by the legendary Ross Brawn, Lotus Formula X made its highly anticipated return as a full factory outfit in Season 8. The initial campaigns were methodical building phases, highlighted by Andrea Ivanicova securing the team's maiden podium. It quickly became apparent that Lotus was not just there to make up the numbers. Season 10 brought immense heartbreak when a devastating post-race disqualification at the Lotus Grand Prix stripped Ivanicova of the World Drivers’ Championship, but the controversy only fueled the factory's fire.

The absolute zenith of this era arrived in Season 13. Armed with an aggressively developed chassis and a powerhouse driver pairing of Ivanicova and the legendary Samuel Dan, Lotus executed a masterclass campaign. Dan claimed his second career Drivers’ Championship, and the duo secured Lotus’s first World Constructors’ Championship with a dominant 1-2 finish in the standings.

This period was defined by Lotus’s ruthless technical ingenuity. They famously exploited the open gearbox regulations of the GEN 4 era (S12–S16) with their unorthodox 4-gear Type-05–08 concept, and in Season 15, they rolled out a completely redesigned, bespoke engine with a revolutionary construction that gave the Lotus a terrifyingly distinct howl on the track.

#### **The Shadow Powerhouse Quirk**

A fascinating piece of paddock lore is that long before their Season 8 works team revival, the "Lotus" name was already shaping the history of Formula X from the shadows. During the GEN 1 V8 era, Lotus operated strictly as an engine supplier. Most notably, they powered Raven Racing during Season 3. While the media spotlight was fixated on the rivalry between Stellaris and McLaren, it was the raw, reliable power of the Lotus V8 that allowed Raven Racing to punch well above their weight, ultimately securing a brilliant 3rd place in the World Constructors' Championship that year.

#### **Internal Chaos and the Masotti Rebirth (S16–S18+)**

No team pushes the limits of engineering without eventually fracturing. By Season 16, internal politics and developmental friction at the factory had reached a boiling point. Ross Brawn, the architect of their success, departed at the end of the year, famously citing an inability to work within the mounting "internal chaos." Subsequent management under CEO David Palmer and Technical Director Ricciardo Serra failed to steady the ship, and the team slipped backwards despite having heavyweights like Mark Gemers and Jodie Higgins behind the wheel.

But Lotus is a phoenix. Season 18 saw the arrival of Martin Masotti as CEO, who executed one of the most radical overhauls in grid history. Rebranding the entity to "House Lotus," Masotti made the unthinkable but necessary decision to end the in-house Lotus Engine program entirely, striking a deal to bring Cosworth power back to Formula X.

Masotti then masterminded a paddock reunion of epic proportions: poaching legendary engineer Adrian Newey from Aston Martin RedBull to pair with his former championship-winning driver, Jodie Higgins. The gamble worked brilliantly. House Lotus immediately surged back to the front of the grid, claiming race wins, surpassing the 100-podium milestone, and proving that the British team's heart still beats with championship pedigree.

#### **The Legacy**

Today, House Lotus represents the romantic, mad-scientist spirit of Formula X. They are a team that will push the regulations to the breaking point, build magnificent machines, collapse under the weight of their own ambition, and rise again to dismantle the established order.

#### Lotus Formula X - Season 8 - 4th in WCC:

- Team CEO: 

- Ross Brown

- Head of Engineering: 

- Ross Brown

- Drivers:

- Andrea Ivanicova, Karim Ali

- Engine supplier: 

- Lotus  (factory support)

- Engine model: 

- Eyra1

- Car model name:

- Type-01

- Wins scored:

- 4

- Podiums scored:

- 9

- Points scored:

- -

#### Lotus Formula X - Season 9 - 3rd in WCC:

- Team CEO: 

- Ross Brown

- Head of Engineering: 

- Ross Brown

- Drivers:

- Andrea Ivanicova, Karim Ali

- Engine supplier: 

- Lotus  (factory support)

- Engine model: 

- Eyra2

- Car model name:

- Type-02

- Wins scored:

- 5

- Podiums scored:

- 11

- Points scored:

- -

#### Lotus Formula X - Season 10 - 2nd in WCC:

- Team CEO: 

- Ross Brown

- Head of Engineering: 

- Ross Brown

- Drivers:

- Andrea Ivanicova, Samuel Dan

- Engine supplier: 

- Lotus  (factory support)

- Engine model: 

- Eyra3

- Car model name:

- Type-03

- Wins scored:

- 7

- Podiums scored:

- 14

- Points scored:

- -

#### Lotus Formula X - Season 11 - 6th in WCC:

- Team CEO: 

- Ross Brown

- Head of Engineering: 

- Ross Brown

- Drivers:

- Andrea Ivanicova, Samuel Dan

- Engine supplier: 

- Lotus  (factory support)

- Engine model: 

- Nyra

- Car model name:

- Type-04

- Wins scored:

- 1

- Podiums scored:

- 5

- Points scored:

- -

#### Lotus Formula X - Season 12 - 2nd in WCC:

- Team CEO: 

- Ross Brown

- Head of Engineering: 

- Ross Brown

- Drivers:

- Andrea Ivanicova, Samuel Dan

- Engine supplier: 

- Lotus  (factory support)

- Engine model: 

- Lyre

- Car model name:

- Type-05

- Wins scored:

- 4

- Podiums scored:

- 12

- Points scored:

- -

#### Lotus Formula X - Season 13 - 1st in WCC:

- Team CEO: 

- Ross Brown

- Head of Engineering: 

- Ross Brown

- Drivers:

- Andrea Ivanicova, Samuel Dan

- Engine supplier: 

- Lotus  (factory support)

- Engine model: 

- Lyre-X

- Car model name:

- Type-06

- Wins scored:

- 9

- Podiums scored:

- 15

- Points scored:

- -

#### Lotus Formula X - Season 14 - 3rd in WCC:

- Team CEO: 

- Ross Brown

- Head of Engineering: 

- Ross Brown

- Drivers:

- Andrea Ivanicova, Samuel Dan

- Engine supplier: 

- Lotus  (factory support)

- Engine model: 

- Lyre-X2

- Car model name:

- Type-07

- Wins scored:

- 4

- Podiums scored:

- 15

- Points scored:

- -

#### Lotus Formula X - Season 15 - 2nd in WCC:

- Team CEO: 

- Ross Brown

- Head of Engineering: 

- Ross Brown

- Drivers:

- Andrea Ivanicova, Samuel Dan

- Engine supplier: 

- Lotus  (factory support)

- Engine model: 

- Onrey

- Car model name:

- Type-08

- Wins scored:

- 2

- Podiums scored:

- 11

- Points scored:

- -

#### Lotus Formula X - Season 16 - 11th in WCC:

- Team CEO: 

- Ross Brown

- Head of Engineering: 

- Ricciardo Serra

- Drivers:

- Mark Gemers, Hoki Hoshi

- Engine supplier: 

- Lotus  (factory support)

- Engine model: 

- Aurey

- Car model name:

- Type-09

- Wins scored:

- 1

- Podiums scored:

- 2

- Points scored:

- -

#### Lotus Formula X - Season 17 - 10th in WCC:

- Team CEO: 

- David Palmer

- Head of Engineering: 

- Ricciardo Serra

- Drivers:

- Mark Gemers, Jodie Higgins

- Engine supplier: 

- Lotus  (factory support)

- Engine model: 

- Wyrton

- Car model name:

- Type-10

- Wins scored:

- 0

- Podiums scored:

- 2

- Points scored:

- -

#### House Lotus - Season 18 - 2nd in WCC:

- Team CEO: 

- Martin Masotti

- Head of Engineering: 

- Adrian Newey

- Drivers:

- Jodie Higgins, Mark Gemers

- Engine supplier: 

- Cosworth

- Engine model: 

- CERSa

- Car model name:

- LOTUS-18A

- Wins scored:

- 6

- Podiums scored:

- 12

- Points scored:

- -

#### House Lotus - Season 19 - 1st in WCC:

- Team CEO: 

- Martin Masotti

- Head of Engineering: 

- Adrian Newey

- Drivers:

- Jodie Higgins, Andrew Merimen

- Engine supplier: 

- Cosworth

- Engine model: 

- CERSb

- Car model name:

- 18B

- Wins scored:

- 10

- Podiums scored:

- 18

- Points scored:

- 510
#### House Lotus - Season 20 - XX in WCC:

- Team CEO: 

- Martin Masotti

- Head of Engineering: 

- Adrian Newey

- Drivers:

- Jodie Higgins, Andrew Merimen???

- Engine supplier: 

- Cosworth

- Engine model: 

- CERSc

- Car model name:

- LOTUS-18C

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

### McLaren XRace

(previously participated under the name McLaren, McLaren Formula X Racing Team [or McLaren FXRT for short])

Present on the grid since the inaugural Season 1, the British squad has undergone several evolutions—from the classic "McLaren" to "McLaren FXRT" in Season 6, and finally to the streamlined "McLaren XRace" under modern management. Through every era, McLaren has been defined by dizzying highs, catastrophic financial lows, and the creation of the most terrifyingly dominant era in the sport's history.

#### **The Rookie Miracle and the Financial Abyss (S1–S10)**

During the early V8 era under CEO Ron Dennis, McLaren established themselves as fierce front-runners, primarily propelled by the raw talent of Matthew Stevens and Mark Gemers. In Season 3, the paddock was stunned when Gemers achieved the unthinkable: winning the Formula X World Drivers' Championship as a rookie.

Despite Gemers securing another miraculous, luck-driven Drivers' Championship in Season 9, the team behind the scenes was bleeding. By Season 10, under Zak Brown’s leadership, McLaren FXRT hit rock bottom financially. Down to their last €2 million, the team was on the absolute brink of bankruptcy and collapse. They took a massive, existential gamble by re-signing Gemers to an expensive contract, hoping pure pace could save the factory.

#### **The Double Crown Dynasty (S14–S16)**

That gamble eventually paved the way for the greatest renaissance in Formula X history. The turning point was the arrival of veteran driver John Macak, who had previously lost the Season 2 WDC by a devastating 4 points. Partnered with the fiercely fast Darius Kucej, McLaren constructed a juggernaut for the GEN 4 Max-Spec V12 era.

Season 14 was the realization of a decade-long dream. Macak finally captured his elusive World Drivers' Championship, and McLaren proudly claimed their first World Constructors' Championship, securing the Crown.

But Season 15 is where McLaren entered the realm of the gods. Macak went on a historic rampage, putting together an all-time record streak of 10 consecutive race wins and racking up Super Wins with frightening regularity. Alongside Kucej, who was busy shattering V8-era lap records that had stood for 12 seasons, Macak secured his second consecutive WDC, and McLaren FXRT won back-to-back Crown Championships. They were so utterly dominant that the paddock began tracking whether a team could break the mythical 600-point barrier in a standard-length season.

#### **The Stella Rebrand (S17–S18+)**

The era of Macak gave way to the crowning of Kucej, who won the highly contested Season 17 WDC before immediately announcing his retirement from the sport. This marked the end of a golden chapter. Zak Brown stepped down as CEO, handing the reins to Andrea Stella.

Stella embraced sweeping changes for Season 18. He rebranded the team to "McLaren XRace" (or McLaren XR), orchestrated a switch to Mercedes power units, and built a completely new lineup featuring veteran Chris Brownlee and the pardoned Joe Leech. Far from a rebuilding slump, the new identity worked immediately; Brownlee seized the championship lead early in the season and scored his first-ever Super Win, proving the papaya cars still retained their lethal edge.

#### **The Brink-to-Crown Quirk**

A fascinating piece of McLaren’s lore is their status as the ultimate "all-or-nothing" survivor. While other massive teams like Velocity/Vanwall collapsed under the weight of their own debts and were forced out of the sport, McLaren stared directly into the financial abyss in Season 10 and survived. What makes their story uniquely spectacular is the turnaround: exactly four seasons after being €2 million away from total bankruptcy and paddock extinction, they were hoisting the back-to-back Crown Championships and obliterating the grid’s scoring records.

#### **The Legacy**

Today, McLaren XRace stands as the grid’s benchmark for peak dominance. They were the second team in history to reach 100 podiums, the architects of the back-to-back Crown, and the home of legendary champions like Gemers, Macak, and Kucej. In Formula X, you might out-qualify a McLaren on a given weekend, but when the papaya machine catches momentum, it will inevitably crush the rest of the field.

#### McLaren - Season 1 - 3rd in WCC:

- Team CEO: 

- Ron Dennis

- Head of Engineering: 

- Mika Häkkinen

- Drivers:

- Samuel Kollar, Matthew Stevens

- Engine supplier: 

- McLaren (factory support)

- Engine model: 

- V8GT1

- Car model name:

- MCL1

- Wins scored:

- 1

- Podiums scored:

- 5

- Points scored:

- -

#### McLaren - Season 2 - 8th in WCC:

- Team CEO: 

- Ron Dennis

- Head of Engineering: 

- Mika Häkkinen

- Drivers:

- Samuel Kollar, Matthew Stevens

- Engine supplier: 

- McLaren (factory support)

- Engine model: 

- V8GT2

- Car model name:

- MCL2

- Wins scored:

- 2

- Podiums scored:

- 4

- Points scored:

- -

#### McLaren - Season 3 - 2nd in WCC:

- Team CEO: 

- Ron Dennis

- Head of Engineering: 

- Mika Häkkinen

- Drivers:

- Matthew Stevens, Mark Gemers

- Engine supplier: 

- McLaren (factory support)

- Engine model: 

- V8GT3

- Car model name:

- MCL3

- Wins scored:

- 4

- Podiums scored:

- 13

- Points scored:

- -

#### McLaren - Season 4 - 2nd in WCC:

- Team CEO: 

- Ron Dennis

- Head of Engineering: 

- Mika Häkkinen

- Drivers:

- Mark Gemers, Matthew Stevens

- Engine supplier: 

- McLaren (factory support)

- Engine model: 

- V8GT4

- Car model name:

- MCL4

- Wins scored:

- 2

- Podiums scored:

- 8

- Points scored:

- -

#### McLaren - Season 5 - 3rd in WCC:

- Team CEO: 

- Ron Dennis

- Head of Engineering: 

- Mika Häkkinen

- Drivers:

- Mark Gemers, Matthew Stevens

- Engine supplier: 

- McLaren (factory support)

- Engine model: 

- V12GT1

- Car model name:

- MCL5

- Wins scored:

- 4

- Podiums scored:

- 10

- Points scored:

- -

#### McLaren FXRT - Season 6 - 3rd in WCC:

- Team CEO: 

- Ron Dennis

- Head of Engineering: 

- Mika Häkkinen

- Drivers:

- Mark Gemers, Matthew Stevens

- Engine supplier: 

- McLaren (factory support)

- Engine model: 

- V12GT2

- Car model name:

- MCL6

- Wins scored:

- 5

- Podiums scored:

- 11

- Points scored:

- -

#### McLaren FXRT - Season 7 - 5th in WCC:

- Team CEO: 

- Zak Brown

- Head of Engineering: 

- Mika Häkkinen

- Drivers:

- Mark Gemers, Matthew Stevens

- Engine supplier: 

- McLaren (factory support)

- Engine model: 

- V12GT3

- Car model name:

- MCL7

- Wins scored:

- 2

- Podiums scored:

- 9

- Points scored:

- -

#### McLaren FXRT - Season 8 - 5th in WCC:

- Team CEO: 

- Zak Brown

- Head of Engineering: 

- Mika Häkkinen

- Drivers:

- Mark Gemers, John Macak

- Engine supplier: 

- McLaren (factory support)

- Engine model: 

- ML12-TT1

- Car model name:

- MCL8

- Wins scored:

- 1

- Podiums scored:

- 8

- Points scored:

- -

#### McLaren FXRT - Season 9 - 5th in WCC:

- Team CEO: 

- Zak Brown

- Head of Engineering: 

- Mika Häkkinen

- Drivers:

- Mark Gemers, John Macak

- Engine supplier: 

- McLaren (factory support)

- Engine model: 

- ML12-TT2

- Car model name:

- MCL9

- Wins scored:

- 4

- Podiums scored:

- 9

- Points scored:

- -

#### McLaren FXRT - Season 10 - 3rd in WCC:

- Team CEO: 

- Zak Brown

- Head of Engineering: 

- Ian L’Rannt

- Drivers:

- Mark Gemers, John Macak

- Engine supplier: 

- McLaren (factory support)

- Engine model: 

- ML-12ATBS1

- Car model name:

- MCL10

- Wins scored:

- 4

- Podiums scored:

- 11

- Points scored:

- -

#### McLaren FXRT - Season 11 - 3rd in WCC:

- Team CEO: 

- Zak Brown

- Head of Engineering: 

- Ian L’Rannt

- Drivers:

- Mark Gemers, John Macak

- Engine supplier: 

- McLaren (factory support)

- Engine model: 

- ML-12ATBS2

- Car model name:

- MCL11

- Wins scored:

- 2

- Podiums scored:

- 5

- Points scored:

- -

#### McLaren FXRT - Season 12 - 3rd in WCC:

- Team CEO: 

- Zak Brown

- Head of Engineering: 

- Ian L’Rannt

- Drivers:

- Mark Gemers, John Macak

- Engine supplier: 

- McLaren (factory support)

- Engine model: 

- ML-12.1 Max

- Car model name:

- MCL12

- Wins scored:

- 3

- Podiums scored:

- 11

- Points scored:

- -

#### McLaren FXRT - Season 13 - 3rd in WCC:

- Team CEO: 

- Zak Brown

- Head of Engineering: 

- Ian L’Rannt

- Drivers:

- John Macak, Joe Leech

- Engine supplier: 

- McLaren (factory support)

- Engine model: 

- ML-12.2 Max

- Car model name:

- MCL13

- Wins scored:

- 3

- Podiums scored:

- 13

- Points scored:

- -

#### McLaren FXRT - Season 14 - 1st in WCC:

- Team CEO: 

- Zak Brown

- Head of Engineering: 

- Ian L’Rannt

- Drivers:

- John Macak, Darius Kucej

- Engine supplier: 

- McLaren (factory support)

- Engine model: 

- ML-12.3 Max

- Car model name:

- MCL14

- Wins scored:

- 8

- Podiums scored:

- 15

- Points scored:

- -

#### McLaren FXRT - Season 15 - 1st in WCC:

- Team CEO: 

- Zak Brown

- Head of Engineering: 

- Ian L’Rannt

- Drivers:

- John Macak, Darius Kucej

- Engine supplier: 

- McLaren (factory support)

- Engine model: 

- ML-12.4 Max

- Car model name:

- MCL15

- Wins scored:

- 15

- Podiums scored:

- 23

- Points scored:

- -

#### McLaren FXRT - Season 16 - 2nd in WCC:

- Team CEO: 

- Zak Brown

- Head of Engineering: 

- Ian L’Rannt

- Drivers:

- John Macak, Darius Kucej

- Engine supplier: 

- McLaren (factory support)

- Engine model: 

- MLE-12C-S1600M

- Car model name:

- MCL16

- Wins scored:

- 3

- Podiums scored:

- 14

- Points scored:

- -

#### McLaren FXRT - Season 17 - 2nd in WCC:

- Team CEO: 

- Zak Brown

- Head of Engineering: 

- Ian L’Rannt

- Drivers:

- Darius Kucej, Bruno Senna

- Engine supplier: 

- McLaren (factory support)

- Engine model: 

- MLE-V12BTTa

- Car model name:

- MCL17

- Wins scored:

- 7

- Podiums scored:

- 18

- Points scored:

- -

#### McLaren XRace - Season 18 - 3rd in WCC:

- Team CEO: 

- Andrea Stella

- Head of Engineering: 

- Ian L’Rannt

- Drivers:

- Joe Leech, Chris Brownlee

- Engine supplier: 

- Mercedes

- Engine model: 

- EQX-e18

- Car model name:

- MCL-XR

- Wins scored:

- 4

- Podiums scored:

- 7

- Points scored:

- -

#### McLaren XRace - Season 19 - 3rd in WCC:

- Team CEO: 

- Andrea Stella

- Head of Engineering: 

- Ian L'Rannt

- Drivers:

- Bruno Senna, Chris Brownlee

- Engine supplier: 

- Mercedes

- Engine model: 

- EQX-e19

- Car model name:

- MCL-XR/2

- Wins scored:

- 5

- Podiums scored:

- 11

- Points scored:

- 370
#### McLaren XRace - Season 20 - XX in WCC:

- Team CEO: 

- Andrea Stella

- Head of Engineering: 

- Ian L’Rannt

- Drivers:

- Bruno Senna, Chris Brownlee??

- Engine supplier: 

- Mercedes

- Engine model: 

- EQX-e19

- Car model name:

- MCL-XR/3

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

### Everest Motorsport

In a Formula X paddock defined by volatile buyouts, sudden rebrands, and the revolving doors of manufacturer support, Everest Motorsport stands as a brilliant anomaly. From the drop of the green flag in Season 1, the team has retained its name, its core identity, and its unyielding commitment to the sport. Founded by Nico Rosberg, Everest is a classic pillar of the grid—a bedrock franchise that has experienced the highest peaks and the deepest valleys of the championship.

**The Early Glory and the S2 Summit (S1–S5)** Everest’s entry into Formula X was immediately characterized by serious ambition under Rosberg's leadership. In Season 2, the team made headlines when Elliot Higgins made the highly publicized and controversial decision to leave Stellaris—and his wife, Jodie Higgins—to join Everest purely for "the competitiveness of the sport."

The gamble paid off for the team. Powered by robust Cupra engines, Everest Motorsport conquered the grid to secure the Season 2 World Constructors' Championship. Yet, the team's triumph was tinged with individual heartbreak, as their star driver John Macak lost the World Drivers’ Championship by a mere four points in the final race of the calendar. Over the next few seasons, Everest remained a top-tier heavyweight, but that elusive drivers' title remained just out of reach.

**The Mazda Gamble and the Wilderness Years (S6–S9)** As Formula X evolved, Everest stumbled. The transition periods and regulation changes hit the team hard, exacerbated by a catastrophic developmental gamble on Mazda engines. The engine proved severely uncompetitive, plunging the proud Season 2 champions into agonizing backmarker territory. From Season 6 to Season 9, Everest wandered in the wilderness. The garage struggled to find pace, desperately shuffling second drivers—from Eric Villenueve to Samuel Derrxe—in a bid to find a lifeline alongside their primary talents.

**The Häkkinen Era and the Renaissance (S10–S11)** The turning point in Everest’s history began in the boardroom. In Season 10, racing legend Mika Häkkinen took the reins as CEO. Häkkinen instilled a ruthless, championship-winning operational standard, reshaping the team’s development pipeline to match the on-track talent of their new undisputed lead driver, Matthew Stevens.

In Season 11, the long rebuild culminated in perfection. The car was a masterpiece of aerodynamic balance, and Stevens was virtually untouchable. He comfortably secured the World Drivers’ Championship, while Everest decisively clinched their second World Constructors’ Championship. It was a year of absolute supremacy, silencing any doubts about the team’s capacity to conquer the grid once more.

**The Golden Pairing (S12–S17)** While Season 11 brought championship glory, it also marked the beginning of a legendary era defined by the partnership between Matthew Stevens and Andrew Merimen. In the notoriously cutthroat and transient world of Formula X contracts, their seven-season synergy was exceptional. They pushed each other, protected each other on track, and drove Everest through the massive regulation shifts of the maximum-spec V12 era.

Their collaboration reached a historic milestone in Season 14 at the Mirai Racecourse, where a flawless 1-2 finish secured Everest Motorsport’s 100th podium—making them only the third constructor in history to cross that monumental threshold.

The climax of their partnership came in Season 17. With Häkkinen having stepped down and Carlo Franchi now at the helm, Stevens found himself locked in a brutal, season-long dogfight for the drivers’ title. Though he narrowly missed the individual crown, Stevens and Merimen had one final act to play. In the season finale at the Lotus Grand Prix, the duo delivered a spectacular 1-2 finish, complete with a fastest lap, snatching the World Constructors’ Championship trophy for Everest in their very last race together.

**A Poetic Horizon (S18–Present)** As Stevens departed for Alpine, Everest entered a new transitional phase. Merimen stayed to bridge the gap, passing the torch to a new generation that included the promising Mark Rosberg. Behind the scenes, engineering heavyweights like Mark Williams and Franz Hanstein were brought in to maintain the team's relentless development pace.

Perhaps the most beautiful narrative bookend occurred in Season 19. Elliot Higgins, the driver who had controversially bet his early career on Everest’s potential back in Season 2, returned to the garage as a seasoned veteran, bringing the team's history full circle.

Today, Everest Motorsport remains exactly what it has always been: a stoic, fiercely independent racing institution. They are proof that in a sport obsessed with the new, there is an unmatched power in legacy.

**Paddock Fact:** Elliot Higgins holds one of the most remarkable records of loyalty and return in Formula X history. After racing for Everest Motorsport during their early golden era (Seasons 2 through 5), he made a sensational return to the very same garage in Season 19—a staggering 14 seasons after his last start for the team.

#### Everest Motorsport - Season 1 - 4th in WCC:

- Team CEO: 

- Nico Rosberg

- Head of Engineering: 

- Ross Brawn

- Drivers:

- John Macak, Brychta Gonval

- Engine supplier: 

- Cupra

- Engine model: 

- Solstice 1

- Car model name:

- EVM1

- Wins scored:

- 2

- Podiums scored:

- 8

- Points scored:

- -

#### Everest Motorsport - Season 2 - 1st in WCC:

- Team CEO: 

- Nico Rosberg

- Head of Engineering: 

- Ross Brawn

- Drivers:

- John Macak, Elliot Higgins

- Engine supplier: 

- Cupra

- Engine model: 

- Solstice 2

- Car model name:

- EVM2

- Wins scored:

- 2

- Podiums scored:

- 8

- Points scored:

- -

#### Everest Motorsport - Season 3 - 5th in WCC:

- Team CEO: 

- Nico Rosberg

- Head of Engineering: 

- Ross Brawn

- Drivers:

- John Macak, Elliot Higgins

- Engine supplier: 

- Cupra

- Engine model: 

- Solstice 3

- Car model name:

- EVM3

- Wins scored:

- 4

- Podiums scored:

- 8

- Points scored:

- -

#### Everest Motorsport - Season 4 - 5th in WCC:

- Team CEO: 

- Nico Rosberg

- Head of Engineering: 

- Ross Brawn

- Drivers:

- John Macak, Elliot Higgins

- Engine supplier: 

- Cupra

- Engine model: 

- Solstice 4

- Car model name:

- EVM4

- Wins scored:

- 3

- Podiums scored:

- 6

- Points scored:

- -

#### Everest Motorsport - Season 5 - 4th in WCC:

- Team CEO: 

- Nico Rosberg

- Head of Engineering: 

- Jonas Coleman

- Drivers:

- John Macak, Elliot Higgins

- Engine supplier: 

- Mazda

- Engine model: 

- RenesisE1000

- Car model name:

- EVM5

- Wins scored:

- 0

- Podiums scored:

- 7

- Points scored:

- -

#### Everest Motorsport - Season 6 - 8th in WCC:

- Team CEO: 

- Nico Rosberg

- Head of Engineering: 

- Jonas Coleman

- Drivers:

- John Macak, Eric Villenueve

- Engine supplier: 

- Mazda

- Engine model: 

- RenesisE1100

- Car model name:

- EVM6

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

#### Everest Motorsport - Season 7 - 8th in WCC:

- Team CEO: 

- Nico Rosberg

- Head of Engineering: 

- Jonas Coleman

- Drivers:

- John Macak, Samuel Derrxe

- Engine supplier: 

- Mazda

- Engine model: 

- RenesisE1200

- Car model name:

- EVM7

- Wins scored:

- 0

- Podiums scored:

- 3

- Points scored:

- -

#### Everest Motorsport - Season 8 - 9th in WCC:

- Team CEO: 

- Nico Rosberg

- Head of Engineering: 

- Frederic LaRossa

- Drivers:

- Matthew Stevens, Samuel Derrxe

- Engine supplier: 

- Porsche

- Engine model: 

- Mission1-12tt

- Car model name:

- EVM8

- Wins scored:

- 1

- Podiums scored:

- 4

- Points scored:

- -

#### Everest Motorsport - Season 9 - 10th in WCC:

- Team CEO: 

- Nico Rosberg

- Head of Engineering: 

- Frederic LaRossa

- Drivers:

- Matthew Stevens, Samuel Derrxe

- Engine supplier: 

- Porsche

- Engine model: 

- Mission2-12tt

- Car model name:

- EVM9

- Wins scored:

- 0

- Podiums scored:

- 2

- Points scored:

- -

#### Everest Motorsport - Season 10 - 6th in WCC:

- Team CEO: 

- Mika Häkkinen

- Head of Engineering: 

- Frederic LaRossa

- Drivers:

- Matthew Stevens, Karim Ali

- Engine supplier: 

- Porsche

- Engine model: 

- Mission3-12tt

- Car model name:

- EVM10

- Wins scored:

- 0

- Podiums scored:

- 6

- Points scored:

- -

#### Everest Motorsport - Season 11 - 1st in WCC:

- Team CEO: 

- Mika Häkkinen

- Head of Engineering: 

- Frederic LaRossa

- Drivers:

- Matthew Stevens, Andrew Merimen

- Engine supplier: 

- Porsche

- Engine model: 

- Mission4-12tt

- Car model name:

- EVMII

- Wins scored:

- 11

- Podiums scored:

- 22

- Points scored:

- -

#### Everest Motorsport - Season 12 - 4th in WCC:

- Team CEO: 

- Mika Häkkinen

- Head of Engineering: 

- Frederic LaRossa

- Drivers:

- Matthew Stevens, Andrew Merimen

- Engine supplier: 

- Porsche

- Engine model: 

- Mission5-12tt

- Car model name:

- EVM12

- Wins scored:

- 3

- Podiums scored:

- 9

- Points scored:

- -

#### Everest Motorsport - Season 13 - 2nd in WCC:

- Team CEO: 

- Mika Häkkinen

- Head of Engineering: 

- Frederic LaRossa

- Drivers:

- Matthew Stevens, Andrew Merimen

- Engine supplier: 

- Porsche

- Engine model: 

- Mission6-12tt

- Car model name:

- EVM13

- Wins scored:

- 1

- Podiums scored:

- 12

- Points scored:

- -

#### Everest Motorsport - Season 14 - 2nd in WCC:

- Team CEO: 

- Mika Häkkinen

- Head of Engineering: 

- Frederic LaRossa

- Drivers:

- Matthew Stevens, Andrew Merimen

- Engine supplier: 

- Porsche

- Engine model: 

- Mission7-12tt

- Car model name:

- EVM14

- Wins scored:

- 4

- Podiums scored:

- 13

- Points scored:

- -

#### Everest Motorsport - Season 15 - 4th in WCC:

- Team CEO: 

- Mika Häkkinen

- Head of Engineering: 

- Andréas De Tomassi

- Drivers:

- Matthew Stevens, Andrew Merimen

- Engine supplier: 

- Porsche

- Engine model: 

- Mission8-12tt

- Car model name:

- EVM15

- Wins scored:

- 1

- Podiums scored:

- 7

- Points scored:

- -

#### Everest Motorsport - Season 16 - 6th in WCC:

- Team CEO: 

- Carlo Franchi

- Head of Engineering: 

- Andréas De Tomassi

- Drivers:

- Matthew Stevens, Andrew Merimen

- Engine supplier: 

- Porsche

- Engine model: 

- Mission9-12tt

- Car model name:

- EVM16

- Wins scored:

- 3

- Podiums scored:

- 6

- Points scored:

- -

#### Everest Motorsport - Season 17 - 1st in WCC:

- Team CEO: 

- Carlo Franchi

- Head of Engineering: 

- Andréas De Tomassi

- Drivers:

- Matthew Stevens, Andrew Merimen

- Engine supplier: 

- Porsche

- Engine model: 

- MissionX-12tt

- Car model name:

- EVM17

- Wins scored:

- 8

- Podiums scored:

- 17

- Points scored:

- -

#### Everest Motorsport - Season 18 - 4th in WCC:

- Team CEO: 

- Carlo Franchi

- Head of Engineering: 

- Mark Williams

- Drivers:

- Andrew Merimen, Mark Rosberg

- Engine supplier: 

- Porsche

- Engine model: 

- Mission11-12tt

- Car model name:

- EVM18

- Wins scored:

- 1

- Podiums scored:

- 7

- Points scored:

- -

#### Everest Motorsport - Season 19 - 6th in WCC:

- Team CEO: 

- Carlo Franchi

- Head of Engineering: 

- Fritz Hanstein

- Drivers:

- Mark Rosberg, Elliot Higgins

- Engine supplier: 

- Porsche

- Engine model: 

- Mission12-12tt

- Car model name:

- EVM19

- Wins scored:

- 0

- Podiums scored:

- 5

- Points scored:

- 189
#### Everest Motorsport - Season 20 - XX in WCC:

- Team CEO: 

- Carlo Franchi

- Head of Engineering: 

- Fritz Hanstein

- Drivers:

- Mark Rosberg??, Elliot Higgins??

- Engine supplier: 

- Porsche

- Engine model: 

- Mission13-12tt

- Car model name:

- EVM20

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

### Team Stellaris

(previously raced under names: Stellaris, Stellaris Racing, Stellaris Grand Prix Racing Team [or Stellaris GPRT for short])

If the history of Formula X could be written as a dramatic novel, the chapters dedicated to Stellaris would undoubtedly be its most compelling. Founded by the visionary Andrea Stella, the garage has been a stage for the sport’s greatest romances, its most devastating financial collapses, and ultimately, its most miraculous resurrection. It is a team defined by engineering peaks, ultimate sacrifices, and an unyielding legacy.

**The Rocky Start and the Golden Age (S1–S6)** When Andrea Stella first brought Stellaris to the grid in Season 1, the reality of independent racing hit hard. Burdened by a decidedly underwhelming, underpowered Toyota engine, the car struggled to find the front of the pack. To complicate matters, the team fielded a highly publicized husband-and-wife driver lineup: Jodie and Elliot Higgins. The dynamic fractured quickly when Elliot controversially abandoned the garage ahead of Season 2 for a more competitive seat at Everest Motorsport.

Rather than fold, Jodie Higgins and Andrea Stella orchestrated a masterclass in motorsport rebuilding. The turning point arrived with the signing of legendary technical mastermind Adrian Newey and a crucial switch to screaming, potent Honda engines. The combination of Newey’s aerodynamic wizardry, Honda’s raw horsepower, and Jodie’s fierce driving was unstoppable.

Stellaris rocketed from the midfield to absolute dominance. Jodie claimed the Season 2 World Drivers’ Championship and subsequently went on a historic tear, capturing three consecutive titles in Seasons 4, 5, and 6. Remarkably, starting in Season 5, Jodie took on the ultimate dual role in motorsport: acting as the team's CEO while continuing to obliterate the field from the cockpit. Anchored by the steadfast Chris Brownlee in the second seat, the independent garage had conquered the world.

**The Departure, The Decline, and The Sacrifice (S7–S9)** In Formula X, however, no dynasty lasts forever. The turning point for Stellaris came when Adrian Newey departed the team. Without his unmatched eye for chassis development, the car’s performance fell off a cliff. As Stellaris slid down the finishing order, the team was hit by a devastating financial cascade: fewer points meant a drastic reduction in crucial prize money.

By Season 9, the garage was hemorrhaging cash and facing imminent bankruptcy. The tragic irony was that Stellaris could no longer afford to pay the champion-tier salary of the very driver who had put them on the map. In a display of unparalleled loyalty, Jodie Higgins made the ultimate sacrifice. She voluntarily retired from driving, pulling herself from the cockpit purely to save Andrea Stella’s original team from financial ruin.

**The Return and The Corporate Era (S10–S17)** With Jodie out of the car, the team needed a lifeline. In a beautiful twist of fate, Elliot Higgins returned to his original garage in Season 10. He stepped into the cockpit to help stabilize the team on track, a move that allowed Jodie to focus entirely on the immense pressure of her CEO duties as she fought to keep Stellaris afloat.

Despite their relentless efforts, surviving as an independent constructor during the brutal transition into the V12 era proved impossible. Seeking stability, the team partnered with Mercedes Powertrains, eventually being fully absorbed into the German giant's corporate structure as Mercedes-Benz Autosport. While this corporate era kept the garage doors open, the independent soul of Stellaris was subdued. The Mercedes venture ultimately ended in heartbreak; struggling at the back of the grid, the outfit was relegated and forced to shut down its operations at the end of Season 17.

**The Phoenix Rises (S19–Present)** For a time, it seemed the Stellaris name belonged only to the history books. But a brand with such a romantic legacy rarely stays dead. In Season 19, motorsport heavyweights Nico Rosberg and Mika Häkkinen combined their resources to resurrect the legendary outfit.

Entering the grid once again as Team Stellaris, they appointed rising engineering talent Luca Tyrell to lead the technical department and signed a mix of veteran and youthful talent in Charles Csuz and Mick Schumacher. In a poetic piece of historical symmetry that delighted paddock historians, the reborn team secured an engine partnership with Toyota—bringing the franchise full circle back to the very manufacturer that had powered their difficult debut eighteen seasons prior.

Today, Team Stellaris races not just against their contemporary rivals, but alongside the ghosts of their own past. They stand as a testament to the fact that in Formula X, corporate money may buy a garage, but it takes true passion to build a legacy that refuses to die.

#### Stellaris - Season 1 - 8th in WCC:

- Team CEO: 

- Andrea Stella

- Head of Engineering: 

- Ido Takada

- Drivers:

- Jodie Higgins, Elliot Higgins

- Engine supplier: 

- Toyota

- Engine model: 

- AE-1

- Car model name:

- STE10

- Wins scored:

- 2

- Podiums scored:

- 5

- Points scored:

- -

#### Stellaris - Season 2 - 3rd in WCC:

- Team CEO: 

- Andrea Stella

- Head of Engineering: 

- Adrian Newey

- Drivers:

- Jodie Higgins, Chris Brownlee

- Engine supplier: 

- Honda

- Engine model: 

- S1000

- Car model name:

- STE11

- Wins scored:

- 4

- Podiums scored:

- 7

- Points scored:

- -

#### Stellaris - Season 3 - 1st in WCC:

- Team CEO: 

- Andrea Stella

- Head of Engineering: 

- Adrian Newey

- Drivers:

- Jodie Higgins, Chris Brownlee

- Engine supplier: 

- Honda

- Engine model: 

- S1001

- Car model name:

- STE12

- Wins scored:

- 2

- Podiums scored:

- 10

- Points scored:

- -

#### Stellaris Racing - Season 4 - 1st in WCC:

- Team CEO: 

- Andrea Stella

- Head of Engineering: 

- Adrian Newey

- Drivers:

- Jodie Higgins, Chris Brownlee

- Engine supplier: 

- Honda

- Engine model: 

- S1002

- Car model name:

- STE13

- Wins scored:

- 7

- Podiums scored:

- 12

- Points scored:

- -

#### Stellaris GPRT - Season 5 - 1st in WCC:

- Team CEO: 

- Andrea Stella

- Head of Engineering: 

- Adrian Newey

- Drivers:

- Jodie Higgins, Chris Brownlee

- Engine supplier: 

- Honda

- Engine model: 

- S2000

- Car model name:

- STE20

- Wins scored:

- 12

- Podiums scored:

- 15

- Points scored:

- -

#### Stellaris GPRT - Season 6 - 2nd in WCC:

- Team CEO: 

- Jodie Higgins

- Head of Engineering: 

- Adrian Newey

- Drivers:

- Jodie Higgins, Chris Brownlee

- Engine supplier: 

- Honda

- Engine model: 

- S2001

- Car model name:

- STE21

- Wins scored:

- 8

- Podiums scored:

- 20

- Points scored:

- -

#### Stellaris GPRT - Season 7 - 4th in WCC:

- Team CEO: 

- Jodie Higgins

- Head of Engineering: 

- Michael Trondheim

- Drivers:

- Jodie Higgins, Chris Brownlee

- Engine supplier: 

- Honda

- Engine model: 

- S2002

- Car model name:

- STE22

- Wins scored:

- 4

- Podiums scored:

- 11

- Points scored:

- -

#### Stellaris GPRT - Season 8 - 6th in WCC:

- Team CEO: 

- Jodie Higgins

- Head of Engineering: 

- Michael Trondheim

- Drivers:

- Jodie Higgins, Chris Brownlee

- Engine supplier: 

- Honda

- Engine model: 

- S3000

- Car model name:

- STE30

- Wins scored:

- 3

- Podiums scored:

- 4

- Points scored:

- -

#### Stellaris GPRT - Season 9 - 7th in WCC:

- Team CEO: 

- Jodie Higgins

- Head of Engineering: 

- Michael Trondheim

- Drivers:

- Jodie Higgins, Chris Brownlee

- Engine supplier: 

- Honda

- Engine model: 

- S3001

- Car model name:

- STE31

- Wins scored:

- 2

- Podiums scored:

- 7

- Points scored:

- -

#### Stellaris GPRT - Season 10 - 10th in WCC:

- Team CEO: 

- Jodie Higgins

- Head of Engineering: 

- Michael Trondheim

- Drivers:

- Chris Brownlee, Elliot Higgins

- Engine supplier: 

- Mercedes

- Engine model: 

- EX160

- Car model name:

- STE32

- Wins scored:

- 0

- Podiums scored:

- 1

- Points scored:

- -

#### Stellaris GPRT - Season 11 - 9th in WCC:

- Team CEO: 

- Jodie Higgins

- Head of Engineering: 

- Michael Trondheim

- Drivers:

- Chris Brownlee, Elliot Higgins

- Engine supplier: 

- Mercedes

- Engine model: 

- EX170

- Car model name:

- STE33

- Wins scored:

- 2

- Podiums scored:

- 3

- Points scored:

- -

#### Stellaris Mercedes - Season 12 - 10th in WCC:

- Team CEO: 

- Luciano Partacini

- Head of Engineering: 

- Herman Tiller

- Drivers:

- Elliot Higgins, Samuel Derrxe

- Engine supplier: 

- Mercedes

- Engine model: 

- QX500

- Car model name:

- STE40

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

#### Team Stellaris - Season 19 - 7th in WCC:

- Team CEO: 

- Nico Rosberg

- Head of Engineering: 

- Luca Tyrell

- Drivers:

- Charles Csuz, Mick Schumacher

- Engine supplier: 

- Toyota

- Engine model: 

- GR700a

- Car model name:

- ST-1

- Wins scored:

- 0

- Podiums scored:

- 3

- Points scored:

- 160
#### Team Stellaris - Season 20 - XX in WCC:

- Team CEO: 

- Nico Rosberg

- Head of Engineering: 

- Luca Tyrell

- Drivers:

- Charles Csuz??, Mick Schumacher??

- Engine supplier: 

- Toyota

- Engine model: 

- GR700b

- Car model name:

- ST-2

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

### Raven Racing

When the grid was first assembled for Season 1 of the Formula X World Championship, Raven Racing was never the team anyone wrote about first. They had no works partnership, no celebrity driver, no heritage marque stitched into the nosecone. What they had was Sir William Dawes—a quiet, unshowy principal with old-money patience and a Lotus engine bolted to the back of the car—and a pair of drivers in Mateo Riccu and Nicolas Karkels who believed, plausibly, that consistency could be mistaken for pace if you kept it up long enough. For the best part of a decade, that belief did most of the heavy lifting.

The early Raven was a team defined by its founder. Dawes had built the outfit on the principle that Formula X was, at heart, a long game—that the engine suppliers would come and go, that the fashionable drivers would burn bright and burn out, and that what mattered was a competent garage, a reasonable budget, and the refusal to do anything stupid. The first two seasons bore him out. Riccu and Karkels dragged the car into the points with metronomic regularity, never troubling the championship but never embarrassing it either. Then came the one season where patience cashed its chips.

Season 3 was Raven's hero year. The winter had been brutal—Karkels was gone, Riccu too, burned out and briefly retired from the sport. In their place came Charles Csuz, freshly swapped out of RedBull, and a rookie nobody had heard of called Ramon Pooken. On paper it looked like a rebuild. On the track, it looked like something else entirely. Csuz, unshackled from the RedBull politics that had suffocated his first two seasons, drove the campaign of his life: 174 points, runner-up in the Drivers' Championship, beaten only by the Mark Gemers fairytale at McLaren. Pooken, in his debut year, added another 82 and held his nerve through a grid full of veterans who fancied eating him alive. Together they hauled Raven to third in the Constructors' standings—the team's best finish, and the only WCC podium Sir William Dawes would ever collect. It remains the defining season of the original Raven.

What followed was a long, slow weathering. The V12 era arrived in Season 5, and Raven became something of a journeyman team in the paddock. They were, in the truest sense, a chassis looking for a permanent partner. In fact, over their sixteen-season lifespan, Raven Racing bolted four different engine manufacturers to the back of their cars—Lotus, BMW, Lexus, and eventually Audi—more than any other team in Formula X history that retained its original name. As the engines rotated, the drivers were continuously poached. The staggering financial weight of retaining Charles Csuz had nearly bankrupted the garage, and when he ultimately chose to leave on his own terms to join Vanwall in Season 7, Raven was plunged into a desperate scramble for survival. Through it all, Ramon Pooken—loyal, uncomplaining, quietly brilliant Pooken—stayed for seven consecutive seasons, the longest single-team tenure in Raven's history, and became the soul of the outfit during its wilderness years. When he finally left for Alpine at the end of Season 13, something essential of the old Raven left with him.

Dawes had handed the team over to Martin Masotti back in Season 7, and Masotti's nine-season stewardship is one of the underrated managerial runs of the era. He didn't win anything. He wasn't trying to. He was trying to keep the lights on—and he did, through bankruptcy scares, through the Csuz crisis, through the relentless engine-supplier transitions, and through the unpredictable influx of raw rookie talent that defined the middle eras of the championship. The one genuine jewel of the Masotti years was Kimi Antonelli, the Formula S champion who arrived in Season 12 and scored his first podium in his third race—before Ferrari, inevitably, came and took him too. Antonelli's Super Win for Raven in Season 13 was the team's first Super Win in years, and it felt, for a moment, like the old pulse.

The final chapter was the most romantic. In Season 16, with Audi having already signalled their intent to buy the team outright, Masotti engineered one last line-up that no one could have predicted: Charles Csuz, returning a full decade after his departure, and Samuel Dan—twice a world champion, founder of CycloneFox, the most decorated driver never to win a third title—signing on for his twilight campaign. Dan delivered a Super Win at the Neo-Airen City GP, his last great performance in the sport, in the last season Raven Racing ever raced under its own name. Audi closed the deal at the end of the year, with Felix Rastt taking the keys.

Sixteen seasons. One WCC podium. A founder who ran the place like a gentleman's concern and a successor who ran it like a halfway house for drivers on their way somewhere better. Raven was never a giant; it was the gritty survivor where champions eventually passed through. When the garage doors opened for Season 17, the familiar Raven insignia was gone, replaced by the pristine corporate branding of NEOM Audi Sport. Yet, beneath the factory paint scheme and the influx of massive resources, the DNA of the team remained unchanged. Audi did not just buy a slot on the grid; they bought sixteen seasons of hard-fought, battle-tested resilience. The Raven may have flown, but its spirit continues to race at the absolute pinnacle of motorsport.

#### Raven Racing - Season 1 - 7th in WCC:

- Team CEO: 

- Sir William Dawes

- Head of Engineering: 

- James Vowles

- Drivers:

- Mateo Riccu, Nikolas Karkels

- Engine supplier: 

- Lotus

- Engine model: 

- Wrath 1

- Car model name:

- RR1

- Wins scored:

- 1

- Podiums scored:

- 4

- Points scored:

- -

#### Raven Racing - Season 2 - 6th in WCC:

- Team CEO: 

- Sir William Dawes

- Head of Engineering: 

- James Vowles

- Drivers:

- Mateo Riccu, Nikolas Karkels

- Engine supplier: 

- Lotus

- Engine model: 

- Wrath 2

- Car model name:

- RR2

- Wins scored:

- 2

- Podiums scored:

- 4

- Points scored:

- -

#### Raven Racing - Season 3 - 3rd in WCC:

- Team CEO: 

- Sir William Dawes

- Head of Engineering: 

- James Vowles

- Drivers:

- Charles Csuz, Ramon Pooken

- Engine supplier: 

- Lotus

- Engine model: 

- Wrath 3

- Car model name:

- RR3

- Wins scored:

- 2

- Podiums scored:

- 9

- Points scored:

- -

#### Raven Racing - Season 4 - 4th in WCC:

- Team CEO: 

- Sir William Dawes

- Head of Engineering: 

- James Vowles

- Drivers:

- Charles Csuz, Ramon Pooken

- Engine supplier: 

- Lotus

- Engine model: 

- Wrath 4

- Car model name:

- RR4

- Wins scored:

- 2

- Podiums scored:

- 9

- Points scored:

- -

#### Raven Racing - Season 5 - 6th in WCC:

- Team CEO: 

- Sir William Dawes

- Head of Engineering: 

- James Vowles

- Drivers:

- Charles Csuz, Theo Thomas

- Engine supplier: 

- BMW

- Engine model: 

- M10

- Car model name:

- RR5

- Wins scored:

- 1

- Podiums scored:

- 4

- Points scored:

- -

#### Raven Racing - Season 6 - 6th in WCC:

- Team CEO: 

- Sir William Dawes

- Head of Engineering: 

- James Vowles

- Drivers:

- Charles Csuz, Natalie Cruz

- Engine supplier: 

- BMW

- Engine model: 

- M11

- Car model name:

- RR6

- Wins scored:

- 0

- Podiums scored:

- 4

- Points scored:

- -

#### Raven Racing - Season 7 - 6th in WCC:

- Team CEO: 

- Martin Masotti

- Head of Engineering: 

- James Vowles

- Drivers:

- Ramon Pooken, Elliot Higgins

- Engine supplier: 

- BMW

- Engine model: 

- M12

- Car model name:

- RR7

- Wins scored:

- 0

- Podiums scored:

- 3

- Points scored:

- -

#### Raven Racing - Season 8 - 8th in WCC:

- Team CEO: 

- Martin Masotti

- Head of Engineering: 

- Charlie Whiting

- Drivers:

- Ramon Pooken, Elliot Higgins

- Engine supplier: 

- BMW

- Engine model: 

- M20

- Car model name:

- RR8

- Wins scored:

- 2

- Podiums scored:

- 6

- Points scored:

- -

#### Raven Racing - Season 9 - 8th in WCC:

- Team CEO: 

- Martin Masotti

- Head of Engineering: 

- Charlie Whiting

- Drivers:

- Ramon Pooken, Elliot Higgins

- Engine supplier: 

- BMW

- Engine model: 

- M21

- Car model name:

- RR9

- Wins scored:

- 1

- Podiums scored:

- 2

- Points scored:

- -

#### Raven Racing - Season 10 - 7th in WCC:

- Team CEO: 

- Martin Masotti

- Head of Engineering: 

- Charlie Whiting

- Drivers:

- Ramon Pooken, Samuel Derrxe

- Engine supplier: 

- Lexus

- Engine model: 

- L5

- Car model name:

- RR10

- Wins scored:

- 0

- Podiums scored:

- 4

- Points scored:

- -

#### Raven Racing - Season 11 - 8th in WCC:

- Team CEO: 

- Martin Masotti

- Head of Engineering: 

- Charlie Whiting

- Drivers:

- Ramon Pooken, Samuel Derrxe

- Engine supplier: 

- Lexus

- Engine model: 

- L6

- Car model name:

- RR11

- Wins scored:

- 0

- Podiums scored:

- 5

- Points scored:

- -

#### Raven Racing - Season 12 - 6th in WCC:

- Team CEO: 

- Martin Masotti

- Head of Engineering: 

- Yuri Vikennen

- Drivers:

- Ramon Pooken, Kimi Antonelli

- Engine supplier: 

- Audi

- Engine model: 

- Claw: Model A

- Car model name:

- RR12

- Wins scored:

- 3

- Podiums scored:

- 5

- Points scored:

- -

#### Raven Racing - Season 13 - 6th in WCC:

- Team CEO: 

- Martin Masotti

- Head of Engineering: 

- Yuri Vikennen

- Drivers:

- Ramon Pooken, Kimi Antonelli

- Engine supplier: 

- Audi

- Engine model: 

- Claw: Model B

- Car model name:

- RR13

- Wins scored:

- 2

- Podiums scored:

- 7

- Points scored:

- -

#### Raven Racing - Season 14 - 5th in WCC:

- Team CEO: 

- Martin Masotti

- Head of Engineering: 

- Yuri Vikennen

- Drivers:

- Mark Gemers, Chris Brownlee

- Engine supplier: 

- Audi

- Engine model: 

- Claw: Model C

- Car model name:

- RR14

- Wins scored:

- 1

- Podiums scored:

- 5

- Points scored:

- -

#### Raven Racing - Season 15 - 6th in WCC:

- Team CEO: 

- Martin Masotti

- Head of Engineering: 

- Yuri Vikennen

- Drivers:

- Mark Gemers, Chris Brownlee

- Engine supplier: 

- Audi

- Engine model: 

- Claw: Model D

- Car model name:

- RR15

- Wins scored:

- 0

- Podiums scored:

- 6

- Points scored:

- -

#### Raven Racing - Season 16 - 7th in WCC:

- Team CEO: 

- Martin Masotti

- Head of Engineering: 

- Yuri Vikennen

- Drivers:

- Charles Csuz, Samuel Dan

- Engine supplier: 

- Audi

- Engine model: 

- Claw: Model Eevo

- Car model name:

- RR16

- Wins scored:

- 2

- Podiums scored:

- 4

- Points scored:

- -

### Cyclone Fox Motorsport

(also raced under names: NEOM Cyclone Fox Motorsport, NEOM Motorsport - CycloneFox, CycloneFox Cadillac)

The very first Formula X World Championship was not, by any honest measure, a close contest. Samuel Dan and his CycloneFox Motorsport — a team he had founded, owned, and would run as CEO for nine consecutive seasons — won the inaugural season with 440 points, almost double the runner-up Velocity Racing. Dan personally scored 285 of them, a tally so outsized relative to the grid that it remains a top-ten peak-season haul in the sport's history. His wingman Andrew Merimen added 155. The first champion of Formula X was not a marque or a manufacturer. It was a privateer outfit in a metallic dark-red and charcoal-black livery with clean white accents, built from scratch by a driver who had read the car, the rules, and the field better than anyone else on the entry list.

CycloneFox was Samuel Dan's team in a way that is rare even among the sport's handful of driver-CEOs. He founded it. He drove for it. He ran it. And unlike the others who have worn both hats, he did it from the very first race. The garage had been built around a custom Velocity-Technologies engine — CycloneFox had switched away from a Jaguar supply deal in the final weeks before the opening season, a late gamble that looked foolish on paper and turned out to be the single most important call of the V8 era. The CF1 was a seven-gear car in a regulation that allowed open gearbox choice, and Dan extracted performances from it that the rest of the grid spent the winter trying to decode. He also took **nine fastest laps in that opening season alone** — a record that still stands.

What nobody fully appreciated during that first victory tour was how hard it was going to be to do it again. The sport regulated the seven-gear car out from under them — the gearbox was mandated to eight from Season 3 onward — and the V8 era itself was on borrowed time. CycloneFox's identity had been built around a very specific technical reading of a very specific ruleset, and when the ruleset moved, so did the team's edge. The second season was a graceful P2. **The third was a catastrophe** — ninth in the Constructors', a year in which the champions of year one were, briefly, the worst-performing team on the grid bar PulseX. The fourth brought a rebound — a P3 finish, the team's last appearance on a Constructors' podium — and for a moment, the project looked like it had found its footing again.

It hadn't. The arrival of the V12 era at the start of the fifth season dragged CycloneFox back down into the midfield, and Dan, watching the results come in from a garage that had once been the whole grid's benchmark, offered one of the most quoted remarks of his career: *"**The V8 era was ours, and I guess now it's time to move on and make room for newcomers.**"* He said it late in the eighth season. It read less like resignation than like a founder giving himself permission.

The team's livery softened during this period into an orange-grey scheme with dark-cyan and white accents — the NEOM years, when the title sponsor's money kept the upper-midfield results flowing but never quite enough to threaten the front. The more consequential change came when the sponsor pushed itself further up the hierarchy and the team restructured as NEOM Motorsport-CycloneFox, a rebranding that raised the money needed for the Cadillac engine deal but unmistakably reordered whose name came first. Dan stepped down as CEO at the end of that ninth season to make room for Michael Andretti, who had arrived with the Cadillac paperwork in his briefcase, and he divested from his own garage when he signed as a Lotus driver for the tenth. The team he had built was no longer his.

The final livery was the saddest — pure orange on black, stripped of the grey, stripped of the cyan, stripped of the old metallic depth. **CycloneFox Cadillac finished ninth in its first season and tenth in its second.** Andrew Merimen — the one genuine thread of continuity, Dan's partner from the opening grid — held on for one more year before moving to Everest Motorsports in season 11; the team couldn't afford to keep him. Cadillac exercised the buyout, the facilities were stripped, and a new outfit called Toyota took over the slot. The pioneer was gone.

What remains is the record. One Crown Championship. One WDC. Eight Super Wins across the lifetime of the team — more than most teams that raced twice as long. A founder-CEO tenure of nine consecutive seasons that no one else has matched. And a peculiar, very specific place in Formula X history as the only team to win the inaugural championship of the sport, and to do it as a privateer. The marques that followed had weight behind them. CycloneFox had one driver who was very good at reading the car, and a crew who trusted him to.

#### Cyclone Fox Motorsport - Season 1 - 1st in WCC:

- Team CEO: 

- Samuel Dan

- Head of Engineering: 

- Frederic LaRossa

- Drivers:

- Samuel Dan, Andrew Merimen

- Engine supplier: 

- Velocity-Tec

- Engine model: 

- Vortex1

- Car model name:

- CF1

- Wins scored:

- 10

- Podiums scored:

- 19

- Points scored:

- -

#### Cyclone Fox Motorsport - Season 2 - 2nd in WCC:

- Team CEO: 

- Samuel Dan

- Head of Engineering: 

- Frederic LaRossa

- Drivers:

- Samuel Dan, Andrew Merimen

- Engine supplier: 

- Velocity-Tec

- Engine model: 

- Vortex2

- Car model name:

- CF2

- Wins scored:

- 2

- Podiums scored:

- 7

- Points scored:

- -

#### Cyclone Fox Motorsport - Season 3 - 9th in WCC:

- Team CEO: 

- Samuel Dan

- Head of Engineering: 

- Frederic LaRossa

- Drivers:

- Samuel Dan, Andrew Merimen

- Engine supplier: 

- Velocity-Tec

- Engine model: 

- Vortex3

- Car model name:

- CF3

- Wins scored:

- 1

- Podiums scored:

- 2

- Points scored:

- -

#### Cyclone Fox Motorsport - Season 4 - 3rd in WCC:

- Team CEO: 

- Samuel Dan

- Head of Engineering: 

- Frederic LaRossa

- Drivers:

- Samuel Dan, Andrew Merimen

- Engine supplier: 

- Velocity-Tec

- Engine model: 

- Vortex4

- Car model name:

- CF4

- Wins scored:

- 4

- Podiums scored:

- 10

- Points scored:

- -

#### Cyclone Fox Motorsport - Season 5 - 5th in WCC:

- Team CEO: 

- Samuel Dan

- Head of Engineering: 

- Frederic LaRossa

- Drivers:

- Samuel Dan, Andrew Merimen

- Engine supplier: 

- Lexus

- Engine model: 

- L1

- Car model name:

- CF50

- Wins scored:

- 2

- Podiums scored:

- 5

- Points scored:

- -

#### NEOM Cyclone Fox Motorsport - Season 6 - 7th in WCC:

- Team CEO: 

- Samuel Dan

- Head of Engineering: 

- René Luvring

- Drivers:

- Samuel Dan, Andrew Merimen

- Engine supplier: 

- Lexus

- Engine model: 

- L2

- Car model name:

- CF51

- Wins scored:

- 1

- Podiums scored:

- 5

- Points scored:

- -

#### NEOM Cyclone Fox Motorsport - Season 7 - 7th in WCC:

- Team CEO: 

- Samuel Dan

- Head of Engineering: 

- René Luvring

- Drivers:

- Samuel Dan, Andrew Merimen

- Engine supplier: 

- Lexus

- Engine model: 

- L3

- Car model name:

- CF52

- Wins scored:

- 0

- Podiums scored:

- 3

- Points scored:

- -

#### NEOM Cyclone Fox Motorsport - Season 8 - 7th in WCC:

- Team CEO: 

- Samuel Dan

- Head of Engineering: 

- René Luvring

- Drivers:

- Samuel Dan, Andrew Merimen

- Engine supplier: 

- Lexus

- Engine model: 

- L4

- Car model name:

- CF80

- Wins scored:

- 1

- Podiums scored:

- 5

- Points scored:

- -

#### NEOM Motorsport - CycloneFox - Season 9 - 6th in WCC:

- Team CEO: 

- Samuel Dan

- Head of Engineering: 

- René Luvring

- Drivers:

- Samuel Dan, Andrew Merimen

- Engine supplier: 

- Cadillac

- Engine model: 

- Thunder1

- Car model name:

- CF81

- Wins scored:

- 1

- Podiums scored:

- 9

- Points scored:

- -

#### CycloneFox Cadillac - Season 10 - 9th in WCC:

- Team CEO: 

- Michael Andretti

- Head of Engineering: 

- George Garett

- Drivers:

- Andrew Merimen, Simon Dunco

- Engine supplier: 

- Cadillac (factory support)

- Engine model: 

- Thunder2

- Car model name:

- CF82

- Wins scored:

- 2

- Podiums scored:

- 4

- Points scored:

- -

#### CycloneFox Cadillac - Season 11 - 10th in WCC:

- Team CEO: 

- Michael Andretti

- Head of Engineering: 

- George Garett

- Drivers:

- Simon Dunco, Karim Ali

- Engine supplier: 

- Cadillac (factory support)

- Engine model: 

- Thunder3

- Car model name:

- CF83

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

### Aston Martin

(previously raced under the name: Aston Martin RedBull Racing)

There is a particular kind of team in Formula X — the kind that never quite wins, but never quite goes away. Aston Martin, in every form the badge has worn, has been exactly that team. And for the better part of its existence, it raced under somebody else's prefix.

The entity that takes the grid today was born at the start of Season 6. Aston Martin bought a three-quarter stake in the RedBull Racing operation that had been grinding through the midfield for five seasons. RedBull kept a minority share and its name on the car; Aston brought the cheque, the V12 engine programme, and the strategic direction. New ownership, new power unit, new drivers in Anton Yakushev and Theo Thomas, new car family prefixed AMR-RB. Christian Horner, who had run RedBull from the opening grid, stayed on to run the new thing — and would continue to do so for thirteen more seasons.

John Barnard produced the debut AMR-RB6: four wins, twelve podiums, P5. And then Adrian Newey arrived.

Season 7 remains the high-water mark. Five wins. Twenty-two podiums. Theo Thomas, in only his second full season, finished the World Drivers' Championship in second place behind Mateo Riccu's dominant Ferrari, and the team finished P2 in the Constructors'. Newey stayed eleven consecutive seasons. Horner stayed all thirteen. The Aston Martin V12 stayed with every one of them — the longest unbroken technical partnership in the championship.

Drivers rotated through the stable triangle. Theo Thomas became the identity driver, accumulating podiums across nine consecutive seasons. Chris Brownlee took the second seat for two seasons. And in Season 14, a late-career Mateo Riccu arrived chasing one more title, and instead delivered the team's first Super Win — race win plus fastest lap at Velocity Valley in Season 16, in what was also his 100th career podium. That the most decorated Ferrari driver of his generation scored his hundredth podium in Aston Martin colours is one of the quieter ironies of the era.

What the team never did was win a title. Two Constructors' seconds, two thirds, and a metronomic run of P4-to-P7 results. The window closed when Newey defected to House Lotus for Season 18 to reunite with Jodie Higgins. Jonas Coleman inherited engineering. The car dropped to P10.

The split, when it came, was not amicable. Aston Martin had concluded that RedBull's corporate politics were dragging the team down — and Horner, despite being the RedBull man who built the whole structure, agreed, publicly unhappy with his own side. When RedBull exited at the end of Season 18, Horner exited with it, closing an eighteen-season CEO tenure. Gianpiero Lambiasse, fresh from his legendary Ferrari run, took over an Aston Martin that at last bore only its own name.

**Fun fact:** John Barnard engineered exactly one Aston Martin car — the debut AMR-RB6 — before Newey replaced him and stayed eleven years. Barnard then vanished from Formula X, resurfacing twelve seasons later as Jaguar's Head of Engineering. The man who launched the team never got to see it grow up.

#### Aston Martin RedBull Racing - Season 6 - 5th in WCC:

- Team CEO: 

- Christian Horner

- Head of Engineering: 

- John Barnard

- Drivers:

- Anton Yakushev, Theo Thomas

- Engine supplier: 

- Aston Martin (factory support)

- Engine model: 

- AM:V12-001

- Car model name:

- AMR-RB6

- Wins scored:

- 4

- Podiums scored:

- 12

- Points scored:

- -

#### Aston Martin RedBull Racing - Season 7 - 2nd in WCC:

- Team CEO: 

- Christian Horner

- Head of Engineering: 

- Adrian Newey

- Drivers:

- Theo Thomas, Anton Yakushev

- Engine supplier: 

- Aston Martin (factory support)

- Engine model: 

- AM:V12-002

- Car model name:

- AMR-RB7

- Wins scored:

- 5

- Podiums scored:

- 22

- Points scored:

- -

#### Aston Martin RedBull Racing - Season 8 - 3rd in WCC:

- Team CEO: 

- Christian Horner

- Head of Engineering: 

- Adrian Newey

- Drivers:

- Theo Thomas, Anton Yakushev

- Engine supplier: 

- Aston Martin (factory support)

- Engine model: 

- AM:V12-003

- Car model name:

- AMR-RB8

- Wins scored:

- 2

- Podiums scored:

- 8

- Points scored:

- -

#### Aston Martin RedBull Racing - Season 9 - 2nd in WCC:

- Team CEO: 

- Christian Horner

- Head of Engineering: 

- Adrian Newey

- Drivers:

- Theo Thomas, Anton Yakushev

- Engine supplier: 

- Aston Martin (factory support)

- Engine model: 

- AM:V12-004

- Car model name:

- AMR-RB9

- Wins scored:

- 2

- Podiums scored:

- 9

- Points scored:

- -

#### Aston Martin RedBull Racing - Season 10 - 4th in WCC:

- Team CEO: 

- Christian Horner

- Head of Engineering: 

- Adrian Newey

- Drivers:

- Theo Thomas, Anton Yakushev

- Engine supplier: 

- Aston Martin (factory support)

- Engine model: 

- AM:V12-005

- Car model name:

- AMR-RB10

- Wins scored:

- 1

- Podiums scored:

- 6

- Points scored:

- -

#### Aston Martin RedBull Racing - Season 11 - 7th in WCC:

- Team CEO: 

- Christian Horner

- Head of Engineering: 

- Adrian Newey

- Drivers:

- Theo Thomas, Anton Yakushev

- Engine supplier: 

- Aston Martin (factory support)

- Engine model: 

- AM:V12-006

- Car model name:

- AMR-RB11

- Wins scored:

- 1

- Podiums scored:

- 3

- Points scored:

- -

#### Aston Martin RedBull Racing - Season 12 - 7th in WCC:

- Team CEO: 

- Christian Horner

- Head of Engineering: 

- Adrian Newey

- Drivers:

- Theo Thomas, Chris Brownlee

- Engine supplier: 

- Aston Martin (factory support)

- Engine model: 

- AM:V12-007

- Car model name:

- AMR-RB12

- Wins scored:

- 2

- Podiums scored:

- 5

- Points scored:

- -

#### Aston Martin RedBull Racing - Season 13 - 8th in WCC:

- Team CEO: 

- Christian Horner

- Head of Engineering: 

- Adrian Newey

- Drivers:

- Theo Thomas, Chris Brownlee

- Engine supplier: 

- Aston Martin (factory support)

- Engine model: 

- AM:V12-008

- Car model name:

- AMR-RB13

- Wins scored:

- 2

- Podiums scored:

- 2

- Points scored:

- -

#### Aston Martin RedBull Racing - Season 14 - 7th in WCC:

- Team CEO: 

- Christian Horner

- Head of Engineering: 

- Adrian Newey

- Drivers:

- Mateo Riccu, Theo Thomas

- Engine supplier: 

- Aston Martin (factory support)

- Engine model: 

- AM:V12-009

- Car model name:

- AMR-RB14

- Wins scored:

- 2

- Podiums scored:

- 6

- Points scored:

- -

#### Aston Martin RedBull Racing - Season 15 - 5th in WCC:

- Team CEO: 

- Christian Horner

- Head of Engineering: 

- Adrian Newey

- Drivers:

- Mateo Riccu, Charles Csuz

- Engine supplier: 

- Aston Martin (factory support)

- Engine model: 

- AM:V12-010

- Car model name:

- AMR-RB15

- Wins scored:

- 1

- Podiums scored:

- 6

- Points scored:

- -

#### Aston Martin RedBull Racing - Season 16 - 4th in WCC:

- Team CEO: 

- Christian Horner

- Head of Engineering: 

- Adrian Newey

- Drivers:

- Mateo Riccu, Liam Lawson

- Engine supplier: 

- Aston Martin (factory support)

- Engine model: 

- AM:V12-011

- Car model name:

- AMR-RB16

- Wins scored:

- 3

- Podiums scored:

- 10

- Points scored:

- -

#### Aston Martin RedBull Racing - Season 17 - 3rd in WCC:

- Team CEO: 

- Christian Horner

- Head of Engineering: 

- Adrian Newey

- Drivers:

- Liam Lawson, Pascal Wehrlein

- Engine supplier: 

- Aston Martin (factory support)

- Engine model: 

- AM:V12-012

- Car model name:

- AMR-RB17

- Wins scored:

- 2

- Podiums scored:

- 6

- Points scored:

- -

#### Aston Martin RedBull Racing - Season 18 - 10th in WCC:

- Team CEO: 

- Christian Horner

- Head of Engineering: 

- Jonas Coleman

- Drivers:

- Liam Lawson, Elliot Higgins

- Engine supplier: 

- Aston Martin (factory support)

- Engine model: 

- AM:V12-013

- Car model name:

- AMR-RB18

- Wins scored:

- 1

- Podiums scored:

- 4

- Points scored:

- -

#### Aston Martin - Season 19 - 10th in WCC:

- Team CEO: 

- Gianpiero Lambiasse

- Head of Engineering: 

- Jonas Coleman

- Drivers:

- Theo Thomas, Jaan Mardenborough

- Engine supplier: 

- Aston Martin (factory support)

- Engine model: 

- AM:V12-014

- Car model name:

- AMR-19

- Wins scored:

- 0

- Podiums scored:

- 2

- Points scored:

- 106
#### Aston Martin - Season 20 - XX in WCC:

- Team CEO: 

- Gianpiero Lambiasse

- Head of Engineering: 

- Jonas Coleman

- Drivers:

- Theo Thomas??, Jaan Mardenborough??

- Engine supplier: 

- Aston Martin (factory support)

- Engine model: 

- AM:V12-014

- Car model name:

- AMR-RB19

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

### Alpine

Some teams in Formula X win championships. Some teams fold. And some teams do neither, year after year, occupying the lower half of the grid with the quiet stubbornness of a structure that simply will not come down. Alpine, for most of its existence, has been the third kind.

The team inherited its pit-lane slot at the start of Season 8 from the hybrid exit of Racing E.R.A. — but the operation underneath was new. New ownership under Renault, new engine programme, new car family, new drivers in Joe Leech and Eric Villenueve. James Piquet ran it for two seasons before handing over to Robert Kubica, who would stay for eight.

The early years were brutal. Four consecutive seasons from S8 to S11 yielded zero wins. P10 three times. The team ended Season 10 with a value of one hundred thousand and was openly discussed as a likely casualty of the rule-change era. It did not die. Joe Leech somehow dragged the car to its first-ever Grand Prix win at the Season 10 opener, a result nobody had predicted, and briefly led the quarter-season standings in second place before inconsistency pulled the team back down to where it belonged.

Season 13 was the high point. Under Laurent Mekies on the engineering side, with Anton Yakushev and Eric Villenueve driving, the team finished P5 in the Constructors' — its best result to this day — with two wins and seven podiums. It was a single good year in a long stretch of struggle. The seasons that followed returned to the familiar pattern: P9, P9, P9, P7. Funds collapsed to zero by Season 15. Ramon Pooken arrived for a late-career pair of seasons. The academy developed Anthon Kubica, the CEO's son, who debuted in Season 17 under his father's guidance.

And then, with the team apparently on its last legs, came Season 18.

Leon Jean-Pierre Salot took over as CEO. Matthew Stevens, fresh from winning the Constructors' title with Everest Motorsport, stunned the paddock by signing for Alpine — a move nobody could rationally explain. Anthon Kubica won at Grand Lluvia. Stevens himself won at Canyon Giant, extending his personal streak at that circuit to a third consecutive season across two different teams. Four wins in a single season, more than the team had ever scored, from a car that had been written off before the lights went out.

Renault took one look at the turnaround and doubled down. The team rebranded to Renault Sport for Season 19 as a factory entry. Frederic LaRossa joined from Yamaha as Head of Engineering. The new era begins now — with Anthon Kubica and Matthew Stevens on the grid, a badge that finally matches the ambition behind it, and the faint possibility that the permanent midfielder has actually become something else.

**Fun fact.** Robert Kubica hired his own son Anthon as a driver during his own CEO tenure. Anthon's first Grand Prix win came in Season 18 — the same season his father stepped down. A handover in more ways than one.

#### Alpine - Season 8 - 10th in WCC:

- Team CEO: 

- James Piquet

- Head of Engineering: 

- Otmar Szafnauer

- Drivers:

- Joe Leech, Eric Villenueve

- Engine supplier: 

- Renault

- Engine model: 

- A1000-HTT

- Car model name:

- A38

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

#### Alpine - Season 9 - 9th in WCC:

- Team CEO: 

- James Piquet

- Head of Engineering: 

- Otmar Szafnauer

- Drivers:

- Joe Leech, Eric Villenueve

- Engine supplier: 

- Renault

- Engine model: 

- A1100-HTT

- Car model name:

- A39

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

#### Alpine - Season 10 - 8th in WCC:

- Team CEO: 

- Robert Kubica

- Head of Engineering: 

- Laurent Mekies

- Drivers:

- Joe Leech, Eric Villenueve

- Engine supplier: 

- Renault

- Engine model: 

- A2000-ATT

- Car model name:

- A410

- Wins scored:

- 1

- Podiums scored:

- 4

- Points scored:

- -

#### Alpine - Season 11 - 5th in WCC:

- Team CEO: 

- Robert Kubica

- Head of Engineering: 

- Laurent Mekies

- Drivers:

- Joe Leech, Eric Villenueve

- Engine supplier: 

- Renault

- Engine model: 

- A2100-ATT

- Car model name:

- A411

- Wins scored:

- 2

- Podiums scored:

- 7

- Points scored:

- -

#### Alpine - Season 12 - 9th in WCC:

- Team CEO: 

- Robert Kubica

- Head of Engineering: 

- Laurent Mekies

- Drivers:

- Anton Yakushev, Eric Villenueve

- Engine supplier: 

- Renault

- Engine model: 

- A3000-MTT

- Car model name:

- A512

- Wins scored:

- 0

- Podiums scored:

- 2

- Points scored:

- -

#### Alpine - Season 13 - 9th in WCC:

- Team CEO: 

- Robert Kubica

- Head of Engineering: 

- Laurent Mekies

- Drivers:

- Anton Yakushev, Eric Villenueve

- Engine supplier: 

- Renault

- Engine model: 

- A3100-MTT

- Car model name:

- A513

- Wins scored:

- 0

- Podiums scored:

- 3

- Points scored:

- -

#### Alpine - Season 14 - 9th in WCC:

- Team CEO: 

- Robert Kubica

- Head of Engineering: 

- Laurent Mekies

- Drivers:

- Anton Yakushev, Ramon Pooken

- Engine supplier: 

- Renault

- Engine model: 

- A3200-MTT

- Car model name:

- A514

- Wins scored:

- 1

- Podiums scored:

- 2

- Points scored:

- -

#### Alpine - Season 15 - 7th in WCC:

- Team CEO: 

- Robert Kubica

- Head of Engineering: 

- Laurent Mekies

- Drivers:

- Anton Yakushev, Ramon Pooken

- Engine supplier: 

- Renault

- Engine model: 

- A3300-MTT

- Car model name:

- A515

- Wins scored:

- 0

- Podiums scored:

- 3

- Points scored:

- -

#### Alpine - Season 16 - 10th in WCC:

- Team CEO: 

- Robert Kubica

- Head of Engineering: 

- Laurent Mekies

- Drivers:

- Anton Yakushev, Ramon Pooken

- Engine supplier: 

- Renault

- Engine model: 

- A4800-MTT

- Car model name:

- A616

- Wins scored:

- 0

- Podiums scored:

- 2

- Points scored:

- -

#### Alpine - Season 17 - 7th in WCC:

- Team CEO: 

- Robert Kubica

- Head of Engineering: 

- Yuri Vikennen

- Drivers:

- Anton Yakushev, Anthon Kubica

- Engine supplier: 

- Renault

- Engine model: 

- A5000-BTT

- Car model name:

- A717

- Wins scored:

- 2

- Podiums scored:

- 5

- Points scored:

- -

#### Alpine - Season 18 - 7th in WCC:

- Team CEO: 

- Leon Jean-Pierre Salot

- Head of Engineering: 

- Yuri Vikennen

- Drivers:

- Anthon Kubica, Matthew Stevens

- Engine supplier: 

- Renault

- Engine model: 

- A5100-BTT

- Car model name:

- A718

- Wins scored:

- 4

- Podiums scored:

- 5

- Points scored:

- -

### Vanwall Racing

Some teams fail at the start. Some teams fail at the end. Vanwall Racing did neither — it succeeded brilliantly for a decade, then collapsed in a single season on the strength of one bad decision. Its story is a three-act study in succession: the founder who built it, the driver-CEO who won with it, and the caretaker who couldn't hold the empire's weight.

The team took the grid at the start of Season 5, when Henry Vanderwell bought the recently-vacated pit-lane slot and assembled something genuinely new — new ownership, new Lamborghini engine deal, new car family under the Vanderwell naming convention, and a technical partnership in which Vanderwell himself served as Head of Engineering. Darius Kucej and Anton Yakushev carried over as drivers. The debut season yielded **P2 in the Constructors'** — a near-unheard-of result for a freshly constituted team. Season 6 dipped to P4; Season 7 recovered to P3 again. The foundations were strong. And then, in the off-season between S7 and S8, Henry Vanderwell died.

The succession was immediate and unconventional. Darius Kucej, still one of the championship's fastest drivers, took over as CEO — joining a small group of driver-principals in the paddock and inheriting a team already positioned to win. Jonas Coleman stepped in as Head of Engineering. Kucej's partnership with Charles Csuz, who had arrived at Vanwall the previous season after nearly bankrupting Raven Racing with his contract value, became the most consistent driver pairing in the field.

The result was the golden era. **Season 8: Constructors' champions.** Kucej finished the Drivers' Championship in second behind Mateo Riccu's Ferrari — the narrowest of misses. **Season 9: Constructors' champions again**, but with no Vanwall driver winning the WDC. Two Crown-less Constructors' titles, back-to-back — a distinction Vanwall still holds alone. The team stayed in the top four through Season 11, and Kucej remained at the wheel and the helm simultaneously until the end of Season 12, when he stepped down as CEO to focus on racing. He left Vanwall a season later for McLaren.

Jensen Howard inherited a team that looked, from the outside, still healthy. It was not. The Lamborghini partnership held through Season 15, but the car drifted — P8, P5, P6, then the decline accelerated. Charles Csuz was cut for Season 15 to save budget. Samuel Kollar returned after a decade away and was denied a Super Licence for debt. And then Season 16: Vanwall switched to Ford for the GEN 4 Evo regulations, and the engine was catastrophically underpowered. Zero wins. Zero podiums. P12. Rookie Sukar Jaka accumulated a twelve-point ban. Taylor Stevio was disqualified for regulation violations. The junior programme was terminated mid-season. Kucej, watching from outside, called the operation "a sinking ship — nobody wants to race for them, which is unfortunate given their long history of achievements." At season's end, the team was ordered to shut down under the last-place-out contract all twelve teams had signed.

Twelve seasons. Two Constructors' titles. Zero Drivers' titles. One bad engine deal at the end.

**Fun fact.** Vanwall remains the only team in Formula X history to win consecutive Constructors' Championships without any of its drivers winning the Drivers' title in either season. Two Crowns were available. Vanwall took zero.

#### Vanwall Racing - Season 5 - 2nd in WCC:

- Team CEO: 

- Henry Vanderwell

- Head of Engineering: 

- Henry Vanderwell

- Drivers:

- Darius Kucej, Anton Yakushev

- Engine supplier: 

- Lamborghini

- Engine model: 

- Flow12-1

- Car model name:

- Vanderwell 950

- Wins scored:

- 1

- Podiums scored:

- 11

- Points scored:

- -

#### Vanwall Racing - Season 6 - 4th in WCC:

- Team CEO: 

- Henry Vanderwell

- Head of Engineering: 

- Henry Vanderwell

- Drivers:

- Darius Kucej, Elliot Higgins

- Engine supplier: 

- Lamborghini

- Engine model: 

- Flow12-2

- Car model name:

- Vanderwell 951

- Wins scored:

- 4

- Podiums scored:

- 10

- Points scored:

- -

#### Vanwall Racing - Season 7 - 3rd in WCC:

- Team CEO: 

- Henry Vanderwell

- Head of Engineering: 

- Henry Vanderwell

- Drivers:

- Darius Kucej, Charles Csuz

- Engine supplier: 

- Lamborghini

- Engine model: 

- Flow12-3

- Car model name:

- Vanderwell 952

- Wins scored:

- 2

- Podiums scored:

- 12

- Points scored:

- -

#### Vanwall Racing - Season 8 - 1st in WCC:

- Team CEO: 

- Darius Kucej

- Head of Engineering: 

- Jonas Coleman

- Drivers:

- Darius Kucej, Charles Csuz

- Engine supplier: 

- Lamborghini

- Engine model: 

- Pasante12-1

- Car model name:

- Vanderwell 953

- Wins scored:

- 7

- Podiums scored:

- 14

- Points scored:

- -

#### Vanwall Racing - Season 9 - 1st in WCC:

- Team CEO: 

- Darius Kucej

- Head of Engineering: 

- Jonas Coleman

- Drivers:

- Darius Kucej, Charles Csuz

- Engine supplier: 

- Lamborghini

- Engine model: 

- Pasante12-2

- Car model name:

- Vanderwell 954

- Wins scored:

- 5

- Podiums scored:

- 12

- Points scored:

- -

#### Vanwall Racing - Season 10 - 5th in WCC:

- Team CEO: 

- Darius Kucej

- Head of Engineering: 

- Jonas Coleman

- Drivers:

- Darius Kucej, Charles Csuz

- Engine supplier: 

- Lamborghini

- Engine model: 

- Pasante12-3a

- Car model name:

- Vanderwell 955

- Wins scored:

- 1

- Podiums scored:

- 7

- Points scored:

- -

#### Vanwall Racing - Season 11 - 4th in WCC:

- Team CEO: 

- Darius Kucej

- Head of Engineering: 

- Jonas Coleman

- Drivers:

- Darius Kucej, Charles Csuz

- Engine supplier: 

- Lamborghini

- Engine model: 

- Pasante12-4a

- Car model name:

- Vanderwell 956

- Wins scored:

- 2

- Podiums scored:

- 4

- Points scored:

- -

#### Vanwall Racing - Season 12 - 8th in WCC:

- Team CEO: 

- Darius Kucej

- Head of Engineering: 

- Jonas Coleman

- Drivers:

- Darius Kucej, Charles Csuz

- Engine supplier: 

- Lamborghini

- Engine model: 

- Massio12-1

- Car model name:

- Vanderwell 957

- Wins scored:

- 0

- Podiums scored:

- 4

- Points scored:

- -

#### Vanwall Racing - Season 13 - 5th in WCC:

- Team CEO: 

- Jensen Howard

- Head of Engineering: 

- Jonas Coleman

- Drivers:

- Darius Kucej, Charles Csuz

- Engine supplier: 

- Lamborghini

- Engine model: 

- Massio12-2

- Car model name:

- Vanderwell 958

- Wins scored:

- 3

- Podiums scored:

- 5

- Points scored:

- -

#### Vanwall Racing - Season 14 - 6th in WCC:

- Team CEO: 

- Jensen Howard

- Head of Engineering: 

- Jonas Coleman

- Drivers:

- Charles Csuz, Taylor Stevio

- Engine supplier: 

- Lamborghini

- Engine model: 

- Massio12-3

- Car model name:

- Vanderwell 959

- Wins scored:

- 3

- Podiums scored:

- 5

- Points scored:

- -

#### Vanwall Racing - Season 15 - 10th in WCC:

- Team CEO: 

- Jensen Howard

- Head of Engineering: 

- Jonas Coleman

- Drivers:

- Samuel Kollar, Taylor Stevio

- Engine supplier: 

- Lamborghini

- Engine model: 

- Massio12-4

- Car model name:

- Vanderwell 960

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

#### Vanwall Racing - Season 16 - 12th in WCC:

- Team CEO: 

- Jensen Howard

- Head of Engineering: 

- Hans Gunstein

- Drivers:

- Taylor Stevio, Sukar Jaka

- Engine supplier: 

- Ford

- Engine model: 

- CRV12a

- Car model name:

- Vanderwell 980

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

### RedBull Racing

Five seasons of midfield grinding, three wins, no titles, no near-misses worth remembering. And yet the team's slot, its factory, and its founding CEO went on to anchor one of the most stable operations the championship has ever seen — under somebody else's name.

The team was there from the opening grid in Season 1. Christian Horner ran it. Pierre Waché engineered it. Infinity supplied the V8s. Charles Csuz and Chris Brownlee took the seats — and Brownlee promptly delivered what remains one of the worst opening campaigns in championship history. The team finished **P9 in the Constructors' — dead last in the nine-team field**. Curiously, RedBull's corporate sister team AlphaTauri, operating as a fully separate entity on Jaguar power, outscored them to finish P6 in the same season. The Red Bull family was on the grid twice over and neither half was anything to write home about, but the smaller, scrappier sister was the better of the two.

Season 2 was the brief high — Brychta Gonval came across from Everest to partner Csuz, the team scored two wins and seven podiums, and climbed to P5. It did not last. For Season 3, the team gambled on two new arrivals: a promising rookie in Nicolas Karkels and a high-priced Samuel Kollar coming over from McLaren — too good to pass up at the time. Neither delivered. Karkels turned out to be less than advertised; Kollar was gone after one season. Vencl came in, then Pooken only a season after. Eight different drivers across five seasons in only two seats. Whatever continuity the team had, it had at the top — Horner, Waché, Infinity — not on the grid.

The results matched the chaos. Season 3 dropped to P8 with one win. Season 4 collapsed to P10 in a now-ten-team field. Season 5 settled at P9. Across the whole standalone era, RedBull never finished above fifth in the Constructors' and never produced a Drivers' Championship contender.

What changed everything was a corporate transaction the team's results had not earned. Ahead of Season 6, Aston Martin offered to buy 75% of the operation, retain RedBull as a 25% minority partner, replace the Infinity engine deal with their own V12 programme, and rebrand to Aston Martin RedBull Racing. RedBull accepted. Horner stayed on to run the new entity. Waché did not — John Barnard arrived for one season, then Adrian Newey for eleven. The new team's stats started from zero. RedBull's own ledger froze at the end of Season 5: three wins, thirteen podiums, no titles.

For thirteen seasons after that, the RedBull name rode on the side of someone else's car. The team it co-branded reached P2 in the Constructors' twice, P3 twice, and became one of the longest-running stable structures in the sport. None of those results belonged to RedBull as an entity. The brand was a passenger.

The relationship soured at the end. By Season 18, Aston Martin had concluded that RedBull's corporate politics were actively dragging the team down — and Horner, despite being the RedBull man who had set the whole structure in motion, agreed publicly. When Aston bought out the remaining 25% at season's end, RedBull exited Formula X entirely. Horner exited with it, closing an eighteen-season run as CEO of the operation in its various forms.

RedBull is not dead in the strict sense. The brand left cleanly. The entity is dormant rather than dissolved, and its Season 5 ledger remains intact, waiting for whatever return, if any, eventually comes. For now, the most interesting thing about RedBull Racing remains what someone else built on top of it.

**Fun fact.** In Season 1, RedBull Racing finished dead last out of nine teams — outscored by their own corporate sister team AlphaTauri, who ran on a different engine and finished P6 in the same field. The two halves of the Red Bull family were on the grid simultaneously for exactly one season; AlphaTauri rebranded to PulseX before Season 2 and the Red Bull comparison was never possible again.

#### RedBull Racing - Season 1 - 9th in WCC:

- Team CEO: 

- Christian Horner

- Head of Engineering: 

- Pierre Waché

- Drivers:

- Charles Csuz, Chris Brownlee

- Engine supplier: 

- Infinity

- Engine model: 

- IFM-1

- Car model name:

- RB1

- Wins scored:

- 0

- Podiums scored:

- 1

- Points scored:

- -

#### RedBull Racing - Season 2 - 5th in WCC:

- Team CEO: 

- Christian Horner

- Head of Engineering: 

- Pierre Waché

- Drivers:

- Charles Csuz, Brychta Gonval

- Engine supplier: 

- Infinity

- Engine model: 

- IFM-2

- Car model name:

- RB2

- Wins scored:

- 2

- Podiums scored:

- 7

- Points scored:

- -

#### RedBull Racing - Season 3 - 8th in WCC:

- Team CEO: 

- Christian Horner

- Head of Engineering: 

- Pierre Waché

- Drivers:

- Nikolas Karkels, Samuel Kollar

- Engine supplier: 

- Infinity

- Engine model: 

- IFM-3

- Car model name:

- RB3

- Wins scored:

- 1

- Podiums scored:

- 1

- Points scored:

- -

#### RedBull Racing - Season 4 - 10th in WCC:

- Team CEO: 

- Christian Horner

- Head of Engineering: 

- Pierre Waché

- Drivers:

- Nikolas Karkels, Vitek Vencl

- Engine supplier: 

- Infinity

- Engine model: 

- IFM-4

- Car model name:

- RB4

- Wins scored:

- 0

- Podiums scored:

- 2

- Points scored:

- -

#### RedBull Racing - Season 5 - 9th in WCC:

- Team CEO: 

- Christian Horner

- Head of Engineering: 

- Pierre Waché

- Drivers:

- Nikolas Karkels, Ramon Pooken

- Engine supplier: 

- Infinity

- Engine model: 

- IFM-5xii

- Car model name:

- RB5

- Wins scored:

- 0

- Podiums scored:

- 2

- Points scored:

- -

### Jaguar

When Jaguar arrived in Formula X, almost nobody expected a championship from them. They had inherited nearly everything: a garage left behind by Toyota BMW Motorsport's collapse, a head of engineering in Ido Takada who had survived that era, a BMW power unit kept on the grid by a manufacturer who no longer wanted the burden of running a full works entry, and a driver line-up — Theo Thomas and Lacy Sixth — who had partnered each other through Toyota BMW's miserable final year. Gerhard Hill took the CEO role over the whole arrangement. It looked like a transitional outfit running on borrowed parts.

Then they won the Constructors' Championship in their debut season.

It was a GEN 4 Evo year — a limitless ruleset, the kind of regulatory window that rewards a clean-sheet car with no legacy compromises and punishes everyone defending an old idea. Jaguar and BMW perfected it together. Sixth, in only his second season of Formula X, took the Drivers' title.

It is worth being honest about what kind of championship it was. Jaguar were the fastest team on the grid, but they were not a dominant one. John Macak and McLaren shadowed them all year and finished only nine points behind in second; Kimi Antonelli held a firm third, and between them, Macak and Antonelli swept the season's superwin tally one-two. Sixth's 216-point title is, by the standards of the modern non-extended seasons, one of the slimmer Drivers' hauls in the sport's history. The win was real, but it was won on the margins of a window, not on a car that had broken away from the field.

The window closed the moment the rules tightened, and Jaguar's pride compounded the fall. With one trophy on the shelf, they decided BMW had served its purpose and committed to building their own engine — the first Jaguar-badged power unit in the sport since Season 1, when the marque had been the troubled supplier to AlphaTauri before bowing out of the championship altogether. The pitch was bold. The execution was harder than the boardroom had assumed.

The driver story turned just as ugly. Pascal Wehrlein, Jaguar's own academy product and a Formula S champion, had been loaned to Aston Martin RedBull Racing because the home team had no seat for him. He outperformed Sixth from a rival garage. When Jaguar finally brought him home and put him in the new in-house car, the rivalry curdled — Sixth, the reigning World Champion, did not respond well to being outpaced by the driver he had effectively kept out of his garage. Wehrlein left, citing the rivalry and what he politely framed as the team's incompetence.

Jaguar are now doing the slower work that most new teams do first: figuring out who they actually are.

**Fun fact:** Jaguar is the only team in Formula X history to win the Constructors' Championship in its debut season. CycloneFox managed it in Season 1 — but everyone on that grid was a debutant, so it doesn't quite count.

#### Jaguar - Season 16 - 1st in WCC:

- Team CEO: 

- Gerhard Hill

- Head of Engineering: 

- Ido Takada

- Drivers:

- Lacy Sixth, Theo Thomas

- Engine supplier: 

- BMW

- Engine model: 

- M416rs

- Car model name:

- X-Type

- Wins scored:

- 5

- Podiums scored:

- 12

- Points scored:

- -

#### Jaguar - Season 17 - 5th in WCC:

- Team CEO: 

- Gerhard Hill

- Head of Engineering: 

- Ido Takada

- Drivers:

- Lacy Sixth, Theo Thomas

- Engine supplier: 

- BMW

- Engine model: 

- M517

- Car model name:

- X-Type MK.II

- Wins scored:

- 3

- Podiums scored:

- 7

- Points scored:

- -

#### Jaguar - Season 18 - 5th in WCC:

- Team CEO: 

- Gerhard Hill

- Head of Engineering: 

- Ido Takada

- Drivers:

- Lacy Sixth, Pascal Wehrlein

- Engine supplier: 

- Jaguar (factory support)

- Engine model: 

- JE18A

- Car model name:

- X-Type MK.III

- Wins scored:

- 1

- Podiums scored:

- 7

- Points scored:

- -

#### Jaguar - Season 19 - 11th in WCC:

- Team CEO: 

- Gerhard Hill

- Head of Engineering: 

- John Barnard

- Drivers:

- Lacy Sixth, Hoki Hoshi

- Engine supplier: 

- Jaguar (factory support)

- Engine model: 

- JE18B

- Car model name:

- X-Type MK.IV

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- 90
#### Jaguar - Season 20 - XX in WCC:

- Team CEO: 

- Gerhard Hill

- Head of Engineering: 

- John Barnard

- Drivers:

- Lacy Sixth??, Hoki Hoshi??

- Engine supplier: 

- Jaguar (factory support)

- Engine model: 

- JE18B

- Car model name:

- X-Type MK.IV

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

### Nihon Design Yamaha

(previously raced under name: Yamaha Racing)

Yamaha Racing spent exactly one season in Formula S and left with both titles. Their SongBird engine was new, their team was new, but the driver they signed was not — Valentino Rossi had already spent a season in the junior series and knew exactly what was needed. He delivered comfortably, and Yamaha claimed the Constructors' Championship alongside him. One season, one title, goodbye. The team had bigger plans.

Fernando Alonso, the team principal, brought the operation straight into Formula X with Frederic LaRossa as head of engineering and a driver line-up that paired Rossi with the experienced Andrea Ivanicova. Yamaha's own engine went into the back of the car, and the result was immediate: a race win, six podiums, and fifth in the Constructors' in their debut season. For a team nobody had heard of a year earlier, it was a statement that they belonged.

What followed was not the decline that catches most newcomers, but the quieter thing — the long process of becoming a real team rather than a brilliant entrant. There were difficult seasons and strong ones, regulation shifts that bit them and recoveries that proved they could adapt. Yamaha never broke through to the front of the grid, but they never fell apart either. They just kept showing up, competitive, stubborn, building.

Then, rather than chase a higher finishing position, they did something unexpected. The team rebranded to Nihon Design Yamaha, hired the rookie engineer Tsutomu Tomita, and made a public commitment to a more Japanese-oriented technical philosophy. It was not a response to failure — it was a declaration about what kind of team they intended to become. Alonso stayed in the CEO chair, as he has been since the first day. Rossi stayed in the car, as he has been since the first day. Carlos Alonso, the rookie who replaced Ivanicova, stayed too. The SongBird engine programme continued its quiet development. The results could wait. The identity could not.

**Fun fact:** When Yamaha entered Formula S as an engine manufacturer, they didn't just power their own team to the title — Yamaha engines finished first, third, and fifth in the Constructors' Championship that season, supplying three of the top five teams in their debut year.

#### Yamaha Racing - Season 16 - 5th in WCC:

- Team CEO: 

- Fernando Alonso

- Head of Engineering: 

- Frederic LaRossa

- Drivers:

- Valentino Rossi, Andrea Ivanicova

- Engine supplier: 

- Yamaha (factory support)

- Engine model: 

- SongBird M-Spec

- Car model name:

- YRX-16

- Wins scored:

- 1

- Podiums scored:

- 6

- Points scored:

- -

#### Yamaha Racing - Season 17 - 9th in WCC:

- Team CEO: 

- Fernando Alonso

- Head of Engineering: 

- Frederic LaRossa

- Drivers:

- Valentino Rossi, Andrea Ivanicova

- Engine supplier: 

- Yamaha (factory support)

- Engine model: 

- SongBird2000bt

- Car model name:

- YRX-17

- Wins scored:

- 0

- Podiums scored:

- 3

- Points scored:

- -

#### Yamaha Racing - Season 18 - 6th in WCC:

- Team CEO: 

- Fernando Alonso

- Head of Engineering: 

- Frederic LaRossa

- Drivers:

- Valentino Rossi, Carlos Alonso

- Engine supplier: 

- Yamaha (factory support)

- Engine model: 

- SongBird3000bt

- Car model name:

- YRX-18

- Wins scored:

- 2

- Podiums scored:

- 7

- Points scored:

- -

#### Nihon Design Yamaha - Season 19 - 8th in WCC:

- Team CEO: 

- Fernando Alonso

- Head of Engineering: 

- Tsutomu Tomita

- Drivers:

- Valentino Rossi, Carlos Alonso

- Engine supplier: 

- Yamaha

- Engine model: 

- SongBird4000bt

- Car model name:

- Design:04

- Wins scored:

- 0

- Podiums scored:

- 2

- Points scored:

- 149
#### Nihon Design Yamaha - Season 20 - XX in WCC:

- Team CEO: 

- Fernando Alonso

- Head of Engineering: 

- Tsutomu Tomita

- Drivers:

- Valentino Rossi, Carlos Alonso

- Engine supplier: 

- Yamaha

- Engine model: 

- SongBird5000bt

- Car model name:

- ND-Y20

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

### Endstone Automotive

Endstone Automotive was never a factory programme, never a manufacturer's vanity project, never backed by the kind of money that insulates a team from its own mistakes. It was one man's idea, built from scratch and held together by stubbornness. Damian Walker founded the team, ran it as CEO, and drove the car — all at the same time. He was a good driver, not a great one, but he believed in what he was building.

The early seasons were the best ones. Endstone entered Formula X in Season 2 with Walker and Eric Villenueve behind the wheel, running Toyota power, and the results were immediate — seventh in the Constructors', two wins, seven podiums. It was competitive, scrappy, the kind of team that belonged in the midfield and knew it. Season 3 brought another P7 and a win for Villenueve. The foundations looked solid enough.

They weren't. The steep driver-value regulations of the early championship punished underperformance harshly, and Walker's results were not strong enough to keep him on the right side of the threshold. He had to sit out Season 3 entirely — not because he couldn't afford the seat, but because the rules wouldn't let him have it. A reserve driver filled in. Walker came back for Season 4, but the damage was done: the team had lost momentum, and the technical development never caught up. Endstone slipped to ninth, then tenth, then tenth again. The drivers rotated — Villenueve left, Joe Leech came in, Walker kept racing — but nobody was strong enough to drag the car forward, and the car was never good enough to flatter the drivers.

The problem was never ambition. Walker was a visionary who wanted to build something lasting, but he wasn't a millionaire, and the championship doesn't run on vision. His personal finances dried up before the team's potential did. He sold his majority stake, stepped down as CEO, and left the team he had built. In its final season, under new leadership and a new name — Racing E.R.A. — the operation managed one more year before the facilities were sold to Renault.

Walker, meanwhile, did what racing enthusiasts do: he kept racing. Volkswagen were desperate for drivers ahead of their return to the grid as VW I.D. Racing Team, and Walker was available. He signed on for what he called one last season. It was the longest championship yet — thirty races, several on new circuits that had been rushed onto the calendar. The Sun Island Grand Prix was one of them. The safety provisions were minimal. Walker lost control, hit the barriers, and died from his injuries in hospital. He remains the only driver to lose his life in Formula X competition.

**Fun fact:** Walker's son, Damian Walker Jr., sold the family's remaining stake in the team to Renault after his father's passing. He now races in Formula S, carrying the name if not yet the results.

#### Endstone Automotive - Season 2 - 7th in WCC:

- Team CEO: 

- Damian Walker

- Head of Engineering: 

- Ido Takada

- Drivers:

- Eric Villenueve. Damian Walker

- Engine supplier: 

- Toyota

- Engine model: 

- RZ-1

- Car model name:

- Ender01

- Wins scored:

- 2

- Podiums scored:

- 7

- Points scored:

- -

#### Endstone Automotive - Season 3 - 7th in WCC:

- Team CEO: 

- Damian Walker

- Head of Engineering: 

- Ido Takada

- Drivers:

- Eric Villenueve. Vitek Vencl

- Engine supplier: 

- Toyota

- Engine model: 

- RZ-2

- Car model name:

- Ender02

- Wins scored:

- 1

- Podiums scored:

- 5

- Points scored:

- -

#### Endstone Automotive - Season 4 - 9th in WCC:

- Team CEO: 

- Damian Walker

- Head of Engineering: 

- Ido Takada

- Drivers:

- Eric Villenueve. Damian Walker

- Engine supplier: 

- Toyota

- Engine model: 

- RZ-3

- Car model name:

- Ender03

- Wins scored:

- 0

- Podiums scored:

- 2

- Points scored:

- -

#### Endstone Automotive - Season 5 - 10th in WCC:

- Team CEO: 

- Damian Walker

- Head of Engineering: 

- Théo Pourschiere

- Drivers:

- Joe Leech. Damian Walker

- Engine supplier: 

- Renault

- Engine model: 

- A10-V12

- Car model name:

- ES5

- Wins scored:

- 0

- Podiums scored:

- 1

- Points scored:

- -

#### Endstone Automotive - Season 6 - 10th in WCC:

- Team CEO: 

- Damian Walker

- Head of Engineering: 

- Théo Pourschiere

- Drivers:

- Joe Leech. Damian Walker

- Engine supplier: 

- Renault

- Engine model: 

- A11-V12

- Car model name:

- ES-A11

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

### Velocity Racing

Velocity Racing had no business being as good as they were, and no excuse for not being better. They built their own engine, ran their own circuit, and fielded the same two drivers for every season of their existence. They were, for a brief window, one of the most complete operations in Formula X — and they never won a championship.

The Velocity-Tec engine programme was the crown jewel. In the opening season, it powered not only Velocity's own car but also CycloneFox Motorsport's — and it was CycloneFox, not Velocity, who took the Constructors' Championship with it. Velocity finished second. The same engine, two different results. Whatever separated the two teams, it wasn't under the bonnet.

Darius Kucej and Anton Yakushev drove for Velocity in every one of its four seasons — the most stable driver pairing of the V8 era. Kucej was the faster of the two and consistently among the top handful of drivers in the championship; Yakushev was the steadier hand, rarely spectacular but always there. Under CEO Anton Kuszak and head of engineering Jonas Coleman, the team had continuity in every department. Nothing changed. That was both the strength and the problem.

Season 1's runner-up finish was the high point. From there, the trajectory was gentle but unmistakable — fourth, then sixth, then sixth again with no wins. The car never took a dramatic step backwards; it simply stopped taking steps forward. The field moved on and Velocity stayed where they were, competitive enough to score podiums but never quite in the conversation for titles. By the end of Season 4, the team announced their departure from the championship, citing the inability to close the gap to the front. The facilities were sold to Henry Vanderwell, and the Velocity name disappeared from the grid.

The team's four seasons are easy to overlook in a championship that now spans nineteen. But Velocity Racing proved something that matters: you can do almost everything right and still come up short. Sometimes the difference between a championship and a footnote is not resources, not talent, not stability — just timing.

**Fun fact:** At their peak, Velocity were simultaneously an engine manufacturer, a racing team, and a circuit on the Formula X calendar — Velocity Valley remains on the schedule to this day, long after the team and the engine programme are gone.

#### Velocity Racing - Season 1 - 2nd in WCC:

- Team CEO: 

- Anton Kuzsak

- Head of Engineering: 

- Jonas Coleman

- Drivers:

- Darius Kucej, Anton Yakushev

- Engine supplier: 

- Velocity-Tec (factory support)

- Engine model: 

- Votrex1

- Car model name:

- VR1

- Wins scored:

- 2

- Podiums scored:

- 8

- Points scored:

- -

#### Velocity Racing - Season 2 - 4th in WCC:

- Team CEO: 

- Anton Kuzsak

- Head of Engineering: 

- Jonas Coleman

- Drivers:

- Darius Kucej, Anton Yakushev

- Engine supplier: 

- Velocity-Tec (factory support)

- Engine model: 

- Votrex2

- Car model name:

- VR2

- Wins scored:

- 1

- Podiums scored:

- 8

- Points scored:

- -

#### Velocity Racing - Season 3 - 6th in WCC:

- Team CEO: 

- Anton Kuzsak

- Head of Engineering: 

- Jonas Coleman

- Drivers:

- Darius Kucej, Anton Yakushev

- Engine supplier: 

- Velocity-Tec (factory support)

- Engine model: 

- Votrex3

- Car model name:

- VR3

- Wins scored:

- 2

- Podiums scored:

- 7

- Points scored:

- -

#### Velocity Racing - Season 4 - 6th in WCC:

- Team CEO: 

- Anton Kuzsak

- Head of Engineering: 

- Jonas Coleman

- Drivers:

- Darius Kucej, Anton Yakushev

- Engine supplier: 

- Velocity-Tec (factory support)

- Engine model: 

- Votrex4

- Car model name:

- VR4

- Wins scored:

- 0

- Podiums scored:

- 6

- Points scored:

- -

### Mercedes-Benz Autosport

When Mercedes Inc. bought out Stellaris GPRT and rebranded the operation as their own works team, the assumption around the paddock was that a full manufacturer takeover would lift the outfit back toward the front. Mercedes had already been supplying the engines for several seasons as Stellaris Mercedes. They knew the team, they knew the car, they knew what was missing. Putting their name on the side of the garage and bringing the full weight of a factory programme to bear was supposed to fix the rest.

It didn't.

Under Luciano Partacini, who took over the CEO role from the Stellaris Mercedes transition and held it for the entire Mercedes-Benz Autosport era, the team spent five seasons as a midfield-or-worse entry. Herman Tiller remained as head of engineering throughout — a steady hand running a programme that rarely gave him anything steady to work with. The Mercedes power unit evolved through multiple iterations. The drivers rotated and came back and rotated again. The works badge stayed on the sidepods. Nothing moved the needle.

Elliot Higgins was the closest thing the team had to an identity in those years. He returned to drive for the team in its first Mercedes-Benz-badged season and stayed, with one enforced absence, to the end. His career had started at Stellaris in the opening seasons of Formula X, and in a sense it ended there too, under a different name on the same chassis. Joe Leech joined in the second season and became the other constant, the two of them partnering through most of the decline. A single race win in Season 14 and a single race win in Season 16 were the extent of the highlights — one win apiece for each of them, across five years.

The end came through the mechanism the teams themselves had agreed to. Ahead of Season 17, the grid signed onto a mutual agreement that the last-placed team would be eliminated from the following championship. Mercedes-Benz Autosport finished eleventh of eleven. The team was ordered to leave, and did. Five seasons, two wins, nine podiums, and a manufacturer's name on the gate that never quite matched what went on behind it.

Partacini disappeared from the championship along with the team. Tiller followed. Mercedes, as an engine manufacturer, moved on to power McLaren XR from the following season — their name still on the grid, just not on this garage.

**Fun fact:** Across its entire five-season existence, Mercedes-Benz Autosport never finished a Constructors' Championship higher than eighth. No other team in Formula X history has raced for that many consecutive seasons without once cracking the top half of the standings.

#### Mercedes-Benz Autosport - Season 13 - 10th in WCC:

- Team CEO: 

- Luciano Partacini

- Head of Engineering: 

- Herman Tiller

- Drivers:

- Elliot Higgins, Samuel Derrxe

- Engine supplier: 

- Mercedes (factory support)

- Engine model: 

- QX600

- Car model name:

- W01

- Wins scored:

- 0

- Podiums scored:

- 1

- Points scored:

- -

#### Mercedes-Benz Autosport - Season 14 - 8th in WCC:

- Team CEO: 

- Luciano Partacini

- Head of Engineering: 

- Herman Tiller

- Drivers:

- Elliot Higgins, Joe Leech

- Engine supplier: 

- Mercedes (factory support)

- Engine model: 

- QX700

- Car model name:

- W02

- Wins scored:

- 1

- Podiums scored:

- 3

- Points scored:

- -

#### Mercedes-Benz Autosport - Season 15 - 9th in WCC:

- Team CEO: 

- Luciano Partacini

- Head of Engineering: 

- Herman Tiller

- Drivers:

- Elliot Higgins, Joe Leech

- Engine supplier: 

- Mercedes (factory support)

- Engine model: 

- QX800

- Car model name:

- W03

- Wins scored:

- 0

- Podiums scored:

- 1

- Points scored:

- -

#### Mercedes-Benz Autosport - Season 16 - 8th in WCC:

- Team CEO: 

- Luciano Partacini

- Head of Engineering: 

- Herman Tiller

- Drivers:

- Joe Leech, Logan Sargeant

- Engine supplier: 

- Mercedes (factory support)

- Engine model: 

- QX800+

- Car model name:

- W04

- Wins scored:

- 1

- Podiums scored:

- 4

- Points scored:

- -

#### Mercedes-Benz Autosport - Season 17 - 11th in WCC:

- Team CEO: 

- Luciano Partacini

- Head of Engineering: 

- Herman Tiller

- Drivers:

- Joe Leech, Elliot Higgins

- Engine supplier: 

- Mercedes (factory support)

- Engine model: 

- EQX-1017

- Car model name:

- W05

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

### Toyota

(also raced under the name: Toyota BMW Motorsport)

#### Toyota - Season 12 - 5th in WCC:

- Team CEO: 

- Makeo Wanato

- Head of Engineering: 

- Ido Takada

- Drivers:

- Joe Leech, Karim Ali

- Engine supplier: 

- Toyota (factory support)

- Engine model: 

- GT-1

- Car model name:

- TGT1

- Wins scored:

- 2

- Podiums scored:

- 8

- Points scored:

- -

#### Toyota - Season 13 - 7th in WCC:

- Team CEO: 

- Makeo Wanato

- Head of Engineering: 

- Ido Takada

- Drivers:

- Mark Gemers, Karim Ali

- Engine supplier: 

- Toyota (factory support)

- Engine model: 

- GT-2

- Car model name:

- TGT2

- Wins scored:

- 1

- Podiums scored:

- 4

- Points scored:

- -

#### Toyota - Season 14 - 10th in WCC:

- Team CEO: 

- Makeo Wanato

- Head of Engineering: 

- Ido Takada

- Drivers:

- Karim Ali, Samuel Derrxe

- Engine supplier: 

- Toyota (factory support)

- Engine model: 

- GT-3

- Car model name:

- TGT3

- Wins scored:

- 0

- Podiums scored:

- 1

- Points scored:

- -

#### Toyota BMW Motorsport- Season 15 - 8th in WCC:

- Team CEO: 

- Kazuki Nakajima

- Head of Engineering: 

- Ido Takada

- Drivers:

- Theo Thomas, Lacy Sixth

- Engine supplier: 

- BMW

- Engine model: 

- M315s

- Car model name:

- MK.IV

- Wins scored:

- 2

- Podiums scored:

- 4

- Points scored:

- -

### Blaze Point

#### Blaze Point - Season 4 - 8th in WCC:

- Team CEO: 

- Lawrence Baretto

- Head of Engineering: 

- Denis Chevrier

- Drivers:

- Samuel Derrxe, Karim Ali

- Engine supplier: 

- KTM

- Engine model: 

- VikingV8-100

- Car model name:

- BP1

- Wins scored:

- 2

- Podiums scored:

- 5

- Points scored:

- -

#### Blaze Point - Season 5 - 7th in WCC:

- Team CEO: 

- Lawrence Baretto

- Head of Engineering: 

- Denis Chevrier

- Drivers:

- Samuel Derrxe, Karim Ali

- Engine supplier: 

- Maserati

- Engine model: 

- Tourer1

- Car model name:

- BP2

- Wins scored:

- 0

- Podiums scored:

- 4

- Points scored:

- -

#### Blaze Point - Season 6 - 9th in WCC:

- Team CEO: 

- Lawrence Baretto

- Head of Engineering: 

- Denis Chevrier

- Drivers:

- Samuel Derrxe, Vitek Vencl

- Engine supplier: 

- Maserati

- Engine model: 

- Tourer2

- Car model name:

- BP3

- Wins scored:

- 0

- Podiums scored:

- 1

- Points scored:

- -

#### Blaze Point - Season 7 - 11th in WCC:

- Team CEO: 

- Lawrence Baretto

- Head of Engineering: 

- Denis Chevrier

- Drivers:

- Nikolas Karkels, Karim Ali

- Engine supplier: 

- Maserati

- Engine model: 

- Tourer3

- Car model name:

- BP4

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

### Team Mugen 無限

(also raced under names: Team Mugen, Mugen Lexus 無限, Mugen Honda 無限)

#### Team Mugen - Season 8 - 11th in WCC:

- Team CEO: 

- Satoru Nakajima

- Head of Engineering: 

- Naoki Tokunaga

- Drivers:

- Natalie Cruz, Vitek Vencl

- Engine supplier: 

- Mazda

- Engine model: 

- R12a

- Car model name:

- M08

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

#### Team Mugen - Season 9 - 11th in WCC:

- Team CEO: 

- Satoru Nakajima

- Head of Engineering: 

- Naoki Tokunaga

- Drivers:

- Natalie Cruz, Vitek Vencl

- Engine supplier: 

- Mazda

- Engine model: 

- R12b

- Car model name:

- M09

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

#### Mugen Lexus 無限 - Season 16 - 9th in WCC:

- Team CEO: 

- Satoru Nakajima

- Head of Engineering: 

- Ayao Komatsu

- Drivers:

- Oliver Bearman, Chris Brownlee

- Engine supplier: 

- Lexus

- Engine model: 

- L7

- Car model name:

- M16

- Wins scored:

- 1

- Podiums scored:

- 3

- Points scored:

- -

#### Mugen Lexus 無限 - Season 17 - 6th in WCC:

- Team CEO: 

- Satoru Nakajima

- Head of Engineering: 

- Ayao Komatsu

- Drivers:

- Oliver Bearman, Chris Brownlee

- Engine supplier: 

- Lexus

- Engine model: 

- L8

- Car model name:

- M17

- Wins scored:

- 1

- Podiums scored:

- 3

- Points scored:

- -

#### Mugen Honda 無限 - Season 18 - 8th in WCC:

- Team CEO: 

- Satoru Nakajima

- Head of Engineering: 

- Ayao Komatsu

- Drivers:

- Oliver Bearman, Kamui Kobayashi

- Engine supplier: 

- Honda

- Engine model: 

- CXR-1000

- Car model name:

- MH-18

- Wins scored:

- 1

- Podiums scored:

- 5

- Points scored:

- -

### Audi Sport

(previously raced under the name: NEOM Audi Sport)

Audi had been in Formula X for years before they ever had a team of their own. The Audi power unit joined the grid as a supplier partnership with Raven Racing, a midfield team the manufacturer quietly backed through several seasons of upper-midfield results. When the opportunity came to buy the operation outright at the end of Season 16, Audi took it. The garage was already running their engine. The drivers were already under contract. The head of engineering's department had spent years working with Audi hardware. It looked, on paper, like the cleanest possible takeover.

The expectations matched. Under new CEO Felix Rastt, with NEOM coming in as title sponsor to bankroll the transition, the team entered Season 17 as NEOM Audi Sport with a genuinely serious driver pairing: Charles Csuz, one of the longest-serving veterans on the grid, alongside Samuel Dan, the two-time World Champion whose career was winding down but whose reputation was not. A full manufacturer effort, properly funded, with a known engine and experienced hands in the seats — the boardroom had every right to expect a top-half finish.

They got eighth. Samuel Dan retired from Formula X at season's end without the podium farewell he probably deserved. Season 18 brought a reshuffled driver line-up — Csuz partnered with Theo Thomas — and a finish of ninth, one position worse. No wins across either season. Three podiums each year. The results were not catastrophic, but they were not what the badge on the garage had promised.

Rather than treating this as failure, Audi treated it as an incomplete first draft. NEOM's title sponsorship ended ahead of Season 19, and the team rebranded to the cleaner, simpler Audi Sport. Rastt stepped aside. In his place came **James Vowles**, the engineer who had built Raven Racing's technical department from the very first season of Formula X, left for more than a decade, and now returned to run the whole operation. Jonathan Wheatley joined as head of engineering. Pascal Wehrlein, disillusioned with Jaguar, signed a multi-season deal. Samuel W. Moon was promoted from the Audi Academy — the team had quietly been running a junior programme the whole time.

The second draft is underway. Whether it produces the result the first one promised remains to be seen, but the team has done something most factory efforts struggle to do after a slow start: admitted the initial attempt wasn't working and restructured without panicking. Audi has patience, at least. Whether they have a winning car is the question the grid will answer.

**Fun fact:** When James Vowles walked into the CEO's office ahead of Season 19, it was the same garage he had walked out of eleven seasons earlier — he had been the team's head of engineering from its first-ever race, back when it was called Raven Racing.

#### NEOM Audi Sport - Season 17 - 8th in WCC:

- Team CEO: 

- Felix Rastt

- Head of Engineering: 

- Bruno Famin

- Drivers:

- Samuel Dan, Charles Csuz

- Engine supplier: 

- Audi (factory support)

- Engine model: 

- Revv 1a

- Car model name:

- Q-Tron17

- Wins scored:

- 0

- Podiums scored:

- 3

- Points scored:

- -

#### NEOM Audi Sport - Season 18 - 9th in WCC:

- Team CEO: 

- Felix Rastt

- Head of Engineering: 

- Bruno Famin

- Drivers:

- Charles Csuz, Theo Thomas

- Engine supplier: 

- Audi (factory support)

- Engine model: 

- Revv 1b

- Car model name:

- Q-Tron18

- Wins scored:

- 0

- Podiums scored:

- 3

- Points scored:

- -

#### Audi Sport - Season 19 - 5th in WCC:

- Team CEO: 

- James Vowles

- Head of Engineering: 

- Jonathan Wheatly

- Drivers:

- Pascal Wehrlein, Samuel William Moon

- Engine supplier: 

- Audi (factory support)

- Engine model: 

- Revv 2a

- Car model name:

- RQ19

- Wins scored:

- 1

- Podiums scored:

- 5

- Points scored:

- 226
#### Audi Sport - Season 20 - XX in WCC:

- Team CEO: 

- James Vowles

- Head of Engineering: 

- Johnatan Wheatly

- Drivers:

- Pascal Wehrlein, Samuel William Moon

- Engine supplier: 

- Audi (factory support)

- Engine model: 

- Revv 2b

- Car model name:

- RQ20

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

### Racing Endstone Renault Automotive

(also known as Racing ERA - abbriviation)

Racing E.R.A. was never meant to last. When Damian Walker sold his majority stake in Endstone Automotive ahead of Season 7, Renault were not yet ready to take the operation over outright. What they needed was a bridge — a single season to complete the financial and structural transition from the old privateer team to the factory-backed outfit that would succeed it. Racing E.R.A. was that bridge, built for exactly one purpose and for exactly one season.

The name itself acknowledged the arrangement. The acronym stood for **Racing Endstone Renault Automotive** — a phrase that read less like a team identity than a legal description of the three parties involved in the handover. James Piquet took over as CEO. Otmar Szafnauer replaced Théo Pourschiere in the engineering department. The Renault engine partnership, already in place since Season 5, deepened further. The new car, the ERA-712, was essentially an evolution of what Endstone had been running in its final seasons.

Season 7 was the longest championship in Formula X history — thirty races across an expanded calendar — and Racing E.R.A. spent most of it in the bottom third. They finished ninth on 115 points, scored no wins, no podiums, and a single fastest lap. Joe Leech continued from the Endstone era. A rookie named Andrea Ivanicova took the second seat; her season was quiet by the standards of what her career would later become, but her presence on the grid that year was the clearest signal of where the team was going to look for its future once the Renault takeover was complete.

At season's end, Renault bought the rest of the facilities. Alpine took the grid slot in Season 8 as a fresh tenant with new leadership, new ambitions, and — for the first time — no ghost of Endstone in the building. Racing E.R.A. had served its purpose and disappeared.

**Fun fact:** Racing E.R.A. is the only team in Formula X history whose name was literally a three-party acronym — Racing Endstone Renault Automotive — and the only team whose entire existence lasted a single season by design rather than by failure.

#### Racing Endstone Renault Automotive - Season 7 - 9th in WCC:

- Team CEO: 

- James Piquet

- Head of Engineering: 

- Otmar Szafnauer

- Drivers:

- Joe Leech, Andrea Ivanicova

- Engine supplier: 

- Renault

- Engine model: 

- A12-V12

- Car model name:

- ERA-712

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

### Alpha Tauri

AlphaTauri arrived on the opening grid of Formula X as the junior partner in the Red Bull corporate family — the satellite operation, the development team, the one that wasn't supposed to outscore the senior garage. They did anyway.

Under CEO Fred Vasseur and head of engineering Laurent Mekies, AlphaTauri ran Jaguar power in the AT01 and paired the experienced Simon Dunco with rookie Richard Kantorak. The expectations were modest: stay out of trouble, develop talent, finish somewhere in the back half of the grid, and let RedBull Racing chase the podiums. The team finished sixth in the Constructors' Championship with 182 points — forty points clear of RedBull in ninth, and ahead of Raven Racing and Stellaris to boot. For a first-year operation running the sport's most troubled engine partnership, it was a genuinely strong debut.

The Jaguar engine was already the grid's weak link even before the season started. CycloneFox Motorsport had been expected to run Jaguar power for the opening campaign and had pulled out at the last minute, switching hastily to Velocity-Tec engines before the first race. AlphaTauri, committed by contract and without the same flexibility, ran the Jaguar units anyway — and got respectable results despite them. When the Jaguar engine programme's finances collapsed after the season, the news read like a vindication of CycloneFox's caution and a condemnation of AlphaTauri's fate. The team that had worked hardest with Jaguar ended up paying the price for staying.

Volkswagen were already circling before the final races had been run. By the time the championship closed, the buyout was effectively a matter of signatures, and the AlphaTauri name would not appear on a Formula X grid again. What the team had been — a functional, well-run midfield operation with a competent CEO, a sharp engineering department, and a driver pairing that delivered — disappeared along with it. The car was replaced, the engine was replaced, the management was replaced, and the name was replaced. The slot survived; the team didn't.

AlphaTauri is best remembered for what it almost was: the satellite programme that could have grown into something real if the platform underneath it had been stable enough to build on. Instead, it became the first team in Formula X history to disappear after a single season — not through its own failures, but through the failures of everyone it was tied to.

**Fun fact:** Jaguar eventually did return to Formula X as a full factory team — fifteen seasons later, in Season 16, they won the Constructors' Championship in their debut year. But they did it with BMW power, not Jaguar. The in-house Jaguar engine programme wouldn't restart until Season 18, nearly two decades after AlphaTauri had been left holding the original one.

#### Alpha Tauri - Season 1 - 6th in WCC:

- Team CEO: 

- Fred Vasseur

- Head of Engineering: 

- Laurent Mekies

- Drivers:

- Simon Dunco, Richard Kantorak

- Engine supplier: 

- Jaguar

- Engine model: 

- Scar001

- Car model name:

- AT01

- Wins scored:

- 0

- Podiums scored:

- 4

- Points scored:

- -

### PulseX

When Volkswagen completed their buyout of the collapsing AlphaTauri programme ahead of Season 2, the pitch was straightforward. A rebrand would give the team the stability it had lacked under the failing Jaguar engine deal. Extra factory money, engineering, and resources — the sort of package that usually turns a midfield operation into something better. PulseX was supposed to be what AlphaTauri could have been with the right engine behind it.

It turned out to be worse in almost every measurable way.

The management reshuffle accompanying the takeover replaced Fred Vasseur with Jules Bianchi in the CEO chair and Laurent Mekies with Oliver Oaks as head of engineering — a pairing that would never work at any other team, before or since. Oaks in particular was an inexperienced hire for a factory-backed outfit, and the Volkswagen power unit never found competitive form. What had been a respectable sixth-place AlphaTauri in Season 1 became a distant tenth as PulseX in Season 2, despite the substantial increase in budget. The drivers — Simon Dunco and Richard Kantorak — were the same ones who had scored the team's previous finish. Only the badge and the backing had changed, and both of them had made things worse.

The season did produce one moment worth remembering. Simon Dunco scored a race win in the second season of Formula X, a result that has since become a footnote in the wider championship but one that represented the entirety of PulseX's victory column. No other driver would ever win a race in the team's colours.

Season 3 brought further decline — another tenth-place finish, this time with no wins and no podiums — and the team's problems began to compound at the driver level. Richard Kantorak's on-track behaviour and personal finances both deteriorated through the season. By the time the championship closed, he had accumulated roughly two million euros of personal debt and had drawn enough penalties for dangerous driving that the commission banned him from Formula X competition outright. It remains one of the more conspicuous exits in the sport's history.

Samuel Kollar arrived from RedBull for Season 4 as a reclamation project, hoping that a change of scenery would revive a career that had stalled. It didn't. PulseX's finances, already strained, couldn't survive a lead driver who couldn't score points, and halfway through the season the team ran out of money and ran out of drivers in almost the same week. They withdrew from the championship and never returned.

**Fun fact:** Simon Dunco's Season 2 victory was the only race win in PulseX's entire existence — one win across three seasons, scored by the only driver who stayed with the team from start to finish.

#### PulseX - Season 2 - 10th in WCC:

- Team CEO: 

- Jules Bianchi

- Head of Engineering: 

- Oliver Oaks

- Drivers:

- Simon Dunco, Richard Kantorak

- Engine supplier: 

- VolksWagen

- Engine model: 

- FVW-1

- Car model name:

- PX01

- Wins scored:

- 1

- Podiums scored:

- 2

- Points scored:

- -

#### PulseX - Season 3 - 10th in WCC:

- Team CEO: 

- Jules Bianchi

- Head of Engineering: 

- Oliver Oaks

- Drivers:

- Simon Dunco, Richard Kantorak

- Engine supplier: 

- VolksWagen

- Engine model: 

- FVW-2

- Car model name:

- PX02

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

#### PulseX - Season 4 - 11th in WCC:

- Team CEO: 

- Jules Bianchi

- Head of Engineering: 

- Oliver Oaks

- Drivers:

- Simon Dunco, Samuel Kollar

- Engine supplier: 

- VolksWagen

- Engine model: 

- FVW-3

- Car model name:

- PX03

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

### VolksWagen I.D. Racing Team

Volkswagen's third attempt at Formula X was meant to be the one that worked. Their first involvement had been an engine partnership with AlphaTauri's successor, PulseX — a close arrangement but not a factory operation, and one that ended with the team collapsing in on itself halfway through its third season. Two seasons later, with the paddock assuming VW were done with the sport, the manufacturer announced a return. This time would be different. This time it would be a full works team: their name on the garage, their engineers in the pit wall, their money underwriting the entire operation. VW I.D. Racing Team was the complete commitment VW had never made before.

It lasted one season.

The operation was staffed with real pedigree. Oscar Thompson took the CEO role. Laurent Mekies, the head of engineering who had set up AlphaTauri on the opening grid of Formula X, returned to run the engineering department for the team that shared his original project's corporate DNA. The ID7x chassis ran a twin-turbo Volkswagen power unit developed for the GEN 3 regulations. The driver pairing was modest but experienced: Simon Dunco, already a Formula X veteran of seven seasons, and Damian Walker, the founder of Endstone Automotive who had sold his stake in his own team to chase one final drive before retirement.

The results never came. VW I.D. finished tenth in the Constructors' Championship with seventy-eight points and no wins, no podiums. The twin-turbo VW engine was uncompetitive against the bespoke units the top teams were fielding, and the chassis could not flatter its limitations. The team was already running below expectations when round 29 at Sun Island Grand Prix arrived. The circuit's safety provisions were minimal; it was one of several new tracks rushed onto the calendar to support the expanded thirty-race season. Walker lost control, hit the barriers, and died from his injuries in hospital. The team finished the season without him.

Season's end confirmed what the results had already suggested. VW I.D. Racing Team was bankrupt, the full factory commitment having drained the manufacturer's budget faster than the engine programme could develop. Volkswagen withdrew from Formula X for the third and final time. Thompson left the sport along with the team. No works VW operation has returned since.

**Fun fact:** Laurent Mekies was the head of engineering on both the first and the last Volkswagen-affiliated team in Formula X history — AlphaTauri in Season 1 and VW I.D. Racing Team in Season 7. Six seasons apart, same engineer, same corporate family, same outcome.

#### VW I.D. Racing Team - Season 7 - 10th in WCC:

- Team CEO: 

- Oscar Thompson

- Head of Engineering: 

- Laurent Mekies

- Drivers:

- Simon Dunco, Damian Walker

- Engine supplier: 

- VolksWagen (factory support)

- Engine model: 

- FVW-4twc

- Car model name:

- ID7x

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

### Renault Sport

For a decade, Alpine had been the garage that survived on loans. The books were chronically in the red. Every season ended with another round of borrowing to cover the next one's budget. The team raced, the team produced respectable midfield results, and the team quietly accumulated debt. What the team did not do was win often enough to change any of it.

Season 18 changed the picture. Alpine scored four race wins — more than they had managed across any three previous seasons combined — and finished seventh in the Constructors' Championship. Anthon Kubica won at Grand Lluvia. Matthew Stevens, who had joined the team on a half-price contract because Alpine simply could not afford his full one, pulled an unexpected victory at Canyon Giant. The prize money started to look, for the first time, like something other than a repayment plan.

Renault responded by going all in. Ahead of Season 19, the parent manufacturer took full factory control, rebranded the operation as Renault Sport, and committed to running it as a works team rather than a subsidised satellite. Leon Jean-Pierre Salot, who had taken the CEO role the previous season, stayed on. The driver pairing — Kubica and Stevens — stayed on. The Renault engine, which had powered this garage continuously since Endstone first switched to it fourteen seasons ago, stayed on. What changed was ambition and identity: the badge on the sidepod finally matches the engine in the back of the car.

Frederic LaRossa joined as head of engineering, replacing Yuri Vikennen. LaRossa brings a long pedigree — CycloneFox, Everest, Yamaha — to a team that has spent most of its life without that kind of CV in the engineering department.

**Fun fact:** Matthew Stevens's Season 18 deal was a half-price contract because Alpine couldn't afford him at full rate. His Canyon Giant win helped generate enough prize money for the team to clear its immediate shortfall — and for Renault Sport to sign him for Season 19 at full contract price. A mid-season win that paid for itself.

#### Renault Sport - Season 19 - 4th in WCC:

- Team CEO: 

- Leon Jean-Pierre Salot

- Head of Engineering: 

- Frederic LaRossa

- Drivers:

- Anthon Kubica, Matthew Stevens

- Engine supplier: 

- Renault (factory support)

- Engine model: 

- A5200-BTT

- Car model name:

- R19

- Wins scored:

- 4

- Podiums scored:

- 13

- Points scored:

- 315
#### Renault Sport - Season 20 - XX in WCC:

- Team CEO: 

- Leon Jean-Pierre Salot

- Head of Engineering: 

- Frederic LaRossa

- Drivers:

- Anthon Kubica, Matthew Stevens??

- Engine supplier: 

- Renault (factory support)

- Engine model: 

- A5300-BTT

- Car model name:

- R20

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

### Honda

Honda have been in Formula X almost as long as Formula X has existed. From Season 2 onwards, Honda engines powered Stellaris through the most successful period in that team's history — three consecutive Constructors' Championships in Seasons 3, 4, and 5, with Adrian Newey designing the car and Jodie Higgins driving it. For eight seasons, Honda were one of the grid's defining engine programmes. Then, at the end of Season 9, they left. The partnership with Stellaris had run its course, and Honda withdrew from the sport entirely rather than carry the programme forward alone.

It took eight seasons for them to come back, and another two to commit properly. Season 18 saw Honda return as an engine supplier through a partnership with Team Mugen — the resurrected Japanese outfit that Satoru Nakajima had kept alive across multiple reinventions. The arrangement worked well enough. Mugen Honda finished eighth in the Constructors' Championship, scored a win, took five podiums, and positioned itself as a genuine midfield operation. Honda saw enough to make the next decision.

Ahead of Season 19, Honda purchased the Mugen facilities outright. The Honda name takes over the garage, the Mugen era closes, and for the first time in nineteen seasons of Formula X, the manufacturer will field a team of its own. Ayao Komatsu — previously the head of engineering at Mugen Honda — steps up to the CEO role. Ido Takada, an engineer whose career has trailed Toyota power units across multiple paddock slots over the years, takes over engineering. The drivers, Kamui Kobayashi and Oliver Bearman, carry over from the Mugen Honda era.

It took Honda nineteen seasons to arrive as a works team. The badge is new. The pedigree is not.

**Fun fact:** Honda won three consecutive Constructors' Championships as an engine supplier to Stellaris — Seasons 3, 4, and 5 — more than a decade before they ever fielded a team of their own in Formula X.

#### Honda - Season 19 - 9th in WCC:

- Team CEO: 

- Ayao Komatsu

- Head of Engineering: 

- Ido Takada

- Drivers:

- Kamui Kobayashi, Oliver Bearman

- Engine supplier: 

- Honda (factory support)

- Engine model: 

- CXR-2000

- Car model name:

- H-19

- Wins scored:

- 1

- Podiums scored:

- 2

- Points scored:

- 118
#### Honda - Season 20 - XX in WCC:

- Team CEO: 

- Ayao Komatsu

- Head of Engineering: 

- Ido Takada

- Drivers:

- Kamui Kobayashi, Oliver Bearnan??

- Engine supplier: 

- Honda (factory support)

- Engine model: 

- CXR-2100

- Car model name:

- H-20

- Wins scored:

- 0

- Podiums scored:

- 0

- Points scored:

- -

---

# Part VII — Driver line-ups by season

_Verbatim from the drivers history document. Entries marked `??` were not fully confirmed at time of writing._

## Driver pairings per team per season:

### Season 1

Ferrari — Natalie Cruz / Samuel Frinz

AlphaTauri — Simon Dunco / Richard Kantorak

McLaren — Samuel Kollar / Matthew Stevens

Everest Motorsport — John Macak / Brychta Gonval

Cyclone Fox Motorsport — Samuel Dan / Andrew Merimen

Raven Racing — Mateo Riccu / Nicolas Karkels

RedBull Racing — Charles Csuz / Chris Brownlee

Stellaris — Jodie Higgins / Elliot Higgins

Velocity Racing — Darius Kucej / Anton Yakushev

### Season 2

Ferrari — Natalie Cruz / Samuel Frinz

PulseX — Simon Dunco / Richard Kantorak

McLaren — Samuel Kollar / Matthew Stevens

Everest — John Macak / Elliot Higgins

Cyclone Fox Motorsport — Samuel Dan / Andrew Merimen

Endstone Automotive — Eric Villenueve / Damian Walker

Raven Racing — Mateo Riccu / Nicolas Karkels

RedBull Racing— Charles Csuz / Brychta Gonval

Stellaris — Jodie Higgins / Chris Brownlee

Velocity Racing — Darius Kucej / Anton Yakushev

### Season 3

Ferrari — Natalie Cruz / Samuel Frinz

PulseX — Simon Dunco / Richard Kantorak

McLaren — Matthew Stevens / Mark Gemers

Everest Motorsport — John Macak / Elliot Higgins

Cyclone Fox Motorsport — Samuel Dan / Andrew Merimen

Endstone Automotive — Eric Villenueve / Vitek Vencl

Raven Racing — Charles Csuz / Ramon Pooken

RedBull Racing — Nicolas Karkels / Samuel Kollar

Stellaris — Jodie Higgins / Chris Brownlee

Velocity Racing — Darius Kucej / Anton Yakushev

### Season 4

Ferrari — Natalie Cruz / Samuel Frinz

PulseX — Simon Dunco / Samuel Kollar

McLaren — Mark Gemers / Matthew Stevens

Everest Motorsport — John Macak / Elliot Higgins

Cyclone Fox Motorsport — Samuel Dan / Andrew Merimen

Endstone Automotive — Eric Villenueve / Damian Walker

Blaze Point — Samuel Derrxe / Karim Ali

Raven Racing — Charles Csuz / Ramon Pooken

RedBull Racing — Nicolas Karkels / Vitek Vencl

Stellaris Racing — Jodie Higgins / Chris Brownlee

Velocity Racing — Darius Kucej / Anton Yakushev

### Season 5

Formula Ferrari — Natalie Cruz / Mateo Riccu

McLaren — Mark Gemers / Matthew Stevens

Everest Motorsport — John Macak / Elliot Higgins

Cyclone Fox Motorsport — Samuel Dan / Andrew Merimen

Endstone Automotive — Joe Leech / Damian Walker

Blaze Point — Samuel Derrxe / Karim Ali

Raven Racing — Charles Csuz / Theo Thomas

RedBull Racing — Nicolas Karkels / Ramon Pooken

Stellaris GPRT — Jodie Higgins / Chris Brownlee

Vanwall Racing — Darius Kucej / Anton Yakushev

### Season 6

Formula Ferrari — Mateo Riccu / Samuel Frinz

McLaren FXRT — Mark Gemers / Matthew Stevens

Everest Motorsport — John Macak / Eric Villenueve

NEOM Cyclone Fox Motorsport — Samuel Dan / Andrew Merimen

Endstone Automotive — Joe Leech / Damian Walker

Blaze Point — Samuel Derrxe / Vitek Vencl

Raven Racing — Charles Csuz / Natalie Cruz

Aston Martin RedBull Racing — Anton Yakushev / Theo Thomas

Stellaris GPRT — Jodie Higgins / Chris Brownlee

Vanwall Racing — Darius Kucej / Elliot Higgins

### Season 7

Formula Ferrari — Mateo Riccu / Samuel Frinz

VW I.D. Racing Team — Simon Dunco / Damian Walker

McLaren FXRT — Mark Gemers / Matthew Stevens

Everest Motorsport — John Macak / Samuel Derrxe

NEOM Cyclone Fox Motorsport — Samuel Dan / Andrew Merimen

Racing Endstone Renault Automotive — Joe Leech / Andrea Ivanicova

Blaze Point — Nicolas Karkels / Karim Ali

Raven Racing — Ramon Pooken / Elliot Higgins

Aston Martin RedBull Racing — Theo Thomas / Anton Yakushev

Stellaris GPRT — Jodie Higgins / Chris Brownlee

Vanwall Racing — Darius Kucej / Charles Csuz

### Season 8

Formula Ferrari — Mateo Riccu / Samuel Frinz

Lotus Formula X — Andrea Ivanicova / Karim Ali

McLaren FXRT — Mark Gemers / John Macak

Everest Motorsport — Matthew Stevens / Samuel Derrxe

NEOM Cyclone Fox Motorsport — Samuel Dan / Andrew Merimen

Alpine — Joe Leech / Eric Villenueve

Team Mugen — Natalie Cruz / Vitek Vencl

Raven Racing — Ramon Pooken / Elliot Higgins

Aston Martin RedBull Racing — Theo Thomas / Anton Yakushev

Stellaris GPRT — Jodie Higgins / Chris Brownlee

Vanwall Racing — Darius Kucej / Charles Csuz

### Season 9

Formula Ferrari — Mateo Riccu / Samuel Frinz

Lotus Formula X— Andrea Ivanicova / Karim Ali

McLaren FXRT — Mark Gemers / John Macak

Everest Motorsport — Matthew Stevens / Samuel Derrxe

NEOM Motorsport - CycloneFox — Samuel Dan / Andrew Merimen

Alpine — Joe Leech / Eric Villenueve

Team Mugen — Natalie Cruz / Vitek Vencl

Raven Racing — Ramon Pooken / Elliot Higgins

Aston Martin RedBull Racing — Theo Thomas / Anton Yakushev

Stellaris GPRT — Jodie Higgins / Chris Brownlee

Vanwall Racing — Darius Kucej / Charles Csuz

### Season 10

Formula Ferrari — Mateo Riccu / Samuel Frinz

Lotus Formula X— Andrea Ivanicova / Samuel Dan

McLaren FXRT — Mark Gemers / John Macak

Everest Motorsport — Matthew Stevens / Karim Ali

CycloneFox Cadillac — Andrew Merimen / Simon Dunco

Alpine — Joe Leech / Eric Villenueve

Raven Racing — Ramon Pooken / Samuel Derrxe

Aston Martin RedBull Racing — Theo Thomas / Anton Yakushev

Stellaris GPRT — Chris Brownlee / Elliot Higgins

Vanwall Racing — Darius Kucej / Charles Csuz

### Season 11

Formula Ferrari — Mateo Riccu / Samuel Frinz

Lotus Formula X — Andrea Ivanicova / Samuel Dan

McLaren FXRT — Mark Gemers / John Macak

Everest Motorsport — Matthew Stevens / Andrew Merimen

CycloneFox Cadillac — Simon Dunco / Karim Ali

Alpine — Joe Leech / Eric Villenueve

Raven Racing — Ramon Pooken / Samuel Derrxe

Aston Martin RedBull Racing — Theo Thomas / Anton Yakushev

Stellaris GPRT — Chris Brownlee / Elliot Higgins

Vanwall Racing — Darius Kucej / Charles Csuz

### Season 12

Formula Ferrari — Mateo Riccu / Jodie Higgins

Lotus Formula X — Andrea Ivanicova / Samuel Dan

McLaren FXRT — Mark Gemers / John Macak

Everest Motorsport — Matthew Stevens / Andrew Merimen

Toyota — Joe Leech / Karim Ali

Alpine — Anton Yakushev / Eric Villenueve

Raven Racing — Ramon Pooken / Kimi Antonelli

Aston Martin RedBull Racing — Theo Thomas / Chris Brownlee

Stellaris Mercedes — Elliot Higgins / Samuel Derrxe

Vanwall Racing — Darius Kucej / Charles Csuz

### Season 13

Formula Ferrari — Mateo Riccu / Jodie Higgins

Lotus Formula X— Andrea Ivanicova / Samuel Dan

McLaren FXRT — John Macak / Joe Leech

Everest Motorsport — Matthew Stevens / Andrew Merimen

Toyota — Mark Gemers / Karim Ali

Alpine — Anton Yakushev / Eric Villenueve

Raven Racing — Ramon Pooken / Kimi Antonelli

Aston Martin RedBull Racing  — Theo Thomas / Chris Brownlee

Mercedes-Benz Autosport — Elliot Higgins / Samuel Derrxe

Vanwall Racing — Darius Kucej / Charles Csuz

### Season 14

Formula Ferrari — Jodie Higgins / Kimi Antonelli

Lotus Formula X — Andrea Ivanicova / Samuel Dan

McLaren FXRT — John Macak / Darius Kucej

Everest Motorsport — Matthew Stevens / Andrew Merimen

Toyota — Karim Ali / Samuel Derrxe

Alpine — Anton Yakushev / Ramon Pooken

Raven Racing — Mark Gemers / Chris Brownlee

Aston Martin RedBull Racing — Mateo Riccu / Theo Thomas

Mercedes-Benz Autosport — Elliot Higgins / Joe Leech

Vanwall Racing — Charles Csuz / Taylor Stevio

### Season 15

Formula Ferrari — Jodie Higgins / Kimi Antonelli

Lotus Formula X — Andrea Ivanicova / Samuel Dan

McLaren FXRT — John Macak / Darius Kucej

Everest Motorsport — Matthew Stevens / Andrew Merimen

Toyota BMW Motorsport — Theo Thomas / Lacy Sixth

Alpine — Anton Yakushev / Ramon Pooken

Raven Racing — Mark Gemers / Chris Brownlee

Aston Martin RedBull Racing — Mateo Riccu / Charles Csuz

Mercedes-Benz Autosport — Elliot Higgins / Joe Leech

Vanwall Racing — Samuel Kollar / Taylor Stevio

### Season 16

Formula Ferrari — Kimi Antonelli / Jodie Higgins

Lotus Formula X — Mark Gemers / Hoki Hoshi

McLaren FXRT — John Macak / Darius Kucej

Everest Motorsport — Matthew Stevens / Andrew Merimen

Jaguar — Theo Thomas / Lacy Sixth

Yamaha Racing — Valentino Rossi / Andrea Ivanicova

Alpine — Anton Yakushev / Ramon Pooken

Mugen Lexus 無限 — Oliver Bearman / Chris Brownlee

Raven Racing — Charles Csuz / Samuel Dan

Aston Martin RedBull Racing — Mateo Riccu / Liam Lawson

Mercedes-Benz Autosport — Joe Leech / Logan Sargeant

Vanwall Racing — Taylor Stevio / Sukar Jaka

### Season 17

Formula Ferrari — Kimi Antonelli / John Macak

Lotus Formula X — Mark Gemers / Jodie Higgins

McLaren FXRT — Darius Kucej / Bruno Senna

Everest Motorsport — Matthew Stevens / Andrew Merimen

Jaguar — Lacy Sixth / Theo Thomas

Yamaha Racing — Valentino Rossi / Andrea Ivanicova

Alpine — Anton Yakushev / Anthon Kubica

Mugen Lexus 無限 — Oliver Bearman / Chris Brownlee

NEOM Audi Sport — Samuel Dan / Charles Csuz

Aston Martin RedBull Racing — Liam Lawson / Pascal Wehrlein

Mercedes-Benz Autosport — Joe Leech / Elliot Higgins

### Season 18

Formula Ferrari — Kimi Antonelli / John Macak

House Lotus — Jodie Higgins / Mark Gemers

McLaren XRace — Joe Leech / Chris Brownlee

Everest Motorsport — Andrew Merimen / Mark Rosberg

Jaguar — Lacy Sixth / Pascal Wehrlein

Yamaha Racing — Valentino Rossi / Carlos Alonso

Alpine — Anthon Kubica / Matthew Stevens

Mugen Honda 無限 — Oliver Bearman / Kamui Kobayashi

NEOM Audi Sport — Charles Csuz / Theo Thomas

Aston Martin RedBull Racing — Liam Lawson / Elliot Higgins

### Season 19

Formula Ferrari — Kimi Antonelli / John Macak

House Lotus — Jodie Higgins / Andrew Merimen

McLaren XRace — Bruno Senna / Chris Brownlee

Everest Motorsport— Mark Rosberg / Elliot Higgins

Jaguar — Lacy Sixth / Hoki Hoshi

Nihon Design Yamaha — Valentino Rossi / Carlos Alonso

Renault Sport — Anthon Kubica / Matthew Stevens

Honda — Kamui Kobayashi / Oliver Bearman

Audi Sport — Pascal Wehrlein / Samuel W. Moon

Aston Martin — Theo Thomas / Jaan Mardenborough

Team Stellaris — Charles Csuz / Mick Schumacher

### Season 20

Formula Ferrari — Kimi Antonelli / John Macak??

House Lotus — Jodie Higgins / Andrew Merimen??

McLaren XRace — Bruno Senna / Chris Brownlee??

Everest Motorsport — Mark Rosberg?? / Elliot Higgins??

Jaguar — Lacy Sixth?? / Hoki Hoshi??

Nihon Design Yamaha — Valentino Rossi / Carlos Alonso

Renault Sport — Anthon Kubica / Matthew Stevens??

Honda — Kamui Kobayashi / Oliver Bearman??

Audi Sport — Pascal Wehrlein / Samuel W. Moon

Aston Martin — Theo Thomas?? / Jaan Mardenborough??

Team Stellaris — Charles Csuz?? / Mick Schumacher??

*drivers with ?? are not 100% confirmed by the team to race in that seat for that season, by likely

## Drivers that made it to Formula X over the seasons (until Season 19)

---

_End of codex._