"""Seed the five magazines and file the existing stories under them.

Channels are the mastheads; categories stay what a story is *about*. The
filing rule below is a first pass over 513 stories that had no channel —
it is re-runnable and only ever touches rows that are still unfiled, so
anything you reassign by hand stays reassigned.

    python seed_channels.py [path/to/ifma.db]
"""

# -- ARCHIVED 2026-11-16 ------------------------------------------------
# A one-off: run once, in September 2026, and kept as a record of what was
# done to the data. Run again it can undo corrections made since. It
# refuses without --run-archived AND a database file named on the command
# line, which should be a COPY. See archive/README.md.
import os as _os
import sys as _sys
if "--run-archived" not in _sys.argv:
    _sys.exit("This script is archived. It was a one-off and is kept as a record;\n"
              "running it again can undo corrections made to ifma.db since.\n"
              "If you are sure:  python archive/%s --run-archived <a COPY of the database>\n"
              "See archive/README.md." % _os.path.basename(__file__))
_sys.argv.remove("--run-archived")
if len(_sys.argv) < 2:
    _sys.exit("Name the database file to work on - a copy, not ifma.db.")
_PROJECT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_sys.path.insert(0, _PROJECT)

import sqlite3
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except AttributeError:
    pass

DB = sys.argv[1]

# name, tagline, remit, colour, order
#
# Colours carry the personality: The Driver is a cool editorial slate,
# Subverge a technical blue-green, Helios an old-money gold, 4th Dimension
# a loud magenta, MotorArena the petrol-orange of a motoring show.
CHANNELS = [
    ("The Driver",
     "Who is racing, and who is about to stop",
     "Driver moves, contract drama and the names in the frame — Masterclass "
     "and its feeder series only.",
     "#c8d0e0", 1),
    ("Subverge Magazine",
     "Inside the garage",
     "How championships and teams actually work: rule changes coming down "
     "the line, engine programmes, and what the pit wall is really doing.",
     "#3fb8a0", 2),
    ("Helios",
     "The record, and the careers behind it",
     "Biography and statistics. Driver comparisons across seasons, career "
     "retrospectives, and the numbers when someone retires.",
     "#e0b657", 3),
    ("4th Dimension",
     "The fourth league, unfiltered",
     "Everything that happens in the 4th league, told with a straight face "
     "roughly none of the time.",
     "#ff3d8b", 4),
    ("MotorArena",
     "The big stuff",
     "Professional, Extra and Experimental, plus whatever is loud enough in "
     "4th and Masterclass to be worth the airtime.",
     "#ff7a29", 5),
]

# Filing rules.
#
# The imported stories all carry category_tag = 'info', so the category
# vocabulary gives nothing to sort by — the text is the only signal there
# is. These are keyword rules over the description, first match wins, with
# MotorArena as the catch-all. Anything filed by hand later is left alone.
KEYWORDS = [
    ("Helios", (
        "world drivers' championship", "world constructors", "wins the season",
        "champion", "title", "record", "retires", "retirement", "career",
        "milestone", "100th", "50th", "all-time", "statistic",
    )),
    ("The Driver", (
        "signs", "signed", "joins", "rejoins", "replaces", "seat", "contract",
        "retains", "leaves", "departs", "moves to", "swap", "line-up",
        "lineup", "rookie", "debut", "promoted", "dropped", "axed",
    )),
    ("Subverge Magazine", (
        "engine", "rule", "regulation", "technical", "aero", "gearbox",
        "supplier", "chassis", "power unit", "budget", "bankrupt", "strike",
        "loan", "buyout", "takeover", "facilities", "restructur",
    )),
]

# A league that has no keyword match still lands somewhere sensible.
TIER_FALLBACK = {4: "4th Dimension"}


def classify(description, tier):
    text = (description or "").lower()
    for channel, words in KEYWORDS:
        if any(w in text for w in words):
            return channel
    if tier in TIER_FALLBACK:
        return TIER_FALLBACK[tier]
    return "MotorArena"


def main():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row

    made = 0
    for name, tagline, remit, color, order in CHANNELS:
        if db.execute("SELECT 1 FROM news_channel WHERE name = ?", (name,)).fetchone():
            continue
        db.execute(
            "INSERT INTO news_channel (name, tagline, remit, color, sort_order) "
            "VALUES (?, ?, ?, ?, ?)", (name, tagline, remit, color, order))
        made += 1
    print("channels: %d created, %d already there" % (made, len(CHANNELS) - made))

    ids = {r["name"]: r["id"] for r in db.execute("SELECT id, name FROM news_channel")}

    # Only unfiled stories, so a hand correction is never undone.
    rows = db.execute("""
        SELECT news_log.id, news_log.description, championship.tier
        FROM news_log
        LEFT JOIN championship ON championship.id = news_log.championship_id
        WHERE news_log.channel_id IS NULL
    """).fetchall()

    counts = {}
    for r in rows:
        channel = classify(r["description"], r["tier"])
        db.execute("UPDATE news_log SET channel_id = ? WHERE id = ?",
                   (ids[channel], r["id"]))
        counts[channel] = counts.get(channel, 0) + 1

    db.commit()
    print("filed %d previously unfiled stories:" % len(rows))
    for name, _t, _r, _c, _o in CHANNELS:
        total = db.execute("SELECT COUNT(*) FROM news_log WHERE channel_id = ?",
                           (ids[name],)).fetchone()[0]
        print("  %-20s %5d  (+%d this run)" % (name, total, counts.get(name, 0)))
    left = db.execute("SELECT COUNT(*) FROM news_log WHERE channel_id IS NULL").fetchone()[0]
    print("  %-20s %5d" % ("still unfiled", left))
    db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
