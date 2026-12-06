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
import collections
import os
import re

from flask import current_app, g, url_for

import engine

# A championship's own colour (Sam, 2026-12-04; PLAN.md sections 2 and 6):
# Formula X red, Formula S green, Endurance blue. Every later series takes
# the first of the later colours that no other series holds yet. A colour
# stored on the championship's form (accent_color) was chosen by somebody,
# and wins over all of these. Never purple (the user).
NAMED_COLOURS = (
    ("formula-x", "#e2231a"),   # red: the address is exactly this
    ("formula-s", "#12915a"),   # green: the address is exactly this
    ("endurance", "#1668e3"),   # blue: any series with the word in its name
)
# Amber, teal, orange, pink, lime: the order PLAN.md gives them. Which later
# series gets which is still Sam's to say (PLAN.md section 11).
LATER_COLOURS = ("#f0a500", "#0e9aa7", "#f26a10", "#e8408c", "#84c51b")

_HEX = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
NO_COLOUR = "#8a929c"


# app.py itself, handed over when the pages are plugged in (bind_core). A few
# helpers still live there: staff prestige, the rule sheets, the car spec.
core = None


def bind_core(module):
    global core
    core = module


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


def named_colour(name):
    """The colour Sam gave a series by its name, or None."""
    slug = slugify(name)
    for key, col in NAMED_COLOURS:
        if slug == key or (key == "endurance" and key in slug.split("-")):
            return col
    return None


def series_colours(rows):
    """{championship id: colour} for championship rows in ladder order.

    First what is stored on a championship, then the named colours, then
    the later colours in turn, so no two series share one while a colour
    is free."""
    out, taken = {}, set()
    for r in rows:
        stored = (r["accent_color"] or "").strip()
        if _HEX.match(stored):
            out[r["id"]] = stored
            taken.add(stored.lower())
    for r in rows:
        named = named_colour(r["name"])
        if r["id"] not in out and named and named not in taken:
            out[r["id"]] = named
            taken.add(named)
    later = [c for c in LATER_COLOURS if c not in taken]
    for i, r in enumerate(x for x in rows if x["id"] not in out):
        out[r["id"]] = later[i] if i < len(later) else LATER_COLOURS[i % len(LATER_COLOURS)]
    return out


# The car pictures (PLAN.md section 7). One for each car type 1.6 offered as
# a preset, under the keys of 1.6's showcars, as `static/art/cars/<key>.webp`.
# Each is made once, in one strong colour, and the page repaints it in its
# series' colour (static/fw/fw.js, "car pictures"). Formula X's is `f1`, a
# blue car; Formula S's is `f2`, a red one (Sam, 2026-12-04).
CAR_TYPES = (
    ("f1", "Formula 1"), ("f2", "Formula 2"), ("mono", "BAC Mono"),
    ("kart", "Go-kart"), ("499p", "Ferrari 499P"), ("valkyrie", "Valkyrie AMR Pro"),
    ("rsr", "Porsche 911 RSR"), ("yaris", "GR Yaris rally car"),
    ("trophy", "Trophy truck"), ("blade", "Bad to the Blade"), ("bike", "Yamaha racing motorbike"),
)


def car_picture(row):
    """{src, alt} of a championship's car picture, or None when it has none.

    A picture uploaded on its form comes first; then the picture of its car
    type, when that picture exists. Nothing is assumed for a championship
    with neither: its slot stays empty and says so."""
    alt = "The %s car" % (row["name"] or "championship's")
    if row["showcar_image"]:
        return {"src": url_for("uploaded_file", filename=row["showcar_image"]), "alt": alt}
    key = row["showcar"] or ""
    if key in dict(CAR_TYPES) and os.path.isfile(
            os.path.join(current_app.static_folder, "art", "cars", key + ".webp")):
        return {"src": url_for("static", filename="art/cars/%s.webp" % key), "alt": alt}
    return None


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
        # The ladder's order (3.0, from 1.6): league first, then the order
        # the cards were dragged into on the Championships page.
        rows = sorted(rows, key=lambda r: (_tier(r["tier"]), r["sort_order"] or 0, r["id"]))
        paint = series_colours(rows)
        for r in rows:
            col = paint[r["id"]]
            last = (r["name"] or "").split()[-1] if r["name"] else "?"
            out.append({
                "id": r["id"], "name": r["name"], "slug": slugs[r["id"]],
                "colour": col, "ink": ink_on(col),
                "code": last if len(last) <= 2 else "".join(w[0] for w in r["name"].split())[:3].upper(),
                "blurb": r["flavour_text"] or "",
                "car": car_picture(r),
                "tier": _tier(r["tier"]), "league": league_name(r["tier"]),
                "rules_text": r["rules_text"] or "",
                "seasons": _seasons_of(r["id"]),
            })
        return out
    return _memo("series", build)


def _seasons_of(cid):
    rows = db().execute("""
        SELECT s.id, s.season_number AS n, s.is_completed AS done, s.summary,
               y.name AS year, y.year_number AS yn, e.name AS era, e.id AS era_id,
               s.year_id, s.end_year_id, s.start_quarter AS sq, s.end_quarter AS eq,
               (SELECT COUNT(*) FROM race r
                 WHERE r.season_id = s.id AND r.is_cancelled = 0) AS rounds,
               (SELECT COUNT(*) FROM race r
                 WHERE r.season_id = s.id AND r.is_cancelled = 0
                   AND EXISTS (SELECT 1 FROM race_result rr WHERE rr.race_id = r.id)) AS run
        FROM season s JOIN era e ON e.id = s.era_id
        LEFT JOIN year y ON y.id = s.year_id
        WHERE e.championship_id = ? ORDER BY s.season_number""", (cid,)).fetchall()
    return [dict(r, done=bool(r["done"]), series_id=cid) for r in rows]


def _tier(tier):
    """A championship's league level, 1 to 5; one that is not a level
    counts as the third, as 1.6 counted it."""
    leagues = getattr(core, "LEAGUES", None) or {}
    return tier if tier in leagues else 3


def league_name(tier):
    """'Masterclass', 'Extra' ...: the name of a league level (app.LEAGUES).
    Its 1.6 colour is not used: a championship wears its own (PLAN.md 4.2)."""
    leagues = getattr(core, "LEAGUES", None) or {}
    return leagues.get(_tier(tier), ("",))[0]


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
                SELECT te.*, m.name AS maker, m.country AS maker_country FROM team_entry te
                LEFT JOIN manufacturer m ON m.id = te.manufacturer_id"""):
            e = {"id": r["id"], "franchise_id": r["franchise_id"],
                 "season_id": r["season_id"], "name": r["team_name"],
                 "entry_name": r["entry_name"],
                 "maker": r["maker"] if r["maker"] and r["maker"] != "Unspecified" else None,
                 "maker_id": r["manufacturer_id"], "maker_country": r["maker_country"],
                 "car": r["car_model"], "engine": r["engine_model"],
                 "recorded": r["wcc_position"], "logo": r["logo_image"],
                 "budget": r["current_budget"], "numbered": bool(r["numbered_seats"])}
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


SUBSTITUTION = "Substitution"


def seat_name(seat, numbered=False):
    """What a seat is called: Lead and Second, or #1 and #2 for a team whose
    two drivers are equal (team_entry.numbered_seats, Sam on stage 7); a
    place without a seat is a Reserve's."""
    if str(seat) in ("1", "2"):
        return "#%s" % seat if numbered else ("Lead" if str(seat) == "1" else "Second")
    return "Reserve"


def role_shown(role, seat, numbered=False):
    """A contract's role as a page shows it. A driver standing in for some
    rounds is a Substitution, whatever the seat; in a team of numbered seats
    a lead or a second is #1 or #2; any other role as it is stored."""
    r = (role or "").strip()
    if r.lower() == SUBSTITUTION.lower():
        return SUBSTITUTION
    if numbered and str(seat) in ("1", "2") and r in ("", "Lead", "Second"):
        return seat_name(seat, True)
    return r or seat_name(seat, numbered)


def lineups():
    """{team_entry id: [driver on its books, in seat order]} and the car
    number each driver carried, {(team_entry id, driver id): number}."""
    def build():
        seats, numbers = {}, {}
        for r in db().execute("""
                SELECT ct.team_entry_id AS te, ct.driver_id AS did, ct.race_number AS no,
                       ct.role, ct.priority_order AS seat, d.full_name AS name, d.nationality AS nat,
                       ct.first_round, ct.last_round
                FROM contract ct JOIN driver d ON d.id = ct.driver_id
                ORDER BY ct.team_entry_id, ct.priority_order, COALESCE(ct.first_round, 0), ct.id"""):
            seats.setdefault(r["te"], []).append(dict(r, rounds=rounds_words(r["first_round"], r["last_round"])))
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
    """One line per season: who took the two titles, and by how much. Built
    once a request: Home, a championship's banner, its row of champions and
    its timeline all read it."""
    return _memo(("roll", series["id"]), lambda: _roll_of_honour(series))


def _roll_of_honour(series):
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


# ---------------------------------------------------------------------------
#  One season (3.0, PLAN.md 4.4)
# ---------------------------------------------------------------------------
def season_view(series, n):
    """A season (PLAN.md 4.4), whole: the head and its figures, the results,
    the title fight with the tables after every round, the constructors, the
    grid with who arrived and who left, the awards, the stewards and the
    calendar. Its rows are 1.6's season board (app.season_board, one pass
    over the season's results) and the engine's standings: nothing here
    decides a place."""
    seasons = series["seasons"]
    i = next((k for k, s in enumerate(seasons) if s["n"] == n), None)
    if i is None:
        return None
    se = seasons[i]
    sid = se["id"]
    D, E = drivers(), entries()
    numbers = lineups()[1]
    board = core.season_board(sid)
    scheme = board["scheme"]
    d_rows, t_rows, _used, total = engine.compute_standings(sid)
    standing = {d["id"]: d for d in d_rows}

    by, per_race = {}, collections.defaultdict(list)
    for rr in db().execute("""
            SELECT rr.* FROM race_result rr JOIN race r ON r.id = rr.race_id
            WHERE r.season_id = ? ORDER BY rr.id""", (sid,)):
        by[(rr["driver_id"], rr["race_id"])] = rr
        per_race[rr["race_id"]].append(rr)

    def who(rr):
        return {"driver": D.get(rr["driver_id"]), "te": E.get(rr["team_entry_id"]),
                "no": numbers.get((rr["team_entry_id"], rr["driver_id"]))}

    # The calendar: a copy, since season_races is shared by the request.
    races = [dict(r) for r in season_races(sid)]
    for r in races:
        got = per_race.get(r["id"], [])
        r["run"] = bool(got)
        r["winners"] = [who(x) for x in got if x["status"] == "classified" and x["finish_position"] == 1]
        pole = [x for x in got if x["start_position"] == 1]
        lap = [x for x in got if x["fastest_lap"]]
        r["pole"] = who(pole[0]) if pole else None
        r["fl"] = who(lap[0]) if lap else None

    matrix = []
    for d in board["drivers"]:
        st = standing.get(d["id"])
        matrix.append({
            "id": d["id"], "name": d["name"], "nat": d["nat"],
            "rank": st["rank"] if st else None, "level": bool(st and st["level"]),
            "points": st["points"] if st else d["pts"], "fl_pts": d["fl_pts"],
            "pen": d["pen_live"], "pen_carried": d["pen_carried"],
            "te": E.get(d["te"]), "no": d["number"], "started": bool(d["starts"]),
            "cells": [_rcell(by.get((d["id"], r["id"])), scheme, r) for r in races]})

    placed = bool(board["scored"] or se["done"])
    stand = {t["id"]: t for t in t_rows}
    teams = []
    for t in board["teams"]:
        te = E.get(t["id"])
        if te is None:
            continue
        st = stand.get(t["id"])
        teams.append({
            "te": te, "rank": t["rank"] if placed else None,
            "points": st["points"] if st else None,
            "wins": st["wins"] if st else 0, "podiums": st["podiums"] if st else 0,
            "seats": [{"id": s["id"], "name": s["name"], "no": s["number"], "pts": s["pts"],
                       "started": bool(s["starts"])} for s in t["seats"]],
            "franchise": franchises().get(te["franchise_id"]),
            "flag": engine.record_flag("team_entry", te["id"], "points", "place", "wins", "podiums")})
    if not placed:
        teams.sort(key=lambda t: t["te"]["name"].lower())
    top = max([t["points"] or 0 for t in teams] or [0])

    line = roll_of_honour(series)[i]
    counted = [r for r in races if not r["cancelled"]]
    money = bool(core.money_on())
    makers = {t["te"]["maker_id"] for t in teams if t["te"]["maker_id"]}
    return {
        "season": se, "series": series, "line": line,
        "prev": seasons[i - 1] if i else None,
        "next": seasons[i + 1] if i + 1 < len(seasons) else None,
        "races": races, "counted": len(counted), "run": sum(1 for r in counted if r["run"]),
        "matrix": matrix, "teams": teams, "team_top": top, "placed": placed,
        "scheme": scheme, "fl_on": board["fl_on"], "pen_on": board["pen_on"],
        "fl_source": board["fl_source"],
        "has_fl": any(c.get("fl") for row in matrix for c in row["cells"]),
        "has_pen": any(c.get("pen") for row in matrix for c in row["cells"]),
        "fight": _title_fight(sid, races, teams, matrix),
        "grid": _grid(teams, money),
        "moves": _comings(series, i),
        "awards": _awards(board, se["done"]),
        "stewards": {k: board[k] for k in ("penalties", "threshold", "pen_rolling", "pen_from",
                                            "bans", "serving", "banned_racing", "pen_on")},
        "news": [p for p in _posts_all() if p["season"] and p["season"]["id"] == sid],
        "money": money,
        "figures": {"rounds": len(counted), "constructors": len(teams), "drivers": len(matrix),
                    "makers": len(makers),
                    "budget": sum(t["te"]["budget"] or 0 for t in teams) if money else None}}


def _rcell(rr, scheme, race):
    """One result as a cell of a season's results table (_cell), with what
    a hover says about it, and a mark where a penalty was given."""
    c = dict(_cell(rr, scheme))
    where = "Round %d%s" % (race["rnd"], ", %s" % race["circuit"] if race["circuit"] else "")
    if rr is None:
        c["title"] = where + (": cancelled" if race["cancelled"]
                              else ": did not start" if race["run"] else ": not run yet")
        return c
    said = {"dsq": "disqualified", "ret": "retired"}.get(c["k"], _ordinal(rr["finish_position"] or 0))
    bits = [said]
    if c.get("fl"):
        bits.append("fastest lap")
    c["pen"] = bool(rr["penalty_kind_id"] or (rr["penalty"] or "").strip() or rr["penalty_pts"])
    if c["pen"]:
        bits.append("penalty%s" % (" (%d points)" % rr["penalty_pts"] if rr["penalty_pts"] else ""))
    c["title"] = "%s: %s" % (where, ", ".join(bits))
    return c


def _title_fight(sid, races, teams, matrix):
    """The title fight (PLAN.md 4.4, item 3): the drivers' and the
    constructors' tables as they stood after every round that was run, and
    the points of the first six of the last of them as the lines of a
    chart. The handle of the chart picks a round; the tables beside it are
    the ones of that round. The table after the full distance is the final
    table: it carries the fastest-lap points that are on record only as
    season totals, and the constructors' order that is recorded (engine.
    constructor_ranks). None when no round has been run."""
    counted = [r for r in races if not r["cancelled"]]
    run = [r for r in counted if r["run"]]
    if not run:
        return None
    E = entries()
    numbers = lineups()[1]
    final = {t["te"]["id"]: t["rank"] for t in teams if t["rank"]}
    fl_on, _pen = engine.season_scoring(sid)
    on_record = bool(engine.fl_points_on_record(sid)) if fl_on else False
    steps, was_d, was_t, had = [], {}, {}, {}
    for k, r in enumerate(run):
        d_rows, t_rows, used, total = engine.compute_standings(sid, upto=counted.index(r) + 1)
        full = used == total
        if full and final:
            t_rows = sorted(t_rows, key=lambda t: final.get(t["id"], 10 ** 6))
            for t in t_rows:
                t["rank"] = final.get(t["id"], t["rank"])
        drows = [{"id": d["id"], "name": d["name"], "rank": d["rank"], "level": d["level"],
                  "points": d["points"], "wins": d["wins"], "te": E.get(d["te"]),
                  "no": numbers.get((d["te"], d["id"])),
                  "move": (was_d[d["id"]] - d["rank"]) if k and d["id"] in was_d else None,
                  "gained": d["points"] - had.get(d["id"], 0)} for d in d_rows]
        trows = [{"te": E.get(t["id"]), "rank": t["rank"], "points": t["points"], "wins": t["wins"],
                  "move": (was_t[t["id"]] - t["rank"]) if k and t["id"] in was_t else None}
                 for t in t_rows if E.get(t["id"])]
        steps.append({"k": k, "rnd": r["rnd"], "circuit": r["circuit"], "tag": r["tag"],
                      "full": full, "drivers": drows, "teams": trows})
        was_d = {d["id"]: d["rank"] for d in d_rows}
        was_t = {t["id"]: t["rank"] for t in t_rows}
        had = {d["id"]: d["points"] for d in d_rows}
    last = steps[-1]["drivers"]
    lines = []
    for row in last[:6]:
        pts = []
        for s in steps:
            hit = next((d for d in s["drivers"] if d["id"] == row["id"]), None)
            pts.append(hit["points"] if hit else 0)
        lines.append({"id": row["id"], "name": row["name"], "te": row["te"], "no": row["no"],
                      "pts": pts, "final": row["points"]})
    top = max([max(l["pts"]) for l in lines] or [1]) or 1
    w, h = 1000.0, 300.0
    step = w / (len(steps) - 1) if len(steps) > 1 else 0.0
    xs = [round(k * step, 1) for k in range(len(steps))]
    for l in lines:
        l["ys"] = [round(h - h * p / top, 1) for p in l["pts"]]
        l["path"] = " ".join("%.1f,%.1f" % (x, y) for x, y in zip(xs, l["ys"]))
    return {"steps": steps, "lines": lines, "xs": xs, "w": w, "h": h, "top": top,
            "short": on_record, "of": len(counted)}


def staff_by_entry():
    """{team_entry id: [the CEO and the Technical Director in post that
    season]}, by the appointments that cover it (app.staff_season_entries)."""
    def build():
        out, people = {}, _people()
        for pid in sorted(people):
            p = people[pid]
            for appt, s in core.staff_season_entries(pid):
                role = appt["role"] or p["role"]
                out.setdefault(s["te_id"], []).append({
                    "id": pid, "name": p["full_name"], "role": role_label(role),
                    "part": staff_part(role), "nat": p["nationality"]})
        for v in out.values():
            v.sort(key=lambda x: (x["role"] != "CEO", x["name"]))
        return out
    return _memo("staff_by_entry", build)


def _grid(teams, money):
    """The grid (PLAN.md 4.4, item 5, 1.6's "Entered teams"): every team of
    the season as a card, in its livery, with its badge, car, engine, the
    seats and who signed them, the lineage it is a season of, and who was
    in post. The budget only while the money rules are on."""
    seats = lineups()[0]
    staff = staff_by_entry()
    out = []
    for t in teams:
        te, fr = t["te"], t["franchise"] or {}
        signed = [{"id": c["did"], "name": c["name"], "no": c["no"], "nat": c["nat"],
                   "role": role_shown(c["role"], c["seat"], te.get("numbered")),
                   "rounds": c["rounds"]}
                  for c in seats.get(te["id"], [])]
        ids = {s["id"] for s in signed}
        signed += [{"id": s["id"], "name": s["name"], "no": s["no"], "nat": (drivers().get(s["id"]) or {}).get("nationality"),
                    "role": "Raced, no contract"} for s in t["seats"] if s["id"] not in ids]
        lineage = fr.get("original_name")
        out.append({"te": te, "rank": t["rank"], "seats": signed,
                    "lineage": lineage if lineage and lineage != te["name"] else None,
                    "country": fr.get("country"), "logo": _upload(te["logo"]) or _upload(fr.get("logo_image")),
                    "staff": staff.get(te["id"], []),
                    "budget": te["budget"] if money else None})
    return out


def _season_drivers(sid):
    """{driver id: team_entry id} of one season: the seat a driver was
    signed to, else the team the driver last raced for."""
    out = {}
    for r in db().execute("""
            SELECT rr.driver_id, rr.team_entry_id FROM race_result rr JOIN race r ON r.id = rr.race_id
            WHERE r.season_id = ? ORDER BY r.round_number, rr.id""", (sid,)):
        out[r["driver_id"]] = r["team_entry_id"]
    for c in db().execute("""
            SELECT ct.driver_id, ct.team_entry_id FROM contract ct
            JOIN team_entry te ON te.id = ct.team_entry_id
            WHERE te.season_id = ? ORDER BY ct.priority_order, ct.id""", (sid,)):
        out[c["driver_id"]] = c["team_entry_id"]
    return out


def _comings(series, i):
    """Who arrived and who left since the season before (PLAN.md 4.4, item
    5): constructors and drivers, the drivers who changed team, and the
    teams that raced under another name. None for a championship's first
    season."""
    seasons = series["seasons"]
    if i == 0:
        return None
    before, now = seasons[i - 1], seasons[i]
    D, E = drivers(), entries()
    numbers = lineups()[1]
    bf = {e["franchise_id"]: e for e in entries_by_season().get(before["id"], [])}
    nf = {e["franchise_id"]: e for e in entries_by_season().get(now["id"], [])}
    by_name = lambda e: e["name"].lower()
    bd, nd = _season_drivers(before["id"]), _season_drivers(now["id"])

    def row(did, te_id, **more):
        return dict({"driver": D.get(did), "te": E.get(te_id), "no": numbers.get((te_id, did))}, **more)

    def fid(te_id):
        return (E.get(te_id) or {}).get("franchise_id")

    by_driver = lambda r: ((r["driver"] or {}).get("full_name") or "").lower()
    return {
        "before": before,
        "teams_in": sorted((nf[f] for f in nf if f not in bf), key=by_name),
        "teams_out": sorted((bf[f] for f in bf if f not in nf), key=by_name),
        "renamed": sorted(({"was": bf[f], "now": nf[f]} for f in nf
                           if f in bf and bf[f]["name"] != nf[f]["name"]), key=lambda x: by_name(x["now"])),
        "drivers_in": sorted((row(d, nd[d]) for d in nd if d not in bd), key=by_driver),
        "drivers_out": sorted((row(d, bd[d]) for d in bd if d not in nd), key=by_driver),
        "moved": sorted((row(d, nd[d], was=E.get(bd[d])) for d in nd
                         if d in bd and fid(bd[d]) != fid(nd[d])), key=by_driver)}


