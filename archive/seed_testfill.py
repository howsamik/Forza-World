"""Fill ifma.db with a coherent invented world to develop against.

Everything here is made up. It is a scaffold to work with until the real
import happens, not data to keep. Every row it writes is flagged
is_seed = 1, so Settings > Test Data can take all of it back out.

REFUSES TO RUN once the database holds anything real. A single is_seed = 0
row in any seedable table stops it, because this script clears and rebuilds
the world and there is no way to do that around real data.

Deterministic: a fixed seed, so re-running produces the same world.

    python seed_testfill.py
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
import database as _database
_database.DATABASE_PATH = _os.path.abspath(_sys.argv.pop(1))

import os
import random
import sqlite3
import sys

# Derived, not hardcoded: this still pointed at "IFMA v1.2" long after
# the folder had been renamed twice, so it only ever ran by accident.
PROJECT = _PROJECT
sys.path.insert(0, PROJECT)
os.environ["IFMA_NO_BROWSER"] = "1"

import database

random.seed(20260902)

# Make sure the schema (including is_seed) exists first.
database.init_db()

db = sqlite3.connect(database.DATABASE_PATH)
db.row_factory = sqlite3.Row


def _refuse_if_real_data():
    """Stop if anything in the database is not part of a previous seed.

    This is the whole point of the check: re-seeding wipes and rebuilds,
    so once real data exists it must be impossible, not discouraged."""
    real = {}
    for table in database.SEEDABLE_TABLES:
        n = db.execute(
            f"SELECT COUNT(*) FROM {table} WHERE is_seed = 0").fetchone()[0]
        if n:
            real[table] = n
    if real:
        print("REFUSING TO RUN:", database.DATABASE_PATH)
        print()
        print("This database holds rows that are not test data:")
        for table, n in sorted(real.items()):
            print(f"    {table:<14} {n:>5} real rows")
        print()
        print("Seeding clears and rebuilds the world, so it would destroy")
        print("them. Nothing was changed.")
        db.close()
        sys.exit(1)


_refuse_if_real_data()
db.execute("PRAGMA foreign_keys = OFF")

# ---------------------------------------------------------------------------
# Clear a previous seed. The guard above has already established that every
# row in these tables is seed data. app_setting and news_category are not
# seeded and keep their defaults.
# ---------------------------------------------------------------------------
DOMAIN = list(database.SEEDABLE_TABLES)
for t in DOMAIN:
    db.execute(f"DELETE FROM {t} WHERE is_seed = 1")
db.execute("DELETE FROM sqlite_sequence WHERE name IN (%s)"
           % ",".join("?" * len(DOMAIN)), DOMAIN)

# ---------------------------------------------------------------------------
# Years
# ---------------------------------------------------------------------------
YEARS = ["Year 2026", "Year 2027", "Year 2028"]
for i, name in enumerate(YEARS, start=1):
    db.execute("INSERT INTO year (id, name) VALUES (?, ?)", (i, name))

# ---------------------------------------------------------------------------
# Championships + eras
# ---------------------------------------------------------------------------
CHAMPS = [
    (1, "Apex Grand Prix",    1, "Ground Effect Era"),
    (2, "Continental Cup",    2, "Turbo Revival Era"),
    (3, "Frontier Series",    3, "Spec Chassis Era"),
    (4, "Nightfall Trophy",   4, "Endurance Era"),
]
for cid, name, tier, era_name in CHAMPS:
    db.execute("INSERT INTO championship (id, name, tier, slp_rules_preset) "
               "VALUES (?, ?, ?, ?)", (cid, name, tier, "standard"))
    db.execute("INSERT INTO era (id, championship_id, name, base_rules, "
               "start_year_id, end_year_id) VALUES (?, ?, ?, ?, 1, NULL)",
               (cid, cid, era_name, "Open development, cost cap in force."))

# ---------------------------------------------------------------------------
# Manufacturers
# ---------------------------------------------------------------------------
MAKERS = [
    (1, "Vanmarr Motive",   4_500_000),
    (2, "Kestrel Dynamics", 3_800_000),
    (3, "Orsini Corse",     5_200_000),
    (4, "Hokuto Heavy",     3_100_000),
    (5, "Brantley Works",   2_600_000),
    (6, "Aurelia Propulsion", 4_050_000),
]
for mid, name, fee in MAKERS:
    db.execute("INSERT INTO manufacturer (id, name, base_fee, status) "
               "VALUES (?, ?, ?, 'active')", (mid, name, fee))

# ---------------------------------------------------------------------------
# Franchises, including one lineage (Trellis -> Trellis Reborn)
# ---------------------------------------------------------------------------
FRANCHISES = [
    (1, "Scuderia Valemont",  None),
    (2, "Brackwater Racing",  None),
    (3, "Nordvik Motorsport", None),
    (4, "Trellis Autosport",  None),
    (5, "Trellis Reborn",     4),
    (6, "Calder & Vance",     None),
    (7, "Pallas Racing Team", None),
    (8, "Ironwood GP",        None),
]
for fid, name, parent in FRANCHISES:
    db.execute("INSERT INTO franchise (id, parent_franchise_id, original_name, "
               "status) VALUES (?, ?, ?, ?)",
               (fid, parent, name, "defunct" if fid == 4 else "active"))

# ---------------------------------------------------------------------------
# Circuits
# ---------------------------------------------------------------------------
CIRCUITS = [
    ("Vale Ridge",        5.31, "closed outdoor", "dedicated-lane", 3, 3, 4),
    ("Port Halloran",     4.02, "street",         "trackside",      4, 4, 5),
    ("Kirenya Speedbowl", 2.48, "stadium",        "open pitlane",   2, 2, 3),
    ("Mount Sabre",       6.77, "open outdoor",   "dedicated-lane", 5, 5, 5),
    ("Delacourt Park",    4.61, "closed outdoor", "dedicated-lane", 3, 2, 4),
    ("Saltmarsh Circuit", 5.05, "semi-street",    "trackside",      4, 3, 3),
    ("Highfell",          3.94, "closed outdoor", "dedicated-lane", 2, 3, 4),
    ("Cinder Bay",        5.88, "street",         "no pitlane",     5, 4, 5),
    ("Aldergrove",        4.33, "closed outdoor", "dedicated-lane", 3, 3, 3),
    ("Torrance Flats",    3.12, "open outdoor",   "open pitlane",   1, 2, 2),
    ("Варна Ring",        4.77, "closed outdoor", "trackside",      3, 4, 4),
    ("Windrose Coast",    6.10, "semi-street",    "dedicated-lane", 4, 4, 5),
]
for i, (name, km, ctype, pit, cx, diff, rating) in enumerate(CIRCUITS, start=1):
    db.execute("INSERT INTO circuit (id, name, length_km, circuit_type, "
               "pitlane_type, complexity_score, difficulty_score, rating) "
               "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
               (i, name, km, ctype, pit, cx, diff, rating))

# ---------------------------------------------------------------------------
# Drivers
# ---------------------------------------------------------------------------
DRIVERS = [
    ("敦 Rieder",        "de", 7),   ("Callum Ashgrove",  "gb", 14),
    ("Mateo Bergaglio", "it", 3),   ("Idris Naylor",     "gb", 21),
    ("Sven Halvorsen",  "no", 9),   ("Tomás Ferreiro",   "pt", 11),
    ("Yuki Amagase",    "jp", 30),  ("Ravi Chandrasen",  "in", 44),
    ("Lukas Brenner",   "at", 5),   ("Emile Rocard",     "fr", 17),
    ("Nikola Vukas",    "hr", 23),  ("Owen Mbeki",       "za", 8),
    ("Dario Peralta",   "ar", 12),  ("Aksel Lindqvist",  "se", 2),
    ("Rafael Duarte",   "br", 27),  ("Kwame Osei",       "gh", 33),
]
for i, (name, nat, num) in enumerate(DRIVERS, start=1):
    db.execute(
        "INSERT INTO driver (id, full_name, nationality, base_value, "
        "preferred_number, status, slp_tier) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (i, name, nat, random.choice([1_500_000, 2_400_000, 3_600_000,
                                      5_200_000, 7_800_000, 11_000_000]),
         num, "retired" if i == 16 else "active",
         random.choice(["A", "B", "C"])))

# ---------------------------------------------------------------------------
# Seasons, entries, contracts, races, results
# ---------------------------------------------------------------------------
LIVERIES = [
    ("#d11010", "#ffe224", "#e8e8e8"), ("#0b6efd", "#0fd6c2", "#f2f4ff"),
    ("#1f9d55", "#e8f5a0", "#0d2f1c"), ("#8b5cf6", "#f0abfc", "#2a1a4a"),
    ("#ff7a18", "#ffd166", "#3a1d05"), ("#e11d74", "#ffd6e8", "#3d0a22"),
    ("#00b3c7", "#c6f6ff", "#05343b"), ("#5d6378", "#c7ccd8", "#22252e"),
]

# championship -> which franchises contest it
GRIDS = {
    1: [1, 2, 3, 6, 7, 8],
    2: [2, 3, 5, 6, 8],
    3: [1, 4, 6, 7, 8],
    4: [3, 5, 7, 8],
}
# championship -> (year, season_number) pairs
SCHEDULE = {
    1: [(1, 1), (2, 2), (3, 3)],
    2: [(1, 1), (2, 2)],
    3: [(1, 1), (2, 2)],
    4: [(2, 1)],
}

season_id = 0
entry_id = 0
race_id = 0
contract_id = 0
driver_pool = list(range(1, len(DRIVERS) + 1))
seasons_meta = []

for cid, _name, _tier, _era in CHAMPS:
    for year_id, number in SCHEDULE[cid]:
        season_id += 1
        # Championship 4 runs long: starts year 2 Q3, ends year 3 Q2.
        if cid == 4:
            db.execute(
                "INSERT INTO season (id, era_id, year_id, season_number, "
                "start_quarter, end_quarter, end_year_id, is_completed, "
                "spec_kg, spec_hp, spec_engine) "
                "VALUES (?, ?, ?, ?, 3, 2, 3, 1, ?, ?, ?)",
                (season_id, cid, year_id, number, 820, 720, "V6 hybrid"))
        else:
            completed = 1 if year_id < 3 else 0
            db.execute(
                "INSERT INTO season (id, era_id, year_id, season_number, "
                "start_quarter, end_quarter, is_completed, spec_kg, spec_hp, "
                "spec_engine) VALUES (?, ?, ?, ?, 1, 4, ?, ?, ?, ?)",
                (season_id, cid, year_id, number, completed,
                 random.choice([740, 795, 850]),
                 random.choice([650, 780, 900, 1000]),
                 random.choice(["V6 turbo", "V8 NA", "V10 NA", "V6 hybrid"])))
            completed_flag = completed
        seasons_meta.append((season_id, cid, year_id, number))

        # --- entries -------------------------------------------------------
        season_entries = []
        for slot, fid in enumerate(GRIDS[cid]):
            entry_id += 1
            prim, sec, acc = LIVERIES[(fid - 1) % len(LIVERIES)]
            fname = dict((f[0], f[1]) for f in FRANCHISES)[fid]
            short = fname.split()[0]
            db.execute(
                "INSERT INTO team_entry (id, franchise_id, season_id, "
                "manufacturer_id, team_name, current_budget, strikes, "
                "color_primary, color_secondary, color_accent) "
                "VALUES (?, ?, ?, ?, ?, ?, 0, ?, ?, ?)",
                (entry_id, fid, season_id,
                 ((fid + season_id) % len(MAKERS)) + 1,
                 "%s %s" % (short, ["GP", "Racing", "Motorsport",
                                    "Squadra", "Team"][slot % 5]),
                 random.randrange(18, 95) * 1_000_000, prim, sec, acc))
            season_entries.append(entry_id)

        # --- contracts: two drivers per entry -------------------------------
        random.shuffle(driver_pool)
        cursor = 0
        for te in season_entries:
            for priority in (1, 2):
                did = driver_pool[cursor % len(driver_pool)]
                cursor += 1
                contract_id += 1
                db.execute(
                    "INSERT INTO contract (id, driver_id, team_entry_id, role, "
                    "priority_order, salary, duration_years, race_number) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, NULL)",
                    (contract_id, did, te, "Lead" if priority == 1 else "Second",
                     priority,
                     random.randrange(8, 60) * 100_000,
                     random.choice([1, 1, 2, 3])))

        # --- races and results ----------------------------------------------
        rounds = 5 if cid == 1 else 4
        circuit_ids = random.sample(range(1, len(CIRCUITS) + 1), rounds)
        for rnd in range(1, rounds + 1):
            race_id += 1
            db.execute(
                "INSERT INTO race (id, season_id, circuit_id, round_number, "
                "laps_count, weather_tag, time_of_day) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (race_id, season_id, circuit_ids[rnd - 1], rnd,
                 random.randrange(28, 72),
                 random.choice(["dry", "dry", "wet", "mixed"]),
                 random.choice(["day", "dusk", "night"])))

            starters = db.execute(
                "SELECT c.driver_id, c.team_entry_id FROM contract c "
                "WHERE c.team_entry_id IN (%s)"
                % ",".join("?" * len(season_entries)), season_entries
            ).fetchall()
            order = list(starters)
            random.shuffle(order)
            fastest = random.randrange(len(order))
            for pos, row in enumerate(order, start=1):
                dnf = random.random() < 0.09
                db.execute(
                    "INSERT INTO race_result (race_id, driver_id, "
                    "team_entry_id, finish_position, status, fastest_lap, "
                    "slp_gained) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (race_id, row["driver_id"], row["team_entry_id"],
                     None if dnf else pos,
                     "DNF" if dnf else "classified",
                     1 if (pos - 1) == fastest and not dnf else 0,
                     round(random.uniform(0.5, 9.5), 1)))

# ---------------------------------------------------------------------------
# Sponsors and loans on a few entries
# ---------------------------------------------------------------------------
SPONSORS = ["Northwind Energy", "Kappa Logistics", "Bellweather Bank",
            "Solvent Chemicals", "Aureus Watches", "Redstone Tyres",
            "Cobalt Airlines", "Merid Telecom"]
for i, te in enumerate(random.sample(range(1, entry_id + 1), 12), start=1):
    db.execute(
        "INSERT INTO sponsor (team_entry_id, name, tier, amount_per_season, "
        "duration_years, condition, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (te, SPONSORS[i % len(SPONSORS)],
         random.choice(["Title", "Main", "Main", "Minor"]),
         random.randrange(5, 40) * 100_000,
         random.choice([1, 2, 3]),
         random.choice([None, "Podium bonus doubles the fee.",
                        "Lapses if the team finishes outside the top 6."]),
         "active" if i % 5 else "terminated"))

for te in random.sample(range(1, entry_id + 1), 5):
    principal = random.randrange(3, 25) * 1_000_000
    db.execute(
        "INSERT INTO loan (team_entry_id, principal_amount, interest_rate, "
        "is_paid) VALUES (?, ?, ?, ?)",
        (te, principal, random.choice([0.10, 0.20]), random.choice([0, 1])))

# ---------------------------------------------------------------------------
# Staff: CEOs and engineers, with appointments (some open, some closed)
# ---------------------------------------------------------------------------
STAFF = [
    # name, role, nat, experience, founded franchise
    ("Margit Vasseur",    "ceo",      "fr", None, 1),
    ("Hal Brackwater",    "ceo",      "gb", None, 2),
    ("Ingrid Nordvik",    "ceo",      "no", None, 3),
    ("Peter Trellis",     "ceo",      "gb", None, 4),
    ("Sunil Rao",         "engineer", "in", 9,    None),
    ("Bettina Kraus",     "engineer", "de", 8,    None),
    ("Joaquín Serrano",   "engineer", "es", 7,    None),
    ("Mei-Ling Chow",     "engineer", "cn", 10,   None),
    ("Fabrice Toussaint", "Head of Aerodynamics", "be", 6, None),
    ("Greta Solheim",     "engineer", "no", 5,    None),
]
for i, (name, role, nat, exp, founded) in enumerate(STAFF, start=1):
    db.execute(
        "INSERT INTO staff (id, full_name, role, nationality, "
        "experience_rating, achievements, founded_franchise_id, status) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (i, name, role, nat, exp,
         "Invented record line one\nInvented record line two"
         if i % 3 == 0 else None,
         founded, "retired" if i == 4 else "active"))

# (staff_id, franchise_id, role override, start year, start Q, end year, end Q)
APPOINTMENTS = [
    (1, 1, None,               1, 1, None, None),   # open, founder still there
    (2, 2, None,               1, 1, None, None),   # open
    (3, 3, None,               1, 1, 2,    4),      # left after year 2
    (3, 7, "Team Principal",   3, 1, None, None),   # moved to another team
    (4, 4, None,               1, 1, 1,    4),      # defunct franchise
    (4, 5, None,               2, 1, None, None),   # carried into the successor
    (5, 1, None,               1, 1, None, None),
    (6, 2, None,               1, 1, 2,    2),
    (6, 6, "Technical Director", 2, 3, None, None),
    (7, 3, None,               1, 1, None, None),
    (8, 6, None,               1, 1, None, None),
    (9, 7, None,               2, 1, None, None),
    (10, 8, None,              1, 1, None, None),
]
for sid, fid, role, sc, sq, ec, eq in APPOINTMENTS:
    db.execute(
        "INSERT INTO appointment (staff_id, franchise_id, role, "
        "start_year_id, start_quarter, end_year_id, end_quarter) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)", (sid, fid, role, sc, sq, ec, eq))

# ---------------------------------------------------------------------------
# Roll up cached stats from the results we just invented
# ---------------------------------------------------------------------------
db.execute("""
    UPDATE driver SET
      stat_races = (SELECT COUNT(*) FROM race_result WHERE driver_id = driver.id),
      stat_wins = (SELECT COUNT(*) FROM race_result WHERE driver_id = driver.id
                   AND finish_position = 1 AND status = 'classified'),
      stat_podiums = (SELECT COUNT(*) FROM race_result WHERE driver_id = driver.id
                      AND finish_position <= 3 AND status = 'classified'),
      stat_dnf = (SELECT COUNT(*) FROM race_result WHERE driver_id = driver.id
                  AND status = 'DNF'),
      total_slp = (SELECT COALESCE(SUM(slp_gained), 0) FROM race_result
                   WHERE driver_id = driver.id)
