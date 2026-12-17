"""Is the app fit to commit? One command, one answer.

    python check.py            everything below (about three minutes)
    python check.py --fast     the linter and the templates only (seconds;
                               this is what the git hook runs)
    python check.py --real     also open the pages of a COPY of ifma.db
    python check.py --real --all   ... every page, not a sample of each kind

What it runs, in this order:

  lint        pyflakes over the project's own Python. An undefined name is
              a crash waiting for its route: Settings failed on every save
              for two months on one, and this reports it in two seconds.
  templates   every template compiles.
  tests       the unit tests. They include the three that look at the app
              from the outside: every page answers on a small world, every
              page answers on an EMPTY world, and every edit form posted
              back untouched leaves the database exactly as it was.
  real        with --real: the same walk over a copy of the real database.
              The copy is made first and the app is pointed at it; ifma.db
              itself is only ever read by the file copy.

It exits 0 when everything passed and 1 otherwise. Nothing here is needed
to run IFMA, and none of it is part of the exe.

pyflakes is a developer tool, not a dependency of the app:
    python -m pip install pyflakes
Without it the lint step says so and the rest still runs.
"""
import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = ["app.py", "engine.py", "database.py", "codex.py", "check.py",
           "import_recorded.py", "fw_data.py", "fw_views.py", "fw_work.py",
           "test_rules.py", "release.py", "desktop.py", "pagecache.py", "checks"]


def step(name):
    print("%-10s " % name, end="", flush=True)
    return time.perf_counter()


def done(start, ok, note=""):
    print("%s  %5.1fs  %s" % ("ok  " if ok else "FAIL", time.perf_counter() - start, note))
    return ok


def lint():
    t = step("lint")
    import importlib.util
    if importlib.util.find_spec("pyflakes") is None:
        print("skipped - pyflakes is not installed (python -m pip install pyflakes)")
        return True
    files = [f for f in SOURCES if os.path.exists(os.path.join(HERE, f))]
    run = subprocess.run([sys.executable, "-m", "pyflakes"] + files,
                         cwd=HERE, capture_output=True, text=True)
    lines = [ln for ln in (run.stdout + run.stderr).splitlines() if ln.strip()]
    ok = done(t, not lines, "%d files" % len(files) if not lines
              else "%d message%s" % (len(lines), "" if len(lines) == 1 else "s"))
    for ln in lines:
        print("           " + ln)
    return ok


def templates():
    t = step("templates")
    sys.path.insert(0, HERE)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            import app as ifma
    except Exception as exc:                      # noqa: BLE001 - reported below
        # The app does not even import: report it as the failure it is,
        # rather than stop the check halfway with a traceback.
        done(t, False, "the app does not import")
        print("           %s: %s" % (type(exc).__name__, exc))
        return False
    bad, names = [], sorted(n for n in os.listdir(os.path.join(HERE, "templates"))
                            if n.endswith(".html"))
    for name in names:
        try:
            ifma.app.jinja_env.get_template(name)
        except Exception as exc:                  # noqa: BLE001 - reported below
            bad.append("%s: %s" % (name, exc))
    ok = done(t, not bad, "%d templates" % len(names))
    for b in bad:
        print("           " + b)
    return ok


def tests():
    t = step("tests")
    run = subprocess.run([sys.executable, "-m", "unittest", "test_rules"],
                         cwd=HERE, capture_output=True, text=True)
    err = [ln for ln in run.stderr.splitlines()]
    summary = next((ln for ln in reversed(err) if ln.startswith("Ran ")), "no summary")
    ok = done(t, run.returncode == 0, summary)
    if not ok:
        # Everything from the first failure on, without the dots.
        start = next((i for i, ln in enumerate(err) if ln.startswith("=" * 20)), 0)
        for ln in err[start:start + 120]:
            print("           " + ln)
    return ok


def real(everything):
    t = step("real")
    source = os.path.join(HERE, "ifma.db")
    if not os.path.exists(source):
        print("skipped - there is no ifma.db here")
        return True
    sys.path.insert(0, HERE)
    with contextlib.redirect_stdout(io.StringIO()):
        import database
        import app as ifma
    from checks import pages
    tmp = tempfile.mkdtemp(prefix="ifma-check-")
    copy = os.path.join(tmp, "copy-of-ifma.db")
    try:
        shutil.copy2(source, copy)
        database.DATABASE_PATH = copy
        ifma.DATABASE_PATH = copy
        # A guard that has not been seen working is not a guard: both
        # modules hold their own path, and neither may still name ifma.db.
        for path in (database.DATABASE_PATH, ifma.DATABASE_PATH):
            assert os.path.abspath(path) == os.path.abspath(copy)
            assert os.path.abspath(path) != os.path.abspath(source)
        with contextlib.redirect_stdout(io.StringIO()):
            database.init_db()                    # migrations, on the copy
        client = ifma.app.test_client()
        opened, problems = pages.walk(ifma.app, client,
                                      per_endpoint=None if everything else 12)
        note = "%d pages of a copy of ifma.db%s" % (
            len(opened), "" if everything else " (12 of each kind; --all for every one)")
        ok = done(t, not problems, note)
        for url, what, source_page in problems[:40]:
            print("           %s\n               %s (reached from %s)" % (url, what, source_page))
        if len(problems) > 40:
            print("           ... and %d more" % (len(problems) - 40))
        return ok
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv):
    fast = "--fast" in argv
    results = [lint(), templates()]
    if not fast:
        results.append(tests())
        if "--real" in argv:
            results.append(real("--all" in argv))
    ok = all(results)
    print("\n%s" % ("All checks passed." if ok else "NOT fit to commit."))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
