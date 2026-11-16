"""Second pass of the story check: team milestones, streaks, retirements and
the one story that says a result was taken away afterwards.

Same idea as story_check.py. The newsroom lines were written as the series ran;
the results were imported later. A milestone such as "the 100th podium for
Ferrari in round 6 of season 11" names an exact race, so it tests every result
of that team before it.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vlib import fresh, q   # noqa: E402

ifma, c, db = fresh()
conn = db()
FX, FS = 7, 8
FERRARI, LOTUS, MCLAREN, EVEREST, CYCLONE = 74, 78, 79, 80, 81
checks = []


def say(story, claim, found, ok):
    checks.append(ok)
    print("%s  #%s  story: %s\n        data:  %s" % ("agrees " if ok else "DIFFERS", story, claim, found))


def sid(cid, n):
    return q(conn, "select s.id from season s join era e on e.id=s.era_id where e.championship_id=? and s.season_number=?", cid, n)[0]["id"]


def did(name):
    return q(conn, "select id from driver where full_name=?", name)[0]["id"]


def rows_for(where, arg, cid=FX):
    return q(conn, """select s.season_number sn, r.round_number rn, rr.finish_position p, rr.fastest_lap fl, rr.status st,
           d.full_name who, te.team_name team, te.franchise_id fid
        from race_result rr join race r on r.id=rr.race_id join season s on s.id=r.season_id join era e on e.id=s.era_id
        join driver d on d.id=rr.driver_id join team_entry te on te.id=rr.team_entry_id
        where e.championship_id=? and %s order by s.season_number, r.round_number, rr.finish_position""" % where, cid, arg)


KIND = {"win": lambda x: x["st"] == "classified" and x["p"] == 1,
        "podium": lambda x: x["st"] == "classified" and x["p"] and x["p"] <= 3,
        "super": lambda x: x["st"] == "classified" and x["p"] == 1 and x["fl"]}


def nth(rows, kind, n):
    """The race in which the n-th win, podium or super win falls."""
    k = 0
    for x in rows:
        if KIND[kind](x):
            k += 1
            if k == n:
                return "S%d R%d (%s)" % (x["sn"], x["rn"], x["who"])
    return "never: only %d" % k


def upto(rows, kind, sn, rn):
    return sum(1 for x in rows if KIND[kind](x) and (x["sn"] < sn or (x["sn"] == sn and x["rn"] <= rn)))


with ifma.app.test_request_context("/"):
    fer, lot, mcl, eve, cyc = (rows_for("te.franchise_id=?", f) for f in (FERRARI, LOTUS, MCLAREN, EVEREST, CYCLONE))

    say(685, "Ferrari's 100th podium: season 11, round 6, by Mateo Riccu", nth(fer, "podium", 100), nth(fer, "podium", 100).startswith("S11 R6 (Mateo Riccu"))
    say(708, "Ferrari's 50th win: season 12, round 6, by Mateo Riccu", nth(fer, "win", 50), nth(fer, "win", 50).startswith("S12 R6 (Mateo Riccu"))
    say(718, "McLaren's 100th podium: season 12, round 24", nth(mcl, "podium", 100), nth(mcl, "podium", 100).startswith("S12 R24"))
    say(748, "Everest's 100th podium: season 14, round 12, a one-two", nth(eve, "podium", 100), nth(eve, "podium", 100).startswith("S14 R12"))
    say(745, "Ferrari's 11th super win: season 14, round 6, by Kimi Antonelli", nth(fer, "super", 11) + "; Ferrari super wins in all: %d" % upto(fer, "super", 99, 99), nth(fer, "super", 11).startswith("S14 R6"))
    say(745, "CycloneFox held the record with 11 super wins before season 14", "%d by the end of season 13" % upto(cyc, "super", 13, 99), upto(cyc, "super", 13, 99) == 11)
    say(777, "McLaren's 11th super win: season 15, round 15, by John Macak", nth(mcl, "super", 11) + "; McLaren super wins in all: %d" % upto(mcl, "super", 99, 99), nth(mcl, "super", 11).startswith("S15 R15"))
    a, b = upto(mcl, "podium", 15, 21), upto(mcl, "podium", 15, 22)
    say(779, "McLaren's 150th and 151st podium: season 15, round 22", "%d before the round, %d after it" % (a, b), (a, b) == (149, 151))
    riccu = rows_for("d.full_name=?", "Mateo Riccu")
    say(817, "Mateo Riccu's 100th podium: season 16, round 22", nth(riccu, "podium", 100), nth(riccu, "podium", 100).startswith("S16 R22"))
    say(884, "Lotus's 100th podium: season 18, round 11, by Jodie Higgins", nth(lot, "podium", 100), nth(lot, "podium", 100).startswith("S18 R11 (Jodie Higgins"))
    phx = q(conn, """select r.round_number rn from race r join circuit ci on ci.id=r.circuit_id where r.season_id=? and ci.name like 'Phoenixville%'""", sid(FX, 19))
    phx_rn = phx[0]["rn"] if phx else None
    second = [x["who"] for x in fer if x["sn"] == 19 and x["rn"] == phx_rn and x["p"] == 2]
    say(929, "Ferrari's 200th podium: John Macak's second place at Phoenixville, season 19", "%s; Phoenixville is round %s, Ferrari second there: %s" % (nth(fer, "podium", 200), phx_rn, second),
        nth(fer, "podium", 200).startswith("S19 R%s (John Macak" % phx_rn))
    say(932, "Lotus reaches 50 wins during season 19, after round 8", nth(lot, "win", 50), nth(lot, "win", 50).startswith("S19") and int(nth(lot, "win", 50).split("R")[1].split(" ")[0]) >= 8)
    hig = rows_for("d.full_name=?", "Jodie Higgins")
    say(934, "Jodie Higgins's 50th win: late in season 19 (the fifth win after round 8 is round 21)", nth(hig, "win", 50), nth(hig, "win", 50).startswith("S19 R21"))
    brown = [x for x in rows_for("d.full_name=?", "Chris Brownlee") if x["sn"] == 19 and KIND["win"](x)]
    say(935, "McLaren's 200th podium: Chris Brownlee's win in season 19", nth(mcl, "podium", 200) + "; Brownlee's S19 wins: %s" % ["R%d" % x["rn"] for x in brown],
        any(nth(mcl, "podium", 200).startswith("S19 R%d (Chris Brownlee" % x["rn"]) for x in brown))

    # the one story that says results were taken away afterwards
    kan = rows_for("d.full_name=?", "Richard Kantorak")
    say(646, "season 9: a review takes Richard Kantorak's only win away", "wins on record: %d %s" % (upto(kan, "win", 99, 99), [("S%d R%d" % (x["sn"], x["rn"])) for x in kan if KIND["win"](x)]), upto(kan, "win", 99, 99) == 0)
    alpha = rows_for("te.team_name=?", "AlphaTauri")
    say(646, "the same review takes two podiums away from AlphaTauri", "podiums on record: %d; disqualified rows for the team: %d" % (upto(alpha, "podium", 99, 99), sum(1 for x in alpha if x["st"] == "DSQ")), sum(1 for x in alpha if x["st"] == "DSQ") >= 2)

    # titles
    def titles(name, upto_season):
        n = 0
        for s in q(conn, "select s.id from season s join era e on e.id=s.era_id where e.championship_id=7 and s.is_completed=1 and s.season_number<=?", upto_season):
            d, _t, _u, _n = ifma.compute_standings(s["id"])
            n += 1 if d and d[0]["name"] == name else 0
        return n
    say(716, "after season 12 Mateo Riccu has 4 titles, equal with Jodie Higgins", "Riccu %d, Higgins %d" % (titles("Mateo Riccu", 12), titles("Jodie Higgins", 12)), titles("Mateo Riccu", 12) == 4 == titles("Jodie Higgins", 12))
    say(936, "season 19 is Jodie Higgins's 5th title", "%d" % titles("Jodie Higgins", 19), titles("Jodie Higgins", 19) == 5)

    def crowns(fid, upto_season):
        """Seasons in which the franchise took both titles."""
        n = wcc = 0
        for s in q(conn, "select s.id from season s join era e on e.id=s.era_id where e.championship_id=7 and s.is_completed=1 and s.season_number<=? order by s.season_number", upto_season):
            d, t, _u, _n = ifma.compute_standings(s["id"])
            _r, order = ifma.constructor_ranks(s["id"], t)
            if not d or not order:
                continue
            top = q(conn, "select franchise_id f from team_entry where id=?", order[0])[0]["f"]
            wcc += 1 if top == fid else 0
            home = q(conn, """select te.franchise_id f, count(*) n from race_result rr join race r on r.id=rr.race_id join team_entry te on te.id=rr.team_entry_id
                where r.season_id=? and rr.driver_id=? group by 1 order by 2 desc""", s["id"], d[0]["id"])[0]["f"]
            n += 1 if top == fid and home == fid else 0
        return n, wcc
    say(677, "season 10 is Ferrari's 2nd crown championship (both titles)", "%d crowns, %d constructors' titles" % crowns(FERRARI, 10), crowns(FERRARI, 10)[0] == 2)
    say(889, "season 18 is Ferrari's 4th crown and 5th constructors' title", "%d crowns, %d constructors' titles" % crowns(FERRARI, 18), crowns(FERRARI, 18) == (4, 5))
    say(937, "season 19 is Lotus's 2nd crown championship", "%d crowns, %d constructors' titles" % crowns(LOTUS, 19), crowns(LOTUS, 19)[0] == 2)

    # retirements
    def car(name, cid=FX):
        r = rows_for("d.full_name=?", name, cid)
        return upto(r, "win", 99, 99), upto(r, "podium", 99, 99), len({x["sn"] for x in r})
    w, p, s = car("Joe Leech")
    say(917, "Joe Leech retires after 14 seasons with 6 wins and 25 podiums", "%d wins, %d podiums, %d seasons" % (w, p, s), (w, p, s) == (6, 25, 14))
    w, p, s = car("Ramon Pooken")
    say(820, "Ramon Pooken retires after 12 full seasons with 2 wins", "%d wins, %d seasons with a start" % (w, s), w == 2)

    # streaks
    def streaks(kind, upto_season, cid=FX, least=4):
        best = {}
        by = {}
        for x in rows_for("1=?", 1, cid):
            if x["sn"] > upto_season:
                continue
            by.setdefault((x["sn"], x["rn"]), []).append(x)
        run = {}
        for key in sorted(by):
            winners = {x["who"] for x in by[key] if KIND[kind](x)}
            for who in list(run):
                if who not in winners:
                    run.pop(who)
            for who in winners:
                run[who] = run.get(who, 0) + 1
                best[who] = max(best.get(who, 0), run[who])
        return sorted(((v, k) for k, v in best.items() if v >= least), reverse=True)
    four = streaks("win", 8)
    say(633, "season 8: Darius Kucej is the 3rd driver to win 4 or more in a row", "drivers with such a run by then: %s" % four, len(four) == 3 and any(k == "Darius Kucej" for _v, k in four))
    say(944, "Formula S season 2: Andrea Ivanicova wins 3 in a row", "%s" % [x for x in streaks("win", 2, FS, 3)], any(k == "Andrea Ivanicova" for _v, k in streaks("win", 2, FS, 3)))

    # placings
    d, _t, _u, _n = ifma.compute_standings(sid(FX, 2))
    pos = next((i + 1 for i, x in enumerate(d) if x["name"] == "Damian Walker"), None)
    say(541, "season 2: Damian Walker finishes 18th of 20 drivers", "%s of %d" % (pos, len(d)), (pos, len(d)) == (18, 20))
    d, t, _u, _n = ifma.compute_standings(sid(FX, 1))
    ranks, order = ifma.constructor_ranks(sid(FX, 1), t)
    at = q(conn, "select id from team_entry where season_id=? and team_name='AlphaTauri'", sid(FX, 1))
    say(533, "season 1: AlphaTauri finishes 6th", "%s" % (ranks.get(at[0]["id"]) if at else None), bool(at) and ranks.get(at[0]["id"]) == 6)

    # licences
    slp = q(conn, "select full_name, total_slp from driver order by total_slp desc limit 4")
    say(938, "John Macak retires as the 2nd highest licence scorer of all time", "%s" % [(x["full_name"], int(x["total_slp"])) for x in slp], slp[1]["full_name"] == "John Macak")

    # ---------------- the calendar and the events themselves ---------------
    print("\nTHE CALENDAR: does the round the story names run at the circuit it names?")
    cal = [(685, FX, 11, 6, "Martinhall"), (708, FX, 12, 6, "Martinhall"), (718, FX, 12, 24, "Lotus Ring"), (745, FX, 14, 6, "White Dunes"),
           (748, FX, 14, 12, "Mirai"), (775, FX, 15, 11, "Canyon Giant"), (777, FX, 15, 15, "Neo-Airen"), (779, FX, 15, 22, "Alcanzar Las Nubes"),
           (817, FX, 16, 22, "Stellar"), (884, FX, 18, 11, "Velocity Valley"), (887, FX, 18, 14, "Phoenixville"), (887, FX, 18, 21, "Guanajuato"),
           (925, FX, 19, 8, "Canyon Giant"), (968, FS, 5, 7, "Mirai")]
    norm = lambda x: (x or "").lower().replace("-", "").replace(" ", "")
    good = 0
    for story, cid, sn, rn, frag in cal:
        r = q(conn, """select ci.name from race r join season s on s.id=r.season_id join era e on e.id=s.era_id left join circuit ci on ci.id=r.circuit_id
            where e.championship_id=? and s.season_number=? and r.round_number=?""", cid, sn, rn)
        hit = bool(r) and norm(frag) in norm(r[0]["name"])
        good += hit
        if not hit:
            print("   DIFFERS #%d S%d R%d: story %s, here %s" % (story, sn, rn, frag, r[0]["name"] if r else None))
    print("   %d of %d agree" % (good, len(cal)))

    print("\nTHE EVENTS: did the race the story describes end the way it says?")
    def place(sn, rn, who, cid=FX):
        r = q(conn, """select rr.finish_position p, te.franchise_id f from race_result rr join race r on r.id=rr.race_id join season s on s.id=r.season_id
            join era e on e.id=s.era_id join driver d on d.id=rr.driver_id join team_entry te on te.id=rr.team_entry_id
            where e.championship_id=? and s.season_number=? and r.round_number=? and d.full_name=? and rr.status='classified'""", cid, sn, rn, who)
        return (r[0]["p"], r[0]["f"]) if r else (None, None)
    ev = [(685, "Riccu on the podium for Ferrari, S11 R6", place(11, 6, "Mateo Riccu")[0] in (1, 2, 3) and place(11, 6, "Mateo Riccu")[1] == FERRARI),
          (708, "Riccu wins for Ferrari, S12 R6", place(12, 6, "Mateo Riccu") == (1, FERRARI)),
          (745, "Antonelli wins for Ferrari, S14 R6", place(14, 6, "Kimi Antonelli") == (1, FERRARI)),
          (748, "Stevens and Merimen first and second for Everest, S14 R12", place(14, 12, "Matthew Stevens") == (1, EVEREST) and place(14, 12, "Andrew Merimen") == (2, EVEREST)),
          (775, "Macak wins for McLaren, S15 R11", place(15, 11, "John Macak") == (1, MCLAREN)),
          (777, "Macak wins for McLaren, S15 R15", place(15, 15, "John Macak") == (1, MCLAREN)),
          (779, "two McLaren cars on the podium, S15 R22", upto(mcl, "podium", 15, 22) - upto(mcl, "podium", 15, 21) == 2),
          (817, "Riccu on the podium, S16 R22", place(16, 22, "Mateo Riccu")[0] in (1, 2, 3)),
          (884, "Higgins on the podium for Lotus, S18 R11", place(18, 11, "Jodie Higgins")[0] in (1, 2, 3) and place(18, 11, "Jodie Higgins")[1] == LOTUS),
          (887, "Rosberg third in S18 R14 and first in S18 R21", place(18, 14, "Mark Rosberg")[0] == 3 and place(18, 21, "Mark Rosberg")[0] == 1),
          (925, "Higgins wins, S19 R8", place(19, 8, "Jodie Higgins")[0] == 1),
          (935, "Brownlee wins for McLaren in S19", bool(brown))]
    for story, what, ok in ev:
        if not ok:
            print("   DIFFERS #%d %s" % (story, what))
    print("   %d of %d happened as told" % (sum(1 for e in ev if e[2]), len(ev)))

    # ---------------- where a story can be read ---------------------------
    print("\nWHERE THE STORIES ARE SHOWN")
    import html as H
    def shown(url, stories):
        page = H.unescape(c.get(url, follow_redirects=True).get_data(as_text=True))
        return "%d of %d" % (sum(1 for s in stories if s["d"][:60] in page), len(stories))
    allst = q(conn, "select id, description d, season_id from news_log")
    names = [r["full_name"] for r in q(conn, "select full_name from driver")]
    teams = [r["team_name"] for r in q(conn, "select distinct team_name from team_entry")]
    print("   %d stories; %d name a driver, %d name a team, %d have no season" % (
        len(allst), sum(1 for s in allst if any(n in s["d"] for n in names)), sum(1 for s in allst if any(t in s["d"] for t in teams)),
        sum(1 for s in allst if not s["season_id"])))
    print("   on /news:", shown("/news", allst), "| on the dashboard:", shown("/", allst))
    print("   season 19's stories on the season 19 page:", shown("/formula-x/season19", [s for s in allst if s["season_id"] == sid(FX, 19)]))
    print("   stories naming Jodie Higgins on her page:", shown("/drivers/%d" % did("Jodie Higgins"), [s for s in allst if "Jodie Higgins" in s["d"]]))
    print("   stories naming Lotus on the Lotus page:", shown("/franchises/%d" % LOTUS, [s for s in allst if "Lotus" in s["d"]]))

print()
print("%d claims checked: %d agree, %d differ" % (len(checks), sum(checks), len(checks) - sum(checks)))
