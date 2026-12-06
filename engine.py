"""The scoring engine: who finished where, with how many points, and
everything derived from it.

Moved out of app.py on 2026-11-16, unchanged, so that the code which
decides places, points, titles, licences and bans can be read on its own,
and checked by a script without starting the app. app.py imports every
name here; the routes and pages stay there.

What lives here:
  rules        the catalogue, and a season's value for one rule
  scoring      points scheme, scoring switches, the super-win rule,
               compute_standings and rank_by_countback (countback, shared
               places), constructor_ranks, titles
  totals       the rebuilds of every cached figure derived from results
  licence      the Super Licence classes and points
  penalties    the tally, the ledger, bans

The database connection comes from app.py: it calls bind() with its own
get_flask_db, so the tests' redirect of DATABASE_PATH reaches this module
too, and there is one connection per request, not two.
"""
from flask import g

# The built-in points scheme, for a season and an era that name none.
DEFAULT_POINTS_SCHEME = "25,18,15,12,10,8,6,4,2,1"

_db_getter = None


def bind(db_getter):
    """Called once by app.py with its get_flask_db."""
    global _db_getter
    _db_getter = db_getter


def get_flask_db():
    """The request's database connection, as app.py opens it."""
    if _db_getter is None:
        raise RuntimeError("engine.bind() was not called: import app first")
    return _db_getter()


def team_entry_stats(te_id, season_id=None):
    """Compute rich team stats from race results for one team entry.
    A Crown Championship is both titles - drivers' and teams' - taken in
    the same season by the same team (needs season_id)."""
    db = get_flask_db()
    rows = db.execute("""
        SELECT rr.race_id, rr.driver_id, rr.finish_position, rr.status, rr.fastest_lap,
               rr.start_position, te.season_id
        FROM race_result rr JOIN team_entry te ON te.id = rr.team_entry_id
        WHERE rr.team_entry_id = ?
    """, (te_id,)).fetchall()

    p1 = p2 = p3 = super_wins = 0
    by_race = {}
    for r in rows:
        cls = r["status"] == "classified"
        pos = r["finish_position"]
        if cls and pos == 1:
            p1 += 1
            if is_super_win(super_win_rule(r["season_id"]), pos, r["status"],
                            r["fastest_lap"], r["start_position"]):
                super_wins += 1
        elif cls and pos == 2:
            p2 += 1
        elif cls and pos == 3:
            p3 += 1
        if cls and pos:
            by_race.setdefault(r["race_id"], []).append(pos)

    one_two = 0
    double_podium = 0
    for positions in by_race.values():
        top = sorted(p for p in positions if p <= 3)
        if 1 in positions and 2 in positions:
            one_two += 1
        if len(top) >= 2:
            double_podium += 1

    # A season whose races do not say who set the fastest lap has super
    # wins nobody can count, where its rule needs the lap: None, which the
    # page shows as not known. A pole-and-win season is counted as ever.
    entry = db.execute("SELECT season_id FROM team_entry WHERE id = ?", (te_id,)).fetchone()
    if entry is not None and not super_wins_known(entry["season_id"]):
        super_wins = None
    stats = {
        "wins": p1, "p1": p1, "p2": p2, "p3": p3,
        "podiums": p1 + p2 + p3, "super_wins": super_wins,
        "one_two": one_two, "double_podium": double_podium, "crowns": 0,
    }
    if season_id:
        # A Crown is both titles in one season. This used to compare the
        # champion DRIVER's id against a TEAM ENTRY id - different id spaces,
        # both small autoincrement integers, so it fired on collisions.
        wcc, wdc = team_entry_titles(te_id, season_id)
        stats["crowns"] = 1 if (wcc and wdc) else 0
    return stats


def recompute_constructor_stats(franchise_ids=(), manufacturer_ids=()):
    """Rebuild cached constructor totals from the results themselves.

    The same rule the drivers follow: if a figure can be derived, derive
    it. These three were increments, and an increment drifts - ending a
    season twice counts it twice, and editing or deleting a result after
    the season closed subtracts nothing. A driver self-heals at the next
    season end; a franchise never did.

    stat_championships counts seasons this lineage finished top of the
    MERGED order, so a recorded wcc_position decides the title here the
    same way it decides it on every page.

    Called at season end for the constructors that raced, and callable
    over everything for a repair pass.
    """
    db = get_flask_db()
    invalidate_standings()          # read the results as they are now

    for fid in sorted(set(franchise_ids)):
        db.execute("""
            UPDATE franchise SET
                stat_total_wins = (
                    SELECT COUNT(*) FROM race_result rr
                    JOIN team_entry te ON te.id = rr.team_entry_id
                    WHERE te.franchise_id = franchise.id AND rr.finish_position = 1
                      AND rr.status = 'classified'),
                stat_total_podiums = (
                    SELECT COUNT(*) FROM race_result rr
                    JOIN team_entry te ON te.id = rr.team_entry_id
                    WHERE te.franchise_id = franchise.id AND rr.finish_position <= 3
                      AND rr.status = 'classified')
            WHERE id = ?
        """, (fid,))

    for mid in sorted(set(manufacturer_ids)):
        db.execute("""
            UPDATE manufacturer SET
                stat_total_wins = (
                    SELECT COUNT(*) FROM race_result rr
                    JOIN team_entry te ON te.id = rr.team_entry_id
                    WHERE te.manufacturer_id = manufacturer.id AND rr.finish_position = 1
                      AND rr.status = 'classified'),
                stat_total_podiums = (
                    SELECT COUNT(*) FROM race_result rr
                    JOIN team_entry te ON te.id = rr.team_entry_id
                    WHERE te.manufacturer_id = manufacturer.id AND rr.finish_position <= 3
                      AND rr.status = 'classified')
            WHERE id = ?
        """, (mid,))

    if franchise_ids:
        # Titles cannot be counted in SQL: the merged order needs the
        # recorded position and the reconstruction together.
        won = {}
        for srow in db.execute("SELECT id FROM season WHERE is_completed = 1"):
            _ranks, order = constructor_ranks(srow["id"])
            if not order:
                continue
            top = db.execute("SELECT franchise_id FROM team_entry WHERE id = ?",
                             (order[0],)).fetchone()
            if top and top["franchise_id"]:
                won[top["franchise_id"]] = won.get(top["franchise_id"], 0) + 1
        for fid in sorted(set(franchise_ids)):
            db.execute("UPDATE franchise SET stat_championships = ? WHERE id = ?",
                       (won.get(fid, 0), fid))


def constructor_ranks(season_id, team_rows=None):
    """The final constructor order for one season, as a single ranking.

    A recorded `team_entry.wcc_position` is the fact; compute_standings
    only reconstructs one from today's points scheme, and where the two
    disagree the record wins. Everything that needs to know who finished
    where reads this, so two pages cannot answer the question
    differently - which is exactly how a crown once appeared beside a
    recorded second place.

    The merge RENUMBERS rather than layers. Writing one position by hand
    is an ordinary action - the team form offers a plain number field -
    and layering left a season with a recorded 2 and no recorded 1 with
    nobody at position 1 at all, so it lost its champion on every page
    at once. After renumbering somebody always holds 1, and a partial
    record degrades to "these few are pinned, the rest follow on
    points".

    Returns (ranks, order): {team_entry_id: 1..n} and the ids in
    finishing order. order[0] is the champion where the season has one.
    """
    cache = g.setdefault("_ranks_cache", {})
    if season_id in cache:
        return cache[season_id]

    db = get_flask_db()
    if team_rows is None:
        _d, team_rows, _u, _t = compute_standings(season_id)
    recorded = {r["id"]: r["wcc_position"] for r in db.execute(
        "SELECT id, wcc_position FROM team_entry "
        "WHERE season_id = ? AND wcc_position IS NOT NULL", (season_id,))}
    computed = {r["id"]: i + 1 for i, r in enumerate(team_rows)}
    points = {r["id"]: r["points"] for r in team_rows}

    # An entry can carry a recorded finish and no results behind it; it
    # still belongs in the order. /health flags that separately.
    ids = list(computed) + [i for i in recorded if i not in computed]

    # An assignment, not a sort. Sorting on "recorded position, else
    # computed rank" reads plausibly and is wrong: record one team as
    # SECOND and nobody else claims first, so the renumber promotes them
    # straight back to first - the opposite of what was typed. Recorded
    # entries take the slots they name; everyone else fills the gaps
    # that are left, in the order the points put them.
    slots = {}
    for te, pos in sorted(recorded.items(), key=lambda kv: kv[1]):
        p = max(1, pos)
        while p in slots:           # two entries recorded at one position
            p += 1
        slots[p] = te

    rest = sorted((te for te in ids if te not in recorded),
                  key=lambda te: (computed.get(te, 10 ** 6), -points.get(te, 0)))
    p = 1
    for te in rest:
        while p in slots:
            p += 1
        slots[p] = te
        p += 1

    # Renumber to close any gap a recorded position left behind.
    order = [slots[k] for k in sorted(slots)]
    out = ({te: i + 1 for i, te in enumerate(order)}, order)
    cache[season_id] = out
    return out


