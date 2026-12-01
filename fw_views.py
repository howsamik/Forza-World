"""Forza World 2.0: the pages. A Flask blueprint (a bundle of routes that the
app in app.py plugs in), mounted under /fw while it is built.

The idea of the new front, in one line: you are always inside one racing
series, and every season of it is one click away. What each page shows is
gathered in fw_data.py; how it looks is static/fw/fw.css.

Nothing here writes to the database. Editing stays in the 1.6 pages until
it is rebuilt, and each page here links to the 1.6 form that edits it.
"""
from flask import Blueprint, abort, jsonify, render_template, request, url_for

import fw_data as data

bp = Blueprint("fw", __name__, url_prefix="/fw")

SORTS = ("debut", "titles", "wins", "name")


@bp.context_processor
def chrome():
    """What the bar at the top needs on every page."""
    theme = request.cookies.get("fw_theme")
    return {"all_series": data.all_series(),
            "theme": theme if theme in ("day", "night") else "",
            "ink_on": data.ink_on}


def _series(slug):
    s = data.series_by_slug(slug)
    if s is None:
        abort(404)
    return s


def _sort():
    v = request.args.get("sort", "debut")
    return v if v in SORTS else "debut"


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
    return render_template("fw_season.html", series=s, tab="season", v=v, se=v["season"])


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
    return render_template("fw_constructors.html", series=s, tab="constructors", sort=_sort(),
                           grid=data.constructor_grid(s, _sort()))


@bp.route("/<slug>/constructors/<int:fid>")
def constructor(slug, fid):
    s = _series(slug)
    v = data.constructor_view(fid)
    if v is None:
        abort(404)
    return render_template("fw_constructor.html", series=s, tab="constructors", v=v)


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


@bp.route("/<slug>/records")
def records(slug):
    s = _series(slug)
    return render_template("fw_records.html", series=s, tab="records",
                           leaders=data.leaders(s, 10), bests=data.season_records(s))


@bp.route("/<slug>/news")
def news(slug):
    s = _series(slug)
    seasons, loose = data.news_view(s)
    return render_template("fw_news.html", series=s, tab="news", seasons=seasons, loose=loose)
