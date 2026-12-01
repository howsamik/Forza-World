"""What the Forza World 2.0 pages read. Read-only: nothing here writes.

Started 2026-11-30, when the user dropped the charcoal-and-sand look and
asked for the app to be designed again from nothing. The pages are in
fw_views.py and templates/fw_*.html; the look is static/fw/fw.css.

Every place, point and title comes from engine.py (compute_standings,
constructor_ranks, season_titles), so a page built here cannot disagree
with the scoring or with the 1.6 pages. This module only gathers rows and
shapes them for a template. It never imports app.py: the database comes
through engine.get_flask_db(), the same connection the request already has.
"""
import re

from flask import g

import engine

# A series' own colour, by its order in the list, when the championship has
# no accent_color of its own. Red for the senior series and blue for its
# feeder, the way the real ladder is painted. Never purple (the user).
SERIES_COLOURS = ("#e2231a", "#1668e3", "#12915a", "#f08a00")

_HEX = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
NO_COLOUR = "#8a929c"


def db():
    return engine.get_flask_db()


def _memo(key, build):
    """One build per request: several panels of a page ask the same thing."""
    cache = g.setdefault("_fw", {})
    if key not in cache:
        cache[key] = build()
    return cache[key]


def slugify(name):
    """'Formula X' -> 'formula-x'. The same rule app.py uses for a season's
    address, so the two fronts name a series alike."""
    out = re.sub(r"[^a-zA-Z0-9]+", "-", name or "").strip("-").lower()
    return out or "championship"


def colour(value):
    """A stored colour, or a neutral grey when it is missing or not a colour.
    It goes into a style attribute, so nothing but a hex value passes."""
    v = (value or "").strip()
    return v if _HEX.match(v) else NO_COLOUR


def ink_on(fill):
    """'#000000' or '#ffffff': whichever reads better on a fill (WCAG)."""
    v = colour(fill).lstrip("#")
    if len(v) == 3:
        v = "".join(ch * 2 for ch in v)

    def lin(c):
        c = int(c, 16) / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    lum = 0.2126 * lin(v[0:2]) + 0.7152 * lin(v[2:4]) + 0.0722 * lin(v[4:6])
    return "#000000" if lum > 0.179 else "#ffffff"


def _paint(row, prefix="color_"):
    cp = colour(row[prefix + "primary"])
    cs = row[prefix + "secondary"]
    ca = row[prefix + "accent"]
    return {"cp": cp, "ink": ink_on(cp),
            "cs": colour(cs) if cs else None, "ca": colour(ca) if ca else None}


# ---------------------------------------------------------------------------
#  Lookups
# ---------------------------------------------------------------------------
def all_series():
    """Every championship, with its seasons in order."""
    def build():
        rows = db().execute("SELECT * FROM championship").fetchall()
        slugs, seen = {}, set()
        for r in sorted(rows, key=lambda r: r["id"]):
            s = slugify(r["name"])
            if s in seen:
                s = "%s-%d" % (s, r["id"])
            seen.add(s)
            slugs[r["id"]] = s
        out = []
        rows = sorted(rows, key=lambda r: (r["sort_order"] or 0, r["tier"] or 99, r["id"]))
        for i, r in enumerate(rows):
            col = colour(r["accent_color"]) if r["accent_color"] else SERIES_COLOURS[i % len(SERIES_COLOURS)]
            last = (r["name"] or "").split()[-1] if r["name"] else "?"
            out.append({
                "id": r["id"], "name": r["name"], "slug": slugs[r["id"]],
                "colour": col, "ink": ink_on(col),
                "code": last if len(last) <= 2 else "".join(w[0] for w in r["name"].split())[:3].upper(),
                "blurb": r["flavour_text"] or "",
                "seasons": _seasons_of(r["id"]),
            })
        return out
    return _memo("series", build)


def _seasons_of(cid):
    rows = db().execute("""
        SELECT s.id, s.season_number AS n, s.is_completed AS done, s.summary,
               y.name AS year, y.year_number AS yn, e.name AS era,
               (SELECT COUNT(*) FROM race r
                 WHERE r.season_id = s.id AND r.is_cancelled = 0) AS rounds
        FROM season s JOIN era e ON e.id = s.era_id
        LEFT JOIN year y ON y.id = s.year_id
        WHERE e.championship_id = ? ORDER BY s.season_number""", (cid,)).fetchall()
    return [dict(r, done=bool(r["done"]), series_id=cid) for r in rows]


def series_by_slug(slug):
    return next((s for s in all_series() if s["slug"] == slug), None)


def season_index():
    """{season id: (series, season)} for every season there is."""
    return _memo("season_index", lambda: {
        se["id"]: (s, se) for s in all_series() for se in s["seasons"]})