def team_entry_titles(te_id, season_id):
    """(won_wcc, won_wdc) for one team entry in one season.

    WCC - the entry finished top of the merged constructor order, which
    respects a recorded wcc_position wherever one exists. Reading
    compute_standings alone here is what printed a crown beside a
    recorded second place: the hub had the merge and this did not.

    WDC - the drivers' champion that season raced for this entry. Resolved
    through race_result rather than compute_standings' driver rows, which
    carry a driver id and a team NAME but no team_entry id."""
    driver_standings, _teams, _, _ = compute_standings(season_id, 1.0)

    ranks, _order = constructor_ranks(season_id)
    wcc = ranks.get(te_id) == 1

    wdc = False
    if driver_standings:
        champ_driver = driver_standings[0]["id"]
        row = get_flask_db().execute("""
            SELECT rr.team_entry_id, COUNT(*) AS starts
            FROM race_result rr
            JOIN race r ON rr.race_id = r.id
            WHERE r.season_id = ? AND rr.driver_id = ?
            GROUP BY rr.team_entry_id
            ORDER BY starts DESC
            LIMIT 1
        """, (season_id, champ_driver)).fetchone()
        wdc = bool(row) and row["team_entry_id"] == te_id

    return wcc, wdc


def _parse_scheme(raw):
    try:
        out = [int(p.strip()) for p in (raw or "").split(",") if p.strip()]
    except ValueError:
        return None
    return out or None


def points_scheme(season_id=None):
    """The finishing-position points list, e.g. [25, 18, 15, ...].

    A season may carry its own. The championship has used four schemes
    over twenty seasons - the top step alone went 20, 24, 25 - so one
    global list cannot describe the history, and a standing computed
    under the wrong one is wrong by a few points per race. A season that
    names no scheme falls back to the app default, which is what every
    season does until the backfill gives it one.
    """
    # A season's own scheme, else its era's, else the built-in default.
    # There is no app-wide scheme any more: scoring belongs to an era, and
    # a season overrides it where the history says it changed mid-era.
    if season_id is not None:
        cache = g.setdefault("_scheme_cache", {})
        if season_id not in cache:
            row = get_flask_db().execute("""
                SELECT s.points_scheme AS own, e.points_scheme AS era
                FROM season s LEFT JOIN era e ON e.id = s.era_id
                WHERE s.id = ?""", (season_id,)).fetchone()
            cache[season_id] = ((_parse_scheme(row["own"]) or _parse_scheme(row["era"]))
                                if row else None)
        own = cache[season_id]
        if own:
            return own
    return _parse_scheme(DEFAULT_POINTS_SCHEME)


def season_scoring(season_id):
    """(fastest_lap_points_on, penalty_points_on) for one season, as its
    rules stand: the season's own switch, else its era's. Not set is off."""
    cache = g.setdefault("_scoring_cache", {})
    if season_id not in cache:
        cache[season_id] = (
            rule_is_on(rule_by_key("fl_points"),
                       season_rule_value(season_id, "fl_points")),
            rule_is_on(rule_by_key("penalty_points"),
                       season_rule_value(season_id, "penalty_points")))
    return cache[season_id]


# What the three settings of the super-win rule ask for, by position:
# (needs the fastest lap, needs pole). Read by position like a switch, so
# Settings can reword the options without changing what they mean.
SUPER_WIN_RULES = [(True, False), (False, True), (True, True)]


def super_win_rule(season_id):
    """(needs_fastest_lap, needs_pole) in one season, as its rules stand:
    the season's own setting, else its era's, else the first option -
    a win with the fastest lap, the user's own definition (2026-11-15)."""
    cache = g.setdefault("_super_cache", {})
    if season_id not in cache:
        rule = rule_by_key("super_win")
        opts = rule_options(rule) if rule is not None else []
        value = season_rule_value(season_id, "super_win")
        i = opts.index(value) if value in opts else 0
        cache[season_id] = SUPER_WIN_RULES[i] if i < len(SUPER_WIN_RULES) else SUPER_WIN_RULES[0]
    return cache[season_id]


def super_win_label(season_id):
    """The super-win rule of a season, in the words Settings gives it."""
    rule = rule_by_key("super_win")
    opts = rule_options(rule) if rule is not None else []
    value = season_rule_value(season_id, "super_win")
    return value if value in opts else (opts[0] if opts else "Win and fastest lap")


def is_super_win(rule, position, status, fastest_lap, start_position):
    """Whether one result is a super win under `rule` (super_win_rule()).
    The one place that answers it: the season's entry, Compare, the hub,
    the constructor's page and the licence all ask here. A pole is
    starting position 1; a result with no starting position recorded has
    no pole."""
    if status != "classified" or position != 1:
        return False
    needs_fl, needs_pole = rule
    return (bool(fastest_lap) or not needs_fl) and (start_position == 1 or not needs_pole)


def cars_per_team(season_id):
    """How many drivers of one team may race in one round of a season: the
    rule "Cars per team" (3.0 stage 7, PLAN.md 4.13), the season's own
    value, else its era's, else 2. The results screen refuses a round where
    a team has more."""
    raw = season_rule_value(season_id, "cars_per_team")
    try:
        n = int(str(raw).strip()) if raw is not None else None
    except ValueError:
        n = None
    return n if n and n > 0 else 2


def covers(first, last, round_number):
    """Whether a contract with `first` and `last` round (None: open at that
    end) covers round `round_number`."""
    return (first is None or round_number >= first) and (last is None or round_number <= last)


def points_for_position(pos, scheme):
    if pos is None or pos < 1 or pos > len(scheme):
        return 0
    return scheme[pos - 1]


