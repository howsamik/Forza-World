"""Remove every value the app knows it invented.

`data_note` records which values were not typed by hand:

  derived    read off something the user already wrote - a season's own
             rule sheet, say - and copied into the field the app reads.
             Transcription, not invention. LEFT ALONE by default.
  arbitrary  invented to make a feature testable. Fiction. This script
             puts each one back and forgets it.

Run with --apply to write; without it, it lists what it would undo.
Pass --derived too if you want the transcribed values reverted as well,
which you almost certainly do not.

Nothing here is clever: each column it knows how to clear is named
explicitly below. A note pointing at a column this script does not know
is reported and left, rather than guessed at.
"""
import os
import sqlite3
import sys

sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "ifma.db")
APPLY = "--apply" in sys.argv
ALSO_DERIVED = "--derived" in sys.argv

# (table, column) -> the value that means "nobody entered this".
RESET_TO = {
    ("race_result", "fastest_lap"): 0,
    ("season", "fl_points"): 0,
    ("season", "penalty_points"): 0,
    ("season", "penalty_threshold"): None,
    ("race", "laps_count"): None,
    ("race", "weather_tag"): None,
    ("race", "time_of_day"): None,
    ("season", "summary"): None,
    ("driver", "base_value"): 0,
    ("contract", "salary"): 0,
    # Real-world countries of origin, filled on the user's instruction on
    # 2026-09-17 and recorded as derived - only --derived reverts them.
    ("manufacturer", "country"): None,
    # Rule values - an era's preset or a season's departure. Cleared is
    # "not set" / "same as the era". The 2026-09-18 rule-sheet import is
    # recorded here as derived, but its real undo is its backup: it also
    # CLEARED season values that merely repeated their era.
    ("era_rule_value", "value"): None,
    ("season_rule_value", "value"): None,
}


def main():
    if not os.path.exists(DB):
        print("No database at %s" % DB)
        return 1
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    try:
        notes = db.execute(
            "SELECT * FROM data_note ORDER BY kind, table_name, column_name, row_id"
        ).fetchall()
    except sqlite3.OperationalError:
        print("This database has no data_note table - nothing was ever marked.")
        return 0

    wanted = [n for n in notes
              if n["kind"] == "arbitrary" or (ALSO_DERIVED and n["kind"] == "derived")]
    keeping = len(notes) - len(wanted)

    groups = {}
    for n in wanted:
        groups.setdefault((n["table_name"], n["column_name"], n["kind"]), []).append(n)

    if not wanted:
        print("Nothing to undo. %d note(s) in the ledger, all kept." % len(notes))
        return 0

    print("%-14s %-18s %-10s %s" % ("table", "column", "kind", "rows"))
    unknown = []
    for (table, column, kind), rows in sorted(groups.items()):
        known = (table, column) in RESET_TO
        print("%-14s %-18s %-10s %4d%s"
              % (table, column, kind, len(rows), "" if known else "   NOT KNOWN - will be left"))
        if not known:
            unknown.append((table, column))
    print()
    if keeping:
        print("%d derived value(s) will be LEFT - pass --derived to revert those too."
              % keeping)
    if unknown:
        print("%d column(s) have no reset value in this script and will be left."
              % len(unknown))

    if not APPLY:
        print("\n(dry run - pass --apply to write)")
        return 0

    done = 0
    with db:
        for (table, column, _kind), rows in sorted(groups.items()):
            if (table, column) not in RESET_TO:
                continue
            value = RESET_TO[(table, column)]
            ids = [r["row_id"] for r in rows]
            marks = ",".join("?" * len(ids))
            db.execute("UPDATE %s SET %s = ? WHERE id IN (%s)" % (table, column, marks),
                       [value] + ids)
            db.execute("DELETE FROM data_note WHERE table_name = ? AND column_name = ? "
                       "AND row_id IN (%s)" % marks, [table, column] + ids)
            done += len(ids)

    left = db.execute("SELECT COUNT(*) FROM data_note").fetchone()[0]
    print("\n%d value(s) put back. %d note(s) remain in the ledger." % (done, left))
    print("Standings are recomputed on the next page load; nothing is cached on disk.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
