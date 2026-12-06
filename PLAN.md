# Forza World 3.0: the plan

For Sam. Written on 2026-12-04 by Claude in chat, from your brief of 2 December and your answers of 4 December. **All of it is built, in stages 0 to 8 (2026-12-04 to 2026-12-06), one pull request each; `ROADMAP.md` says where each stands.** Section 4.13 and stage 7 were added on 2026-12-05, from your answers on stage 6. It describes every page and the order of building, so that you can strike or change a line before it costs anything.

**How to read it.** Sections 1 to 3 are what is agreed. Section 4 is every page: what it shows, which version each part comes from, and what is left out. A line under *Left out* is a proposal, and it is the place to say no. Section 8 is the order of building, with a stop after every stage.

## 1. What 3.0 is

One system for three jobs.

| Room | The job | Doors |
|---|---|---|
| The record | Read: who raced, who won, when | Championships, Paddock, Timeline, Hall of fame |
| The newsroom | Follow: the story as the papers tell it | Newsroom |
| Race control | Run: enter results, sign drivers, end seasons, write posts | Race control |

Home stands in front of all three.

**The world comes first.** 44 of your 99 drivers, 15 of 42 constructors and 13 of 44 manufacturers raced in both series, so no page locks you inside one series. A **series switch** (All, Formula X, Formula S, and every later series) narrows a list, the timeline, the hall of fame and the newsroom, and stays set as you move around.

## 2. What is settled

| # | Decision | Whose, when |
|---|---|---|
| 1 | 3.0 is built in its own folder, `IFMA v3.0`. Versions 1.6 and 2.0 stay untouched as the archive. | Sam, 2 Dec |
| 2 | Seven doors: Home, Championships, Paddock, Timeline, Hall of fame, Newsroom, Race control. | Sam, 4 Dec |
| 3 | "User panel" means Race control. | Sam, 4 Dec |
| 4 | Series colours: Formula X red, Formula S green, Endurance blue. Every later series gets a colour of its own. | Sam, 4 Dec |
| 5 | Car pictures come from Astra: one for each car type 1.6 offered as a preset. | Sam, 4 Dec |
| 6 | No "Customize" buttons. Every page has one composed layout. | Sam, 4 Dec |
| 7 | The look is 2.0's motorsport look, a little quieter. Colour separates things only where it means something. No glow, no glass, no purple. | Sam, 30 Nov and 2 Dec |
| 8 | You see every stage before the next one starts. | Sam, 4 Dec |
| 9 | No data is asked of you. | Sam, 30 Nov |

## 3. The frame

What every page shares.

- **Top bar:** the mark and "Forza World", the six reading doors, search, Day and Night, and a button into Race control.
- **Second row:** the parts of the door you are in (in Paddock: Drivers, CEOs, Directors, Constructors, Manufacturers, Circuits) and, where it applies, the series switch.
- **Search:** press `/` anywhere. It finds drivers, people, teams under every name they raced as, manufacturers, circuits, seasons and papers.
- **Edit link:** every reading page has one quiet link to its form in Race control. Nothing else on a reading page edits.
- **Keys:** the left and right arrows step to the season or round beside the open one.
- **Addresses** start with the door: `/paddock/drivers/14`, `/championships/formula-x/season/19`, `/hall-of-fame`, `/newsroom/helios`, `/race-control/...`. The addresses of 1.6 and 2.0 forward to the new ones.

## 4. The pages

### 4.1 Home

**Shows**

1. The wordmark and five world figures: championships, circuits, constructors, drivers, races raced.
2. One card for each championship: its car picture in its colour, name, league, whether a season is running, the reigning drivers' and constructors' champions, and the way in.
3. The timeline as a slim strip.
4. Coming up: the next unraced round of every running season. Beside it, the running seasons with their teams and rounds done.
5. Figure tiles: circuits, drivers, constructors, races this year, rounds scheduled and rounds with a result.
6. The newsstand: each paper's cover with its latest headlines.

**From** 1.6 home (1, 3, 4, 5, 6). 2.0 and Astra (the champions in 2). Astra (the pictures).

**Left out** Edit layout, Add widget and Reset. The wallpaper photo and the moving background. The Quick links widget: the top bar does its job.

### 4.2 Championships

**Shows**

