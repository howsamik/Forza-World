"""Forza World 2.0: the pages. A Flask blueprint (a bundle of routes that the
app in app.py plugs in), at the root of the site since 2026-12-01.

The idea of the front, in one line: you are always inside one racing series,
and every season of it is one click away. What each page shows is gathered
in fw_data.py; how it looks is static/fw/fw.css.

The reading pages here write nothing. The Workshop pages (fw_work.py) hold
the forms; what a form saves is still decided by the handlers in app.py.
"""
from flask import Blueprint, abort, jsonify, redirect, render_template, request, url_for, g

import fw_data as data

bp = Blueprint("fw", __name__)



@bp.before_app_request
def _fresh_lookups():
    """The lookups of fw_data are built once per request and kept on g. A
    request normally has a g of its own; under one long-lived app context
    (the tests, a script) it does not, so each request starts them afresh."""
    g.pop("_fw", None)


# The frame of 3.0 (PLAN.md section 3): six reading doors and Race control.
# Each page names its tab; the tab says which door it stands behind.
DOORS = (("home", "Home"), ("championships", "Championships"), ("paddock", "Paddock"),
         ("timeline", "Timeline"), ("hall", "Hall of fame"), ("newsroom", "Newsroom"))
DOOR_OF = {"home": "home", "championships": "championships", "overview": "championships",
           "season": "championships", "paddock": "paddock", "hall": "hall",
           "newsroom": "newsroom", "timeline": "timeline", "workshop": "race"}
# Where the series switch applies. On the pages of one series it changes
# the series; on the timeline it narrows the lanes, and "All" is offered.
SWITCHED = {"paddock", "hall", "newsroom", "timeline"}
SWITCH_ARG, SWITCH_COOKIE = "series", "fw_series"


def series_pick():
    """The series switch: "all" or a championship's address. Set by
    ?series= on any page and kept in a cookie, so it stays set as the
    reader moves around (PLAN.md section 1)."""
    for v in (request.args.get(SWITCH_ARG), request.cookies.get(SWITCH_COOKIE)):
        if v == "all" or (v and data.series_by_slug(v)):
            return v
    return "all"


@bp.after_app_request
def _keep_the_switch(resp):
    v = request.args.get(SWITCH_ARG)
    if request.method == "GET" and v and (v == "all" or data.series_by_slug(v)):
        resp.set_cookie(SWITCH_COOKIE, v, max_age=31536000, samesite="Lax")
    return resp


def door_href(door, here=None):
    """The address a door of the top bar opens."""
    if door == "home":
        return url_for("fw.home")
    if door == "championships":
        return url_for("fw.championships")
    if door == "timeline":
        return url_for("fw.timeline")
    if door == "race":
        return url_for("fw.workshop")
    if door == "paddock":
        # The switch is kept in its cookie, so the Paddock opens on it.
        return url_for("fw.drivers")
    if door == "hall":
        return url_for("fw.hall")
    # The newsroom opens on the switch's choice, kept in its cookie.
    return url_for("fw.newsroom")


def switch_href(slug):
    """The address the series switch leads to for one choice: the same page
    in another series where the page is of one series, else this page.
    A country or a tile chosen on a Paddock list belongs to the series it was
    chosen in, so a change of series lets go of it."""
    args = dict(request.view_args or {})
    query = {k: v for k, v in request.args.items() if k not in (SWITCH_ARG, "nat", "only")}
    if "slug" in args and slug != "all":
        args["slug"] = slug
    query[SWITCH_ARG] = slug
    return url_for(request.endpoint, **args, **query)


def here_with(**params):
    """This page's address with these query parameters set (None removes
    one): how a Paddock list's sorts, views, tiles and flags keep each other."""
    return data.core.with_query(request.full_path, **params)


@bp.app_context_processor
def chrome():
    """What the bar at the top needs on every page of the app."""
    theme = request.cookies.get("fw_theme")
    return {"all_series": data.all_series(),
            "theme": theme if theme in ("day", "night") else "",
            "ink_on": data.ink_on, "fwd": data,
            "DOORS": DOORS, "DOOR_OF": DOOR_OF, "SWITCHED": SWITCHED,
            "door_href": door_href, "switch_href": switch_href,
            "series_pick": series_pick, "here_with": here_with}


