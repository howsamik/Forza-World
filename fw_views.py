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


@bp.app_context_processor
def chrome():
    """What the bar at the top needs on every page of the app."""
    theme = request.cookies.get("fw_theme")
    return {"all_series": data.all_series(),
            "theme": theme if theme in ("day", "night") else "",
            "ink_on": data.ink_on, "fwd": data}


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
    cards = []
    for s in data.all_series():
        roll = data.roll_of_honour(s)
        done = [r for r in roll if r["wdc"]]
        cards.append({"series": s, "roll": roll, "facts": data.series_facts(s),
                      "reigning": done[-1] if done else None,
                      "open": next((r["season"] for r in reversed(roll) if not r["season"]["done"]), None)})
    return render_template("fw_home.html", cards=cards, tab="home")


@bp.route("/search.json")
def search_json():
    return jsonify(data.search_index(url_for))


@bp.route("/timeline")
def timeline():
    return render_template("fw_timeline.html", v=data.timeline_view(), tab="timeline")


@bp.route("/glossary")
def glossary():
    return render_template("fw_glossary.html", groups=data.GLOSSARY, tab="glossary")


# --------------------------------------------------------------- one series
@bp.route("/<slug>/")
def series(slug):
    s = _series(slug)
    return render_template("fw_series.html", series=s, tab="overview", sort=_sort(),
                           grid=data.constructor_grid(s, _sort()), roll=data.roll_of_honour(s),
                           facts=data.series_facts(s), leaders=data.leaders(s, 6))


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
    return render_template("fw_engine.html", series=s, tab="constructors", v=v)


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
    return render_template("fw_person.html", series=s, tab="constructors", v=v)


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
    s = _series(slug)
    return render_template("fw_eras.html", series=s, tab="overview", eras=data.eras_view(s))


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
