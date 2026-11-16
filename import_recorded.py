"""Load the user's own records into the database, and take the invented
fastest laps out (the rulings of 2026-11-16; plan package 3B).

    python import_recorded.py                  dry run: the whole import, on a
                                               temporary copy, and what it changed
    python import_recorded.py --apply          snapshot ifma.db, then the same, for real
    python import_recorded.py --db PATH [--apply]

What goes in, into the table `recorded_figure` (engine.py, "Recorded figures"):

  codex    fastest-lap points per driver per finished Formula X season, from
           docs_data/source/IFMA_Master_Data_Codex.md. In those seasons they
           ARE the fastest-lap points: the standings read them, not the rounds.
  drivers  the roster in docs_data/drivers.json: each driver's Formula X career
           up to season 19 - wins, podiums, super wins, fastest laps,
           retirements, licence points. The super wins are the app's figure
           for those seasons; the rest are checked against the results.
  teams    docs_data/seasons.json: wins, podiums and points per team per
           finished Formula X season, checked against the results.

What comes out: every fastest lap the app logged as invented (data_note, kind
'arbitrary', race_result.fastest_lap) is set back to "no fastest lap" and its
note deleted. The invented season summaries are not touched.

Each source's rows are replaced whole, in one transaction with the removal;
then every total derived from results is rebuilt. Run twice, the second run
changes nothing. A name that matches nobody is reported and left out, never
guessed.
"""
import argparse
import contextlib
import io
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

FX = "Formula X"
ROSTER_THROUGH = 19          # "until Season 19", as the roster's heading says
# Written one way in the roster, another in the pairings and the database.
ROSTER_ALIASES = {"nikolaskarkels": "nicolaskarkels"}


def num(text):
    """A count from the documents, or None. "none" is nought."""
    t = (text or "").strip().lower()
    if t in ("none", "0"):
        return 0.0
    m = re.fullmatch(r"\d+(?:[.,]\d+)?", t)
    return float(t.replace(",", ".")) if m else None


def wins_of(best_race):
    """The roster gives wins as the best race and how often: "1st x44"."""
    t = (best_race or "").strip().lower()
    if not t:
        return None
    m = re.match(r"1st(?:\s*x\s*(\d+))?", t)
    if m:
        return float(m.group(1) or 1)
    return 0.0


def fx_seasons(db):
    """{season_number: row} for Formula X."""
    return {r["n"]: r for r in db.execute("""
        SELECT s.id, s.season_number AS n, s.is_completed
        FROM season s JOIN era e ON e.id = s.era_id
        JOIN championship c ON c.id = e.championship_id
        WHERE c.name = ?""", (FX,))}