def drivers():
    return _memo("drivers", lambda: {
        r["id"]: dict(r) for r in db().execute("SELECT * FROM driver")})


def franchises():
    return _memo("franchises", lambda: {
        r["id"]: dict(r) for r in db().execute("SELECT * FROM franchise")})


def entries():
    """{team_entry id: the entry, painted}. A team entry is one team in one
    season; its colours are that season's livery."""
    def build():
        out = {}
        for r in db().execute("""
                SELECT te.*, m.name AS maker FROM team_entry te
                LEFT JOIN manufacturer m ON m.id = te.manufacturer_id"""):
            e = {"id": r["id"], "franchise_id": r["franchise_id"],
                 "season_id": r["season_id"], "name": r["team_name"],
                 "maker": r["maker"] if r["maker"] and r["maker"] != "Unspecified" else None,
                 "car": r["car_model"], "engine": r["engine_model"],
                 "recorded": r["wcc_position"]}
            e.update(_paint(r))
            out[r["id"]] = e
        return out
    return _memo("entries", build)


def entries_by_season():
    def build():
        out = {}
        for e in entries().values():
            out.setdefault(e["season_id"], []).append(e)
        return out
    return _memo("entries_by_season", build)


def lineups():
    """{team_entry id: [driver on its books, in seat order]} and the car
    number each driver carried, {(team_entry id, driver id): number}."""
    def build():
        seats, numbers = {}, {}
        for r in db().execute("""
                SELECT ct.team_entry_id AS te, ct.driver_id AS did, ct.race_number AS no,
                       ct.role, d.full_name AS name, d.nationality AS nat
                FROM contract ct JOIN driver d ON d.id = ct.driver_id
                ORDER BY ct.team_entry_id, ct.priority_order, ct.id"""):
            seats.setdefault(r["te"], []).append(dict(r))
            numbers[(r["te"], r["did"])] = r["no"]
        return seats, numbers
    return _memo("lineups", build)


_WEATHER = {"l. rain": "Light rain", "h. rain": "Heavy rain", "canceled": "Cancelled",
            "cloudy postr": "Cloudy after rain", "cloudy-post": "Cloudy after rain",
            "cloudy post": "Cloudy after rain", "clear postr": "Clear after rain",
            "clear p-rain": "Clear after rain", "clear - eve": "Clear, evening",
            "clear / evening": "Clear, evening", "freeroam": "Freeroam (not preset)"}


def weather_label(tag):
    """The weather as a reader's word. The record spells it some 25 ways
    ('L. Rain', 'Light Rain', 'Light rain'); this changes how it is shown
    and nothing in the database."""
    t = (tag or "").strip()
    if not t:
        return ""
    known = _WEATHER.get(t.lower())
    if known:
        return known
    t = t.replace(" - ", ", ")
    return t[0].upper() + t[1:].lower()


def season_races(sid):
    def build():
        return [dict(r, weather=weather_label(r["weather"])) for r in db().execute("""
            SELECT r.id, r.round_number AS rnd, r.laps_count AS laps, r.weather_tag AS weather,
                   r.is_cancelled AS cancelled, r.dead_heat, r.circuit_id,
                   c.name AS circuit, c.gp_tag AS tag, c.length_km AS km
            FROM race r LEFT JOIN circuit c ON c.id = r.circuit_id
            WHERE r.season_id = ? ORDER BY r.round_number""", (sid,))]
    return _memo(("races", sid), build)


def _titles():
    return engine.season_titles()


def _cell(rr, scheme):
    """One result as a cell of a results table: its text and its kind."""
    if rr is None:
        return {"k": "", "t": ""}
    fl = bool(rr["fastest_lap"])
    if rr["status"] == "DSQ":
        return {"k": "dsq", "t": "DSQ", "fl": fl}
    if rr["status"] != "classified" or not rr["finish_position"]:
        return {"k": "ret", "t": "Ret", "fl": fl}
    p = rr["finish_position"]
    scored = p <= len(scheme) and scheme[p - 1] > 0
    kind = {1: "p1", 2: "p2", 3: "p3"}.get(p, "pts" if scored else "fin")
    return {"k": kind, "t": str(p), "fl": fl}