def _series(slug):
    s = data.series_by_slug(slug)
    if s is None:
        abort(404)
    return s


def address_of(kind, ident):
    """The page in this front for an address of the 1.6 app, which named a
    thing by its id alone. Used by the forwards left in app.py."""
    if kind == "entry":
        _s, fid = data.entry_address(ident)
        return url_for("fw.constructor", fid=fid) if fid else url_for("fw.home")
    # A person, a team or a place has a page of its own in the Paddock,
    # whatever championship it raced in (3.0, PLAN.md 4.7).
    paddock = {"driver": ("fw.driver", "did"), "constructor": ("fw.constructor", "fid"),
               "engine": ("fw.manufacturer", "mid"), "staff": ("fw.person", "sid"),
               "circuit": ("fw.circuit", "cid")}
    if kind in paddock:
        endpoint, key = paddock[kind]
        return url_for(endpoint, **{key: ident})
    # A championship ("series"), else the first there is.
    series = data.all_series()
    s = next((x for x in series if x["id"] == ident), series[0] if series else None)
    if s is None:
        return url_for("fw.home")
    return url_for("fw.series", slug=s["slug"])


bp.add_app_template_global(address_of, "fw_address")


# ---------------------------------------------------------------- the world
@bp.route("/")
def home():
    """Home (PLAN.md 4.1): the wordmark and the world's figures, a card for
    each championship, the timeline as a slim strip, what is coming up,
    the figure tiles and the newsstand. 1.6's dashboard, without its
    layout editor, wallpaper and moving background."""
    return render_template("fw_home.html", tab="home", counts=data.world_counts(),
                           cards=[data.champ_card(s) for s in data.all_series()],
                           strip=data.timeline_strip(), up=data.coming_up(),
                           stand=data.newsstand())


@bp.route("/championships")
def championships():
    """Championships (PLAN.md 4.2): 1.6's page whole, with the cars, each
    championship's own colour and its reigning champions; the five leagues
    beneath, where a card is dragged to another league or another place."""
    leagues = core_leagues()
    columns = {t: [] for t in leagues}
    for s in data.all_series():
        columns.setdefault(s["tier"], []).append(s)
    return render_template("fw_championships.html", tab="championships",
                           counts=data.world_counts(),
                           cards=[data.champ_card(s) for s in data.all_series()],
                           leagues=leagues, columns=columns)


def core_leagues():
    """[(tier, name, rules)] of the five leagues: the class, the licence
    points for the title and the prize (app.league_rules)."""
    core = data.core
    rules = core.league_rules()
    return {t: {"name": pair[0], **rules[t]} for t, pair in core.LEAGUES.items()}


@bp.route("/search.json")
def search_json():
    return jsonify(data.search_index(url_for))


@bp.route("/timeline")
def timeline():
    """The timeline (PLAN.md 4.8): years across, a lane for each
    championship, in two zooms. The zoom lives in the address, as a list's
    order does (Sam, 2026-12-04); the series switch narrows the lanes."""
    pick = series_pick()
    zoom = request.args.get("zoom", "overview")
    zoom = zoom if zoom in data.ZOOMS else "overview"
    v = data.timeline_view(pick if pick != "all" else None)
    return render_template("fw_timeline.html", v=v, tab="timeline", zoom=zoom)


# ------------------------------------------------------------- Hall of fame
@bp.route("/hall-of-fame")
def hall():
    """The Hall of fame (PLAN.md 4.9): the one dark room of the app. The
    wall of champions, the records as plaques in four groups, and 2.0's
    champions and leaders tables at full size; the series switch narrows
    all of it to one championship."""
    pick = series_pick()
    s = data.series_by_slug(pick) if pick != "all" else None
    return render_template("fw_hall.html", tab="hall", sub="hall", v=data.hall_view(s),
                           pick_series=s)


