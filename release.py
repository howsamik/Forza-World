"""Cut a release of Forza World: the folder a person unzips and starts.

    python -m PyInstaller IFMA.spec --noconfirm     builds dist/IFMA/, the exe
                                                    and its _internal folder
    python release.py [--tag release-v3.0]          makes the folder, tries a
                                                    copy of it, then zips it

The folder, release/IFMA-v<version>/, holds the exe with the _internal folder
it runs from (3.1: a folder, not one file, so a start unpacks nothing), a
README.txt and an
empty ifma.db made by init_db(), never by launching the exe (docs/build.md):
a start would leave a backups/ and an uploads/ folder behind.

Trying it copies the folder to a scratch place, starts that copy on a spare
port with no browser, opens the doors of the app and the files it draws
with, and stops it. A page that does not answer, a start that changes the
database, or a database made anywhere but beside the exe fails the run, and
then nothing is zipped. GitHub's Windows machine runs this for every release
(.github/workflows/windows-exe.yml); on Linux it builds and tries a Linux
binary the same way.

`--tag` is the release being cut. It must be release-v<APP_VERSION> (or
release-<APP_VERSION>, without the v), so a
release can only carry the version the app says it is.
"""
import argparse
import hashlib
import os
import re
import shutil
import signal
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
EXE = "IFMA.exe" if os.name == "nt" else "IFMA"
TRY_PORT = 8099

# What a copy must answer: the seven doors, Compare and the Glossary, and the
# files every page draws with. All of it is inside the exe (IFMA.spec).
PAGES = ("/", "/championships", "/paddock", "/timeline", "/hall-of-fame",
         "/hall-of-fame/compare", "/newsroom", "/race-control", "/glossary",
         "/static/fw/fw.css", "/static/fw/fw.js",
         "/static/fw/archivo-latin-standard-normal.woff2")

# The rows of a world. An empty database has none of them; init_db() still
# writes the rules, the news categories and the settings.
WORLD = ("championship", "season", "race", "race_result", "driver",
         "franchise", "team_entry", "circuit")

README = """\
Forza World {version}, the record of IFMA
{rule}

TO START IT
-----------
Double-click IFMA.exe. Forza World opens in a window of its own.

Close the window to stop the app: it stops by itself within a minute or so.
Starting IFMA.exe while it is open opens another window onto it.

Keep IFMA.exe and the _internal folder together: the app runs from both.
If the window cannot open, the app is also at  http://127.0.0.1:8082/

Windows may say it protected your PC, because the exe is not signed. Click
"More info", then "Run anyway".

YOUR DATABASE
-------------
The ifma.db in this folder is empty: a new world, with the rules, the news
categories and the settings, and nothing else.

To open your own world, close the app and put your ifma.db in this folder in
place of the empty one. The first start of {version} on a database from an
earlier version takes a snapshot, then brings it up to date.

The app keeps the newest twenty snapshots of the database in "backups",
one for every start. Pictures you add go in "uploads". Both folders appear
beside IFMA.exe the first time it starts. What the app reports as it runs
goes in ifma.log.

Each version keeps its own folder and its own ifma.db: 1.6 answers on port
8080, 2.0 on 8081 and {version} on 8082, so all three can be open at once.

The source, the plan and the documents: the repository this release came
from.
"""


class ReleaseError(Exception):
    """Something a release must not go out with."""


def app_version():
    """APP_VERSION, read from app.py's text: importing app would make an
    uploads/ folder and point it at a database."""
    with open(os.path.join(HERE, "app.py"), encoding="utf-8") as fh:
        m = re.search(r'^APP_VERSION = "([^"]+)"', fh.read(), re.M)
    if not m:
        raise ReleaseError("app.py has no APP_VERSION")
    return m.group(1)


def check_tag(tag, version):
    """A release is tagged release-v<the version the app says it is>, or
    release-<version> without the v (both are Sam's, 2026-12-13)."""
    if tag not in ("release-v" + version, "release-" + version):
        raise ReleaseError("the tag %r does not match APP_VERSION %r: it should be %r"
                           % (tag, version, "release-v" + version))