# ---------------------------------------------------------------------------
#  A series as a whole
# ---------------------------------------------------------------------------
def constructor_grid(series, sort="debut"):
    """Every constructor of a series against every season: the place it
    finished, in the colours it wore. One row per lineage (franchise)."""
    def build():
        T, F, by_season = _titles(), franchises(), entries_by_season()
        rows = {}
        for se in series["seasons"]:
            d_rows, t_rows, _u, total = engine.compute_standings(se["id"])
            stand = {t["id"]: t for t in t_rows}
            ranks = T.get(se["id"], {}).get("trank", {})
            wcc = T.get(se["id"], {}).get("wcc")
            wdc_te = d_rows[0]["te"] if d_rows and se["done"] else None
            for te in by_season.get(se["id"], []):
                f = F.get(te["franchise_id"])
                if f is None:
                    continue
                row = rows.setdefault(f["id"], {
                    "id": f["id"], "name": f["original_name"], "country": f["country"],
                    "status": f["status"], "parent": f["parent_franchise_id"],
                    "cells": {}, "titles": 0, "crowns": 0, "wins": 0, "podiums": 0,
                    "points": 0, "seasons": 0, "first": se["n"], "last": se["n"], "depth": 0})
                st = stand.get(te["id"])
                champ = bool(wcc == te["id"])
                row["cells"][se["n"]] = {
                    "te": te, "rank": ranks.get(te["id"]) if total else None,
                    "champ": champ, "crown": champ and wdc_te == te["id"],
                    "points": st["points"] if st else None}
                row["titles"] += champ
                row["crowns"] += champ and wdc_te == te["id"]
                row["wins"] += st["wins"] if st else 0
                row["podiums"] += st["podiums"] if st else 0
                row["points"] += st["points"] if st else 0
                row["seasons"] += 1
                row["last"] = se["n"]
                row["paint"] = te           # the latest livery names the row
        return rows
    rows = _memo(("cgrid", series["id"]), build)
    return _ordered(rows, sort)


def _ordered(rows, sort):
    by_name = lambda r: r["name"].lower()
    if sort == "titles":
        return sorted(rows.values(), key=lambda r: (-r["titles"], -r["wins"], -r["podiums"], by_name(r)))
    if sort == "wins":
        return sorted(rows.values(), key=lambda r: (-r["wins"], -r["podiums"], by_name(r)))
    if sort == "name":
        return sorted(rows.values(), key=by_name)
    # By debut, a successor straight under the team it took over: a garage
    # that changed hands reads as one staircase down the grid.
    key = lambda r: (r["first"], -r["seasons"], by_name(r))
    kids = {}
    for r in rows.values():
        if r.get("parent") in rows:
            kids.setdefault(r["parent"], []).append(r)
    out = []

    def walk(r, depth):
        r["depth"] = depth
        out.append(r)
        for k in sorted(kids.get(r["id"], []), key=key):
            walk(k, depth + 1)

    for r in sorted((r for r in rows.values() if r.get("parent") not in rows), key=key):
        walk(r, 0)
    return out


def driver_grid(series, sort="debut"):
    """Every driver of a series against every season: the place they
    finished, in the colours of the team they drove for."""
    def build():
        T, D, E = _titles(), drivers(), entries()
        rows = {}
        for se in series["seasons"]:
            d_rows, _t, _u, total = engine.compute_standings(se["id"])
            wdc = T.get(se["id"], {}).get("wdc")
            if not total:
                # Nothing run yet: the season shows who is entered, unplaced.
                seats = lineups()[0]
                for te in entries_by_season().get(se["id"], []):
                    for seat in seats.get(te["id"], []):
                        drv = D.get(seat["did"])
                        if drv is not None and seat["did"] in rows:
                            rows[seat["did"]]["cells"][se["n"]] = {
                                "te": te, "rank": None, "champ": False, "points": None}
                        elif drv is not None:
                            rows[seat["did"]] = {
                                "id": drv["id"], "name": drv["full_name"], "country": drv["nationality"],
                                "status": drv["status"], "titles": 0, "wins": 0, "podiums": 0,
                                "points": 0, "starts": 0, "seasons": 0, "first": se["n"],
                                "last": se["n"], "depth": 0,
                                "cells": {se["n"]: {"te": te, "rank": None, "champ": False, "points": None}}}
                continue
            for d in d_rows:
                drv = D.get(d["id"])
                if drv is None:
                    continue
                row = rows.setdefault(d["id"], {
                    "id": d["id"], "name": drv["full_name"], "country": drv["nationality"],
                    "status": drv["status"], "cells": {}, "titles": 0, "wins": 0,
                    "podiums": 0, "points": 0, "starts": 0, "seasons": 0,
                    "first": se["n"], "last": se["n"], "depth": 0})
                champ = bool(wdc == d["id"])
                row["cells"][se["n"]] = {"te": E.get(d["te"]), "rank": d["rank"],
                                         "champ": champ, "points": d["points"]}
                row["titles"] += champ
                row["wins"] += d["wins"]
                row["podiums"] += d["podiums"]
                row["points"] += d["points"]
                row["starts"] += d["races"]
                row["seasons"] += 1
                row["last"] = se["n"]
        return rows
    rows = _memo(("dgrid", series["id"]), build)
    if sort == "debut":
        return sorted(rows.values(), key=lambda r: (r["first"], -r["seasons"], r["name"].lower()))
    return _ordered(rows, sort)


