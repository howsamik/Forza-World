# Building, launching and migrating

**3.0, 2026-12-04:** 3.0 runs from source on port 8082, so 1.6 (8080), 2.0 (8081) and 3.0 can be open at once. No exe until Sam asks.

**3.1, 2026-12-17 (Sam's word: "I don't want it to be a web app but a native app. Right now loading is very slow and some menus refresh the whole page"):** three causes, measured, and three answers.
- *The start.* The exe was one file that unpacked Python, every template and every picture into a temporary folder at each start, and Windows scanned it all again. `IFMA.spec` now builds a folder (`dist/IFMA/`: `IFMA.exe` and `_internal/`), with no UPX and no console. `release.py` copies that folder whole. The window opens the moment the server answers (`desktop.open_when_ready`), not after a fixed 1.5 s.
- *The window.* `desktop.py` starts Microsoft Edge in app mode (`--app=`, a profile of its own in `%LOCALAPPDATA%\ForzaWorld\Window`), the way ChatGPT's build of 1 December did; where Edge is missing, the default browser. No new dependency (pywebview was offered; Edge needs nothing). Every page asks `/_alive` every 20 s and says goodbye on `pagehide`; the watchdog stops the app a minute after a goodbye no page followed, or three minutes after the last word. Started again while open, the exe opens another window onto the open one. A windowed exe has no console: what it prints goes to `ifma.log` beside the database, and what must be read (no database found) to a message box.
- *Each page.* `pagecache.py` keeps every reading page once drawn, keyed by its address and the theme and series cookies, and forgets them all on any request that is not GET (the `/_alive` word excepted). Race control, a page with a message, a response setting a cookie and an address carrying `?series=` are never kept. On only when the app is launched as itself (`app.config["FW_KEEP_PAGES"]`): the tests write straight into the database and run without it. After a start, `pagecache.warm()` draws Home and up to 40 pages it links to, stepping aside while a window waits. `fw.js` swaps pages in place: it fetches the next page, replaces the body, the title and the `<html>` attributes, pushes the address, and runs `page()`, which binds everything bound to one page's elements; what listens on the whole document is bound once. A link starts loading after the pointer rests on it for 65 ms (reading pages only). A page with a script of its own, a guarded form typed into, a download, another site or a new tab load whole, as before. `release.py` times the start and each page twice on GitHub's Windows machine and puts the times on the run's page.

**3.0, 2026-12-06 (the release, Sam's word):** the exe is built on GitHub's Windows machines, not on the laptop. PyInstaller makes an exe only for the system it runs on, so a Windows exe needs Windows; Sam asked why that had to be his, and said yes to GitHub's. `.github/workflows/windows-exe.yml` installs Flask and the developer tools, runs `check.py` on Windows, builds `IFMA.exe` from `IFMA.spec` (unchanged: it bundles all of `templates` and `static`, so the car pictures and the fonts travel inside it) and runs `release.py`. That makes `release/IFMA-v<n>/` (the exe, a `README.txt` it writes, an empty `ifma.db` made by `init_db()` with the redirect asserted, refusing any file already there), starts a copy of it from another folder on port 8099, opens the doors, the stylesheet, the script and a font, checks the start left `ifma.db` as it was and made no database where it was started from, and only then zips `IFMA-v<n>-windows.zip`. A release published on GitHub attaches that zip; its tag must be `release-v<APP_VERSION>` or `release-<APP_VERSION>` (2026-12-13, Sam's word: he tagged 3.0 `release-v3.0`), or the run fails. Run workflow on the Actions tab, with a release's tag filled in, builds the zip again and attaches it to that release. Sam publishes the release himself (GitHub, Releases, Draft a new release): a Claude session may not create a release or push a tag. A pull request that touches the build keeps the zip two weeks among the run's artifacts. The source zip of a release is GitHub's own, from its tag. `README.md` is the repository's face on GitHub, with its pictures in `docs/screenshots/` (a test fails on one that is missing); `README.txt` is no longer in the repository. On Linux `release.py` builds and tries a Linux binary the same way, which is how it was first tried. What stays on Sam's machine: putting the new `IFMA.exe` beside his `ifma.db`, the previous version's archive and the folder's new name (below).

**2.0, 2026-12-01:** no exe has been built for 2.0 yet; it runs from source on port 8081. Its fonts are inside `static/fw/`, so the `fonts` folder this file speaks of is a 1.6 thing and 2.0 has none. The rest holds.

Open this before rebuilding the exe, changing what happens at launch, or adding a column or an index.

Moved here from `CLAUDE.md` on 2026-11-16, word for word unless a line says otherwise. The reasons are the point: each rule below was written after the thing it forbids had happened.

---

**Why `check.py` and its whole-app tests exist** (moved from `CLAUDE.md`):
saving Settings crashed on an undefined name for two months beside 468
passing tests, because no test opened the page and pressed Save.

- Packaged to `IFMA.exe` with `python -m PyInstaller IFMA.spec --noconfirm`.
  **The spec bundles `templates` and `static` (the stylesheet and the
  script) into the binary**, so a running exe shows them as they were at
  build time. Edit-and-refresh work belongs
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

**An index on a migrated column belongs after `_migrate()`.**
`init_db()` builds its index block before calling `_migrate()`, so
`CREATE INDEX ... ON race_result(penalty_kind_id)` in that block is a
hard error on every existing database — the app will not open at all.
There is a second, short index block after the `_migrate()` call for
exactly this. The dry run against a copy caught it; running the
migration straight at `ifma.db` would not have been recoverable without
the backup.

**A start takes one snapshot, and prunes only its own.** `snapshot_on_launch()`
copies the database into `backups/` through SQLite's backup API before the app
touches it. Run from source the reloader starts the program twice and again
after every saved file; only the first of those takes the snapshot
(`WERKZEUG_RUN_MAIN` marks the rest). The clean-up keeps the newest 20 files
named exactly `ifma-YYYYMMDD-HHMMSS.db` (`AUTO_SNAPSHOT`) and never touches any
other name: until 2026-11-16 it pruned every `ifma-*.db` by date, and five
restore points the user had named by hand ("-before-rule-sheets") were 9 to
17 launches from being deleted. A failed snapshot never stops the app.

**The app refuses to start without `ifma.db`** (`refuse_empty_database()`),
unless `IFMA_NEW_DB=1` is set. A copy of the exe anywhere else would otherwise
open on an empty database and look as if every season had been lost. So a
clean copy of a release ships with an initialised empty database.

**A second copy refuses to start** (2026-11-19). The port is fixed, 8080,
so a second copy used to open the browser onto the FIRST one, which may be
an older version, and to snapshot and migrate the database that one was
serving. `already_running()` is the first thing the launch path asks; the
second copy says so and waits for Enter. `IFMA_PORT` starts a copy on
another port: it is how a new build is tried while the user's own is open.

**A start must not change the file.** `init_db()` runs on every launch, so
anything it writes unconditionally changes the database every time the app
opens. It re-inserted the ten default news categories on each start and moved
that table's id counter to 3,791 for eleven rows. Seed a default only when it
is missing; `TestSmallRepairs` starts twice and compares every table.

**A clean copy of a release has an empty database made by `init_db()`,
never by launching the exe.** `release/IFMA-v<n>/` holds the built exe, the
fonts, the README and an `ifma.db` created by pointing
`database.DATABASE_PATH` at that path (asserted first) and calling
`init_db()`: the schema, the default rules, news categories and settings,
and no rows of the world. Launching the exe there would also leave a
`backups/` and an `uploads/` folder behind. To try it, copy the folder to a
scratch place and start that copy. `release/` is not tracked; the source at
the release is `git archive` of its tag. 1.5 is tagged `release-1.5`,
because `v1.5` was already the tag (and a branch) for the start of the 1.5
work; 1.6 follows it as `release-1.6` (annotated, like 1.5). 1.6 was cut,
then built on ("1.5 is out and boxed", the user, 2026-11-16) and **called done
the same evening**: the tag and `release/IFMA-v1.6/` moved to the finished 1.6.
The next version is 2.0, after Stage 4. A version is
`APP_VERSION` in `app.py`, which the menu, Settings and the export read,
and the README's title and "what's new". The source zip is
`git archive --prefix=IFMA-v<n>-source/`, so it unpacks into one folder.
**At every version bump, together** (the user's rule, 2026-11-16): the
PREVIOUS version goes to the user as one zip for their own archive,
`release/IFMA-v<prev>-archive.zip`, holding `IFMA-v<prev>/` (the portable
app as cut) and `IFMA-v<prev>-source/` (the source at its tag), read back
and checked file by file after writing; and the project folder is renamed
`IFMA v<new>`, last, when nothing runs from it (no exe, no server, no agent).
It was `IFMA v1.5` until 1.6. **When a
change to the data needs the new code to read it** (as the import of the
user's records did: the 1.5 exe scores Formula X seasons 2 to 18 with no
fastest-lap points), the root exe is rebuilt and copied FIRST, then the
data is written: the new exe reads the old data, the old exe cannot read
the new.

**The tests never touch the real folders.** `IsolatedDBTestCase` rebinds
`DATABASE_PATH` in both modules and `UPLOAD_DIR` to a temp folder, and asserts
all three before each test. 261 of the 295 files in the real `uploads/` were
pictures the suite had left behind.