def compute_standings(season_id, fraction=1.0, upto=None):
    """
    Compute driver and team standings for a season, using only the first
    ceil(total_races * fraction) races by round order.  Returns
    (driver_rows, team_rows, races_used, races_total).

    `upto` names a round count outright and wins over `fraction`. A
    fraction can only say "the first ceil(n x f) rounds", so "the
    standings after round six" could not be asked for - and that is
    exactly what the season page's progressive leaderboards are.
    """
    import math
    db = get_flask_db()
    # Full-distance standings are asked for over and over in one request:
    # every staff member's prestige walks their seasons, and each walk
    # recomputed the same season from scratch. Memoised per request, which
    # took the staff list from 4.3s to well under one. The interval views
    # (a quarter, a half) are rare and not worth caching.
    cache = None
    if fraction == 1.0 and upto is None:
        cache = g.setdefault("_standings_cache", {})
        if season_id in cache:
            return cache[season_id]
    # A cancelled round was never run: it is not one of the rounds a
    # season is scored over, or one a quarter-distance table counts.
    races = db.execute(
        "SELECT id FROM race WHERE season_id = ? AND is_cancelled = 0 "
        "ORDER BY round_number", (season_id,)
    ).fetchall()
    total = len(races)
    if total == 0:
        empty = ([], [], 0, 0)
        if cache is not None:
            cache[season_id] = empty
        return empty
    used = (max(1, min(int(upto), total)) if upto
            else max(1, math.ceil(total * fraction)))
    race_ids = [r["id"] for r in races[:used]]
    marks = ",".join("?" * len(race_ids))
    # In round order. The team printed beside a driver is the one they
    # LAST raced for; with no order it was whichever result the database
    # happened to return first, which nothing had tested because nobody
    # has changed seat mid-season yet.
    results = db.execute(f"""
        SELECT rr.*, driver.full_name AS driver_name,
               te.team_name, te.color_primary, te.id AS te_id
        FROM race_result rr
        JOIN race ra ON ra.id = rr.race_id
        JOIN driver ON rr.driver_id = driver.id
        JOIN team_entry te ON rr.team_entry_id = te.id
        WHERE rr.race_id IN ({marks})
        ORDER BY ra.round_number, rr.id
    """, race_ids).fetchall()
    scheme = points_scheme(season_id)
    fl_on, _pen_on = season_scoring(season_id)
    # One source of fastest-lap points per season. Where the codex records
    # them as season totals, those decide; the rounds decide otherwise.
    on_record = fl_points_on_record(season_id) if fl_on else {}

    drivers, teams = {}, {}
    for r in results:
        pts = points_for_position(r["finish_position"], scheme) \
            if r["status"] == "classified" else 0
        # A fastest lap is worth a point where the season says so. The
        # bonus is only ever awarded to a classified finisher.
        if fl_on and not on_record and r["status"] == "classified" and r["fastest_lap"]:
            pts += 1
        d = drivers.setdefault(r["driver_id"], {
            "id": r["driver_id"], "name": r["driver_name"],
            "points": 0, "wins": 0, "podiums": 0, "races": 0, "places": {},
            "fl_recorded": 0,
        })
        d["team"], d["color"], d["te"] = r["team_name"], r["color_primary"], r["te_id"]
        d["points"] += pts
        d["races"] += 1
        if r["status"] == "classified" and r["finish_position"]:
            p = r["finish_position"]
            d["places"][p] = d["places"].get(p, 0) + 1
        if r["finish_position"] == 1 and r["status"] == "classified":
            d["wins"] += 1
        if r["finish_position"] is not None and r["finish_position"] <= 3 \
                and r["status"] == "classified":
            d["podiums"] += 1

        t = teams.setdefault(r["te_id"], {
            "id": r["te_id"], "name": r["team_name"],
            "color": r["color_primary"],
            "points": 0, "wins": 0, "podiums": 0, "places": {},
        })
        t["points"] += pts
        if r["status"] == "classified" and r["finish_position"]:
            p = r["finish_position"]
            t["places"][p] = t["places"].get(p, 0) + 1
        if r["finish_position"] == 1 and r["status"] == "classified":
            t["wins"] += 1
        if r["finish_position"] is not None and r["finish_position"] <= 3 \
                and r["status"] == "classified":
            t["podiums"] += 1

    # Totals on record are season totals: they cannot be split by round,
    # so only the full-distance table carries them. A driver's go to the
    # team they last raced for, as their points do.
    if on_record and used == total:
        for did, extra in on_record.items():
            d = drivers.get(did)
            if d is None:
                continue
            d["points"] += extra
            d["fl_recorded"] = extra
            t = teams.get(d["te"])
            if t is not None:
                t["points"] += extra

    out = (rank_by_countback(drivers.values()),
           rank_by_countback(teams.values()), used, total)
    if cache is not None:
        cache[season_id] = out
    return out


def rank_by_countback(rows):
    """Rows in finishing order, each given its `rank`.

    Points decide. Level on points, a COUNTBACK of finishing places
    decides: most wins, then most second places, then most thirds, and so
    on down the field - the user's rule, recorded 2026-11-15. Until then
    the order was points, wins, podiums and then the driver's NAME, and
    fifteen final places in the history rested on the alphabet; in three
    of them it handed two drivers with the same points, wins and podiums
    different licence points.

    Rows level on every place SHARE the place: both carry the same
    `rank`, `level` is True on each, and the next row's rank skips (1, 2,
    2, 4). They are listed by name, which decides the order on the page
    and nothing else. Each row needs `points`, `places` ({position:
    count}, classified finishes only) and `name`.
    """
    rows = list(rows)
    deepest = max([p for r in rows for p in r["places"]] or [0])

    def standing(r):
        return (-r["points"],) + tuple(-r["places"].get(p, 0)
                                       for p in range(1, deepest + 1))

    rows.sort(key=lambda r: (standing(r), r["name"]))
    for i, r in enumerate(rows):
        same = i > 0 and standing(rows[i - 1]) == standing(r)
        r["rank"] = rows[i - 1]["rank"] if same else i + 1
        r["level"] = same
        if same:
            rows[i - 1]["level"] = True
    return rows


def invalidate_standings():
    """Drop the per-request standings cache.

    Anything that writes race_result must call this, or a later read in
    the same request would answer from before the write. Cheap insurance:
    the cache only has to survive a single request to do its job.
    """
    g.pop("_standings_cache", None)
    g.pop("_ranks_cache", None)
    g.pop("_scheme_cache", None)
    g.pop("_scoring_cache", None)
    g.pop("_threshold_cache", None)
    g.pop("_ledger_cache", None)
    g.pop("_super_cache", None)
    for key in ("_recorded", "_fl_record", "_fl_codex", "_season_facts", "_fl_known", "_careers",
                "_contradictions", "_flag_index"):
        g.pop(key, None)
    # Rules feed the scoring too: a season's rule values, and the catalogue
    # they are read through.
    g.pop("_rule_value_cache", None)
    g.pop("_rule_catalogue", None)
    g.pop("_year_order", None)
    g.pop("_staff_prestige", None)
    g.pop("season_titles", None)


def recompute_driver_stats(driver_ids=None):
    """Rebuild drivers' cached career totals from the results themselves.

    Recomputed from every result the driver has, not added to what is
    stored. Incrementing drifts: a season ended twice counts twice, an
    edited result is never subtracted, and an import that writes totals
    directly is overwritten by the next increment. Sixty-six of
    eighty-three drivers once disagreed with their own results that way.
    With no ids, every driver.
    """
    db = get_flask_db()
    sql = """
        UPDATE driver SET
            stat_races   = (SELECT COUNT(*) FROM race_result
                            WHERE driver_id = driver.id),
            stat_wins    = (SELECT COUNT(*) FROM race_result
                            WHERE driver_id = driver.id AND finish_position = 1
                              AND status = 'classified'),
            stat_podiums = (SELECT COUNT(*) FROM race_result
                            WHERE driver_id = driver.id AND finish_position <= 3
                              AND status = 'classified'),
            stat_dnf     = (SELECT COUNT(*) FROM race_result
                            WHERE driver_id = driver.id AND status = 'DNF')
    """
    if driver_ids is None:
        db.execute(sql)
        return
    for did in set(driver_ids):
        db.execute(sql + " WHERE id = ?", (did,))


def season_titles():
    """Who won each completed season, cached for the request.

    Both titles come from the same pass so they cannot disagree, and the
    constructors' order respects a recorded wcc_position wherever one
    exists — the same rule the championship hub follows.
    """
    if "season_titles" in g:
        return g.season_titles
    db = get_flask_db()
    out = {}
    for s in db.execute("SELECT id, is_completed FROM season"):
        d, t, _u, total = compute_standings(s["id"])
        if not total:
            continue
        trank, torder = constructor_ranks(s["id"], t)
        wcc = torder[0] if torder else None
        out[s["id"]] = {
            "done": bool(s["is_completed"]),
            "wdc": d[0]["id"] if d and s["is_completed"] else None,
            "wcc": wcc if s["is_completed"] else None,
            "drank": {r["id"]: r["rank"] for r in d},
            "trank": trank,
        }
    g.season_titles = out
    return out


RULE_KINDS = {"switch": "Toggle", "choice": "Buttons",
              "scale": "Slider", "number": "Number"}


