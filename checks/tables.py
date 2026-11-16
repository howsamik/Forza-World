"""Every season's final tables, as text - to be compared before and after
a change to the scoring.

    python checks/tables.py dump [label]     write a dump, print where
    python checks/tables.py dump --db PATH [label]
                                             the same, from a copy of another
                                             database (a probe's, say)
    python checks/tables.py diff [A] [B]     what moved between two dumps
                                             (the newest two when omitted)

A change to how places are decided is safe when you can see exactly which
places it moved. Countback is meant to move the fifteen that were settled
by the alphabet; anything else that moves in the same diff is a bug.

A dump holds, for every season: the drivers' table (place, name, points,
wins, podiums), the constructors' table in the merged order the app
shows, and who took the titles - and then every driver's licence total as
today's code rebuilds it.

It works on a COPY of ifma.db. The copy is made first, both modules are
pointed at it, and that is asserted before anything is read; the licence
rebuild writes, and it writes to the copy. Dumps go to backups/tables/,
which git ignores along with the rest of backups/: they are made of your
data.
"""
import contextlib
import datetime
import difflib
import io
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "backups", "tables")


def tables_of(ifma):
    """The dump, as a list of lines, from whatever database the app is
    pointed at."""
    lines = []
    with ifma.app.test_request_context():
        db = ifma.get_flask_db()
        seasons = db.execute("""
            SELECT season.id, season.season_number, season.is_completed,
                   championship.name AS champ
            FROM season JOIN era ON era.id = season.era_id
            JOIN championship ON championship.id = era.championship_id
            ORDER BY championship.tier, championship.name, season.season_number
        """).fetchall()
        titles = ifma.season_titles()
        for s in seasons:
            drivers, teams, used, total = ifma.compute_standings(s["id"])
            lines.append("== %s season %d (%s, %d of %d rounds scored) ==" % (
                s["champ"], s["season_number"],
                "finished" if s["is_completed"] else "running", used, total))
            lines.append("drivers")
            for d in drivers:
                lines.append("  %2d%s %-28s %6s pts  %2d wins  %2d podiums" % (
                    d["rank"], "=" if d.get("level") else " ", d["name"],
                    ("%g" % d["points"]), d["wins"], d["podiums"]))
            ranks, order = ifma.constructor_ranks(s["id"])
            by_id = {t["id"]: t for t in teams}
            names = {r["id"]: r["team_name"] for r in db.execute(
                "SELECT id, team_name FROM team_entry WHERE season_id = ?", (s["id"],))}
            lines.append("constructors")
            for te in order:
                t = by_id.get(te)
                lines.append("  %2d  %-28s %6s pts" % (
                    ranks[te], names.get(te, "entry %d" % te),
                    ("%g" % t["points"]) if t else "-"))
            won = titles.get(s["id"], {})
            wdc = next((d["name"] for d in drivers if d["id"] == won.get("wdc")), None)
            lines.append("titles  drivers: %s | constructors: %s" % (
                wdc or "-", names.get(won.get("wcc"), "-")))
            lines.append("")
        totals = ifma.recompute_slp()
        lines.append("== licence points, rebuilt ==")
        for r in db.execute("SELECT id, full_name FROM driver ORDER BY full_name"):
            lines.append("  %-28s %6s" % (r["full_name"], "%g" % totals.get(r["id"], 0)))
    return lines


def dump(label="", source=None):
    source = os.path.abspath(source or os.path.join(HERE, "ifma.db"))
    if not os.path.exists(source):
        sys.exit("There is no database at %s." % source)
    sys.path.insert(0, HERE)
    with contextlib.redirect_stdout(io.StringIO()):
        import database
        import app as ifma
    tmp = tempfile.mkdtemp(prefix="ifma-tables-")
    copy = os.path.join(tmp, "copy-of-ifma.db")
    try:
        shutil.copy2(source, copy)
        database.DATABASE_PATH = copy
        ifma.DATABASE_PATH = copy
        for path in (database.DATABASE_PATH, ifma.DATABASE_PATH):
            assert os.path.abspath(path) == os.path.abspath(copy)
            assert os.path.abspath(path) != os.path.abspath(source)
        with contextlib.redirect_stdout(io.StringIO()):
            database.init_db()
        lines = tables_of(ifma)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(OUT, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    safe = "".join(c if c.isalnum() or c in "-_" else "-" for c in label.strip())
    path = os.path.join(OUT, "tables-%s%s.txt" % (stamp, "-" + safe if safe else ""))
    with io.open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("%d seasons, %d lines -> %s" % (
        sum(1 for ln in lines if ln.startswith("== ") and "season" in ln), len(lines), path))
    return path


def diff(a=None, b=None):
    if not (a and b):
        found = sorted(f for f in os.listdir(OUT) if f.startswith("tables-")) \
            if os.path.isdir(OUT) else []
        if len(found) < 2:
            sys.exit("Two dumps are needed; there are %d in %s." % (len(found), OUT))
        a, b = (os.path.join(OUT, f) for f in found[-2:])
    old = io.open(a, encoding="utf-8").read().splitlines()
    new = io.open(b, encoding="utf-8").read().splitlines()
    print("before: %s\nafter:  %s\n" % (a, b))
    moved, season = 0, ""
    for ln in difflib.unified_diff(old, new, lineterm="", n=0):
        if ln.startswith(("---", "+++")):
            continue
        if ln.startswith("@@"):
            # Which season this hunk is in: the last heading at or above it.
            at = int(ln.split("+")[1].split(",")[0].split(" ")[0]) - 1
            head = next((x for x in reversed(new[:max(at, 0) + 1]) if x.startswith("== ")), "")
            if head != season:
                season = head
                print(season)
            continue
        moved += 1
        print("   " + ln)
    print("\n%s" % ("Nothing moved." if not moved else "%d lines differ." % moved))
    return moved


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    if args[:1] == ["dump"]:
        rest, source = args[1:], None
        if "--db" in rest:
            i = rest.index("--db")
            if i + 1 >= len(rest):
                sys.exit("--db needs a path")
            source, rest = rest[i + 1], rest[:i] + rest[i + 2:]
        dump(" ".join(rest), source)
    elif args[:1] == ["diff"]:
        diff(*args[1:3])
    else:
        print(__doc__)