def make_empty_database(path):
    """Write a new, empty ifma.db at `path` with init_db(), and return it.

    Refuses a path that already holds a file: this never overwrites a
    database, the user's least of all. The redirect is asserted before
    init_db() runs and undone after.
    """
    import database
    path = os.path.abspath(path)
    if os.path.exists(path):
        raise ReleaseError("refusing to write a database over %s" % path)
    real = database.DATABASE_PATH
    database.DATABASE_PATH = path
    try:
        if os.path.abspath(database.DATABASE_PATH) != path:
            raise ReleaseError("the database did not move to %s" % path)
        if os.path.abspath(real) == path:
            raise ReleaseError("%s is the app's own database" % path)
        database.init_db()
    finally:
        database.DATABASE_PATH = real
    left = world_rows(path)
    if left:
        raise ReleaseError("the new database holds rows of a world: %s" % left)
    return path


def world_rows(path):
    """{table: rows} for each table of a world that is not empty."""
    con = sqlite3.connect(path)
    try:
        out = {}
        for table in WORLD:
            n = con.execute("SELECT COUNT(*) FROM %s" % table).fetchone()[0]
            if n:
                out[table] = n
        return out
    finally:
        con.close()


def make_folder(exe, out, version):
    """release/IFMA-v<version>/ with the exe and its _internal folder, the
    README and an empty ifma.db."""
    if not os.path.isfile(exe):
        raise ReleaseError("there is no %s: build it first with "
                           "python -m PyInstaller IFMA.spec --noconfirm" % exe)
    built = os.path.dirname(os.path.abspath(exe))
    if not os.path.isdir(os.path.join(built, "_internal")):
        raise ReleaseError("%s has no _internal folder beside it: IFMA.spec builds a folder" % exe)
    folder = os.path.join(out, "IFMA-v%s" % version)
    if os.path.exists(folder):
        shutil.rmtree(folder)
    shutil.copytree(built, folder)
    if os.path.basename(exe) != EXE:
        os.replace(os.path.join(folder, os.path.basename(exe)), os.path.join(folder, EXE))
    title = "Forza World %s, the record of IFMA" % version
    with open(os.path.join(folder, "README.txt"), "w", encoding="utf-8", newline="\r\n") as fh:
        fh.write(README.format(version=version, rule="=" * len(title)))
    make_empty_database(os.path.join(folder, "ifma.db"))
    return folder


def check_pages(base, paths, fetch):
    """The problems found opening each of `paths` under `base`, as text.
    `fetch(url)` returns (status, body)."""
    problems = []
    for p in paths:
        try:
            status, body = fetch(base + p)
        except Exception as exc:                  # noqa: BLE001 - any failure is a finding
            problems.append("%s: %s" % (p, exc))
            continue
        if status != 200:
            problems.append("%s answered %s" % (p, status))
        elif not body:
            problems.append("%s answered with nothing" % p)
        elif not p.startswith("/static/") and b"</html>" not in body:
            problems.append("%s is not a whole page" % p)
    return problems


def fetch(url, timeout=30):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as exc:
        return exc.code, b""


