# IFMA — standing briefing

Read this first, every session.

## What this is

**IFMA** (International Forza Motorsports Association) is a personal database of
racing-game history: championships, seasons, races, results, drivers, teams,
manufacturers and circuits. It replaces a large hand-maintained Excel file.
Single user, runs locally, no network, no authentication.

## Stack and layout

- **Flask** serving pages to `http://127.0.0.1:8080`. Flask is the only
  third-party dependency (`requirements.txt`).
- **SQLite**, one file: `ifma.db`, next to the app.
- `app.py` — every route and all business logic (~7,300 lines, 104 routes).
- `database.py` — schema in `init_db()`, upgrades in `_migrate()`.
- `templates/` — Jinja2 templates. All of them extend `base.html`, which also
  holds the entire stylesheet and all client-side JavaScript inline.
- `test_rules.py` — unittest suite covering season-end money logic.
- `codex.py` / `import_codex.py` / `verify_codex.py` — the loader for
  `IFMA_Master_Data_Codex.md`, the consolidated export of the old Excel
  files. `import_codex.py` rebuilds Formula X and Formula S from it;
  `verify_codex.py` checks a database back against the codex. Both are
  re-runnable and neither is needed to run the app.
- `rework_franchises.py` / `import_teams_docx.py` — the 2026-09-08 pass that
  reconciled the database against the two Formula XS history documents.
  The first collapses the split franchise rows and wires up the lineage; the
  second loads season 20, the per-season car and engine models, the WCC
  positions and the written histories from `docs_data/`. Run in that order.
  Both are idempotent and neither is needed to run the app.
- `showcars.py` — the drawn side-profile blueprints a championship card
  falls back to when no showcar photo is uploaded.
- `seed_channels.py` — creates the five newsroom mastheads and files
  unfiled stories under them. Re-runnable, and it only touches rows whose
  `channel_id` is still NULL, so a hand correction is never undone.
- Packaged to `IFMA.exe` with `python -m PyInstaller IFMA.spec --noconfirm`.
  **The spec bundles `templates` into the binary**, so a running exe shows
  the templates as they were at build time. Edit-and-refresh work belongs
  in `python app.py`; rebuild only to refresh the portable copy.
  **A build is not finished until `dist\IFMA.exe` is copied over
  `IFMA.exe` in the project root.** PyInstaller only writes to `dist\`,
  but the root copy is the one that gets launched, because when frozen
  `DATABASE_PATH`, `UPLOAD_DIR` and `FONT_DIR` all resolve *next to the
  executable* — so the root copy sits beside the real `ifma.db`,
  `uploads\` and `fonts\`, and running `dist\IFMA.exe` instead would
  quietly create an empty database beside itself. Rebuilding without the
  copy step is why a rebuilt app still showed a months-old UI. The exe
  must also be stopped before the copy, since a running one locks the
  file — and note the onefile bootloader spawns a child, so killing the
  process you started can leave the real server holding port 8080.

Run from source with `python app.py`. `IFMA_NO_BROWSER=1` suppresses the
auto-opened tab, which is what the smoke checks use.

## The data model

```
year → championship → era → season → race → race_result
franchise → team_entry → contract → driver
```

The load-bearing idea is **`team_entry`**: a team is not one row, it is *a
franchise's entry in one specific season*, carrying that season's budget,
colours, manufacturer, car model and engine model. A team changing engine
supplier or livery between seasons is therefore a new `team_entry`, never an
edit to history. Preserve this. Do not flatten teams into a single row.

**Mind the vocabulary clash.** In the user's language a *team entry* is not
one season — it is the run of seasons the constructor raced under one name.
There are three levels, and only the outer two have their own table:

```
franchise        the constructor lineage: the whole thing
  team entry     a run of seasons under one name — DERIVED, not stored
    team_entry   one season: budget, livery, manufacturer, car, line-up