1. The title with the world figures.
2. The row of championship cards: picture, name, league, running state, a short description, the reigning champions, Enter. "New championship" is the last card and opens its form in Race control.
3. Five leagues: Masterclass, Professional, Extra, 4th League, Experimental, each with its class, its licence points for the title and its prize. Drag a championship between leagues, or within one to order the cards.

**From** 1.6, whole. Touch-ups: the pictures, the championship's own colour in place of the league's, the reigning champions, a plainer ladder.

**Left out** Nothing.

### 4.3 A championship

**Shows**

1. A banner: picture, name, league, running state, the one-sentence description.
2. Figures: seasons, eras, constructors, drivers, races raced, circuits.
3. The reigning champions, and the champions of every season as one row of liveries.
4. Its timeline, slim: every season a block in its era's colour. A click opens that season's overview.
5. Constructors: figures (titles, Crown Championships, super wins, wins, podiums, one-twos, double podiums) and every season across, in livery. The names a constructor raced under are grouped beneath it and open in place.
6. Drivers: figures (number, best championship place, titles, super wins, best finish, wins, podiums, fastest laps, retirements, starts) and every season across. A driver or team no longer racing is grey and upright.
7. Circuits raced on, with the rounds held at each.
8. Records of this championship: the driver and constructor points records, and the way to the Hall of fame. Beneath them, smaller: every champion with the margin it was won by, the most wins, the most successful constructors.
9. Eras and rules: each era's car, scoring and rules, and what a season changed for itself.

**From** 1.6 (1, 2, 4, 5, 6, 7, 8, 9; crowns, super wins and best finish in 5 and 6). 2.0 (3, the grouping in 5, the champions and leaders tables in 8, the eras layout in 9). Astra (a dot in every empty cell). Sam, 2026-12-04, on stage 1: the extra figures stay; the champions and leaders tables stay, full size in the Hall of fame and smaller here; retired names grey, not italic.

**Left out** The Pictures gallery: one cover picture takes its place. The drawn showcar: the picture takes its place. "New season" and "Edit" become the edit link into Race control.

### 4.4 A season

**Shows**

1. Head: championship, season number, year, era, running or finished. The drivers' and constructors' champions, and a Crown Championship where there is one.
2. Results: every driver against every round, a dot where nobody raced.
3. Title fight: 2.0's graph with a handle you drag from round to round. The standings table beside it follows the handle, so it shows the table as it stood after any round.
4. Constructors: the constructors' table with each team's line-up.
5. Grid: every team as a card (livery, logo, car, engine, its seats), and who arrived and who left since the season before.
6. Awards.
7. Stewards: penalties, penalty points, bans.
8. Car and rules: the scoring, the era's rules, what this season changed.
9. Calendar: every round with its circuit and winner, and pole and fastest lap where they are recorded.
10. In the news: the posts filed under this season.

**From** 2.0 (the layout; 1, 2, 3, 4, 7, 8, 9, 10). 1.6 (5 as "Entered teams", 6, and "Part-season standings", which becomes the dragging in 3). New: the dragging, arrivals and departures.

**Left out** The Pictures gallery. Staff check: it is a data check and moves to the season desk in Race control. The budget figure, unless the money rules are on.

### 4.5 A round

The classification, fastest lap, penalties, and both tables as they stood after the round. Arrows to the rounds beside it. **From** 2.0. **Left out** Nothing.

### 4.6 Paddock: the six lists

One list design for Drivers, CEOs, Directors, Constructors, Manufacturers and Circuits.

- **Head:** the list's name, counts as tiles (for staff: on the books, CEOs, directors, active), a find box, the series switch.
- **Nationalities:** a row of flags with counts. A click narrows the list.
- **Two views of the same rows.** *Figures* is a table; click a column to sort by it. *Career* shows every season across, in the colours of the team, with the final place in the cell and a dot where there is nothing.
- With the switch on All, the career view runs by year, so both series sit on one line.

| List | Columns in Figures |
|---|---|
| Drivers | number, flag, name, status, licence points, starts, wins, podiums, fastest laps, titles, best finish, retirements |
| CEOs, Directors | flag, name, role, team now, prestige, experience, status, seasons in post, titles and wins in post |
| Constructors | logo, flag, name with the names it raced under, status, prestige, seasons, wins, podiums, one-twos, titles |
| Manufacturers | logo, flag, name, status, seasons, teams supplied, wins and titles of those teams, series supplied |
| Circuits | name, tag, layout, type, length, pit lane, complexity, difficulty, prestige, rounds held, lap record |

