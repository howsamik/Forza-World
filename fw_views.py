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

SORTS = ("debut", "titles", "wins", "name")


@bp.before_app_request
def _fresh_lookups():
    """The lookups of fw_data are built once per request and kept on g. A
    request normally has a g of its own; under one long-lived app context
    (the tests, a script) it does not, so each request starts them afresh."""
    g.pop("_fw", None)


# The frame of 3.0 (PLAN.md section 3): six reading doors and Race control.
# Each page names its tab; the tab says which door it stands behind. Until
# a stage rebuilds a door, it opens the 2.0 pages it will replace: Paddock
# the lists of one series, Hall of fame its records, Newsroom its stories.
DOORS = (("home", "Home"), ("championships", "Championships"), ("paddock", "Paddock"),
         ("timeline", "Timeline"), ("hall", "Hall of fame"), ("newsroom", "Newsroom"))
DOOR_OF = {"home": "home", "championships": "championships", "overview": "championships",
           "season": "championships", "drivers": "paddock", "constructors": "paddock",
           "circuits": "paddock", "records": "hall", "news": "newsroom",
           "timeline": "timeline", "workshop": "race"}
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


def _door_series(here=None):
    """The series a door of one series opens on: the switch's, else the
    page's own, else the first."""
    pick = series_pick()
    if pick != "all":
        return data.series_by_slug(pick)
    return here or (data.all_series() or [None])[0]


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
    s = _door_series(here)
    if s is None:
        return url_for("fw.home")
    endpoint = {"paddock": "fw.drivers", "hall": "fw.records", "newsroom": "fw.news"}[door]
    return url_for(endpoint, slug=s["slug"])


def switch_href(slug):
    """The address the series switch leads to for one choice: the same page
    in another series where the page is of one series, else this page."""
    args = dict(request.view_args or {})
    query = {k: v for k, v in request.args.items() if k != SWITCH_ARG}
    if "slug" in args and slug != "all":
        args["slug"] = slug
    query[SWITCH_ARG] = slug
    return url_for(request.endpoint, **args, **query)


@bp.app_context_processor
def chrome():
    """What the bar at the top needs on every page of the app."""
    theme = request.cookies.get("fw_theme")
    return {"all_series": data.all_series(),
            "theme": theme if theme in ("day", "night") else "",
            "ink_on": data.ink_on, "fwd": data,
            "DOORS": DOORS, "DOOR_OF": DOOR_OF, "SWITCHED": SWITCHED,
            "door_href": door_href, "switch_href": switch_href,
            "series_pick": series_pick}


def _series(slug):
    s = data.series_by_slug(slug)
    if s is None:
        abort(404)
    return s


def _sort():
    v = request.args.get("sort", "debut")
    return v if v in SORTS else "debut"


def address_of(kind, ident):
    """The page in this front for an address of the 1.6 app, which named a
    thing by its id alone. Used by the forwards left in app.py."""
    if kind == "entry":
        s, fid = data.entry_address(ident)
        return url_for("fw.constructor", slug=s["slug"], fid=fid) if s else url_for("fw.home")
    s = data.home_series(kind if kind != "compare" else "series", ident)
    if s is None:
        s = (data.all_series() or [None])[0]
    if s is None:
        return url_for("fw.home")
    if kind == "series":
        return url_for("fw.series", slug=s["slug"])
    if kind == "compare":
        return url_for("fw.compare", slug=s["slug"], **request.args)
    endpoint, key = {"driver": ("fw.driver", "did"), "constructor": ("fw.constructor", "fid"),
                     "engine": ("fw.engine", "mid"), "staff": ("fw.person", "sid"),
                     "circuit": ("fw.circuit", "cid")}[kind]
    return url_for(endpoint, slug=s["slug"], **{key: ident})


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
    v = data.timeline_view()
    pick = series_pick()
    if pick != "all":
        v["lanes"] = [lane for lane in v["lanes"] if lane["series"]["slug"] == pick]
    return render_template("fw_timeline.html", v=v, tab="timeline")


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


@bp.route("/<slug>/season/<int:n>")
def season(slug, n):
    s = _series(slug)
    v = data.season_view(s, n)
    if v is None:
        abort(404)
    return render_template("fw_season.html", series=s, tab="season", v=v, se=v["season"],
                           rules=data.season_rules(v["season"]))