# Drawn inside another rule's row rather than listed on their own.
INLINE_RULES = ("penalty_threshold",)


def rule_options(rule):
    """A rule's options, in order. For a switch the first one is "on"."""
    return [o.strip() for o in (rule["options"] or "").split("|") if o.strip()]


def rule_catalogue(listed=True):
    """Every rule in Settings order. `listed` leaves out the ones drawn
    inside another rule's row - the ban threshold lives with Penalty points."""
    rows = g.get("_rule_catalogue")
    if rows is None:
        rows = get_flask_db().execute(
            "SELECT * FROM season_rule WHERE is_archived = 0 "
            "ORDER BY sort_order, id").fetchall()
        g._rule_catalogue = rows
    if listed:
        return [r for r in rows if r["rule_key"] not in INLINE_RULES]
    return rows


def rule_by_key(key):
    return next((r for r in rule_catalogue(listed=False)
                 if r["rule_key"] == key), None)


def _rule_values(table, owner, owner_id):
    if not owner_id:
        return {}
    return {r["rule_id"]: r["value"] for r in get_flask_db().execute(
        f"SELECT rule_id, value FROM {table} WHERE {owner} = ? "
        "AND value IS NOT NULL", (owner_id,))}


def era_rule_values(era_id):
    """{rule_id: value} - the era's preset."""
    return _rule_values("era_rule_value", "era_id", era_id)


def season_rule_overrides(season_id):
    """{rule_id: value} - only where the season departs from its era."""
    return _rule_values("season_rule_value", "season_id", season_id)


def season_rule_value(season_id, key):
    """The value a season plays by for one rule: its own, else its era's,
    else None. What the scoring reads."""
    cache = g.setdefault("_rule_value_cache", {})
    if (season_id, key) not in cache:
        rule, value = rule_by_key(key), None
        if rule is not None:
            row = get_flask_db().execute("""
                SELECT COALESCE(
                    (SELECT value FROM season_rule_value
                     WHERE season_id = s.id AND rule_id = ?),
                    (SELECT value FROM era_rule_value
                     WHERE era_id = s.era_id AND rule_id = ?)) AS v
                FROM season s WHERE s.id = ?""",
                (rule["id"], rule["id"], season_id)).fetchone()
            value = row["v"] if row else None
        cache[(season_id, key)] = value
    return cache[(season_id, key)]


def rule_is_on(rule, value):
    """True when a switch rule stands at its first option."""
    opts = rule_options(rule) if rule is not None else []
    return bool(opts) and value == opts[0]


def penalty_kinds(include_archived=False):
    """The offence catalogue, heaviest first, archived ones last."""
    clause = "" if include_archived else "WHERE is_archived = 0"
    return get_flask_db().execute(
        "SELECT * FROM penalty_kind %s "
        "ORDER BY is_archived, points DESC, name COLLATE NOCASE" % clause
    ).fetchall()


def penalty_threshold(season_id):
    """Penalty points that earn a ban, or None where a season sets none."""
    cache = g.setdefault("_threshold_cache", {})
    if season_id not in cache:
        raw = season_rule_value(season_id, "penalty_threshold")
        try:
            n = int(raw) if raw is not None else None
        except ValueError:
            n = None
        cache[season_id] = n if n and n > 0 else None
    return cache[season_id]


def season_neighbours(sid, cid):
    """(previous, next) season of the same championship, by number.

    A season page is somewhere you arrive from the timeline and then walk
    along; making that walk go back through the timeline every time is
    the kind of friction a hub is supposed to remove. The ban needs it
    too: "the next season of that championship" is the next one that
    EXISTS, not the next number, so a gap in the numbering cannot serve
    a ban twice or skip it.
    """
    rows = championship_seasons(cid)
    ids = [r["id"] for r in rows]
    i = ids.index(sid) if sid in ids else -1
    return (rows[i - 1] if i > 0 else None,
            rows[i + 1] if 0 <= i < len(rows) - 1 else None)


def championship_seasons(cid):
    """A championship's seasons in order: (id, season_number) rows. The
    seasons that EXIST - a ban counts along these, not along the numbers."""
    return get_flask_db().execute("""
        SELECT season.id, season.season_number FROM season
        JOIN era ON era.id = season.era_id
        WHERE era.championship_id = ? ORDER BY season.season_number
    """, (cid,)).fetchall()


def _championship_of(season_id):
    row = get_flask_db().execute(
        "SELECT era.championship_id AS cid FROM season "
        "JOIN era ON era.id = season.era_id WHERE season.id = ?",
        (season_id,)).fetchone()
    return row["cid"] if row else None


def season_penalty_tally(season_id):
    """{driver_id: {points, count, kinds}} for one season.

    Counts every penalty recorded, whatever the season's penalty-points
    switch says. The switch decides whether the season page prints the
    column; it does not decide whether the offence happened.
    """
    rows = get_flask_db().execute("""
        SELECT rr.driver_id, rr.penalty_pts, rr.penalty,
               pk.name AS kind_name, d.full_name, race.round_number
        FROM race_result rr
        JOIN race ON race.id = rr.race_id
        JOIN driver d ON d.id = rr.driver_id
        LEFT JOIN penalty_kind pk ON pk.id = rr.penalty_kind_id
        WHERE race.season_id = ?
          AND (rr.penalty_pts > 0 OR rr.penalty_kind_id IS NOT NULL
               OR (rr.penalty IS NOT NULL AND rr.penalty != ''))
        ORDER BY race.round_number
    """, (season_id,)).fetchall()
    out = {}
    for r in rows:
        e = out.setdefault(r["driver_id"], {
            "id": r["driver_id"], "name": r["full_name"],
            "points": 0, "count": 0, "kinds": []})
        e["points"] += r["penalty_pts"] or 0
        e["count"] += 1
        e["kinds"].append({
            "round": r["round_number"], "pts": r["penalty_pts"] or 0,
            "name": r["kind_name"] or r["penalty"] or "Penalty",
            "note": r["penalty"] if r["kind_name"] else None})
    return out


def penalties_last_a_year(season_id):
    """Whether penalty points in this season's era last a year.

    The era's own switch, and only while the season counts penalty points
    at all - "if enabled". It is read off the season being tallied: that
    season decides whether it inherits what the one before left standing.
    """
    row = get_flask_db().execute(
        "SELECT era.penalty_rolling FROM season JOIN era ON era.id = season.era_id "
        "WHERE season.id = ?", (season_id,)).fetchone()
    return bool(row and row["penalty_rolling"] and season_scoring(season_id)[1])