def roll_of_honour(series):
    """One line per season: who took the two titles, and by how much."""
    T, D, E = _titles(), drivers(), entries()
    out = []
    for se in series["seasons"]:
        d_rows, t_rows, _u, total = engine.compute_standings(se["id"])
        t = T.get(se["id"], {})
        line = {"season": se, "wdc": None, "wdc_te": None, "wcc": None,
                "margin": None, "crown": False, "leader": None, "leader_te": None}
        if total and se["done"] and d_rows:
            line["wdc"] = D.get(t.get("wdc"))
            line["wdc_te"] = E.get(d_rows[0]["te"])
            line["wcc"] = E.get(t.get("wcc"))
            if len(d_rows) > 1:
                line["margin"] = d_rows[0]["points"] - d_rows[1]["points"]
            line["crown"] = bool(line["wcc"]) and d_rows[0]["te"] == t.get("wcc")
            line["wins"] = d_rows[0]["wins"]
            line["no"] = lineups()[1].get((d_rows[0]["te"], d_rows[0]["id"]))
        elif total and d_rows:
            line["leader"] = D.get(d_rows[0]["id"])
            line["leader_te"] = E.get(d_rows[0]["te"])
        out.append(line)
    return out


def leaders(series, n=8):
    """The all-time tables of a series, each already cut to its top rows."""
    dr = list(driver_grid(series, "name"))
    co = list(constructor_grid(series, "name"))

    def top(rows, key):
        rows = [r for r in rows if r[key]]
        return sorted(rows, key=lambda r: (-r[key], -r["wins"], r["name"].lower()))[:n]

    return {"driver_titles": top(dr, "titles"), "driver_wins": top(dr, "wins"),
            "driver_podiums": top(dr, "podiums"), "driver_starts": top(dr, "starts"),
            "team_titles": top(co, "titles"), "team_wins": top(co, "wins"),
            "team_podiums": top(co, "podiums")}


def series_facts(series):
    c = db().execute("""
        SELECT COUNT(DISTINCT r.id) AS rounds, COUNT(DISTINCT r.circuit_id) AS circuits
        FROM race r JOIN season s ON s.id = r.season_id JOIN era e ON e.id = s.era_id
        WHERE e.championship_id = ? AND r.is_cancelled = 0
          AND EXISTS (SELECT 1 FROM race_result rr WHERE rr.race_id = r.id)""",
        (series["id"],)).fetchone()
    return {"seasons": len(series["seasons"]), "rounds": c["rounds"], "circuits": c["circuits"],
            "drivers": sum(1 for d in driver_grid(series) if d["starts"]),
            "constructors": len(constructor_grid(series))}


# ---------------------------------------------------------------------------
#  One season
# ---------------------------------------------------------------------------
def season_view(series, n):
    seasons = series["seasons"]
    i = next((k for k, s in enumerate(seasons) if s["n"] == n), None)
    if i is None:
        return None
    se = seasons[i]
    sid = se["id"]
    D, E = drivers(), entries()
    seats, numbers = lineups()
    races = season_races(sid)
    d_rows, t_rows, _used, total = engine.compute_standings(sid)
    ranks, order = engine.constructor_ranks(sid, t_rows) if total else ({}, [])
    scheme = engine.points_scheme(sid)

    by = {}
    winners = {}
    for rr in db().execute("""
            SELECT rr.* FROM race_result rr JOIN race r ON r.id = rr.race_id
            WHERE r.season_id = ? ORDER BY rr.id""", (sid,)):
        by[(rr["driver_id"], rr["race_id"])] = rr
        if rr["status"] == "classified" and rr["finish_position"] == 1:
            winners.setdefault(rr["race_id"], rr)
    for r in races:
        w = winners.get(r["id"])
        r["winner"] = D.get(w["driver_id"]) if w else None
        r["winner_te"] = E.get(w["team_entry_id"]) if w else None
        r["winner_no"] = numbers.get((w["team_entry_id"], w["driver_id"])) if w else None
        r["run"] = any((d["id"], r["id"]) in by for d in d_rows)

    matrix = []
    for d in d_rows:
        te = E.get(d["te"])
        matrix.append({
            "id": d["id"], "name": d["name"], "rank": d["rank"], "level": d["level"],
            "points": d["points"], "wins": d["wins"], "podiums": d["podiums"],
            "starts": d["races"], "te": te, "no": numbers.get((d["te"], d["id"])),
            "nat": (D.get(d["id"]) or {}).get("nationality"),
            "cells": [_cell(by.get((d["id"], r["id"])), scheme) for r in races]})

    stand = {t["id"]: t for t in t_rows}
    teams = []
    listed = order + [e["id"] for e in entries_by_season().get(sid, []) if e["id"] not in ranks]
    for te_id in listed:
        te = E.get(te_id)
        if te is None:
            continue
        st = stand.get(te_id)
        teams.append({"te": te, "rank": ranks.get(te_id), "points": st["points"] if st else None,
                      "wins": st["wins"] if st else 0, "podiums": st["podiums"] if st else 0,
                      "drivers": seats.get(te_id, []),
                      "franchise": franchises().get(te["franchise_id"])})
    if not order:
        teams.sort(key=lambda t: t["te"]["name"].lower())
    top = max([t["points"] or 0 for t in teams] or [0])

    news = [dict(r) for r in db().execute("""
        SELECT n.id, n.description, ch.name AS channel
        FROM news_log n LEFT JOIN news_channel ch ON ch.id = n.channel_id
        WHERE n.season_id = ? ORDER BY n.id""", (sid,))]

    return {"season": se, "prev": seasons[i - 1] if i else None,
            "next": seasons[i + 1] if i + 1 < len(seasons) else None,
            "races": races, "matrix": matrix, "teams": teams, "team_top": top,
            "scheme": scheme, "news": news, "run": sum(1 for r in races if r["run"]),
            "has_fl": any(c.get("fl") for row in matrix for c in row["cells"]),
            "chart": _title_fight(matrix, races, by, scheme, sid) if total else None,
            "champion": matrix[0] if matrix and se["done"] else None,
            "champion_team": teams[0] if teams and order and se["done"] else None}


