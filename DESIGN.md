# IFMA · the new look

> **Dropped on 2026-11-30** (the user: "it suits Loft, not a racing database"). This file describes a look that is no longer being built. The design of the new front is `docs/forza-world-2.md`.

The design document for Stage 4, the look that becomes 2.0. It says what IFMA should look like and why, so that every page is built from the same decisions instead of each one being improvised. Written 2026-11-16 (plan package 4A) from your round 3 answers ("go"), your taste note, the 15 November review and the vault's design notes.

**Nothing here is live yet.** The app still runs the 1.6 look, described in `docs/design.md`. The new look arrives page by page, the constructor page first (4B), and each new page can be switched against the old one until you accept it. Where this file and the running app differ, this file is the target and the app is the past.

**A word used throughout: a *token*** is a named value, such as `ink-2` for the colour of secondary text or `space-4` for 16 pixels of room. Pages use the names, never the raw values, so changing a token changes every page that uses it, and nothing can drift to a 34th font size by accident. All the tokens are in one block, section 5.

---

## 1. For Sam: what changes, in plain words

- **Quieter chrome, richer content.** The frame of every page (bar, panels, buttons, labels) goes calm and neutral. Colour and shine are spent on the record itself: results tables, the finishing grid, the timeline card, the trophy display, and the team and championship colours.
- **Charcoal and sand.** A charcoal ground with pale, slightly warm ink. One warm neutral, *sand* (your near-beige orange), marks everything you can press or have selected. The violet accent and the per-section colours (blue World, green Paddock, pink Newsroom) go.
- **Gold means first.** Gold, silver and bronze appear only for first, second and third, for titles, and for a Crown Championship. Nothing decorative is gold.
- **Glass where it matters.** Frosted glass stays on what floats (the bar, menus, tooltips, the save bar, messages) and on four important cards: the season table, the hub's finishing grid, the timeline's season card and the trophy display. Every other panel is flat. Brushed steel and grain retire.
- **Easier to read.** No text below 12 px. Grey text is lifted until every pairing measures at least 4.5 to 1 (section 5 lists them). Buttons take dark ink on light fills.
- **Less on top of every page.** The pill above each title goes. The grey sentence under it stays only on the few pages that need explaining (Eras, Bulk entry, Data health). Rows of stat tiles become one line of counts.
- **Calmer motion.** One short entrance, 140 ms, the whole page at once, the same everywhere. Numbers no longer count up. Nothing loops. The homepage alone keeps the arrival it had in 1.6 (Sam, 2026-11-21).
- **Fixed layouts.** Pages keep one arrangement; only the dashboard can be rearranged. Tables are as tall as their rows, so the page scrolls, not a box inside it. Empty panels fold to one line.

What you are asked to judge is in section 11, *Not decided*. The sheet `docs/design-sheet.html` shows the tokens rendered; open it in a browser.

---

## 2. The direction, in five lines

- **Product.** One person's record of a racing world he runs, opened to enter a round and to look something up.
- **Character.** Dense, factual, liveried. A timing screen and a season annual more than a dashboard.
- **World.** The pit wall at night. A charcoal ground, pale ink, sand on the controls, and saturated colour only where it means something: a team's livery, a championship's colour, gold, silver and bronze for results.
- **Moments,** where the richness goes: a season's results table, the hub's finishing grid, the timeline's season card, a constructor's trophy display.
- **Signature.** A row that wears its team's colours; the strip of seasons in their liveries; the tether from a timeline block to its card.

The test for any element: *can the reason it is here be said in one sentence, and would the page lose something without it?* And for any page: *would it still fit if another product's name were put on it?* If yes, it is not finished.

---

## 3. Two registers

IFMA is two kinds of page. The words *desk* and *gallery* are for this document only and never appear in the app.

| | Desk | Gallery |
|---|---|---|
| Pages | results entry, bulk pages, every edit form, Manage season, season end, Data health, Settings | championship hub, season page, profiles (driver, staff, constructor, season entry, manufacturer, circuit), timeline, compare, newsroom |
| Job | typing and checking, fast | reading and browsing |
| Surfaces | flat only; no glass, no glow | flat panels, plus the four glass cards where they occur |
| Density | rows 32 px, text 14 px (13 in grids) | rows 40 px, text 15 px |
| Colour | sand on controls; signals (ok, warn, error) | liveries, championship colours, medals |
| Keyboard | first: visible focus, Enter saves, Tab follows the reading order | normal |