def digest(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _start(exe, env, cwd, log):
    if os.name == "nt":
        return subprocess.Popen([exe], env=env, cwd=cwd, stdout=log,
                                stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    return subprocess.Popen([exe], env=env, cwd=cwd, stdout=log,
                            stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                            start_new_session=True)


def _stop(proc):
    """Stop the copy and what it started: a one-file exe runs the app in a
    child of the process launched (docs/build.md)."""
    if proc.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        try:
            os.killpg(proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    try:
        proc.wait(timeout=30)
    except subprocess.TimeoutExpired:
        proc.kill()


def time_pages(base, paths, fetch, clock=time.perf_counter):
    """[(path, first, second)]: seconds to open each page, then again.
    The second answer of a reading page comes from the pages kept (3.1)."""
    out = []
    for p in paths:
        if p.startswith("/static/"):
            continue
        times = []
        for _ in range(2):
            t = clock()
            try:
                fetch(base + p)
            except Exception:                         # noqa: BLE001 - check_pages reports it
                pass
            times.append(clock() - t)
        out.append((p, times[0], times[1]))
    return out


def try_copy(folder, port=TRY_PORT, wait=120):
    """Start a copy of the folder and open its pages.
    Returns (problems, what the copy wrote, timings)."""
    scratch = tempfile.mkdtemp(prefix="ifma-try-")
    copy = os.path.join(scratch, os.path.basename(folder))
    shutil.copytree(folder, copy)
    db = os.path.join(copy, "ifma.db")
    before = digest(db)
    env = dict(os.environ, IFMA_NO_BROWSER="1", IFMA_PORT=str(port), IFMA_NO_WARM="1")
    env.pop("IFMA_NEW_DB", None)
    log_path = os.path.join(scratch, "start.log")
    problems, timings = [], {}
    base = "http://127.0.0.1:%d" % port
    with open(log_path, "wb") as log:
        # Started from the scratch folder, not its own: the exe must find
        # the database beside itself wherever it is started from.
        started = time.monotonic()
        proc = _start(os.path.join(copy, EXE), env, scratch, log)
        try:
            deadline = time.monotonic() + wait
            while True:
                if proc.poll() is not None:
                    problems.append("the copy stopped on its own (exit %s)" % proc.returncode)
                    break
                try:
                    fetch(base + "/", timeout=5)
                    timings["start"] = time.monotonic() - started
                    break
                except (urllib.error.URLError, OSError):
                    pass
                if time.monotonic() > deadline:
                    problems.append("the copy did not answer within %d s" % wait)
                    break
                time.sleep(1)
            if not problems:
                problems += check_pages(base, PAGES, fetch)
                timings["pages"] = time_pages(base, PAGES, fetch)
        finally:
            _stop(proc)
    if digest(db) != before:
        problems.append("the start changed ifma.db")
    if os.path.exists(os.path.join(scratch, "ifma.db")):
        problems.append("the copy made a database where it was started from")
    if not os.path.isdir(os.path.join(copy, "backups")):
        problems.append("the copy took no snapshot")
    with open(log_path, encoding="utf-8", errors="replace") as fh:
        log_text = fh.read()
    own_log = os.path.join(copy, "ifma.log")       # a windowed exe writes here
    if os.path.exists(own_log):
        with open(own_log, encoding="utf-8", errors="replace") as fh:
            log_text += fh.read()
    shutil.rmtree(scratch, ignore_errors=True)
    return problems, log_text, timings


def timing_lines(timings):
    lines = []
    if "start" in timings:
        lines.append("start to first page  %.1f s" % timings["start"])
    for p, first, second in timings.get("pages", []):
        lines.append("%-24s %5.0f ms, again %4.0f ms" % (p, first * 1000, second * 1000))
    return lines


def make_zip(folder):
    """IFMA-v<version>-<windows|linux>.zip beside the folder, holding it."""
    name = "%s-%s.zip" % (os.path.basename(folder), "windows" if os.name == "nt" else "linux")
    path = os.path.join(os.path.dirname(folder), name)
    if os.path.exists(path):
        os.remove(path)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _dirs, files in os.walk(folder):
            for f in sorted(files):
                full = os.path.join(root, f)
                z.write(full, os.path.relpath(full, os.path.dirname(folder)))
    with zipfile.ZipFile(path) as z:               # read it back
        bad = z.testzip()
        if bad:
            raise ReleaseError("%s is damaged at %s" % (path, bad))
    return path


def _say(text, kind="error"):
    """A line GitHub shows on the run's page as well as in its log."""
    if os.environ.get("GITHUB_ACTIONS"):
        print("::%s title=release.py::" % kind + text.replace("%", "%25")
              .replace("\r", "%0D").replace("\n", "%0A"))
    else:
        print("  " + text)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tag", help="the release being cut, release-v<APP_VERSION>")
    ap.add_argument("--exe", default=os.path.join(HERE, "dist", "IFMA", EXE))
    ap.add_argument("--out", default=os.path.join(HERE, "release"))
    ap.add_argument("--port", type=int, default=TRY_PORT)
    args = ap.parse_args(argv)
    try:
        version = app_version()
        if args.tag:
            check_tag(args.tag, version)
        folder = make_folder(args.exe, args.out, version)
        print("folder   %s" % folder)
        problems, log_text, timings = try_copy(folder, args.port)
        if problems:
            print("FAIL     a copy of the folder:")
            for p in problems:
                _say(p)
            _say("what the copy wrote:\n" + log_text[-3000:])
            return 1
        print("tried    a copy started, answered %d addresses, left ifma.db as it was"
              % len(PAGES))
        lines = timing_lines(timings)
        for ln in lines:
            print("time     " + ln)
        if lines:
            _say("how quick a copy is, on an empty world:\n" + "\n".join(lines), "notice")
        path = make_zip(folder)
        print("zip      %s" % path)
        _say("a copy started, answered %d addresses and left ifma.db as it was; %s, %.1f MB"
             % (len(PAGES), os.path.basename(path), os.path.getsize(path) / 1e6), "notice")
        return 0
    except ReleaseError as exc:
        _say(str(exc))
        return 1


if __name__ == "__main__":
    sys.exit(main())