def _title_fight(matrix, races, by, scheme, sid):
    """Points round by round for the first six of the final table, as the
    points of a line chart. A season whose fastest-lap points are known
    only as a season total (engine.fl_points_on_record) cannot place them
    on a round, so its lines end a little under the final table."""
    fl_on, _pen = engine.season_scoring(sid)
    on_record = engine.fl_points_on_record(sid) if fl_on else {}
    run = [r for r in races if r["run"]]
    if len(run) < 2:
        return None
    lines = []
    for row in matrix[:6]:
        total, pts = 0, []
        for r in run:
            rr = by.get((row["id"], r["id"]))
            if rr is not None and rr["status"] == "classified":
                total += engine.points_for_position(rr["finish_position"], scheme)
                if fl_on and not on_record and rr["fastest_lap"]:
                    total += 1
            pts.append(total)
        lines.append({"name": row["name"], "te": row["te"], "pts": pts, "final": row["points"]})
    top = max([l["pts"][-1] for l in lines] or [1]) or 1
    w, h = 1000.0, 260.0
    step = w / (len(run) - 1)
    for l in lines:
        l["path"] = " ".join("%.1f,%.1f" % (k * step, h - h * p / top) for k, p in enumerate(l["pts"]))
        l["end_y"] = h - h * l["pts"][-1] / top
    return {"lines": lines, "w": w, "h": h, "top": top, "rounds": [r["rnd"] for r in run],
            "step": step, "short": bool(on_record)}


def round_view(series, n, rnd):
    sv = next((s for s in series["seasons"] if s["n"] == n), None)
    if sv is None:
        return None
    sid = sv["id"]
    races = season_races(sid)
    i = next((k for k, r in enumerate(races) if r["rnd"] == rnd), None)
    if i is None:
        return None
    race = races[i]
    D, E = drivers(), entries()
    _seats, numbers = lineups()
    scheme = engine.points_scheme(sid)
    fl_on, _pen = engine.season_scoring(sid)
    on_record = engine.fl_points_on_record(sid) if fl_on else {}
    rows = []
    for rr in db().execute("SELECT * FROM race_result WHERE race_id = ?", (race["id"],)):
        ok = rr["status"] == "classified" and rr["finish_position"]
        pts = engine.points_for_position(rr["finish_position"], scheme) if ok else 0
        if ok and fl_on and not on_record and rr["fastest_lap"]:
            pts += 1
        rows.append({"cell": _cell(rr, scheme), "pos": rr["finish_position"] if ok else None,
                     "status": rr["status"], "driver": D.get(rr["driver_id"]),
                     "te": E.get(rr["team_entry_id"]), "points": pts, "fl": bool(rr["fastest_lap"]),
                     "grid": rr["start_position"],
                     "no": numbers.get((rr["team_entry_id"], rr["driver_id"]))})
    rows.sort(key=lambda r: (r["pos"] is None, r["pos"] or 0, r["status"] != "DNF",
                             (r["driver"] or {}).get("full_name", "")))
    counted = [r for r in races if not r["cancelled"]]
    upto = next((k + 1 for k, r in enumerate(counted) if r["id"] == race["id"]), None)
    after = engine.compute_standings(sid, upto=upto)[0][:8] if upto and rows else []
    for a in after:
        a["te_row"] = E.get(a["te"])
    lap = db().execute("""SELECT c.*, d.full_name AS record_by FROM circuit c
                          LEFT JOIN driver d ON d.id = c.lap_record_driver_id
                          WHERE c.id = ?""", (race["circuit_id"],)).fetchone()
    return {"season": sv, "race": race, "rows": rows, "after": after, "of": len(races),
            "circuit": dict(lap) if lap else None,
            "prev": races[i - 1] if i else None,
            "next": races[i + 1] if i + 1 < len(races) else None}


