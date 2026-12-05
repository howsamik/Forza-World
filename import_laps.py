"""Enter the fastest laps of whole seasons, round by round, from Sam's own
lists (2026-12-05: "this is data I have, just not in the database yet").

    python import_laps.py                  dry run: the whole import, on a
                                           temporary copy, and what it changes
    python import_laps.py --apply          snapshot ifma.db, then the same, for
                                           real, and an undo file beside the
                                           snapshot
    python import_laps.py --undo FILE      dry run of putting back what one
                                           --apply changed; with --apply, for real
                                           (a snapshot first)
    python import_laps.py --csv PATH       another list
    python import_laps.py --db PATH

The list, docs_data/source/fastest-laps.csv, has one row a round:
championship, season, round, fastest lap (the driver's full name), note.

A row is entered only when its round is on the calendar, is not cancelled,
and the driver it names has a result in that round under exactly that name.
Anything else is reported and left out, never guessed. A round that already
records the lap as listed is left alone; one that records someone else is
changed, and the report says from whom. Then every total derived from
results is rebuilt, as the Workshop's fastest-lap page does: where a
season's rounds all record their lap, the rounds decide its fastest-lap
points and its super wins (engine.fl_points_on_record), and the codex's
totals for it are only checked. Run twice, the second run changes nothing.

The report says what moves: every driver's and constructor's points and
place that change, every licence total, the seasons whose laps and super
wins can now be counted, and the differences with Sam's own records that
appear, change or are settled.
"""
import argparse
import contextlib
import csv
import datetime
import io
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

DEFAULT_LIST = os.path.join(HERE, "docs_data", "source", "fastest-laps.csv")


# -- the list -----------------------------------------------------------------
def read_list(path):
    """[row] of the list, each with its line number, and [problem]. A row
    whose season or round is not a number is a problem, not a guess."""
    rows, problems = [], []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for line, rec in enumerate(csv.DictReader(f), 2):
            rec = {(k or "").strip().lower(): (v or "").strip() for k, v in rec.items()}
            where = "line %d" % line
            try:
                season, rnd = int(rec.get("season", "")), int(rec.get("round", ""))
            except ValueError:
                problems.append("%s: the season and the round must be numbers (%r, %r)"
                                % (where, rec.get("season"), rec.get("round")))
                continue
            name = rec.get("fastest lap", "")
            if not name:
                problems.append("%s: no driver named" % where)
                continue
            rows.append({"line": line, "championship": rec.get("championship", ""),
                         "season": season, "round": rnd, "name": name})
    return rows, problems


def plan(db, rows):
    """(changes, unchanged, problems). A change: the round, the result to
    mark, and who holds the lap now."""
    races = {}
    for r in db.execute("""
            SELECT ra.id, ra.round_number AS rnd, ra.is_cancelled, s.season_number AS n,
                   c.name AS champ
            FROM race ra JOIN season s ON s.id = ra.season_id
            JOIN era e ON e.id = s.era_id JOIN championship c ON c.id = e.championship_id"""):
        races.setdefault((r["champ"].lower(), r["n"], r["rnd"]), []).append(r)
    changes, unchanged, problems, seen = [], 0, [], {}
    for row in rows:
        where = "%s season %d, round %d (line %d)" % (
            row["championship"], row["season"], row["round"], row["line"])
        hits = races.get((row["championship"].lower(), row["season"], row["round"]), [])
        if len(hits) != 1:
            problems.append("%s: %s" % (where, "no such round" if not hits else "two rounds by that number"))
            continue
        race = hits[0]
        if race["is_cancelled"]:
            problems.append("%s: the round was cancelled" % where)
            continue
        if race["id"] in seen:
            if seen[race["id"]] != row["name"].lower():
                problems.append("%s: listed twice, with two drivers; the first is kept" % where)
            continue
        seen[race["id"]] = row["name"].lower()
        results = db.execute("""
            SELECT rr.id, rr.driver_id, rr.fastest_lap, rr.status, d.full_name
            FROM race_result rr JOIN driver d ON d.id = rr.driver_id
            WHERE rr.race_id = ? ORDER BY rr.id""", (race["id"],)).fetchall()
        named = [r for r in results if r["full_name"].strip().lower() == row["name"].lower()]
        if len(named) != 1:
            problems.append("%s: %s" % (where, (
                "%s has no result in this round" % row["name"]) if not named else
                "%s has two results in this round" % row["name"]))
            continue
        holders = [r for r in results if r["fastest_lap"]]
        if [r["id"] for r in holders] == [named[0]["id"]]:
            unchanged += 1
            continue
        changes.append({"race_id": race["id"], "result_id": named[0]["id"],
                        "driver_id": named[0]["driver_id"], "name": named[0]["full_name"],
                        "where": where, "classified": named[0]["status"] == "classified",
                        "was": [r["full_name"] for r in holders],
                        "was_ids": [r["id"] for r in holders]})
    return changes, unchanged, problems