@bp.route("/hall-of-fame/compare")
def compare():
    """Compare (PLAN.md 4.12): two drivers or two constructors side by side,
    in the championship on the switch, or across every one with All."""
    pick = series_pick()
    s = data.series_by_slug(pick) if pick != "all" else None
    kind = "constructors" if request.args.get("kind") == "constructors" else "drivers"
    v = data.compare_view(s, kind, request.args.get("a", type=int), request.args.get("b", type=int))
    return render_template("fw_compare.html", tab="hall", sub="compare", v=v, pick_series=s)


def compare_href(kind, ident):
    """The way from a driver's or a constructor's page to Compare, with them
    picked first. The switch stays as it is where it holds them; where it
    names a championship they never raced in, the link sets it to All."""
    pick = series_pick()
    args = {"kind": kind, "a": ident}
    s = data.series_by_slug(pick) if pick != "all" else None
    if s is not None and not data.compared_in(s, kind, ident):
        args["series"] = "all"
    return url_for("fw.compare", **args)


bp.add_app_template_global(compare_href, "compare_href")


@bp.route("/hall-of-fame/<key>")
def hall_table(key):
    """One record's full table: every holder, in order, where a plaque of
    the hall shows the first five."""
    if key not in data.HALL_KEYS:
        abort(404)
    pick = series_pick()
    s = data.series_by_slug(pick) if pick != "all" else None
    return render_template("fw_hall_table.html", tab="hall", sub="hall", rec=data.hall_records(s)[key],
                           groups=data.HALL_GROUPS, records=data.HALL_RECORDS, pick_series=s)


@bp.route("/glossary")
def glossary():
    return render_template("fw_glossary.html", groups=data.GLOSSARY, tab="glossary")


# --------------------------------------------------------------- one series
CHAMP_SORTS = ("grid", "debut", "titles", "wins", "name")


@bp.route("/championships/<slug>")
def series(slug):
    """A championship (PLAN.md 4.3): its banner and figures, its champions,
    its slim timeline, the constructors' and the drivers' tables of the
    1.6 hub, its circuits, its records, and its eras and rules."""
    s = _series(slug)
    sort = request.args.get("sort", "grid")
    sort = sort if sort in CHAMP_SORTS else "grid"
    return render_template("fw_series.html", series=s, tab="overview", sort=sort,
                           card=data.champ_card(s), roll=data.roll_of_honour(s),
                           v=data.championship_view(s, sort), strip=data.timeline_strip(s),
                           overviews=data.season_overviews(s), eras=data.eras_view(s),
                           era_colours=data.era_colours(s), leaders=data.leaders(s, 5))


@bp.route("/<slug>/")
def series_2_0(slug):
    """2.0's address of a championship, forwarded (PLAN.md section 3)."""
    s = _series(slug)
    return redirect(url_for("fw.series", slug=s["slug"], **request.args))


@bp.route("/championships/<slug>/season/<int:n>")
def season(slug, n):
    """A season (PLAN.md 4.4): the head, the results, the title fight with
    its handle, the constructors, the grid with arrivals and departures,
    the awards, the stewards, the car and rules, the calendar, the news."""
    s = _series(slug)
    v = data.season_view(s, n)
    if v is None:
        abort(404)
    return render_template("fw_season.html", series=s, tab="season", v=v, se=v["season"],
                           rules=data.season_rules(v["season"]))


@bp.route("/championships/<slug>/season/<int:n>/round/<int:rnd>")
def round_(slug, n, rnd):
    """A round (PLAN.md 4.5): the classification, the fastest lap, the
    penalties and both tables as they stood after it."""
    s = _series(slug)
    v = data.round_view(s, n, rnd)
    if v is None:
        abort(404)
    return render_template("fw_round.html", series=s, tab="season", v=v, se=v["season"])


@bp.route("/<slug>/season/<int:n>")
def season_2_0(slug, n):
    """2.0's address of a season, forwarded (PLAN.md section 3)."""
    s = _series(slug)
    return redirect(url_for("fw.season", slug=s["slug"], n=n, **request.args))


@bp.route("/<slug>/season/<int:n>/round/<int:rnd>")
def round_2_0(slug, n, rnd):
    """2.0's address of a round, forwarded."""
    s = _series(slug)
    return redirect(url_for("fw.round_", slug=s["slug"], n=n, rnd=rnd, **request.args))