A page belongs to one register. A gallery page may hold a desk control (a filter, a "Manage season" button); it never turns into a form.

---

## 4. Scarcity rules

Each colour, material and effect has a short list of places it may appear, and nowhere else. These rules are the design; the tokens only serve them.

**Colour**
1. **Gold** only for: a first place, a title (drivers' or constructors'), a Crown Championship's nameplate, frame and finish. Never for a control, a warning or decoration.
2. **Silver and bronze** only for second and third places, and their trophies.
3. **Sand** only for what you can press or what is selected: the primary button, the focus ring, a selected chip or tab, a link under the pointer. Never on data, never on a heading.
4. **Amber** only for the disputed-figure mark ("!") and for warnings. It sits at least 20 units of colour difference (CIE76) from gold, the nearest of the four warm hues; never use it as a fill larger than the mark.
5. **A team's livery** only on that team's identity: its row tint, its nameplate in the strip, its badge, its column in a strip. **A championship's colour** only on its wordmark, its hub's head band and the frame of its nameplates. Neither ever colours chrome.
6. **Signals** (ok, warn, error, info) only on messages, field errors and the state of a thing. Error text only on flat surfaces.
7. **No gradient as paint.** Gradients exist only as material (glass's light edge) and as livery bands (a strip column showing a team's two or three colours).

**Material**
8. **Glass** only on: the bar, menus and popovers, tooltips, the save bar, messages, the confirm sheet, and the four cards (season table, hub finishing grid, timeline season card, trophy display). At most 8 blurred layers on any page.
9. **Glow** only on the hover of something you can open, and resting on the four cards, in their context colour. Never a coloured wash behind a page title.
10. **Shadow** only on what floats. Flat panels have none: a panel is one tone step above the ground.

**Text**
11. Nothing read is below 12 px. Nothing at all is below 11 px.
12. Sentence case everywhere. The only uppercase is the league tier badge (X, S2).
13. No em dash as punctuation in visible text. The dash "—" means one thing: *not known* or *not set*, in a cell or a value.
14. Every number that lines up with others uses tabular figures.
15. `ink-3` and error text sit on glass only where the glass is over the ground or a flat panel (5.1 and more), never on glass over a picture (the bar over the homepage's picture, the timeline's card over its wallpaper). Cells under a livery tint carry `ink-1` or `ink-2` only.

**Layout and behaviour**
16. One primary button per view.
17. Delete is never in a row. It lives on the edit page, behind the confirm sheet.
18. A table is as tall as its rows. An inner scroll only where a table is wider than the screen.
19. An empty panel folds to one line ("No penalties recorded"); every season keeps the same panels.
20. No stat tile for a number that never changes between visits. Counts go in one line in the toolbar ("99 drivers · 45 racing").
21. Every space is a multiple of 4 px. Space inside a group is smaller than space between groups.
22. A nested corner's radius is the outer radius minus the padding between them.
23. No entrance stagger, no counting numbers, no loop that runs without a reason. The one exception is the homepage, which keeps 1.6's (Sam, 2026-11-21).

---

## 5. Tokens

One block. The CSS of the new look is written from it (4B) and a check keeps the two equal (4C). Each colour carries its role; where a colour is text, its measured contrast against the surfaces it may sit on follows the block.