**From** 1.6 (flags, sorting, figures, tiles, nationalities). 2.0 (the career view, starts). Astra (the dot).

**Left out** The Add panels on the lists ("Sign driver", "Create circuit" and the like): adding is done in Race control. The "Custom" order made by dragging rows. The Value column on drivers, unless the money rules are on.

### 4.7 Paddock: the pages behind the lists

| Page | Shows | From |
|---|---|---|
| A driver | Head with number plate, flag, status, licence. Figures: starts, wins, podiums, titles, fastest laps, super wins. Career strip. Season by season in each series, with the team. Round by round. Numbers and contracts held. In the news. Compare. | 2.0's elements. 1.6's career timeline and number. News is new. |
| A CEO or director | Head with role, prestige, team now. Posts held, as a strip and as a list. Seasons in post with their results. Achievements. In the news. | 1.6 |
| A constructor | Head with logo, flag, status, prestige. Figures. Lineage: whom it took over from, who took it over. The names it raced under, each with its seasons and figures. By championship. Season entries: season, name, engine, car, finish, wins, podiums, drivers, livery. Names over time and staff over time, as strips. History. In the news. Compare. | 1.6's page. 2.0's grouping. The logo in the head and the news are new. |
| A manufacturer | Head with logo, flag, status. Figures. Customers: every team it supplied down the side, every year across, both series, the result in livery. By championship. Engines by season. In the news. | 1.6's supply timeline, made into a grid. Both series on one page is new. |
| A circuit | Head with tag, type, length, pit lane, complexity, difficulty, prestige, and the track map where one is stored. Every round held there: season, winner, pole, fastest lap. Most successful drivers and teams. Lap record. | 2.0. The map slot is 1.6's. |

**Left out** The page of one season entry (in 1.6: line-up, results, sponsorships, staff, credit). Its line-up and results show on the season's Grid and on the constructor. Sponsorships and credit are money and stay in Race control.

### 4.8 Timeline

**Shows**

1. Years across, one lane for each championship.
2. Two zooms, as in 1.6. *Overview*: each championship is one bar, split by era. *Seasons*: every season is a block.
3. A click on a season opens its overview: champions, top three, rounds, its headline posts, and the way to the season.
4. The mark for the current year, and the era legend.

**The look is new:** flat blocks in era colours with a thin line between them. No colour fade, no glow, no car outline behind.

**One piece, three sizes:** this page; the slim strip on Home and on a championship; the thin career strip on a driver, a person, a constructor and a manufacturer.

**From** 1.6 (the system). 2.0 (the look). **Left out** The wallpaper that changes as you hover.

### 4.9 Hall of fame

**Shows**

1. The one dark room of the app, in Day and in Night.
2. The wall of champions: for each championship, every season's drivers' and constructors' champion as a plaque in livery. Crown Championships are marked.
3. Records, each as a plaque: the holder large (name, flag, number plate, the figure), the next four small beneath, and the way to the full table.
4. Four groups, as Astra sorted them: all time, single season, title margins, constructor podiums (one-twos and double podiums).
5. Drivers and constructors. The series switch narrows it.
6. 2.0's Champions table (every season's champions and the margin each title was won by) and its two leaders tables, Most wins and Most successful constructors, full size. A championship page shows them smaller (4.3, item 8).
7. Starts are a record. A figure that differs from your own record keeps its mark.

**From** 2.0 and Astra (the records). The hall is new. **Left out** Nothing.

### 4.10 Newsroom

**Shows**

1. **The feed:** one column of posts, the newest year first. A post shows its paper's badge and name, the year, the championship and season, the text set large, and the drivers and teams it names as links.
2. **The papers** down the side, as accounts: badge, name, its line, its number of posts. A click narrows the feed to one paper.
3. **Covers:** each paper's latest issue as a cover in its own style: masthead, year, lead headline.
4. **Most mentioned:** the names that appear most in the year shown.
5. **A paper's page:** its cover as a banner, what it covers, its figures, its issues by year, its posts.
6. Filters: paper, the series switch, year, a name.