def penalty_ledger(season_id, championship_id=None):
    """Penalty points as they stand against each driver through a season.

    Ordinarily a season counts its own and starts everybody on nothing.
    In an era whose points LAST A YEAR, a point lives for one season's
    worth of rounds from the round it was earned in:

        earned in season 19, round 7   counts through season 20's round 7
                                       and is gone before round 8
        earned in season 16, round 24  season 17 has only 20 rounds, so it
                                       counts through round 20 and expires
                                       after that final round

    So it never outlives the season after its own, and a driver can reach
    the ban threshold sooner: what is compared with the threshold is the
    points standing against them at that round, last season's included.

    Reaching the threshold, as in F1, wipes the driver's points - but not
    on the spot. The driver finishes the season with them still standing
    (and still mounting), and they are wiped when THAT SEASON ENDS: none
    of them is carried into the next. So nobody starts a season already
    over the limit for offences a ban has answered.

    And each threshold reached is one season's ban. The points keep
    standing after the first, so the next is twice the threshold, then
    three times: with a threshold of 5, five standing is one season out,
    ten is two. `bans` is that count - the most thresholds the standing
    total has held, at any round where the driver was GIVEN points. Given,
    because a ban is earned, not inherited: points carried in cannot ban
    anybody by themselves.

    Returns a dict:
      rolling    this season's points last a year
      prev       the season points are carried in from, or None
      rounds     how many rounds the season has (0 with no calendar yet)
      run        the last round that has a result
      threshold  the ban threshold, or None
      drivers    {driver_id: entry}; an entry is the season's own tally
                 (points, count, kinds) plus:
                   carried      what came in: [{round, pts, name, until,
                                live}] - `until` is the last round of THIS
                                season it counts in, `live` whether it
                                still counts going into the next round
                   carried_now  the sum of the live ones
                   live         points + carried_now: what stands now
                   bans         how many thresholds were reached - the
                                number of seasons the driver is banned for
                   reached      None, or {round, points, carried} at the
                                round the threshold was FIRST reached
                   last_reach   the same, for the latest one reached
    """
    cache = g.setdefault("_ledger_cache", {})
    if season_id in cache:
        return cache[season_id]
    db = get_flask_db()
    if championship_id is None:
        championship_id = _championship_of(season_id)
    threshold = penalty_threshold(season_id)
    rolling = penalties_last_a_year(season_id)
    prev = None
    if rolling and championship_id is not None:
        prev, _nxt = season_neighbours(season_id, championship_id)
        # A season that did not count penalty points has none to hand on.
        if prev is not None and not season_scoring(prev["id"])[1]:
            prev = None

    span = db.execute("""
        SELECT MAX(race.round_number) AS rounds,
               MAX(CASE WHEN EXISTS (SELECT 1 FROM race_result rr WHERE rr.race_id = race.id)
                        THEN race.round_number END) AS run,
               (SELECT is_completed FROM season WHERE id = ?) AS done
        FROM race WHERE race.season_id = ?""", (season_id, season_id)).fetchone()
    rounds, run = span["rounds"] or 0, span["run"] or 0
    # What still counts going into the NEXT round. A finished season has
    # no next round, so nothing carried is left standing in it.
    upcoming = None if span["done"] else run + 1

    fresh = {"carried": [], "carried_now": 0, "bans": 0, "reached": None,
             "last_reach": None}
    drivers = {did: dict(e, **dict(fresh, carried=[]))
               for did, e in season_penalty_tally(season_id).items()}
    if prev is not None:
        # Whoever reached the threshold last season had their points wiped
        # when it ended. Last season's own ledger says who - which reads
        # the one before it in turn, so a wipe is never missed down a run
        # of seasons.
        wiped = {did for did, e in
                 penalty_ledger(prev["id"], championship_id)["drivers"].items()
                 if e["bans"]}
        for did, e in season_penalty_tally(prev["id"]).items():
            if did in wiped:
                continue
            for k in e["kinds"]:
                if not k["pts"]:
                    continue
                # With no calendar yet there is nothing to cap it at.
                until = min(k["round"], rounds) if rounds else k["round"]
                d = drivers.setdefault(did, dict(
                    fresh, id=did, name=e["name"], points=0, count=0,
                    kinds=[], carried=[]))
                d["carried"].append({
                    "round": k["round"], "pts": k["pts"], "name": k["name"],
                    "until": until,
                    "live": upcoming is not None and until >= upcoming})

    for d in drivers.values():
        d["carried_now"] = sum(c["pts"] for c in d["carried"] if c["live"])
        d["live"] = d["points"] + d["carried_now"]
        if not threshold:
            continue
        own = 0
        for k in d["kinds"]:                      # in round order
            own += k["pts"]
            if not k["pts"]:
                continue
            carried = sum(c["pts"] for c in d["carried"] if c["until"] >= k["round"])
            # How many thresholds what stands now amounts to. Nothing is
            # wiped mid-season, so the count only ever climbs.
            held = (own + carried) // threshold
            if held > d["bans"]:
                hit = {"round": k["round"], "points": own + carried,
                       "carried": carried}
                if d["reached"] is None:
                    d["reached"] = hit
                d["last_reach"] = hit
                d["bans"] = held

    out = {"rolling": rolling, "prev": dict(prev) if prev is not None else None,
           "rounds": rounds, "run": run, "threshold": threshold, "drivers": drivers}
    cache[season_id] = out
    return out


def season_bans(season_id, championship_id=None):
    """Who this season's penalties ban, and from which season.

    A driver who reaches the season's threshold finishes the season and
    misses the next one of that championship - and one more for every
    further threshold reached before it ends: `seasons` is how many,
    `misses_all` the seasons themselves as far as they exist yet, and
    `misses` the first of them. A season with no threshold bans nobody,
    which is every season until one is given a number. Where points last a
    year the threshold is met by what stands against the driver at that
    round, so `points` is that figure and `carried_in` how much of it came
    from the season before; otherwise `points` is the season's own total.
    """
    threshold = penalty_threshold(season_id)
    if not threshold:
        return []
    if championship_id is None:
        championship_id = _championship_of(season_id)
    if championship_id is None:
        return []
    seasons = championship_seasons(championship_id)
    ids = [s["id"] for s in seasons]
    later = seasons[ids.index(season_id) + 1:] if season_id in ids else []
    ledger = penalty_ledger(season_id, championship_id)
    out = []
    for e in ledger["drivers"].values():
        if not e["bans"]:
            continue
        hit = e["last_reach"]
        missed = [dict(s) for s in later[:e["bans"]]]
        out.append(dict(
            e, threshold=threshold, seasons=e["bans"],
            misses=missed[0] if missed else None, misses_all=missed,
            points=hit["points"] if ledger["rolling"] else e["points"],
            at_round=hit["round"], carried_in=hit["carried"],
            carried_from=ledger["prev"]))
    out.sort(key=lambda e: (-e["seasons"], -e["points"], e["name"]))
    return out


def season_ban_list(season_id, championship_id=None):
    """Drivers banned FROM this season.

    By the season before - and by any earlier one whose ban runs this
    long: two thresholds reached in season 19 keep a driver out of 20 and
    21. Each entry says which season banned them (`from_season`) and which
    season of that ban this is (`serving`, 1-based, of `seasons`). A
    driver banned twice over is listed once, by the nearer season.
    """
    if championship_id is None:
        championship_id = _championship_of(season_id)
    if championship_id is None:
        return []
    seasons = championship_seasons(championship_id)
    ids = [s["id"] for s in seasons]
    if season_id not in ids:
        return []
    here = ids.index(season_id)
    out, seen = [], set()
    for back in range(1, here + 1):
        source = seasons[here - back]
        for b in season_bans(source["id"], championship_id):
            if b["seasons"] >= back and b["id"] not in seen:
                seen.add(b["id"])
                out.append(dict(b, from_season=dict(source), serving=back))
    return out


def banned_but_racing(season_id, championship_id=None):
    """Banned drivers who nonetheless hold a contract in this season.

    Reported, not enforced. The app refusing to save a contract because
    of a threshold the customer typed last month is a worse afternoon
    than a warning they can read and overrule.
    """
    banned = {b["id"]: b for b in season_ban_list(season_id, championship_id)}
    if not banned:
        return []
    signed = get_flask_db().execute("""
        SELECT DISTINCT c.driver_id FROM contract c
        JOIN team_entry te ON te.id = c.team_entry_id
        WHERE te.season_id = ?
    """, (season_id,)).fetchall()
    return [banned[r["driver_id"]] for r in signed if r["driver_id"] in banned]


SLP_CLASSES = {
    # key: (label, points needed to enter, race table, championship
    #       table, pay only the top half?)
    "A":  ("A Class / Extra League", 0, {},
           [3, 2, 1], False),
    "S1": ("S1 Class / Extra League", 1, {},
           [5, 3, 2], False),
    "S2": ("S2 Class / Pro League", 5,
           {"win": 2, "podium": 1},
           [10, 8, 6, 4, 3, 2, 1, 1], False),
    "X":  ("X Class / Masterclass League", 15,
           {"super": 8, "win": 5, "second": 3, "third": 2},
           [32, 20, 16, 12, 10, 8, 7, 6, 5, 4, 3, 2], True),
}


SLP_BY_LEAGUE = {1: "X", 2: "S2", 3: "S1", 4: "A", 5: "A"}


SLP_DEFAULT_CLASS = "S1"