```yaml
color:
  ground:        "#121212"   # the page
  surface-1:     "#1b1b1c"   # a panel, flat
  surface-2:     "#232325"   # a raised row: table head, hover
  surface-3:     "#2d2d30"   # pressed, a field's well, a secondary button
  line:          "#333336"   # the rare divider; most groups are separated by space
  glass-fill:    "rgba(51, 51, 54, 0.70)"   # over whatever is behind, blurred
  glass-edge:    "rgba(255, 255, 255, 0.10)"  # the 1 px catch of light along a glass top
ink:
  ink-1:         "#f1eee9"   # titles, body, figures
  ink-2:         "#c2beb6"   # secondary text, labels
  ink-3:         "#a19c94"   # table heads, notes, the dash for not known
  ink-disabled:  "#6f6b65"   # disabled controls only; never information
  ink-dark:      "#141211"   # text on a light fill: sand, gold, silver, bronze, amber
control:
  sand:          "#d8b48c"   # primary button, focus ring, selected state
  sand-ink:      "#e8cba8"   # a link under the pointer, the label of a selected chip
  sand-soft:     "rgba(216, 180, 140, 0.16)"  # a selected chip's or tab's fill
result:
  gold:          "#f2c14e"   # first place, a title, a Crown Championship
  silver:        "#c8ccd3"   # second place
  bronze:        "#cc7a45"   # third place
signal:
  ok:            "#5ccb8f"
  warn:          "#f39c32"   # amber: the disputed-figure mark and warnings
  error:         "#f2685d"
  info:          "#7ab0f2"
livery:
  tint-row:      "15%"       # a team's colour over surface-1 behind a row
  tint-max:      "20%"       # the most any livery may be mixed behind small text
  fallback:      "hsl(name-hue, 58%, 56%)"   # livery() when a team has none
type:
  family:        "Inter"     # served from fonts/, preloaded, no swap
  title:         "28px/34px 600"   # one per page, one line, tracking -0.01em
  heading:       "20px/26px 600"   # a panel's name
  subheading:    "16px/22px 600"
  body:          "15px/22px 400"   # gallery text
  body-dense:    "14px/20px 400"   # desk text, table cells in the gallery
  small:         "13px/18px 400"   # grid cells on the desk
  caption:       "12px/16px 500"   # table heads, labels, counts; the floor
  weights:       "400 500 600 700"  # 700 only for a figure that leads
  numbers:       "tabular-nums"
space:
  space-1: "4px"
  space-2: "8px"
  space-3: "12px"
  space-4: "16px"
  space-5: "20px"
  space-6: "24px"
  space-7: "32px"
  space-8: "40px"
  space-9: "56px"
  space-10: "72px"
radius:
  radius-xl:     "28px"      # glass cards, the confirm sheet
  radius-lg:     "22px"      # flat panels
  radius-md:     "16px"      # popovers, tiles inside a panel
  radius-sm:     "12px"      # fields, the tab well
  radius-xs:     "8px"       # swatches, small badges
  radius-pill:   "999px"     # buttons, chips, tabs, the bar
  corner:        "squircle"  # corner-shape; circles and capsules stay round
elevation:
  shadow-float:  "0 16px 48px -16px rgba(0,0,0,0.70), 0 2px 6px rgba(0,0,0,0.35)"
  glow-hover:    "0 0 24px -10px rgba(216, 180, 140, 0.45)"
  glow-card:     "0 0 48px -20px context 40%"   # the four cards, in their context colour
  focus-ring:    "0 0 0 2px ground, 0 0 0 4px sand"
glass:
  blur:          "24px"
  saturate:      "140%"
  budget:        "8"         # blurred layers on one page, at most
motion:
  dur-press:     "90ms"      # a button pressing to 0.97
  dur-fast:      "140ms"     # hover, colour, the page entrance
  dur-base:      "200ms"     # menus, popovers, tooltips arriving
  dur-slow:      "300ms"     # the confirm sheet, the save bar
  exit:          "0.8"       # an exit takes 80% of its entrance
  ease-out:      "cubic-bezier(0.2, 0.8, 0.2, 1)"    # everything that arrives or responds
  ease-in-out:   "cubic-bezier(0.4, 0, 0.2, 1)"      # something on screen moving to a new place
  entrance:      "opacity 0 to 1, translateY 4px to 0, dur-fast, whole page at once"
layout:
  bar-height:    "56px"
  page-pad:      "32px"      # 20px below 1080 px wide
  content-max:   "1360px"
  form-max:      "760px"     # forms sit centred
  row-desk:      "32px"
  row-gallery:   "40px"
  stack-below:   "720px"     # tables become cards below this width
```

**Measured contrast** (WCAG ratio; 4.5 is the floor for small text, 3 for text of 24 px, or 19 px at 600 and above). "Glass" is the glass fill over the ground, where the season table, the finishing grid and the trophy display sit (over surface-1 it is a shade lighter: ink-3 5.1); "glass, light" is over a light picture (`#5a5a5e`), the worst case behind the bar and the timeline's card.