The names in a post are found by matching its text against every driver and every team name. Nothing is stored for it and nothing is asked of you. Your 477 posts average 100 characters, so they already read as posts.

**From** New. It uses your 477 posts and five papers as they are.

**Left out** From 1.6: the "Latest picks" ranked by hotness, dragging stories into an order, and categories as tabs (all 477 posts are "info").

**Added by Sam, 2026-12-05, for stage 6:** a post also links the CEOs, Technical Directors and manufacturers it names, by the same matching. A name a manufacturer shares with a team (Ferrari, Honda, Jaguar, McLaren, Toyota and five more) links the team; a name only a manufacturer has (Audi, Lotus, Cadillac) links the manufacturer.

### 4.11 Race control

| Part | Does | From |
|---|---|---|
| Overview | What needs you: running seasons and their next round, seasons with no calendar, open data checks. Shortcuts: enter results, sign a driver, write a post, add a season. | New |
| Seasons | Every season. The season desk: entries, calendar, end or re-open, staff check. Entering results. Carrying a grid. | 2.0 |
| Driver market | One season at a time. Every team is a card in its livery with its seats: lead, second, reserves. Sign, move or release a driver in place. Free agents beside the board. Arrivals and departures against the season before. A plain table for bulk work. Loans as a second tab. | New. It replaces the contracts list of 642 rows. |
| Newsdesk | Write a post: paper, text, year, championship, season. Manage the papers: name, line, colour, cover. Pin a paper's lead headline. | 2.0's forms in a new layout |
| The record | Lists and forms for drivers, staff, constructors and their season entries, manufacturers, circuits, championships, eras and seasons. | 2.0 |
| Bulk entry, Data health, Export | As in 2.0. | 2.0 |
| Settings | As in 2.0, tidied: one column of cards with a jump list beside it. | 2.0 |

**Left out** Nothing from 2.0's Workshop.

### 4.12 Small pages

Compare (two drivers or two constructors side by side, opened from a page or from Paddock), the Glossary (linked from the foot of every page), and the page that says an address is wrong. **From** 2.0. *Built in stage 8:* Compare at `/hall-of-fame/compare`, beside the hall where stage 4 put it, narrowed by the series switch, and with All the two careers across every championship; the Glossary in 3.0's words.

### 4.13 Contracts, corrections and identity (added 2026-12-05)

From your answers on stage 6. Built in stage 7.

