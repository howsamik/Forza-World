# Tools of the 2026-11-15 review

Everything here was run against a COPY of the project, in a Linux workspace with Python 3.13,
Flask 3.1.3, Playwright and Chrome. Nothing here is needed to run IFMA, and none of it is imported
by the app.

**Never point `serve.py` at the real project folder.** It starts the app the way `python app.py`
does, which takes a snapshot and migrates the database it finds. Make a copy first:

    cp -r "IFMA v1.5" /tmp/ifma-copy          # leave out build/, dist/, IFMA.exe, backups/, .git
    python3 serve.py /tmp/ifma-copy 8080      # logs every request to /tmp/logs/requests.jsonl

| Script | What it does |
|---|---|
| `serve.py` | Starts a copy with a log line per request: time, number of SQL statements, size, any traceback |
| `crawl.py` | Follows every link (GET only, never a form) and records the status of each page |
| `shoot.py` | Opens pages in Chrome at one size, keeps a screenshot and measurements: elements, blur layers, font sizes, colours, uppercase text, endless animations |
| `scrollshots.py` | Scrolls a page a screen at a time and keeps each screen |
| `probe.py` | Where the first row of content sits, nested scroll areas, unstyled controls, keyboard reach, and axe-core's rules (set `IFMA_AXE` to the path of `axe.min.js`) |
| `contrast.py` | Contrast of each text run on the first screen, with the background read from the pixels |
| `interact.py` | Add panels, pickers, popovers, the timeline's season card, a toast, focus, the results grid's boxes |
| `vlib.py`, `formpost.py` | A throwaway copy of the database for the app's own test client, and a reader that posts a form back as a browser would |
| `verify_oct4.py` | Re-runs twelve claims of `specs/review-2026-10-04.md` on throwaway copies and prints what happened |
| `story_check.py` | 42 claims from the newsroom's headlines that carry a count (career totals, a gap at a named round) against the results; then what the invented fastest laps do to points, margins and places |
| `story_check_teams.py` | 28 more claims (team milestones, streaks, titles, retirements); the rounds, circuits and races the headlines name; and on which pages the headlines are shown |
| `recorded_check.py` | The history documents in `docs_data/` against the results: team seasons, driver careers, and each recorded constructors' place against the points beside it. `--all` prints every line |
| `engine_check.py` | Shared positions, a mistyped points scheme, licence points for an unfinished season, what "End season" writes, and what settles a place level on points |
| `codex_fl_check.py` | The codex's own fastest-lap points against the laps in the database: how many driver seasons differ, and what the final tables and the recorded constructors' order look like with the codex's points. Set `IFMA_CODEX` to the codex, which is in `docs_data/source/` since 2026-11-15 |

`vlib.py` reads the project from the folder named in the `IFMA_SRC` environment variable.

The last five use the app's own functions on a throwaway copy of the database and change nothing.
The ids of the two championships and of five constructors are written into the two story scripts;
they belong to this database.

The numbers these produced on 2026-11-15 are in `../numbers/`; after a change, run the same
script again and compare.