| Text | ground | surface-1 | surface-2 | surface-3 | glass | glass, light |
|---|---|---|---|---|---|---|
| ink-1 | 16.2 | 14.9 | 13.6 | 11.9 | 12.5 | 9.1 |
| ink-2 | 10.1 | 9.3 | 8.5 | 7.4 | 7.8 | 5.7 |
| ink-3 | 6.9 | 6.3 | 5.8 | 5.0 | 5.3 | **3.9, not allowed** |
| sand-ink | 12.1 | 11.1 | 10.1 | 8.9 | 9.4 | 6.8 |
| warn (amber) | 8.6 | 7.9 | 7.2 | 6.3 | 6.6 | 4.8 |
| error | 6.2 | 5.7 | 5.2 | 4.5 | 4.8 | **3.5, not allowed** |
| gold | 11.2 | 10.3 | 9.4 | 8.2 | 8.6 | 6.3 |
| bronze as text | 5.7 | 5.3 | 4.8 | **4.2, not allowed** | **4.45, not allowed** | **3.2, not allowed** |

On a fill: `ink-dark` on sand 9.6, on gold 11.1, on silver 11.6, on bronze 5.7, on amber 8.6. The selected chip's label (`sand-ink` on `sand-soft` over surface-1) 8.0. The focus ring against the ground 9.7.

**Liveries, measured over all 321 team entries** (only two have a real colour; the rest use the fallback hue). Mixed at 15% over surface-1, the worst case (Everest Motorsport's yellow-green) still gives ink-1 10.6, ink-2 6.6, ink-3 4.5. At 20%: ink-1 9.3, ink-2 5.8, ink-3 3.9. Over glass on the ground, where a season table's rows sit, it is darker: at 15% ink-1 8.9, ink-2 5.5, ink-3 3.8; at 20% ink-2 4.9. Hence rule 15: under a livery tint, ink-1 and ink-2 only. As a full fill, the better of light and dark ink reaches only **4.0** in the worst case (Stellaris), so **a full livery fill never carries small text**: it carries no text, or a name at 20 px 600 and above (the 3 to 1 floor for large text), in whichever ink reads better. Small text sits on the livery mixed at no more than `tint-max` over a surface.

The four warm hues, apart (CIE76 colour difference; above 10 is easy to tell): sand and gold 37.5, sand and bronze 30.7, sand and amber 43.3, gold and bronze 36.5, gold and amber 20.8, bronze and amber 26.1.

---

## 6. Type, space, shape

**Type.** Inter only, as now (question 27). Sizes come from the type tokens and nowhere else; the 1.6 stylesheet has 34 sizes on screen, the new look has eight. One title per page, 28 px, on one line with its actions. Weights 400, 500 and 600; 700 only for a figure that leads (a points total in a hero, a final position). Tracking is normal; titles may tighten to -0.01em, never further. Italic only for a quoted headline or a stand-in ("unnamed"). No code font outside the glossary's formulas.

**Space.** The 4 px grid. Typical rhythm: 8 inside a control, 12 to 16 inside a panel, 24 between panels, 32 to 40 between sections, 56 above a page's first panel when it has no toolbar.

**Layout: order, separation, alignment** (Sam, 2026-11-20, on the pilot: "stuff just all over the place with no separation, order nor alignment"). Every page in the new look follows these; the constructor page is the model.

- **One column.** A page's content is one column, at most `content-max` wide. Every block in it spans the column, so all blocks share one left and one right edge. Nothing sizes itself to its content; a table narrower than its panel simply ends inside it.
- **An order.** Top to bottom: the head; the page's important card, if it has one (the trophy cabinet, the season table); its sections, most used first; reference last (history, notes). Inside a section: its head row, then the main thing (a table, the strip), then what supports it (who ran it).
- **The head is one group:** path, the title with the page's actions on the same row, facts, the counts line, 8 px apart, before the first section.
- **A section is one flat panel** (surface-1, `radius-lg`, 24 px inside), 24 px from the next. Its head row carries the title on the left and its own counts or actions on the right, on one baseline, 16 px above its content. Parts inside a section are separated by 24 px and a subhead, never by a box inside the box; the four glass cards sit on the ground, never inside a panel.
- **One left edge inside a panel:** headings, text, a table's first column and a strip's labels all start at the panel's padding. Numbers align right in their column. A list of people or things with the same facts is a grid of fixed columns (name, role, when), one row each, not flowing text.

The shared pieces are in `templates/_l2.html` (the switch, places, the counts line, the people grid) and `static/look2.css` (`.l2-headblock`, `.l2-section`, `.l2-section-head`, `.l2-cabinet`, `.l2-strip`).

**Shape.** Continuous corners (`corner-shape: squircle`) on panels, cards, fields and popovers; buttons, chips and the bar are full pills. A circle stays a circle and a capsule stays a capsule. The nested-radius rule (rule 22) means a tile inside a 22 px panel with 12 px padding has a 10 px corner.

**Icons.** One drawn set (the `#i-*` sprite in `base.html`), 20 px, one stroke width (1.8, which half the set uses already; the 1.7 and 1.9 ones are brought to it), for every action and every place in the bar. Emoji only where the drawn set has no meaning to offer, one meaning each: 👑 a Crown Championship (both titles in one season), as the app already uses it. Flags are drawn (`flag_svg`), never emoji. A coloured dot never stands for a number (the circuit complexity dots go).

---

## 7. Components and their states

Every component lists every state it can be in. A state not listed here is not designed: it goes to section 11 rather than being invented.

**The bar.** Glass, full pill, 56 px, pinned to the top. Holds the wordmark, the five places (Championships, Timeline, World, Paddock, Newsroom), search (4E), Glossary and Settings.
- *rest*: icon and label in ink-2. *hover*: ink-1, surface step under the item. *current place*: ink-1 on sand-soft, the label in sand-ink. *focus*: focus ring. *narrow* (below 1080 px): not designed, section 11.
- While a season runs, "Enter round 7" sits at the right as the bar's one primary button (4E).

**Page head.** Title (28 px) on the left, the page's actions on the right, on one line. Above it, a plain path in caption size ink-3 ("Formula X · Season 6") where the page has a parent; no pill. Under it, a sentence only on Eras, Bulk entry and Data health.

**Toolbar.** One line under the head: the counts line on the left ("99 drivers · 45 racing", caption, ink-2), filters and sort on the right. Absent when a page has nothing to filter.

**Panel** (flat). surface-1, radius-lg, padding 16 to 20, a heading at 20 px.
- *rest*. *hover* (only when the whole panel opens something): surface-2 and glow-hover. *empty*: folds to one line, 40 px, ink-3 ("No pictures yet"), no box below. *focus* (when it is a link): focus ring.

**Important card** (glass). The four named above, only. Glass fill, blur 24 px, glass-edge along the top, radius-xl, shadow-float, glow-card in the context colour: the championship's colour on hub and season pages (its drawn wordmark's hue while none is set), the team's livery on a constructor's page.
- *rest*. *hover*: no change to the card; its rows respond. The timeline's card *arrives* with its tether (unchanged from 1.6).