def _awards(board, done):
    """1.6's four awards, read off the season board: the drivers' and the
    constructors' champion (or who leads), most wins, the fastest lapper."""
    E = entries()
    aw = board["awards"]

    def drv(r):
        return {"id": r["id"], "name": r["name"], "te": E.get(r["te"]), "no": r["number"],
                "pts": r["pts"], "wins": r["wins"], "fl": r["fl"]} if r else None

    team = aw["constructor"]
    return {"done": done, "champion": drv(aw["champion"]),
            "constructor": {"te": E.get(team["id"]), "pts": team["pts"]} if team and E.get(team["id"]) else None,
            "most_wins": drv(aw["most_wins"]), "wins_shared": aw["wins_shared"],
            "fastest": drv(aw["fastest_lapper"]), "fl_total": aw["fl_total"], "fl_shared": aw["fl_shared"],
            "fl_source": board["fl_source"]}


# ---------------------------------------------------------------------------
#  One round (3.0, PLAN.md 4.5)
# ---------------------------------------------------------------------------
def round_view(series, n, rnd):
    """A round (PLAN.md 4.5): the classification, the fastest lap, the
    penalties, and both tables as they stood after it, with how each place
    moved since the round before."""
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
    numbers = lineups()[1]
    scheme = engine.points_scheme(sid)
    fl_on, _pen = engine.season_scoring(sid)
    on_record = engine.fl_points_on_record(sid) if fl_on else {}
    rows = []
    for rr in db().execute("""
            SELECT rr.*, pk.name AS kind FROM race_result rr
            LEFT JOIN penalty_kind pk ON pk.id = rr.penalty_kind_id
            WHERE rr.race_id = ?""", (race["id"],)):
        ok = rr["status"] == "classified" and rr["finish_position"]
        pts = engine.points_for_position(rr["finish_position"], scheme) if ok else 0
        if ok and fl_on and not on_record and rr["fastest_lap"]:
            pts += 1
        note = (rr["penalty"] or "").strip()
        rows.append({"cell": _cell(rr, scheme), "pos": rr["finish_position"] if ok else None,
                     "status": rr["status"], "driver": D.get(rr["driver_id"]),
                     "te": E.get(rr["team_entry_id"]), "points": pts, "fl": bool(rr["fastest_lap"]),
                     "grid": rr["start_position"],
                     "no": numbers.get((rr["team_entry_id"], rr["driver_id"])),
                     "pen": bool(rr["penalty_kind_id"] or note or rr["penalty_pts"]),
                     "pen_name": rr["kind"] or note or "Penalty",
                     "pen_note": note if rr["kind"] else "", "pen_pts": rr["penalty_pts"] or 0})
    rows.sort(key=lambda r: (r["pos"] is None, r["pos"] or 0, r["status"] != "DNF",
                             (r["driver"] or {}).get("full_name", "")))
    counted = [r for r in races if not r["cancelled"]]
    upto = next((k + 1 for k, r in enumerate(counted) if r["id"] == race["id"]), None)
    after = _tables_after(sid, upto, len(counted)) if upto and rows else None
    lap = db().execute("""SELECT c.*, d.full_name AS record_by FROM circuit c
                          LEFT JOIN driver d ON d.id = c.lap_record_driver_id
                          WHERE c.id = ?""", (race["circuit_id"],)).fetchone()
    return {"season": sv, "race": race, "rows": rows, "after": after, "of": len(races),
            "circuit": dict(lap) if lap else None,
            "fastest": next((r for r in rows if r["fl"]), None),
            "fl_on": fl_on, "fl_totals": bool(on_record),
            "penalties": [r for r in rows if r["pen"]],
            "prev": races[i - 1] if i else None,
            "next": races[i + 1] if i + 1 < len(races) else None}