```

A team entry is derived by grouping a lineage's season rows on
`COALESCE(team_entry.entry_name, team_entry.team_name)`; see
`franchise_entries()`. The default is right for an ordinary rename, which
*does* start a new entry (Alpine → Renault Sport, Lotus Formula X → House
Lotus). `entry_name` is the manual override for a name that changes while
the entry does not — a title sponsor joining it, as in NEOM CycloneFox
Motorsport or NEOM Audi Sport. It is editable on the season entry form.

**A season entry is one season of a lineage, and has no list of its own.**
The user's rule, 2026-10-05: "Each individual team in each season is part
of a lineage" - the flat Teams list, which drew 321 `team_entry` rows as 321
teams, "should not exist as such anymore". The TABLE is untouched (see
above: do not flatten it). What changed is where a row is found:

- `/teams` is a redirect to Constructors (`list_teams`, kept so an old
  address lands somewhere). Nothing may link to it; `TestTheFlatTeamListIsGone`
  scans every template and page. There is no "Teams" in the Paddock, which is
  Contracts and Loans.
- A season entry is reached two ways only: from its **lineage** (the
  profile's Season entries table, one row per season under a heading per
  championship) or from its **season** (the season page's Constructors
  table). `/franchises` is the one registry of teams, so its search matches
  any name a lineage raced under and its engine suppliers - "Alpine" has to
  find Renault Sport - and each row carries the spans it raced in and its
  entries in a running season.
- Its page (`/teams/<id>`, endpoint still `team_profile` so the links into it
  did not change) says whose season it is: the back link and the line under
  the title name the lineage AND the season, the walker steps to the lineage's
  previous and next season in that championship, and every season of the
  lineage is a chip with this one marked. `/teams` sits under the **World**
  hub in `base.html`, in the hubs table and in both hidden navs' own tuples.
- `lineage_seasons(fid)` is the one row set for all of that - the table, the
  spell chips, the walker - with `pos` from `constructor_ranks()`, so the
  finish agrees with the hub and exists for Formula S. Do not write a second
  query for a lineage's seasons.
- **Anything that spans seasons links to the lineage; anything inside one
  season links to the season entry.** A spell (a run of seasons under one
  name) is not a page: its title is not a link, and each of its seasons is a
  chip (`ui.stint_chips`). Linking a spell to its first season is what left
  most season entries unreachable from their own lineage.
- A new one starts from its lineage: `/teams/new` is the form when it knows
  the lineage ("Enter a season", on the lineage) and asks for it first when it
  only knows the season ("Enter a constructor", on the season page), listing
  the constructors that raced the season before at the top. The form opens on
  what the lineage carried - name, team entry, engine supplier, and any livery
  it really has. **Never a placeholder**: an empty colour box stores NULL, the
  pickers carry no `name`, and `livery()` derives a colour until one is set.
  Refusals re-render the form with what was typed. Registering and editing
  share `_team_form.html`, so the two forms cannot grow apart.
- Delete is on the edit page and says what blocks it (`_entry_blockers`);
  it lands on the lineage. Credit is for a running season on both entrances
  (`_grant_voluntary_loan`): the entry's own Credit panel and the ledger's
  grant form.

**Carrying the grid** (`/<championship>/season<n>/carry`) enters last
season's constructors and line-ups into a season from one form.
`carry_plan(db, season, prev)` is the list, and the save REBUILDS it rather
than trusting the form, so only a constructor that raced the season before
and is not in this one can be entered, and only its own drivers signed. What
"carried" means was read off the history, not decided: a constructor's
**budget and strikes run on** from season to season (every Formula X season
20 budget is its season 19 one; Apollo GP holds one strike from S4 to S11),
as do its team entry and livery, while the **car and engine are named afresh**
and are asked for. A changed name drops the carried `entry_name`, because a
new name starts a new team entry. A contract is carried as the same deal.
A season's own logo is never copied: two rows sharing one file means deleting
one row's logo deletes the other's. It is one transaction - all of it or
none - and a refusal re-renders with what was typed. The single registration
form carries the same budget and strikes, but only from an EARLIER season of
the SAME championship.

The season entry page is the one profile that is still not a widget grid.
When it is converted, do not name its grid `teams`: stale `ifma-wgrid-teams`
and `ifma-order-teams` keys from the deleted list are still in browsers.

Each derived entry carries its own colours and its own share of the record.
The constructor carries the totals, **kept per championship**, because a
lineage's record in one series says nothing about its record in another —
`franchise.stat_total_wins` is the all-series total and is the coarse
number, not the interesting one. The constructor's name autofills from the
most recent name in the highest-tier championship it raced in, and is
overridable: `CycloneFox Motorsport` and `Endstone Automotive` are both
manual, because their most recent names were not the ones that stuck.

`franchise` is the lineage entity (`parent_franchise_id` chains ancestries).
Anything that belongs to a team *across* seasons attaches to `franchise`;
anything that belongs to one season attaches to `team_entry`.

**A rename is not a new franchise.** Ferrari → Formula Ferrari, McLaren →
McLaren FXRT → McLaren XRace, Lotus Formula X → House Lotus: one franchise
each, with the name changing on `team_entry.team_name`. `parent_franchise_id`
is for a *succession* — a buyout, a slot handover, a facilities sale — where
the source document treats the successor as a new team with its own ledger
(RedBull Racing → Aston Martin: "The new team's stats started from zero").
Creating a franchise per season, or per name, is the specific mistake the
2026-09-08 pass existed to undo. Do not reintroduce it.

**A franchise spans championships.** A team that enters both Formula X and
Formula S is one franchise with entries in both.

**Years are the backbone calendar, and nobody manages them.** A year
exists because a season entered it: there is no add, edit or delete
route, and `year.name` is derived from `year_number` rather than typed.
A season form names its year by NUMBER and `ensure_years()` fills any gap
up to it, because a calendar with a hole in it cannot be ordered.

**The calendar is STORED from 1 and SHOWN from 0.** GP-Sprint season 1
ran before Formula X existed, so the first year of the history reads
"Year 0" — but `year.year_number` runs 1..n with no zero and no holes.
Exactly two functions carry the offset, and nothing else may do the sum:
`year_label(stored)` for what a person reads and `year_stored(shown)`
for what goes in the column. `year_name()` derives the display name from
them, and `year_label` is a Jinja global for the two timeline rulers.
Conversion happens only where a number meets a person: the rulers, the
derived name, and `posted_year_id`. `ensure_years`, `year_id_for` and
every query speak stored numbers.

A literal year 0 was tried first, on 2026-09-15, and abandoned the same
day. Two reasons, both of which bit: zero is falsy, so `if not number`,
`if n and n > 0` and `{{ y.year_number or loop.index }}` each read it as
"no year given" — the last is why the ruler printed "1, 1, 2, 3"; and
the row had to be inserted last, so it carried the HIGHEST id and any
code still ordering years by `id` drew the first season of the history at
the far right of the timeline.

Which is also why **years no longer order by `year.id`** anywhere. The
two have run in step by accident, not by construction, ever since the
`cycle` rename left ids starting at 23. Anything asking "which came
first" reads `year_number`, including the `(year, quarter)` pairs
`ranges_overlap` compares — through `year_order(year_id)`, which falls
back to the id where `year_number` is NULL, exactly as ordering behaved
before that column existed.

The table was called `cycle` up to v1.5. The rename runs at the TOP of
`init_db()`, before the CREATE TABLE block rather than inside
`_migrate()` which runs after it — otherwise `CREATE TABLE IF NOT EXISTS
year` makes an empty table first and the rename fails against it while
the real rows sit in `cycle`. That is not hypothetical; the dev server's
reloader did it twice, in both directions. The guard resolves it rather
than refusing: with two calendars present, the EMPTY one is the stray
whichever it is, and only two populated tables need a human.


**Inter is preloaded and does not swap.** The two faces are ~880KB
each. Declared with `font-display: swap` and discovered only when the
stylesheet is parsed, the upright face arrived after first paint and
re-laid the page - which on a 76px hero wordmark reads as the whole
page flinching, and shifted every link in the bar as their text widths
changed. The upright face is now `<link rel="preload">`ed in the head
and set to `font-display: optional`, so a load either starts in Inter
or stays in the fallback, never both. The italic face is used for short
runs only and is left on swap rather than spending another 900KB of
critical path.

**The timeline is one component at two scales.** `.tlx` in `base.html`
serves the `/timeline` page, the dashboard widget and the championship
hub; `timeline_model()` in `app.py` builds the data for all three, and
`mini_timeline()` in `_components.html` is the shrunk variant. Compact
and exploded are the SAME markup at two values of `--yw`, the pixels per
year: every child is positioned in year fractions (a season starting in
Q3 of year 4 is at `x: 3.5`), so the mode change is one width and
nothing is rebuilt. Do not add a second component for a third placement.

The line does both colour jobs. Its background is one server-built
gradient carrying every era boundary as a plateau and a crossfade, so
the colour turns over where the era does; exploded, the same element
drops to 20% and becomes the wash that links that series' seasons. There
are no era-band elements, and adding some would mean two things to keep
in step.

A bar carries no logo and no title - it is a band of colour, muted in
the overview so six eras across one line read as a history rather than
a heat map. The series is named once, in a sticky label at the left of
its lane. The scale sits above the lanes, and the year rules are drawn
several times heavier than the quarter ticks inside them, because the
year is the structure and the quarter is a subdivision.

The two lenses are "Overview" (one line per championship) and "Seasons"
(one block per season, which is also what the hub embeds). Pointing at
a season in the Seasons lens draws a tether out of the block and lands
a card at the end of it: the series' identity over the season's own
picture, the hand-written `season.summary`, and the top three of both
standings. The tether is the point - a panel that merely appears nearby
does not say which block it belongs to. Card and tether are positioned
in VIEWPORT coordinates, not stage coordinates: the stage is taller
than the window and scrolls in two directions, and stage-relative maths
put the card off the top of the screen at some scroll positions.

**A class removed and added back in one task produces no transition.**
The browser computes style once, at the end of the task, and never sees
the intermediate state - so swapping the season card from one block to
the next by calling hide() then show() made it snap, and looked like
the card simply had no animation. Anything that replaces a visible
element with a different one has to let the first state be painted:
fade out, then show the next on a timer.

**The lens zooms about the pointer, not the centre of the frame.** In
the overview the whole span fits, so the middle of the frame is the
middle of HISTORY and every switch to Seasons landed on year ten. The
last pointer position over the track is kept in years and restored to
the same screen offset; with no pointer it goes to the latest year.

**Measure a moving element with offsetWidth, not a bounding rect.**
The season card carries a `scale(.93)` while it arrives, and
`getBoundingClientRect()` reports the *transformed* box - so aiming the
tether at a rect-derived corner aimed at a card 23px narrower than the
one that settles, which tilted the line off 45 degrees and buried its
end deep inside the card. `offsetWidth`/`offsetHeight` are layout
values and ignore transforms.

And when checking an animation in a browser pane, confirm it with a
screenshot. A hidden pane is not rendered, and Chrome suspends style
updates for a page it is not painting: transitions freeze at their
start values and `getComputedStyle` reports opacity 0 and the entry
transform forever. Geometry probes (inline styles, bounding rects) stay
valid; timing probes do not.

**The telescope is scripted, not a CSS class.** It was a class plus a
`setTimeout` whose handle was never kept, so switching lens twice
quickly let the FIRST switch's timer fire during the SECOND switch's
animation and strip the class off it - and because the animation was
declared `both`, losing the class mid-flight froze the track at
whatever keyframe it had reached. It runs through `element.animate()`
now and every switch cancels what is still running: a cancelled
Animation reverts its element to that element's own style immediately,
so there is no fill to leave behind and no timer to go stale. Verified
by clicking the toggle fourteen times at 40ms - far faster than the
520ms animation - and asserting the track settles to `transform: none`,
`filter: none`, `opacity: 1`. Any animation added here should follow
the same rule; a class plus a timer cannot survive being interrupted.

Lane order is league level, then more seasons, then the later-ending
series, then the name — then greedy first-fit, so two series that never
overlap share a lane. "Four layers by default, taller if there are
more" is the divisor `clamp(2, var(--lanes), 4)`: up to four lanes the
stack divides the stage, past four it stops growing so the stack runs
taller than the window instead of squashing.

A colour held in a custom property does **not** transition unless the
property is registered with `@property`. The wallpaper's aurora moves
between a championship's colour and an era's; without the three
`@property --w1/2/3` declarations it snaps. The aurora is also authored
at half size and scaled up, so an animated 30px blur rasterises a
quarter of the viewport's pixels.

**Pictures attach to a championship or a season, never both.** One
`gallery_image` table with two nullable parents and a `CHECK
((championship_id IS NULL) <> (season_id IS NULL))`, so "exactly one
owner" is a property of the schema rather than a rule each route has to
remember. The timeline reads them as its wallpaper and falls back to the
drawn car blueprint, which is a finished state and not a degraded one.

## House rules

**Run `python check.py` before every commit, and put its output in the
report.** One command: the linter (`pyflakes`, a developer-only tool - the
app does not need it, so it is not a dependency in the sense of the rule
below), every template compiled, and the tests. Three of those tests look at
the app from the outside rather than at one feature: every page answers on a
small world, every page answers on an **empty** world, and **every edit form
posted back untouched leaves the database exactly as it was**
(`checks/pages.py`). `--real` also opens the pages of a COPY of `ifma.db`.
A git hook (`hooks/pre-commit`, switched on once per checkout with
`git config core.hooksPath hooks`) runs the fast part on every commit.

Why it exists: saving Settings crashed on an undefined name for two months
beside 468 passing tests, because no test opened the page and pressed Save;
and three screens changed the record when saved untouched (a slider stored
its resting position, a bulk page its placeholder colours, another un-marked
every invented value). The form test found three more the review of
2026-11-15 had not. **A form may only write what somebody changed**: show
what is stored and nothing else in an input, give a select an option for
"not set", and never post a default. A new form is covered by the test the
day its page is linked from anywhere.

**Changing how places or points are decided: dump the tables first.**
`python checks/tables.py dump <label>` writes every season's final tables
and every licence total from a copy of `ifma.db` into `backups/tables/`;
run it before and after, then `python checks/tables.py diff`. What moved is
either what the change was for, or a bug.

**The world's vocabulary is the user's, not yours — do not coin terms and do
not use a defined one loosely.** The one that has already gone wrong: a
**Crown Championship** is both titles, drivers' and constructors', taken in
one season by one team. The user's own franchise histories shorten it to a
capitalised **Crown** — "their second Crown", "Two Crowns were available,
Vanwall took zero" — and that is fine, because it is still the double. What
is wrong is using the word for ONE title: "a constructors' crown" or
"crowned champion" is not colour, it inverts a defined term and claims a
double that may not have happened. On 2026-09-16 six season
summaries said "constructors' crown" when five were doubles and **one was
not**: Formula X S3, where Mark Gemers took the drivers' title for McLaren
while Stellaris took the constructors'. Two news lines in
`process_season_end` also called a single title a crowning, and would have
written one more of each at the end of every season. Say "title" or
"championship" for one, "Crown Championship" for both, and check the data
before writing either into prose.

**Never delete or reset `ifma.db`.** It is the user's real data and it is not
in version control (see `.gitignore` for why). If you need a database to
experiment with, make a copy under a different name.

**Schema changes go through `_migrate()` in `database.py`**, as an entry in the
`additions` list, so that an existing database gains the column on next launch
without losing data. Adding a column only to `init_db()` breaks every database
that already exists. New *tables* go in `init_db()` with `CREATE TABLE IF NOT
EXISTS` — that is safe for existing databases.

**Reuse the existing helpers** rather than writing new ones: `fmt_money` and
`fmt_compact` for currency, `prestige_rank` for prestige tiers, `flag_svg` for
nationality flags, `save_upload` / `delete_upload` for images, `_safe_delete`
for delete routes, `get_setting` / `set_setting` for settings,
`franchise_chain` for a lineage's succession and `lineage_seasons` for its
seasons.

**Inter is served, not fetched.** `fonts/Inter.ttf` and `Inter-Italic.ttf`
are the two variable faces, served by the `/fonts/<name>` route from a
folder that sits beside the exe the way `uploads` does — so no change to
`IFMA.spec`, and no network call from an app that has none. One file covers
weights 100-900. Keep the folder with the app when you move it.

**Flags are drawn, not emoji.** `flag_emoji` still exists, but Chrome on
Windows renders a regional-indicator pair as two letters rather than a flag,
so templates call `flag_svg(code, size)` instead. It returns Markup, sizes
itself with an inline `style` (a stylesheet rule would beat a `width`
attribute), and falls back to a lettered plate for a code it cannot draw —
so an unset nationality still renders as a visible gap to fill.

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

**The visual language is One UI, and it lives in the `:root` tokens.**
Everything below is a token; a component that hard-codes a colour, radius,
duration or shadow instead of reading one is the bug.

- *Ground and surfaces* — `--bg-0/1` for the page, `--surface-1..4` for
  resting, raised, pressed and popover. Elevation is tone, not shadow.
- *Edges* — `--stroke` is faint on purpose; `--edge-light` is the 1px catch
  of light along a panel's top that actually separates it from the ground.
  `--hairline` for row separators.
- *Tone* — each hub is its own app in the Samsung sense (Health is green,
  Calendar is blue): `<body data-tone="world|paddock|…">` is set in
  `base.html` from the same hub table that lights the active nav item,
  and `body[data-tone]` sets `--tone`, `--tone-2` (the companion hue the
  softglow drifts toward) and, from those, `--accent`. The ground
  (`.bg-fx`), the title glow (`.page-head::before`), the profile cover
  band (`.hero-strip`), row hover and the nav underline all read
  `--tone`. A team profile overrides it with the livery colour.
- *Accent* — `--accent` is the one system colour and follows the tone;
  `--accent-soft` is its tonal container (active nav, selected chip,
  focused field). `--a1/2/3` are brand colours for the dashboard wordmark
  and league tiers only — **no gradient text anywhere else**. Page
  titles are one solid colour, sentence case, no capitals; the
  `<span class="grad">` split-word titles were removed on 2026-09-09
  and must not come back.
- *Semantic* — `--ok / --warn / --err / --info`, each with a `-soft` fill.
- *Shape* — `--r-xl..xs` plus `--r-pill`; `--corner: squircle`. Note the
  CSS `superellipse(K)` exponent is 2^K: `superellipse(2)` is the squircle,
  `superellipse(4)` is nearly square. That mistake shipped once.
- *Type* — `--fs-*` scale, `--lh-tight/body`, `--tracking-label/tight`.
- *Spacing* — `--sp-1..8` (4 to 40px).
- *Elevation* — `--shadow-1..3` are wide and faint; `--glow-soft/hard` are
  the accent's own light and replace bright outlines on hover and focus;
  `--focus-ring` for fields.
- *Motion* — `--dur-fast/base/slow`; `--ease-oneui` is the standard
  settle, `--ease-spring` overshoots and is for things that *arrive*
  (toasts), never for things that resize.
- *Materials* — panels are frosted glass (`--glass-blur/sat`) with a
  ripple-and-grain overlay at `--grain`; controls are brushed steel.
  Steel is three tokens, always stacked in this order:
  `--steel-sheen, --steel-grain, --steel-body`. **The grain is
  horizontal** (`repeating-linear-gradient(180deg, …)` — a `90deg`
  gradient draws vertical lines, which is the wrong way round for a
  brushed panel and shipped once). Steel is on `.btn-ghost`, `.w-btn`,
  `.num-plate`, the `.tabs` well and `.mat-alu`; glass is `.card`.

**A team's row carries its livery, and `livery()` guarantees there is
one.** Team tables tint the cells behind the identity and the stats in
`--cp`, with a `fade` cell carrying the gradient out and `.pc` cells left
clear so a gold, silver or bronze finishing position reads against the
panel rather than against a colour. Exactly one of the 321 imported team
entries has a real `color_primary`, so `livery(color, name)` falls back
to the same stable per-name hue that draws the team's generated badge —
without it every tinted row would be the one fallback shade and the
colour would distinguish nothing. A real livery entered later overrides
it. The "Livery" swatch column (on a lineage's Season entries table) shows
the stored colours only, an unset one drawn as an empty dashed box, because
that column is a record, not a distinguisher - and so does the season entry's
own page, which takes its tone from `livery()` rather than painting an unset
team violet and cyan.

Controls are full pills. Nav rows are pills. Tabs sit in one pill-shaped
well. Chips are tonal with no ring. Fields are tonal wells, not black boxes.
Labels are sentence case — stat labels, table headers, pills, field labels
— not tracked capitals; the only uppercase left is the league tier badge.

Every page below the dashboard has the same skeleton: `.page-head` (the
breadcrumb pill with a `.tone-dot`, the big title, `.page-sub`, actions
on the right, softglow behind), then `.toolbar` (sort tabs or a label on
the left, the `layout_bar` on the right), then the widget grid. Profile
pages open on a card whose `.hero-strip` is a cover band in the tone.
The title also folds into the bar as `#fwCrumb` once it scrolls under it.