# ---------------------------------------------------------------------------
#  People, teams, places
# ---------------------------------------------------------------------------
def driver_view(did):
    drv = drivers().get(did)
    if drv is None:
        return None
    E, T, idx = entries(), _titles(), season_index()
    seats, numbers = lineups()
    per = {}
    for rr in db().execute("""
            SELECT rr.*, r.season_id FROM race_result rr JOIN race r ON r.id = rr.race_id
            WHERE rr.driver_id = ? ORDER BY r.season_id, r.round_number""", (did,)):
        per.setdefault(rr["season_id"], {})[rr["race_id"]] = rr
    rows = []
    for sid, results in per.items():
        if sid not in idx:
            continue
        series, se = idx[sid]
        d_rows = engine.compute_standings(sid)[0]
        me = next((d for d in d_rows if d["id"] == did), None)
        if me is None:
            continue
        scheme = engine.points_scheme(sid)
        best = min([r["finish_position"] for r in results.values()
                    if r["status"] == "classified" and r["finish_position"]] or [0])
        rows.append({
            "series": series, "season": se, "te": E.get(me["te"]), "rank": me["rank"],
            "points": me["points"], "wins": me["wins"], "podiums": me["podiums"],
            "starts": me["races"], "best": best or None,
            "champ": T.get(sid, {}).get("wdc") == did,
            "no": numbers.get((me["te"], did)),
            "dnf": sum(1 for r in results.values() if r["status"] != "classified"),
            "cells": [_cell(results.get(r["id"]), scheme) for r in season_races(sid)]})
    raced = {r["season"]["id"] for r in rows}
    for te_id, seat in seats.items():
        te = E.get(te_id)
        if te and te["season_id"] not in raced and te["season_id"] in idx \
                and any(s["did"] == did for s in seat):
            series, se = idx[te["season_id"]]
            rows.append({"series": series, "season": se, "te": te, "rank": None, "points": None,
                         "wins": 0, "podiums": 0, "starts": 0, "best": None, "champ": False,
                         "no": numbers.get((te_id, did)), "dnf": 0, "cells": []})
    rows.sort(key=lambda r: (r["season"]["yn"] or 0, r["series"]["id"], r["season"]["n"]))

    totals = {}
    for r in rows:
        t = totals.setdefault(r["series"]["id"], {
            "series": r["series"], "seasons": 0, "starts": 0, "wins": 0, "podiums": 0,
            "points": 0, "titles": 0, "dnf": 0, "best_rank": None})
        t["seasons"] += 1
        for k in ("starts", "wins", "podiums", "dnf"):
            t[k] += r[k]
        t["points"] += r["points"] or 0
        t["titles"] += r["champ"]
        if r["rank"] and (t["best_rank"] is None or r["rank"] < t["best_rank"]):
            t["best_rank"] = r["rank"]
    teams = {}
    for r in rows:
        if r["te"]:
            teams[r["te"]["franchise_id"]] = r["te"]     # in order of arrival, latest colours
    for t in totals.values():
        t["rows"] = [r for r in rows if r["series"]["id"] == t["series"]["id"]]
    return {"driver": drv, "rows": rows, "totals": list(totals.values()),
            "all": {k: sum(t[k] for t in totals.values())
                    for k in ("seasons", "starts", "wins", "podiums", "titles", "dnf")},
            "paint": next((r["te"] for r in reversed(rows) if r["te"]), None),
            "teams": list(teams.values())}


