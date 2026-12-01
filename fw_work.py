"""Forza World 2.0: the Workshop, where the record is entered and edited.

Its pages hang on the same blueprint as the reading pages (fw_views.bp).
A page here shows a form; what the form saves is decided by the handler in
app.py that the form posts to, which is the code the tests have covered
since 1.5. So a form here keeps the field names its handler reads.
"""
from flask import render_template

import fw_data as data
from fw_views import bp


def _count(table):
    return data.db().execute("SELECT COUNT(*) FROM %s" % table).fetchone()[0]


@bp.route("/workshop")
def workshop():
    counts = {t: _count(t) for t in ("driver", "franchise", "circuit", "staff", "manufacturer",
                                     "era", "championship", "contract", "race", "news_log",
                                     "news_channel", "team_entry")}
    return render_template("fw_workshop.html", tab="workshop", ws="home", counts=counts)


@bp.route("/workshop/seasons")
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