Do not put a sweeping sheen on a card: that lived on `.card.lift::after`,
outranked `.card::after`, and silently removed the texture from every
lifting card. Hover is a tone step plus `--glow-soft`, nothing else.

Circles and capsules are excluded from `corner-shape` and stay `round` — a
dot with a squircle corner stops being a dot. The exclusion list sits
directly under the universal rule in `base.html`. The rule is also scoped
`:not(svg):not(svg *)`: applied to the `<rect>`s inside the flags, Chrome
dropped bands.

**`backdrop-filter` is a per-element compositing layer. Budget it.** One
page had 204 of them — 161 were the ghost buttons on a 78-row table, and 11
were sticky table headers blurring inside a scroll container. That is what
made scrolling tear. The rule now: blur belongs on *panels* (cards, the
nav pill, popovers), never on anything repeated per row, never on anything
`position: sticky` inside a scroller, and the hero's progressive blur is
two layers, not four. The same goes for `mix-blend-mode` on a pseudo-
element — it forces the whole card to re-composite against what is under
it every frame, and white noise at 7% plain opacity reads the same on a
dark surface as overlay at 38%. Check with:
`[...document.querySelectorAll('*')].filter(e => getComputedStyle(e).backdropFilter !== 'none').length`
— if it is more than about twenty on a list page, something is repeated
that should not be.