def slp_class_of(championship_row):
    """Which licence class a championship races at.

    The league level decides it. `slp_rules_preset` survives as an
    override for a series that genuinely races to another class's rules -
    Formula S is one, sitting at league level 3 while racing to S2 rules -
    but it is empty on anything that does not need it, and the level is
    the answer.
    """
    keys = championship_row.keys()
    named = ((championship_row["slp_rules_preset"] or "").strip().upper()
             if "slp_rules_preset" in keys else "")
    if named in SLP_CLASSES:
        return named
    tier = championship_row["tier"] if "tier" in keys else None
    return SLP_BY_LEAGUE.get(tier, SLP_DEFAULT_CLASS)


def season_slp_class(row):
    """The licence class one season is raced under: the class kept on the
    season when its championship moved league and the move kept finished
    seasons as they were (season.slp_class, 3.0 stage 7), else the
    championship's class as it stands (slp_class_of). `row` carries the
    season's slp_class beside the championship's tier and preset."""
    keys = row.keys()
    kept = ((row["slp_class"] or "").strip().upper() if "slp_class" in keys else "")
    return kept if kept in SLP_CLASSES else slp_class_of(row)


def slp_for_result(cls, position, status, super_win):
    """Race points for one result. A non-finisher scores nothing.

    `super_win` says whether this win is a super win, which is the
    season's rule to decide (is_super_win); the class only says what one
    pays. Called with the fastest lap, it reads as it always did - the
    rule's default IS a win with the fastest lap."""
    table = SLP_CLASSES[cls][2]
    if status != "classified" or position is None:
        return 0
    if position == 1:
        # A super win pays more where the class names a figure for one;
        # otherwise a win is a win.
        return table.get("super", table.get("win", 0)) if super_win \
            else table.get("win", 0)
    if position == 2:
        return table.get("second", table.get("podium", 0))
    if position == 3:
        return table.get("third", table.get("podium", 0))
    return 0


