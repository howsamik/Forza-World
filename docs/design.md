# The look, as it is built today

Open this before touching the stylesheet, a colour, a material, type, flags or fonts. It describes the look of versions up to 1.6. `DESIGN.md`, in the project's root, is the new look of Stage 4: it replaces this file page by page as the new look arrives; until a page has moved, this stands for it. The stylesheet is `static/ifma.css` and the script `static/ifma.js` since 2026-11-16 (plan 4A); only the two `@font-face` rules stay inline in `base.html`, because they name the font route.

Moved here from `CLAUDE.md` on 2026-11-16, word for word unless a line says otherwise. The reasons are the point: each rule below was written after the thing it forbids had happened.

---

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
panel rather than against a colour. Only two of the 321 imported team
entries have a real `color_primary`, so `livery(color, name)` falls back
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
directly under the universal rule in `static/ifma.css`. The rule is also scoped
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

**A state is written out, not struck through.** There is no LIVE badge
with a `dead` class any more — `ui.state(kind)` renders live / done /
idle / soon with the word visible, because a struck-through "LIVE" on a
finished season reads as a rendering fault rather than a state.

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

**Tables stack into cards below 720px**, with each cell labelled from
its own column header by script rather than by `data-label` written into
several hundred cells. Position grids (`.pgrid`) are excluded — a grid
of twenty seasons is meant to be read as a grid.