| Part | Does | Stores |
|---|---|---|
| A contract's rounds | A contract can name its first and last round; left empty it covers the whole season, so every contract of today stays as it is. The market shows "from round 7" or "until round 6" on a seat. A driver joining in mid-season is signed from a round, and a driver who has raced is released after a round, in place of the refusal built in stage 6. In each round the results screen lists only the contracts that cover it. The season's Grid and the driver's page show the rounds. | A contract's first and last round |
| Cars per team | A rule in the catalogue: how many drivers of one team race in one round, 2 when not set. Set in a championship's rules and changed for one season like every rule. The results screen refuses a round where a team has more, and says why. | Nothing new: a rule value |
| Replace a driver | For a driver entered by mistake: on the team's season choose the wrong driver and the right one, for the whole season or for chosen rounds. The preview lists every row that changes: the results with their points, penalties and fastest laps; the contract (moved for the whole season, split for chosen rounds); a circuit's lap record set in those rounds; the season's recorded figures (whole season only); and the posts of that season that name the wrong driver, each with its text before and after, any of which can be left out. Apply, recorded, undone exactly. Totals, titles and licence points are recounted from the results. The right driver carries their own number; when another driver on the grid has it in those rounds, their fallback number; with none, the app asks for one and keeps it as their fallback. A name swapped in a post keeps its possessive right (Higgins' becomes Thayakaran's). (Sam's answers of 2026-12-06.) | A record of each replacement, for its undo; a driver's fallback number |
| A driver's posts held | A CEO or Technical Director can be linked to the driver they are. Six names are both today; you confirm each pair from a preview, and the app links none on its own. (You confirmed all six on 2026-12-06; the first start of 3.0 on your database links them.) The driver page gains "Posts held", as a strip and a list as on the person's page, and becomes the identity page: everywhere they raced and every post they held. The person's page links to the driver. | The driver a person is |
| A league move asks | Moving a championship to another league, by dragging on Championships or on its form, asks before it saves: recount every season at the new league's licence class, or keep the class each finished season was raced under and use the new one from the running season on (from the next season when none is running). Either way the championship is listed in its new league only. | The licence class kept on each season raced before the move, when that choice is taken |
| A substitution (added 2026-12-05, Sam's ask on stage 7) | A driver who stands in for a team's regular driver for some rounds is marked a substitution when signed (a tick beside the rounds), or on the contract's form. The app also marks a driver who stands in between two contracts of the seat's regular driver, says so, and the mark can be taken off (Sam's answer of 2026-12-06). The market, the season's Grid and the driver's page then say "Substitution" in place of Lead or Second. | Nothing new: the contract's role |
| Seats named #1 and #2 (added 2026-12-05, Sam's ask on stage 7) | A team whose two drivers are equal shows its seats as #1 and #2 instead of Lead and Second. Set per season entry, on the market card and on the season entry's form; carrying the grid keeps it. | A season entry's choice of seat names |
| The Newsdesk by year | The Newsdesk's posts one year at a time, the years as a bar, newest first, if it reads well; if not, it stays one page. You see both in the stage's screenshots. The market's table stays one page. | Nothing |

**Left out** Merging two records of one driver (a driver entered twice under two names): not asked for.

## 5. Built once, used everywhere

- **The list** of section 4.6, for all six kinds.
- **The season grid:** rows against seasons, in livery, a dot where empty. On a championship, in the career views, on a manufacturer.
- **The timeline** in its three sizes.
- **The number plate, the livery chip, the flag,** as in 2.0.
- **The plaque** of the Hall of fame, and **the post** of the Newsroom, which also shows on the pages of the people, teams and seasons it names.
- **The picture slot and the logo slot,** each with a drawn stand-in while it is empty.

## 6. The look

- **Type:** Archivo, as in 2.0. Headings are wide and upright. Italics stay in the wordmark only.
- **Chrome:** black, white and greys, in Day and in Night.
- **Colour, and what it means:** a championship's colour (Formula X red, Formula S green, Endurance blue; later ones from amber, teal, orange, pink, lime); liveries; medals; a paper's own colour in the Newsroom; the dark Hall of fame.
- **Results stop using red and green,** because those are now championship colours. Points are plain ink, a finish without points is grey, a retirement is a grey "Ret", a disqualification is black. Medals stay gold, silver and bronze. *Agreed by Sam on 2026-12-05; built in stage 3.*
- **The number plate stays the signature.** The slant is kept for plates and championship badges only, which answers "maybe too much".
- **Tables:** thin lines, a head that stays in view, numbers in line, a dot in every empty cell.
- No glow, no glass, no colour fades behind content, no purple.

## 7. Pictures

**What exists.** Astra's two pictures, 1200 by 400: the top single-seater (blue) and the junior single-seater (red).

**The app recolours a picture itself.** It rotates the hue (the colour's place on the colour wheel), so the paint and the backdrop change colour while the white of the car and the black of the tyres stay. Tried on both pictures on 2026-12-04: the top car in red for Formula X, the junior car in green for Formula S. So Astra makes each car once, in one strong colour, and never has to recolour.

**The eleven car types 1.6 offered.** Two exist, nine are to make.

| Key | Car | Picture |
|---|---|---|
| `f1` | Formula 1 | Have (Formula X) |
| `f2` | Formula 2 | Have (Formula S) |
| `mono` | BAC Mono | To make |
| `kart` | Go-kart | To make |
| `499p` | Ferrari 499P | To make |
| `valkyrie` | Valkyrie AMR Pro | To make |
| `rsr` | Porsche 911 RSR | To make |
| `yaris` | GR Yaris (rally) | To make |
| `trophy` | Trophy truck | To make |
| `blade` | Bad to the Blade | To make |
| `bike` | Yamaha (moto) | To make |

**A brief you can paste to Astra:**

> Make one picture of each car below, in the same style as the two you made for Formula X and Formula S: a studio shot, three-quarter front view with the nose to the left, the car filling most of the width, a dark backdrop and a glossy floor lit in the car's own colour, soft reflections. Paint each car blue with white accents and black tyres. No text, no logos, no numbers, no people. 1200 by 400 pixels, WebP. The cars: BAC Mono; a racing go-kart; Ferrari 499P; Aston Martin Valkyrie AMR Pro; Porsche 911 RSR; Toyota GR Yaris rally car; a trophy truck; Hot Wheels Bad to the Blade; a Yamaha racing motorbike. Name the files mono, kart, 499p, valkyrie, rsr, yaris, trophy, blade and bike.

**Where they go.** Into `IFMA v3.0/static/art/cars/`, or uploaded on a championship's form in Race control. A championship picks its car type or carries a picture of its own, and an era or a season may show a different car, all as in 1.6.

**The other slots.** All are empty today, and each has a drawn stand-in: a championship's logo, a constructor's logo, a season entry's logo, a manufacturer's logo, a circuit's map, a paper's cover and badge. I draw the stand-ins and the five papers' mastheads and covers. I cannot paint pictures like Astra's.

## 8. The order of building

| Stage | Builds | You look at |
|---|---|---|
| 0. Set-up | The folder as a working copy of 2.0's code with its own database, on port 8082. Colours and type. The two pictures in red and green. | Nothing yet |
| 1. The front | The frame, Home, Championships, a championship | The first impression, moving around, the champion cards, the slim timeline |
| 2. Paddock | The six lists and the five pages behind them | A list in both views, a driver, a constructor, a manufacturer across both series |
| 3. Seasons and time | A season with the dragging title fight and the Grid, a round, the Timeline | The dragging, the season overview, the timeline's look |
| 4. Hall of fame | The hall | Whether it feels like one |
| 5. Newsroom | The feed, the papers, the covers, and the news on the pages of drivers, teams and seasons | Whether it feels like a newsroom |
| 6. Race control | Overview, Driver market, Newsdesk, Settings tidied, the rest moved into the new frame | The market against the old contracts list |
| 7. Contracts and corrections | Section 4.13: a contract's rounds, cars per team, replacing a driver, a driver's posts held, the league-move question, the Newsdesk by year | A mid-season change on the market, a replacement previewed and undone, a driver who was also a CEO |
| 8. Finish | What is left of 2.0's pages removed, the documents, every check on a copy of the real database | The whole |

## 9. How every stage is run

1. Before a page is built, I list what its 1.6 and 2.0 versions show, and build to section 4. Anything I would leave out that is not already under *Left out*, I ask about first.
2. Each page gets a test that names its planned parts and fails if one is missing, so nothing can fall out later without it showing.
3. The checks pass: the linter, every template, the tests, the walk over every page, and every form saved untouched changing nothing.
4. One local commit for each stage. No push.
5. You get screenshots in Day and in Night, each beside the 1.6 and 2.0 page it replaces, and a list of what was not checked.
6. I stop. The next stage starts on your word, with your changes made first.

## 10. Under the hood

- **The base is 2.0's code:** the scoring, the handlers behind every form, the forms themselves and their 558 tests. The logic of the 1.6 pages you want back (the home widgets, the leagues, the timeline's season overview, the championship tables) is restored from the project's history, not written again.
- **The record does not change.** The database already has a place for almost every picture: a championship's car and logo, a constructor's and a season entry's logo, a circuit's map, a paper's artwork. Two small places may be added: a logo for a manufacturer, and a mark on the post a paper leads with. Stage 7 adds four (section 4.13): a contract's first and last round, the driver a person is, the licence class a season was raced under, and a record of each driver replacement so it can be undone. Sam's asks and answers on stage 7 add two more: whether a season entry names its seats #1 and #2, and a driver's fallback number.
- **Three apps side by side:** 1.6 on port 8080, 2.0 on 8081, 3.0 on 8082, each with its own copy of the database.
- **No exe** until you ask for one.

## 11. Still open

None of these blocks stage 1.

- The colours of championships after Endurance: yours to name when they exist.
- **Licence points after a league move**: answered by Sam on 2026-12-05; built in stage 7. The move asks whether to recount every season or to keep each finished season's class (`docs/licence.md`).
- **Longest-name matching** in the Newsroom and "In the news" (stage 5): Sam asked for it explained on 2026-12-05; kept as built until he answers.
- Whether dragging a list into a custom order comes back.
- Whether a season entry needs a page of its own again.
- Phone widths.
- An exe for 3.0.
