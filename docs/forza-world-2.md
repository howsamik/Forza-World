# Forza World 2.0: the new front

Open this before touching anything under `/fw`: `fw_views.py`, `fw_data.py`,
`templates/fw_*.html`, `static/fw/`. It replaces `DESIGN.md`, whose look was dropped.

Started 2026-11-30 by Claude in chat, on the user's word. He had judged the
charcoal-and-sand look of `DESIGN.md` built across most of the app and dropped
it whole: "it suits Loft, not a racing database". Then: "How would you create
an app for this racing database if you had to start from scratch? And do so."

## What he asked for (2026-11-30, his words in short)

- No more data is asked of him. The work is the app.
- The 1.6 app "is not easy to navigate", and he cannot "see each racing series as a whole".
- Nothing of Loft's look: not its sand accent. Charcoal as a ground is fine. No purple.
- The typeface Archivo is good (he saw it in a specimen and said so).
- Dark mode. Very well organised, rather minimal, clearly defined. Every table
  reads nicely. Modern controls; One UI and Airbnb as the reference for structure.

## The idea

**You are always inside one racing series, and every season of it is one click away.**
The black bar holds the two series; the row under it holds that series' parts
and a strip of its season numbers. A page about a driver or a team opens inside
the series you came from and shows that series first.

**A series is seen whole on one grid**: every constructor (or driver) down the
side, every season across, each cell the place they finished in the colours they
wore. It is his old spreadsheet's coloured cells, drawn from the record. The
same grid is the Constructors list and the Drivers list, where a change of
colour along a driver's row is a change of team.

## Direction

- **Product**: the record of two racing series, read by the one person who ran them.
- **Character**: loud, fast, exact.
- **World**: the painted car and the timing screen. Black, white, and team colours.
- **Moments**: the series grid, and a season's results table. Everything else is quiet.
- **Signature**: the number plate, a slanted block in the team's colour with the car's number.

## Rules

1. **The chrome has no colour.** Black bar, white or charcoal surfaces, grey lines.
   All colour on a page is data: a livery, a medal, a result.
2. **One colour says where you are**: the series' own (red for the first series,
   blue for the second, from `SERIES_COLOURS` unless `championship.accent_color`
   is set). It appears on the series' tab in the bar, the underline of the open
   part, and the open season's number. Nowhere else.
3. **A livery is shown at full strength**, never as a tint: a cell of a grid, a
   name plate, a number plate, a chip beside a name. The ink on it (black or
   white) is worked out per colour by `fw_data.ink_on` (WCAG luminance).
4. **Gold, silver, bronze mean first, second, third** and nothing else. Green is
   a points finish, grey a finish without points, red a retirement, black a
   disqualification.
5. **The slant belongs to two things**: number plates (and the small series
   badge), and the tab of the series you are in. Everything else is round:
   cards 18 px, cells 5 to 7 px, controls are pills.
6. **Italic is for page titles and plates.** In a grid, an italic name means the
   team no longer races or the driver has retired (the old spreadsheet's rule).
7. **One family, Archivo, used by width**: wide italic for the page title, normal
   for reading, narrow for the vertical circuit names. Digits are tabular.
8. **Labels are sentence case, in the body face.** No small capitals above headings.
9. **Every colour and size below `:root` is a token** in `static/fw/fw.css`.
   Liveries reach the page as inline custom properties (`--c`, `--i`, `--s`,
   `--a`), which is the one waiver: they are data.
10. **Motion only answers the hand**: 120 ms, and the browser's own page
    transition. None when the system asks for less.
11. **Two themes, day and night**, one token block each. With nothing chosen the
    page follows the computer; the choice is a cookie, `fw_theme`.
12. **Never**: sand or beige, glass, purple, a gradient as paint, a number that
    counts up, a card inside a card.

## How it is built

- `fw_views.py` is a Flask blueprint (a bundle of routes the app plugs in),
  mounted at `/fw`. `app.py` registers it in one line near its end and nothing
  else in `app.py` knows about it.
- `fw_data.py` gathers what a page shows. It never imports `app.py`. Every
  place, point and title comes from `engine.py` (`compute_standings`,
  `constructor_ranks`, `season_titles`), so the new pages cannot disagree with
  the 1.6 pages. `test_rules.TestForzaWorld2` holds that.
- It reads only. Editing stays in the 1.6 pages ("Workshop" in the bar).
- The fonts are in `static/fw/` (four `woff2` files, SIL Open Font Licence, the
  licence beside them), so they travel inside the exe.
- The whole-app tests walk every `/fw` page on a small world and on an empty
  one, because the walk starts from every address without an argument.

## Pages (2026-11-30)

| Address | Shows |
|---|---|
| `/fw/` | Both series: the two titles of every season as a ribbon of liveries, the reigning champions |
| `/fw/<series>/` | The series whole: the constructors' grid, the champions of every season, the leaders |
| `/fw/<series>/season/<n>` | Results (drivers against rounds), constructors with line-ups, calendar, the title fight, the season's stories |
| `/fw/<series>/season/<n>/round/<r>` | A round's classification and the championship after it |
| `/fw/<series>/drivers`, `/drivers/<id>` | The drivers' grid; a driver season by season and round by round |
| `/fw/<series>/constructors`, `/constructors/<id>` | The constructors' grid; a lineage season by season, its history, who ran it |
| `/fw/<series>/circuits`, `/circuits/<id>` | Where the series raced; every race at one circuit |
| `/fw/<series>/records`, `/news` | All-time and single-season tables; the stories by season |
| `/fw/search.json` | The search box's index |

Keys: `/` goes to the search box; the left and right arrows step to the season
or round beside the open one.

## Known gaps: stop and ask here

- **Not judged by the user yet.** He has seen none of it running.
- **Not rebuilt**: staff and their pages, manufacturers, eras and the rule
  catalogue, the timeline, the newsroom's mastheads, compare, the glossary,
  Data health, export, and every form. They are 1.6 pages.
- **His own records beside the results** (`recorded_figure`, the amber "!") are
  not shown on the new pages.
- **Penalties, bans and licence points** are not shown.
- **Pictures**: no logo, portrait or circuit layout is drawn; the record holds none.
- **A phone**: the pages reflow below 760 px and were looked at only at desktop widths.
- **The dropped look is still in the repository**: `static/look2.css`, the
  `*2.html` templates, `/dev/look`, `desk_page()` and their tests. Removing them
  is a job of its own (it deletes files and tests).

## Next, in order

1. The user judges the preview: the idea, the two themes, the grid.
2. What he changes, changed. Then the pages listed under gaps, the ones he uses first.
3. Editing in the new front, where he wants it.
4. The move: `/fw` becomes `/`, the 1.6 reading pages and the dropped look go, 2.0 is cut.