# ---------------------------------------------------------------- Paddock
# PLAN.md 4.6 and 4.7: six lists of one design, and a page behind each row.
# A person, a team or a place has one page whatever championship it raced
# in, so a Paddock address names no championship: /paddock/drivers/14.
PADDOCK_ITEMS = ("fw.driver", "fw.person", "fw.constructor", "fw.manufacturer", "fw.circuit")
PADDOCK_LISTS = ("fw.drivers", "fw.people", "fw.constructors", "fw.manufacturers", "fw.circuits")
VIEWS = ("figures", "career")


@bp.url_defaults
def _paddock_without_a_series(endpoint, values):
    """2.0 named a championship in every link to a driver, a team or a place,
    and the pages of later stages still do (the season, the round, the hall
    of fame, the newsroom). A Paddock page is the same in every championship:
    the name is dropped from a link to one, and on a link to a list it becomes
    the series switch."""
    if endpoint in PADDOCK_ITEMS:
        values.pop("slug", None)
        if endpoint == "fw.person" and "part" not in values and "sid" in values:
            p = data._people().get(values["sid"])
            values["part"] = data.staff_part(p["role"] if p else "")
    elif endpoint in PADDOCK_LISTS and "slug" in values:
        values[SWITCH_ARG] = values.pop("slug")


@bp.route("/paddock")
def paddock():
    return redirect(url_for("fw.drivers", **request.args))


def _paddock_list(part):
    """One of the six lists (PLAN.md 4.6): the head with its tiles, the
    nationalities, and the rows in the view and the order asked for."""
    pick = series_pick()
    s = data.series_by_slug(pick) if pick != "all" else None
    view = request.args.get("view", "figures")
    view = view if view in VIEWS else "figures"
    v = data.paddock_list(part, s, sort=request.args.get("sort", ""),
                          only=request.args.get("only", ""), nat=request.args.get("nat", ""))
    return render_template("fw_paddock.html", tab="paddock", sub=part, v=v, view=view,
                           pick_series=s, label=dict(data.PADDOCK)[part], listing=True)


@bp.route("/paddock/drivers")
def drivers():
    return _paddock_list("drivers")


@bp.route("/paddock/<any(ceos, directors):part>")
def people(part):
    return _paddock_list(part)


@bp.route("/paddock/constructors")
def constructors():
    return _paddock_list("constructors")


@bp.route("/paddock/manufacturers")
def manufacturers():
    return _paddock_list("manufacturers")


@bp.route("/paddock/circuits")
def circuits():
    return _paddock_list("circuits")


@bp.route("/paddock/drivers/<int:did>")
def driver(did):
    v = data.driver_page(did)
    if v is None:
        abort(404)
    return render_template("fw_driver.html", tab="paddock", sub="drivers", v=v)


@bp.route("/paddock/<any(ceos, directors):part>/<int:sid>")
def person(part, sid):
    v = data.person_page(sid)
    if v is None:
        abort(404)
    if v["part"] != part:
        # A CEO's page stands under CEOs, a director's under Directors.
        return redirect(url_for("fw.person", part=v["part"], sid=sid))
    return render_template("fw_person.html", tab="paddock", sub=part, v=v)


@bp.route("/paddock/constructors/<int:fid>")
def constructor(fid):
    v = data.constructor_page(fid)
    if v is None:
        abort(404)
    return render_template("fw_constructor.html", tab="paddock", sub="constructors", v=v)


@bp.route("/paddock/manufacturers/<int:mid>")
def manufacturer(mid):
    v = data.manufacturer_page(mid)
    if v is None:
        abort(404)
    return render_template("fw_manufacturer.html", tab="paddock", sub="manufacturers", v=v)


@bp.route("/paddock/circuits/<int:cid>")
def circuit(cid):
    v = data.circuit_page(cid)
    if v is None:
        abort(404)
    return render_template("fw_circuit.html", tab="paddock", sub="circuits", v=v)


