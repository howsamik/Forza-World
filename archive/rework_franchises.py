"""
One-shot restructure: collapse the split franchise rows into real lineage
entities, wire up parent_franchise_id, and normalise names.

Franchise groupings come from the two "Standalone teams" lists in
"Formula XS - teams history.docx"; the parent chains come from the team
narratives in the same document. Every step is idempotent, so the script is
safe to re-run.

Run with a path argument to target a copy:  python rework_franchises.py test.db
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

# Team Mugen carries kanji in its name; the Windows console default would
# raise on it halfway through the report.
try:
    sys.stdout.reconfigure(encoding="utf-8")
except AttributeError:
    pass

DB = sys.argv[1]

# --- merges: {survivor_id: [absorbed_ids]} ------------------------------
# Cross-championship rows are one franchise entering both series.
# Within-championship rows were split on a rename and are one franchise too.
MERGES = {
    74:  [107],            # Formula Ferrari      <- Ferrari (FS)
    75:  [110],            # AlphaTauri           <- AlphaTauri (FS)
    78:  [111],            # House Lotus          <- Team Lotus (FS)
    79:  [125, 128],       # McLaren XRace        <- McLaren, McLaren FSRT (FS)
    80:  [108],            # Everest Motorsport   <- Everest Motorsport (FS)
    81:  [102],            # Cyclone Fox          <- CycloneFox Team (FS)
    82:  [83, 115],        # Toyota               <- Toyota BMW Motorsport, Toyota GR Racing (FS)
    85:  [129],            # Nihon Design Yamaha  <- Yamaha Racing (FS)
    89:  [106],            # Renault Sport        <- Renault (FS)
    90:  [116],            # Blaze Point          <- Blaze Point (FS)
    91:  [92],             # Team Mugen           <- Mugen Lexus / Mugen Honda
    94:  [119],            # Audi Sport           <- Audi Sport (FS)
    95:  [113],            # Raven Racing         <- Raven Racing (FS)
    96:  [105],            # RedBull Racing       <- RedBull Racing (FS)
    98:  [103],            # Mercedes-Benz Auto.  <- Mercedes-AMG (FS)
    101: [112],            # Velocity Racing      <- Velocity Koenigsegg (FS)
    121: [117],            # Nissan Nismo         <- Nissan
    123: [134],            # Ghost Team           <- Koenigsegg Ghost FS
    132: [137],            # Williams             <- Williams Racing
}

# --- canonical name + status, keyed by surviving franchise id -----------
# Names are the ones the standalone lists use. Per-season names stay on
# team_entry.team_name, which is where the name history actually lives.
FRANCHISE = {
    74:  ("Formula Ferrari",                     "active"),
    75:  ("AlphaTauri",                          "defunct"),
    76:  ("PulseX",                              "defunct"),
    77:  ("VW I.D. Racing Team",                 "defunct"),
    78:  ("House Lotus",                         "active"),
    79:  ("McLaren XRace",                       "active"),
    80:  ("Everest Motorsport",                  "active"),
    81:  ("Cyclone Fox Motorsport",              "defunct"),
    82:  ("Toyota",                              "defunct"),
    84:  ("Jaguar",                              "active"),
    85:  ("Nihon Design Yamaha",                 "active"),
    86:  ("Endstone Automotive",                 "defunct"),
    87:  ("Racing Endstone Renault Automotive",  "defunct"),
    88:  ("Alpine",                              "defunct"),
    89:  ("Renault Sport",                       "active"),
    90:  ("Blaze Point",                         "defunct"),
    91:  ("Team Mugen 無限",                       "defunct"),
    93:  ("Honda",                               "active"),
    94:  ("Audi Sport",                          "active"),
    95:  ("Raven Racing",                        "defunct"),
    96:  ("RedBull Racing",                      "dormant"),
    97:  ("Aston Martin Racing",                 "active"),
    98:  ("Mercedes-Benz Autosport",             "defunct"),
    99:  ("Vanwall Racing",                      "defunct"),
    100: ("Team Stellaris",                      "active"),
    101: ("Velocity Racing",                     "defunct"),
    104: ("Dark Ravens",                         "dormant"),
    109: ("Waveform+ Racing",                    "dormant"),
    114: ("Team Cyan",                           "dormant"),
    118: ("Apollo GP",                           "active"),
    120: ("Quadra",                              "active"),
    121: ("Nissan Nismo",                        "active"),
    122: ("Monster AMG Racing",                  "dormant"),
    123: ("Ghost Team",                          "active"),
    124: ("YonTenRei",                           "dormant"),
    126: ("Team 6Sense",                         "active"),
    127: ("Hoonigan",                            "dormant"),
    130: ("Alpha Romeo",                         "active"),
    131: ("Onyx Competition",                    "active"),
    132: ("Williams",                            "active"),
    133: ("Reeves ARCH Racing",                  "active"),
    135: ("SabreTxch Motorsport Movements",      "active"),
    136: ("Magma Genesis",                       "active"),
    138: ("Rayfield",                            "active"),
}

# --- lineage: {child: parent} ------------------------------------------
# Every link is stated in a team narrative: a buyout, a slot handover, or a
# facilities sale. A plain rename is a merge above, not a parent link.
PARENTS = {
    76: 75,    # PulseX          <- AlphaTauri      rebrand, kept separate per the list
    87: 86,    # Racing E.R.A.   <- Endstone        "under new leadership and a new name"
    88: 87,    # Alpine          <- Racing E.R.A.   "inherited its pit-lane slot"
    89: 88,    # Renault Sport   <- Alpine          "rebranded the operation as Renault Sport"
    82: 81,    # Toyota          <- Cyclone Fox     "a new outfit called Toyota took over the slot"
    84: 82,    # Jaguar          <- Toyota          "a garage left behind by Toyota BMW's collapse"
    93: 91,    # Honda           <- Team Mugen      "Honda purchased the Mugen facilities outright"
    94: 95,    # Audi Sport      <- Raven Racing    "Audi closed the deal at the end of the year"
    97: 96,    # Aston Martin    <- RedBull Racing  "bought a three-quarter stake"
    98: 100,   # Mercedes-Benz   <- Team Stellaris  "Mercedes Inc. bought out Stellaris GPRT"
    99: 101,   # Vanwall Racing  <- Velocity Racing "facilities were sold to Henry Vanderwell"
}

# --- per-season team names the document spells differently -------------
TEAM_NAME_FIXES = [
    ("Racing Endstone Renault Autom.", "Racing Endstone Renault Automotive"),
    ("Yamaha Racing",                  "Nihon Design Yamaha"),   # Formula X only
    ("McLaren XR",                     "McLaren XRace"),
    ("Yontenrei",                      "YonTenRei"),
    ("ARCH Racing",                    "Reeves ARCH Racing"),
    ("SabreTxch Movements",            "SabreTxch Motorsport Movements"),
]

# --- duplicate people: {survivor_id: absorbed_id} ----------------------
DRIVER_DUPES = {106: 176, 157: 177, 163: 178}   # Kubica, Andretti, Hadjar
STAFF_DUPES = {95: 94}                          # Anton Kuzsak / Anton Kuszak


def collision_check(db):
    """A merge must not put two entries of one franchise into one season."""
    bad = []
    for survivor, absorbed in MERGES.items():
        ids = [survivor] + absorbed
        marks = ",".join("?" * len(ids))
        rows = db.execute(
            "SELECT season_id, COUNT(*) n FROM team_entry "
            "WHERE franchise_id IN (%s) GROUP BY season_id HAVING n > 1" % marks,
            ids).fetchall()
        for r in rows:
            bad.append((survivor, r[0], r[1]))
    return bad


def main():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")

    clashes = collision_check(db)
    if clashes:
        print("ABORT - merge would collide on UNIQUE(franchise_id, season_id):")
        for f, s, n in clashes:
            print("  franchise %d: season %d would hold %d entries" % (f, s, n))
        return 1

    # 1. franchise merges
    moved = 0
    for survivor, absorbed in MERGES.items():
        for src in absorbed:
            if not db.execute("SELECT 1 FROM franchise WHERE id=?", (src,)).fetchone():
                continue                      # already merged on an earlier run
            for table, col in (("team_entry", "franchise_id"),
                               ("appointment", "franchise_id"),
                               ("staff", "founded_franchise_id")):
                cur = db.execute(
                    "UPDATE %s SET %s=? WHERE %s=?" % (table, col, col),
                    (survivor, src))
                moved += cur.rowcount
            db.execute("UPDATE franchise SET parent_franchise_id=? "
                       "WHERE parent_franchise_id=?", (survivor, src))
            db.execute("DELETE FROM franchise WHERE id=?", (src,))
    print("merged %d franchise rows, repointed %d references"
          % (sum(len(v) for v in MERGES.values()), moved))

    # 2. names and statuses
    for fid, (name, status) in FRANCHISE.items():
        db.execute("UPDATE franchise SET original_name=?, status=? WHERE id=?",
                   (name, status, fid))

    # 3. lineage
    db.execute("UPDATE franchise SET parent_franchise_id=NULL")
    for child, parent in PARENTS.items():
        db.execute("UPDATE franchise SET parent_franchise_id=? WHERE id=?",
                   (parent, child))
    print("set %d parent links" % len(PARENTS))

    # 4. per-season team names. "Yamaha Racing" is a Formula S name too, so
    #    that one rename is confined to Formula X entries.
    fixed = 0
    for old, new in TEAM_NAME_FIXES:
        if old == "Yamaha Racing":
            cur = db.execute(
                "UPDATE team_entry SET team_name=? WHERE team_name=? AND season_id IN ("
                "  SELECT s.id FROM season s JOIN era e ON e.id=s.era_id"
                "  WHERE e.championship_id=7)", (new, old))
        else:
            cur = db.execute("UPDATE team_entry SET team_name=? WHERE team_name=?",
                             (new, old))
        fixed += cur.rowcount
    print("renamed %d team entries" % fixed)

    # 5. duplicate people.  Four tables point at driver, not just contract;
    #    every one of them has to move before the row can go.
    for keep, drop in DRIVER_DUPES.items():
        if db.execute("SELECT 1 FROM driver WHERE id=?", (drop,)).fetchone():
            for table, col in (("contract", "driver_id"),
                               ("race_result", "driver_id"),
                               ("sponsor", "driver_id"),
                               ("circuit", "lap_record_driver_id")):
                db.execute("UPDATE %s SET %s=? WHERE %s=?" % (table, col, col),
                           (keep, drop))
            db.execute("DELETE FROM driver WHERE id=?", (drop,))
    for keep, drop in STAFF_DUPES.items():
        if db.execute("SELECT 1 FROM staff WHERE id=?", (drop,)).fetchone():
            db.execute("UPDATE appointment SET staff_id=? WHERE staff_id=?", (keep, drop))
            db.execute("DELETE FROM staff WHERE id=?", (drop,))
    db.execute("UPDATE driver SET full_name='Nicolas Karkels' "
               "WHERE full_name='Nikolas Karkels'")
    print("merged %d duplicate drivers, %d duplicate staff"
          % (len(DRIVER_DUPES), len(STAFF_DUPES)))

    db.commit()

    # 6. report
    print("\n--- franchises after restructure ---")
    for r in db.execute(
            "SELECT f.id, f.original_name, f.status, pf.original_name parent,"
            " (SELECT COUNT(*) FROM team_entry te WHERE te.franchise_id=f.id) n"
            " FROM franchise f LEFT JOIN franchise pf ON pf.id=f.parent_franchise_id"
            " ORDER BY f.original_name"):
        line = "  %3d  %-36s %-8s %2d entries" % (
            r["id"], r["original_name"], r["status"], r["n"])
        if r["parent"]:
            line += "   <- %s" % r["parent"]
        print(line)
    print("\n%d franchises" % db.execute("SELECT COUNT(*) FROM franchise").fetchone()[0])
    db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