def plan(db, codex, verify_codex):
    """Every row each source would hold, what could not be placed, and
    which team lines were placed by the start of a name, to be checked."""
    fold = codex.fold
    seasons = fx_seasons(db)
    problems, loose = [], []
    rows = {"codex": [], "drivers": [], "teams": []}

    # -- codex: fastest-lap points per driver per finished season ---------
    fl = verify_codex.fx_fastest_lap_points(codex.load_lines())
    for n, got in sorted(fl.items()):
        s = seasons.get(n)
        if s is None:
            problems.append("codex S%d: no such Formula X season here" % n)
            continue
        if not s["is_completed"]:
            problems.append("codex S%d: the season is still running, left to its rounds" % n)
            continue
        racing = {}
        for r in db.execute("""
                SELECT DISTINCT d.id, d.full_name FROM race_result rr
                JOIN race ra ON ra.id = rr.race_id JOIN driver d ON d.id = rr.driver_id
                WHERE ra.season_id = ?""", (s["id"],)):
            racing[fold(r["full_name"])] = r["id"]
        for name, pts in sorted(got.items()):
            if not pts:
                continue
            did = racing.get(name)
            if did is None:
                problems.append("codex S%d: %s has %d fastest-lap points and no result "
                                "that season" % (n, name, pts))
                continue
            rows["codex"].append(("driver", did, s["id"], None, "fl_points", float(pts),
                                  "codex", "Formula X season %d" % n))

    # -- drivers: the roster, Formula X careers through season 19 ---------
    through = seasons.get(ROSTER_THROUGH)
    if through is None or not through["is_completed"]:
        problems.append("roster: Formula X season %d is not a finished season here; "
                        "the roster is left out" % ROSTER_THROUGH)
    else:
        by_name = {fold(r["full_name"]): r["id"]
                   for r in db.execute("SELECT id, full_name FROM driver")}
        with io.open(os.path.join(HERE, "docs_data", "drivers.json"),
                     encoding="utf-8") as f:
            roster = json.load(f)["roster"]
        for rec in roster:
            key = fold(rec["name"])
            did = by_name.get(ROSTER_ALIASES.get(key, key))
            if did is None:
                problems.append("roster: %s matches no driver" % rec["name"])
                continue
            figures = {"wins": wins_of(rec["best_race"]),
                       "podiums": num(rec["podiums"]),
                       "super_wins": num(rec["superwins"]),
                       "fastest_laps": num(rec["fastest_laps"]),
                       "licence": num(rec["slp_total"]),
                       "retirements": num(rec["dnf"])}
            for fig, value in figures.items():
                if value is None:
                    problems.append("roster: %s, %s is not a number" % (rec["name"], fig))
                    continue
                rows["drivers"].append(("driver", did, None, through["id"], fig, value,
                                        "drivers", "raced %s" % (rec["raced"] or "?")))

    # -- teams: the teams' history, per finished season -------------------
    entries = {}
    for r in db.execute("SELECT id, season_id, team_name, entry_name FROM team_entry"):
        entries.setdefault(r["season_id"], []).append(r)
    with io.open(os.path.join(HERE, "docs_data", "seasons.json"), encoding="utf-8") as f:
        history = json.load(f)
    for rec in history:
        s = seasons.get(rec["season"])
        if s is None or not s["is_completed"]:
            continue
        want = fold(rec["team_name"])
        ents = entries.get(s["id"], [])
        hit = [e for e in ents if want in (fold(e["team_name"]), fold(e["entry_name"]))]
        if not hit:
            # Written differently in the history ("Alpha Tauri" for an entry
            # named "AlphaTauri Honda"): placed, and listed to be checked.
            hit = [e for e in ents if fold(e["team_name"]).startswith(want)
                   or want.startswith(fold(e["team_name"]))]
            if len(hit) == 1:
                loose.append("teams S%d: %s -> %s" % (rec["season"], rec["team_name"],
                                                      hit[0]["team_name"]))
        if len(hit) != 1:
            problems.append("teams S%d: %s matches %d season entries" % (
                rec["season"], rec["team_name"], len(hit)))
            continue
        for fig in ("wins", "podiums", "points"):
            value = num(rec.get(fig))
            if value is None:
                continue
            rows["teams"].append(("team_entry", hit[0]["id"], s["id"], None, fig, value,
                                  "teams", "teams' history, line %s" % rec["line"]))
    return rows, problems, loose


def digest(ifma):
    """Every season's drivers' and constructors' points and places, and every
    licence total: what the import is allowed to move."""
    db = ifma.get_flask_db()
    ifma.invalidate_standings()
    out = {}
    for s in db.execute("SELECT id FROM season"):
        d, t, _u, _n = ifma.compute_standings(s["id"])
        out[s["id"]] = ({r["id"]: (r["rank"], r["points"]) for r in d},
                        {r["id"]: (r["rank"], r["points"]) for r in t})
    slp = {r["id"]: r["total_slp"] for r in db.execute("SELECT id, total_slp FROM driver")}
    return out, slp


