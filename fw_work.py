"""Race control (3.0, PLAN.md 4.11): where the record is entered and edited.
Begun as 2.0's Workshop.

Its pages hang on the same blueprint as the reading pages (fw_views.bp).
A page here shows a form; what the form saves is decided by the handler in
app.py that the form posts to, which is the code the tests have covered
since 1.5. So a form here keeps the field names its handler reads.

Every address starts /race-control (PLAN.md section 3). The 2.0 address of
a page is a second route above the new one; app._forward_old_addresses
forwards it.
"""
from flask import abort, redirect, render_template, request, url_for

import fw_data as data
from fw_views import bp


@bp.route("/workshop")
@bp.route("/race-control")
def workshop():
    """The Overview: what needs you, and the shortcuts."""
    return render_template("fw_workshop.html", tab="workshop", ws="home", v=data.overview_view(),
                           market=data.market_season())


@bp.route("/race-control/record")
def record():
    """The record: the lists and forms of every kind of thing it holds."""
    return render_template("fw_ws_record.html", tab="workshop", ws="record", counts=data.record_counts())


@bp.route("/race-control/market")
@bp.route("/race-control/market/<slug>/<int:n>")
def market(slug=None, n=None):
    """The Driver market (PLAN.md 4.11), one season at a time. Without a
    season it opens on the running one (data.market_season). `view=table`
    is the plain table for bulk work; Loans is its second tab (list_loans)."""
    if slug is None:
        s, se = data.market_season()
        if s is not None:
            return redirect(url_for("fw.market", slug=s["slug"], n=se["n"], **request.args))
        return render_template("fw_ws_market.html", tab="workshop", ws="market", v=None, view="board")
    s = data.series_by_slug(slug)
    v = data.market_view(s, n) if s else None
    if v is None:
        abort(404)
    view = request.args.get("view", "board")
    return render_template("fw_ws_market.html", tab="workshop", ws="market", v=v,
                           view=view if view in ("board", "table") else "board")


@bp.route("/workshop/seasons")
@bp.route("/race-control/seasons")
def seasons():
    """Every season of every series, with the ways into it."""
    db = data.db()
    facts = {r["id"]: r for r in db.execute("""
        SELECT s.id,
               (SELECT COUNT(*) FROM team_entry te WHERE te.season_id = s.id) AS entries,
               (SELECT COUNT(*) FROM race r WHERE r.season_id = s.id AND r.is_cancelled = 0) AS rounds,
               (SELECT COUNT(*) FROM race r WHERE r.season_id = s.id AND r.is_cancelled = 0
                  AND EXISTS (SELECT 1 FROM race_result rr WHERE rr.race_id = r.id)) AS run
        FROM season s""")}
    return render_template("fw_ws_seasons.html", tab="workshop", ws="seasons", facts=facts)