def _tables_after(sid, upto, total):
    """Both tables of a season as they stood after its first `upto` rounds,
    each place with how far it moved since the round before. After the
    full distance the constructors' order is the recorded one
    (engine.constructor_ranks), as on the season's own page."""
    E = entries()
    numbers = lineups()[1]
    d_rows, t_rows, _u, _t = engine.compute_standings(sid, upto=upto)
    if upto == total:
        ranks, _order = engine.constructor_ranks(sid)
        t_rows = sorted(t_rows, key=lambda t: ranks.get(t["id"], 10 ** 6))
        for t in t_rows:
            t["rank"] = ranks.get(t["id"], t["rank"])
    was_d, was_t = {}, {}
    if upto > 1:
        d0, t0, _u, _t = engine.compute_standings(sid, upto=upto - 1)
        was_d = {d["id"]: d["rank"] for d in d0}
        was_t = {t["id"]: t["rank"] for t in t0}
    return {
        "drivers": [{"id": d["id"], "name": d["name"], "rank": d["rank"], "level": d["level"],
                     "points": d["points"], "wins": d["wins"], "te": E.get(d["te"]),
                     "no": numbers.get((d["te"], d["id"])),
                     "move": was_d[d["id"]] - d["rank"] if d["id"] in was_d else None} for d in d_rows],
        "teams": [{"te": E.get(t["id"]), "rank": t["rank"], "points": t["points"], "wins": t["wins"],
                   "move": was_t[t["id"]] - t["rank"] if t["id"] in was_t else None}
                  for t in t_rows if E.get(t["id"])],
        "first": upto == 1, "full": upto == total}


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
    licence = []
    for r in engine.driver_slp_rows(did):
        if r["season_id"] in idx:
            licence.append(dict(r, series=idx[r["season_id"]][0], season=idx[r["season_id"]][1]))
    return {"driver": drv, "rows": rows, "totals": list(totals.values()),
            "licence": licence, "licence_total": sum(r["total"] for r in licence),
            "flag": engine.record_flag("driver", did, "wins", "podiums", "retirements",
                                       "fastest_laps", "super_wins", "licence"),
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
            "flag": engine.record_flag("team_entry", te["id"], "wins", "podiums", "points"),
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


def search_index(url_for):
    """Everything with a page of its own, for the search box. Small enough
    (a few hundred lines) to send whole and filter in the browser."""
    out = []
    series = all_series()
    for s in series:
        out.append({"k": "Championship", "n": s["name"], "s": s["league"],
                    "u": url_for("fw.series", slug=s["slug"])})
        for se in s["seasons"]:
            out.append({"k": "Season", "n": "%s season %d" % (s["name"], se["n"]),
                        "s": se["year"] or "",
                        "u": url_for("fw.season", slug=s["slug"], n=se["n"])})
    # A thing of the Paddock has one page, whatever series it raced in.
    for d in drivers().values():
        out.append({"k": "Driver", "n": d["full_name"], "s": (d["status"] or "").capitalize(),
                    "u": url_for("fw.driver", did=d["id"])})
    for f in franchises().values():
        out.append({"k": "Constructor", "n": f["original_name"], "s": (f["status"] or "").capitalize(),
                    "u": url_for("fw.constructor", fid=f["id"])})
    seen = set()
    for te in entries().values():
        key = (te["franchise_id"], te["name"])
        f = franchises().get(te["franchise_id"])
        if key in seen or f is None or te["name"] == f["original_name"]:
            continue
        seen.add(key)
        out.append({"k": "Constructor", "n": te["name"], "s": "now " + f["original_name"],
                    "u": url_for("fw.constructor", fid=f["id"])})
    for p in db().execute("SELECT id, full_name, role FROM staff"):
        out.append({"k": "Staff", "n": p["full_name"], "s": role_label(p["role"]),
                    "u": url_for("fw.person", part=staff_part(p["role"]), sid=p["id"])})
    for m in db().execute("SELECT id, name FROM manufacturer ORDER BY name"):
        out.append({"k": "Manufacturer", "n": m["name"], "s": "",
                    "u": url_for("fw.manufacturer", mid=m["id"])})
    for c in db().execute("SELECT id, name, gp_tag FROM circuit"):
        out.append({"k": "Circuit", "n": c["name"], "s": c["gp_tag"] or "",
                    "u": url_for("fw.circuit", cid=c["id"])})
    # A paper has a page of its own in the Newsroom (3.0, stage 5).
    for p in news_papers():
        out.append({"k": "Paper", "n": p["name"], "s": p["line"],
                    "u": url_for("fw.paper", pslug=p["slug"])})
    return out


# ---------------------------------------------------------------------------
#  Where an address without a series leads
# ---------------------------------------------------------------------------
def entry_address(te_id):
    """(series, franchise id) of one season entry, or (None, None)."""
    te = entries().get(te_id)
    if te is None or te["season_id"] not in season_index():
        return None, None
    return season_index()[te["season_id"]][0], te["franchise_id"]


def franchise_paint(fid):
    """The latest livery a constructor wore, in any series."""
    def build():
        idx, out = season_index(), {}
        for te in entries().values():
            if te["season_id"] not in idx:
                continue
            key = (idx[te["season_id"]][1]["yn"] or 0, te["id"])
            if te["franchise_id"] not in out or key > out[te["franchise_id"]][0]:
                out[te["franchise_id"]] = (key, te)
        return {k: v[1] for k, v in out.items()}
    return _memo("paint", build).get(fid)


# ---------------------------------------------------------------------------
#  Engine makers
# ---------------------------------------------------------------------------
def engines_view(series):
    """Every engine maker of a series: when it supplied, whom, and what its
    engines won. A maker powers teams; it does not race itself."""
    def build():
        T, by_season = _titles(), entries_by_season()
        makers = {}
        for se in series["seasons"]:
            d_rows, t_rows, _u, total = engine.compute_standings(se["id"])
            stand = {t["id"]: t for t in t_rows}
            ranks = T.get(se["id"], {}).get("trank", {}) if total else {}
            wcc = T.get(se["id"], {}).get("wcc")
            wdc_te = d_rows[0]["te"] if d_rows and se["done"] else None
            for te in by_season.get(se["id"], []):
                if not te["maker"]:
                    continue
                m = makers.setdefault(te["maker_id"], {
                    "id": te["maker_id"], "name": te["maker"], "country": te["maker_country"],
                    "seasons": {}, "teams": {}, "wins": 0, "podiums": 0, "titles": 0,
                    "driver_titles": 0, "supplied": 0, "first": se["n"], "last": se["n"]})
                st = stand.get(te["id"])
                m["seasons"].setdefault(se["n"], []).append({
                    "te": te, "rank": ranks.get(te["id"]), "champ": wcc == te["id"],
                    "points": st["points"] if st else None, "wins": st["wins"] if st else 0})
                m["teams"][te["franchise_id"]] = te
                m["supplied"] += 1
                m["wins"] += st["wins"] if st else 0
                m["podiums"] += st["podiums"] if st else 0
                m["titles"] += wcc == te["id"]
                m["driver_titles"] += wdc_te == te["id"]
                m["last"] = se["n"]
        for m in makers.values():
            m["teams"] = list(m["teams"].values())
        return makers
    return _memo(("engines", series["id"]), build)


# ---------------------------------------------------------------------------
#  Staff
# ---------------------------------------------------------------------------
ROLES = {"ceo": "CEO", "engineer": "Technical Director"}


def role_label(role):
    v = (role or "").strip()
    return ROLES.get(v.lower(), v.capitalize())


def _posts():
    """{staff id: [post]} with the year names resolved, oldest first."""
    def build():
        out = {}
        for r in db().execute("""
                SELECT a.*, f.original_name AS team, y1.name AS y_from, y2.name AS y_to,
                       y1.year_number AS yn
                FROM appointment a JOIN franchise f ON f.id = a.franchise_id
                LEFT JOIN year y1 ON y1.id = a.start_year_id
                LEFT JOIN year y2 ON y2.id = a.end_year_id
                ORDER BY y1.year_number, a.start_quarter, a.id"""):
            out.setdefault(r["staff_id"], []).append(dict(
                r, role=role_label(r["role"]), paint=franchise_paint(r["franchise_id"])))
        return out
    return _memo("posts", build)


def staff_view(sid):
    p = db().execute("SELECT * FROM staff WHERE id = ?", (sid,)).fetchone()
    if p is None:
        return None
    E, T, idx = entries(), _titles(), season_index()
    rows = []
    for _appt, s in core.staff_season_entries(sid):
        te = E.get(s["te_id"])
        if te is None or s["id"] not in idx:
            continue
        series, se = idx[s["id"]]
        wcc, wdc = engine.team_entry_titles(te["id"], s["id"]) if se["done"] else (False, False)
        st = engine.team_entry_stats(te["id"])
        rows.append({"series": series, "season": se, "te": te,
                     "rank": T.get(s["id"], {}).get("trank", {}).get(te["id"]),
                     "champ": wcc, "wdc": wdc, "wins": st["wins"], "podiums": st["podiums"]})
    rows.sort(key=lambda r: (r["season"]["yn"] or 0, r["series"]["id"], r["season"]["n"]))
    return {"p": dict(p), "role": role_label(p["role"]), "posts": _posts().get(sid, []),
            "record": core.staff_record(sid), "tier": core.staff_tier(p)[0], "rows": rows,
            "founded": franchises().get(p["founded_franchise_id"])}


# ---------------------------------------------------------------------------
#  Eras, rules and the car
# ---------------------------------------------------------------------------
def eras_view(series):
    """The eras of a series, each with its car, its scoring and its rules,
    and what any of its seasons changed for itself. Built once a request."""
    return _memo(("eras", series["id"]), lambda: _eras_view(series))


def _eras_view(series):
    out = []
    for e in db().execute(
            "SELECT era.*, y.year_number AS start_no FROM era "
            "LEFT JOIN year y ON y.id = era.start_year_id "
            "WHERE era.championship_id = ?", (series["id"],)):
        seasons = [se for se in series["seasons"] if se["era_id"] == e["id"]]
        spec = [(label, e[col]) for col, label, _ph, _t in core.SPEC_FIELDS
                if col in e.keys() and e[col] not in (None, "")]
        rules = [{"name": r["rule"]["name"], "value": r["value"]}
                 for r in core.rule_rows(era_id=e["id"]) if r["value"] not in (None, "")]
        scheme = engine._parse_scheme(e["points_scheme"]) or engine._parse_scheme(engine.DEFAULT_POINTS_SCHEME)
        changes = []
        for se in seasons:
            diff = [(r["rule"]["name"], r["own"]) for r in core.rule_rows(era_id=e["id"], season_id=se["id"])
                    if r["custom"]]
            own_scheme = engine.points_scheme(se["id"])
            if own_scheme != scheme:
                diff.append(("Points", ", ".join(str(x) for x in own_scheme)))
            if diff:
                changes.append({"season": se, "rules": diff})
        out.append({"era": dict(e), "seasons": seasons, "spec": spec, "rules": rules,
                    "scheme": scheme, "changes": changes,
                    "first": seasons[0]["n"] if seasons else None,
                    "last": seasons[-1]["n"] if seasons else None})
    # In the order they began: by the year an era says it starts in, else
    # by the year of its first season. An era with neither goes last.
    def began(x):
        no = x["era"]["start_no"]
        if no is None and x["seasons"]:
            no = x["seasons"][0]["yn"]
        return (no is None, no or 0, x["first"] or 0, x["era"]["id"])
    out.sort(key=began)
    return out


# The rules a season's scoring block says, not again in its list of rules.
SCORING_KEYS = ("fl_points", "penalty_points", "penalty_threshold", "super_win")


def season_rules(se):
    """A season's car and rules as they stand (PLAN.md 4.4, item 8): how it
    scores, its car and its rules, each its era's unless the season changed
    it for itself, which is marked. Every rule and every line of the car is
    listed, set or not, so every season has the same list."""
    srow = db().execute("SELECT * FROM season WHERE id = ?", (se["id"],)).fetchone()
    erow = db().execute("SELECT * FROM era WHERE id = ?", (se["era_id"],)).fetchone()
    if srow is None:
        return {"scoring": [], "spec": [], "rules": [], "notes": ""}
    sid = se["id"]
    spec = [{"label": label, "value": value if value not in (None, "") else None,
             "own": not from_era and value not in (None, "")}
            for _col, label, value, from_era in core.season_spec(srow, erow)]
    rows = core.rule_rows(era_id=se["era_id"], season_id=sid)
    own = {r["rule"]["rule_key"]: r["custom"] for r in rows}
    for r in rows:
        if r.get("threshold"):
            own["penalty_threshold"] = r["threshold"]["custom"]
    rules = [{"name": r["rule"]["name"], "value": r["value"], "own": r["custom"],
              "about": r["rule"]["description"] or ""}
             for r in rows if r["rule"]["rule_key"] not in SCORING_KEYS]
    fl_on, pen_on = engine.season_scoring(sid)
    totals = fl_on and bool(engine.fl_points_on_record(sid))
    threshold = engine.penalty_threshold(sid)
    scheme = engine.points_scheme(sid)
    scoring = [
        {"name": "Points for places", "value": ", ".join(str(p) for p in scheme),
         "own": bool(srow["points_scheme"])},
        {"name": "Fastest lap", "own": own.get("fl_points", False),
         "value": ("A point, on record as season totals" if totals else "A point") if fl_on else "No point"},
        {"name": "Penalty points", "own": own.get("penalty_points", False),
         "value": ("Counted, each for a year" if engine.penalties_last_a_year(sid) else "Counted")
         if pen_on else "Not counted"},
        {"name": "Ban threshold", "own": own.get("penalty_threshold", False),
         "value": "%d penalty points" % threshold if threshold else None},
        {"name": "Super win", "own": own.get("super_win", False), "value": engine.super_win_label(sid)},
    ]
    return {"scoring": scoring, "spec": spec, "rules": rules, "notes": (srow["extra_rules"] or "").strip()}


# ---------------------------------------------------------------------------
#  The timeline (3.0, PLAN.md 4.8)
# ---------------------------------------------------------------------------
ZOOMS = ("overview", "seasons")


def timeline_view(pick=None):
    """The timeline at its full size (PLAN.md 4.8): every year of the world
    across, one lane for each championship (only the switch's, when one is
    chosen). The same piece as the slim strip on Home (timeline_strip), with
    what the page adds: each season's champions and overview, each lane's
    era key, and 1.6's figures."""
    st = timeline_strip()
    lanes = [lane for lane in st["lanes"] if not pick or lane["series"]["slug"] == pick]
    for lane in lanes:
        s = lane["series"]
        roll = {line["season"]["id"]: line for line in roll_of_honour(s)}
        for b in lane["blocks"]:
            b["line"] = roll.get(b["season"]["id"])
        lane["overviews"] = season_overviews(s)
        lane["running"] = running_season(s)
        placed = {b["season"]["id"] for b in lane["blocks"]}
        lane["unplaced"] = [se for se in s["seasons"] if se["id"] not in placed]
    shown = [lane["series"] for lane in lanes]
    st.update(lanes=lanes, figures={
        "years": len(st["years"]), "championships": len(shown),
        "seasons": sum(len(s["seasons"]) for s in shown),
        "eras": sum(len(eras_view(s)) for s in shown),
        "running": sum(1 for s in shown for se in s["seasons"] if not se["done"]),
        "longest": max([len(s["seasons"]) for s in shown] or [0])})
    return st


# ---------------------------------------------------------------------------
#  Two drivers, or two constructors, side by side (PLAN.md 4.12)
# ---------------------------------------------------------------------------
# 2.0's page, inside one series. 3.0 (stage 8): the series switch narrows it
# like the rest of the world, and with All it sets the two careers side by
# side across every championship. The figures are each championship's grid
# (driver_grid, constructor_grid), added up, so they cannot disagree with it.
# (key, label, which side leads: "more", "less", or None for a figure where
# more is neither better nor worse). Best finish is a place: the lower leads.
# Super wins, fastest laps, best finish and retirements come from the
# Paddock's own count (paddock_drivers, championship_view), Sam's yes of
# 2026-12-06.
COMPARE_FIGURES = {
    "drivers": (("titles", "Titles", "more"), ("wins", "Wins", "more"),
                ("podiums", "Podiums", "more"), ("super", "Super wins", "more"),
                ("fl", "Fastest laps", "more"), ("best", "Best finish", "less"),
                ("dnf", "Retirements", None), ("starts", "Starts", "more"),
                ("seasons", "Seasons", "more"), ("points", "Points", "more")),
    "constructors": (("titles", "Titles", "more"), ("wins", "Wins", "more"),
                     ("podiums", "Podiums", "more"), ("super", "Super wins", "more"),
                     ("seasons", "Seasons", "more"), ("points", "Points", "more"),
                     ("crowns", "Crown Championships", "more")),
}
# The figures read from the grids; the rest are added after.
_GRID_FIGURES = ("titles", "wins", "podiums", "starts", "seasons", "points", "crowns")


def compare_view(series, kind, a, b):
    """Two drivers (or two constructors) of the championship on the switch,
    or of any championship with All (series None): who can be picked, the
    figures of each, the seasons both finished, and for drivers how often
    each finished ahead in the rounds both raced."""
    grid = constructor_grid if kind == "constructors" else driver_grid
    keys = [k for k, _label, _lead in COMPARE_FIGURES[kind] if k in _GRID_FIGURES]
    shown = _picked(series)
    rows = {}
    for s in shown:
        for r in grid(s, "name"):
            if not r["seasons"]:
                continue
            row = rows.setdefault(r["id"], dict({k: 0 for k in keys}, id=r["id"], name=r["name"],
                                                cells={}, series=[]))
            for k in keys:
                row[k] += r.get(k) or 0
            row["series"].append(s)
            for n, c in r["cells"].items():
                row["cells"][(s["id"], n)] = c
    picks = sorted(rows.values(), key=lambda r: r["name"].lower())
    A, B = rows.get(a), rows.get(b)
    out = {"kind": kind, "figures": COMPARE_FIGURES[kind], "picks": picks, "a": A, "b": B,
           "shared": [], "h2h": None, "every": series is None}
    if not (A and B) or A is B:
        return out
    _compare_extras(series, kind, (A, B))
    order = {s["id"]: i for i, s in enumerate(shown)}
    for s in shown:
        for se in s["seasons"]:
            ca, cb = A["cells"].get((s["id"], se["n"])), B["cells"].get((s["id"], se["n"]))
            if ca and cb and ca["rank"] and cb["rank"]:
                out["shared"].append({"series": s, "season": se, "a": ca, "b": cb})
    # The seasons in the order they were raced: by year, then championship.
    out["shared"].sort(key=lambda x: (x["season"]["yn"] or 0, order[x["series"]["id"]], x["season"]["n"]))
    if kind == "drivers" and out["shared"]:
        ahead = {"a": 0, "b": 0, "races": 0}
        sids = [x["season"]["id"] for x in out["shared"]]
        marks = ",".join("?" * len(sids))
        per = {}
        for rr in db().execute(f"""
                SELECT rr.race_id, rr.driver_id, rr.finish_position AS pos, rr.status
                FROM race_result rr JOIN race r ON r.id = rr.race_id
                WHERE r.season_id IN ({marks}) AND rr.driver_id IN (?, ?)""", sids + [a, b]):
            per.setdefault(rr["race_id"], {})[rr["driver_id"]] = rr
        for both in per.values():
            if a in both and b in both:
                ahead["races"] += 1
                pa = both[a]["pos"] if both[a]["status"] == "classified" else None
                pb = both[b]["pos"] if both[b]["status"] == "classified" else None
                if pa and (not pb or pa < pb):
                    ahead["a"] += 1
                elif pb and (not pa or pb < pa):
                    ahead["b"] += 1
        out["h2h"] = ahead
    return out


def _compare_extras(series, kind, pair):
    """Super wins, and for a driver fastest laps, best finish and
    retirements, as the Paddock counts them over the same championships.
    `unsure` says in how many seasons a count could not be made: their rounds
    record no fastest lap (Sam, 2026-12-05: the count says so and fills in as
    laps are entered)."""
    if kind == "drivers":
        found = {r["id"]: r for r in paddock_drivers(series)}
        for row in pair:
            p = found.get(row["id"])
            f = p["f"] if p else {}
            row.update(super=f.get("super") or 0, fl=f.get("fl") or 0, dnf=f.get("dnf") or 0,
                       best=p["best"] if p else None, best_n=p["best_n"] if p else 0,
                       unsure={"super": p["unknown"] if p else 0, "fl": p["fl_unknown"] if p else 0})
        return
    for row in pair:
        row.update(super=0, unsure={"super": 0})
        for s in _picked(series):
            for r in _cv(s)["constructors"]:
                if r["id"] == row["id"]:
                    row["super"] += r["x"]["super"]
                    row["unsure"]["super"] += r["x"]["unknown"]


def compared_in(series, kind, ident):
    """Whether a driver (or constructor) has a season in this championship:
    the way from their page to Compare keeps the switch where it holds them."""
    grid = constructor_grid if kind == "constructors" else driver_grid
    return any(r["id"] == ident and r["seasons"] for r in grid(series, "name"))


# ---------------------------------------------------------------------------
#  The words
# ---------------------------------------------------------------------------
GLOSSARY = [
    ("The shape of time", [
        ("Year", "The top-level unit of time, divided into quarters Q1 to Q4. "
                 "Everything is dated by year and quarter."),
        ("Series", "A championship with its own rules and a league level: Formula X, Formula S. "
                   "The series switch narrows a list, the timeline, the hall of fame and the "
                   "newsroom to one of them, or shows them all."),
        ("League", "The level a championship races at, Masterclass down to Experimental "
                   "(Masterclass, Professional, Extra, 4th League, Experimental). The level sets "
                   "a championship's champion points and prize money."),
        ("Era", "A preset inside one series: the car, the points scoring and the rules its "
                "seasons play by. It has no dates of its own; it runs from its first season "
                "to its last. Eras band the timeline."),
        ("Season", "One year of a series. It belongs to an era and plays by its preset, except "
                   "for anything it changes for itself."),
        ("Round", "One race in a season's calendar. A round with no result has not been run yet."),
        ("Freeroam", "A round's weather when it was not preset: the conditions were left to run free."),
    ]),
    ("Who races", [
        ("Constructor (lineage)", "The permanent identity of a team, across every rename and both "
            "series. A constructor's totals belong to it, and it is one row of the Constructors "
            "list. Called a lineage because it survives its own names."),
        ("Team entry", "One run of seasons a lineage raced under a single name. Alpine and Renault "
            "Sport are two entries of one lineage. It has no page of its own: it shows on its "
            "lineage's page as a name with its seasons."),
        ("Season entry", "One season of a lineage, carrying that season's livery, engine maker, car "
            "and line-up. Changing engine supplier between seasons makes a new season entry."),
        ("Livery", "The colours a team wore in one season. A cell of a grid, a name plate and a "
            "number plate are painted in it."),
        ("Manufacturer", "The engine supplier. A manufacturer powers teams; it does not enter "
            "a series itself."),
        ("Succession", "One lineage taking over another's garage, where the successor starts its "
            "own record. On the Constructors list the successor sits straight under the team "
            "it took over. Not the same as a rename."),
        ("Driver contract", "One driver at one season entry: the seat, the role, the race "
            "number and the salary for that season, and the rounds it covers: all of them, "
            "unless it names a first or a last."),
        ("CEO", "The person at the head of a team."),
        ("Technical Director", "The main technical role of a team. An engineer is someone else."),
    ]),
    ("Seats", [
        ("Lead and Second", "The two seats of a team's cars in a season. A driver signed without "
            "a seat is a reserve."),
        ("#1 and #2", "The two seats of a team whose drivers are equal, named that way for one "
            "season in place of Lead and Second."),
        ("Cars per team", "How many drivers of one team race in one round: two, unless an era "
            "or a season says otherwise."),
        ("Substitution", "A driver standing in for a team's regular driver for some rounds. The "
            "seat says Substitution in place of its name."),
    ]),
    ("How results are counted", [
        ("Classified", "A result that counts: the car finished. Ret is a retirement and DSQ a "
            "disqualification; neither scores."),
        ("Drivers' champion (WDC)", "The driver who finished a season top of the points."),
        ("Constructors' champion (WCC)", "The season entry that finished top. Where the source "
            "documents record a final position, that record is the truth and the app follows it."),
        ("Crown Championship", "Both titles in one season: the drivers' champion raced for the "
            "team that also won the constructors'. The full name is the term; \"crown\" alone "
            "never means a single title. In the Career view of the Constructors list it is the "
            "champion's mark with a second ring."),
        ("Countback", "How drivers level on points are told apart: most wins, then most second "
            "places, then most thirds, and so on. Level on everything, they share the place."),
        ("Dead heat", "Two drivers sharing a win. One round on record is one."),
        ("Super win", "A win taken with the fastest lap of the race, unless the season says "
            "otherwise: its rule can make it a win from pole, or a win from pole with the "
            "fastest lap. A super win pays more licence points than a win."),
        ("Penalty points", "A tally kept against a driver, apart from championship points, "
            "which it never touches. Reach the season's ban threshold and the driver finishes "
            "the season but misses the next one of that championship, and one more for each "
            "further threshold reached before the season ends: with a threshold of 5, ten "
            "points is two seasons out. Ordinarily a season counts its own and everybody "
            "starts the next on nothing; in an era whose points last a year, each one counts "
            "for a year from the round it was earned in, through that same round of the next "
            "season, so a driver can reach the threshold sooner. There, reaching it wipes the "
            "driver's points when that season ends, so none of them is carried into the next."),
        ("Podium", "A finish in the top three."),
        ("Licence points (SLP)", "Super Licence points, earned per result and for a season's final "
            "place, adding up over a career. The app counts them; they gate nothing."),
        ("Prestige", "A standing worked out for a staff member from the titles, wins and seasons "
            "of the teams they ran."),
        ("Your own record", "The figures kept by hand in the old spreadsheets, held beside the "
            "count of the results. Where the two differ the page shows the count and marks it."),
    ]),
]


# ---------------------------------------------------------------------------
# The Workshop reads the same lookups the reading pages do.
# ---------------------------------------------------------------------------
def entries_of(fid):
    """A constructor's season entries, oldest first, each with the series
    and the season it raced in."""
    idx, out = season_index(), []
    for te in entries().values():
        if te["franchise_id"] == fid and te["season_id"] in idx:
            series, season = idx[te["season_id"]]
            out.append({"te": te, "series": series, "season": season})
    out.sort(key=lambda r: (r["season"]["yn"] or 0, r["series"]["name"], r["season"]["n"]))
    return out


def season_label(sid):
    """'Formula X, season 4' for a season id; '' when it is unknown."""
    hit = season_index().get(sid)
    return "%s, season %d" % (hit[0]["name"], hit[1]["n"]) if hit else ""


def extra_figures(kind, ident):
    """Fastest laps and super wins of a driver or a constructor, counted by
    the code Compare has always used. `unknown` is the number of seasons a
    super win could not be counted in (their rounds record no fastest lap),
    so the total can say it is not the whole of it."""
    if core is None:
        return None
    rows = (core._compare_drivers if kind == "driver" else core._compare_constructors)([ident])
    if not rows or not rows[0]["races"]:
        return None
    e = rows[0]
    return {"fl": e["fl"], "supers": e["supers"], "unknown": e["supers_unknown"],
            "one_two": e.get("one_two", 0)}


def season_notes(sid):
    """What a reader should know about the figures of one season: where its
    fastest-lap points come from, and where a record of the user's own
    contradicts the count."""
    out = {"fl_totals": bool(engine.season_scoring(sid)[0] and engine.fl_points_on_record(sid)),
           "differs": [c["text"] for c in engine.contradictions()
                       if c["kind"] == "season" and c.get("season_id") == sid]}
    return out if out["fl_totals"] or out["differs"] else None


def last_year_label():
    """The number of the last year on the timeline, as it is read (Year 0 is
    the first), or None when there is no year yet."""
    row = db().execute("SELECT MAX(year_number) AS n FROM year").fetchone()
    return core.year_label(row["n"]) if row and row["n"] is not None and core else None


def lineup_of(tid):
    """The contracts of one season entry, seats first."""
    return db().execute("""
        SELECT c.id, c.driver_id, c.role, c.priority_order,
               COALESCE(c.race_number, d.preferred_number) AS race_number, d.full_name
        FROM contract c JOIN driver d ON d.id = c.driver_id
        WHERE c.team_entry_id = ?
        ORDER BY (c.priority_order IS NULL), c.priority_order, d.full_name""", (tid,)).fetchall()


def sponsors_of(tid):
    return db().execute("SELECT * FROM sponsor WHERE team_entry_id = ? ORDER BY id", (tid,)).fetchall()


def paper_choices():
    """Every paper as (id, name), in its own order."""
    return [(r["id"], r["name"]) for r in db().execute(
        "SELECT id, name FROM news_channel ORDER BY sort_order, name")]



# ---------------------------------------------------------------------------
#  3.0, stage 1: the front (PLAN.md sections 3 and 4.1 to 4.3)
# ---------------------------------------------------------------------------
# The logic of the 1.6 pages Sam wanted back is restored here from the
# project's history (1.6 is commit d4bb0d0): its home page (`index`), its
# Championships page (`list_championships`) and its championship hub
# (`championship_hub`). Places, points and titles still come from the
# lookups above, so the new tables cannot disagree with the rest.

# Eras are told apart by colour on the timeline (PLAN.md 4.8), in the order
# they began within their championship. 1.6's run (app.ERA_PALETTE: cool
# early, hot late, which Formula X's generations follow), with its purple
# taken out: no purple (the user, 2026-11-30).
ERA_COLOURS = ("#4fc3f7", "#a3e635", "#f87171", "#ffd166", "#ff8a2b", "#e5322d",
               "#2dd4bf", "#94a3b8")


def era_colours(series):
    """{era id: colour} for the eras of one championship."""
    return {e["era"]["id"]: ERA_COLOURS[i % len(ERA_COLOURS)]
            for i, e in enumerate(eras_view(series))}


def champ_figures(series):
    """The six figures of a championship, by 1.6's one select for them
    (app.CHAMP_SQL): seasons, eras, constructors, drivers, races raced,
    circuits, and how many of its seasons are running."""
    def build():
        return {r["id"]: dict(r) for r in db().execute(core.CHAMP_SQL)}
    return _memo("champ_figures", build).get(series["id"], {})


def running_season(series):
    """The season of a championship that is running, the latest if more
    than one is, or None."""
    return next((se for se in reversed(series["seasons"]) if not se["done"]), None)


def champ_card(series):
    """What a championship's card says, on Home and on Championships."""
    done = [r for r in roll_of_honour(series) if r["wdc"]]
    return {"series": series, "figures": champ_figures(series),
            "reigning": done[-1] if done else None, "running": running_season(series)}


def world_counts():
    """The figures of the whole world: the five under the wordmark (1.6's
    hero_counts) and the tiles of Home (1.6's dashboard counts)."""
    out = dict(core.hero_counts(db()))
    q = lambda sql, *args: db().execute(sql, args).fetchone()[0]
    now = db().execute("SELECT id, year_number FROM year ORDER BY year_number DESC, id DESC LIMIT 1").fetchone()
    out.update({
        "constructors": out.pop("franchises"),
        "rounds": q("SELECT COUNT(*) FROM race WHERE is_cancelled = 0"),
        "rounds_year": q("SELECT COUNT(*) FROM race r JOIN season s ON s.id = r.season_id "
                         "WHERE s.year_id = ? AND r.is_cancelled = 0", now["id"] if now else -1),
        "year": core.year_label(now["year_number"]) if now else None,
    })
    return out


def _years():
    return _memo("years", lambda: [dict(r) for r in db().execute(
        "SELECT id, name, year_number AS yn FROM year ORDER BY year_number, id")])


def season_span(se, yidx):
    """(start, end) of a season in years from the first year, by its
    quarters: a season from Q3 of the fifth year sits at 4.5. 1.6's
    timeline_model placed them so. None for a season with no year."""
    if se["year_id"] not in yidx:
        return None
    a = yidx[se["year_id"]] + ((se["sq"] or 1) - 1) / 4.0
    ey = se["end_year_id"] if se["end_year_id"] in yidx else se["year_id"]
    b = yidx[ey] + (se["eq"] or 4) / 4.0
    return a, max(b, a + 0.25)


def _era_runs(placed, colours, era_names):
    """Seasons in time order, joined where the era does not change: the
    bar of one championship split by era."""
    runs = []
    for se, (a, b) in placed:
        last = runs[-1] if runs else None
        if last and last["era_id"] == se["era_id"] and a - last["b"] < 0.01:
            last["b"] = max(last["b"], b)
            last["last"] = se["n"]
        else:
            runs.append({"era_id": se["era_id"], "name": era_names.get(se["era_id"], se["era"]),
                         "colour": colours.get(se["era_id"], NO_COLOUR), "a": a, "b": b,
                         "first": se["n"], "last": se["n"]})
    return runs


def timeline_strip(only=None):
    """The timeline at its slim size (PLAN.md 4.8, "one piece, three sizes").

    Years across. Without `only`, every championship is one bar split by
    era (Home). With `only`, one championship's years, every season a
    block in its era's colour (a championship's page). Positions are
    percentages of the years shown."""
    years = _years()
    yidx = {y["id"]: i for i, y in enumerate(years)}
    lanes, lo, hi = [], None, None
    for s in ([only] if only else all_series()):
        colours = era_colours(s)
        names = {e["era"]["id"]: e["era"]["name"] for e in eras_view(s)}
        placed = sorted(((se, season_span(se, yidx)) for se in s["seasons"]),
                        key=lambda x: x[1][0] if x[1] else 0)
        placed = [(se, sp) for se, sp in placed if sp]
        for _se, (a, b) in placed:
            lo = a if lo is None else min(lo, a)
            hi = b if hi is None else max(hi, b)
        legend = [{"id": e["era"]["id"], "name": e["era"]["name"], "colour": colours[e["era"]["id"]],
                   "first": e["first"], "last": e["last"]} for e in eras_view(s)]
        lanes.append({"series": s, "placed": placed, "runs": _era_runs(placed, colours, names),
                      "legend": legend, "colours": colours})
    first = int(lo) if (only and lo is not None) else 0
    last = (int(hi - 0.001) if (only and hi is not None) else len(years) - 1)
    shown = years[first:last + 1] if years else []
    n = max(len(shown), 1)

    def pos(a, b):
        return {"left": round((a - first) / n * 100, 3), "width": round((b - a) / n * 100, 3)}

    for lane in lanes:
        colours = lane.pop("colours")
        lane["runs"] = [dict(r, ink=ink_on(r["colour"]), **pos(r["a"], r["b"])) for r in lane["runs"]]
        # Seasons that share the same stretch of time (no quarters stored,
        # two in one year) share its width, in their order, rather than
        # lying on top of each other.
        placed = lane.pop("placed")
        same = collections.Counter(sp for _se, sp in placed)
        seen = collections.Counter()
        blocks = []
        for se, (a, b) in placed:
            k, i = same[(a, b)], seen[(a, b)]
            seen[(a, b)] += 1
            part = (b - a) / k
            blocks.append(dict(pos(a + i * part, a + (i + 1) * part), season=se,
                               colour=colours.get(se["era_id"], NO_COLOUR),
                               ink=ink_on(colours.get(se["era_id"], NO_COLOUR))))
        lane["blocks"] = blocks
    now = len(years) - 1 - first
    return {"years": [dict(y, label=core.year_label(y["yn"]) if core else y["yn"]) for y in shown],
            "lanes": lanes, "now": now if 0 <= now < n else None,
            "now_left": round(now / n * 100, 3) if 0 <= now < n else None, "n": n}


def season_overviews(series):
    """{season id: what a click on its block opens}: the champions, the
    top three of the drivers and of the constructors (1.6's two podiums),
    the rounds, the headline posts filed under it, and the way to the
    season (PLAN.md 4.8, item 3, after 1.6's timeline)."""
    def build():
        return _season_overviews(series)
    return _memo(("overviews", series["id"]), build)


def _season_overviews(series):
    D, E = drivers(), entries()
    numbers = lineups()[1]
    posts = {}
    for r in db().execute("""
            SELECT n.season_id, n.description, ch.name AS paper, ch.color AS paper_colour
            FROM news_log n JOIN season s ON s.id = n.season_id JOIN era e ON e.id = s.era_id
            LEFT JOIN news_channel ch ON ch.id = n.channel_id
            WHERE e.championship_id = ? ORDER BY n.id DESC""", (series["id"],)):
        if core.is_headline(r["description"]) and len(posts.setdefault(r["season_id"], [])) < 3:
            posts[r["season_id"]].append(dict(r, paper_colour=colour(r["paper_colour"])))
    out = {}
    for line in roll_of_honour(series):
        se = line["season"]
        d_rows = engine.compute_standings(se["id"])[0]
        t_rows = engine.compute_standings(se["id"])[1]
        top = [{"driver": D.get(d["id"]), "te": E.get(d["te"]), "points": d["points"],
                "rank": d["rank"], "no": numbers.get((d["te"], d["id"]))} for d in d_rows[:3]]
        # The constructors in the order every page gives them, the recorded
        # one where there is one (engine.constructor_ranks).
        pts = {t["id"]: t["points"] for t in t_rows}
        ranks, order = engine.constructor_ranks(se["id"], t_rows) if t_rows else ({}, [])
        teams = [{"te": E.get(te_id), "rank": ranks[te_id], "points": pts.get(te_id)}
                 for te_id in order[:3] if E.get(te_id)]
        out[se["id"]] = {"line": line, "top": top, "teams": teams, "posts": posts.get(se["id"], [])}
    return out


def coming_up():
    """The next unraced round of every running season, and the running
    seasons themselves with their teams and rounds done (1.6's "Coming up"
    and "Live sessions"). "Next" is the lowest round with no result."""
    order = {s["id"]: i for i, s in enumerate(all_series())}
    by_id = {s["id"]: s for s in all_series()}
    nxt = []
    for r in db().execute("""
            SELECT race.id, race.round_number AS rnd, race.laps_count AS laps,
                   race.weather_tag AS weather, race.time_of_day AS tod,
                   circuit.id AS circuit_id, circuit.name AS circuit, circuit.gp_tag AS tag,
                   circuit.length_km AS km, circuit.layout_image AS layout,
                   circuit.complexity_score AS complexity, circuit.difficulty_score AS difficulty,
                   season.id AS sid, era.championship_id AS cid
            FROM race
            JOIN season ON season.id = race.season_id
            JOIN era ON era.id = season.era_id
            JOIN circuit ON circuit.id = race.circuit_id
            WHERE season.is_completed = 0 AND race.is_cancelled = 0
              AND NOT EXISTS (SELECT 1 FROM race_result rr WHERE rr.race_id = race.id)
              AND race.round_number = (
                  SELECT MIN(r3.round_number) FROM race r3
                  WHERE r3.season_id = season.id AND r3.is_cancelled = 0
                    AND NOT EXISTS (SELECT 1 FROM race_result rr2 WHERE rr2.race_id = r3.id))"""):
        s = by_id.get(r["cid"])
        se = next((x for x in s["seasons"] if x["id"] == r["sid"]), None) if s else None
        if se is None:
            continue
        nxt.append(dict(r, series=s, season=se, weather=weather_label(r["weather"]),
                        tod=(r["tod"] or "").strip().capitalize(),
                        complexity_label=core.COMPLEXITY_LABELS.get(r["complexity"], ""),
                        difficulty_label=core.DIFFICULTY_LABELS.get(r["difficulty"], "")))
    nxt.sort(key=lambda r: order.get(r["series"]["id"], 99))
    running = []
    for s in all_series():
        for se in s["seasons"]:
            if not se["done"]:
                running.append({"series": s, "season": se,
                                "teams": len(entries_by_season().get(se["id"], []))})
    return {"next": nxt, "running": running,
            "no_calendar": [r for r in running if not r["season"]["rounds"]]}


def newsstand(more=2):
    """Home's newsstand (PLAN.md 4.1, item 6): each paper's cover, drawn as
    the Newsroom draws it, with its latest headlines after the lead (1.6's
    newsstand). Every paper comes back, whether or not it has run anything:
    an empty masthead is a paper that exists."""
    return [paper_cover(p, more=more) for p in news_papers()]


def championship_view(series, sort="grid"):
    """One championship whole: the 1.6 hub's tables, restored.

    Constructors and drivers each against every season, with 1.6's figures
    (one-twos, double podiums, super wins, best place, best finish, fastest
    laps, retirements) and 2.0's titles, wins, podiums and starts from the
    grids above. 1.6's order by default: who is on the grid now, as they
    finished the last season; then the rest, the latest to leave first."""
    seasons = series["seasons"]
    sids = [se["id"] for se in seasons]
    by_sid = {se["id"]: se for se in seasons}
    D, E = drivers(), entries()
    latest = seasons[-1] if seasons else None
    done_ns = [se["n"] for se in seasons if se["done"]]
    last_done = done_ns[-1] if done_ns else None
    cgrid = {r["id"]: r for r in constructor_grid(series, "name")}
    dgrid = {r["id"]: r for r in driver_grid(series, "name")}

    res = db().execute("""
        SELECT rr.race_id, rr.team_entry_id AS te, rr.driver_id AS did, rr.finish_position AS pos,
               rr.status, rr.fastest_lap AS fl, rr.start_position AS start,
               r.season_id AS sid, r.circuit_id AS cid, r.round_number AS rnd, te.franchise_id AS fid
        FROM race_result rr JOIN race r ON r.id = rr.race_id
        JOIN season s ON s.id = r.season_id JOIN era e ON e.id = s.era_id
        JOIN team_entry te ON te.id = rr.team_entry_id
        WHERE e.championship_id = ?""", (series["id"],)).fetchall()

    # sup_by: {season entry: super wins} in the seasons that can count them,
    # for the Hall of fame's single-season record.
    cx = {fid: {"p1": 0, "p2": 0, "p3": 0, "super": 0, "one_two": 0, "dbl": 0,
                "sids": set(), "by_race": {}, "sup_by": {}} for fid in cgrid}
    tex = collections.defaultdict(lambda: {"wins": 0, "podiums": 0})
    dx = {}
    for r in res:
        # fl_by, sup_by: {season: fastest laps, super wins}, one season at
        # a time, as the Hall of fame's single-season records read them.
        d = dx.setdefault(r["did"], {"p1": 0, "p2": 0, "p3": 0, "super": 0, "fl": 0, "dnf": 0,
                                     "best": None, "best_n": 0, "sids": set(),
                                     "fl_by": {}, "sup_by": {}})
        c = cx.get(r["fid"])
        d["sids"].add(r["sid"])
        if c is not None:
            c["sids"].add(r["sid"])
        if r["status"] == "DNF":
            d["dnf"] += 1
        # A season whose fastest laps are on record as totals counts those
        # (added below), not its races.
        if r["fl"] and not engine.fl_points_on_record(r["sid"]):
            d["fl"] += 1
            d["fl_by"][r["sid"]] = d["fl_by"].get(r["sid"], 0) + 1
        pos = r["pos"]
        if r["status"] != "classified" or not pos:
            continue
        if pos <= 3:
            d["p%d" % pos] += 1
            tex[r["te"]]["podiums"] += 1
            if pos == 1:
                tex[r["te"]]["wins"] += 1
            if c is not None:
                c["p%d" % pos] += 1
        if engine.is_super_win(engine.super_win_rule(r["sid"]), pos, r["status"], r["fl"], r["start"]):
            # A driver's are counted in the roster where it covers the
            # season; a constructor has no such record.
            if not engine.super_wins_on_record(r["did"], r["sid"]):
                d["super"] += 1
            # One season's own count, where its rounds can give it: the
            # roster counts a career, not a season.
            if engine.super_wins_known(r["sid"]):
                d["sup_by"][r["sid"]] = d["sup_by"].get(r["sid"], 0) + 1
            if c is not None:
                c["super"] += 1
                if engine.super_wins_known(r["sid"]):
                    c["sup_by"][r["te"]] = c["sup_by"].get(r["te"], 0) + 1
        if d["best"] is None or pos < d["best"]:
            d["best"], d["best_n"] = pos, 1
        elif pos == d["best"]:
            d["best_n"] += 1
        if c is not None:
            c["by_race"].setdefault(r["race_id"], []).append(pos)
    for sid in sids:
        for did, n in engine.fl_points_on_record(sid).items():
            if did in dx:
                dx[did]["fl"] += n
                dx[did]["fl_by"][sid] = dx[did]["fl_by"].get(sid, 0) + n

    # --- constructors
    on_grid_now = {te["franchise_id"] for te in entries_by_season().get(latest["id"], [])} if latest else set()
    constructors = []
    for fid, row in cgrid.items():
        x = cx[fid]
        for positions in x.pop("by_race").values():
            x["one_two"] += 1 in positions and 2 in positions
            x["dbl"] += len([p for p in positions if p <= 3]) >= 2
        x["unknown"] = sum(1 for sid in x.pop("sids") if not engine.super_wins_known(sid))
        f = franchises().get(fid) or {}
        names = []
        for se in seasons:
            cell = row["cells"].get(se["n"])
            if not cell:
                continue
            te = cell["te"]
            if names and names[-1]["name"] == te["name"]:
                run = names[-1]
            else:
                run = {"name": te["name"], "cells": {}, "titles": 0, "wins": 0, "podiums": 0}
                names.append(run)
            run["cells"][se["n"]] = cell
            run["te"], run["last"] = te, se["n"]
            run.setdefault("first", se["n"])
            run["titles"] += cell["champ"]
            run["wins"] += tex[te["id"]]["wins"]
            run["podiums"] += tex[te["id"]]["podiums"]
        constructors.append(dict(row, x=x, names=names if len(names) > 1 else [],
                                 active=fid in on_grid_now and f.get("status") != "defunct"))

    # --- drivers
    contracted_now = set()
    if latest:
        seats = lineups()[0]
        for te in entries_by_season().get(latest["id"], []):
            contracted_now |= {s["did"] for s in seats.get(te["id"], [])}
    used = {}
    for r in db().execute("""
            SELECT c.driver_id, c.race_number, COUNT(*) AS n FROM contract c
            JOIN team_entry te ON te.id = c.team_entry_id JOIN season s ON s.id = te.season_id
            JOIN era e ON e.id = s.era_id
            WHERE e.championship_id = ? AND c.race_number IS NOT NULL
            GROUP BY c.driver_id, c.race_number ORDER BY n DESC""", (series["id"],)):
        used.setdefault(r["driver_id"], r["race_number"])
    drivers_out = []
    for did, row in dgrid.items():
        x = dx.get(did) or {"p1": 0, "p2": 0, "p3": 0, "super": 0, "fl": 0, "dnf": 0,
                            "best": None, "best_n": 0, "sids": set(), "fl_by": {}, "sup_by": {}}
        rec = engine.career_record(did, "super_wins")
        x["in_roster"] = rec is not None and any(engine.in_record_span(sid, rec["through_season_id"]) for sid in sids)
        if x["in_roster"]:
            x["super"] += int(rec["value"])
        # The seasons raced whose fastest laps are not on record, so the
        # count of them is not the whole of it.
        x["fl_unknown"] = sum(1 for sid in x["sids"] if not engine.fl_known(sid))
        x["unknown"] = sum(1 for sid in x.pop("sids") if not engine.super_wins_known(sid)
                           and not engine.super_wins_on_record(did, sid))
        placed = [c["rank"] for n, c in row["cells"].items() if c["rank"] and n in done_ns]
        x["wdc"] = min(placed) if placed else None
        x["wdc_n"] = placed.count(x["wdc"]) if placed else 0
        info = D.get(did) or {}
        x["no"] = used.get(did, info.get("preferred_number"))
        x["flag"] = engine.record_flag("driver", did, "wins", "podiums", "fastest_laps",
                                       "retirements", "super_wins") if x["in_roster"] else ""
        drivers_out.append(dict(row, x=x, active=did in contracted_now))

    def grid_key(r):
        if r["active"]:
            c = r["cells"].get(last_done)
            return (0, (c["rank"] if c and c["rank"] else 998), 0, r["name"].lower())
        last = max(r["cells"]) if r["cells"] else 0
        c = r["cells"].get(last)
        return (1, -last, (c["rank"] if c and c["rank"] else 999), r["name"].lower())

    if sort == "grid":
        constructors.sort(key=grid_key)
        drivers_out.sort(key=grid_key)
    else:
        corder = {r["id"]: i for i, r in enumerate(_ordered({r["id"]: r for r in constructors}, sort))}
        constructors.sort(key=lambda r: corder[r["id"]])
        if sort == "debut":
            drivers_out.sort(key=lambda r: (r["first"], -r["seasons"], r["name"].lower()))
        else:
            dorder = {r["id"]: i for i, r in enumerate(_ordered({r["id"]: r for r in drivers_out}, sort))}
            drivers_out.sort(key=lambda r: dorder[r["id"]])

    # --- circuits, with the rounds held at each
    wins_at, rounds_at = {}, {}
    winner = {}
    for r in res:
        if r["status"] == "classified" and r["pos"] == 1:
            winner.setdefault(r["race_id"], r)
    for r in db().execute("""
            SELECT r.id, r.circuit_id AS cid, r.round_number AS rnd, r.laps_count AS laps,
                   r.is_cancelled AS cancelled, r.season_id AS sid
            FROM race r JOIN season s ON s.id = r.season_id JOIN era e ON e.id = s.era_id
            WHERE e.championship_id = ? ORDER BY s.season_number, r.round_number""", (series["id"],)):
        w = winner.get(r["id"])
        rounds_at.setdefault(r["cid"], []).append({
            "season": by_sid.get(r["sid"]), "rnd": r["rnd"], "laps": r["laps"], "cancelled": r["cancelled"],
            "winner": D.get(w["did"]) if w else None, "te": E.get(w["te"]) if w else None})
        if w:
            wins_at.setdefault(r["cid"], collections.Counter())[w["did"]] += 1
    circuits = []
    if rounds_at:
        marks = ",".join("?" * len(rounds_at))
        for c in db().execute(f"""
                SELECT c.*, d.full_name AS record_by, y.year_number AS record_yn
                FROM circuit c LEFT JOIN driver d ON d.id = c.lap_record_driver_id
                LEFT JOIN year y ON y.id = c.lap_record_year_id
                WHERE c.id IN ({marks}) ORDER BY c.name""", list(rounds_at)):
            held = rounds_at[c["id"]]
            laps = collections.Counter(h["laps"] for h in held if h["laps"])
            top = wins_at.get(c["id"])
            latest_win = next((h for h in reversed(held) if h["winner"]), None)
            circuits.append(dict(
                c, iteration=core.circuit_iteration(c["name"]),
                seasons=core.season_ranges([h["season"]["n"] for h in held if h["season"]]),
                held=held, rounds=sum(1 for h in held if not h["cancelled"]),
                laps=laps.most_common(1)[0][0] if laps else None,
                record_year=core.year_label(c["record_yn"]) if c["record_yn"] is not None else None,
                king=(D.get(top.most_common(1)[0][0]), top.most_common(1)[0][1]) if top else None,
                latest_win=latest_win))

    # --- the points records of this championship
    best_d = []
    for r in dgrid.values():
        scored = [(c["points"], n, c["te"]) for n, c in r["cells"].items() if c["points"] is not None]
        if scored:
            pts, n, te = max(scored, key=lambda x: (x[0], -x[1]))
            best_d.append({"id": r["id"], "name": r["name"], "points": pts, "n": n, "te": te})
    best_c = []
    for r in cgrid.values():
        scored = [(c["points"], n, c["te"]) for n, c in r["cells"].items() if c["points"] is not None]
        if scored:
            pts, n, te = max(scored, key=lambda x: (x[0], -x[1]))
            best_c.append({"id": r["id"], "name": te["name"], "points": pts, "n": n, "te": te})
    best_d.sort(key=lambda x: (-x["points"], x["name"].lower()))
    best_c.sort(key=lambda x: (-x["points"], x["name"].lower()))

    return {"constructors": constructors, "drivers": drivers_out, "circuits": circuits,
            "records": {"drivers": best_d[:10], "constructors": best_c[:10]},
            "on_grid": {"constructors": sum(1 for r in constructors if r["active"]),
                        "drivers": sum(1 for r in drivers_out if r["active"])}}


# ---------------------------------------------------------------------------
#  3.0, stage 2: the Paddock (PLAN.md sections 4.6 and 4.7)
# ---------------------------------------------------------------------------
# One list design for six kinds of thing, and the five pages behind them.
# A list's rows carry their figures (the Figures view) and every season they
# took part in (the Career view). The figures are those the championship
# pages already count (championship_view, engines_view, the staff record), so
# a list and a championship cannot disagree. The series switch narrows a list
# to one championship; with All, the career view runs by year, so both series
# sit on one line.

PADDOCK = (("drivers", "Drivers"), ("ceos", "CEOs"), ("directors", "Directors"),
           ("constructors", "Constructors"), ("manufacturers", "Manufacturers"),
           ("circuits", "Circuits"))
# The maker the codex import wrote where the source named none
# (import_codex.UNSPECIFIED_MANUFACTURER): a placeholder, not a manufacturer.
NO_MAKER = "Unspecified"


def country_name(code):
    countries = getattr(core, "COUNTRIES", None) or {}
    return countries.get(code, code or "")


def _cv(series):
    """championship_view, once a request per championship."""
    return _memo(("cv", series["id"]), lambda: championship_view(series, "name"))


def _picked(series):
    """The championships a list covers: the one the switch names, or all."""
    return [series] if series else all_series()


def career_columns(series=None):
    """The columns of the career view. With one championship, its seasons;
    with All, the years a season of any championship began in."""
    if series:
        return [{"key": se["n"], "label": str(se["n"]), "open": not se["done"],
                 "title": "Season %d%s" % (se["n"], ", " + se["year"] if se["year"] else ""),
                 "href": url_for("fw.season", slug=series["slug"], n=se["n"])}
                for se in series["seasons"]]
    used = {se["year_id"] for s in all_series() for se in s["seasons"]}
    out = []
    for y in _years():
        if y["id"] in used:
            label = core.year_label(y["yn"]) if core else y["yn"]
            out.append({"key": y["id"], "label": str(label), "open": False,
                        "title": "Year %s" % label, "href": None})
    return out


def _ccell(series, se, te, rank=None, champ=False, crown=False, text=None, title=""):
    """One cell of a career view: a season, in the colours of the team, with
    a place (or a round, on a circuit) in it."""
    return {"series": series, "season": se, "te": te, "rank": rank, "champ": champ,
            "crown": crown, "t": text if text is not None else (rank or ""),
            "title": title, "live": not se["done"]}


def _career(row, series):
    """row["career"]: {column key: [cell]}, for the columns career_columns
    gives; and row["paint"], the colours of the latest team, where the row
    has none of its own."""
    out = {}
    for c in sorted(row.pop("cells_all", []),
                    key=lambda c: (c["season"]["yn"] or 0, _series_order(c["series"]))):
        if series and c["series"]["id"] != series["id"]:
            continue
        key = c["season"]["n"] if series else c["season"]["year_id"]
        out.setdefault(key, []).append(c)
        if c["te"]:
            row["paint"] = c["te"]
    row["career"] = out
    row.setdefault("paint", None)
    return row


def _series_order(s):
    return next((i for i, x in enumerate(all_series()) if x["id"] == s["id"]), 99)


def _debut(row, series):
    """The sort key of a row's first appearance: its first season in one
    championship, or its first year with All."""
    cells = [c for c in row.get("cells_all", []) if not series or c["series"]["id"] == series["id"]]
    if not cells:
        return None
    if series:
        return min(c["season"]["n"] for c in cells)
    return min((c["season"]["yn"] or 0) for c in cells)


def _nations(rows):
    """[{code, name, n}] of the rows' countries, the most first."""
    tally = collections.Counter(r["country"] for r in rows if r.get("country"))
    return [{"code": k, "name": country_name(k), "n": n}
            for k, n in sorted(tally.items(), key=lambda kv: (-kv[1], country_name(kv[0])))]


def _sort_rows(rows, cols, sort, default):
    """Rows in the order a column header asks for: '-key' for the other way.
    Numbers open with the most, words from A; an empty value goes last."""
    key = sort.lstrip("-") if sort else default
    known = {c["key"]: c for c in cols}
    if key not in known and key != "debut":
        key, sort = default, default
    flip = sort.startswith("-") if sort else False
    by_name = lambda r: (r["name"] or "").lower()
    if key == "debut":
        filled = [r for r in rows if r["debut"] is not None]
        empty = [r for r in rows if r["debut"] is None]
        filled.sort(key=lambda r: (r["debut"], -len(r.get("career", {})), by_name(r)), reverse=flip)
        out = filled + sorted(empty, key=by_name)
        return _staircase(out) if not flip else out, "debut" if not flip else "-debut"
    num = known[key]["num"]
    filled = [r for r in rows if r["f"].get(key) not in (None, "")]
    empty = [r for r in rows if r["f"].get(key) in (None, "")]
    if num:
        filled.sort(key=lambda r: (-r["f"][key], by_name(r)))
    else:
        filled.sort(key=lambda r: (str(r["f"][key]).lower(), by_name(r)))
    if flip:
        filled.reverse()
    return filled + sorted(empty, key=by_name), sort


def _staircase(rows):
    """A successor straight under the constructor it took over, as 2.0's
    grid set them: a garage that changed hands reads as one staircase."""
    if not any(r.get("parent") for r in rows):
        return rows
    ids = {r["id"] for r in rows}
    kids = {}
    for r in rows:
        if r.get("parent") in ids:
            kids.setdefault(r["parent"], []).append(r)
    out = []

    def walk(r, depth):
        r["depth"] = depth
        out.append(r)
        for k in kids.get(r["id"], []):
            walk(k, depth + 1)

    for r in rows:
        if r.get("parent") not in ids:
            walk(r, 0)
    return out


# -- what each list is made of ----------------------------------------------
# (key, label, a number?, what the header says on hover). The order is the
# order of the columns in the Figures view (PLAN.md 4.6).
COLUMNS = {
    "drivers": (
        ("no", "No.", True, "The car number"),
        ("country", "Flag", False, "Nationality"),
        ("name", "Driver", False, ""),
        ("status", "Status", False, ""),
        ("licence", "Licence", True, "Super Licence points"),
        ("starts", "Starts", True, ""),
        ("wins", "Wins", True, ""),
        ("podiums", "Podiums", True, ""),
        ("fl", "Fastest laps", True, ""),
        ("titles", "Titles", True, "Drivers' titles"),
        ("best", "Best finish", True, "Best finish in a race, and how often"),
        ("dnf", "Retirements", True, ""),
    ),
    "staff": (
        ("country", "Flag", False, "Nationality"),
        ("name", "Name", False, ""),
        ("role", "Role", False, ""),
        ("team", "Team now", False, "The team of the post held now"),
        ("prestige", "Prestige", True, "Worked out from the titles, wins and seasons of the teams run"),
        ("exp", "Experience", True, "Experience, out of ten"),
        ("status", "Status", False, ""),
        ("seasons", "Seasons in post", True, ""),
        ("wcc", "Constructors' titles", True, "Constructors' titles won by the team while in post"),
        ("wdc", "Drivers' titles", True, "Drivers' titles won in the team's car while in post"),
        ("wins", "Wins", True, "Wins of the team while in post"),
    ),
    "constructors": (
        ("logo", "Logo", False, ""),
        ("country", "Flag", False, "Country"),
        ("name", "Constructor", False, "With the names it raced under"),
        ("status", "Status", False, ""),
        ("prestige", "Prestige", True, "Worked out from its titles, wins, podiums and seasons"),
        ("seasons", "Seasons", True, ""),
        ("wins", "Wins", True, ""),
        ("podiums", "Podiums", True, ""),
        ("one_two", "1–2", True, "One-two finishes"),
        ("titles", "Titles", True, "Constructors' titles"),
    ),
    "manufacturers": (
        ("logo", "Logo", False, ""),
        ("country", "Flag", False, "Country"),
        ("name", "Manufacturer", False, ""),
        ("status", "Status", False, ""),
        ("prestige", "Prestige", True, "Worked out from the wins, podiums and points of the teams supplied"),
        ("seasons", "Seasons", True, "Seasons with at least one team supplied"),
        ("teams", "Teams supplied", True, "Constructors supplied"),
        ("wins", "Wins", True, "Wins of the teams supplied"),
        ("podiums", "Podiums", True, "Podiums of the teams supplied"),
        ("titles", "Titles", True, "Constructors' titles of the teams supplied"),
        ("driver_titles", "Drivers' titles", True, "Drivers' titles won with its engines"),
        ("series", "Series supplied", False, ""),
    ),
    "circuits": (
        ("name", "Circuit", False, ""),
        ("tag", "Tag", False, "Its Grand Prix"),
        ("layout", "Layout", False, "The track map"),
        ("type", "Type", False, ""),
        ("length", "Length", True, "One lap, in kilometres"),
        ("pit", "Pit lane", False, ""),
        ("complexity", "Complexity", True, ""),
        ("difficulty", "Difficulty", True, ""),
        ("prestige", "Prestige", True, "Out of five"),
        ("rounds", "Rounds held", True, ""),
        ("record", "Lap record", False, ""),
        ("king", "Most wins", True, "The driver who won here most"),
    ),
}


def paddock_columns(part):
    kind = "staff" if part in ("ceos", "directors") else part
    out = [{"key": k, "label": label, "num": num, "title": title} for k, label, num, title in COLUMNS[kind]]
    # Money columns only while the money rules are on (PLAN.md 4.6, Left out).
    if kind == "manufacturers" and core is not None and core.money_on():
        out.insert(4, {"key": "fee", "label": "Supply fee", "num": True, "title": "What a season of engines costs a customer team"})
    if kind == "drivers" and core is not None and core.money_on():
        out.insert(4, {"key": "value", "label": "Value", "num": True, "title": "The driver's sign fee"})
    return out


def _upload(fname):
    return url_for("uploaded_file", filename=fname) if fname else None


# -- drivers ------------------------------------------------------------------
def paddock_drivers(series=None):
    """Every driver (with All) or every driver of one championship, with the
    figures of the Figures view and the cells of the Career view."""
    def build():
        D, idx = drivers(), season_index()
        clash = core._number_conflicts() if core is not None else {}
        rows = {}
        for s in _picked(series):
            for r in _cv(s)["drivers"]:
                row = rows.setdefault(r["id"], _driver_row(D[r["id"]]))
                f, x = row["f"], r["x"]
                for k in ("starts", "wins", "podiums", "titles"):
                    f[k] += r[k] or 0
                f["fl"] += x["fl"]
                f["dnf"] += x["dnf"]
                f["super"] += x["super"]
                row["unknown"] += x["unknown"]
                row["fl_unknown"] += x["fl_unknown"]
                if x["best"] and (row["best"] is None or x["best"] < row["best"]):
                    row["best"], row["best_n"] = x["best"], x["best_n"]
                elif x["best"] and x["best"] == row["best"]:
                    row["best_n"] += x["best_n"]
                if series:
                    row["no"] = x["no"]
                if x["flag"] and x["flag"] not in row["flag"]:
                    row["flag"] = (row["flag"] + " " + x["flag"]).strip()
                for n, c in r["cells"].items():
                    se = next(z for z in s["seasons"] if z["n"] == n)
                    row["cells_all"].append(_ccell(
                        s, se, c["te"], c["rank"], c["champ"], title="%s, %s season %d%s" % (
                            c["te"]["name"] if c["te"] else "", s["name"], n,
                            ": %s" % _ordinal(c["rank"]) if c["rank"] else ": entered")))
        if not series:
            for did, d in D.items():
                rows.setdefault(did, _driver_row(d))
        sids = {se["id"] for s in _picked(series) for se in s["seasons"]}
        for did, row in rows.items():
            lic = [x for x in engine.driver_slp_rows(did) if x["season_id"] in sids and x["season_id"] in idx]
            row["f"]["licence"] = int(round(sum(x["total"] for x in lic))) if lic else None
            row["f"]["best"] = -row["best"] if row["best"] else None    # the best is the lowest
            row["f"]["no"] = -row["no"] if row["no"] is not None else None
            row["clash"] = row["no"] in clash.get(did, set()) if row["no"] is not None else False
            row["debut"] = _debut(row, series)
            for k in ("starts", "wins", "podiums", "fl", "titles", "dnf"):
                if not row["f"][k] and not row["cells_all"]:
                    row["f"][k] = None
            _career(row, series)
        return list(rows.values())
    return _memo(("pd-drivers", series["id"] if series else 0), build)


def _driver_row(d):
    return {"id": d["id"], "name": d["full_name"], "country": d["nationality"],
            "status": d["status"] or "", "gone": d["status"] == "retired",
            "no": d["preferred_number"], "best": None, "best_n": 0, "unknown": 0, "fl_unknown": 0,
            "flag": "",
            "cells_all": [], "f": {"name": d["full_name"], "country": country_name(d["nationality"]),
                                   "status": d["status"] or "", "value": d["base_value"],
                                   "starts": 0, "wins": 0, "podiums": 0,
                                   "fl": 0, "titles": 0, "dnf": 0, "super": 0}}


def _ordinal(n):
    if not n:
        return ""
    if n % 100 in (11, 12, 13):
        return "%dth" % n
    return "%d%s" % (n, {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))


# -- constructors -------------------------------------------------------------
def franchise_figures():
    """{franchise id: figures across every championship}: what its prestige
    is worked out from (titles, wins, podiums, season entries), and the rest
    of a constructor's head."""
    def build():
        out = {}
        for s in all_series():
            for r in _cv(s)["constructors"]:
                t = out.setdefault(r["id"], {"titles": 0, "wins": 0, "podiums": 0, "seasons": 0,
                                             "crowns": 0, "one_two": 0, "dbl": 0, "super": 0,
                                             "unknown": 0, "points": 0})
                for k in ("titles", "wins", "podiums", "seasons", "crowns", "points"):
                    t[k] += r[k] or 0
                for k in ("one_two", "dbl", "super", "unknown"):
                    t[k] += r["x"][k]
        for fid, t in out.items():
            t["prestige"] = core.franchise_prestige(
                {"stat_championships": t["titles"], "stat_total_wins": t["wins"],
                 "stat_total_podiums": t["podiums"]}, t["seasons"]) if core else 0
            t["tier"] = core.prestige_rank(t["prestige"])[0] if core else ""
        return out
    return _memo("franchise_figures", build)


def paddock_constructors(series=None):
    def build():
        F, figs = franchises(), franchise_figures()
        running = {te["franchise_id"] for s in all_series() for se in s["seasons"] if not se["done"]
                   for te in entries_by_season().get(se["id"], [])}
        rows = {}
        for s in _picked(series):
            for r in _cv(s)["constructors"]:
                row = rows.setdefault(r["id"], _constructor_row(F[r["id"]], figs, running))
                f = row["f"]
                for k in ("seasons", "wins", "podiums", "titles"):
                    f[k] += r[k] or 0
                f["one_two"] += r["x"]["one_two"]
                for n, c in r["cells"].items():
                    se = next(z for z in s["seasons"] if z["n"] == n)
                    te = c["te"]
                    if te["name"] not in row["names"]:
                        row["names"].append(te["name"])
                    row["paint"] = te
                    row["cells_all"].append(_ccell(
                        s, se, te, c["rank"], c["champ"], c.get("crown"), title="%s, %s season %d%s" % (
                            te["name"], s["name"], n, ": %s" % _ordinal(c["rank"]) if c["rank"] else ": entered")))
        if not series:
            for fid, fr in F.items():
                rows.setdefault(fid, _constructor_row(fr, figs, running))
        for row in rows.values():
            row["paint"] = row["paint"] or franchise_paint(row["id"])
            row["names"] = [n for n in row["names"] if n != row["name"]]
            row["debut"] = _debut(row, series)
            if not row["cells_all"]:
                for k in ("seasons", "wins", "podiums", "one_two", "titles"):
                    row["f"][k] = None
            _career(row, series)
        return list(rows.values())
    return _memo(("pd-constructors", series["id"] if series else 0), build)


def _constructor_row(fr, figs, running):
    fig = figs.get(fr["id"])
    return {"id": fr["id"], "name": fr["original_name"], "country": fr["country"],
            "status": fr["status"] or "", "gone": fr["status"] != "active",
            "parent": fr["parent_franchise_id"], "depth": 0, "names": [], "paint": None,
            "logo": _upload(fr["logo_image"]), "grid": fr["id"] in running,
            "tier": fig["tier"] if fig else (core.prestige_rank(0)[0] if core else ""),
            "cells_all": [],
            "f": {"name": fr["original_name"], "country": country_name(fr["country"]),
                  "status": fr["status"] or "", "prestige": fig["prestige"] if fig else 0,
                  "seasons": 0, "wins": 0, "podiums": 0, "one_two": 0, "titles": 0,
                  "logo": 1 if fr["logo_image"] else None}}


# -- manufacturers ------------------------------------------------------------
def maker_figures():
    """{manufacturer id: what it supplied, across every championship}."""
    def build():
        out = {}
        for s in all_series():
            for mid, m in engines_view(s).items():
                t = out.setdefault(mid, {"seasons": 0, "teams": set(), "supplied": 0, "wins": 0,
                                         "podiums": 0, "titles": 0, "driver_titles": 0, "points": 0,
                                         "series": []})
                t["seasons"] += len(m["seasons"])
                t["teams"] |= {te["franchise_id"] for te in m["teams"]}
                for k in ("supplied", "wins", "podiums", "titles", "driver_titles"):
                    t[k] += m[k]
                t["points"] += sum(x["points"] or 0 for xs in m["seasons"].values() for x in xs)
                t["series"].append(s)
        for t in out.values():
            t["prestige"] = core.manufacturer_prestige(
                {"stat_total_wins": t["wins"], "stat_total_podiums": t["podiums"],
                 "stat_total_points": t["points"]}, t["supplied"]) if core else 0
            t["tier"] = core.prestige_rank(t["prestige"])[0] if core else ""
        return out
    return _memo("maker_figures", build)


def _makers():
    return _memo("makers", lambda: {r["id"]: dict(r) for r in db().execute("SELECT * FROM manufacturer")})


def paddock_manufacturers(series=None):
    def build():
        M, figs = _makers(), maker_figures()
        running = {te["maker_id"] for s in all_series() for se in s["seasons"] if not se["done"]
                   for te in entries_by_season().get(se["id"], []) if te["maker"]}
        rows = {}
        for s in _picked(series):
            for mid, m in engines_view(s).items():
                if mid not in M:
                    continue
                row = rows.setdefault(mid, _maker_row(M[mid], figs, running))
                f = row["f"]
                f["seasons"] += len(m["seasons"])
                row["teams"] |= {te["franchise_id"] for te in m["teams"]}
                for k in ("wins", "podiums", "titles", "driver_titles"):
                    f[k] += m[k]
                row["series"].append(s)
                for se in s["seasons"]:
                    xs = m["seasons"].get(se["n"])
                    if not xs:
                        continue
                    ranked = sorted(xs, key=lambda x: (x["rank"] is None, x["rank"] or 0))
                    best = ranked[0]
                    names = ", ".join("%s%s" % (x["te"]["name"], " (%s)" % _ordinal(x["rank"]) if x["rank"] else "")
                                      for x in ranked)
                    row["cells_all"].append(_ccell(
                        s, se, best["te"], best["rank"], any(x["champ"] for x in xs),
                        title="%s season %d: %s" % (s["name"], se["n"], names)))
        if not series:
            for mid, m in M.items():
                if m["name"] != NO_MAKER:
                    rows.setdefault(mid, _maker_row(m, figs, running))
        for row in rows.values():
            row["f"]["teams"] = len(row["teams"]) if row["cells_all"] else None
            row["f"]["series"] = ", ".join(s["name"] for s in row["series"])
            row["debut"] = _debut(row, series)
            if not row["cells_all"]:
                for k in ("seasons", "wins", "podiums", "titles", "driver_titles"):
                    row["f"][k] = None
            _career(row, series)
        return list(rows.values())
    return _memo(("pd-makers", series["id"] if series else 0), build)


def _maker_row(m, figs, running):
    fig = figs.get(m["id"])
    return {"id": m["id"], "name": m["name"], "country": m["country"], "status": m["status"] or "",
            "gone": (m["status"] or "active") != "active", "teams": set(), "series": [],
            "logo": _upload(m.get("logo_image")), "supplying": m["id"] in running,
            "tier": fig["tier"] if fig else (core.prestige_rank(0)[0] if core else ""),
            "cells_all": [],
            "f": {"name": m["name"], "country": country_name(m["country"]), "status": m["status"] or "",
                  "prestige": fig["prestige"] if fig else 0, "fee": m["base_fee"],
                  "seasons": 0, "wins": 0, "podiums": 0, "titles": 0, "driver_titles": 0,
                  "logo": 1 if m.get("logo_image") else None}}


# -- CEOs and directors -------------------------------------------------------
def staff_part(role):
    """Which of the two lists a person stands in: 'ceos' or 'directors'."""
    return "ceos" if (role or "").strip().lower() == "ceo" else "directors"


def _people():
    return _memo("people", lambda: {r["id"]: dict(r) for r in db().execute("SELECT * FROM staff")})


def _in_post(sid):
    """[(series, season, team entry, appointment)] of the seasons a person's
    posts cover (app.staff_season_entries), oldest first."""
    def build():
        E, idx, out = entries(), season_index(), []
        for appt, s in core.staff_season_entries(sid):
            te = E.get(s["te_id"])
            if te is None or s["id"] not in idx:
                continue
            series, se = idx[s["id"]]
            out.append((series, se, te, appt))
        out.sort(key=lambda x: (x[1]["yn"] or 0, _series_order(x[0]), x[1]["n"]))
        return out
    return _memo(("in_post", sid), build)


def team_now(sid):
    """The post a person holds now (one with no end), the latest begun."""
    open_ = [a for a in _posts().get(sid, []) if a["end_year_id"] is None]
    return open_[-1] if open_ else None


def paddock_people(part, series=None):
    def build():
        T, rows = _titles(), []
        for p in _people().values():
            if staff_part(p["role"]) != part:
                continue
            row = _person_row(p)
            for s, se, te, _appt in _in_post(p["id"]):
                if series and s["id"] != series["id"]:
                    continue
                t = T.get(se["id"], {})
                rank = t.get("trank", {}).get(te["id"])
                wcc, wdc = engine.team_entry_titles(te["id"], se["id"]) if se["done"] else (False, False)
                st = engine.team_entry_stats(te["id"])
                f = row["f"]
                f["seasons"] += 1
                f["wcc"] += bool(wcc)
                f["wdc"] += bool(wdc)
                f["wins"] += st["wins"]
                row["cells_all"].append(_ccell(
                    s, se, te, rank, bool(wcc), bool(wcc and wdc), title="%s, %s season %d%s" % (
                        te["name"], s["name"], se["n"], ": %s" % _ordinal(rank) if rank else "")))
            if series and not row["cells_all"]:
                continue
            row["debut"] = _debut(row, series)
            if not row["cells_all"]:
                for k in ("seasons", "wcc", "wdc", "wins"):
                    row["f"][k] = None
            rows.append(_career(row, series))
        return rows
    return _memo(("pd-" + part, series["id"] if series else 0), build)


def _person_row(p):
    now = team_now(p["id"])
    label, _colour, override = core.staff_tier(p) if core else ("", "", False)
    score = core.staff_prestige(p["id"]) if core else 0
    return {"id": p["id"], "name": p["full_name"], "country": p["nationality"],
            "status": p["status"] or "", "gone": p["status"] == "retired",
            "role": role_label(p["role"]), "now": now, "tier": label, "override": override,
            "cells_all": [],
            "f": {"name": p["full_name"], "country": country_name(p["nationality"]),
                  "role": role_label(p["role"]), "team": now["team"] if now else None,
                  "prestige": score, "exp": p["experience_rating"], "status": p["status"] or "",
                  "seasons": 0, "wcc": 0, "wdc": 0, "wins": 0}}


# -- circuits -------------------------------------------------------------------
def _circuit_rows():
    return _memo("circuit_rows", lambda: {r["id"]: dict(r) for r in db().execute("""
        SELECT c.*, d.full_name AS record_by, y.year_number AS record_yn
        FROM circuit c LEFT JOIN driver d ON d.id = c.lap_record_driver_id
        LEFT JOIN year y ON y.id = c.lap_record_year_id""")})


def paddock_circuits(series=None):
    def build():
        C, D = _circuit_rows(), drivers()
        rows = {}
        for s in _picked(series):
            for c in _cv(s)["circuits"]:
                row = rows.setdefault(c["id"], _circuit_row(C[c["id"]]))
                row["f"]["rounds"] += c["rounds"]
                by_season = {}
                for h in c["held"]:
                    if h["winner"] and not h["cancelled"]:
                        row["wins"][h["winner"]["id"]] += 1
                    if h["season"]:
                        by_season.setdefault(h["season"]["n"], []).append(h)
                for n, held in by_season.items():
                    se = held[0]["season"]
                    won = next((h for h in held if h["te"]), None)
                    rounds = "·".join(str(h["rnd"]) for h in held)
                    title = "; ".join("%s season %d, round %d: %s" % (
                        s["name"], n, h["rnd"], "cancelled" if h["cancelled"] else (
                            h["winner"]["full_name"] if h["winner"] else "not run yet")) for h in held)
                    cell = _ccell(s, se, won["te"] if won else None, text=rounds, title=title)
                    cell["off"] = all(h["cancelled"] for h in held)
                    row["cells_all"].append(cell)
        if not series:
            for cid, c in C.items():
                rows.setdefault(cid, _circuit_row(c))
        for row in rows.values():
            if row["wins"]:
                did, n = row["wins"].most_common(1)[0]
                row["king"], row["f"]["king"] = (D.get(did), n), n
            if not row["cells_all"]:
                row["f"]["rounds"] = None
            row["debut"] = _debut(row, series)
            _career(row, series)
        return list(rows.values())
    return _memo(("pd-circuits", series["id"] if series else 0), build)


def _circuit_row(c):
    return {"id": c["id"], "name": c["name"], "country": None, "status": "", "gone": False,
            "c": c, "king": None, "wins": collections.Counter(), "cells_all": [],
            "map": _upload(c["layout_image"]),
            "record_year": core.year_label(c["record_yn"]) if core and c["record_yn"] is not None else None,
            "f": {"name": c["name"], "tag": c["gp_tag"], "layout": 1 if c["layout_image"] else None,
                  "type": c["circuit_type"], "length": c["length_km"], "pit": c["pitlane_type"],
                  "complexity": c["complexity_score"], "difficulty": c["difficulty_score"],
                  "prestige": c["rating"], "rounds": 0, "record": c["lap_record_time"], "king": None}}


# -- a list, whole --------------------------------------------------------------
def paddock_list(part, series=None, sort="", only="", nat=""):
    """Everything one Paddock list shows: the tiles, the nationalities, the
    columns and the rows in order, narrowed by a tile (`only`) and by a
    country (`nat`), each of which the page says out loud."""
    if part == "drivers":
        rows = paddock_drivers(series)
    elif part in ("ceos", "directors"):
        rows = paddock_people(part, series)
    elif part == "constructors":
        rows = paddock_constructors(series)
    elif part == "manufacturers":
        rows = paddock_manufacturers(series)
    else:
        rows = paddock_circuits(series)
    tiles = paddock_tiles(part, rows, series)
    keep = {t["key"]: t for t in tiles if t.get("only")}
    shown = rows
    if only in keep:
        shown = [r for r in shown if keep[only]["only"](r)]
    else:
        only = ""
    nations = _nations(shown)
    if nat and any(n["code"] == nat for n in _nations(rows)):
        shown = [r for r in shown if r.get("country") == nat]
    else:
        nat = ""
    cols = paddock_columns(part)
    ordered, sort = _sort_rows(list(shown), cols, sort, "debut")
    for t in tiles:
        t.pop("only", None)
    return {"part": part, "rows": ordered, "all": len(rows), "tiles": tiles, "nations": nations,
            "cols": cols, "sort": sort, "only": only, "nat": nat,
            "only_label": keep[only]["label"] if only else "",
            "columns": career_columns(series), "series": series}


def paddock_tiles(part, rows, series):
    """The counts at the head of a list. A tile with `only` narrows the
    list to what it counts when chosen."""
    def t(key, label, n, sub="", only=None, href=None):
        return {"key": key, "label": label, "n": n, "sub": sub, "only": only, "href": href}
    count = lambda fn: sum(1 for r in rows if fn(r))
    nations = len({r["country"] for r in rows if r.get("country")})
    if part == "drivers":
        st = lambda v: (lambda r: r["status"] == v)
        return [t("all", "Drivers", len(rows)),
                t("active", "Active", count(st("active")), only=st("active")),
                t("benched", "Benched", count(st("benched")), only=st("benched")),
                t("retired", "Retired", count(st("retired")), only=st("retired")),
                t("nations", "Nationalities", nations)]
    if part in ("ceos", "directors"):
        both = (paddock_people("ceos", series), paddock_people("directors", series))
        return [t("books", "On the books", len(both[0]) + len(both[1]), "CEOs and directors"),
                t("ceos", "CEOs", len(both[0]), href=url_for("fw.people", part="ceos")),
                t("directors", "Technical Directors", len(both[1]), href=url_for("fw.people", part="directors")),
                t("active", "Active", count(lambda r: r["status"] == "active"),
                  only=lambda r: r["status"] == "active")]
    if part == "constructors":
        return [t("all", "Constructors", len(rows)),
                t("active", "Active", count(lambda r: r["status"] == "active"),
                  only=lambda r: r["status"] == "active"),
                t("grid", "On the grid now", count(lambda r: r["grid"]), "entered in a running season",
                  only=lambda r: r["grid"]),
                t("succession", "In a succession", count(lambda r: r["parent"]), "took over another's garage",
                  only=lambda r: bool(r["parent"])),
                t("nations", "Countries", nations)]
    if part == "manufacturers":
        return [t("all", "Manufacturers", len(rows)),
                t("supplied", "Have supplied a team", count(lambda r: r["career"]),
                  only=lambda r: bool(r["career"])),
                t("supplying", "Supplying now", count(lambda r: r["supplying"]), "a team in a running season",
                  only=lambda r: r["supplying"]),
                t("nations", "Countries", nations)]
    return [t("all", "Circuits", len(rows)),
            t("raced", "Raced on", count(lambda r: r["career"]), only=lambda r: bool(r["career"])),
            t("records", "Lap records set", count(lambda r: r["c"]["lap_record_time"]),
              only=lambda r: bool(r["c"]["lap_record_time"])),
            t("types", "Layout types", len({r["c"]["circuit_type"] for r in rows if r["c"]["circuit_type"]}))]


# -- the thin strip -------------------------------------------------------------
def thin_strip(lanes):
    """The timeline at its thinnest (PLAN.md 4.8): a few lanes of blocks on
    the world's years, every year from the first. A lane is {label, series,
    spans}; a span {a, b, te, text, title, href}, with a and b in years from
    the first (season_span, _post_span). Spans that share the same stretch
    of time share its width rather than lie on top of each other."""
    years = _years()
    n = max(len(years), 1)

    def pos(a, b):
        return {"left": round(a / n * 100, 3), "width": round(max(b - a, 0.05) / n * 100, 3)}

    out = []
    for lane in lanes:
        spans = sorted(lane["spans"], key=lambda x: (x["a"], x["b"]))
        same = collections.Counter((x["a"], x["b"]) for x in spans)
        seen = collections.Counter()
        blocks = []
        for x in spans:
            k, i = same[(x["a"], x["b"])], seen[(x["a"], x["b"])]
            seen[(x["a"], x["b"])] += 1
            part = (x["b"] - x["a"]) / k
            blocks.append(dict(x, **pos(x["a"] + i * part, x["a"] + (i + 1) * part)))
        out.append({"label": lane["label"], "series": lane.get("series"), "blocks": blocks})
    now = len(years) - 1
    return {"years": [dict(y, label=core.year_label(y["yn"]) if core else y["yn"]) for y in years],
            "lanes": out, "now": now if now >= 0 else None, "n": n}


def _yidx():
    return _memo("yidx", lambda: {y["id"]: i for i, y in enumerate(_years())})


def _season_spans(cells, label_of=lambda c: c["t"]):
    """{series id: [span]} of career cells (_ccell): one block a season, in
    the team's colours, with its place."""
    out = {}
    for c in cells:
        sp = season_span(c["season"], _yidx())
        if not sp:
            continue
        out.setdefault(c["series"]["id"], {"label": c["series"]["name"], "series": c["series"],
                                           "spans": []})["spans"].append({
            "a": sp[0], "b": sp[1], "te": c["te"], "text": label_of(c), "champ": c["champ"],
            "title": c["title"] + (", champion" if c["champ"] else ""),
            "href": url_for("fw.season", slug=c["series"]["slug"], n=c["season"]["n"])})
    return [out[s["id"]] for s in all_series() if s["id"] in out]


def _post_span(a):
    """(start, end) of an appointment in years from the first, by quarters;
    a post still held runs to the end of the latest year."""
    yidx = _yidx()
    if a["start_year_id"] not in yidx:
        return None
    start = yidx[a["start_year_id"]] + ((a["start_quarter"] or 1) - 1) / 4.0
    if a["end_year_id"] in yidx:
        end = yidx[a["end_year_id"]] + (a["end_quarter"] or 4) / 4.0
    else:
        end = float(len(_years()))
    return start, max(end, start + 0.25)


def _row_of(rows, ident):
    return next((r for r in rows if r["id"] == ident), None)


# -- the newsroom: its papers and its posts (3.0, stage 5; PLAN.md 4.10) ----------
# A paper is drawn in a style of its own: its masthead, its cover and its
# badge (PLAN.md section 7: "I draw the stand-ins and the five papers'
# mastheads and covers"). The style is picked by the paper's name, so a paper
# started later, or one renamed, is drawn plainly until it is given a style
# here. The colour is always the paper's own (news_channel.color): a style is
# a layout and a cut of the type, never a colour.
PAPER_STYLES = {"the-driver": "driver", "subverge-magazine": "subverge", "helios": "helios",
                "4th-dimension": "fourth", "motorarena": "arena"}
_ARTICLES = ("the", "a", "an")
# How many names "Most mentioned" lists for a year.
NEWS_TOP = 8


def _paper_slug(name):
    return re.sub(r"[^a-z0-9]+", "-", (name or "").lower()).strip("-") or "paper"


def _masthead(name):
    """The pieces a masthead is set from: a leading article ("The"), the
    name, a trailing "Magazine", the name's own parts ("MotorArena" is
    Motor and Arena) and the letters of its badge."""
    words = (name or "").split()
    kicker = words.pop(0) if len(words) > 1 and words[0].lower() in _ARTICLES else ""
    tail = words.pop() if len(words) > 1 and words[-1].lower() == "magazine" else ""
    main = " ".join(words)
    # Each word in its parts: "MotorArena" is Motor and Arena.
    pieces = [re.findall(r"[A-Z][^A-Z]*|[^A-Z]+", w) or [w] for w in words] or [[""]]
    # The badge's letters: the first of each word, or of each part of a
    # name of one word.
    letters = [w[0][:1] for w in pieces if w and w[0]]
    if len(letters) < 2:
        letters = [part[:1] for part in pieces[0]]
    mark = "".join(letters)[:2].upper()
    return {"kicker": kicker, "main": main, "tail": tail, "pieces": pieces, "mark": mark or "?"}


def news_papers():
    """Every paper of the newsroom, in its own order: its name and address,
    its line, what it covers, its colour, its style and its picture. A
    paper's address is its name (`/newsroom/helios`); two names that make the
    same address are told apart by the later one's number."""
    def build():
        rows = db().execute("SELECT * FROM news_channel").fetchall()
        slugs, seen = {}, set()
        for r in sorted(rows, key=lambda r: r["id"]):
            slug = _paper_slug(r["name"])
            if slug in seen:
                slug = "%s-%d" % (slug, r["id"])
            seen.add(slug)
            slugs[r["id"]] = slug
        out = []
        for r in sorted(rows, key=lambda r: (r["sort_order"] or 0, r["name"] or "", r["id"])):
            col = colour(r["color"])
            out.append(dict(_masthead(r["name"]), id=r["id"], name=r["name"], slug=slugs[r["id"]],
                            line=r["tagline"] or "", remit=r["remit"] or "", colour=col,
                            ink=ink_on(col), style=PAPER_STYLES.get(_paper_slug(r["name"]), "plain"),
                            art=_upload(r["artwork"])))
        return out
    return _memo("papers", build)


def paper_by_slug(slug):
    return next((p for p in news_papers() if p["slug"] == slug), None) if slug else None


# The kinds of name a post can hold, in the order they claim a name two of
# them share: a driver, a constructor (any name it raced under), a CEO or a
# Technical Director, a manufacturer.
MENTION_KINDS = ("driver", "team", "person", "maker")


def _mention_index():
    """({name in lower case: (kind, id, the name as stored)}, the pattern
    that finds them): every driver's full name, every name a constructor
    raced under (its own, and each season entry's team and entry names,
    each pointing at its lineage), every CEO's and Technical Director's full
    name (3.0 stage 6), and every manufacturer's name (stage 6). Where two
    share a name the first kind of MENTION_KINDS keeps it: a name both a
    team and a manufacturer carry (Ferrari, Honda) links the team, Sam's
    choice of 2026-12-05; a driver who became a CEO is linked as the driver.
    Names of two letters or fewer are left out: they are words more often
    than names. The import's "Unspecified" maker is not a name."""
    def build():
        names = {}

        def add(kind, ident, n):
            n = " ".join((n or "").split())
            if len(n) > 2:
                names.setdefault(n.lower(), (kind, ident, n))

        for d in sorted(drivers().values(), key=lambda d: d["id"]):
            add("driver", d["id"], d["full_name"])
        teams = [(f["id"], f["original_name"]) for f in sorted(franchises().values(), key=lambda f: f["id"])]
        for te in sorted(entries().values(), key=lambda e: e["id"]):
            teams += [(te["franchise_id"], te["name"]), (te["franchise_id"], te["entry_name"])]
        for fid, n in teams:
            add("team", fid, n)
        for p in sorted(_people().values(), key=lambda p: p["id"]):
            add("person", p["id"], p["full_name"])
        for k in sorted(_makers().values(), key=lambda k: k["id"]):
            if (k["name"] or "").strip() != "Unspecified":
                add("maker", k["id"], k["name"])
        if not names:
            return names, None
        # Longest first, so "Aston Martin RedBull Racing" is one name and not
        # "RedBull Racing" with two words before it.
        alts = sorted(names, key=len, reverse=True)
        return names, re.compile(r"(?<!\w)(?:%s)(?!\w)" % "|".join(re.escape(n) for n in alts), re.I)
    return _memo("mentions", build)


def _segments(text):
    """([part], [(kind, id)]): a post's words cut where it names a driver, a
    team, a CEO or Technical Director, or a manufacturer (MENTION_KINDS), in
    full, as a whole word, in any case; and whom it names, in the order they
    first appear. Nothing is stored for it (PLAN.md 4.10)."""
    names, pat = _mention_index()
    parts, found, at = [], [], 0
    for m in (pat.finditer(text) if pat else ()):
        hit = names.get(m.group(0).lower())
        if hit is None:
            continue
        if m.start() > at:
            parts.append({"t": text[at:m.start()]})
        parts.append({"t": m.group(0), "k": hit[0], "id": hit[1], "n": hit[2]})
        if (hit[0], hit[1]) not in found:
            found.append((hit[0], hit[1]))
        at = m.end()
    if at < len(text) or not parts:
        parts.append({"t": text[at:]})
    return parts, found


def _posts_all():
    """Every post of the newsroom, newest year first, ready to show: its
    paper, its year, its championship and season, and its words with the
    drivers and teams it names (the post of PLAN.md section 5)."""
    def build():
        champs = {s["id"]: s for s in all_series()}
        idx = season_index()
        papers = {p["id"]: p for p in news_papers()}
        out = []
        for r in db().execute("""
                SELECT n.id, n.description, n.championship_id, n.season_id, n.channel_id, n.is_lead,
                       y.year_number AS yn
                FROM news_log n LEFT JOIN year y ON y.id = n.year_id
                ORDER BY y.year_number IS NULL, y.year_number DESC, n.id DESC"""):
            hit = idx.get(r["season_id"])
            pap = papers.get(r["channel_id"])
            text = r["description"] or ""
            parts, names = _segments(text)
            out.append({"id": r["id"], "text": text, "parts": parts, "names": names,
                        "pap": pap, "paper_id": pap["id"] if pap else None,
                        "paper": pap["name"] if pap else None,
                        "paper_colour": pap["colour"] if pap else NO_COLOUR,
                        "yn": r["yn"], "year": shown_year(r["yn"]), "pinned": bool(r["is_lead"]),
                        "series": hit[0] if hit else champs.get(r["championship_id"]),
                        "season": hit[1] if hit else None,
                        "headline": core.is_headline(text) if core else bool(text.strip())})
        return out
    return _memo("posts_all", build)


def shown_year(yn):
    """A stored year number as it is read (1 is Year 0), or None."""
    return core.year_label(yn) if core and yn is not None else None


def posts_naming(kind, ident):
    """The posts that name a driver ("driver", id) or a constructor ("team",
    lineage id) under any name it raced under, newest year first. The same
    names the Newsroom links in a post, so a page's "In the news" and the
    Newsroom cannot disagree."""
    key = (kind, ident)
    return [p for p in _posts_all() if key in p["names"]]


def in_the_news(names):
    """The posts that name one of `names` in full, as a word and in any case:
    the "In the news" of a person and of a manufacturer (PLAN.md 4.7), whom a
    post does not link. Newest year first."""
    names = sorted({n.strip() for n in names if n and len(n.strip()) > 2}, key=len, reverse=True)
    if not names:
        return []
    pat = re.compile(r"(?<!\w)(?:%s)(?!\w)" % "|".join(re.escape(n) for n in names), re.I)
    return [p for p in _posts_all() if pat.search(p["text"])]


def _in_series(posts, series):
    if series is None:
        return posts
    return [p for p in posts if p["series"] and p["series"]["id"] == series["id"]]


def news_name(text):
    """What the Newsroom's name filter means: a driver, or a constructor
    under any name it raced under, when the words are that name in full;
    else the words themselves, to be found in a post."""
    t = " ".join((text or "").split())[:80]
    if not t:
        return None
    hit = _mention_index()[0].get(t.lower())
    if hit:
        return {"kind": hit[0], "id": hit[1], "text": hit[2]}
    return {"kind": None, "id": None, "text": t}


def _named_test(who):
    if who is None:
        return lambda p: True
    if who["kind"]:
        key = (who["kind"], who["id"])
        return lambda p: key in p["names"]
    low = who["text"].lower()
    return lambda p: low in p["text"].lower()


def most_named(posts, top=NEWS_TOP):
    """The drivers and teams named in the most of these posts: [{kind, id,
    label, n, href}], most first, then by name. A team goes by the name the
    posts give it most; each post counts once for each name in it."""
    count, said = collections.Counter(), {}
    # The drivers and teams only: a post links its people and manufacturers
    # too (stage 6), but the list stays as Sam approved it on stage 5.
    counted = ("driver", "team")
    for p in posts:
        for key in p["names"]:
            if key[0] in counted:
                count[key] += 1
        for x in p["parts"]:
            if x.get("k") in counted:
                said.setdefault((x["k"], x["id"]), collections.Counter())[x["n"]] += 1
    D = drivers()
    out = []
    for (kind, ident), n in count.items():
        if kind == "driver":
            d = D.get(ident) or {}
            out.append({"kind": kind, "id": ident, "label": d.get("full_name") or "?", "n": n,
                        "flag": d.get("nationality"), "te": None,
                        "href": url_for("fw.driver", did=ident)})
        else:
            label = sorted(said[(kind, ident)].items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
            out.append({"kind": kind, "id": ident, "label": label, "n": n, "flag": None,
                        "te": franchise_paint(ident), "href": url_for("fw.constructor", fid=ident)})
    out.sort(key=lambda r: (-r["n"], r["label"].lower()))
    # Level on posts, they share the place, as everywhere else.
    for i, r in enumerate(out):
        r["rank"] = out[i - 1]["rank"] if i and out[i - 1]["n"] == r["n"] else i + 1
    return out[:top] if top else out


def issue_lead(posts):
    """The post an issue leads with: the one pinned on the Newsdesk (3.0
    stage 6), else the newest that reads as a headline, else none."""
    return next((p for p in posts if p["pinned"]), None) \
        or next((p for p in posts if p["headline"]), None)


def _issues(posts):
    """A paper's posts as issues, one a year, newest first: each with its
    lead (issue_lead) and its count."""
    out = []
    for p in posts:
        if not out or out[-1]["yn"] != p["yn"]:
            out.append({"yn": p["yn"], "year": p["year"], "posts": []})
        out[-1]["posts"].append(p)
    for i in out:
        i["lead"] = issue_lead(i["posts"])
        i["count"] = len(i["posts"])
    return out


def paper_cover(paper, series=None, more=0):
    """A paper's latest issue as a cover (PLAN.md 4.10, item 3): its
    masthead, the year, the lead headline. An issue is a paper's posts of
    one year, and its lead is the newest headline in it; a post that is not
    a headline (a bare number left by the import) never leads. With `more`,
    the headlines after the lead (Home's newsstand). The issue is the year
    of the newest headline; a post pinned on the Newsdesk leads it in place
    of that headline (issue_lead)."""
    posts = [p for p in _in_series(_posts_all(), series) if p["paper_id"] == paper["id"]]
    heads = [p for p in posts if p["headline"]]
    yn = heads[0]["yn"] if heads else None
    lead = issue_lead([p for p in posts if p["yn"] == yn]) if heads else None
    return {"paper": paper, "lead": lead, "yn": yn, "year": lead["year"] if lead else None,
            "count": sum(1 for p in posts if p["yn"] == yn) if lead else 0,
            "total": len(posts), "more": [p for p in heads if p is not lead][:more]}


def newsroom_view(series=None, paper=None, yn=None, name=None):
    """The Newsroom (PLAN.md 4.10): the covers, the papers as accounts, the
    feed and the names most mentioned.

    The series switch narrows all of it. The other filters narrow the feed,
    one on another: a paper, a year (stored number), a name. The accounts
    count each paper's posts in the switch's championships; the years count
    the posts of the paper picked. "Most mentioned" is counted for each year
    the feed shows, from that year's posts of the paper picked: the name
    looked for is left aside, or it would top every list."""
    pool = _in_series(_posts_all(), series)
    per_paper = collections.Counter(p["paper_id"] for p in pool)
    accounts = [dict(pp, posts=per_paper.get(pp["id"], 0)) for pp in news_papers()]
    mine = [p for p in pool if paper is None or p["paper_id"] == paper["id"]]
    years = []
    for p in mine:
        if not years or years[-1]["yn"] != p["yn"]:
            years.append({"yn": p["yn"], "year": p["year"], "n": 0})
        years[-1]["n"] += 1
    who = news_name(name)
    named = _named_test(who)
    feed = [p for p in mine if (yn is None or p["yn"] == yn) and named(p)]
    groups = _issues(feed)
    shown = [g["yn"] for g in groups]
    if not shown:
        shown = [yn] if yn is not None else [y["yn"] for y in years[:1]]
    mentioned = [{"yn": y, "year": shown_year(y),
                  "names": most_named([p for p in mine if p["yn"] == y])} for y in shown]
    every = sorted({x["n"] for p in pool for x in p["parts"] if x.get("k")}, key=str.lower)
    return {"series": series, "paper": paper, "yn": yn, "year": shown_year(yn), "who": who,
            "accounts": accounts, "unfiled": per_paper.get(None, 0), "total": len(pool),
            "mine": len(mine), "years": years, "count": len(feed), "groups": groups,
            "mentioned": mentioned, "names": every,
            "covers": [paper_cover(pp, series) for pp in news_papers()],
            "span": (pool[-1]["year"], pool[0]["year"]) if pool else (None, None)}


def paper_page(paper, series=None):
    """A paper's page (PLAN.md 4.10, item 5): its cover as a banner, what it
    covers, its figures, its issues by year and its posts."""
    posts = [p for p in _in_series(_posts_all(), series) if p["paper_id"] == paper["id"]]
    issues = _issues(posts)
    per = collections.Counter(p["series"]["id"] for p in posts if p["series"])
    drv = {i for p in posts for k, i in p["names"] if k == "driver"}
    tms = {i for p in posts for k, i in p["names"] if k == "team"}
    return {"paper": paper, "series": series, "cover": paper_cover(paper, series),
            "posts": posts, "issues": issues,
            "by_series": [{"series": s, "n": per[s["id"]]} for s in all_series() if per.get(s["id"])],
            "drivers": len(drv), "teams": len(tms), "named": most_named(posts, 5),
            "first": issues[-1]["year"] if issues else None,
            "latest": issues[0]["year"] if issues else None}


# -- a driver ---------------------------------------------------------------------
def driver_page(did):
    """A driver (PLAN.md 4.7): the head, the figures the list counts, the
    career strip, season by season in each series with round by round, the
    licence, numbers and contracts, the news."""
    v = driver_view(did)
    if v is None:
        return None
    d = v["driver"]
    row = _row_of(paddock_drivers(None), did)
    figs = dict(row["f"]) if row else {}
    figs["best"] = row["best"] if row else None
    figs["best_n"] = row["best_n"] if row else 0
    figs["unknown"] = row["unknown"] if row else 0
    cells = []
    for t in v["totals"]:
        for r in t["rows"]:
            cells.append(_ccell(r["series"], r["season"], r["te"], r["rank"], r["champ"],
                                title="%s, %s season %d%s" % (
                                    r["te"]["name"] if r["te"] else "", r["series"]["name"], r["season"]["n"],
                                    ": %s" % _ordinal(r["rank"]) if r["rank"] else ": entered")))
    v["totals"].sort(key=lambda t: _series_order(t["series"]))
    v.update(figs=figs, flag=v["flag"], strip=thin_strip(_season_spans(cells)),
             contracts=_contracts(did), number=_number_carried(d["preferred_number"]),
             clash=sorted(core._number_conflicts().get(did, set())) if core else [],
             news=posts_naming("driver", did),
             held=_driver_posts(did))
    return v


def _driver_posts(did):
    """The posts a driver held as a CEO or Technical Director (3.0 stage 7,
    PLAN.md 4.13): those of every person linked to the driver, as the
    person's page shows them, a strip and a list."""
    people = [dict(p, part=staff_part(p["role"])) for p in db().execute(
        "SELECT id, full_name, role FROM staff WHERE driver_id = ? ORDER BY id", (did,))]
    posts, spans = [], []
    P = _posts()
    for p in people:
        for a in P.get(p["id"], []):
            posts.append(dict(a, person=p))
            sp = _post_span(a)
            if sp:
                spans.append({"a": sp[0], "b": sp[1], "te": a["paint"], "text": a["team"],
                              "title": "%s, %s, %s to %s" % (
                                  a["team"], a["role"], _when(a["y_from"], a["start_quarter"]),
                                  _when(a["y_to"], a["end_quarter"] or 4) if a["end_year_id"] else "today"),
                              "href": url_for("fw.constructor", fid=a["franchise_id"])})
    posts.sort(key=lambda a: (a["yn"] is None, a["yn"] or 0, a["start_quarter"] or 0, a["id"]))
    strip = thin_strip([{"label": "Posts", "series": None, "spans": spans}] if spans else [])
    return {"people": people, "posts": posts, "strip": strip}


def _contracts(did):
    """The driver's contracts, a run of seasons at one team under one name
    a line (1.6's career timeline), each with its role and number."""
    idx = season_index()
    seats, numbers = lineups()
    E = entries()
    rows = []
    for r in db().execute("""SELECT ct.*, te.season_id FROM contract ct
                             JOIN team_entry te ON te.id = ct.team_entry_id
                             WHERE ct.driver_id = ?""", (did,)):
        if r["season_id"] not in idx:
            continue
        s, se = idx[r["season_id"]]
        te = E.get(r["team_entry_id"])
        rows.append({"series": s, "season": se, "te": te,
                     "role": role_shown(r["role"], r["priority_order"], te and te["numbered"]),
                     "no": r["race_number"], "salary": r["salary"], "years": r["duration_years"],
                     "rounds": rounds_words(r["first_round"], r["last_round"]),
                     "at": r["first_round"] or 0})
    rows.sort(key=lambda r: (_series_order(r["series"]), r["season"]["n"], r["at"]))
    runs = []
    for r in rows:
        # A contract for some rounds of a season is a line of its own
        # (3.0 stage 7): it says which rounds.
        key = (r["series"]["id"], r["te"]["franchise_id"] if r["te"] else None,
               r["te"]["name"] if r["te"] else None, r["no"], r["role"], r["rounds"])
        last = runs[-1] if runs else None
        if last and last["key"] == key and not r["rounds"] and r["season"]["n"] == last["last"]["n"] + 1:
            last["last"] = r["season"]
            last["seasons"] += 1
            last["te"] = r["te"]
        else:
            runs.append(dict(r, key=key, first=r["season"], last=r["season"], seasons=1))
    return runs


def _number_carried(no):
    """Everyone who carried a number, a run of seasons a line (1.6's number
    timeline): the number a contract gives, or the driver's own."""
    if no is None:
        return []
    idx, D, E = season_index(), drivers(), entries()
    rows = []
    for r in db().execute("""
            SELECT ct.driver_id, ct.team_entry_id, te.season_id FROM contract ct
            JOIN team_entry te ON te.id = ct.team_entry_id JOIN driver d ON d.id = ct.driver_id
            WHERE COALESCE(ct.race_number, d.preferred_number) = ?""", (no,)):
        if r["season_id"] in idx and r["driver_id"] in D:
            s, se = idx[r["season_id"]]
            rows.append({"series": s, "season": se, "driver": D[r["driver_id"]], "te": E.get(r["team_entry_id"])})
    rows.sort(key=lambda r: (_series_order(r["series"]), r["season"]["n"]))
    runs = []
    for r in rows:
        last = runs[-1] if runs else None
        if last and last["series"]["id"] == r["series"]["id"] and last["driver"]["id"] == r["driver"]["id"] \
                and r["season"]["n"] <= last["last"]["n"] + 1:
            last["last"] = r["season"]
            if r["te"] and r["te"]["name"] not in last["teams"]:
                last["teams"].append(r["te"]["name"])
        else:
            runs.append(dict(r, first=r["season"], last=r["season"],
                             teams=[r["te"]["name"]] if r["te"] else []))
    return runs


# -- a CEO or a director --------------------------------------------------------------
def person_page(sid):
    """A CEO or a Technical Director (PLAN.md 4.7): the head with role,
    prestige and team now; the posts as a strip and a list; the seasons in
    post with their results; achievements; the news."""
    v = staff_view(sid)
    if v is None:
        return None
    p = v["p"]
    row = _person_row(p)
    spans = []
    for a in v["posts"]:
        sp = _post_span(a)
        if sp:
            spans.append({"a": sp[0], "b": sp[1], "te": a["paint"], "text": a["team"],
                          "title": "%s, %s, %s to %s" % (a["team"], a["role"], _when(a["y_from"], a["start_quarter"]),
                                                        _when(a["y_to"], a["end_quarter"] or 4) if a["end_year_id"] else "today"),
                          "href": url_for("fw.constructor", fid=a["franchise_id"])})
    cells = [_ccell(r["series"], r["season"], r["te"], r["rank"], r["champ"]) for r in v["rows"]]
    for c in cells:
        c["title"] = "%s, %s season %d%s" % (c["te"]["name"], c["series"]["name"], c["season"]["n"],
                                              ": %s" % _ordinal(c["rank"]) if c["rank"] else "")
    lanes = [{"label": "Posts", "series": None, "spans": spans}] + _season_spans(cells)
    v.update(part=staff_part(p["role"]), now=row["now"], prestige=row["f"]["prestige"],
             tier=row["tier"], override=row["override"], strip=thin_strip(lanes),
             news=in_the_news([p["full_name"]]),
             driver=drivers().get(p["driver_id"]) if p.get("driver_id") else None)
    return v


def _when(year, quarter):
    return "%s Q%s" % (year, quarter) if year else "an unknown year"


# -- a constructor ------------------------------------------------------------------
def constructor_page(fid):
    """A constructor (PLAN.md 4.7): head with logo, flag, status, prestige;
    figures; the lineage; the names it raced under; by championship; the
    season entries; names and staff over time as strips; history; news."""
    v = constructor_view(fid)
    if v is None:
        return None
    f = v["f"]
    fig = franchise_figures().get(fid) or {"titles": 0, "wins": 0, "podiums": 0, "seasons": 0,
                                           "crowns": 0, "one_two": 0, "dbl": 0, "super": 0,
                                           "prestige": 0, "tier": core.prestige_rank(0)[0] if core else ""}
    # The names it raced under: a run of seasons in one championship under
    # one name is one team entry (docs/model.md), with its figures.
    runs = []
    for r in v["rows"]:
        last = next((x for x in reversed(runs) if x["series"]["id"] == r["series"]["id"]), None)
        if last and last["name"] == r["te"]["name"] and r["season"]["n"] == last["last"]["n"] + 1:
            run = last
            run["last"] = r["season"]
        else:
            run = {"name": r["te"]["name"], "series": r["series"], "first": r["season"], "last": r["season"],
                   "te": r["te"], "seasons": 0, "wins": 0, "podiums": 0, "titles": 0, "driver_titles": 0}
            runs.append(run)
        run["te"] = r["te"]
        run["seasons"] += 1
        run["wins"] += r["wins"]
        run["podiums"] += r["podiums"]
        run["titles"] += r["champ"]
        run["driver_titles"] += r["wdc"]
    runs.sort(key=lambda x: (x["first"]["yn"] or 0, _series_order(x["series"]), x["first"]["n"]))
    yidx = _yidx()
    name_spans = {}
    for run in runs:
        a = season_span(run["first"], yidx)
        b = season_span(run["last"], yidx)
        if a and b:
            name_spans.setdefault(run["series"]["id"], {"label": run["series"]["name"], "series": run["series"],
                                                        "spans": []})["spans"].append({
                "a": a[0], "b": b[1], "te": run["te"], "text": run["name"],
                "title": "%s, %s season %d%s" % (run["name"], run["series"]["name"], run["first"]["n"],
                                                  " to %d" % run["last"]["n"] if run["last"] is not run["first"] else ""),
                "href": None})
    names = thin_strip([name_spans[s["id"]] for s in all_series() if s["id"] in name_spans])
    staff_lanes = {}
    for a in db().execute("""SELECT a.*, s.full_name AS name, y1.name AS y_from, y2.name AS y_to
                             FROM appointment a JOIN staff s ON s.id = a.staff_id
                             LEFT JOIN year y1 ON y1.id = a.start_year_id
                             LEFT JOIN year y2 ON y2.id = a.end_year_id
                             WHERE a.franchise_id = ?""", (fid,)):
        sp = _post_span(a)
        if not sp:
            continue
        role = role_label(a["role"])
        staff_lanes.setdefault(role, {"label": role, "spans": []})["spans"].append({
            "a": sp[0], "b": sp[1], "te": None, "text": a["name"],
            "title": "%s, %s, %s to %s" % (a["name"], role, _when(a["y_from"], a["start_quarter"]),
                                          _when(a["y_to"], a["end_quarter"] or 4) if a["end_year_id"] else "today"),
            "href": url_for("fw.person", part=staff_part(a["role"]), sid=a["staff_id"])})
    order = sorted(staff_lanes, key=lambda r: (r != "CEO", r))
    staff = thin_strip([staff_lanes[r] for r in order])
    v["totals"].sort(key=lambda t: _series_order(t["series"]))
    v.update(fig=fig, logo=_upload(f["logo_image"]), runs=runs, names_strip=names, staff_strip=staff,
             news=posts_naming("team", fid),
             all=dict(v["all"], one_two=fig["one_two"], crowns=fig["crowns"], super=fig["super"]))
    v["paint"] = v["paint"] or franchise_paint(fid) or _paint(f)
    return v


# -- a manufacturer -------------------------------------------------------------------
def manufacturer_page(mid):
    """A manufacturer (PLAN.md 4.7): head with logo, flag, status; figures;
    the customers, every team it supplied down the side and every year
    across, both series on one grid; by championship; engines by season;
    the news."""
    m = _makers().get(mid)
    if m is None:
        return None
    fig = maker_figures().get(mid)
    F = franchises()
    by_series, customers, engines = [], {}, []
    cells = []
    for s in all_series():
        x = engines_view(s).get(mid)
        if not x:
            continue
        by_series.append(dict(x, series=s, teams=len(x["teams"])))
        for se in s["seasons"]:
            for c in x["seasons"].get(se["n"], []):
                te = c["te"]
                cust = customers.setdefault(te["franchise_id"], {
                    "id": te["franchise_id"], "name": F[te["franchise_id"]]["original_name"],
                    "gone": F[te["franchise_id"]]["status"] != "active", "paint": te, "cells_all": [],
                    "seasons": 0, "wins": 0, "titles": 0})
                cust["paint"] = te
                cust["seasons"] += 1
                cust["wins"] += c["wins"]
                cust["titles"] += c["champ"]
                cell = _ccell(s, se, te, c["rank"], c["champ"], title="%s, %s season %d%s" % (
                    te["name"], s["name"], se["n"], ": %s" % _ordinal(c["rank"]) if c["rank"] else ""))
                cust["cells_all"].append(cell)
                cells.append(cell)
            models = {}
            for c in x["seasons"].get(se["n"], []):
                models.setdefault(c["te"]["engine"] or "", []).append(c)
            for model, cs in models.items():
                cs.sort(key=lambda c: (c["rank"] is None, c["rank"] or 0))
                engines.append({"series": s, "season": se, "model": model, "customers": cs})
    for cust in customers.values():
        cust["debut"] = _debut(cust, None)
        _career(cust, None)
    rows = sorted(customers.values(), key=lambda c: (c["debut"] or 0, c["name"].lower()))
    # One cell a season in the strip: the best-placed customer's colours.
    best = {}
    for c in cells:
        k = c["season"]["id"]
        if k not in best or (c["rank"] or 999) < (best[k]["rank"] or 999):
            best[k] = c
    picked = []
    for c in best.values():
        n = sum(1 for x in cells if x["season"]["id"] == c["season"]["id"])
        picked.append(dict(c, title="%s season %d: %s" % (
            c["series"]["name"], c["season"]["n"], "%d teams supplied" % n if n > 1 else c["title"])))
    columns = career_columns(None)
    names = set() if m["name"] == NO_MAKER else {m["name"]}
    return {"m": m, "logo": _upload(m.get("logo_image")), "fig": fig, "series": by_series,
            "customers": rows, "columns": columns, "engines": engines,
            "strip": thin_strip(_season_spans(picked)), "paint": rows[-1]["paint"] if rows else None,
            "unspecified": m["name"] == NO_MAKER,
            "news": in_the_news(names)}


# -- a circuit ------------------------------------------------------------------------
def circuit_page(cid):
    """A circuit (PLAN.md 4.7): the head with its figures and the track map
    where one is stored; every round held there with winner, pole and
    fastest lap; the most successful drivers and teams; the lap record."""
    c = _circuit_rows().get(cid)
    if c is None:
        return None
    D, E, F, idx = drivers(), entries(), franchises(), season_index()
    rounds = []
    for r in db().execute("""SELECT id, season_id, round_number AS rnd, weather_tag AS weather,
                                    is_cancelled AS cancelled, dead_heat
                             FROM race WHERE circuit_id = ?""", (cid,)):
        if r["season_id"] not in idx:
            continue
        s, se = idx[r["season_id"]]
        res = db().execute("""SELECT driver_id, team_entry_id, finish_position, status, fastest_lap,
                                     start_position FROM race_result WHERE race_id = ?""", (r["id"],)).fetchall()
        won = [x for x in res if x["status"] == "classified" and x["finish_position"] == 1]
        pole = [x for x in res if x["start_position"] == 1]
        fl = [x for x in res if x["fastest_lap"]]
        pick = lambda xs: [{"driver": D.get(x["driver_id"]), "te": E.get(x["team_entry_id"])} for x in xs]
        rounds.append({"series": s, "season": se, "rnd": r["rnd"], "cancelled": r["cancelled"],
                       "weather": weather_label(r["weather"]), "run": bool(res),
                       "winners": pick(won), "pole": pick(pole), "fl": pick(fl)})
    rounds.sort(key=lambda r: (r["season"]["yn"] or 0, _series_order(r["series"]), r["season"]["n"], r["rnd"]))
    by_driver, by_team = collections.Counter(), collections.Counter()
    paint = {}
    for r in rounds:
        if r["cancelled"]:
            continue
        for w in r["winners"]:
            if w["driver"]:
                by_driver[w["driver"]["id"]] += 1
                if w["te"]:
                    paint[("d", w["driver"]["id"])] = w["te"]
            if w["te"]:
                by_team[w["te"]["franchise_id"]] += 1
                paint[("f", w["te"]["franchise_id"])] = w["te"]
    rank = lambda counter, key: sorted(counter.items(), key=lambda kv: (-kv[1], key(kv[0])))[:8]
    drivers_top = [{"driver": D[k], "n": n, "te": paint.get(("d", k))}
                   for k, n in rank(by_driver, lambda k: D[k]["full_name"].lower())]
    teams_top = [{"f": F[k], "n": n, "te": paint.get(("f", k))}
                 for k, n in rank(by_team, lambda k: F[k]["original_name"].lower())]
    row = _row_of(paddock_circuits(None), cid)
    held = [r for r in rounds if not r["cancelled"]]
    return {"c": c, "map": _upload(c["layout_image"]), "rounds": rounds, "drivers": drivers_top,
            "teams": teams_top, "record_by": D.get(c["lap_record_driver_id"]),
            "record_year": row["record_year"] if row else None,
            "held": len(held), "off": len(rounds) - len(held),
            "series": [s for s in all_series() if any(r["series"]["id"] == s["id"] for r in rounds)]}


# ---------------------------------------------------------------------------
#  3.0, stage 4: the Hall of fame (PLAN.md 4.9)
# ---------------------------------------------------------------------------
# The wall of champions, the records as plaques in four groups, and 2.0's
# Champions and leaders tables at full size. Every figure is one a page
# already counts: a career is the Paddock's row (paddock_drivers,
# championship_view), a season is the engine's final table, a title is
# season_titles. The series switch narrows all of it to one championship.

HALL_GROUPS = (
    ("all-time", "All time", "Careers, counted from every result on record."),
    ("season", "Single season", "The best of one season, finished seasons only."),
    ("margins", "Title margins",
     "The champion's lead in points over second place in the final table, finished seasons only."),
    ("podiums", "Constructor podiums",
     "One constructor on two steps of one podium: a one-two takes first and second, "
     "a double podium any two of the three."),
)

# (key, group, drivers or constructors, title, the figure's word, what it counts)
HALL_RECORDS = (
    ("driver-titles", "all-time", "driver", "Drivers' titles", "titles", "career"),
    ("driver-wins", "all-time", "driver", "Wins", "wins", "career"),
    ("driver-podiums", "all-time", "driver", "Podiums", "podiums", "career"),
    ("driver-starts", "all-time", "driver", "Starts", "starts", "career"),
    ("driver-fastest-laps", "all-time", "driver", "Fastest laps", "fastest laps", "career"),
    ("driver-super-wins", "all-time", "driver", "Super wins", "super wins", "career"),
    ("constructor-titles", "all-time", "constructor", "Constructors' titles", "titles", "career"),
    ("constructor-crowns", "all-time", "constructor", "Crown Championships", "Crown Championships", "career"),
    ("constructor-wins", "all-time", "constructor", "Wins", "wins", "career"),
    ("constructor-podiums", "all-time", "constructor", "Podiums", "podiums", "career"),
    ("constructor-super-wins", "all-time", "constructor", "Super wins", "super wins", "career"),
    ("driver-season-wins", "season", "driver", "Most wins in a season", "wins", "season"),
    ("driver-season-points", "season", "driver", "Most points in a season", "points", "season"),
    ("driver-season-fastest-laps", "season", "driver", "Most fastest laps in a season", "fastest laps", "season"),
    ("driver-season-super-wins", "season", "driver", "Most super wins in a season", "super wins", "season"),
    ("constructor-season-wins", "season", "constructor", "Most wins in a season", "wins", "season"),
    ("constructor-season-points", "season", "constructor", "Most points in a season", "points", "season"),
    ("constructor-season-super-wins", "season", "constructor", "Most super wins in a season",
     "super wins", "season"),
    ("driver-margin", "margins", "driver", "Biggest drivers' title margin", "points clear", "margin"),
    ("driver-closest", "margins", "driver", "Closest drivers' title", "points clear", "margin"),
    ("constructor-margin", "margins", "constructor", "Biggest constructors' title margin", "points clear", "margin"),
    ("constructor-closest", "margins", "constructor", "Closest constructors' title", "points clear", "margin"),
    ("constructor-one-twos", "podiums", "constructor", "One-twos", "one-twos", "career"),
    ("constructor-doubles", "podiums", "constructor", "Double podiums", "double podiums", "career"),
    ("constructor-season-one-twos", "podiums", "constructor", "Most one-twos in a season", "one-twos", "season"),
    ("constructor-season-doubles", "podiums", "constructor", "Most double podiums in a season",
     "double podiums", "season"),
)
HALL_KEYS = tuple(r[0] for r in HALL_RECORDS)
# The records that count fastest laps, and so super wins: most seasons do
# not record their laps yet, and these say how many they are counted in
# (Sam, 2026-12-05: "this is data I have, just not in the database yet").
_HALL_LAPS = {"driver-fastest-laps": "fl", "driver-season-fastest-laps": "fl",
              "driver-super-wins": "super", "driver-season-super-wins": "super",
              "constructor-super-wins": "super", "constructor-season-super-wins": "super"}
# The figures of a driver that the drivers' history records, by the word a
# hall record counts them in: a figure that differs keeps its mark (PLAN.md
# 4.9, item 7). Titles and starts are on no record of Sam's; super wins
# are, but the record is the figure there, so it cannot differ.
_DRIVER_RECORDED = {"wins": "wins", "podiums": "podiums", "fl": "fastest_laps"}
_TEAM_RECORDED = {"wins": "wins", "podiums": "podiums", "points": "points"}


def _placed(rows, ascending=False):
    """Rows already in order, each given its place. Rows level on the
    figure share the place: a record held jointly is held by both."""
    last, place = object(), 0
    for i, r in enumerate(rows, 1):
        if r["value"] != last:
            place, last = i, r["value"]
        r["place"] = place
    return rows


def _driver_mark(did, figure, picked):
    """The hover text where the drivers' history gives a driver's career
    figure otherwise than the results do, or ''. Only where the record's
    span lies inside the championships shown."""
    fig = _DRIVER_RECORDED.get(figure)
    rec = engine.career_record(did, fig) if fig else None
    if rec is None:
        return ""
    if not any(engine.in_record_span(se["id"], rec["through_season_id"])
               for s in picked for se in s["seasons"]):
        return ""
    return engine.record_flag("driver", did, fig)


def _entry_mark(te, figure):
    """The hover text where the teams' history gives one season entry's
    figure otherwise than the results do, or ''."""
    fig = _TEAM_RECORDED.get(figure)
    return engine.record_flag("team_entry", te["id"], fig) if fig and te else ""


def _hall_drivers(series):
    """[career row] of every driver of the championships shown: the
    Paddock's own rows, so the hall and the list cannot disagree."""
    numbers = lineups()[1]
    picked = _picked(series)
    out = []
    for r in paddock_drivers(series):
        if not r["career"]:
            continue
        te = r.get("paint")
        no = r["no"] if r["no"] is not None else (numbers.get((te["id"], r["id"])) if te else None)
        f = r["f"]
        out.append({"kind": "driver", "id": r["id"], "driver": drivers()[r["id"]], "te": te, "no": no,
                    "gone": r["gone"], "titles": f["titles"] or 0, "wins": f["wins"] or 0,
                    "podiums": f["podiums"] or 0, "starts": f["starts"] or 0,
                    "fl": f["fl"] or 0, "super": f["super"] or 0,
                    "unsure": {"fl": r["fl_unknown"], "super": r["unknown"]},
                    "marks": {k: _driver_mark(r["id"], k, picked) for k in _DRIVER_RECORDED}})
    return out


def _hall_constructors(series):
    """[career row] of every constructor of the championships shown, with
    the figures championship_view counts, summed across championships."""
    F, idx = franchises(), season_index()
    rows = {}
    for s in _picked(series):
        for r in _cv(s)["constructors"]:
            f = F.get(r["id"])
            if f is None:
                continue
            row = rows.setdefault(r["id"], {
                "kind": "constructor", "id": r["id"], "name": f["original_name"],
                "country": f["country"], "gone": f["status"] != "active",
                "logo": _upload(f["logo_image"]), "te": None, "te_key": None, "entries": [],
                "titles": 0, "crowns": 0, "wins": 0, "podiums": 0, "seasons": 0,
                "one_two": 0, "dbl": 0, "super": 0, "unsure": {"super": 0}})
            for k in ("titles", "crowns", "wins", "podiums", "seasons"):
                row[k] += r[k] or 0
            for k in ("one_two", "dbl", "super"):
                row[k] += r["x"][k]
            row["unsure"]["super"] += r["x"]["unknown"]
            for n, c in r["cells"].items():
                te = c["te"]
                row["entries"].append(te)
                key = ((idx[te["season_id"]][1]["yn"] or 0) if te["season_id"] in idx else 0, te["id"])
                if row["te_key"] is None or key > row["te_key"]:
                    row["te"], row["te_key"] = te, key
    out = []
    for row in rows.values():
        marks = {}
        for fig in ("wins", "podiums"):
            said = []
            for te in row["entries"]:
                text = _entry_mark(te, fig)
                if text and te["season_id"] in idx:
                    s, se = idx[te["season_id"]]
                    said.append("%s season %d, %s: %s" % (s["name"], se["n"], te["name"], text))
            marks[fig] = " ".join(said)
        row["marks"] = marks
        out.append(row)
    return out


def _season_rows(series):
    """The final tables of every finished season shown: [(series, season,
    driver rows, team rows)]."""
    out = []
    for s in _picked(series):
        for se in s["seasons"]:
            if not se["done"]:
                continue
            d_rows, t_rows, _u, total = engine.compute_standings(se["id"])
            if total:
                out.append((s, se, d_rows, t_rows))
    return out


def _podium_pairs():
    """{team_entry id: (one-twos, double podiums)}: the races in which one
    season entry took two steps of the podium, counted as championship_view
    counts them for a lineage."""
    def build():
        by_race = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in db().execute("""
                SELECT race_id, team_entry_id AS te, finish_position AS pos FROM race_result
                WHERE status = 'classified' AND finish_position BETWEEN 1 AND 3"""):
            by_race[r["race_id"]][r["te"]].append(r["pos"])
        out = collections.defaultdict(lambda: [0, 0])
        for teams in by_race.values():
            for te, positions in teams.items():
                out[te][0] += 1 in positions and 2 in positions
                out[te][1] += len(positions) >= 2
        return dict(out)
    return _memo("podium_pairs", build)


def _season_holder(te):
    """A constructor as it holds a record of one season: under the name it
    raced as that season, in that season's livery, with that season's
    badge where one is stored, else its lineage's."""
    f = franchises().get(te["franchise_id"]) or {}
    return {"kind": "constructor", "id": te["franchise_id"], "name": te["name"], "te": te,
            "country": f.get("country"), "gone": f.get("status") != "active",
            "logo": _upload(te["logo"]) or _upload(f.get("logo_image"))}


def _hall_cover(what, known, of, finished):
    """What a record of fastest laps or super wins covers, in words, or ''
    when it covers every season shown. Sam has the laps of the others and
    will enter them (2026-12-05): the record fills in as he does. A career
    counts the laps, and the super wins they make, of a season that records
    only some of them, so it says "in full"; a single-season record leaves
    such a season out."""
    if not of or known >= of:
        return ""
    word = "finished season" if finished else "season"
    why = ", and a super win needs one" if what == "super" else ""
    full = "" if finished else " in full"
    if of == 1:
        return "Not counted%s yet: the %s shown does not record every fastest lap%s." % (full, word, why)
    if not known:
        return ("Not counted%s yet: none of the %d %ss shown records every fastest lap%s."
                % (full, of, word, why))
    rest = ("The other one does not record every fastest lap yet" if of - known == 1 else
            "The other %d do not record every fastest lap yet" % (of - known))
    return "Counted%s in %d of %d %ss. %s%s." % (full, known, of, word, rest, why)


def hall_records(series=None):
    """{record key: record}, each with every row in order and its place.
    A record is a dict: key, group, kind, title, unit, scope, rows."""
    def build():
        D, E, T = drivers(), entries(), _titles()
        numbers = lineups()[1]
        order = {s["id"]: i for i, s in enumerate(all_series())}
        rows = {k: [] for k in HALL_KEYS}

        # -- careers. `unsure`: the seasons a holder raced in that do not
        # record their fastest laps, so the figure is not the whole of it.
        drv = _hall_drivers(series)
        for key, fig in (("titles", "titles"), ("wins", "wins"), ("podiums", "podiums"),
                         ("starts", "starts"), ("fastest-laps", "fl"), ("super-wins", "super")):
            for d in drv:
                if d[fig]:
                    rows["driver-" + key].append(dict(d, value=d[fig], flag=d["marks"].get(fig, ""),
                                                      unsure=d["unsure"].get(fig, 0)))
        con = _hall_constructors(series)
        for key, fig in (("titles", "titles"), ("crowns", "crowns"), ("wins", "wins"),
                         ("podiums", "podiums"), ("one-twos", "one_two"), ("doubles", "dbl"),
                         ("super-wins", "super")):
            for c in con:
                if c[fig]:
                    rows["constructor-" + key].append(dict(c, value=c[fig], flag=c["marks"].get(fig, ""),
                                                           unsure=c["unsure"].get(fig, 0)))

        # -- one season's fastest laps and super wins, as championship_view
        # counts them season by season; only where the season can give them.
        laps, sups, te_sups = {}, {}, {}
        for s in _picked(series):
            cv = _cv(s)
            for r in cv["drivers"]:
                for sid, n in r["x"]["fl_by"].items():
                    laps[(r["id"], sid)] = n
                for sid, n in r["x"]["sup_by"].items():
                    sups[(r["id"], sid)] = n
            for r in cv["constructors"]:
                te_sups.update(r["x"]["sup_by"])
        lap_marks = {(c["driver_id"], c["season_id"]): c["text"] for c in engine.contradictions()
                     if c["figure"] == "fl_points" and c.get("driver_id")}

        # -- seasons: the final tables
        pairs = _podium_pairs()
        finished = _season_rows(series)
        for s, se, d_rows, t_rows in finished:
            lapped, supered = engine.fl_known(se["id"]), engine.super_wins_known(se["id"])
            where = {"series": s, "season": se}
            for d in d_rows:
                if d["id"] not in D:
                    continue
                te = E.get(d["te"])
                base = dict(where, kind="driver", id=d["id"], driver=D[d["id"]], te=te,
                            no=numbers.get((d["te"], d["id"])), gone=D[d["id"]]["status"] == "retired")
                if d["wins"]:
                    rows["driver-season-wins"].append(dict(base, value=d["wins"], of=se["rounds"], flag=""))
                if d["points"]:
                    rows["driver-season-points"].append(dict(base, value=d["points"], flag=""))
                n = laps.get((d["id"], se["id"]), 0) if lapped else 0
                if n:
                    rows["driver-season-fastest-laps"].append(dict(
                        base, value=n, of=se["rounds"], flag=lap_marks.get((d["id"], se["id"]), "")))
                n = sups.get((d["id"], se["id"]), 0) if supered else 0
                if n:
                    rows["driver-season-super-wins"].append(dict(base, value=n, of=se["rounds"], flag=""))
            for t in t_rows:
                te = E.get(t["id"])
                if te is None:
                    continue
                base = dict(where, **_season_holder(te))
                if t["wins"]:
                    rows["constructor-season-wins"].append(dict(base, value=t["wins"], of=se["rounds"],
                                                                flag=_entry_mark(te, "wins")))
                if t["points"]:
                    rows["constructor-season-points"].append(dict(base, value=t["points"],
                                                                  flag=_entry_mark(te, "points")))
                n = te_sups.get(te["id"], 0) if supered else 0
                if n:
                    rows["constructor-season-super-wins"].append(dict(base, value=n, of=se["rounds"], flag=""))
                one_two, dbl = pairs.get(te["id"], (0, 0))
                if one_two:
                    rows["constructor-season-one-twos"].append(dict(base, value=one_two, flag=""))
                if dbl:
                    rows["constructor-season-doubles"].append(dict(base, value=dbl, flag=""))

            # -- title margins: the champion against second place
            if len(d_rows) > 1 and d_rows[0]["id"] in D:
                a, b = d_rows[0], d_rows[1]
                rows["driver-margin"].append(dict(
                    where, kind="driver", id=a["id"], driver=D[a["id"]], te=E.get(a["te"]),
                    no=numbers.get((a["te"], a["id"])), gone=D[a["id"]]["status"] == "retired",
                    value=a["points"] - b["points"], flag="",
                    second=D.get(b["id"]), second_te=E.get(b["te"])))
            t = T.get(se["id"], {})
            pts = {x["id"]: x["points"] for x in t_rows}
            second = next((k for k, v in t.get("trank", {}).items() if v == 2), None)
            wcc = E.get(t.get("wcc"))
            if wcc and second in pts:
                rows["constructor-margin"].append(dict(
                    where, value=pts.get(wcc["id"], 0) - pts[second], flag="",
                    second_team=E.get(second), **_season_holder(wcc)))

        # -- how many seasons the lap records are counted in
        raced = [se for s in _picked(series) for se in s["seasons"] if se["run"]]
        done = [se for _s, se, _d, _t in finished]
        spans = {r["through_season_id"] for r in engine.recorded_rows()
                 if r["subject"] == "driver" and r["season_id"] is None and r["figure"] == "super_wins"}

        def counted(key, se):
            if _HALL_LAPS[key] == "fl":
                return engine.fl_known(se["id"])
            # A driver's career super wins are on record in the roster
            # where it covers the season; a season's own, or a
            # constructor's, only where its rounds can give them.
            return engine.super_wins_known(se["id"]) or (
                key == "driver-super-wins" and any(engine.in_record_span(se["id"], t) for t in spans))

        by_name = lambda r: (r["driver"]["full_name"] if r["kind"] == "driver" else r["name"]).lower()
        when = lambda r: (order.get(r["series"]["id"], 99), r["season"]["n"]) if "season" in r else (0, 0)
        out = {}
        for key, group, kind, title, unit, scope in HALL_RECORDS:
            rs = rows[key]
            if key == "driver-closest":
                rs = [dict(r) for r in rows["driver-margin"]]
            elif key == "constructor-closest":
                rs = [dict(r) for r in rows["constructor-margin"]]
            closest = key.endswith("-closest")
            if closest:
                rs.sort(key=lambda r: (r["value"], when(r)))
            elif scope == "career":
                rs.sort(key=lambda r: (-r["value"], -r.get("wins", 0), -r.get("podiums", 0), by_name(r)))
            else:
                rs.sort(key=lambda r: (-r["value"], when(r)))
            cover = ""
            if key in _HALL_LAPS:
                pool = raced if scope == "career" else done
                cover = _hall_cover(_HALL_LAPS[key], sum(1 for se in pool if counted(key, se)),
                                    len(pool), scope != "career")
            out[key] = {"key": key, "group": group, "kind": kind, "title": title, "unit": unit,
                        "scope": scope, "closest": closest, "rows": _placed(rs, closest),
                        "laps": _HALL_LAPS.get(key), "cover": cover}
        return out
    return _memo(("hall", series["id"] if series else 0), build)


def hall_view(series=None):
    """The Hall of fame (PLAN.md 4.9): the wall of champions, the records in
    their four groups, and 2.0's champions and leaders tables, full size."""
    recs = hall_records(series)
    picked = _picked(series)
    wall = []
    for s in picked:
        roll = roll_of_honour(s)
        wall.append({"series": s, "roll": roll,
                     "titles": sum(1 for r in roll if r["wdc"]),
                     "crowns": sum(1 for r in roll if r["crown"])})
    groups = []
    for key, title, lede in HALL_GROUPS:
        mine = [r for r in recs.values() if r["group"] == key]
        groups.append({"key": key, "title": title, "lede": lede,
                       "drivers": [r for r in mine if r["kind"] == "driver"],
                       "constructors": [r for r in mine if r["kind"] == "constructor"]})
    # 2.0's leaders tables, full size: the ten with the most wins.
    by_wins = lambda r: (-r["wins"], -r["podiums"], -r["titles"],
                         (r["driver"]["full_name"] if r["kind"] == "driver" else r["name"]).lower())
    most_wins = sorted((d for d in _hall_drivers(series) if d["wins"]), key=by_wins)[:10]
    most_successful = sorted((c for c in _hall_constructors(series) if c["wins"]), key=by_wins)[:10]
    return {"series": series, "picked": picked, "wall": wall, "groups": groups, "records": recs,
            "most_wins": most_wins, "most_successful": most_successful,
            "champions": [{"series": w["series"], "roll": list(reversed(w["roll"]))} for w in wall],
            "crowns": sum(w["crowns"] for w in wall), "titles": sum(w["titles"] for w in wall)}


# ---------------------------------------------------------------------------
#  Race control (3.0, stage 6, PLAN.md 4.11)
# ---------------------------------------------------------------------------
# The two seats of a car and what a contract in each is called. A contract
# with no seat is a reserve (app._contract_form_fields).
SEATS = (("1", "Lead"), ("2", "Second"))
DRIVER_STATES = (("active", "Active"), ("benched", "Benched"), ("retired", "Retired"))


def market_season():
    """(series, season) the Driver market opens on: the newest running
    season of the first championship that has one, else the newest season
    of the world, else (None, None)."""
    for s in all_series():
        running = [se for se in s["seasons"] if not se["done"]]
        if running:
            return s, running[-1]
    best = None
    for s in all_series():
        for se in s["seasons"]:
            key = (se["yn"] or 0, se["n"])
            if best is None or key > best[0]:
                best = (key, s, se)
    return (best[1], best[2]) if best else (None, None)


def _last_signed(se):
    """{driver id: the season entry a driver was last signed to before this
    season}: by year, then by season, in any championship."""
    here = (se["yn"] or 0, se["n"], se["id"])
    out = {}
    for r in db().execute("""
            SELECT c.driver_id, c.team_entry_id, s.id AS sid, s.season_number AS n,
                   y.year_number AS yn
            FROM contract c JOIN team_entry te ON te.id = c.team_entry_id
            JOIN season s ON s.id = te.season_id LEFT JOIN year y ON y.id = s.year_id
            WHERE s.id != ?""", (se["id"],)):
        key = (r["yn"] or 0, r["n"], r["sid"])
        if key < here and (r["driver_id"] not in out or key > out[r["driver_id"]][0]):
            out[r["driver_id"]] = (key, r["team_entry_id"])
    E, idx = entries(), season_index()
    found = {}
    for did, (_k, te_id) in out.items():
        te = E.get(te_id)
        hit = idx.get(te["season_id"]) if te else None
        if te and hit:
            found[did] = {"te": te, "series": hit[0], "n": hit[1]["n"]}
    return found


def rounds_words(first, last):
    """A contract's rounds in words (app.rounds_words): None when it is the
    whole season, so a page says nothing about an ordinary contract."""
    if first is None and last is None:
        return None
    if first is None:
        return "until round %d" % last
    if last is None:
        return "from round %d" % first
    return "round %d" % first if first == last else "rounds %d to %d" % (first, last)


def open_rounds(held, rounds):
    """The runs of rounds of a seat nobody holds (3.0 stage 7): [(first,
    last)], None at an open end, given the contracts in it (with "first"
    and "last") and the season's round numbers. A seat nobody holds is
    [(None, None)]; one held until round 6 of 10 is [(7, None)]."""
    end = rounds[-1] if rounds else None
    start = rounds[0] if rounds else 1
    out, cursor = [], start
    for c in sorted(held, key=lambda c: c["first"] or 0):
        a = c["first"] or start
        if a > cursor:
            out.append((None if cursor == start else cursor, a - 1))
        if c["last"] is None:
            return out
        cursor = max(cursor, c["last"] + 1)
    if end is None or cursor <= end:
        out.append((None if cursor == start else cursor, None))
    return out


def market_view(series, n):
    """The Driver market of one season (PLAN.md 4.11): every team as a card
    in its livery with its seats (lead, second, reserves), the free agents
    beside the board, every seat a driver can be signed or moved to, and
    who arrived and who left since the season before (the season page's
    own reading, _comings). None when the season does not exist."""
    seasons = series["seasons"]
    i = next((k for k, s in enumerate(seasons) if s["n"] == n), None)
    if i is None:
        return None
    se = seasons[i]
    sid = se["id"]
    D, staff = drivers(), staff_by_entry()
    teams = list(entries_by_season().get(sid, []))
    # A finished season's teams stand in the order they finished; a running
    # one's by name, as the season's Grid has them.
    ranks = engine.constructor_ranks(sid)[0] if se["done"] and teams else {}
    teams.sort(key=lambda e: (ranks.get(e["id"], 10 ** 6), e["name"].lower()))
    by_te = {}
    rounds = [r["rnd"] for r in season_races(sid)]
    end = rounds[-1] if rounds else None
    # Rounds raced under each contract: such a contract stays with its team
    # (app._raced_for), so the market offers no release for it, only a
    # release after a round (3.0 stage 7, PLAN.md 4.13).
    raced = {}
    for r in db().execute("""
            SELECT rr.driver_id, rr.team_entry_id, race.round_number FROM race_result rr
            JOIN race ON race.id = rr.race_id WHERE race.season_id = ?
            ORDER BY race.round_number""", (sid,)):
        raced.setdefault((r[0], r[1]), []).append(r[2])
    for r in db().execute("""
            SELECT c.* FROM contract c JOIN team_entry te ON te.id = c.team_entry_id
            WHERE te.season_id = ? ORDER BY c.priority_order IS NULL, c.priority_order,
            COALESCE(c.first_round, 0), c.id""", (sid,)):
        d = D.get(r["driver_id"]) or {}
        mine = [n for n in raced.get((r["driver_id"], r["team_entry_id"]), [])
                if engine.covers(r["first_round"], r["last_round"], n)]
        # After which rounds it can end: from the last round raced under it
        # (or its first) up to the round before its last.
        lo = max([r["first_round"] or (rounds[0] if rounds else 1)] + mine[-1:])
        hi = (r["last_round"] if r["last_round"] is not None else end)
        after = [n for n in rounds if lo <= n and hi is not None and n < hi]
        by_te.setdefault(r["team_entry_id"], []).append({
            "id": r["id"], "did": r["driver_id"], "name": d.get("full_name") or "?",
            "nat": d.get("nationality"), "status": d.get("status") or "active",
            "no": r["race_number"], "role": r["role"], "seat": r["priority_order"],
            "shown": role_shown(r["role"], r["priority_order"],
                                (entries().get(r["team_entry_id"]) or {}).get("numbered")),
            "sub": (r["role"] or "").strip().lower() == SUBSTITUTION.lower(),
            "salary": r["salary"], "years": r["duration_years"], "te_id": r["team_entry_id"],
            "first": r["first_round"], "last": r["last_round"],
            "rounds": rounds_words(r["first_round"], r["last_round"]),
            "raced": len(mine), "upto": mine[-1] if mine else None, "after": after})
    cards = []
    for te in teams:
        cs = by_te.get(te["id"], [])
        seats = []
        for key, _label in SEATS:
            label = seat_name(key, te["numbered"])
            held = [c for c in cs if str(c["seat"]) == key]
            # Whom a driver stands in for: the same other driver in the seat
            # before and after their rounds (app._stand_ins, Sam on stage 7).
            for c in held:
                if c["first"] is None or c["last"] is None:
                    continue
                before = [o for o in held if o["last"] is not None and o["last"] < c["first"]]
                after = [o for o in held if o["first"] is not None and o["first"] > c["last"]]
                if before and after:
                    b = max(before, key=lambda o: o["last"])
                    a = min(after, key=lambda o: o["first"])
                    if b["did"] == a["did"] != c["did"]:
                        c["stands_for"] = b["name"]
            gaps = [{"first": a, "last": b, "words": rounds_words(a, b),
                     "value": "%d:%s:%s:%s" % (te["id"], key, a or "", b or "")}
                    for a, b in open_rounds(held, rounds)]
            seats.append({"key": key, "label": label, "held": held, "open": gaps,
                          "c": held[0] if held else None, "value": "%d:%s" % (te["id"], key)})
        fr = franchises().get(te["franchise_id"]) or {}
        cards.append({"te": te, "seats": seats, "reserves": [c for c in cs if c["seat"] is None],
                      "reserve_value": "%d:r" % te["id"], "rank": ranks.get(te["id"]),
                      "logo": _upload(te["logo"]) or _upload(fr.get("logo_image")),
                      "country": fr.get("country"), "staff": staff.get(te["id"], [])})
    # A free agent has no contract that runs to the season's end: a driver
    # released after a round is free from the next (3.0 stage 7).
    ends = {}
    for cs in by_te.values():
        for c in cs:
            ends.setdefault(c["did"], []).append(c["last"])
    signed = {did for did, lasts in ends.items()
              if any(x is None or (end is not None and x >= end) for x in lasts)}
    last = _last_signed(se)
    free = [{"id": d["id"], "name": d["full_name"], "nat": d["nationality"],
             "no": d["preferred_number"], "status": d["status"] or "active",
             "last": last.get(d["id"]),
             "from": (max(ends[d["id"]]) + 1) if d["id"] in ends else None}
            for d in sorted(D.values(), key=lambda d: (d["full_name"] or "").lower())
            if d["id"] not in signed]
    known = [k for k, _l in DRIVER_STATES]
    groups = [{"key": k, "label": label,
               "rows": [f for f in free if f["status"] == k or (k == "active" and f["status"] not in known)]}
              for k, label in DRIVER_STATES]
    # Every place a driver can go: each seat, taken or not, and a reserve's
    # place at each team.
    targets, slots = [], []
    for card in cards:
        name = card["te"]["name"]
        for s in card["seats"]:
            whole = [h for h in s["held"] if h["first"] is None and h["last"] is None]
            seat_words = ("seat %s" % s["label"]) if card["te"]["numbered"] else ("%s seat" % s["label"].lower())
            targets.append({"value": s["value"], "label": "%s, %s" % (name, seat_words),
                            "taken": " and ".join(h["name"] for h in s["held"]) or None,
                            "swap": whole[0]["name"] if whole and len(s["held"]) == 1 else None})
            for gap in s["open"]:
                slots.append({"value": gap["value"], "label": "%s, %s%s" % (
                    name, seat_words, "" if gap["first"] is None and gap["last"] is None
                    else ", " + gap["words"])})
        targets.append({"value": card["reserve_value"], "label": "%s, a reserve" % name, "taken": None})
        slots.append({"value": card["reserve_value"], "label": "%s, a reserve" % name})
    contracts = [c for cs in by_te.values() for c in cs]
    return {"series": series, "se": se, "i": i, "cards": cards, "free": groups,
            "free_n": len(free), "targets": targets, "slots": slots, "contracts": len(contracts),
            "rounds": rounds,
            "seats": 2 * len(cards),
            "open": sum(1 for c in cards for s in c["seats"] if not s["held"]),
            "reserves": sum(len(c["reserves"]) for c in cards),
            "moves": _comings(series, i),
            "drivers": sorted(D.values(), key=lambda d: (d["full_name"] or "").lower()),
            "money": bool(core and core.money_on())}


def overview_view():
    """Race control's Overview (PLAN.md 4.11): what needs you. The running
    seasons, each with its next round to enter and what it has; the running
    seasons with no calendar; the data checks that are open (Data health's
    own, app.health_checks)."""
    running = []
    for s in all_series():
        for se in s["seasons"]:
            if se["done"]:
                continue
            races = season_races(se["id"])
            done = {r["race_id"] for r in db().execute(
                "SELECT DISTINCT rr.race_id FROM race_result rr JOIN race r ON r.id = rr.race_id "
                "WHERE r.season_id = ?", (se["id"],))}
            live = [r for r in races if not r["cancelled"]]
            nxt = next((r for r in live if r["id"] not in done), None)
            teams = entries_by_season().get(se["id"], [])
            seats = lineups()[0]
            running.append({"series": s, "se": se, "next": nxt, "rounds": len(live),
                            "run": sum(1 for r in live if r["id"] in done),
                            "teams": len(teams),
                            "signed": sum(len(seats.get(t["id"], [])) for t in teams)})
    checks = []
    for title, _icon, _blurb, rows in (core.health_checks() if core else []):
        for label, n, total, href, _note in rows:
            if n:
                checks.append({"group": title, "label": label, "n": n, "total": total, "href": href,
                               "contradiction": title == "Contradictions"})
    return {"running": running, "no_calendar": [r for r in running if not r["rounds"]],
            "checks": checks, "contradictions": sum(c["n"] for c in checks if c["contradiction"])}


def staff_check(sid):
    """The season desk's staff check (PLAN.md 4.4 and 4.11; 1.6's "Staff
    check"): every team entered in season `sid`, with the CEOs and Technical
    Directors whose posts cover the season. A post still open carries on by
    itself, so the check is a chance to see someone who should have left:
    an open post can be ended at this season. A team with nobody in post, or
    with no CEO or no Technical Director, says so."""
    se = db().execute("SELECT * FROM season WHERE id = ?", (sid,)).fetchone()
    if se is None:
        return []
    span = core.season_span(se)
    people = _people()
    E = entries()
    teams = sorted((e for e in E.values() if e["season_id"] == sid), key=lambda e: (e["name"] or "").lower())
    by_fr = {}
    for a in db().execute("SELECT * FROM appointment WHERE franchise_id IN (SELECT franchise_id "
                          "FROM team_entry WHERE season_id = ?) ORDER BY id", (sid,)):
        start, end = core.appointment_span(a)
        if core.ranges_overlap(start, end, *span):
            by_fr.setdefault(a["franchise_id"], []).append(a)
    out = []
    for te in teams:
        posts = []
        for a in by_fr.get(te["franchise_id"], []):
            p = people.get(a["staff_id"]) or {}
            role = a["role"] or p.get("role")
            posts.append({"appt": a["id"], "id": a["staff_id"], "name": p.get("full_name") or "?",
                          "role": role_label(role), "part": staff_part(role),
                          "open": a["end_year_id"] is None})
        posts.sort(key=lambda x: (x["part"] != "ceos", x["name"]))
        parts = {x["part"] for x in posts}
        out.append({"te": te, "posts": posts,
                    "lacks": [w for k, w in (("ceos", "CEO"), ("directors", "Technical Director")) if k not in parts]})
    return out


def record_counts():
    """How many of each kind the record holds, for The record's index."""
    q = lambda t: db().execute("SELECT COUNT(*) FROM %s" % t).fetchone()[0]
    return {t: q(t) for t in ("driver", "staff", "franchise", "team_entry", "manufacturer",
                              "circuit", "championship", "era", "season", "race")}


def newsdesk_view(paper=None, year=None):
    """The Newsdesk (PLAN.md 4.11): every post, newest year first, each
    marked where it leads its issue (pinned, or as the newest headline);
    the papers with their latest cover and how many posts each carries.
    `paper` narrows the posts to one paper; "none" to posts filed under
    none. `year` (3.0 stage 7, PLAN.md 4.13) shows one year of them, the
    years as a bar newest first: a stored year number, "none" for the
    posts with no year, "all" for every year; empty, the newest year."""
    posts = _posts_all()
    leads = {}
    for p in news_papers():
        mine = [x for x in posts if x["paper_id"] == p["id"]]
        for i in _issues(mine):
            if i["lead"]:
                leads[i["lead"]["id"]] = i
    papers = [dict(cover=paper_cover(p), posts=sum(1 for x in posts if x["paper_id"] == p["id"]), **p)
              for p in news_papers()]
    shown = posts
    if paper == "none":
        shown = [x for x in posts if x["paper_id"] is None]
    elif paper:
        shown = [x for x in posts if x["pap"] and x["pap"]["slug"] == paper]
    by_year = {}
    for x in shown:                        # newest year first, no year last
        by_year.setdefault(x["yn"], []).append(x)
    years = [{"key": "none" if yn is None else str(yn), "label": "No year" if yn is None else "Year %s" % shown_year(yn),
              "short": "None" if yn is None else shown_year(yn), "n": len(rows)}
             for yn, rows in by_year.items()]
    keys = [y["key"] for y in years]
    year = year if year == "all" or year in keys else (keys[0] if keys else "all")
    if year != "all":
        shown = by_year[None if year == "none" else int(year)]
    return {"posts": shown, "total": len(posts), "papers": papers, "leads": leads,
            "years": years, "year": year, "in_paper": sum(y["n"] for y in years),
            "year_label": next((y["label"] for y in years if y["key"] == year), None),
            "unfiled": sum(1 for x in posts if x["paper_id"] is None),
            "pinned": sum(1 for x in posts if x["pinned"])}