def run(path, ifma, database, codex, verify_codex):
    """The import, on the database at `path`. Returns its report lines."""
    database.DATABASE_PATH = path
    ifma.DATABASE_PATH = path
    for p in (database.DATABASE_PATH, ifma.DATABASE_PATH):
        assert os.path.abspath(p) == os.path.abspath(path), p
    with contextlib.redirect_stdout(io.StringIO()):
        database.init_db()
    report = []
    with ifma.app.test_request_context():
        db = ifma.get_flask_db()
        before, slp_before = digest(ifma)
        rows, problems, loose = plan(db, codex, verify_codex)
        invented = db.execute("""
            SELECT row_id FROM data_note WHERE kind = 'arbitrary'
              AND table_name = 'race_result' AND column_name = 'fastest_lap'""").fetchall()
        ids = [r["row_id"] for r in invented]
        had = {r["source"]: r["n"] for r in db.execute(
            "SELECT source, COUNT(*) AS n FROM recorded_figure GROUP BY source")}
        try:
            for source, new in rows.items():
                db.execute("DELETE FROM recorded_figure WHERE source = ?", (source,))
                db.executemany("""
                    INSERT INTO recorded_figure (subject, subject_id, season_id,
                        through_season_id, figure, value, source, note)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)""", new)
            for i in range(0, len(ids), 500):
                chunk = ids[i:i + 500]
                marks = ",".join("?" * len(chunk))
                db.execute("UPDATE race_result SET fastest_lap = 0 WHERE id IN (%s)" % marks,
                           chunk)
                db.execute("DELETE FROM data_note WHERE kind = 'arbitrary' AND "
                           "table_name = 'race_result' AND column_name = 'fastest_lap' "
                           "AND row_id IN (%s)" % marks, chunk)
            ifma.invalidate_standings()
            ifma.recompute_totals()
            db.commit()
        except Exception:
            db.rollback()
            raise
        after, slp_after = digest(ifma)
        found = ifma.contradictions()

        names = {r["id"]: "%s S%d" % (r["c"], r["n"]) for r in db.execute("""
            SELECT s.id, s.season_number AS n, c.name AS c FROM season s
            JOIN era e ON e.id = s.era_id JOIN championship c ON c.id = e.championship_id""")}
        report.append("recorded figures, by source (before -> after):")
        for source, new in rows.items():
            report.append("  %-8s %4d -> %4d" % (source, had.get(source, 0), len(new)))
        report.append("invented fastest laps taken out: %d" % len(ids))
        moved = []
        for sid in sorted(after, key=lambda s: names.get(s, "")):
            bd, bt = before.get(sid, ({}, {}))
            ad, at = after[sid]
            dp = sum(1 for k in ad if bd.get(k, (None, None))[1] != ad[k][1])
            dr = sum(1 for k in ad if bd.get(k, (None, None))[0] != ad[k][0])
            tp = sum(1 for k in at if bt.get(k, (None, None))[1] != at[k][1])
            tr = sum(1 for k in at if bt.get(k, (None, None))[0] != at[k][0])
            if dp or tp:
                moved.append("  %-16s drivers: %2d totals, %2d places | constructors: "
                             "%2d totals, %2d places" % (names.get(sid, sid), dp, dr, tp, tr))
        report.append("seasons whose tables changed: %d" % len(moved))
        report.extend(moved)
        report.append("licence totals changed: %d" % sum(
            1 for k in slp_after if slp_before.get(k) != slp_after[k]))
        report.append("records that disagree with the results, after: %d" % len(found))
        kinds = {}
        for f in found:
            kinds[f["kind"]] = kinds.get(f["kind"], 0) + 1
        for k, n in sorted(kinds.items()):
            report.append("  %-8s %d" % (k, n))
        report.append("placed by the start of a name, to check: %d" % len(loose))
        report.extend("  " + p for p in loose)
        report.append("could not be placed: %d" % len(problems))
        report.extend("  " + p for p in problems)
    return report


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--db", default=os.path.join(HERE, "ifma.db"))
    ap.add_argument("--apply", action="store_true", help="write (after a snapshot)")
    args = ap.parse_args(argv)
    target = os.path.abspath(args.db)
    if not os.path.exists(target):
        sys.exit("No database at %s" % target)

    with contextlib.redirect_stdout(io.StringIO()):
        import database
        import app as ifma
    import codex
    import verify_codex

    if not args.apply:
        tmp = tempfile.mkdtemp(prefix="ifma-recorded-")
        copy = os.path.join(tmp, "copy.db")
        try:
            shutil.copy2(target, copy)
            assert os.path.abspath(copy) != target
            report = run(copy, ifma, database, codex, verify_codex)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        print("DRY RUN, on a copy of %s. Nothing was written to it.\n" % target)
        print("\n".join(report))
        print("\nRun again with --apply to write it.")
        return 0

    ifma.DATABASE_PATH = target
    database.DATABASE_PATH = target
    snap = ifma.snapshot_database(label="before-import-recorded")
    if not snap or not os.path.exists(snap):
        sys.exit("The snapshot was not written; nothing imported.")
    report = run(target, ifma, database, codex, verify_codex)
    print("Written to %s.\nSnapshot first: %s\n" % (target, snap))
    print("\n".join(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
