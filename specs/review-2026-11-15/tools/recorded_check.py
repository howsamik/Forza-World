"""Recorded totals against reconstructed ones.

docs_data/seasons.json and docs_data/drivers.json were read out of Sam's two
Formula XS history documents. They carry totals he wrote down: wins, podiums
and points for every team in every season, and podiums, fastest laps, super
wins and retirements for 48 drivers. The database rebuilds the same figures
from race results. This prints every place where the two disagree.

    python recorded_check.py            # summary
    python recorded_check.py --all      # every line
"""
import json
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vlib import fresh, q   # noqa: E402

SRC = os.environ.get("IFMA_SRC", "/home/claude/ifma/src")
ALL = "--all" in sys.argv
ifma, c, db = fresh()
conn = db()
FX = 7


def fold(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def num(x):
    try:
        return float(str(x).replace(",", "."))
    except (TypeError, ValueError):
        return None


seasons = json.load(open(os.path.join(SRC, "docs_data", "seasons.json"), encoding="utf-8"))
drivers = json.load(open(os.path.join(SRC, "docs_data", "drivers.json"), encoding="utf-8"))["roster"]

with ifma.app.test_request_context("/"):
    # ---------------- teams, season by season -----------------------------
    print("TEAMS, SEASON BY SEASON (%d recorded lines)" % len(seasons))
    stats = {"wins": [0, 0], "podiums": [0, 0], "points": [0, 0], "wcc": [0, 0]}
    unmatched, fl_by_season, lines = [], {}, []
    cache = {}
    for rec in seasons:
        n = rec["season"]
        srow = q(conn, "select s.id from season s join era e on e.id=s.era_id where e.championship_id=? and s.season_number=?", FX, n)
        if not srow:
            continue
        sid = srow[0]["id"]
        if sid not in cache:
            d, t, _u, total = ifma.compute_standings(sid)
            ranks, _order = ifma.constructor_ranks(sid, t)
            ents = q(conn, "select id, team_name, entry_name, wcc_position from team_entry where season_id=?", sid)
            res = q(conn, """select rr.team_entry_id te, rr.finish_position p, rr.status st, rr.fastest_lap fl from race_result rr
                join race r on r.id=rr.race_id where r.season_id=?""", sid)
            fl_on, _pen = ifma.season_scoring(sid)
            cache[sid] = (t, ranks, ents, res, total, fl_on)
        t, ranks, ents, res, total, fl_on = cache[sid]
        want = fold(rec["team_name"])
        hit = [e for e in ents if fold(e["team_name"]) == want or fold(e["entry_name"]) == want] or \
              [e for e in ents if fold(e["team_name"]).startswith(want) or want.startswith(fold(e["team_name"]))]
        if len(hit) != 1:
            unmatched.append("S%d %s" % (n, rec["team_name"]))
            continue
        te = hit[0]["id"]
        mine = [x for x in res if x["te"] == te and x["st"] == "classified"]
        got = {"wins": sum(1 for x in mine if x["p"] == 1), "podiums": sum(1 for x in mine if x["p"] and x["p"] <= 3),
               "points": next((x["points"] for x in t if x["id"] == te), 0), "wcc": ranks.get(te)}
        fl_pts = sum(1 for x in mine if x["fl"]) if fl_on else 0
        m = re.match(r"(\d+)", rec.get("wcc") or "")
        want_v = {"wins": num(rec["wins"]), "podiums": num(rec["podiums"]), "points": num(rec["points"]), "wcc": float(m.group(1)) if m else None}
        diffs = []
        for k in ("wins", "podiums", "points", "wcc"):
            if want_v[k] is None:
                continue
            stats[k][1] += 1
            if abs(want_v[k] - (got[k] or 0)) < 0.01:
                stats[k][0] += 1
            else:
                diffs.append("%s %g recorded, %g here" % (k, want_v[k], got[k] or 0))
        if want_v["points"] is not None:
            fl_by_season.setdefault(n, [0, 0, 0, total])
            base = got["points"] - fl_pts
            fl_by_season[n][0] += want_v["points"] - base      # what the record implies was earned on top of race points
            fl_by_season[n][1] += fl_pts                         # what the database adds for fastest laps
            fl_by_season[n][2] += 1
        if diffs:
            lines.append("  S%-2d %-34s %s" % (n, rec["team_name"], "; ".join(diffs)))
    for k, (ok, of) in stats.items():
        print("  %-8s %3d of %3d recorded values match" % (k, ok, of))
    print("  lines with no single matching entry:", len(unmatched), unmatched[:12])
    for ln in (lines if ALL else lines[:14]):
        print(ln)
    if not ALL and len(lines) > 14:
        print("  ... %d more with --all" % (len(lines) - 14))
    print("\n  Points on top of race points, per season: what the record implies / what the database adds for fastest laps / rounds")
    for n in sorted(fl_by_season):
        a, b, k, total = fl_by_season[n]
        print("    S%-2d recorded teams %2d   implied %+6.1f   database %3d   rounds %s" % (n, k, a, b, total))

    # ---------------- drivers ---------------------------------------------
    # parse_drivers.py named three columns wrongly. Checked against the retirement stories
    # (Macak: 12 super wins, 44 wins, 99 podiums, 32 fastest laps): the key "slp_total" holds
    # fastest laps, "slp_fs" holds the licence total, "fastest_laps" holds a third figure.
    # One row (Samuel Dan) lost a separator, so its values sit one column to the left.
    def fix(rec):
        m = re.match(r"(\d+)\s*-\s*(1st x\d+)$", rec["superwins"])
        if not m:
            return rec
        return {**rec, "superwins": m.group(1), "best_race": m.group(2), "podiums": rec["best_race"], "fastest_laps": rec["podiums"],
                "slp_fs": rec["fastest_laps"], "slp_total": rec["slp_fs"], "dnf": rec["slp_total"], "raced": rec["dnf"]}

    print("\nDRIVERS (%d recorded)" % len(drivers))
    names = {"wins": "wins", "podiums": "podiums", "super": "super wins", "fl": "fastest laps", "dnf": "retirements", "slp": "licence points"}
    dstats = {k: [0, 0] for k in names}
    dlines = []
    for rec in map(fix, drivers):
        row = q(conn, "select id, total_slp from driver where full_name=?", rec["name"])
        if not row:
            dlines.append("  %-22s not in the database under that name" % rec["name"])
            continue
        res = q(conn, """select rr.finish_position p, rr.status st, rr.fastest_lap fl from race_result rr join race r on r.id=rr.race_id
            join season s on s.id=r.season_id join era e on e.id=s.era_id where rr.driver_id=? and e.championship_id=?""", row[0]["id"], FX)
        cl = [x for x in res if x["st"] == "classified"]
        got = {"wins": sum(1 for x in cl if x["p"] == 1), "podiums": sum(1 for x in cl if x["p"] and x["p"] <= 3),
               "fl": sum(1 for x in res if x["fl"]), "super": sum(1 for x in cl if x["p"] == 1 and x["fl"]),
               "dnf": sum(1 for x in res if x["st"] == "DNF"), "slp": int(row[0]["total_slp"] or 0)}
        m = re.match(r"1st x(\d+)", rec["best_race"] or "")
        want = {"wins": float(m.group(1)) if m else (0.0 if rec["best_race"] else None), "podiums": num(rec["podiums"]),
                "super": num(rec["superwins"]), "fl": num(rec["slp_total"]), "dnf": num(rec["dnf"]), "slp": num(rec["slp_fs"])}
        diffs = []
        for k in names:
            if want[k] is None:
                continue
            dstats[k][1] += 1
            if want[k] == got[k]:
                dstats[k][0] += 1
            elif k != "slp":
                diffs.append("%s %g recorded, %d here" % (names[k], want[k], got[k]))
        if diffs:
            dlines.append("  %-20s %s" % (rec["name"], "; ".join(diffs)))
    for k, (ok, of) in dstats.items():
        print("  %-15s %3d of %3d recorded values match" % (names[k], ok, of))
    for ln in (dlines if ALL else dlines[:16]):
        print(ln)
    if not ALL and len(dlines) > 16:
        print("  ... %d more with --all" % (len(dlines) - 16))

# ---------------- recorded final place against the points beside it --------
with ifma.app.test_request_context("/"):
    print("\nCONSTRUCTORS: a recorded place with no more points than the place below it")
    seen = same = 0
    for s in q(conn, "select s.id, s.season_number sn from season s join era e on e.id=s.era_id where s.is_completed=1 and e.championship_id=? order by sn", FX):
        d, t, _u, _n = ifma.compute_standings(s["id"])
        fl_on, _pen = ifma.season_scoring(s["id"])
        laps = {r["te"]: r["n"] for r in q(conn, """select rr.team_entry_id te, count(*) n from race_result rr join race r on r.id=rr.race_id
            where r.season_id=? and rr.fastest_lap=1 and rr.status='classified' group by 1""", s["id"])} if fl_on else {}
        rec = {r["id"]: r["w"] for r in q(conn, "select id, wcc_position w from team_entry where season_id=? and wcc_position is not null", s["id"])}
        order = {row["id"]: i + 1 for i, row in enumerate(t)}
        seen += len(rec)
        same += sum(1 for k, v in rec.items() if order.get(k) == v)
        rows = sorted((x for x in t if x["id"] in rec), key=lambda x: rec[x["id"]])
        for a, b in zip(rows, rows[1:]):
            if a["points"] <= b["points"]:
                la, lb = laps.get(a["id"], 0), laps.get(b["id"], 0)
                print("  S%-2d %2d. %-28s %5g = race %5g + %d laps | %2d. %-28s %5g = race %5g + %d laps%s" % (
                    s["sn"], rec[a["id"]], a["name"], a["points"], a["points"] - la, la, rec[b["id"]], b["name"], b["points"], b["points"] - lb, lb,
                    "   <- race points alone give the recorded order" if a["points"] - la > b["points"] - lb else ""))
    print("  recorded places that the points order reproduces: %d of %d" % (same, seen))