# 2.0's addresses of the Paddock, inside a championship, forwarded: a list
# opens with the switch on that championship, a page as it is.
LISTS_2_0 = {"drivers": "fw.drivers", "constructors": "fw.constructors",
             "engines": "fw.manufacturers", "circuits": "fw.circuits"}
ITEMS_2_0 = {"drivers": ("fw.driver", "did"), "constructors": ("fw.constructor", "fid"),
             "engines": ("fw.manufacturer", "mid"), "staff": ("fw.person", "sid"),
             "circuits": ("fw.circuit", "cid")}


@bp.route("/<slug>/<any(drivers, constructors, engines, staff, circuits):part>")
def paddock_2_0(slug, part):
    s = _series(slug)
    if part == "staff":
        return redirect(url_for("fw.people", part="ceos", series=s["slug"]))
    return redirect(url_for(LISTS_2_0[part], series=s["slug"]))


@bp.route("/<slug>/<any(drivers, constructors, engines, staff, circuits):part>/<int:ident>")
def paddock_item_2_0(slug, part, ident):
    _series(slug)
    endpoint, key = ITEMS_2_0[part]
    return redirect(url_for(endpoint, **{key: ident}))


@bp.route("/<slug>/eras")
def eras(slug):
    """2.0's page of eras is part of the championship's page now (PLAN.md 4.3, item 9)."""
    s = _series(slug)
    return redirect(url_for("fw.series", slug=s["slug"]) + "#eras")


@bp.route("/<slug>/records")
def records(slug):
    """2.0's records of one championship are the Hall of fame now, with the
    switch on that championship (PLAN.md section 3)."""
    s = _series(slug)
    return redirect(url_for("fw.hall", series=s["slug"]))


@bp.route("/<slug>/compare")
def compare_2_0(slug):
    """2.0's Compare, inside one championship: Compare beside the hall now,
    with the switch on that championship and the same two picked."""
    s = _series(slug)
    args = {k: v for k, v in request.args.items() if k in ("kind", "a", "b")}
    return redirect(url_for("fw.compare", series=s["slug"], **args))


@bp.route("/<slug>/news")
def news(slug):
    """2.0's stories of one championship are the Newsroom now, with the switch
    on that championship and, where one was picked, its paper (PLAN.md 3)."""
    s = _series(slug)
    pp = next((p for p in data.news_papers() if p["id"] == request.args.get("paper", type=int)), None)
    return redirect(url_for("fw.newsroom", series=s["slug"], **({"paper": pp["slug"]} if pp else {})))


# ---------------------------------------------------------------- Newsroom
def _news_year():
    """The year asked for (?year=, as it is read: Year 0 is 0), as stored;
    None when none is asked for or it is not a year of the world."""
    shown = request.args.get("year", type=int)
    if shown is None:
        return None
    stored = data.core.year_stored(shown)
    return stored if any(y["yn"] == stored for y in data._years()) else None


@bp.route("/newsroom")
def newsroom():
    """The Newsroom (PLAN.md 4.10): the covers, the papers down the side as
    accounts, the feed, the names most mentioned. A paper, a year and a name
    narrow the feed, and the series switch narrows everything."""
    pick = series_pick()
    s = data.series_by_slug(pick) if pick != "all" else None
    paper = data.paper_by_slug(request.args.get("paper", ""))
    v = data.newsroom_view(s, paper, _news_year(), request.args.get("name", ""))
    return render_template("fw_newsroom.html", tab="newsroom", sub="feed", v=v, pick_series=s)


@bp.route("/newsroom/<pslug>")
def paper(pslug):
    """A paper's page (PLAN.md 4.10, item 5): its cover as a banner, what it
    covers, its figures, its issues by year, its posts."""
    pp = data.paper_by_slug(pslug)
    if pp is None:
        abort(404)
    pick = series_pick()
    s = data.series_by_slug(pick) if pick != "all" else None
    return render_template("fw_paper.html", tab="newsroom", sub=pp["slug"], v=data.paper_page(pp, s),
                           pick_series=s)


@bp.route("/fw/")
@bp.route("/fw/<path:rest>")
def preview_address(rest=""):
    """The address the preview of 2026-11-30 lived at, forwarded."""
    return redirect("/" + rest)
