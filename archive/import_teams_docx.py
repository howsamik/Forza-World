"""
Load the two Formula XS history documents into the database.

Three steps, each idempotent:

  1. Season 20 - the document covers it, the database stopped at 19.
  2. Per-season car model, engine model and final WCC position onto team_entry.
  3. The written team history onto franchise.

Run `rework_franchises.py` first: this script matches team entries by the
document's spelling of the team name, which that script normalises.

    python import_teams_docx.py [path/to/ifma.db]

The parsed documents live in seasons.json / narratives.json next to this file;
regenerate them with the parser in the docs folder if the sources change.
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

import json
import os
import sqlite3
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except AttributeError:
    pass

HERE = _PROJECT
DB = sys.argv[1]
DATA = os.path.join(HERE, "docs_data")

FORMULA_X = 7

# Narrative headings vs. the canonical franchise names.
NARRATIVE_ALIAS = {
    "Aston Martin": "Aston Martin Racing",
    "Alpha Tauri": "AlphaTauri",
    "VolksWagen I.D. Racing Team": "VW I.D. Racing Team",
}

# The document spells the Season 1 Red Bull junior team with a space; the
# Formula S list and the database both write it closed up.
TEAM_ALIAS = {"Alpha Tauri": "AlphaTauri"}

# Season 20 is a fresh year at the end of the GEN 5 era.
SEASON_20 = {"number": 20, "year_name": "Year 20", "era_name": "GEN 5 - Blown Turbo V12 era"}


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as fh:
        return json.load(fh)


def manufacturer_for(db, supplier):
    """'Ferrari (factory support)' -> the Ferrari manufacturer row."""
    name = supplier.split("(")[0].strip()
    row = db.execute("SELECT id FROM manufacturer WHERE name = ? COLLATE NOCASE",
                     (name,)).fetchone()
    if row:
        return row["id"]
    row = db.execute("SELECT id FROM manufacturer WHERE name = 'Unspecified'").fetchone()
    return row["id"] if row else None


# ---------------------------------------------------------------------------
# 1. Season 20
# ---------------------------------------------------------------------------
def add_season_20(db, seasons):
    entries = [e for e in seasons if e["season"] == 20]
    if not entries:
        print("season 20: nothing in the document")
        return None

    era = db.execute("SELECT * FROM era WHERE name = ? AND championship_id = ?",
                     (SEASON_20["era_name"], FORMULA_X)).fetchone()
    if era is None:
        print("season 20: era %r not found - skipped" % SEASON_20["era_name"])
        return None

    existing = db.execute(
        "SELECT s.id FROM season s JOIN era e ON e.id = s.era_id "
        "WHERE s.season_number = ? AND e.championship_id = ?",
        (SEASON_20["number"], FORMULA_X)).fetchone()
    if existing:
        print("season 20: already present (id %d)" % existing["id"])
        return existing["id"]

    year = db.execute("SELECT id FROM year WHERE name = ?",
                       (SEASON_20["year_name"],)).fetchone()
    if year is None:
        cur = db.execute("INSERT INTO year (name) VALUES (?)", (SEASON_20["year_name"],))
        year_id = cur.lastrowid
    else:
        year_id = year["id"]

    cur = db.execute(
        "INSERT INTO season (era_id, year_id, season_number, is_completed, "
        "start_quarter, end_quarter, spec_engine) VALUES (?, ?, ?, 0, 1, 4, ?)",
        (era["id"], year_id, SEASON_20["number"], era["name"]))
    season_id = cur.lastrowid
    # The era now runs one year longer.
    db.execute("UPDATE era SET end_year_id = ? WHERE id = ?", (year_id, era["id"]))

    made_entries = made_contracts = 0
    for e in entries:
        franchise = db.execute("""
            SELECT te.franchise_id, te.current_budget, te.color_primary,
                   te.color_secondary, te.color_accent, te.logo_image
            FROM team_entry te
            JOIN season s ON s.id = te.season_id
            JOIN era er ON er.id = s.era_id
            WHERE te.team_name = ? AND er.championship_id = ?
            ORDER BY s.season_number DESC LIMIT 1""",
            (TEAM_ALIAS.get(e["team_name"], e["team_name"]), FORMULA_X)).fetchone()
        if franchise is None:
            print("  ! no earlier entry named %r - skipped" % e["team_name"])
            continue
        cur = db.execute(
            "INSERT INTO team_entry (franchise_id, season_id, manufacturer_id, "
            "team_name, current_budget, color_primary, color_secondary, "
            "color_accent, logo_image) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (franchise["franchise_id"], season_id,
             manufacturer_for(db, e["engine_supplier"]), e["team_name"],
             # Budget rolls over from the closing balance of the last season.
             franchise["current_budget"], franchise["color_primary"],
             franchise["color_secondary"], franchise["color_accent"],
             franchise["logo_image"]))
        entry_id = cur.lastrowid
        made_entries += 1

        for i, name in enumerate([d.strip() for d in e["drivers"].split(",")]):
            driver = db.execute(
                "SELECT id, preferred_number FROM driver WHERE full_name = ?",
                (name,)).fetchone()
            if driver is None:
                print("  ! driver %r not found (%s)" % (name, e["team_name"]))
                continue
            db.execute(
                "INSERT INTO contract (driver_id, team_entry_id, role, "
                "priority_order, salary, duration_years, race_number) "
                "VALUES (?, ?, ?, ?, 0, 1, ?)",
                (driver["id"], entry_id, "Lead" if i == 0 else "Second",
                 i + 1, driver["preferred_number"]))
            made_contracts += 1

    print("season 20: created season %d, %d entries, %d contracts"
          % (season_id, made_entries, made_contracts))
    return season_id


# ---------------------------------------------------------------------------
# 2. Car model, engine model, WCC position
# ---------------------------------------------------------------------------
def wcc_number(text):
    """'5th in WCC' -> 5.  'XX in WCC' (season in progress) -> None."""
    head = text.split()[0] if text.split() else ""
    digits = "".join(ch for ch in head if ch.isdigit())
    return int(digits) if digits else None


def import_entry_details(db, seasons):
    filled = missing = 0
    for e in seasons:
        row = db.execute("""
            SELECT te.id FROM team_entry te
            JOIN season s ON s.id = te.season_id
            JOIN era er ON er.id = s.era_id
            WHERE te.team_name = ? AND s.season_number = ? AND er.championship_id = ?""",
            (TEAM_ALIAS.get(e["team_name"], e["team_name"]), e["season"],
             FORMULA_X)).fetchone()
        if row is None:
            print("  ! no entry for %r S%d" % (e["team_name"], e["season"]))
            missing += 1
            continue
        db.execute(
            "UPDATE team_entry SET car_model = ?, engine_model = ?, wcc_position = ? "
            "WHERE id = ?",
            (e["car_model"], e["engine_model"], wcc_number(e["wcc"]), row["id"]))
        filled += 1
    print("entry details: %d filled, %d unmatched" % (filled, missing))


# ---------------------------------------------------------------------------
# 3. Franchise histories
# ---------------------------------------------------------------------------
def import_histories(db, narratives):
    filled = missing = 0
    for n in narratives:
        name = NARRATIVE_ALIAS.get(n["name"], n["name"])
        row = db.execute("SELECT id FROM franchise WHERE original_name = ?",
                         (name,)).fetchone()
        if row is None:
            print("  ! no franchise named %r" % name)
            missing += 1
            continue
        db.execute("UPDATE franchise SET history = ? WHERE id = ?",
                   (n["history"], row["id"]))
        filled += 1
    print("histories: %d written, %d unmatched" % (filled, missing))


# ---------------------------------------------------------------------------
# 4. Race numbers on contracts
# ---------------------------------------------------------------------------
def backfill_race_numbers(db):
    """The driver roster gives one number per driver; contracts carry none."""
    cur = db.execute(
        "UPDATE contract SET race_number = ("
        "  SELECT d.preferred_number FROM driver d WHERE d.id = contract.driver_id)"
        " WHERE race_number IS NULL")
    print("race numbers: %d contracts filled" % cur.rowcount)


# ---------------------------------------------------------------------------
# 5. Driver nationality and number
# ---------------------------------------------------------------------------
# The roster spells one driver differently from the pairing list it sits next
# to; the pairings are what the database was built from, so they win.
DRIVER_ALIAS = {"Nikolas Karkels": "Nicolas Karkels"}


def sync_drivers(db, roster):
    """Nationality and race number from the roster, which is authoritative."""
    changed = []
    for x in roster:
        name = DRIVER_ALIAS.get(x["name"], x["name"])
        row = db.execute(
            "SELECT id, nationality, preferred_number FROM driver WHERE full_name = ?",
            (name,)).fetchone()
        if row is None:
            print("  ! roster driver %r not in the database" % name)
            continue
        if (row["nationality"] or "").lower() != x["nat"].lower():
            changed.append("%s nationality %s -> %s"
                           % (name, row["nationality"] or "unset", x["nat"].lower()))
            db.execute("UPDATE driver SET nationality = ? WHERE id = ?",
                       (x["nat"].lower(), row["id"]))
        if row["preferred_number"] != x["num"]:
            changed.append("%s number %s -> %s"
                           % (name, row["preferred_number"], x["num"]))
            db.execute("UPDATE driver SET preferred_number = ? WHERE id = ?",
                       (x["num"], row["id"]))
    print("drivers: %d field(s) corrected" % len(changed))
    for line in changed:
        print("    %s" % line)


def main():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")

    seasons = load("seasons.json")
    narratives = load("narratives.json")
    roster = load("drivers.json")["roster"]

    add_season_20(db, seasons)
    import_entry_details(db, seasons)
    import_histories(db, narratives)
    sync_drivers(db, roster)
    backfill_race_numbers(db)

    db.commit()
    db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
