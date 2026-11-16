"""The codex's own fastest-lap points against the laps in the database.

Needs the codex: set IFMA_CODEX to its path (docs_data/source/IFMA_Master_Data_Codex.md).
Reads it with the project's own codex.py and verify_codex.py; changes nothing.

For every Formula X season it prints how many fastest-lap points the codex
records, how many the database's laps add, how many drivers get a different
number, and what the final tables look like with the codex's points in place
of the database's laps.
"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SRC = os.environ.get("IFMA_SRC", "/home/claude/ifma/src")
sys.path.insert(0, SRC)
from vlib import fresh, q            # noqa: E402
import codex                         # noqa: E402
import verify_codex                  # noqa: E402

ifma, c, db = fresh()
conn = db()
FX = 7
lines = codex.load_lines()
real = verify_codex.fx_fastest_lap_points(lines)
key = lambda x: (-x["points"], -x["wins"], -x["podiums"], x["name"])

tot_real = tot_db = drivers_diff = drivers_all = places = champs = 0
wcc_ok = wcc_ok_now = pairs = 0
print("season  rounds  codex FL pts  database laps  drivers with another number  final places that differ  champion")
with ifma.app.test_request_context("/"):
    for s in q(conn, "select s.id, s.season_number n from season s join era e on e.id=s.era_id where e.championship_id=? and s.is_completed=1 order by n", FX):
        n = s["n"]
        d, t, _u, rounds = ifma.compute_standings(s["id"])
        fl_on, _pen = ifma.season_scoring(s["id"])
        laps = {r["did"]: r["k"] for r in q(conn, """select rr.driver_id did, count(*) k from race_result rr join race r on r.id=rr.race_id
            where r.season_id=? and rr.fastest_lap=1 and rr.status='classified' group by 1""", s["id"])}
        codex_pts = real.get(n, {})
        rows = []
        for x in d:
            have = laps.get(x["id"], 0) if fl_on else 0
            want = codex_pts.get(codex.fold(x["name"]), 0)
            rows.append({**x, "race": x["points"] - have, "have": have, "want": want, "points": x["points"] - have + want})
        new = sorted(rows, key=key)
        diff = sum(1 for x in rows if x["have"] != x["want"])
        moved = sum(1 for a, b in zip(d, new) if a["id"] != b["id"])
        same_champ = d[0]["id"] == new[0]["id"]
        tot_real += sum(codex_pts.values()); tot_db += sum(x["have"] for x in rows)
        drivers_diff += diff; drivers_all += len(rows); places += moved; champs += 0 if same_champ else 1
        print("S%-2d     %2d      %3d           %3d            %2d of %2d                     %2d                        %s%s" % (
            n, rounds, sum(codex_pts.values()), sum(x["have"] for x in rows), diff, len(rows), moved,
            new[0]["name"], "" if same_champ else "   <- not " + d[0]["name"]))
        # constructors: recorded place against points with the codex's fastest-lap points
        team_of = {}
        for r in q(conn, """select rr.driver_id did, rr.team_entry_id te, count(*) k from race_result rr join race r on r.id=rr.race_id
                where r.season_id=? group by 1, 2 order by 3""", s["id"]):
            team_of[r["did"]] = r["te"]
        pts_new = {}
        for x in rows:
            pts_new[team_of.get(x["id"])] = pts_new.get(team_of.get(x["id"]), 0) + x["points"]
        rec = {r["id"]: r["w"] for r in q(conn, "select id, wcc_position w from team_entry where season_id=? and wcc_position is not null", s["id"])}
        by_rec = sorted(rec, key=lambda te: rec[te])
        pairs += max(0, len(by_rec) - 1)
        wcc_ok += sum(1 for a, b in zip(by_rec, by_rec[1:]) if pts_new.get(a, 0) > pts_new.get(b, 0))
        wcc_ok_now += sum(1 for a, b in zip(by_rec, by_rec[1:]) if next(x["points"] for x in t if x["id"] == a) > next(x["points"] for x in t if x["id"] == b))
        for a, b in zip(by_rec, by_rec[1:]):
            if pts_new.get(a, 0) <= pts_new.get(b, 0):
                name = lambda te: q(conn, "select team_name from team_entry where id=?", te)[0]["team_name"]
                print("        constructors, with the codex's points: %d. %s %g, %d. %s %g" % (rec[a], name(a), pts_new.get(a, 0), rec[b], name(b), pts_new.get(b, 0)))
print()
print("fastest-lap points on record in the codex: %d | added by the database's laps: %d" % (tot_real, tot_db))
print("driver seasons with a different number: %d of %d" % (drivers_diff, drivers_all))
print("final places that differ from today's tables: %d | champions that differ: %d" % (places, champs))
print("neighbouring recorded constructors' places in the right order by points, of %d pairs: today %d, with the codex's points %d" % (pairs, wcc_ok_now, wcc_ok))