""")

db.execute("""
    UPDATE franchise SET
      stat_total_wins = (SELECT COUNT(*) FROM race_result rr
                         JOIN team_entry te ON rr.team_entry_id = te.id
                         WHERE te.franchise_id = franchise.id
                           AND rr.finish_position = 1 AND rr.status = 'classified'),
      stat_total_podiums = (SELECT COUNT(*) FROM race_result rr
                            JOIN team_entry te ON rr.team_entry_id = te.id
                            WHERE te.franchise_id = franchise.id
                              AND rr.finish_position <= 3 AND rr.status = 'classified')
""")

db.execute("""
    UPDATE manufacturer SET
      stat_total_wins = (SELECT COUNT(*) FROM race_result rr
                         JOIN team_entry te ON rr.team_entry_id = te.id
                         WHERE te.manufacturer_id = manufacturer.id
                           AND rr.finish_position = 1 AND rr.status = 'classified'),
      stat_total_podiums = (SELECT COUNT(*) FROM race_result rr
                            JOIN team_entry te ON rr.team_entry_id = te.id
                            WHERE te.manufacturer_id = manufacturer.id
                              AND rr.finish_position <= 3 AND rr.status = 'classified')
""")

# Championship counts: award the top team of each completed season.
db.commit()
db.close()

# Use the app's own standings so the tally matches what the UI shows.
import app as ifma_app
with ifma_app.app.test_request_context():
    fdb = ifma_app.get_flask_db()
    for sid, cid, year_id, number in seasons_meta:
        season = fdb.execute("SELECT is_completed FROM season WHERE id = ?",
                             (sid,)).fetchone()
        if not season["is_completed"]:
            continue
        _d, teams, _u, _t = ifma_app.compute_standings(sid, 1.0)
        if not teams:
            continue
        row = fdb.execute("SELECT franchise_id FROM team_entry WHERE id = ?",
                          (teams[0]["id"],)).fetchone()
        fdb.execute("UPDATE franchise SET stat_championships = "
                    "stat_championships + 1 WHERE id = ?", (row["franchise_id"],))
        fdb.execute(
            "INSERT INTO news_log (year_id, championship_id, season_id, "
            "description, category_tag) VALUES (?, ?, ?, ?, ?)",
            (year_id, cid, sid,
             "%s takes the constructors' crown in season #%d."
             % (teams[0]["name"], number), "record"))
    fdb.commit()

    # A few flavour stories so the newsroom is not empty.
    for cyc, cid, text, tag in [
        (1, 1, "Cost cap tightened by 4% ahead of the new era.", "rule"),
        (2, 2, "Trellis Autosport folds; assets acquired by Trellis Reborn.", "record"),
        (2, 1, "Mount Sabre returns to the calendar after a decade away.", "record"),
        (3, 3, "Spec chassis extended for a further two years.", "rule"),
    ]:
        fdb.execute(
            "INSERT INTO news_log (year_id, championship_id, description, "
            "category_tag) VALUES (?, ?, ?, ?)", (cyc, cid, text, tag))
    fdb.commit()

# ---------------------------------------------------------------------------
# Flag everything this script wrote. The guard guarantees nothing else is
# in these tables, so a blanket update touches only our own rows.
# ---------------------------------------------------------------------------
db = sqlite3.connect(database.DATABASE_PATH)
for t in database.SEEDABLE_TABLES:
    db.execute(f"UPDATE {t} SET is_seed = 1")
db.commit()

unflagged = sum(db.execute(f"SELECT COUNT(*) FROM {t} WHERE is_seed = 0")
                .fetchone()[0] for t in database.SEEDABLE_TABLES)
assert unflagged == 0, "%d rows escaped the seed flag" % unflagged

# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------
print("\nTest world written to", database.DATABASE_PATH)
print()
for t in ["year", "championship", "era", "season", "franchise", "manufacturer",
          "circuit", "driver", "team_entry", "contract", "race", "race_result",
          "sponsor", "loan", "staff", "appointment", "news_log"]:
    print("  %-14s %4d" % (t, db.execute("SELECT COUNT(*) FROM " + t).fetchone()[0]))
print()
print("Every row above is flagged is_seed = 1 and can be removed from")
print("Settings > Test Data.")
db.close()