**The championship hub computes standings once and everything reads
from that.** `championship_hub()` in `app.py` calls `compute_standings()`
for every season of the series a single time and keeps the driver and
team ranks, points and champions in `st[season_id]`; the constructors
grid, the drivers grid, the crowns, the points records and the timeline
all derive from that one pass, so a position can never disagree between
two tables on the same page. A *crown* is both titles in one season
(the WDC winner's most-started entry also topped the team standings),
shown as the deeper gold cell; a *super win* is a win with the fastest
lap.

**One function answers "who finished where" — `constructor_ranks()`.**
Four places merged a recorded `wcc_position` with the reconstruction,
each in its own way, and `team_entry_titles` did not merge at all —
which is how a team profile came to print a crown beside a recorded
second place while the hub printed the record correctly. The hub,
`season_titles`, `team_entry_titles` and `season_detail` all read the
one helper now. Anything new that needs a finishing order reads it too.

The merge **renumbers**, it does not layer. Writing one position by hand
is an ordinary action — the team form offers a plain number field — and
layering a record over a reconstruction left a season with a recorded 2
and no recorded 1 with nobody at position 1 at all, so it lost its
constructors' champion on every page at once. And it is an *assignment*,
not a sort: sorting on "recorded position, else computed rank" reads
plausibly and is wrong, because recording the points leader as SECOND
leaves nobody claiming first and the renumber promotes them straight
back. Recorded entries take the slots they name; the rest fill the gaps
in points order. `/health` counts seasons with a partial record.

**Where `team_entry.wcc_position` is recorded it is the truth, for every
purpose.** The documents carry a final WCC position for most Formula X
seasons; `compute_standings` only reconstructs one, and the two can
disagree — season 3 puts McLaren top on reconstructed points but second
in the record. The recorded order is merged into `trank` before anything
reads it, so the printed position, the title count and the crown all come
from one source. Feeding the grid from the record while deciding crowns
from the reconstruction is exactly the bug that put a crown next to a
second place. The season page follows the same rule for its full-season
constructor standings, so the two pages cannot print different placings
for one season; the quarter-distance panels stay reconstructions, since
no record exists for a part-run season. Formula S has no recorded
positions anywhere and falls back to the computed rank.

**Both hub tables are ordered as a grid in motion, not a hall of fame.**
Whoever is racing now comes first, in the order they finished the last
*completed* season (a new entry with no place there sorts to the end of
that block); everyone else follows in the order they left — most recent
departure first, and within one season by where they finished it. A
constructor is "on the grid" if it has an entry in the latest season; a
driver, if they hold a contract in it. Off-grid rows are dimmed. The
league columns on `/championships` post every column to
`/championships/tiers` after a drop, which writes `tier` and
`sort_order` together. Showcars over time live in `champ_showcar`
(era- or season-tied, most specific match wins, the championship's own
showcar is the fallback).

**A vertical timeline shows spells, not seasons, and never mixes
championships.** `timeline_lanes(rows, keyfn)` collapses consecutive
seasons that share a key into one dot carrying a season range, and
splits the result into one lane per championship; the lanes render side
by side through the `lane_open` / `lane_head` / `lane_close` / `span`
macros in `_components.html`, so all five timelines read identically.
Only a *run* of consecutive seasons collapses — a team a driver left and
returned to is two spells, and should look like two. The line and its
dots take the lane's league colour, an item overrides `--lane` with its
own livery where it has one, and a finished spell is a hollow ring
rather than a grey dot so the thread still reads as one line.

Two traps, both of which shipped once. A dict key named `items` comes
back from Jinja as `dict.items`, the method, because attributes resolve
before keys — hence `stints`. And never emit `--lane: {{ x or '' }}`: an
empty custom property is *set*, so `var(--lane, fallback)` yields nothing
instead of the fallback and the dot disappears. Wrap it in an `{% if %}`.

The same rule applies past timelines: any list that would interleave
championships gets a `<tr class="grp">` heading per championship instead
(see the staff profile's Seasons in Post). Tables with `data-reorder` are
the exception — the stored order re-appends rows and would scramble the
headings — and they carry a Championship column already.

**Cached statistics are recomputed, never incremented.** This now
covers constructors as well as drivers: `recompute_constructor_stats()`
rebuilds `franchise` and `manufacturer` wins and podiums from
`race_result`, and `stat_championships` from the merged order. It runs
at season end for whoever raced, and is callable over everything as a
repair pass. Wins and podiums mean *classified* wins and podiums
everywhere, cached totals included — that filter used to be on the
display helpers only.
`process_season_end` used to add a season's tallies to
`driver.stat_wins` and friends. Increments drift: ending a season twice
counts twice, an edited or deleted result is never subtracted, and an
import that writes totals directly gets added to rather than replaced.
Sixty-six of eighty-three drivers disagreed with their own race results
this way — one profile header read 0 wins beside a career timeline
showing 3. The season-end now recomputes each affected driver's totals
from `race_result` outright, which is idempotent. `total_slp` was the
exception and accumulated by hand, because `slp_gained` was 0 on every
historical row; it is derived now, and `recompute_slp()` rebuilds both
halves of it from the results - see the Super Licence below. If a figure
can be derived from results, derive it or recompute it; do not maintain
a running total by hand.

**The Super Licence is a ladder that never deducts.** `SLP_CLASSES`
holds the four classes (A, S1, S2, X) with, for each, the points needed
to enter, the race table and the championship table. **The class IS the league level** — `SLP_BY_LEAGUE` maps 1-5 onto X, S2,
S1, A, A, and the requirement descends with the league. There is no
second axis to keep in step. `championship.slp_rules_preset` survives as
an override for a series that genuinely races to another class's rules,
and is set on exactly one: Formula S sits at league level 3 while racing
to S2 rules, which is what the user's own ruleset says ("S2 Class Racing
/ Pro League").

There is now exactly ONE source of Super Licence points. `process_season_end`
used to award `tier{n}_champion_points` — 100, 80, 60, 40, 20 — and ADD it
to `driver.total_slp`, which was a second ladder on a different scale that
the derived total would wipe on the next recompute. The title pays from the
licence table like everything else, the season end calls `recompute_slp()`
rather than incrementing. Prize money is a *separate* setting, `tier{n}_prize`,
and is untouched; `tier{n}_champion_points` now has no reader at all. It is
left in place rather than deleted, because **champion points are a
manufacturer award, not a driver one** — the user's rule, 2026-09-15 — so
that setting is where what a title pays a manufacturer belongs when that is
built. `league_rules()` derives what a league pays rather than reading a
setting, so the settings page cannot advertise a reward the app does not
give.

Two halves, both derived. `slp_for_result()` is earned result by result
and stored on `race_result.slp_gained`, so a result explains itself;
`slp_for_championship()` is earned once, for where the season finished.
`recompute_slp()` rebuilds `driver.total_slp` from both and is idempotent
by construction, which is the rule the rest of the app already follows
for wins and podiums.

Three things about the Formula X table, all deliberate. **Nothing is
deducted** - the ruleset as first written took points off below 17th and
stripped fifteen from a former top-three finisher, which pushed good
drivers out of the category for driving a slow car, since half a
twenty-car grid finishes below tenth by arithmetic. **It pays the top
`ceil(field / 2)`**, so a smaller grid pays fewer people rather than
paying them differently. And **the value is fixed to the finishing
position**, because SLP is a career tally: fifth in season 3 has to be
worth what fifth in season 19 is worth, or comparing two drivers' totals
means nothing. Formula S is deliberately untouched - the same points and
the same fixed top eight.

Anything that walks a career must order it **chronologically**, not by
`season.id`: every Formula S row was created after every Formula X row,
so id order puts a driver's junior seasons after their senior ones.

**A state is written out, not struck through.** There is no LIVE badge
with a `dead` class any more — `ui.state(kind)` renders live / done /
idle / soon with the word visible, because a struck-through "LIVE" on a
finished season reads as a rendering fault rather than a state.

**Big lists open scoped, and say so.** `/races` accepts `season_id`
and the season page passes it, so "Manage rounds" from a season means
that season's rounds, and the `.scope-bar` banner says so with the way
out. Any filter the customer cannot see is a filter they will report as
a bug — always render the banner. The page this rule was written for,
`/results` at 6,698 rows, is gone: scoping a list nobody wanted to read
was treating the symptom. Results are entered against their season now.

**A season has an address, and one page answers for it.**
`/formula-x/season12` — the championship and the season number, which
are the two things that identify a season to a person. `/seasons/<id>`
forwards to it. Every caller still says which season it means by `sid`;
one `@app.url_defaults` hook (`_season_pretty_url`) turns that into the
pretty form, so the dozen call sites keep one spelling and there is no
second way to build the URL that could drift. Werkzeug matches a static
first segment ahead of the rule, so `/uploads/season1` and
`/fonts/season2` still reach their files — check the URL map, not your
intuition, before adding another top-level rule. The `/seasons` list
page is gone; the timeline is the index of seasons, and the create form
lives on the championship hub with the era list scoped to that series.

**`season_board()` computes the season page in one pass.** The grand
table, the constructors' table, the progressive leaderboards and the
awards are four views of the same results. Computing them apart is how
two tables on one page come to print different placings — the bug
`constructor_ranks()` exists to end — so they come out of one function
and the template only formats them. The full-distance order is the one
`compute_standings` already gave every other page, and the constructor
order is `constructor_ranks()`.

`season_splits(total)` decides how a season divides, first rule wins:
under six rounds the full season only; six to fifteen a half then full;
sixteen and up, quarters if it divides by four, thirds if by three, and
otherwise an estimated half. Twenty-four rounds are quarters, not
thirds, because quarters are listed first. `compute_standings` takes
`upto`, an exact round count, for exactly this — `fraction` could only
ever say "the first ceil(n x f) rounds".

**Penalty points are a tally, not a deduction.** `race_result.penalty`
is the reason in free text; `race_result.penalty_pts` is the number the
table totals. They sit in their own column beside the fastest-lap points
and change nobody's championship points, because nothing in the recorded
history says they ever did. Both columns appear only when the season
switches them on.

**An empty cell in the grand table IS a DNS.** Twelve drivers take the
start of a round and every one of them gets a row; anything that goes
wrong after the start is a DNF. So the absence of a row is not missing
data, it is the record of a driver who did not start, and the cell
prints a dash. (This paragraph said the opposite until 2026-09-14 — the
twelve-rows-per-race shape was read as "only the scorers are kept". It
is not; twelve is the field that started.) `read_status()` is the
vocabulary: classified, DNF, DNS, DSQ, DNQ, and "no entry" for anything
it does not recognise. Disqualified prints DSQ, which is what the rows
store and what the word means.

**Results are entered against the season.** `/results` listed every
result in the database with a grid for one race bolted on the side, and
is deleted along with `/results/add`, `/results/<id>/edit` and
`/results/<id>/delete`. The grid is at
`/<championship>/season<n>/results`: the rounds are a rail across the
top, the round's own conditions — circuit, laps, weather, time of day —
are edited beside its results because they are what the season table's
column heading is made of, and saving offers the next round. Clearing
every field on a row deletes that result, which is what the old grid
already did.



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

**An index on a migrated column belongs after `_migrate()`.**
`init_db()` builds its index block before calling `_migrate()`, so
`CREATE INDEX ... ON race_result(penalty_kind_id)` in that block is a
hard error on every existing database — the app will not open at all.
There is a second, short index block after the `_migrate()` call for
exactly this. The dry run against a copy caught it; running the
migration straight at `ifma.db` would not have been recoverable without
the backup.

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

**A sticky cell has to be opaque.** `--surface-1` is a 6% white film and
a card is glass, so sticky columns painted with it let the round columns
scroll visibly through the driver names — it read as the text having
doubled. `.gt` mixes its own `--sticky` from the page ground, and the
row-hover rule restates it or the bleed-through returns on the row under
the pointer.

**A sticky header also has to sit above its rows: give it a z-index.**
`.tbl thead th` had none, so it painted in document order and anything in
the body that makes its own layer - the hub's `position: relative` podium
count, a constructor logo's `drop-shadow` filter, a dimmed row's opacity -
came later and scrolled over the header. It is `z-index: 3` now, above the
sticky first columns (2) that `.gt` and `.cmp` pin; `TestStickyHeaders`
holds it there.

**Correcting the user's own data: word boundaries, and know when to
stop.** The 2026-09-10 pass fixed six marque spellings (`Maseratti`,
`VolksWagen`, `Alpha Romeo`, `Infinity`, `KIA`, `Citroen`) and 31 rows of
prose across `news_log`, `franchise.history` and `championship`. Two
lessons. Every replacement is anchored with ``: the reported typo
"alot" matched only inside **Salot** — Leon Jean-Pierre Salot — and a
loose replace would have renamed a person. And check before believing a
report: "Vermilion" is spelled correctly, "tragical" is a real word, and
"Constructor's Championship" is grammatical; none were changed.

Staff nationality was filled for 41 of 79, on two grounds only — the
person is an unambiguous real-world motorsport figure, or they share a
name with a driver already in this database, in which case the driver's
nationality is used because that is the user's own data. **The other 38
are invented characters and are deliberately left unset**; naming their
countries would be fiction, not data entry. Do not "finish" them.

An appointment's role may legitimately differ from the person's listed
role — an engineer made team principal. The staff profile now says
"also served as", rather than leaving two contradictory labels on one
screen. It is not a validation error.

**A glossary exists because the model has three words for "team".**
`/glossary` is the reference for lineage vs team entry vs season entry,
plus the counting terms (crown, super win, WDC/WCC, SLP). It is reachable
from the book icon in the bar. When a term is ambiguous in the UI, link
there rather than inventing a new synonym.

**Layout chrome is one button.** `layout_bar` renders a single
"Customize" that opens a popover holding Edit layout / Show or hide
panels / Reset, with the standing instruction inside it rather than
printed on every page. Reset confirms and says what it touches. A
toolbar whose only content is that button takes `.toolbar.bare` and
loses its background.

**Derived figures are cached per request, and the cache is invalidated
by hand.** `compute_standings` memoises full-distance standings in `g`,
because every staff member's prestige walks their seasons and each walk
used to recompute the same season from scratch — the staff list took
4.3 seconds. `staff_prestige` and `season_titles` memoise too. Anything
that writes `race_result` must call `invalidate_standings()`; a cache
that outlives the data it summarises is worse than no cache. Interval
standings (a quarter, a half) are deliberately not cached.

**Filtering the registries happens in Python, not SQL.** `search_rows`
takes already-fetched rows and a list of candidate columns, and is
tolerant of columns a given query did not select. These lists are small
— the largest is 642 contracts — and each route has a bespoke query with
joins and computed columns that a WHERE clause would have to be threaded
through eight separate ways. The one list where size mattered,
`/results` at 6,698 rows, is scoped by season instead. The newsroom is
the exception worth remembering: its tabbed panels are built from their
own groupings, so a search must hide them or it appears to match
stories it did not.

**Tables stack into cards below 720px**, with each cell labelled from
its own column header by script rather than by `data-label` written into
several hundred cells. Position grids (`.pgrid`) are excluded — a grid
of twenty seasons is meant to be read as a grid.

**Every list and profile page is a widget grid.** The `.wgrid` / `.widget`
machinery in `base.html` is generic and keyed by `data-wgrid="<name>"`, with
the layout kept per grid in `localStorage`. Use the `layout_bar`, `shelf`,
and `stat_tile` macros in `_components.html`; a new page gets a grid by
following any converted page, not by writing fresh markup. (The season
entry page, `team_profile.html`, is the one profile not converted yet.)

A panel added to a page AFTER a layout was saved is in no saved order. The
loader places it directly after the panel it follows in the template,
wherever that panel has been dragged to - it used to be left first on the
page, above the stat tiles, on every page of the kind. So a new panel needs
no layout-version bump; put it after a panel that is always emitted, add it
to the page's `ui.shelf`, and never wrap it in `{% if %}`.

A panel marked **`data-fit`** opens exactly tall enough, in whole grid rows,
that nothing in it scrolls; its `--h` in the template is only an estimate to
stop the page jumping. It saves **no height** until someone drags one,
because the layout is shared by every page of that kind — a height fitted
to a twelve-driver season, saved, would scroll on a twenty-four-driver one.
A dragged height is marked `sized` and kept, and that is the only way such
a panel grows a scrollbar. `data-fit-was` holds the height the panel
defaulted to before fitting, so the migration can tell an inherited default
from a chosen size; `data-rehide` takes a panel off a saved layout once.
The layout's version lives in its own key, `ifma-wgrid-<name>:v` — it used
to be a property on the saved array, which `JSON.stringify` drops, so the
"once" migration ran on every load. Measure with `offsetHeight`, never
`getBoundingClientRect`: panels enter with a scale animation.

**Every list with a country filters by it the same way.** Call
`country_filter(rows, column, endpoint, **state)` after the search and
before rendering; it counts the countries BEFORE narrowing (so every
country stays on offer while one is chosen), narrows to `?nat=<code>`, and
returns a `cf` whose `href()` carries the list's other state. The templates
use `ui.country_panel(cf, noun, title, empty)` and
`ui.country_clear(cf, noun)` beside the search, and every other link on the
page — sort tabs, role and status tabs, the search form — has to carry
`nat` too, or using it drops the filter. Drivers, staff, constructors and
manufacturers all use it; a new list with a country should, rather than
growing its own copy. `manufacturer.country` was added for this and starts
empty.

**An era is a preset; a season stores only its departures.** Rules live
in `season_rule` (the catalogue: `rule_key`, `kind`, `options` as "A|B|C",
`is_system`), `era_rule_value` (the preset) and `season_rule_value` (a
season's departures). A season's value for a rule is its own, else its era's,
else not set — `season_rule_value(sid, key)`; the scoring helpers
(`season_scoring`, `penalty_threshold`, `points_scheme`) all read through that,
and not set is off. Every save goes through `save_rule_values`, which never
stores a season value equal to its era's, and `prune_era_copies` drops the
ones an era change makes redundant — that invariant is what the highlight on
the season form means. Spec and points scoring follow the same rule, as
columns: `era.spec_*` / `era.points_scheme`, overridden by the season's own.
**Retired, not dropped:** `season.fl_points`, `season.penalty_points`,
`season.penalty_threshold` (carried into the rule tables once by
`_carry_scoring_into_rules`, never read again) and `season_rule_state`. The
catalogue is seeded once (`rules_seeded`), so a rule deleted in Settings stays
deleted. Deleting a season or an era clears its rule values in the same
transaction, so a refused delete keeps them.
An era also has two **tracking** switches, `track_qualifying` and
`track_poles` - what it records, not what it races by - so they are
era-only columns, not rules, and a season does not override them. Only the
era form reads them; the recording and the stat columns are on the build
order (FEATURES.md §6).

**Every page of a kind has the same structure, whatever its data.** A
season with less recorded - all of Formula S, or FX S1 with no fastest-lap
point - gets the same panels, the same header facts and the same table
columns as the fullest one, only emptier: a fact with nothing behind it is a
dashed `.pill.is-off` ("Spec not set", "No fastest lap point"), a results
column whose rule is off is dimmed and reads "—", and an empty panel says why
it is empty. Do not wrap a piece in `{% if data %}` to hide it; render its
empty state. The user's rule, 2026-09-18: "there might be missing data, but
the structure must be the same".

**Edit pages use sections.** `{% call ui.section(title, text, cols) %}` inside
a `.card.fcard`, fields as `.field` (`.wide` for a full row, `.span-2`), and
`ui.rule_list(rows, 'era'|'season')` for rules. Do not name a state class
`.unset` — base.html already has a global `.unset::before { content: "— " }`,
which is how every "not set" rule once grew a stray dash.

**A list can send you back to the row you left.** Mark the widget
`data-return-rows` and give each row `data-id`; following any link out of
a row records where that row sat on screen. Coming back to the list with
`?row=<id>` puts the row back in that same place — placed by the row, not
by replaying scroll offsets, so it survives an edit that re-sorts the list —
and `&shine=1` lights it for two seconds. The drivers list is the first
user: row links carry `back=<the list's exact address>`, the profile and
the edit form pass it along, and the edit POST redirects to it. A return
address is only followed through `local_path()`, which refuses anything
but a path on this app; `with_query()` sets parameters on it.

**Follow the surrounding style.** No new dependencies, no build step, no
frontend framework. Plain Flask, plain Jinja2, plain SQL.

**Money is euros.** Budgets, fees and loans are all in the same currency.

**Nothing outside the project folder without asking first.** Installing
software, changing PATH or other system settings, and touching files elsewhere
on the machine are out of scope for every spec, whether or not that spec says
so. Report what is needed and stop.

**A guard you have not seen working is not a guard.** When redirecting a
destructive operation — a seed, a migration, a test run — verify the redirect
actually took effect before running it, and abort if it did not. A patch that
silently matches nothing is the common case, not the rare one.

## The three documents

- **`CLAUDE.md`** — this file. How to work on the code. Permanent; update it
  when something in it stops being true.
- **`FEATURES.md`** — what IFMA is meant to do, in full, with each feature
  marked Built, Partial or Missing, and the agreed build order at the end.
  Read it before planning any work. Update the status markers when a feature
  lands.
- **`specs/*.md`** — one task each, disposable. When a spec is implemented and
  confirmed, it can be deleted.

Where a spec and `FEATURES.md` disagree, `FEATURES.md` describes the intent
and the spec describes one slice of work toward it. Neither overrides this
file on questions of *how* to write the code.

## Known problems — do not "fix" these unasked

- `templates/base.html` holds 608 CSS rules and all the JavaScript in one file.
  A restructure is planned but is not part of any current spec.
- All routes live in `app.py`. Splitting it into blueprints is not currently
  wanted.
- The `.tl-*` quarter-grid rules and the `.ctl-*` dashboard strip in
  `base.html` are dead — the `.tlx` component replaced both — but they
  are still in the file. Remove them by matching each **rule** by its
  selector, not by cutting between comment banners: the banners are not
  block boundaries, and a range cut from "Year timeline" to "Vertical
  timelines" takes Tabs, sliders, Search, Glossary and the stacked-table
  rules with it. That happened once and was rebuilt from the commit.