**Buttons.** Full pills, 36 px tall on the desk and 40 in the gallery, label 14 px 500.
| | rest | hover | pressed | focus | disabled |
|---|---|---|---|---|---|
| primary | sand fill, ink-dark label | sand 8% lighter, glow-hover | scale 0.97, sand 8% darker | focus ring | surface-3 fill, ink-disabled |
| secondary | surface-3 fill, ink-1 | surface 1 step lighter | scale 0.97 | focus ring | ink-disabled |
| quiet | no fill, ink-2 | ink-1, surface-2 fill | scale 0.97 | focus ring | ink-disabled |
| danger | surface-3 fill, error label | error at 18% over surface-3, ink-1 label (the error label would fall to 3.5 on it) | scale 0.97 | focus ring | ink-disabled |
| icon | 36 px circle, quiet rules; a tooltip names it | | | | |
A filled red button exists only inside the confirm sheet. *Busy* (saving): not designed, section 11.

**Fields.** surface-3 well, radius-sm, 36 px, ink-1 text, placeholder ink-3. Label above in caption ink-2, sentence case.
- *hover*: surface 1 step lighter. *focus*: focus ring. *filled*: as rest. *invalid*: a 2 px error line under the well and the message below in error, 12 px. *disabled*: ink-disabled, no well. *read-only*: no well, ink-1 text.
- **Select**: the same well with a drawn chevron; the list opens as a popover. **Checkbox, radio, switch**: drawn, 20 px, sand when on, focus ring. **Colour**: a swatch button opening the livery picker. No control is drawn by the browser.