def constructor_view(fid):
    f = franchises().get(fid)
    if f is None:
        return None
    E, T, idx = entries(), _titles(), season_index()
    seats, _numbers = lineups()
    rows = []
    for te in E.values():
        if te["franchise_id"] != fid or te["season_id"] not in idx:
            continue
        series, se = idx[te["season_id"]]
        d_rows, t_rows, _u, total = engine.compute_standings(se["id"])
        st = next((t for t in t_rows if t["id"] == te["id"]), None)
        t = T.get(se["id"], {})
        champ = t.get("wcc") == te["id"]
        rows.append({
            "series": series, "season": se, "te": te,
            "rank": t.get("trank", {}).get(te["id"]) if total else None,
            "points": st["points"] if st else None, "wins": st["wins"] if st else 0,
            "podiums": st["podiums"] if st else 0, "champ": champ,
            "wdc": bool(se["done"] and d_rows and d_rows[0]["te"] == te["id"]),
            "drivers": seats.get(te["id"], [])})
    rows.sort(key=lambda r: (r["season"]["yn"] or 0, r["series"]["id"], r["season"]["n"]))
    totals = {}
    for r in rows:
        t = totals.setdefault(r["series"]["id"], {
            "series": r["series"], "seasons": 0, "wins": 0, "podiums": 0, "points": 0,
            "titles": 0, "driver_titles": 0, "first": r["season"]["n"], "last": r["season"]["n"]})
        t["seasons"] += 1
        t["wins"] += r["wins"]
        t["podiums"] += r["podiums"]
        t["points"] += r["points"] or 0
        t["titles"] += r["champ"]
        t["driver_titles"] += r["wdc"]
        t["last"] = r["season"]["n"]
    names = []
    for t in totals.values():
        t["rows"] = [r for r in rows if r["series"]["id"] == t["series"]["id"]]
        for r in t["rows"]:
            if names and names[-1]["name"] == r["te"]["name"] and names[-1]["series"]["id"] == r["series"]["id"]:
                names[-1]["to"] = r["season"]["n"]
            else:
                names.append({"name": r["te"]["name"], "series": r["series"], "te": r["te"],
                              "from": r["season"]["n"], "to": r["season"]["n"]})
    F = franchises()
    staff = [dict(r) for r in db().execute("""
        SELECT a.role, s.full_name AS name, s.nationality AS nat, s.id AS sid,
               y1.name AS y_from, y2.name AS y_to, y1.year_number AS yn
        FROM appointment a JOIN staff s ON s.id = a.staff_id
        LEFT JOIN year y1 ON y1.id = a.start_year_id
        LEFT JOIN year y2 ON y2.id = a.end_year_id
        WHERE a.franchise_id = ? ORDER BY a.role, y1.year_number""", (fid,))]
    return {"f": f, "rows": rows, "totals": list(totals.values()), "names": names,
            "all": {k: sum(t[k] for t in totals.values())
                    for k in ("seasons", "wins", "podiums", "titles", "driver_titles")},
            "paint": rows[-1]["te"] if rows else None,
            "parent": F.get(f["parent_franchise_id"]),
            "heirs": [x for x in F.values() if x["parent_franchise_id"] == fid],
            "staff": staff}


def circuits_view(series):
    D = drivers()
    wins = {}
    for r in db().execute("""
            SELECT r.circuit_id AS cid, rr.driver_id AS did, COUNT(*) AS n
            FROM race_result rr JOIN race r ON r.id = rr.race_id
            JOIN season s ON s.id = r.season_id JOIN era e ON e.id = s.era_id
            WHERE e.championship_id = ? AND rr.status = 'classified' AND rr.finish_position = 1
            GROUP BY r.circuit_id, rr.driver_id ORDER BY n DESC""", (series["id"],)):
        wins.setdefault(r["cid"], []).append((D.get(r["did"]), r["n"]))
    out = []
    for c in db().execute("""
            SELECT c.*, COUNT(r.id) AS rounds, MIN(s.season_number) AS first,
                   MAX(s.season_number) AS last, d.full_name AS record_by
            FROM circuit c JOIN race r ON r.circuit_id = c.id
            JOIN season s ON s.id = r.season_id JOIN era e ON e.id = s.era_id
            LEFT JOIN driver d ON d.id = c.lap_record_driver_id
            WHERE e.championship_id = ? AND r.is_cancelled = 0
            GROUP BY c.id ORDER BY c.name""", (series["id"],)):
        row = dict(c)
        best = wins.get(c["id"], [])
        row["king"], row["king_wins"] = best[0] if best else (None, 0)
        out.append(row)
    return out


def circuit_view(cid):
    c = db().execute("""SELECT c.*, d.full_name AS record_by FROM circuit c
                        LEFT JOIN driver d ON d.id = c.lap_record_driver_id
                        WHERE c.id = ?""", (cid,)).fetchone()
    if c is None:
        return None
    D, E, idx = drivers(), entries(), season_index()
    races = []
    for r in db().execute("""
            SELECT r.id, r.season_id, r.round_number AS rnd, r.weather_tag AS weather,
                   r.is_cancelled AS cancelled,
                   (SELECT rr.driver_id FROM race_result rr WHERE rr.race_id = r.id
                     AND rr.status = 'classified' AND rr.finish_position = 1 LIMIT 1) AS did,
                   (SELECT rr.team_entry_id FROM race_result rr WHERE rr.race_id = r.id
                     AND rr.status = 'classified' AND rr.finish_position = 1 LIMIT 1) AS te
            FROM race r WHERE r.circuit_id = ?""", (cid,)):
        if r["season_id"] not in idx:
            continue
        series, se = idx[r["season_id"]]
        races.append({"series": series, "season": se, "rnd": r["rnd"], "weather": weather_label(r["weather"]),
                      "cancelled": r["cancelled"], "winner": D.get(r["did"]), "te": E.get(r["te"])})
    races.sort(key=lambda r: (r["season"]["yn"] or 0, r["series"]["id"], r["rnd"]))
    tally = {}
    for r in races:
        if r["winner"]:
            t = tally.setdefault(r["winner"]["id"], {"driver": r["winner"], "n": 0})
            t["n"] += 1
    return {"c": dict(c), "races": races,
            "kings": sorted(tally.values(), key=lambda t: (-t["n"], t["driver"]["full_name"]))[:5]}


