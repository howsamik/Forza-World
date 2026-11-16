"""Check what the newsroom's own stories claim against what the database computes.

The stories were written by Sam as the series ran; the results were imported
later. Where the two disagree, one of them is wrong, and the story usually
says which number to look at.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vlib import fresh, q   # noqa: E402

ifma, c, db = fresh()
conn = db()
FX, FS = 7, 8


def sid(cid, n):
    return q(conn, "select s.id from season s join era e on e.id=s.era_id where e.championship_id=? and s.season_number=?", cid, n)[0]["id"]


def did(name):
    r = q(conn, "select id from driver where full_name=?", name)
    return r[0]["id"] if r else None


def career(name, cid=FX, upto_season=99, upto_round=999):
    """Classified wins, podiums, fastest laps, super wins and seasons in one series,
    up to and including a season (and a round of it)."""
    rows = q(conn, """select rr.finish_position p, rr.status st, rr.fastest_lap fl, s.season_number sn, r.round_number rn
        from race_result rr join race r on r.id=rr.race_id join season s on s.id=r.season_id join era e on e.id=s.era_id
        where rr.driver_id=? and e.championship_id=? and (s.season_number < ? or (s.season_number = ? and r.round_number <= ?))""",
             did(name), cid, upto_season, upto_season, upto_round)
    cl = [x for x in rows if x["st"] == "classified"]
    return {"wins": sum(1 for x in cl if x["p"] == 1), "podiums": sum(1 for x in cl if x["p"] and x["p"] <= 3),
            "fl": sum(1 for x in rows if x["fl"]), "super": sum(1 for x in cl if x["p"] == 1 and x["fl"]),
            "seasons": len({x["sn"] for x in rows}), "starts": len(rows)}


def wdc_finishes(name, cid=FX, upto_season=99):
    out = []
    for s in q(conn, "select s.id, s.season_number n from season s join era e on e.id=s.era_id where e.championship_id=? and s.is_completed=1 and s.season_number<=? order by n", cid, upto_season):
        d, _t, _u, _tt = ifma.compute_standings(s["id"])
        for i, row in enumerate(d):
            if row["name"] == name:
                out.append((s["n"], i + 1))
    return out


def after(cid, n, rounds):
    d, t, used, total = ifma.compute_standings(sid(cid, n), upto=rounds)
    return d, t


checks = []


def say(story, claim, found, ok):
    checks.append(ok)
    print("%s  #%s  story: %s\n        data:  %s" % ("agrees " if ok else "DIFFERS", story, claim, found))


with ifma.app.test_request_context("/"):
    # --- retirement and record stories: career figures in Formula X
    for story, name, season, claim in [
        (690, "Samuel Frinz", 11, {"wins": 14, "podiums": 40}),
        (821, "Mateo Riccu", 16, {"wins": 45, "podiums": 100, "super": 11}),
        (847, "Darius Kucej", 17, {"wins": 27, "podiums": 91, "super": 3, "fl": 26}),
        (848, "Samuel Dan", 17, {"wins": 32, "podiums": 80, "super": 15, "fl": 72}),
        (853, "Anton Yakushev", 17, {"wins": 9, "podiums": 47, "fl": 8, "seasons": 17}),
        (893, "Mark Gemers", 18, {"wins": 22, "podiums": 69, "super": 4, "fl": 18}),
        (938, "John Macak", 19, {"wins": 44, "podiums": 99, "super": 12, "fl": 32}),
    ]:
        got = career(name, FX, season)
        for k, v in claim.items():
            say(story, "%s left Formula X after S%d with %d %s" % (name, season, v, k), "%d %s" % (got[k], k), got[k] == v)
    # --- titles and WDC podiums
    f = wdc_finishes("Samuel Frinz", FX, 11)
    say(690, "Samuel Frinz had 2 WDC podiums", "top-three season finishes: %s" % [x for x in f if x[1] <= 3], sum(1 for x in f if x[1] <= 3) == 2)
    f = wdc_finishes("Anton Yakushev", FX, 17)
    say(853, "Anton Yakushev had 1 WDC podium", "top-three season finishes: %s" % [x for x in f if x[1] <= 3], sum(1 for x in f if x[1] <= 3) == 1)
    f = wdc_finishes("Mateo Riccu", FX, 16)
    say(821, "Mateo Riccu retired with 4 WDC", "titles in seasons %s" % [x[0] for x in f if x[1] == 1], sum(1 for x in f if x[1] == 1) == 4)
    # --- records at a moment
    g = career("Jodie Higgins", FX, 19, 8)
    r = career("Mateo Riccu", FX, 99)
    say(925, "after S19 R8 Jodie Higgins equals Mateo Riccu's record of 45 career wins", "Higgins %d wins after S19 R8; Riccu %d in Formula X" % (g["wins"], r["wins"]), g["wins"] == 45 and r["wins"] == 45)
    d, t = after(FX, 19, 14)
    hp = [x["points"] for x in d if x["name"] == "Jodie Higgins"][0]
    l16 = [x["points"] for x in ifma.compute_standings(sid(FX, 16))[0] if x["name"] == "Lacy Sixth"][0]
    say(930, "after S19 R14 Higgins has more points than Lacy Sixth's whole title season", "Higgins %d after R14; Sixth %d in S16" % (hp, l16), hp > l16)
    # McLaren's 50th win at S15 R11
    mcl = q(conn, """select count(*) n from race_result rr join race r on r.id=rr.race_id join season s on s.id=r.season_id join era e on e.id=s.era_id
        join team_entry te on te.id=rr.team_entry_id join franchise f on f.id=te.franchise_id
        where f.original_name like 'McLaren%' and e.championship_id=7 and rr.finish_position=1 and rr.status='classified'
          and (s.season_number<15 or (s.season_number=15 and r.round_number<=11))""")[0]["n"]
    say(775, "S15 R11 was McLaren's 50th win", "%d wins for the McLaren lineage up to S15 R11" % mcl, mcl == 50)
    jm = career("John Macak", FX, 15, 11)
    say(775, "S15 R11 was John Macak's 10th Super Win", "%d wins with the fastest lap up to S15 R11" % jm["super"], jm["super"] == 10)
    # Mercedes-Benz Autosport
    mb = q(conn, """select f.original_name, count(distinct te.season_id) seasons,
        sum(rr.finish_position=1 and rr.status='classified') wins, sum(rr.finish_position<=3 and rr.status='classified') pods
        from franchise f join team_entry te on te.franchise_id=f.id left join race_result rr on rr.team_entry_id=te.id
        where f.original_name like '%Mercedes%' group by f.id""")
    say(846, "Mercedes-Benz Autosport left with 2 wins, 9 podiums, 5 seasons", str(mb), bool(mb) and (mb[0]["wins"], mb[0]["pods"], mb[0]["seasons"]) == (2, 9, 5))
    # --- standings at a moment
    d, t = after(FX, 18, 6)
    say(879, "S18 after Q1: Jodie Higgins leads John Macak by 15", "after 6 rounds: %s" % [(x["name"], x["points"]) for x in d[:3]],
        d[0]["name"] == "Jodie Higgins" and d[1]["name"] == "John Macak" and d[0]["points"] - d[1]["points"] == 15)
    d, t = after(FS, 10, 10)
    say(985, "FS S10 after R10: Kalle Rovanperä leads, Bruno Senna 1 point behind", "after 10 rounds: %s" % [(x["name"], x["points"]) for x in d[:3]],
        d[0]["name"].startswith("Kalle") and d[1]["name"] == "Bruno Senna" and d[0]["points"] - d[1]["points"] == 1)
    d, t = after(FX, 10, 12)
    say(673, "FX S10 at half distance: Lotus and Ferrari 4 points apart for the constructors' lead", "after 12 rounds: %s" % [(x["name"], x["points"]) for x in t[:3]],
        abs(t[0]["points"] - t[1]["points"]) == 4 and {t[0]["name"][:5], t[1]["name"][:5]} >= {"Lotus"} )
    d, t = after(FX, 10, 16)
    say(674, "FX S10 after R16: Andrea Ivanicova leads the championship", "after 16 rounds: %s" % [(x["name"], x["points"]) for x in d[:3]], d[0]["name"] == "Andrea Ivanicova")
    d, t = after(FX, 10, 15)
    say(674, "FX S10 after R15: Lotus ahead of Ferrari", "after 15 rounds: %s" % [(x["name"], x["points"]) for x in t[:3]], [x["name"] for x in t].index(next(x["name"] for x in t if "Lotus" in x["name"])) < [x["name"] for x in t].index(next(x["name"] for x in t if "Ferrari" in x["name"])))
    d, t = after(FX, 16, 16)
    am = [(i + 1, x["name"], x["points"]) for i, x in enumerate(t) if "Aston" in x["name"]]
    say(814, "FX S16 after R16: Aston Martin RedBull Racing 6 points behind the constructors' leader", "leader %s %d; %s" % (t[0]["name"], t[0]["points"], am), bool(am) and t[0]["points"] - am[0][2] == 6)
    d, t, _u, _tt = ifma.compute_standings(sid(FX, 2))
    say(539, "FX S2: John Macak lost the title by 4 points", "%s %d, %s %d" % (d[0]["name"], d[0]["points"], d[1]["name"], d[1]["points"]), d[1]["name"] == "John Macak" and d[0]["points"] - d[1]["points"] == 4)
    ranks, order = ifma.constructor_ranks(sid(FX, 12))
    names = {r["id"]: r["team_name"] for r in q(conn, "select id, team_name from team_entry where season_id=?", sid(FX, 12))}
    say(719, "FX S12: Toyota finishes 5th in the constructors'", "order: %s" % [names[i] for i in order][:7], names[order[4]].startswith("Toyota"))
    d, t, _u, _tt = ifma.compute_standings(sid(FX, 13))
    say(732, "FX S13: Lotus drivers placed P1 and P2", "%s (%s), %s (%s)" % (d[0]["name"], d[0]["team"], d[1]["name"], d[1]["team"]), "Lotus" in d[0]["team"] and "Lotus" in d[1]["team"])

    # --- what the invented fastest laps do to the points
    print()
    invented = {r["row_id"] for r in q(conn, "select row_id from data_note where kind='arbitrary' and table_name='race_result' and column_name='fastest_lap'")}
    moved_total = 0
    for s in q(conn, """select s.id, s.season_number n, e.championship_id cid from season s join era e on e.id=s.era_id where s.is_completed=1 order by cid, n"""):
        fl_on, _pen = ifma.season_scoring(s["id"])
        d, t, _u, _tt = ifma.compute_standings(s["id"])
        if not fl_on or not d:
            continue
        rows = q(conn, """select rr.id, rr.driver_id, rr.team_entry_id from race_result rr join race r on r.id=rr.race_id
            where r.season_id=? and rr.fastest_lap=1 and rr.status='classified'""", s["id"])
        inv = [r for r in rows if r["id"] in invented]
        if not inv:
            continue
        minus = {}
        for r in inv:
            minus[r["driver_id"]] = minus.get(r["driver_id"], 0) + 1
        key = lambda x: (-x["points"], -x["wins"], -x["podiums"], x["name"])
        without = sorted(({**x, "points": x["points"] - minus.get(x["id"], 0)} for x in d), key=key)
        changed = [(i + 1, a["name"], b["name"]) for i, (a, b) in enumerate(zip(d, without)) if a["id"] != b["id"]]
        moved_total += len(inv)
        print("%s S%-2d fastest-lap point on: %2d of %2d laps invented, worth %2d points; margin with them %3d, without %3d%s" % (
            "FX" if s["cid"] == FX else "FS", s["n"], len(inv), len(rows), len(inv), d[0]["points"] - d[1]["points"],
            without[0]["points"] - without[1]["points"], ("; places that change: %s" % changed) if changed else ""))
    print("invented fastest laps that carry a championship point:", moved_total)
    # --- Jodie Higgins, win by win
    print()
    print("Jodie Higgins, Formula X wins by season in the database:", [(x["sn"], x["n"]) for x in q(conn, """select s.season_number sn, count(*) n from race_result rr join race r on r.id=rr.race_id
        join season s on s.id=r.season_id join era e on e.id=s.era_id where rr.driver_id=? and e.championship_id=7 and rr.finish_position=1 and rr.status='classified' group by 1 order by 1""", did("Jodie Higgins"))])
    print("her S19 wins by round:", [x["rn"] for x in q(conn, """select r.round_number rn from race_result rr join race r on r.id=rr.race_id where rr.driver_id=? and r.season_id=? and rr.finish_position=1 order by 1""", did("Jodie Higgins"), sid(FX, 19))])
print()
print("%d claims checked: %d agree, %d differ" % (len(checks), sum(checks), len(checks) - sum(checks)))