@bp.route("/<slug>/season/<int:n>/round/<int:rnd>")
def round_(slug, n, rnd):
    s = _series(slug)
    v = data.round_view(s, n, rnd)
    if v is None:
        abort(404)
    return render_template("fw_round.html", series=s, tab="season", v=v, se=v["season"])


@bp.route("/<slug>/drivers")
def drivers(slug):
    s = _series(slug)
    return render_template("fw_drivers.html", series=s, tab="drivers", sort=_sort(),
                           grid=data.driver_grid(s, _sort()))


@bp.route("/<slug>/drivers/<int:did>")
def driver(slug, did):
    s = _series(slug)
    v = data.driver_view(did)
    if v is None:
        abort(404)
    return render_template("fw_driver.html", series=s, tab="drivers", v=v)


@bp.route("/<slug>/constructors")
def constructors(slug):
    s = _series(slug)
    return render_template("fw_constructors.html", series=s, tab="constructors", sub="constructors",
                           sort=_sort(), grid=data.constructor_grid(s, _sort()))


@bp.route("/<slug>/constructors/<int:fid>")
def constructor(slug, fid):
    s = _series(slug)
    v = data.constructor_view(fid)
    if v is None:
        abort(404)
    return render_template("fw_constructor.html", series=s, tab="constructors", v=v)


@bp.route("/<slug>/engines")
def engines(slug):
    s = _series(slug)
    return render_template("fw_engines.html", series=s, tab="constructors", sub="engines",
                           rows=data.engines_list(s))


@bp.route("/<slug>/engines/<int:mid>")
def engine(slug, mid):
    s = _series(slug)
    v = data.engine_view(s, mid)
    if v is None:
        abort(404)
    return render_template("fw_engine.html", series=s, tab="constructors", sub="engines", v=v)


@bp.route("/<slug>/staff")
def staff(slug):
    s = _series(slug)
    return render_template("fw_staff.html", series=s, tab="constructors", sub="staff",
                           rows=data.staff_list(s))


@bp.route("/<slug>/staff/<int:sid>")
def person(slug, sid):
    s = _series(slug)
    v = data.staff_view(sid)
    if v is None:
        abort(404)
    return render_template("fw_person.html", series=s, tab="constructors", sub="staff", v=v)


@bp.route("/<slug>/circuits")
def circuits(slug):
    s = _series(slug)
    return render_template("fw_circuits.html", series=s, tab="circuits",
                           rows=data.circuits_view(s))


@bp.route("/<slug>/circuits/<int:cid>")
def circuit(slug, cid):
    s = _series(slug)
    v = data.circuit_view(cid)
    if v is None:
        abort(404)
    return render_template("fw_circuit.html", series=s, tab="circuits", v=v)


@bp.route("/<slug>/eras")
def eras(slug):
    """2.0's page of eras is part of the championship's page now (PLAN.md 4.3, item 9)."""
    s = _series(slug)
    return redirect(url_for("fw.series", slug=s["slug"]) + "#eras")


@bp.route("/<slug>/records")
def records(slug):
    s = _series(slug)
    return render_template("fw_records.html", series=s, tab="records", sub="records",
                           leaders=data.leaders(s, 10), bests=data.season_records(s))


@bp.route("/<slug>/compare")
def compare(slug):
    s = _series(slug)
    kind = "constructors" if request.args.get("kind") == "constructors" else "drivers"
    v = data.compare_view(s, kind, request.args.get("a", type=int), request.args.get("b", type=int))
    return render_template("fw_compare.html", series=s, tab="records", sub="compare", v=v)


@bp.route("/<slug>/news")
def news(slug):
    s = _series(slug)
    paper = request.args.get("paper", type=int)
    seasons, loose = data.news_view(s, paper)
    return render_template("fw_news.html", series=s, tab="news", seasons=seasons, loose=loose,
                           papers=data.papers(s), paper=paper)


@bp.route("/fw/")
@bp.route("/fw/<path:rest>")
def preview_address(rest=""):
    """The address the preview of 2026-11-30 lived at, forwarded."""
    return redirect("/" + rest)