# -- writing, and putting back ------------------------------------------------
def _notes_of(db, race_id):
    return [dict(r) for r in db.execute("""
        SELECT * FROM data_note WHERE table_name = 'race_result' AND column_name = 'fastest_lap'
          AND row_id IN (SELECT id FROM race_result WHERE race_id = ?)""", (race_id,))]


def write(db, changes):
    """Mark each round's lap. Returns what --undo needs to put it back:
    every round's holders before, the result marked, and any note that
    called the old lap invented (it is entered by hand now, as the
    Workshop's own page has it)."""
    undo = []
    for ch in changes:
        notes = _notes_of(db, ch["race_id"])
        db.execute("UPDATE race_result SET fastest_lap = 0 WHERE race_id = ?", (ch["race_id"],))
        db.execute("UPDATE race_result SET fastest_lap = 1 WHERE id = ?", (ch["result_id"],))
        for n in notes:
            db.execute("DELETE FROM data_note WHERE id = ?", (n["id"],))
        undo.append({"race_id": ch["race_id"], "where": ch["where"], "set": ch["result_id"],
                     "was": ch["was_ids"], "notes": notes})
    return undo


def put_back(db, undo):
    """Undo one --apply, round by round. A round whose lap was changed
    again since is left as it is now, and reported."""
    done, left = [], []
    for u in reversed(undo):
        now = [r["id"] for r in db.execute(
            "SELECT id FROM race_result WHERE race_id = ? AND fastest_lap = 1 ORDER BY id",
            (u["race_id"],))]
        if now != [u["set"]]:
            left.append("%s: changed since the import, left as it is" % u["where"])
            continue
        db.execute("UPDATE race_result SET fastest_lap = 0 WHERE race_id = ?", (u["race_id"],))
        for rid in u["was"]:
            db.execute("UPDATE race_result SET fastest_lap = 1 WHERE id = ?", (rid,))
        for n in u["notes"]:
            cols = list(n)
            db.execute("INSERT OR IGNORE INTO data_note (%s) VALUES (%s)" % (
                ",".join(cols), ",".join("?" * len(cols))), [n[c] for c in cols])
        done.append(u["where"])
    return done, left


# -- what moved -----------------------------------------------------------------
def digest(ifma):
    """Every season's drivers' and constructors' points and places, and every
    licence total. A constructor's place is the one every page shows
    (engine.constructor_ranks: a recorded place stands), not the one its
    points alone would give."""
    import engine
    db = ifma.get_flask_db()
    ifma.invalidate_standings()
    out = {}
    for s in db.execute("SELECT id FROM season"):
        d, t, _u, _n = engine.compute_standings(s["id"])
        ranks, _order = engine.constructor_ranks(s["id"], t)
        out[s["id"]] = ({r["id"]: (r["rank"], r["points"]) for r in d},
                        {r["id"]: (ranks.get(r["id"], r["rank"]), r["points"]) for r in t})
    slp = {r["id"]: r["total_slp"] for r in db.execute("SELECT id, total_slp FROM driver")}
    return out, slp