def slp_for_championship(cls, rank, field_size):
    """Points for finishing a season in `rank` out of `field_size`.

    Where the class pays the top half, a smaller grid pays fewer people -
    the value of a position never changes, only how far down the list the
    money reaches.
    """
    _label, _need, _race, table, half = SLP_CLASSES[cls]
    if rank is None or rank < 1:
        return 0
    slots = len(table)
    if half and field_size:
        slots = min(slots, max(1, -(-int(field_size) // 2)))
    return table[rank - 1] if rank <= slots else 0


def recompute_slp(driver_ids=None):
    """Rebuild every driver's licence from the results themselves.

    Idempotent by construction: it derives the whole tally rather than
    adding to it, so running it twice gives the same answer, and an
    edited or deleted result is reflected the next time it runs. This is
    the rule the rest of the app already follows for wins and podiums.

    Returns {driver_id: total}.
    """
    db = get_flask_db()
    seasons = db.execute("""
        SELECT s.id, s.is_completed, s.slp_class, c.id AS cid, c.tier, c.slp_rules_preset
        FROM season s JOIN era e ON e.id = s.era_id
        JOIN championship c ON c.id = e.championship_id
        ORDER BY s.id
    """).fetchall()

    race_total, champ_total = {}, {}
    for s in seasons:
        cls = season_slp_class(s)
        # -- the race half, written onto each result --
        rule = super_win_rule(s["id"])
        for r in db.execute("""
            SELECT rr.id, rr.driver_id, rr.finish_position, rr.status, rr.fastest_lap,
                   rr.start_position
            FROM race_result rr JOIN race ra ON ra.id = rr.race_id
            WHERE ra.season_id = ?""", (s["id"],)).fetchall():
            sup = is_super_win(rule, r["finish_position"], r["status"],
                               r["fastest_lap"], r["start_position"])
            # Counted in the driver's career record instead, where one
            # covers this season: paid below, once, not twice.
            if sup and super_wins_on_record(r["driver_id"], s["id"]):
                sup = False
            got = slp_for_result(cls, r["finish_position"], r["status"], sup)
            db.execute("UPDATE race_result SET slp_gained = ? WHERE id = ?",
                       (got, r["id"]))
            race_total[r["driver_id"]] = race_total.get(r["driver_id"], 0) + got

        # -- the championship half, once per driver per season --
        # For a season that has FINISHED. A final place does not exist
        # until then: with a season cut to three rounds and left open, its
        # leader already held the champion's 32 points. Drivers who share
        # a place are paid for the place they share.
        if not s["is_completed"]:
            continue
        drivers, _teams, _u, _n = compute_standings(s["id"])
        field = len(drivers)
        for d in drivers:
            got = slp_for_championship(cls, d["rank"], field)
            if got:
                champ_total[d["id"]] = champ_total.get(d["id"], 0) + got

    # Super wins on record: the roster counts them for Formula X up to and
    # including season 19; seasons 1 to 18 no longer say who set the
    # fastest lap. Inside that span each
    # pays its class's bonus above a win, as one counted race by race
    # would have.
    record_total = {}
    for r in recorded_rows():
        if r["subject"] == "driver" and r["season_id"] is None and r["figure"] == "super_wins":
            record_total[r["subject_id"]] = int(round(
                r["value"] * _span_bonus(r["through_season_id"])))

    everyone = set(race_total) | set(champ_total) | set(record_total)
    if driver_ids is not None:
        everyone &= set(driver_ids)
    totals = {}
    for did in everyone:
        totals[did] = (race_total.get(did, 0) + champ_total.get(did, 0)
                       + record_total.get(did, 0))
        db.execute("UPDATE driver SET total_slp = ? WHERE id = ?", (totals[did], did))
    # A driver with no results at all holds no licence.
    db.execute("UPDATE driver SET total_slp = 0 WHERE id NOT IN (%s)"
               % (",".join("?" * len(everyone)) or "SELECT NULL"),
               list(everyone))
    return totals


def driver_slp_rows(driver_id):
    """Season by season, how a driver's licence was earned."""
    db = get_flask_db()
    out = []
    for s in db.execute("""
        SELECT DISTINCT s.id, s.season_number, s.is_completed, s.slp_class,
               c.name AS champ, c.id AS cid,
               c.tier, c.slp_rules_preset, y.year_number, s.start_quarter
        FROM season s JOIN era e ON e.id = s.era_id
        JOIN championship c ON c.id = e.championship_id
        JOIN year y ON y.id = s.year_id
        JOIN race ra ON ra.season_id = s.id
        JOIN race_result rr ON rr.race_id = ra.id
        WHERE rr.driver_id = ?
        -- Chronological, NOT by season id. Formula S rows were created
        -- after every Formula X row, so id order interleaves a career
        -- wrongly: a driver's Formula S seasons would all appear after
        -- their Formula X ones however they actually ran.
        ORDER BY y.year_number, s.start_quarter, s.id""", (driver_id,)).fetchall():
        cls = season_slp_class(s)
        race = db.execute("""
            SELECT COALESCE(SUM(rr.slp_gained), 0) FROM race_result rr
            JOIN race ra ON ra.id = rr.race_id
            WHERE ra.season_id = ? AND rr.driver_id = ?""",
            (s["id"], driver_id)).fetchone()[0]
        drivers, _t, _u, _n = compute_standings(s["id"])
        rank = next((d["rank"] for d in drivers if d["id"] == driver_id), None)
        # Nothing for a place the season has not finished deciding.
        champ = slp_for_championship(cls, rank, len(drivers)) if s["is_completed"] else 0
        out.append({"season_id": s["id"], "n": s["season_number"],
                    "champ": s["champ"], "cls": cls, "rank": rank,
                    "done": bool(s["is_completed"]),
                    "field": len(drivers), "race": race, "bonus": champ,
                    "total": race + champ})
    return out


def recompute_totals():
    """Rebuild every cached figure that is derived from results: drivers'
    career totals, lineages' and engine makers' wins, podiums and titles,
    and every licence. A quarter of a second on the full history.

    Called after anything saves a result. These used to be rebuilt only
    when a season ended - which no page could do - so a corrected result
    left the profile headers and the lists on the old totals: one driver
    stood on 55 stored wins against 54 in her results.
    """
    db = get_flask_db()
    invalidate_standings()
    recompute_driver_stats()
    recompute_constructor_stats(
        [r["id"] for r in db.execute("SELECT id FROM franchise")],
        [r["id"] for r in db.execute("SELECT id FROM manufacturer")])
    recompute_slp()


# ===========================================================================
#  Recorded figures
#
#  What the user's own records say, stored beside what the app rebuilds from
#  results (the user's rulings of 2026-11-16). Three sources, imported by
#  import_recorded.py:
#
#    codex    fastest-lap points per driver per Formula X season. They are
#             the record of those seasons' fastest laps: the laps the app
#             once held for them were invented.
#    drivers  the roster in the drivers' history: Formula X career figures
#             up to season 19 (wins, podiums, super wins, fastest laps,
#             retirements, licence points).
#    teams    the teams' history: wins, podiums and some points totals per
#             team per Formula X season.
#
#  Two uses. Where a figure exists in no finer form, the record IS the
#  app's figure: fastest-lap points in a season whose rounds do not all
#  record the lap (Formula X 2 to 18), and career super wins up to season
#  19, as the roster counts them. Everywhere else the app's own count wins, and a
#  record that disagrees with it is a CONTRADICTION: listed on Data health
#  and marked where the figure is shown, with both numbers on hover.
# ===========================================================================
SOURCE_NAMES = {"codex": "the codex", "drivers": "the drivers' history",
                "teams": "the teams' history"}


def recorded_rows():
    """Every recorded figure, read once per request."""
    rows = g.get("_recorded")
    if rows is None:
        rows = get_flask_db().execute(
            "SELECT * FROM recorded_figure ORDER BY id").fetchall()
        g._recorded = rows
    return rows


def fl_codex_totals(season_id):
    """{driver_id: fastest-lap points} the codex records for one season, or
    {}: what is on record, whether or not it decides anything."""
    by_season = g.get("_fl_codex")
    if by_season is None:
        by_season = {}
        for r in recorded_rows():
            if r["figure"] == "fl_points" and r["subject"] == "driver" and r["season_id"]:
                # Whole points: a REAL column would print 12 as "12.0".
                by_season.setdefault(r["season_id"], {})[r["subject_id"]] = int(round(r["value"]))
        g._fl_codex = by_season
    return by_season.get(season_id, {})


def fl_points_on_record(season_id):
    """{driver_id: fastest-lap points} that DECIDE a season's fastest-lap
    points, or {} when its rounds decide them.

    One source per season. Where every raced round records who set the
    fastest lap (Formula X season 19), the rounds are the app's own record
    and decide; the codex's totals for that season are only checked against
    them (contradictions()). Where the rounds do not all say, the codex's
    totals decide, and a lap ticked on one of the rounds scores nothing
    until every round has one."""
    totals = fl_codex_totals(season_id)
    if not totals or fl_known_by_round(season_id):
        return {}
    return totals


def season_facts():
    """{season_id: (championship_id, season_number, year_number,
    start_quarter, is_completed)}, read once per request."""
    facts = g.get("_season_facts")
    if facts is None:
        facts = {r["id"]: (r["cid"], r["n"], r["y"], r["q"], r["done"])
                 for r in get_flask_db().execute("""
                     SELECT s.id, e.championship_id AS cid, s.season_number AS n,
                            COALESCE(y.year_number, s.year_id) AS y,
                            s.start_quarter AS q, s.is_completed AS done
                     FROM season s JOIN era e ON e.id = s.era_id
                     LEFT JOIN year y ON y.id = s.year_id""")}
        g._season_facts = facts
    return facts


def fl_known_by_round(season_id):
    """Whether the races of a season say who set the fastest lap.

    A season still running is: its rounds are entered from now on. A
    finished one is when EVERY round it raced (not cancelled, with results)
    records a fastest lap. One lap typed into a finished season that had
    none is a start, not a record: counted as known, its super wins would
    read as complete. Formula X seasons 1 to 18 and all of Formula S record
    none, since the invented laps came out; season 19 records every one."""
    known = g.setdefault("_fl_known", {})
    if season_id not in known:
        f = season_facts().get(season_id)
        if f is not None and not f[4]:
            known[season_id] = True
        else:
            row = get_flask_db().execute("""
                SELECT COUNT(*) AS raced,
                       SUM(EXISTS (SELECT 1 FROM race_result rr
                                   WHERE rr.race_id = ra.id AND rr.fastest_lap = 1)) AS lapped
                FROM race ra
                WHERE ra.season_id = ? AND ra.is_cancelled = 0
                  AND EXISTS (SELECT 1 FROM race_result rr WHERE rr.race_id = ra.id)""",
                (season_id,)).fetchone()
            known[season_id] = bool(row["raced"]) and row["lapped"] == row["raced"]
    return known[season_id]


def fl_known(season_id):
    """Whether a season's fastest laps are on record, driver by driver:
    its rounds say who set each one (fl_known_by_round), or the codex gives
    its totals. Where neither, a count of them is not the season's count;
    the Hall of fame says how many seasons a record covers (2026-12-05)."""
    return fl_known_by_round(season_id) or bool(fl_codex_totals(season_id))


def super_wins_known(season_id):
    """Whether a season's super wins can be counted race by race. Not where
    its rule needs the fastest lap and its races record none: then a count
    of them is a claim nobody can make, and 0 would be one."""
    return not (super_win_rule(season_id)[0] and not fl_known_by_round(season_id))


def career_record(driver_id, figure):
    """The career figure on record for a driver, or None: a row with
    `value`, `through_season_id` and `source`."""
    careers = g.get("_careers")
    if careers is None:
        careers = {}
        for r in recorded_rows():
            if r["subject"] == "driver" and r["season_id"] is None:
                careers[(r["subject_id"], r["figure"])] = r
        g._careers = careers
    return careers.get((driver_id, figure))


def in_record_span(season_id, through_season_id):
    """True when a season lies inside a career record's span: the same
    championship, up to and including the season it was counted to."""
    facts = season_facts()
    here, last = facts.get(season_id), facts.get(through_season_id)
    return bool(here and last and here[0] == last[0] and here[1] <= last[1])


def super_wins_on_record(driver_id, season_id):
    """True when a driver's super wins in this season are counted in a
    career record, and so must not be counted again race by race."""
    rec = career_record(driver_id, "super_wins")
    return rec is not None and in_record_span(season_id, rec["through_season_id"])


def super_win_bonus(cls):
    """What a super win pays above a win in a licence class."""
    table = SLP_CLASSES[cls][2]
    return table.get("super", table.get("win", 0)) - table.get("win", 0)


def _say(n):
    return ("%g" % n) if n is not None else "none"


def contradictions():
    """Every place where a record and the app's own figure disagree, and
    the app's own figures that disagree with each other: a list of dicts.

    Each has `key` - (subject, subject_id, figure), which is what a page
    looks a mark up by - `text` for the hover, `app` and `record`, and
    `kind`, `season_id`, `subject_id` for Data health to link from. The
    app's figure is the one shown; the record is the one in the text.
    """
    found = g.get("_contradictions")
    if found is not None:
        return found
    db = get_flask_db()
    found = []
    facts = season_facts()

    def add(kind, subject, sid, figure, app, rec, text, season_id=None, driver_id=None):
        found.append({"kind": kind, "key": (subject, sid, figure), "subject": subject,
                      "subject_id": sid, "figure": figure, "app": app,
                      "record": rec, "text": text, "season_id": season_id,
                      "driver_id": driver_id})

    # -- a team's season, against the teams' history --------------------
    team_rows = [r for r in recorded_rows()
                 if r["subject"] == "team_entry" and r["source"] == "teams"]
    if team_rows:
        counts = {r["te"]: r for r in db.execute("""
            SELECT rr.team_entry_id AS te,
                   SUM(rr.status = 'classified' AND rr.finish_position = 1) AS wins,
                   SUM(rr.status = 'classified' AND rr.finish_position <= 3) AS podiums
            FROM race_result rr GROUP BY rr.team_entry_id""")}
        for r in team_rows:
            te, fig = r["subject_id"], r["figure"]
            if fig == "points":
                _d, teams, _u, total = compute_standings(r["season_id"])
                if not total:
                    continue
                have = next((t["points"] for t in teams if t["id"] == te), 0)
            else:
                c = counts.get(te)
                have = (c[fig] or 0) if c else 0
            if abs(have - r["value"]) > 0.01:
                word = {"wins": "wins", "podiums": "podiums", "points": "points"}[fig]
                add("team", "team_entry", te, fig, have, r["value"],
                    "The teams' history gives %s %s for this season; the results here "
                    "give %s, the figure shown." % (_say(r["value"]), word, _say(have)),
                    r["season_id"])

    # -- a driver's Formula X career, against the roster -----------------
    career = {}
    for r in recorded_rows():
        if r["subject"] == "driver" and r["season_id"] is None and r["source"] == "drivers":
            career.setdefault(r["subject_id"], {})[r["figure"]] = r
    for did, figs in sorted(career.items()):
        through = next(iter(figs.values()))["through_season_id"]
        last = facts.get(through)
        if last is None:
            continue
        span = [s for s in facts if in_record_span(s, through)]
        if not span:
            continue
        marks = ",".join("?" * len(span))
        c = db.execute(f"""
            SELECT SUM(rr.status = 'classified' AND rr.finish_position = 1) AS wins,
                   SUM(rr.status = 'classified' AND rr.finish_position <= 3) AS podiums,
                   SUM(rr.status = 'DNF') AS retirements
            FROM race_result rr JOIN race ra ON ra.id = rr.race_id
            WHERE rr.driver_id = ? AND ra.season_id IN ({marks})""",
            [did] + span).fetchone()
        have = {"wins": c["wins"] or 0, "podiums": c["podiums"] or 0,
                "retirements": c["retirements"] or 0}
        laps = 0
        for s in span:
            on_record = fl_points_on_record(s)
            if on_record:
                laps += on_record.get(did, 0)
            else:
                laps += db.execute(
                    "SELECT COUNT(*) FROM race_result rr JOIN race ra ON ra.id = rr.race_id "
                    "WHERE ra.season_id = ? AND rr.driver_id = ? AND rr.fastest_lap = 1",
                    (s, did)).fetchone()[0]
        have["fastest_laps"] = laps
        span_name = "in Formula X up to season %d" % last[1] if last[0] else "up to its last season"
        # Not the licence total: the user ruled on 2026-11-16 that the app's
        # licence count stands. The roster's was worked out on another
        # ladder, so the two differ for nearly every driver by design; the
        # figure stays stored, and is not compared.
        words = {"wins": "wins", "podiums": "podiums", "retirements": "retirements",
                 "fastest_laps": "fastest laps"}
        for fig, word in words.items():
            rec = figs.get(fig)
            if rec is None or fig not in have:
                continue
            if abs(have[fig] - rec["value"]) > 0.01:
                add("driver", "driver", did, fig, have[fig], rec["value"],
                    "The drivers' history gives %s %s %s; the app's results for "
                    "those seasons give %s. The figure shown is the app's own count, "
                    "over every season it covers." % (
                        _say(rec["value"]), word, span_name, _say(have[fig])))

    # -- a recorded constructors' place the standings put behind the next -
    # By countback, the rule that orders every table: level on points, the
    # team with more wins (then seconds, ...) is ahead, so a typed place it
    # agrees with is no contradiction (Alpine over Lotus, Formula X S9).
    recorded_places = {}
    for r in db.execute("SELECT id, season_id, team_name, wcc_position FROM team_entry "
                        "WHERE wcc_position IS NOT NULL"):
        recorded_places.setdefault(r["season_id"], []).append(r)
    for sid, rows in recorded_places.items():
        f = facts.get(sid)
        if not f or not f[4]:
            continue
        _d, teams, _u, total = compute_standings(sid)
        if not total:
            continue
        pts = {t["id"]: t["points"] for t in teams}
        rank = {t["id"]: t["rank"] for t in teams}
        last = len(teams) + 1
        rows = sorted(rows, key=lambda r: r["wcc_position"])
        for a, b in zip(rows, rows[1:]):
            pa, pb = pts.get(a["id"], 0), pts.get(b["id"], 0)
            ra, rb = rank.get(a["id"], last), rank.get(b["id"], last)
            if rb <= ra:
                why = ("on fewer points: %g to %g" % (pa, pb) if pa < pb else
                       "on the same points (%g) and behind on countback" % pa if rb < ra else
                       "level on points and on countback (%g)" % pa)
                add("place", "team_entry", a["id"], "place", pa, a["wcc_position"],
                    "Recorded %s in the constructors' championship, ahead of %s (%s), "
                    "%s. The place shown is the recorded one." % (
                        _ordinal(a["wcc_position"]), b["team_name"],
                        _ordinal(b["wcc_position"]), why), sid)

    # -- the codex against rounds that all record their lap -------------
    # There the rounds decide (fl_points_on_record); the codex is checked.
    names = None
    for sid in facts:
        codex = fl_codex_totals(sid)
        if not codex or not fl_known_by_round(sid):
            continue
        fl_on, _p = season_scoring(sid)
        got = {r["driver_id"]: r["n"] for r in db.execute("""
            SELECT rr.driver_id, COUNT(*) AS n FROM race_result rr
            JOIN race ra ON ra.id = rr.race_id
            WHERE ra.season_id = ? AND rr.fastest_lap = 1 AND rr.status = 'classified'
            GROUP BY rr.driver_id""", (sid,))} if fl_on else {}
        if names is None:
            names = {r["id"]: r["full_name"] for r in db.execute("SELECT id, full_name FROM driver")}
        for did in sorted(set(codex) | set(got)):
            if codex.get(did, 0) != got.get(did, 0):
                add("season", "season", sid, "fl_points", got.get(did, 0), codex.get(did, 0),
                    "The codex gives %s %d fastest-lap points this season; its rounds give "
                    "%d, which decide the points." % (
                        names.get(did, "driver %d" % did), codex.get(did, 0), got.get(did, 0)),
                    sid, driver_id=did)

    # -- more fastest-lap points on record than the season had rounds ----
    for sid in facts:
        on_record = fl_codex_totals(sid)
        if not on_record:
            continue
        rounds = db.execute("SELECT COUNT(*) FROM race WHERE season_id = ? AND is_cancelled = 0",
                            (sid,)).fetchone()[0]
        total = sum(on_record.values())
        if total > rounds:
            add("season", "season", sid, "fl_points", total, rounds,
                "The codex records %g fastest-lap points in a season of %d rounds: "
                "one round can only have one fastest lap. %s" % (
                    total, rounds,
                    "The figure shown is the codex's, which decides this season's points."
                    if fl_points_on_record(sid) else
                    "The figure shown is its rounds' count, which decides the points."), sid)

    g._contradictions = found
    return found


def _ordinal(n):
    n = int(n)
    return "%d%s" % (n, "th" if 10 <= n % 100 <= 20 else
                     {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))


def record_flag(subject, subject_id, *figures):
    """The hover text for the contradictions of one or more figures of one
    subject, or ''. What a page asks before it prints a figure the records
    may disagree about."""
    flags = g.get("_flag_index")
    if flags is None:
        flags = {}
        for c in contradictions():
            flags.setdefault(c["key"], []).append(c["text"])
        g._flag_index = flags
    return " ".join(t for f in figures for t in flags.get((subject, subject_id, f), []))


def _span_bonus(through_season_id):
    """The super-win bonus of the championship a career record covers."""
    facts = season_facts()
    f = facts.get(through_season_id)
    if f is None:
        return 0
    row = get_flask_db().execute("SELECT * FROM championship WHERE id = ?",
                                 (f[0],)).fetchone()
    return super_win_bonus(slp_class_of(row)) if row else 0