**Chips and tabs.** A chip filters or carries a state; a decorative pill does not exist. Chip: surface-2, ink-2, 28 px. *hover*: ink-1. *selected*: sand-soft fill, sand-ink label. *focus*: focus ring. Tabs sit in one well (surface-3, radius-sm); the selected tab is surface-1 with ink-1.

**Tables.** The record's main form.
- *head*: caption 12 px 500, ink-3, on surface-2, sticky with `z-index: 3`, opaque.
- *row*: 32 px on the desk, 40 in the gallery; figures right-aligned, tabular. *hover*: surface-2. *current* (the round being entered, the season running): a 3 px sand bar at the left. *dimmed* (retired, benched): ink-3 text, never opacity. *livery*: the team's colour at tint-row behind the identity cells, fading out across the row; those cells carry ink-1 or ink-2 only, and a dimmed row takes no tint.
- *sticky first column*: opaque, the same surface as its row.
- *not known*: "—" in ink-3. A gap is never a zero.
- *position*: P1, P2 and P3 as a filled disc (gold, silver, bronze, ink-dark); other places in ink-2; DNF and DSQ as words in ink-3.
- *empty table*: one line, as the folded panel.

**The strip** (4B). Seasons across, facts down, each column in that season's livery: a 6 px livery band at the top (primary, secondary, accent), the nameplate under it, then rows (season, name, CEO, Technical Director, engine maker, engine, car, wins, podiums, points, drivers, finish).
- *rest*. *column hover*: the column steps to surface-2. *current season*: the sand bar on top of the column. *Crown Championship*: nameplate, frame and finish in gold. *podium finish*: only the finish cell takes its medal. *missing value*: "—".
- Column width, overflow past the screen and the order of the rows are settled in 4B (section 11).

**Marks.**
- *disputed* "!": amber disc, 16 px, ink-dark glyph, beside the figure; tooltip on hover and focus with both figures.
- *not counted* "?": surface-3 disc, ink-2 glyph; tooltip says how many seasons are left out.
- *state*: written words (live, done, idle, soon) in caption, never struck through; live alone carries a static ok dot.

**Tooltip.** Glass, radius-md, 13 px ink-1, at most 320 px wide. Arrives 150 ms after the pointer settles, grows from 0.96 at its trigger in dur-base; leaves in 80% of that.

**Menu and popover** (selects, the flag picker, filters). Glass, radius-md, shadow-float, from its trigger at 0.96 scale, dur-base. Escape and a click outside close it. Rows 32 px, hover surface step, the chosen row in sand-ink.