def look(ifma):
    """What an import may move, read in a request of its own: the tables
    and licences (digest), whether each season's laps and
    super wins can be counted, the super wins counted round by round, and
    every difference with Sam's own records."""
    import engine
    with ifma.app.app_context(), ifma.app.test_request_context():
        db = ifma.get_flask_db()
        tables, slp = digest(ifma)
        seasons = {r["id"]: r for r in db.execute("""
            SELECT s.id, s.season_number AS n, c.name AS champ FROM season s
            JOIN era e ON e.id = s.era_id JOIN championship c ON c.id = e.championship_id""")}
        counted = {sid: (engine.fl_known_by_round(sid), engine.super_wins_known(sid)) for sid in seasons}
        supers = {}
        for r in db.execute("""
                SELECT ra.season_id AS sid, rr.finish_position AS pos, rr.status, rr.fastest_lap AS fl,
                       rr.start_position AS start, d.full_name
                FROM race_result rr JOIN race ra ON ra.id = rr.race_id
                JOIN driver d ON d.id = rr.driver_id"""):
            if engine.super_wins_known(r["sid"]) and engine.is_super_win(
                    engine.super_win_rule(r["sid"]), r["pos"], r["status"], r["fl"], r["start"]):
                supers.setdefault(r["sid"], {}).setdefault(r["full_name"], 0)
                supers[r["sid"]][r["full_name"]] += 1
        drivers = {r["id"]: r["full_name"] for r in db.execute("SELECT id, full_name FROM driver")}
        teams = {r["id"]: r["n"] for r in db.execute(
            "SELECT id, COALESCE(entry_name, team_name) AS n FROM team_entry")}
        # Every difference with Sam's records, not only the laps': a point
        # moved can put a recorded constructors' place behind the next.
        found = {}
        for c in engine.contradictions():
            where = ("%s season %d" % (seasons[c["season_id"]]["champ"], seasons[c["season_id"]]["n"])
                     if c["season_id"] in seasons else "")
            who = (drivers.get(c["subject_id"], "") if c["subject"] == "driver" else
                   "%s, %s" % (where, teams.get(c["subject_id"], "")) if c["subject"] == "team_entry"
                   else where)
            found[(c["key"], c["season_id"], c.get("driver_id"))] = "%s: %s" % (who, c["text"])
        names = {"d": drivers,
                 "t": teams,
                 "slp": drivers}
    return {"tables": tables, "slp": slp, "seasons": seasons, "counted": counted,
            "supers": supers, "found": found, "names": names}


