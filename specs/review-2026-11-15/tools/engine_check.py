"""Things the scoring engine does that no page says. Every case runs on a throwaway copy.

  1. shared finishing positions, with the drivers who hold them
  2. a typing mistake in a season's points scheme
  3. licence points for a season that has not finished
  4. what "End season" writes besides the flag
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vlib import fresh, q            # noqa: E402
from formpost import forms           # noqa: E402

FX, FS = 7, 8


def sid(conn, cid, n):
    return q(conn, "select s.id from season s join era e on e.id=s.era_id where e.championship_id=? and s.season_number=?", cid, n)[0]["id"]


def edit_form(c, url):
    html = c.get(url).get_data(as_text=True)
    f = max((f for f in forms(html) if f["method"] == "post"), key=lambda f: len(f["fields"]))
    return dict(f["fields"])


# ---- 1 -------------------------------------------------------------------
ifma, c, db = fresh()
conn = db()
print("1. SHARED POSITIONS")
rows = q(conn, """select e.championship_id cid, s.season_number sn, r.round_number rn, rr.finish_position p,
       group_concat(d.full_name, ' + ') who, count(*) n
    from race_result rr join race r on r.id=rr.race_id join season s on s.id=r.season_id join era e on e.id=s.era_id
    join driver d on d.id=rr.driver_id where rr.status='classified' and rr.finish_position is not null
    group by rr.race_id, rr.finish_position having count(*)>1 order by cid, sn, rn""")
for x in rows:
    print("   %s S%-2d R%-2d P%-2d %s" % ("FX" if x["cid"] == FX else "FS", x["sn"], x["rn"], x["p"], x["who"]))
conn.close()

# ---- 2 -------------------------------------------------------------------
print("\n2. A TYPING MISTAKE IN A POINTS SCHEME (letter O for a zero)")
ifma, c, db = fresh()
conn = db()
s19 = sid(conn, FX, 19)
before = q(conn, "select points_scheme from season where id=?", s19)[0]["points_scheme"]
with ifma.app.test_request_context("/"):
    d0, _t, _u, _n = ifma.compute_standings(s19)
conn.close()
f = edit_form(c, "/seasons/%d/edit" % s19)
f["points_scheme"] = "25,18,16,12,1O,8,6,5,4,3,2,1"
r = c.post("/seasons/%d/edit" % s19, data=f, follow_redirects=True)
page = r.get_data(as_text=True)
conn = db()
stored = q(conn, "select points_scheme from season where id=?", s19)[0]["points_scheme"]
with ifma.app.test_request_context("/"):
    d1, _t, _u, _n = ifma.compute_standings(s19)
    used = ifma.points_scheme(s19)
print("   scheme before: %r   stored after save: %r   status %s" % (before, stored, r.status_code))
print("   scheme the standings now use:", used)
print("   refused with a message:", "Points scoring must be whole numbers" in page)
print("   top five before:", [(x["name"], x["points"]) for x in d0[:5]])
print("   top five after: ", [(x["name"], x["points"]) for x in d1[:5]])
moved = sum(1 for i, x in enumerate(d0) if i < len(d1) and d1[i]["name"] != x["name"])
print("   places that changed hands: %d of %d" % (moved, len(d0)))
conn.close()

# ---- 3 -------------------------------------------------------------------
print("\n3. LICENCE POINTS FOR AN UNFINISHED SEASON")
ifma, c, db = fresh()
conn = db()
s19, s11 = sid(conn, FX, 19), sid(conn, FS, 11)
conn.execute("delete from race_result where race_id in (select id from race where season_id=? and round_number>3)", (s19,))
conn.execute("update season set is_completed=0 where id in (?,?)", (s19, s11))
conn.commit()
with ifma.app.test_request_context("/"):
    d, _t, _u, _n = ifma.compute_standings(s19)
leader = d[0]
conn.close()
c.post("/seasons/%d/end" % s11)        # close the OTHER series
conn = db()
with ifma.app.test_request_context("/"):
    rows = [x for x in ifma.driver_slp_rows(leader["id"]) if x["season_id"] == s19]
print("   Formula X S19 cut to 3 rounds and left open; Formula S S11 ended.")
print("   S19 open:", q(conn, "select is_completed from season where id=?", s19)[0]["is_completed"] == 0,
      "| leader after 3 rounds:", leader["name"], leader["points"], "pts")
print("   licence rows for that open season:", [(x["rank"], "race", x["race"], "title bonus", x["bonus"]) for x in rows])
conn.close()

# ---- 4 -------------------------------------------------------------------
print("\n4. WHAT 'END SEASON' WRITES (S20 exactly as it stands today: no rounds)")
ifma, c, db = fresh()
conn = db()
val = {r["id"]: (r["full_name"], r["base_value"]) for r in q(conn, "select id, full_name, base_value from driver")}
bud = {r["id"]: (r["team_name"], r["current_budget"]) for r in q(conn, "select id, team_name, current_budget from team_entry")}
top = q(conn, "select max(id) m from news_log")[0]["m"]
conn.close()
r = c.post("/seasons/69/end")
conn = db()
print("   status", r.status_code, "| season closed:", q(conn, "select is_completed from season where id=69")[0]["is_completed"] == 1)
for r_ in q(conn, "select id, full_name, base_value from driver"):
    if val[r_["id"]][1] != r_["base_value"]:
        print("   driver value  %-20s %12.0f -> %12.0f" % (r_["full_name"], val[r_["id"]][1], r_["base_value"]))
for r_ in q(conn, "select id, team_name, current_budget from team_entry"):
    if bud[r_["id"]][1] != r_["current_budget"]:
        print("   team budget   %-20s %12.0f -> %12.0f" % (r_["team_name"], bud[r_["id"]][1], r_["current_budget"]))
for r_ in q(conn, "select id, description, category_tag, channel_id from news_log where id>?", top):
    print("   newsroom line #%d [%s, channel %s]: %s" % (r_["id"], r_["category_tag"], r_["channel_id"], r_["description"]))
news = c.get("/news").get_data(as_text=True)
print("   shown on /news:", "officially completed" in news)
conn.close()

# ---- 5 -------------------------------------------------------------------
print("\n5. LEVEL ON POINTS: WHAT DECIDES THE PLACE")
ifma, c, db = fresh()
conn = db()
with ifma.app.test_request_context("/"):
    alpha, by_count, dead = [], 0, []
    for s in q(conn, """select s.id, s.season_number n, e.championship_id cid, c.tier, c.slp_rules_preset from season s join era e on e.id=s.era_id
            join championship c on c.id=e.championship_id where s.is_completed=1 order by e.championship_id, s.season_number"""):
        d, t, _u, _n = ifma.compute_standings(s["id"])
        cls = ifma.slp_class_of(s)
        pos = {}
        for r in q(conn, """select rr.driver_id did, rr.finish_position p from race_result rr join race ra on ra.id=rr.race_id
                where ra.season_id=? and rr.status='classified' and rr.finish_position is not null""", s["id"]):
            pos.setdefault(r["did"], {}).setdefault(r["p"], 0)
            pos[r["did"]][r["p"]] += 1
        for i in range(len(d) - 1):
            a, b = d[i], d[i + 1]
            if (a["points"], a["wins"], a["podiums"]) != (b["points"], b["wins"], b["podiums"]):
                continue
            ca = tuple(pos.get(a["id"], {}).get(k, 0) for k in range(1, 30))
            cb = tuple(pos.get(b["id"], {}).get(k, 0) for k in range(1, 30))
            pay = (ifma.slp_for_championship(cls, i + 1, len(d)), ifma.slp_for_championship(cls, i + 2, len(d)))
            tag = "%s S%d P%d/P%d %s and %s, %g points" % ("FX" if s["cid"] == FX else "FS", s["n"], i + 1, i + 2, a["name"], b["name"], a["points"])
            if ca == cb:
                dead.append(tag + (" | licence points %d and %d" % pay if pay[0] != pay[1] else ""))
            else:
                by_count += 1
                better = a["name"] if ca > cb else b["name"]
                alpha.append(tag + " | a countback of places gives it to %s" % better + ("" if better == a["name"] else " (the table has it the other way)")
                             + (" | licence points %d and %d" % pay if pay[0] != pay[1] else ""))
print("   drivers' places settled by the alphabet: %d" % (len(alpha) + len(dead)))
print("   of those, a countback of finishing places would settle %d:" % by_count)
for x in alpha:
    print("     " + x)
print("   dead level on every finishing place, %d:" % len(dead))
for x in dead:
    print("     " + x)
conn.close()