def news_view(series):
    """A series' stories, newest season first, each under its season."""
    by = {}
    for r in db().execute("""
            SELECT n.id, n.description, n.season_id, ch.name AS channel
            FROM news_log n LEFT JOIN news_channel ch ON ch.id = n.channel_id
            WHERE n.championship_id = ? ORDER BY n.id""", (series["id"],)):
        by.setdefault(r["season_id"], []).append(dict(r))
    out = [{"season": se, "stories": by.get(se["id"], [])}
           for se in reversed(series["seasons"]) if by.get(se["id"])]
    loose = by.get(None, [])
    return out, loose


def season_records(series):
    """The single-season bests of a series."""
    best = {"wins": [], "points": [], "margin": []}
    for se in series["seasons"]:
        if not se["done"]:
            continue
        d_rows = engine.compute_standings(se["id"])[0]
        for d in d_rows:
            item = {"season": se, "driver": drivers().get(d["id"]), "te": entries().get(d["te"])}
            best["wins"].append(dict(item, n=d["wins"], of=se["rounds"]))
            best["points"].append(dict(item, n=d["points"]))
        if len(d_rows) > 1:
            best["margin"].append({"season": se, "driver": drivers().get(d_rows[0]["id"]),
                                   "te": entries().get(d_rows[0]["te"]),
                                   "n": d_rows[0]["points"] - d_rows[1]["points"]})
    out = {k: sorted(v, key=lambda x: -x["n"])[:8] for k, v in best.items()}
    out["closest"] = sorted(best["margin"], key=lambda x: x["n"])[:8]
    return out


def search_index(url_for):
    """Everything with a page of its own, for the search box. Small enough
    (a few hundred lines) to send whole and filter in the browser."""
    out = []
    series = all_series()
    home = {s["id"]: s for s in series}
    raced = {}
    for s in series:
        for se in s["seasons"]:
            out.append({"k": "Season", "n": "%s season %d" % (s["name"], se["n"]),
                        "s": se["year"] or "",
                        "u": url_for("fw.season", slug=s["slug"], n=se["n"])})
        for r in driver_grid(s, "name"):
            raced.setdefault(("d", r["id"]), s)
        for r in constructor_grid(s, "name"):
            raced.setdefault(("c", r["id"]), s)
    first = series[0] if series else None
    for d in drivers().values():
        s = raced.get(("d", d["id"]), first)
        if s:
            out.append({"k": "Driver", "n": d["full_name"], "s": (d["status"] or "").capitalize(),
                        "u": url_for("fw.driver", slug=s["slug"], did=d["id"])})
    for f in franchises().values():
        s = raced.get(("c", f["id"]), first)
        if s:
            out.append({"k": "Constructor", "n": f["original_name"], "s": (f["status"] or "").capitalize(),
                        "u": url_for("fw.constructor", slug=s["slug"], fid=f["id"])})
    seen = set()
    for te in entries().values():
        key = (te["franchise_id"], te["name"])
        f = franchises().get(te["franchise_id"])
        if key in seen or f is None or te["name"] == f["original_name"]:
            continue
        seen.add(key)
        s = raced.get(("c", f["id"]), first)
        if s:
            out.append({"k": "Constructor", "n": te["name"], "s": "now " + f["original_name"],
                        "u": url_for("fw.constructor", slug=s["slug"], fid=f["id"])})
    for c in db().execute("""
            SELECT c.id, c.name, c.gp_tag,
                   (SELECT e.championship_id FROM race r JOIN season s ON s.id = r.season_id
                      JOIN era e ON e.id = s.era_id WHERE r.circuit_id = c.id
                     ORDER BY e.championship_id LIMIT 1) AS cid
            FROM circuit c"""):
        s = home.get(c["cid"], first)
        if s:
            out.append({"k": "Circuit", "n": c["name"], "s": c["gp_tag"] or "",
                        "u": url_for("fw.circuit", slug=s["slug"], cid=c["id"])})
    return out