**Confirm sheet** (replaces the browser's own "127.0.0.1 says" box, 4C). Glass, radius-xl, centred, dur-slow. A plain question ("Delete Formula X season 6?"), one line on what it does and whether it can be undone, then Cancel (secondary) and the act (danger, filled). Escape cancels.

**Save bar.** Glass, follows a form with unsaved work along the bottom of the window: what changed, Discard (quiet), Save (primary).

**Messages.** Glass, bottom right, a drawn icon and a sentence; ok, warning or alert by the icon's colour. Stay 4 s; an alert stays until closed.

**Counts line.** Replaces the stat tiles: caption ink-2, items separated by " · ". A figure in it may be a link.

**Wordmarks, badges, flags.** Drawn, as in 1.6 (`wordmark_svg`, `flag_svg`, `livery()`), unchanged.

---

## 8. Motion

How often a move is seen decides how long it may be.

- **The page entrance**: one, 140 ms, opacity and a 4 px rise, the whole page at once. A return trip to a row (`?row=`) skips it.
- **Responses** (hover, colour, a chip selected): dur-fast, ease-out. **Press**: scale 0.97 in dur-press.
- **Arrivals** (menu, popover, tooltip): dur-base from 0.96 at the trigger. **Sheets**: dur-slow. **Exits**: 80% of the entrance.
- **Moves** of something on screen to a new place: ease-in-out.
- **Never**, except on the homepage, which keeps 1.6's arrival (Sam, 2026-11-21): counting numbers, staggered lists, loops. Only transform, opacity and colour are animated, never width, height or position.
- **No bounce in everyday use**, as the motion checklist advises.
- **Rare and long, kept**: the timeline's lens and its card's tether, seen a few times a session.
- Everything respects the system's *reduce motion* setting: the entrance and arrivals become instant.

---

## 9. Words on the page

- Sentence case for every label, button, heading and title: "New driver", not "New Driver".
- One name for the app's face: **Forza World** (Sam, 2026-11-19), in the bar, the tab and the README's title. IFMA stays the project's and the exe's name.
- No grey sentence under an element that explains itself. A hint under a field only where the field is not obvious.
- No em dash as punctuation (rule 13); a colon or a new sentence instead.
- Numbers in one format across the app: points with `%g` (no ".0"), large figures grouped the same way on every page, money only where money is switched on.
- A change says what it is compared with ("+12 on last season").

---

## 10. How Claude Code works with this file

**How the new look is built into the app, while the rollout runs.** A page with a drawing of its own gets a new-look template beside the old (`<page>2.html`; the route picks it when `new_look()`), built from `templates/_l2.html` and `static/look2.css`, scoped to `.l2`. The desk pages and the pages that share the same parts (forms, Settings, Data health, bulk, Manage season, results, season end, carry the grid, export, quick entry, compare, the glossary, World, Paddock) take the new look as one layer, `body.l2-desk`, on their 1.6 markup: the list is `DESK_PAGES` in `app.py`. When the new look becomes the default, the old templates and the switch go.

1. Read sections 4 and 5 before any visual change; read the component you are touching in section 7.
2. The new look arrives one page at a time, and each new page can be switched against the old until Sam accepts it (proposal G). The constructor page is first.
3. Values come from the token block only. A value that is not there is a question for Sam, not a new token.
4. Every design package shows its before and after: stills, and the pilot page live in both looks.
5. Work in passes, each across the whole page before the next: spacing, colour, icons, words, type, layout, details, motion.
6. Measure what can be measured: contrast against section 5's table, blurred layers (8 at most), sizes below 12 px (none).
7. A state that section 7 does not list goes to section 11 and to Sam.
8. When a rule here stops being true, change it here the same day, with the date and why.

---

## 11. Not decided

For Sam to judge, mostly on the pilot page in use.

*Answered 2026-11-19 ("the rest is a go"): the four warm hues as proposed, judged again on the pilot; the switch between looks; "Technical Director"; steel, grain and the bounce retire; the app's name.*

1. **The four warm hues together.** Accepted as proposed; judged again on the pilot page in use.
2. **How the two looks are switched:** a developer switch, removed when the rollout ends (Sam, 2026-11-19).
3. **The strip's measures**, settled in 4B: columns 168 px beside a 148 px label column that stays put; past the screen's width the strip scrolls sideways; the rows in your order of 6 October. **Answered:** the main technical role is called **Technical Director** everywhere (an engineer is someone else; the role is stored as `engineer`). A post held only in a year the team did not race has no column in the strip; it is listed under the strips, in "Between seasons" (approved by Sam, 2026-11-20).
4. **The bar below 1080 px** (review D14): icons alone need names on hover at least.
5. **A button's busy state** while a save runs.
6. **Which emoji stay as icons** beyond the crown. Your note welcomes them; one meaning each.
7. **The homepage.** **Answered (Sam, 2026-11-21):** it stays the 1.6 homepage, in both looks and after 2.0: its picture, its counts counting up, its panels arriving one after another, its panels you arrange. The new look does not redraw it.
8. **Charts.** None is designed; the races page's bar chart goes (review D10).
9. **Light theme, print, phone layouts beyond the stacked table.** Not planned.
10. **Answered:** brushed steel and grain retire from the controls, and there is no bounce in everyday motion.
11. **The values themselves.** Every number in section 5 is a first proposal, measured but not yet seen by you in use.

---

## 12. Where this came from

Your taste note (Preferences, *Design taste*); round 3 of `specs/plan-2026-11-16.md`, answered "go" on 2026-11-16; section 5 of that plan, which weighs the review's advice against your note; the review `specs/review-2026-11-15.md`, findings D01 to D17, I01 to I08 and F08; the vault's *AI Design Tells*, *Design Doc Notes*, *UI Motion Checklist* and *UX Polish Checklist*. Lessons from building the 1.6 look that still hold (sticky cells opaque, the sticky head's z-index, the superellipse exponent, blur as a per-layer cost, flags drawn) are in `docs/design.md` and apply to the new look unchanged.
