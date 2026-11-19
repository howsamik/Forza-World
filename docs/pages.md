# Pages: lists, panels, forms and addresses

Open this before adding or reshaping a page, a list, a panel grid, an edit form or a URL. Parts of it are due to change with the new look (specs/plan-2026-11-16.md, Stage 4); until a decision is written into CLAUDE.md, this is how the pages are built.

Moved here from `CLAUDE.md` on 2026-11-16, word for word unless a line says otherwise. The reasons are the point: each rule below was written after the thing it forbids had happened.

---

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

**Layout chrome is one button.** `layout_bar` renders a single
"Customize" that opens a popover holding Edit layout / Show or hide
panels / Reset, with the standing instruction inside it rather than
printed on every page. Reset confirms and says what it touches. A
toolbar whose only content is that button takes `.toolbar.bare` and
loses its background.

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

**The new look arrives page by page, behind a developer switch** (plan 4B,
the user's ruling of 2026-11-19; it goes after 2.0). `/dev/look/2?next=<path>`
sets a cookie and `/dev/look/1` clears it; `new_look()` reads it, and a page
that has a new version renders it instead: so far only the constructor page,
`franchise_profile2.html`. A new-look page sets `{% block bodyclass %}look2`,
loads `static/look2.css` through `{% block head %}`, and puts its content in a
`.l2` wrapper: every rule in `look2.css` is scoped to it, so nothing reaches a
1.6 page. Its custom properties are `DESIGN.md`'s token block, value for value
(`TestLook2Tokens`). The constructor page's data is `constructor_strip()` (one
section per championship, a column per season with its CEO and Technical
Director) and `constructor_between()` (posts held only in years the lineage
raced no season).

**Every list and profile page is a widget grid.** The `.wgrid` / `.widget`
machinery in `static/ifma.js` is generic and keyed by `data-wgrid="<name>"`, with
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
`.unset` — `static/ifma.css` already has a global `.unset::before { content: "— " }`,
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