def _ordinal(n):
    if not n:
        return "-"
    return "%d%s" % (n, "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))


def compare(before, after):
    """The report's lines on what moved between two looks."""
    out = []
    seasons = after["seasons"]
    label = lambda sid: "%s season %d" % (seasons[sid]["champ"], seasons[sid]["n"]) if sid in seasons else str(sid)
    order = sorted(after["tables"], key=lambda s: (seasons[s]["champ"], seasons[s]["n"]) if s in seasons else ("", s))

    moved = []
    for sid in order:
        bd, bt = before["tables"].get(sid, ({}, {}))
        ad, at = after["tables"][sid]
        for kind, b, a, names in (("d", bd, ad, after["names"]["d"]), ("t", bt, at, after["names"]["t"])):
            for k in sorted(set(a) | set(b), key=lambda k: (a.get(k) or b.get(k))[0] or 99):
                if b.get(k) != a.get(k):
                    (rb, pb), (ra, pa) = b.get(k, (None, 0)), a.get(k, (None, 0))
                    moved.append("  %s: %s, %g -> %g points, %s -> %s" % (
                        label(sid), names.get(k, k), pb, pa, _ordinal(rb), _ordinal(ra)))
    out.append("points or places that change: %d" % len(moved))
    out.extend(moved)

    slp = [(after["names"]["slp"].get(k, k), before["slp"].get(k), v)
           for k, v in after["slp"].items() if before["slp"].get(k) != v]
    out.append("licence totals that change: %d" % len(slp))
    out.extend("  %s: %s -> %s" % x for x in sorted(slp))

    newly = [sid for sid in order if after["counted"][sid][0] and not before["counted"].get(sid, (True,))[0]]
    out.append("seasons whose rounds now all record their fastest lap: %d" % len(newly))
    for sid in newly:
        sw = after["supers"].get(sid, {})
        out.append("  %s: super wins counted round by round now, %d%s" % (
            label(sid), sum(sw.values()),
            " (%s)" % ", ".join("%s %d" % x for x in sorted(sw.items(), key=lambda x: (-x[1], x[0])))
            if sw else ""))

    gone = [t for k, t in before["found"].items() if k not in after["found"]]
    new = [t for k, t in after["found"].items() if k not in before["found"]]
    changed = [(before["found"][k], t) for k, t in after["found"].items()
               if k in before["found"] and before["found"][k] != t]
    out.append("differences with your records: %d before, %d after" % (
        len(before["found"]), len(after["found"])))
    out.extend("  settled: " + t for t in gone)
    out.extend("  new:     " + t for t in new)
    out.extend("  now:     " + t for _b, t in changed)
    return out


# -- a run --------------------------------------------------------------------
def _point(path, ifma, database):
    """Point the app at `path`, and see that it took."""
    database.DATABASE_PATH = path
    ifma.DATABASE_PATH = path
    for p in (database.DATABASE_PATH, ifma.DATABASE_PATH):
        assert os.path.abspath(p) == os.path.abspath(path), p
    with contextlib.redirect_stdout(io.StringIO()):
        database.init_db()


def run(path, ifma, database, rows, read_problems=()):
    """The import, on the database at `path`: (report lines, undo record)."""
    _point(path, ifma, database)
    before = look(ifma)
    with ifma.app.app_context(), ifma.app.test_request_context():
        db = ifma.get_flask_db()
        changes, unchanged, problems = plan(db, rows)
        try:
            undo = write(db, changes)
            ifma.invalidate_standings()
            ifma.recompute_totals()
            db.commit()
        except Exception:
            db.rollback()
            raise
    after = look(ifma)
    report = ["rounds in the list: %d" % len(rows),
              "rounds already as listed: %d" % unchanged,
              "rounds entered: %d" % len(changes)]
    for ch in changes:
        report.append("  %s: %s%s%s" % (
            ch["where"], ch["name"], "" if ch["classified"] else " (not classified)",
            ", in place of %s" % " and ".join(ch["was"]) if ch["was"] else ""))
    report.extend(compare(before, after))
    problems = list(read_problems) + problems
    report.append("left out, not guessed: %d" % len(problems))
    report.extend("  " + p for p in problems)
    return report, undo


def run_undo(path, ifma, database, undo):
    """Put back one --apply, on the database at `path`: report lines."""
    _point(path, ifma, database)
    before = look(ifma)
    with ifma.app.app_context(), ifma.app.test_request_context():
        db = ifma.get_flask_db()
        try:
            done, left = put_back(db, undo)
            ifma.invalidate_standings()
            ifma.recompute_totals()
            db.commit()
        except Exception:
            db.rollback()
            raise
    after = look(ifma)
    report = ["rounds put back: %d" % len(done)] + ["  " + w for w in done]
    report += compare(before, after)
    report.append("left as they are: %d" % len(left))
    report.extend("  " + w for w in left)
    return report


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--db", default=os.path.join(HERE, "ifma.db"))
    ap.add_argument("--csv", default=DEFAULT_LIST, help="the list of laps")
    ap.add_argument("--undo", metavar="FILE", help="put back what one --apply changed")
    ap.add_argument("--apply", action="store_true", help="write (after a snapshot)")
    args = ap.parse_args(argv)
    target = os.path.abspath(args.db)
    if not os.path.exists(target):
        sys.exit("No database at %s" % target)
    undo = None
    if args.undo:
        with open(args.undo, encoding="utf-8") as f:
            undo = json.load(f)
        if os.path.abspath(undo.get("db", target)) != target:
            print("Note: this undo file was written for %s." % undo.get("db"))
    else:
        rows, read_problems = read_list(args.csv)

    with contextlib.redirect_stdout(io.StringIO()):
        import database
        import app as ifma

    def go(path):
        if undo is not None:
            return run_undo(path, ifma, database, undo["rounds"]), None
        return run(path, ifma, database, rows, read_problems)

    if not args.apply:
        tmp = tempfile.mkdtemp(prefix="ifma-laps-")
        copy = os.path.join(tmp, "copy.db")
        try:
            shutil.copy2(target, copy)
            assert os.path.abspath(copy) != target
            report, _u = go(copy)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        print("DRY RUN, on a copy of %s. Nothing was written to it.\n" % target)
        print("\n".join(report))
        print("\nRun again with --apply to write it.")
        return 0

    ifma.DATABASE_PATH = target
    database.DATABASE_PATH = target
    snap = ifma.snapshot_database(label="before-undo-import-laps" if undo else "before-import-laps")
    if not snap or not os.path.exists(snap):
        sys.exit("The snapshot was not written; nothing changed.")
    report, record = go(target)
    print("Written to %s.\nSnapshot first: %s\n" % (target, snap))
    print("\n".join(report))
    if record:
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        path = os.path.join(ifma.backup_dir(), "ifma-%s-undo-import-laps.json" % stamp)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"db": target, "written": stamp, "list": os.path.abspath(args.csv),
                       "rounds": record}, f, indent=1)
        print("\nTo put it back: python import_laps.py --undo %s --apply" % path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
