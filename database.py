"""
IFMA – Motorsport Management Database
Schema initialization and helper utilities for SQLite.
"""

import sqlite3
import os

import sys

if getattr(sys, 'frozen', False):
    DATABASE_PATH = os.path.join(os.path.dirname(sys.executable), "ifma.db")
else:
    DATABASE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ifma.db")


def get_db():
    """Return a new database connection with FK enforcement enabled."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Every column that pointed at the old `cycle` table, and what it is
# called now. Order does not matter; each rename is checked first.
_YEAR_COLUMN_RENAMES = [
    ("season",      "cycle_id",            "year_id"),
    ("season",      "end_cycle_id",        "end_year_id"),
    ("era",         "start_cycle_id",      "start_year_id"),
    ("era",         "end_cycle_id",        "end_year_id"),
    ("news_log",    "cycle_id",            "year_id"),
    ("appointment", "start_cycle_id",      "start_year_id"),
    ("appointment", "end_cycle_id",        "end_year_id"),
    ("loan",        "taken_cycle_id",      "taken_year_id"),
    ("circuit",     "lap_record_cycle_id", "lap_record_year_id"),
]


def _rename_cycles_to_years(cur):
    """Rename the v1.5 `cycle` calendar to `year`, in place.

    This has to run before the CREATE TABLE block rather than inside
    _migrate(), which runs after it: `CREATE TABLE IF NOT EXISTS year`
    would make an empty table first, and the rename would then fail
    against it while the real data sat in `cycle`.

    Foreign keys are ON for this connection, which is what makes SQLite
    rewrite the REFERENCES clauses that point at the old name. Every
    branch is guarded, so the second start is a no-op.
    """
    def tables():
        return {r[0] for r in cur.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'")}

    def cols(table):
        return {r[1] for r in cur.execute(f"PRAGMA table_info({table})")}

    have = tables()
    if "cycle" in have and "year" in have:
        # Two calendars. This happens when a build whose CREATE TABLE
        # block disagrees with this migration touches the file: an old
        # binary recreates an empty `cycle`, a new one an empty `year`.
        # Either way the empty table is the stray and the populated one
        # is the calendar. Only a genuine tie needs a human.
        n_cycle = cur.execute("SELECT COUNT(*) FROM cycle").fetchone()[0]
        n_year = cur.execute("SELECT COUNT(*) FROM year").fetchone()[0]
        if n_cycle and n_year:
            raise RuntimeError(
                "This database has a populated `cycle` table AND a "
                "populated `year` table, so there is no safe way to tell "
                "which one holds the calendar. Restore a backup rather "
                "than guessing.")
        cur.execute("DROP TABLE " + ("cycle" if not n_cycle else "year"))
        have = tables()

    if "cycle" in have:
        cur.execute("ALTER TABLE cycle RENAME TO year")

    if "year" not in tables():
        return                       # new database; the CREATE below makes it

    for table, old, new in _YEAR_COLUMN_RENAMES:
        if table in tables():
            c = cols(table)
            if old in c and new not in c:
                cur.execute(
                    f"ALTER TABLE {table} RENAME COLUMN {old} TO {new}")

    # RENAME COLUMN rewrites the column inside an index but keeps the
    # index's own name, so idx_season_cycle would survive pointing at
    # season(year_id) and the CREATE INDEX below would build a second
    # index over the same column. Drop the old names and let it rebuild.
    for idx in ("idx_season_cycle", "idx_news_log_cycle"):
        cur.execute(f"DROP INDEX IF EXISTS {idx}")

    if "year_number" not in cols("year"):
        cur.execute("ALTER TABLE year ADD COLUMN year_number INTEGER")

    # Give a number to any year that has none, continuing past whatever
    # is already numbered. Rows that HAVE one are left exactly as they
    # are.
    #
    # This used to renumber every row from 1 in id order on every single
    # launch, which quietly made year_number a synonym for "position in
    # the id sequence" - so a year inserted to sit at the FRONT of the
    # calendar was renumbered to the back the next time the app started,
    # and the season in it jumped to the far end of the timeline. The
    # number is the calendar's own order and must be free to disagree
    # with the order the rows happened to be created in.
    used = {r[0] for r in cur.execute(
        "SELECT year_number FROM year WHERE year_number IS NOT NULL")}
    nxt = (max(used) + 1) if used else 1
    for row in cur.execute(
            "SELECT id FROM year WHERE year_number IS NULL ORDER BY id").fetchall():
        cur.execute("UPDATE year SET year_number = ?, name = ? WHERE id = ?",
                    (nxt, "Year %d" % (nxt - 1), row[0]))
        nxt += 1

    # The name is derived, so it is kept in step - but only the name.
    cur.execute(
        "UPDATE year SET name = 'Year ' || (year_number - 1) "
        "WHERE year_number IS NOT NULL AND name IS NOT 'Year ' || (year_number - 1)")


def init_db():
    """Create all tables if they don't exist."""
    conn = get_db()
    cur = conn.cursor()

    # Before any CREATE TABLE: a database written by v1.5 or earlier
    # still calls the calendar "cycle".
    _rename_cycles_to_years(cur)

    # ── YEAR ────────────────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS year (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            name            TEXT NOT NULL,
            year_number     INTEGER
        )
    """)

    # ── CHAMPIONSHIP ─────────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS championship (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            name            TEXT NOT NULL,
            tier            INTEGER NOT NULL DEFAULT 1,
            slp_rules_preset TEXT
        )
    """)

    # ── ERA ───────────────────────────────────────────────────────────────
    # start/end year mark which years of its championship the era covers
    # (end NULL = ongoing).
    cur.execute("""
        CREATE TABLE IF NOT EXISTS era (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            championship_id INTEGER NOT NULL,
            name            TEXT NOT NULL,
            base_rules      TEXT,
            start_year_id  INTEGER,
            end_year_id    INTEGER,
            FOREIGN KEY (championship_id) REFERENCES championship(id),
            FOREIGN KEY (start_year_id)  REFERENCES year(id),
            FOREIGN KEY (end_year_id)    REFERENCES year(id)
        )
    """)

    # ── SEASON ────────────────────────────────────────────────────────────
    # start/end quarters position the season on the year timeline; a season
    # may end in a later year via end_year_id (NULL = same as year_id).
    cur.execute("""
        CREATE TABLE IF NOT EXISTS season (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            era_id          INTEGER NOT NULL,
            year_id        INTEGER NOT NULL,
            season_number   INTEGER NOT NULL,
            extra_rules     TEXT,
            spec_kg         INTEGER,
            spec_hp         INTEGER,
            spec_engine     TEXT,
            is_completed    INTEGER NOT NULL DEFAULT 0,
            start_quarter   INTEGER NOT NULL DEFAULT 1,
            end_quarter     INTEGER NOT NULL DEFAULT 4,
            end_year_id    INTEGER,
            FOREIGN KEY (era_id)   REFERENCES era(id),
            FOREIGN KEY (year_id) REFERENCES year(id),
            FOREIGN KEY (end_year_id) REFERENCES year(id)
        )
    """)

    # ── DRIVER ────────────────────────────────────────────────────────────
    # Declared before circuit because circuit references driver for lap record.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS driver (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name        TEXT NOT NULL,
            nationality      TEXT,
            base_value       REAL NOT NULL DEFAULT 1500000,
            total_slp        INTEGER NOT NULL DEFAULT 0,
            slp_tier         TEXT,
            stat_races       INTEGER NOT NULL DEFAULT 0,
            stat_wins        INTEGER NOT NULL DEFAULT 0,
            stat_podiums     INTEGER NOT NULL DEFAULT 0,
            stat_dnf         INTEGER NOT NULL DEFAULT 0,
            preferred_number INTEGER,
            status           TEXT NOT NULL DEFAULT 'active'
        )
    """)

    # ── CIRCUIT ───────────────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS circuit (
            id                   INTEGER PRIMARY KEY AUTOINCREMENT,
            name                 TEXT NOT NULL,
            length_km            REAL,
            circuit_type         TEXT,
            pitlane_type         TEXT,
            complexity_score     INTEGER,
            difficulty_score     INTEGER,
            lap_record_time      TEXT,
            lap_record_driver_id INTEGER,
            rating               REAL,
            layout_image         TEXT,
            FOREIGN KEY (lap_record_driver_id) REFERENCES driver(id)
        )
    """)

    # ── RACE ──────────────────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS race (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            season_id       INTEGER NOT NULL,
            circuit_id      INTEGER NOT NULL,
            round_number    INTEGER NOT NULL,
            laps_count      INTEGER,
            weather_tag     TEXT,
            time_of_day     TEXT,
            UNIQUE (season_id, round_number),
            FOREIGN KEY (season_id)  REFERENCES season(id),
            FOREIGN KEY (circuit_id) REFERENCES circuit(id)
        )
    """)

    # ── FRANCHISE ─────────────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS franchise (
            id                   INTEGER PRIMARY KEY AUTOINCREMENT,
            parent_franchise_id  INTEGER,
            original_name        TEXT NOT NULL,
            status               TEXT NOT NULL DEFAULT 'active',
            stat_total_wins      INTEGER NOT NULL DEFAULT 0,
            stat_total_podiums   INTEGER NOT NULL DEFAULT 0,
            stat_championships   INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (parent_franchise_id) REFERENCES franchise(id)
        )
    """)

    # ── MANUFACTURER ──────────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS manufacturer (
            id                   INTEGER PRIMARY KEY AUTOINCREMENT,
            name                 TEXT NOT NULL,
            base_fee             REAL NOT NULL DEFAULT 0,
            status               TEXT NOT NULL DEFAULT 'active',
            stat_total_wins      INTEGER NOT NULL DEFAULT 0,
            stat_total_podiums   INTEGER NOT NULL DEFAULT 0,
            stat_total_points    INTEGER NOT NULL DEFAULT 0
        )
    """)

    # ── TEAM_ENTRY ────────────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS team_entry (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            franchise_id    INTEGER NOT NULL,
            season_id       INTEGER NOT NULL,
            manufacturer_id INTEGER NOT NULL,
            team_name       TEXT NOT NULL,
            current_budget  REAL NOT NULL DEFAULT 0,
            strikes         INTEGER NOT NULL DEFAULT 0,
            color_primary   TEXT,
            color_secondary TEXT,
            color_accent    TEXT,
            logo_image      TEXT,
            UNIQUE (franchise_id, season_id),
            FOREIGN KEY (franchise_id)    REFERENCES franchise(id),
            FOREIGN KEY (season_id)       REFERENCES season(id),
            FOREIGN KEY (manufacturer_id) REFERENCES manufacturer(id)
        )
    """)

    # ── LOAN ──────────────────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS loan (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            team_entry_id   INTEGER NOT NULL,
            principal_amount REAL NOT NULL,
            interest_rate   REAL NOT NULL,
            is_paid         INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (team_entry_id) REFERENCES team_entry(id)
        )
    """)

    # ── CONTRACT ──────────────────────────────────────────────────────────
    # priority_order is NULL for reserve-role contracts (no seat occupied);
    # race_number is the number actually used under this contract.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS contract (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            driver_id       INTEGER NOT NULL,
            team_entry_id   INTEGER NOT NULL,
            role            TEXT,
            priority_order  INTEGER CHECK (priority_order IN (1, 2) OR priority_order IS NULL),
            salary          REAL NOT NULL DEFAULT 0,
            duration_years  INTEGER NOT NULL DEFAULT 1,
            race_number     INTEGER,
            FOREIGN KEY (driver_id)     REFERENCES driver(id),
            FOREIGN KEY (team_entry_id) REFERENCES team_entry(id)
        )
    """)
    # No UNIQUE (team_entry_id, priority_order) since 3.0 stage 7: a seat
    # can be held by one driver until round 6 and another from round 7
    # (contract.first_round, last_round). The app refuses two contracts in
    # one seat whose rounds overlap (app._seat_clash); _migrate rebuilds an
    # older table without the constraint.

    # ── RACE_RESULT ───────────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS race_result (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            race_id         INTEGER NOT NULL,
            driver_id       INTEGER NOT NULL,
            team_entry_id   INTEGER NOT NULL,
            finish_position INTEGER,
            status          TEXT NOT NULL DEFAULT 'classified',
            fastest_lap     INTEGER NOT NULL DEFAULT 0,
            penalty         TEXT,
            slp_gained      REAL NOT NULL DEFAULT 0,
            FOREIGN KEY (race_id)       REFERENCES race(id),
            FOREIGN KEY (driver_id)     REFERENCES driver(id),
            FOREIGN KEY (team_entry_id) REFERENCES team_entry(id)
        )
    """)

    # ── NEWS_LOG ──────────────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS news_log (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            year_id        INTEGER NOT NULL,
            championship_id INTEGER,
            description     TEXT NOT NULL,
            category_tag    TEXT,
            season_id       INTEGER,
            FOREIGN KEY (year_id)        REFERENCES year(id),
            FOREIGN KEY (championship_id) REFERENCES championship(id),
            FOREIGN KEY (season_id)       REFERENCES season(id)
        )
    """)

    # ── NEWS_CATEGORY ─────────────────────────────────────────────────────
    # Premade + user-created news categories.  weight drives "hotness".
    cur.execute("""
        CREATE TABLE IF NOT EXISTS news_category (
            id     INTEGER PRIMARY KEY AUTOINCREMENT,
            name   TEXT NOT NULL UNIQUE,
            color  TEXT NOT NULL DEFAULT '#9ba1b6',
            weight INTEGER NOT NULL DEFAULT 3
        )
    """)

    # ── NEWS_CHANNEL ──────────────────────────────────────────────────────
    # The magazines. A category says what a story is about; a channel says
    # who published it. They are independent: one masthead carries several
    # categories, and a category can appear in more than one masthead.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS news_channel (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            name       TEXT NOT NULL UNIQUE,
            tagline    TEXT,
            remit      TEXT,
            color      TEXT NOT NULL DEFAULT '#9ba1b6',
            artwork    TEXT,
            sort_order INTEGER NOT NULL DEFAULT 0
        )
    """)

    # ── CHAMP_SHOWCAR ─────────────────────────────────────────────────────
    # A championship's showcars over time. Each row is one car — a drawn
    # blueprint key from showcars.py and/or an uploaded photo — tied to an
    # era, a season, or neither. The hub shows the most specific match for
    # the current season and falls back to the championship's own showcar.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS champ_showcar (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            championship_id INTEGER NOT NULL,
            era_id          INTEGER,
            season_id       INTEGER,
            label           TEXT,
            showcar         TEXT,
            image           TEXT,
            is_seed         INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (championship_id) REFERENCES championship(id) ON DELETE CASCADE,
            FOREIGN KEY (era_id)          REFERENCES era(id)          ON DELETE SET NULL,
            FOREIGN KEY (season_id)       REFERENCES season(id)       ON DELETE SET NULL
        )
    """)

    # ── GALLERY_IMAGE ─────────────────────────────────────────────────────
    # Pictures attached to a championship or to one season of it. The
    # timeline uses them as its wallpaper, and the hub and season pages
    # show them as a strip. One table with two nullable parents rather
    # than two near-identical tables: the CHECK makes "exactly one owner"
    # a property of the schema instead of a rule the routes remember.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS gallery_image (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            championship_id INTEGER,
            season_id       INTEGER,
            image           TEXT NOT NULL,
            caption         TEXT,
            sort_order      INTEGER NOT NULL DEFAULT 0,
            is_seed         INTEGER NOT NULL DEFAULT 0,
            CHECK ((championship_id IS NULL) <> (season_id IS NULL)),
            FOREIGN KEY (championship_id) REFERENCES championship(id) ON DELETE CASCADE,
            FOREIGN KEY (season_id)       REFERENCES season(id)       ON DELETE CASCADE
        )
    """)

    # ── APP_SETTING ───────────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS app_setting (
            key   TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    """)

    # ── SPONSOR ───────────────────────────────────────────────────────────
    # Sponsorship deals attached to a team entry.  Income is paid at season
    # end while active; a driver-sponsor may reference a specific driver.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS sponsor (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            team_entry_id     INTEGER NOT NULL,
            name              TEXT NOT NULL,
            tier              TEXT NOT NULL DEFAULT 'Main',
            amount_per_season REAL NOT NULL DEFAULT 0,
            duration_years    INTEGER NOT NULL DEFAULT 1,
            condition         TEXT,
            driver_id         INTEGER,
            status            TEXT NOT NULL DEFAULT 'active',
            FOREIGN KEY (team_entry_id) REFERENCES team_entry(id),
            FOREIGN KEY (driver_id)     REFERENCES driver(id)
        )
    """)

    # ── STAFF ─────────────────────────────────────────────────────────────
    # CEOs, engineers and any custom role.  Prestige is computed from the
    # results earned during their appointments (see staff_prestige in app.py);
    # prestige_override pins a tier by hand instead.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS staff (
            id                   INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name            TEXT NOT NULL,
            role                 TEXT NOT NULL DEFAULT 'engineer',
            nationality          TEXT,
            experience_rating    INTEGER,
            achievements         TEXT,
            founded_franchise_id INTEGER,
            prestige_override    TEXT,
            status               TEXT NOT NULL DEFAULT 'active',
            FOREIGN KEY (founded_franchise_id) REFERENCES franchise(id)
        )
    """)

    # ── APPOINTMENT ───────────────────────────────────────────────────────
    # One staff member's spell at one franchise, as a year+quarter range.
    # Attaches to the franchise, not a team_entry: staff belong to the team
    # lineage across seasons.  end_year_id NULL means still in post, and an
    # open appointment covers every future season with nothing to re-enter.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS appointment (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            staff_id       INTEGER NOT NULL,
            franchise_id   INTEGER NOT NULL,
            role           TEXT,
            start_year_id INTEGER,
            start_quarter  INTEGER NOT NULL DEFAULT 1,
            end_year_id   INTEGER,
            end_quarter    INTEGER,
            FOREIGN KEY (staff_id)       REFERENCES staff(id),
            FOREIGN KEY (franchise_id)   REFERENCES franchise(id),
            FOREIGN KEY (start_year_id) REFERENCES year(id),
            FOREIGN KEY (end_year_id)   REFERENCES year(id)
        )
    """)

    # ── SEASON RULE ───────────────────────────────────────────────────────
    # The catalogue of rules that can be switched on for a season. The user
    # defines these in Settings; nothing here is built in. Archiving hides a
    # rule from new seasons without disturbing the seasons that used it.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS season_rule (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            description TEXT,
            is_archived INTEGER NOT NULL DEFAULT 0
        )
    """)

    # -- RECORDED FIGURES --------------------------------------------------
    # What the user's own records say, beside what the app rebuilds from
    # results: the codex's fastest-lap points per driver per season, the
    # roster's career figures, the teams' history per team per season.
    # Filled by import_recorded.py, which replaces one source's rows whole.
    #
    #   subject            'driver' | 'team_entry'
    #   season_id          the season a figure belongs to; NULL for a
    #                      career figure
    #   through_season_id  a career figure: counted up to and including
    #                      this season, in its championship
    #   figure             fl_points, wins, podiums, points, super_wins,
    #                      fastest_laps, retirements, licence
    #   source             codex | drivers | teams
    cur.execute("""
        CREATE TABLE IF NOT EXISTS recorded_figure (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            subject           TEXT NOT NULL,
            subject_id        INTEGER NOT NULL,
            season_id         INTEGER,
            through_season_id INTEGER,
            figure            TEXT NOT NULL,
            value             REAL NOT NULL,
            source            TEXT NOT NULL,
            note              TEXT,
            FOREIGN KEY (season_id) REFERENCES season(id),
            FOREIGN KEY (through_season_id) REFERENCES season(id)
        )
    """)
    cur.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_recorded_one ON recorded_figure"
                "(subject, subject_id, COALESCE(season_id, 0), figure, source)")

    # -- SEASON CLOSE ------------------------------------------------------
    # One row each time a season is ended from the app: when, whether the
    # money rules ran, and `record` - a JSON list of every stored value
    # the ending changed, as it stood BEFORE. "Re-open season" reads the
    # newest row that has not been re-opened and puts exactly those values
    # back. A season the import marked complete has no row here, and
    # re-opening it only clears the mark, because nothing else was done.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS season_close (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            season_id   INTEGER NOT NULL,
            closed_at   TEXT NOT NULL,
            money_on    INTEGER NOT NULL DEFAULT 0,
            record      TEXT NOT NULL,
            snapshot    TEXT,
            reopened_at TEXT,
            FOREIGN KEY (season_id) REFERENCES season(id)
        )
    """)

    # -- DRIVER REPLACEMENT (3.0 stage 7, PLAN.md 4.13) ---------------------
    # One row each time a driver entered by mistake is replaced by the right
    # one on a team's season: who for whom, the rounds (NULL first and last:
    # the whole season), and `record` - a JSON list of every stored value
    # the replacement changed, as it stood BEFORE and as it was left. "Undo"
    # puts back each value still as the replacement left it.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS driver_replacement (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            season_id     INTEGER NOT NULL,
            team_entry_id INTEGER NOT NULL,
            wrong_id      INTEGER NOT NULL,
            right_id      INTEGER NOT NULL,
            first_round   INTEGER,
            last_round    INTEGER,
            made_at       TEXT NOT NULL,
            record        TEXT NOT NULL,
            snapshot      TEXT,
            undone_at     TEXT,
            FOREIGN KEY (season_id)     REFERENCES season(id),
            FOREIGN KEY (team_entry_id) REFERENCES team_entry(id)
        )
    """)

    # -- DATA NOTES --------------------------------------------------------
    # Which values were not typed by the user. Placeholder data looks
    # exactly like real data six months later, so it is recorded rather
    # than remembered: table, row, column, and why.
    #
    #   derived    read off something the user already wrote (a season's
    #              rule sheet) and copied into the field the app reads
    #   arbitrary  invented to make a feature testable - fiction, counted
    #              on /health until it is removed
    cur.execute("""
        CREATE TABLE IF NOT EXISTS data_note (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            table_name  TEXT NOT NULL,
            row_id      INTEGER NOT NULL,
            column_name TEXT NOT NULL,
            kind        TEXT NOT NULL DEFAULT 'arbitrary',
            note        TEXT,
            stamped     TEXT NOT NULL,
            UNIQUE (table_name, row_id, column_name)
        )
    """)

    # -- PENALTY KINDS -----------------------------------------------------
    # The offences, and what each one costs in penalty points. The user
    # writes this list; nothing here is built in. A result names a kind and
    # the points follow from it, so the same offence cannot be worth two
    # points in one race and three in the next.
    #
    # A result keeps its own copy of the number (race_result.penalty_pts),
    # taken when it is saved. Editing this list later must not silently
    # rewrite a season that has already been raced.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS penalty_kind (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            points      INTEGER NOT NULL DEFAULT 1,
            description TEXT,
            is_archived INTEGER NOT NULL DEFAULT 0
        )
    """)

    # ── SEASON RULE STATE ─────────────────────────────────────────────────
    # One row per season per rule that has been touched. No row means off,
    # so a new rule does not silently apply to every past season.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS season_rule_state (
            season_id      INTEGER NOT NULL,
            season_rule_id INTEGER NOT NULL,
            is_on          INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (season_id, season_rule_id),
            FOREIGN KEY (season_id)      REFERENCES season(id),
            FOREIGN KEY (season_rule_id) REFERENCES season_rule(id)
        )
    """)
    # season_rule_state above is RETIRED (2026-09-18). It held on/off per
    # season with no era behind it, was never used, and is left empty
    # rather than dropped. The two tables below replace it.

    # -- RULE VALUES ------------------------------------------------------
    # An era is a preset of rules; a season plays by its era's preset
    # except where it says otherwise. So a value lives in one of two
    # places, and a season's effective value is its own if it has one,
    # else its era's:
    #
    #   era_rule_value     the preset. No row (or NULL) = not set.
    #   season_rule_value  a departure from the preset. No row = inherit.
    #
    # A value is the option's label as written in the catalogue ("Yes",
    # "Braking only") or, for a number rule, the number as text. Each row
    # has its own id so the data_note ledger can point at it.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS era_rule_value (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            era_id   INTEGER NOT NULL,
            rule_id  INTEGER NOT NULL,
            value    TEXT,
            UNIQUE (era_id, rule_id),
            FOREIGN KEY (era_id)  REFERENCES era(id),
            FOREIGN KEY (rule_id) REFERENCES season_rule(id)
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS season_rule_value (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            season_id  INTEGER NOT NULL,
            rule_id    INTEGER NOT NULL,
            value      TEXT,
            UNIQUE (season_id, rule_id),
            FOREIGN KEY (season_id) REFERENCES season(id),
            FOREIGN KEY (rule_id)   REFERENCES season_rule(id)
        )
    """)

    # ── INDEXES ───────────────────────────────────────────────────────────
    index_statements = [
        "CREATE INDEX IF NOT EXISTS idx_era_championship ON era(championship_id)",
        "CREATE INDEX IF NOT EXISTS idx_season_era ON season(era_id)",
        "CREATE INDEX IF NOT EXISTS idx_season_year ON season(year_id)",
        "CREATE INDEX IF NOT EXISTS idx_race_season ON race(season_id)",
        "CREATE INDEX IF NOT EXISTS idx_race_circuit ON race(circuit_id)",
        "CREATE INDEX IF NOT EXISTS idx_team_entry_season ON team_entry(season_id)",
        "CREATE INDEX IF NOT EXISTS idx_team_entry_franchise ON team_entry(franchise_id)",
        "CREATE INDEX IF NOT EXISTS idx_team_entry_manufacturer ON team_entry(manufacturer_id)",
        "CREATE INDEX IF NOT EXISTS idx_contract_driver ON contract(driver_id)",
        "CREATE INDEX IF NOT EXISTS idx_contract_team_entry ON contract(team_entry_id)",
        "CREATE INDEX IF NOT EXISTS idx_race_result_race ON race_result(race_id)",
        "CREATE INDEX IF NOT EXISTS idx_race_result_driver ON race_result(driver_id)",
        "CREATE INDEX IF NOT EXISTS idx_race_result_team ON race_result(team_entry_id)",
        "CREATE INDEX IF NOT EXISTS idx_loan_team_entry ON loan(team_entry_id)",
        "CREATE INDEX IF NOT EXISTS idx_news_log_year ON news_log(year_id)",
        "CREATE INDEX IF NOT EXISTS idx_gallery_champ ON gallery_image(championship_id)",
        "CREATE INDEX IF NOT EXISTS idx_gallery_season ON gallery_image(season_id)",
        "CREATE INDEX IF NOT EXISTS idx_news_log_championship ON news_log(championship_id)",
        "CREATE INDEX IF NOT EXISTS idx_sponsor_team_entry ON sponsor(team_entry_id)",
        "CREATE INDEX IF NOT EXISTS idx_appointment_staff ON appointment(staff_id)",
        "CREATE INDEX IF NOT EXISTS idx_appointment_franchise ON appointment(franchise_id)",
        "CREATE INDEX IF NOT EXISTS idx_staff_founded ON staff(founded_franchise_id)",
        "CREATE INDEX IF NOT EXISTS idx_rule_state_season ON season_rule_state(season_id)",
        "CREATE INDEX IF NOT EXISTS idx_rule_state_rule ON season_rule_state(season_rule_id)",
        "CREATE INDEX IF NOT EXISTS idx_era_rule_era ON era_rule_value(era_id)",
        "CREATE INDEX IF NOT EXISTS idx_era_rule_rule ON era_rule_value(rule_id)",
        "CREATE INDEX IF NOT EXISTS idx_season_rule_season ON season_rule_value(season_id)",
        "CREATE INDEX IF NOT EXISTS idx_season_rule_rule ON season_rule_value(rule_id)",
    ]
    for stmt in index_statements:
        cur.execute(stmt)

    _migrate(conn, cur)

    # Indexes on MIGRATED columns have to come after _migrate, not with
    # the block above: the column does not exist yet when init_db builds
    # its indexes, and CREATE INDEX on a missing column is a hard error
    # that stops the app from opening at all.
    for stmt in [
        "CREATE INDEX IF NOT EXISTS idx_result_penalty ON race_result(penalty_kind_id)",
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_rule_key ON season_rule(rule_key) "
        "WHERE rule_key IS NOT NULL",
    ]:
        cur.execute(stmt)

    _seed_defaults(cur)
    _seed_rules(cur)
    _carry_scoring_into_rules(cur)
    _carry_cancelled_rounds(cur)
    _link_confirmed_identities(cur)

    conn.commit()
    conn.close()
    print("SUCCESS: IFMA database initialized successfully.")


# The rule catalogue a new database starts with, in settings order:
# (rule_key, name, kind, options, description, is_system).
#
# kind      switch  two options, shown as a toggle; the FIRST is "on"
#           choice  several options, shown as buttons
#           scale   several options in order, shown as a slider
#           number  a number; blank means unspecified
#
# The is_system rules are read by the app - they change how a
# season is scored - so Settings can rename them and rewrite their
# descriptions but cannot delete them. penalty_threshold is shown inside
# the Penalty points row rather than as a rule of its own.
RULE_DEFAULTS = [
    ("difficulty", "Drivatar difficulty", "scale",
     "Rookie|Average|Above Average|Highly Skilled|Advanced|Professional|Unbeatable",
     "How strong the AI drivers - the Drivatars - are.", 0),
    ("fl_points", "Fastest lap points", "switch", "Yes|No",
     "Whether the season awards +1 point for the fastest lap.", 1),
    # Read by position, like a switch: the first option is the default and
    # the user's own definition. No commas in the options: Settings splits
    # on them. Pole means starting position 1, which a
    # result records only where its era tracks qualifying or poles.
    ("super_win", "Super win", "choice",
     "Win and fastest lap|Pole and win|Pole and win and fastest lap",
     "What makes a win a super win, which also pays more licence points. "
     "Pole means starting first; a season whose era records no starting "
     "positions has no pole, so under the two pole settings its wins are "
     "never super.", 1),
    ("penalty_points", "Penalty points", "switch", "Yes|No",
     "Whether the season punishes drivers with accumulating penalty points "
     "that may lead to a one-season ban. The number beside it is the ban "
     "threshold.", 1),
    ("penalty_threshold", "Ban threshold", "number", None,
     "Penalty points that earn a ban from the next season of the "
     "championship. Blank means no ban.", 1),
    ("rewind", "Rewind", "switch", "Yes|No",
     "Whether the in-game rewind may be used.", 0),
    ("traction_control", "Traction control", "switch", "Yes|No",
     "Whether the traction control assist is allowed.", 0),
    ("stability_control", "Stability control", "switch", "Yes|No",
     "Whether the stability control assist is allowed.", 0),
    ("abs", "ABS", "switch", "Yes|No",
     "Whether anti-lock brakes are allowed.", 0),
    ("launch_control", "Launch control", "switch", "Yes|No",
     "Whether launch control is allowed at the start.", 0),
    ("hud_map", "HUD map", "switch", "Yes|No",
     "Whether the map on the drivers' HUD is allowed.", 0),
    ("hud_speedometer", "HUD speedometer", "switch", "Yes|No",
     "Whether the speedometer on the drivers' HUD is allowed.", 0),
    ("driving_line", "Driving line", "choice", "Full|Braking only|No",
     "Whether the driving line aid is displayed - all of it, only the "
     "braking zones, or not at all.", 0),
    ("damage", "Damage", "choice", "Simulated|Cosmetic|Damage points|Off",
     "Simulated: in-game damage to individual body parts and tyres. "
     "Cosmetic: shown, but no handicap. Damage points: damage calculated "
     "from impact force in newtons - 1000 points at the start, a 20% "
     "slowdown below 500 and an 80% slowdown below 50. Off: no damage, "
     "visual or mechanical.", 0),
    ("damage_dnf", "Damage DNF", "switch", "Yes|No",
     "Whether a driver with 100% engine damage (simulated) or under 50 "
     "damage points is out of the race.", 0),
    ("races_per_day", "Races per day", "number", None,
     "How many races are run per day. Blank means unspecified.", 0),
    ("max_teams", "Maximum allowed teams", "number", None,
     "The most teams the season admits. Blank means unspecified.", 0),
    ("weather", "Weather conditions", "choice", "Fixed|Rolled|Freeroam",
     "How the weather at each round is chosen.", 0),
    ("qualification", "Qualification", "choice", "None|Rolled|Semi|Full",
     "None: every driver races. Rolled: a chance selection of 12 drivers. "
     "Semi: one clean hotlap on the circuit sets the order. Full: full "
     "qualifying on the track - the best lap sets the starting order.", 0),
    # 3.0 stage 7 (PLAN.md 4.13): read by the results screen, which refuses
    # a round where a team has more drivers than this. Last in the list so
    # no other rule's place moves in a new database; SORT_AT puts it beside
    # "Maximum allowed teams" in every database.
    ("cars_per_team", "Cars per team", "number", None,
     "How many drivers of one team race in one round. Blank means 2. The "
     "results screen refuses a round where a team has more.", 1),
]


# Where a system rule sits in Settings when it was added to a database
# that already had a catalogue: the super-win rule follows the
# fastest-lap point, which is sort_order 10 in every database; cars per
# team follows "Maximum allowed teams", which is 150.
SORT_AT = {"super_win": 15, "cars_per_team": 155}


def _seed_rules(cur):
    """Give a database its rule catalogue.

    The system rules are made sure of every time, because the app reads
    them. The rest are seeded ONCE, the first time a database meets this
    code, and never again - otherwise a rule the user deleted in Settings
    would come back on the next launch.
    """
    for order, (key, name, kind, options, desc, system) in enumerate(RULE_DEFAULTS):
        if not system:
            continue
        if cur.execute("SELECT 1 FROM season_rule WHERE rule_key = ?", (key,)).fetchone():
            continue
        # A system rule added after a database was made lands beside the
        # rule it belongs with, not wherever its index now falls.
        cur.execute(
            "INSERT INTO season_rule (rule_key, name, description, kind, options, "
            "sort_order, is_system) VALUES (?, ?, ?, ?, ?, ?, 1)",
            (key, name, desc, kind, options, SORT_AT.get(key, order * 10)))

    if cur.execute("SELECT 1 FROM app_setting WHERE key = 'rules_seeded'").fetchone():
        return
    for order, (key, name, kind, options, desc, system) in enumerate(RULE_DEFAULTS):
        if system or cur.execute(
                "SELECT 1 FROM season_rule WHERE rule_key = ?", (key,)).fetchone():
            continue
        cur.execute(
            "INSERT INTO season_rule (rule_key, name, description, kind, options, "
            "sort_order, is_system) VALUES (?, ?, ?, ?, ?, ?, 0)",
            (key, name, desc, kind, options, order * 10))
    cur.execute("INSERT OR REPLACE INTO app_setting (key, value) VALUES ('rules_seeded', '1')")


def _carry_scoring_into_rules(cur):
    """Move each season's old scoring columns into the rule tables, once.

    Until 2026-09-18 a season's fastest-lap point, penalty points and ban
    threshold were three columns on the season. They are rules now, read
    through the same era-then-season lookup as every other rule, so the
    columns' values are carried across as the season's own values - which
    keeps every season scoring exactly as it did. The old columns are
    left in place and no longer read.
    """
    if cur.execute("SELECT 1 FROM app_setting WHERE key = 'scoring_carried'").fetchone():
        return
    ids = {k: r[0] for k, r in (
        (k, cur.execute("SELECT id FROM season_rule WHERE rule_key = ?", (k,)).fetchone())
        for k in ("fl_points", "penalty_points", "penalty_threshold")) if r}
    for sid, fl, pen, thr in cur.execute(
            "SELECT id, fl_points, penalty_points, penalty_threshold FROM season").fetchall():
        values = {"fl_points": "Yes" if fl else "No",
                  "penalty_points": "Yes" if pen else "No",
                  "penalty_threshold": str(thr) if thr and thr > 0 else None}
        for key, value in values.items():
            if value is None or key not in ids:
                continue
            cur.execute(
                "INSERT OR IGNORE INTO season_rule_value (season_id, rule_id, value) "
                "VALUES (?, ?, ?)", (sid, ids[key], value))
    cur.execute("INSERT OR REPLACE INTO app_setting (key, value) VALUES ('scoring_carried', '1')")


# Every table the test fill writes to. Ordered so that deleting straight
# down the list never breaks a foreign key: children before their parents.
SEEDABLE_TABLES = [
    "gallery_image", "race_result", "contract", "sponsor", "loan", "appointment", "news_log",
    "race", "team_entry", "staff", "season", "era", "championship",
    "circuit", "driver", "manufacturer", "franchise", "year",
]


def _migrate(conn, cur):
    """Upgrade a pre-v1.1 database in place (adds columns, rebuilds contract)."""
    def cols(table):
        return {row[1] for row in cur.execute(f"PRAGMA table_info({table})").fetchall()}

    additions = [
        # A season in a sentence or two, written by hand. The timeline's
        # hover card leads with it; nothing derives it.
        ("season",     "summary",          "TEXT"),
        # Scoring belongs to the season. One championship has used four
        # different points schemes over twenty seasons, and a fastest lap
        # is worth a point in some of them and nothing in others. NULL
        # means "use the app default", which is what every season says
        # until it is told otherwise.
        ("season",     "points_scheme",    "TEXT"),
        ("season",     "fl_points",        "INTEGER NOT NULL DEFAULT 0"),
        ("season",     "penalty_points",   "INTEGER NOT NULL DEFAULT 0"),
        ("season",     "start_quarter",    "INTEGER NOT NULL DEFAULT 1"),
        ("season",     "end_quarter",      "INTEGER NOT NULL DEFAULT 4"),
        ("season",     "end_year_id",     "INTEGER"),
        ("era",        "start_year_id",   "INTEGER"),
        ("era",        "end_year_id",     "INTEGER"),
        ("driver",     "preferred_number", "INTEGER"),
        ("driver",     "status",           "TEXT NOT NULL DEFAULT 'active'"),
        ("team_entry", "color_primary",    "TEXT"),
        ("team_entry", "color_secondary",  "TEXT"),
        ("team_entry", "color_accent",     "TEXT"),
        ("team_entry", "logo_image",       "TEXT"),
        ("contract",   "race_number",      "INTEGER"),
        ("news_log",   "season_id",        "INTEGER"),
        ("circuit",    "layout_image",     "TEXT"),
        # The short name a results table uses instead of the full one:
        # "Mirai RC" for Mirai Racecourse. The season grand table has one
        # column per round and no room for the long form.
        ("circuit",    "gp_tag",           "TEXT"),
        # race_result.penalty is the REASON, in free text. This is the
        # number the season table totals. Penalty points are a tally in
        # their own column - they do not come off a driver's championship
        # points, because nothing in the recorded history says they did.
        ("race_result", "penalty_pts",     "INTEGER NOT NULL DEFAULT 0"),
        # Which offence it was. The points are copied to penalty_pts when
        # the result is saved, so a later edit to the catalogue does not
        # rewrite seasons that have already been raced.
        ("race_result", "penalty_kind_id", "INTEGER"),
        # Reach this many penalty points in a season and you miss the next
        # season of that championship. NULL or 0 means no threshold.
        ("season",      "penalty_threshold", "INTEGER"),
        # A team's country belongs to the lineage, not to one season's entry.
        ("franchise",  "country",          "TEXT"),
        # The rule catalogue (season_rule) grows from on/off switches into
        # rules of four kinds - a switch between two options, a choice of
        # several shown as buttons, a scale shown as a slider, or a number -
        # each with its options written as "A|B|C". rule_key names the few
        # rules the app itself reads (fastest lap, penalties); those are
        # is_system and cannot be deleted.
        ("season_rule", "rule_key",        "TEXT"),
        ("season_rule", "kind",            "TEXT NOT NULL DEFAULT 'switch'"),
        ("season_rule", "options",         "TEXT"),
        ("season_rule", "sort_order",      "INTEGER NOT NULL DEFAULT 0"),
        ("season_rule", "is_system",       "INTEGER NOT NULL DEFAULT 0"),
        # An era is a preset: its car spec and its points scoring. A season
        # takes both from its era and may override any of them - the real
        # history needs it, GEN 3 ran 900hp and then 1000hp.
        ("era",        "points_scheme",    "TEXT"),
        ("era",        "spec_kg",          "INTEGER"),
        ("era",        "spec_hp",          "INTEGER"),
        ("era",        "spec_engine",      "TEXT"),
        ("era",        "spec_induction",   "TEXT"),
        ("era",        "spec_tyres",       "TEXT"),
        ("era",        "spec_disc",        "TEXT"),
        ("era",        "spec_gearbox",     "TEXT"),
        ("era",        "spec_drive",       "TEXT"),
        # What an era RECORDS, as against what it races by: whether
        # qualifying results and pole positions are kept for its rounds.
        # Off by default - no imported history recorded either. Nothing
        # reads them yet beyond the era form; the recording itself is on
        # the build order in FEATURES.md.
        # Penalty points that last a year instead of a season: one earned
        # in round 7 still counts through round 7 of the next season. It is
        # about how an era's seasons follow one another, so it is the era's
        # and a season cannot change it. Off is how it always worked.
        ("era",        "penalty_rolling",  "INTEGER NOT NULL DEFAULT 0"),
        # A round that was on the calendar and never run. It holds no
        # results and never will, so it is left out of every "rounds still
        # to fill" count. It used to be recorded by writing "Canceled" in
        # the weather, which no count could read: the dashboard said
        # "1 to fill" about Formula X season 6 round 25 for good.
        ("race",       "is_cancelled",     "INTEGER NOT NULL DEFAULT 0"),
        # Two drivers on one finishing place in this round is meant: they
        # finished level. Without the mark a shared place is reported as a
        # slip to correct. Formula X season 7 round 14 is the one the
        # history really has.
        ("race",       "dead_heat",        "INTEGER NOT NULL DEFAULT 0"),
        # Where the driver started. Position 1 is pole. Empty for every
        # result recorded before the era switches for qualifying and poles
        # existed; only an era that tracks one of them asks for it.
        ("race_result", "start_position",  "INTEGER"),
        ("era",        "track_qualifying", "INTEGER NOT NULL DEFAULT 0"),
        ("era",        "track_poles",      "INTEGER NOT NULL DEFAULT 0"),
        ("season",     "spec_induction",   "TEXT"),
        ("season",     "spec_tyres",       "TEXT"),
        ("season",     "spec_disc",        "TEXT"),
        ("season",     "spec_gearbox",     "TEXT"),
        ("season",     "spec_drive",       "TEXT"),
        # A manufacturer's country of origin - what the manufacturers list
        # filters by. Empty until someone sets it: nothing in the imported
        # data carried one.
        ("manufacturer", "country",        "TEXT"),
        ("loan",       "loan_type",        "TEXT NOT NULL DEFAULT 'voluntary'"),
        ("loan",       "taken_year_id",   "INTEGER"),
        ("loan",       "taken_quarter",    "INTEGER"),
        ("circuit",    "lap_record_year_id", "INTEGER"),
        ("circuit",    "lap_record_quarter",  "INTEGER"),
        # The written team history. Belongs to the lineage, not to a season.
        ("franchise",  "history",          "TEXT"),
        # A chassis and an engine are named per season, like the livery is.
        ("team_entry", "car_model",        "TEXT"),
        ("team_entry", "engine_model",     "TEXT"),
        # Final constructors' position. compute_standings can derive one, but
        # only under today's points scheme; the recorded result is the fact.
        ("team_entry", "wcc_position",     "INTEGER"),
        # Badges. The franchise logo carries across every season the way the
        # country does; team_entry.logo_image stays, and overrides it for a
        # season that ran its own mark. Where neither exists the app draws a
        # wordmark from the name, so nothing renders blank.
        ("championship", "logo_image",     "TEXT"),
        ("franchise",    "logo_image",     "TEXT"),
        # The lineage's own colours, picked from the combinations its
        # seasons wore (the user's list of 6 October; plan 4B). Unset, the
        # page draws one from the name, as livery() does for a season.
        ("franchise",    "color_primary",   "TEXT"),
        ("franchise",    "color_secondary", "TEXT"),
        ("franchise",    "color_accent",    "TEXT"),
        # What a championship shows on its dashboard card: one line of
        # flavour, the car its regulations are built around, and an accent
        # that overrides the league colour where a series wants its own.
        ("championship", "flavour_text",   "TEXT"),
        ("championship", "showcar",        "TEXT"),
        ("championship", "accent_color",   "TEXT"),
        # A photo of the actual car, when one is supplied. The drawn
        # blueprint in showcars.py is the fallback, not the preference.
        ("championship", "showcar_image",  "TEXT"),
        # Which masthead ran the story. NULL means unfiled, which the
        # newsroom treats as general interest rather than hiding it.
        ("news_log",     "channel_id",     "INTEGER"),
        # Where a championship sits inside its league column on the
        # championships page; dragging a pill between columns changes the
        # tier, dragging within one changes this.
        ("championship", "sort_order",     "INTEGER NOT NULL DEFAULT 0"),
        # The written rulebook shown at the foot of the championship hub.
        ("championship", "rules_text",     "TEXT"),
        # Which named entry of the lineage this season belongs to. A
        # constructor is not renamed season by season: it races under a
        # name for a run of seasons, and that run is the "team entry".
        # NULL means "group by team_name", which is right for every
        # ordinary rename; it is set by hand when a name changes without
        # the entry changing — a title sponsor joining the name, say, as
        # in NEOM CycloneFox Motorsport or NEOM Audi Sport.
        ("team_entry",   "entry_name",     "TEXT"),
        # A manufacturer's badge (3.0, PLAN.md section 10: "a logo for a
        # manufacturer"), uploaded on its form in Race control. Empty, the
        # Paddock draws a stand-in from the name.
        ("manufacturer", "logo_image",     "TEXT"),
        # The post a paper leads its issue with, pinned by hand on the
        # Newsdesk (3.0 stage 6, PLAN.md section 10: "a mark on the post a
        # paper leads with"). An issue is a paper's year; with no post of
        # it marked, the newest headline leads, as before.
        ("news_log",     "is_lead",        "INTEGER NOT NULL DEFAULT 0"),
        # The rounds a contract covers (3.0 stage 7, PLAN.md 4.13): a driver
        # signed from round 7, or released after round 6. NULL first means
        # from the season's first round, NULL last to its last, so every
        # contract made before stays a whole season's.
        ("contract",     "first_round",    "INTEGER"),
        ("contract",     "last_round",     "INTEGER"),
        # The driver a CEO or Technical Director is (3.0 stage 7): linked by
        # hand, pair by pair, so the driver page shows the posts they held.
        ("staff",        "driver_id",      "INTEGER"),
        # The licence class a season was raced under, kept when its
        # championship moves league and the move is told to keep finished
        # seasons as they were (3.0 stage 7). NULL: the championship's class
        # as it stands (engine.season_slp_class).
        ("season",       "slp_class",      "TEXT"),
        # A team whose two drivers are equal (Sam, 2026-12-05, on stage 7):
        # its seats are shown as #1 and #2 rather than Lead and Second.
        # NULL: Lead and Second, as every season entry had.
        ("team_entry",   "numbered_seats", "INTEGER"),
        # The number a driver carries when their own is taken on the grid
        # (Sam, 2026-12-06, on stage 7): a replacement gives it in place of
        # their own, and asks for one when there is none. NULL: none given.
        ("driver",       "fallback_number", "INTEGER"),
    ] + [
        # Marks a row as part of the invented test fill, so it can be found
        # and removed before real data arrives. Rows created through the app
        # take the default and stay 0.
        (t, "is_seed", "INTEGER NOT NULL DEFAULT 0") for t in SEEDABLE_TABLES
    ]
    # Run once, at the moment a column is created, so a value the user has
    # since edited is never overwritten on a later launch.
    backfills = {
        # 20% was the emergency rate; anything else was voluntary.
        ("loan", "loan_type"): [
            "UPDATE loan SET loan_type = 'emergency' "
            "WHERE ROUND(interest_rate, 3) = 0.2",
        ],
        # The loan belongs to a team entry, which belongs to a season.
        ("loan", "taken_year_id"): [
            "UPDATE loan SET taken_year_id = ("
            "  SELECT s.year_id FROM team_entry te"
            "  JOIN season s ON te.season_id = s.id"
            "  WHERE te.id = loan.team_entry_id)",
        ],
        ("loan", "taken_quarter"): [
            "UPDATE loan SET taken_quarter = ("
            "  SELECT s.start_quarter FROM team_entry te"
            "  JOIN season s ON te.season_id = s.id"
            "  WHERE te.id = loan.team_entry_id)",
        ],
    }

    for table, col, decl in additions:
        if col not in cols(table):
            cur.execute(f"ALTER TABLE {table} ADD COLUMN {col} {decl}")
            for stmt in backfills.get((table, col), ()):
                cur.execute(stmt)

    # contract.priority_order must be nullable so reserve contracts can exist.
    prio = next((r for r in cur.execute("PRAGMA table_info(contract)").fetchall()
                 if r[1] == "priority_order"), None)
    if prio is not None and prio[3] == 1:  # notnull flag set -> old schema
        conn.commit()
        cur.execute("PRAGMA foreign_keys = OFF")
        cur.execute("""
            CREATE TABLE contract_new (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                driver_id       INTEGER NOT NULL,
                team_entry_id   INTEGER NOT NULL,
                role            TEXT,
                priority_order  INTEGER CHECK (priority_order IN (1, 2) OR priority_order IS NULL),
                salary          REAL NOT NULL DEFAULT 0,
                duration_years  INTEGER NOT NULL DEFAULT 1,
                race_number     INTEGER,
                -- The additions loop above adds is_seed to every table in
                -- SEEDABLE_TABLES, and `contract` is one of them. Leaving
                -- it out here drops it again moments after it was added,
                -- and /settings then dies on
                -- "SELECT COUNT(*) FROM contract WHERE is_seed = 1".
                is_seed         INTEGER NOT NULL DEFAULT 0,
                UNIQUE (team_entry_id, priority_order),
                FOREIGN KEY (driver_id)     REFERENCES driver(id),
                FOREIGN KEY (team_entry_id) REFERENCES team_entry(id)
            )
        """)
        cur.execute("""
            INSERT INTO contract_new (id, driver_id, team_entry_id, role,
                                      priority_order, salary, duration_years,
                                      race_number, is_seed)
            SELECT id, driver_id, team_entry_id, role,
                   priority_order, salary, duration_years, race_number, is_seed
            FROM contract
        """)
        cur.execute("DROP TABLE contract")
        cur.execute("ALTER TABLE contract_new RENAME TO contract")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_contract_driver ON contract(driver_id)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_contract_team_entry ON contract(team_entry_id)")
        cur.execute("PRAGMA foreign_keys = ON")

    # contract loses UNIQUE (team_entry_id, priority_order) (3.0 stage 7):
    # a seat is held by one driver for some rounds and another for the
    # rest. SQLite cannot drop a constraint, so the table is rebuilt once,
    # every row and every column kept, ids included.
    sql = (cur.execute("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'contract'")
           .fetchone() or [""])[0] or ""
    if "UNIQUE" in sql.upper():
        conn.commit()
        cur.execute("PRAGMA foreign_keys = OFF")
        cur.execute("""
            CREATE TABLE contract_new (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                driver_id       INTEGER NOT NULL,
                team_entry_id   INTEGER NOT NULL,
                role            TEXT,
                priority_order  INTEGER CHECK (priority_order IN (1, 2) OR priority_order IS NULL),
                salary          REAL NOT NULL DEFAULT 0,
                duration_years  INTEGER NOT NULL DEFAULT 1,
                race_number     INTEGER,
                is_seed         INTEGER NOT NULL DEFAULT 0,
                first_round     INTEGER,
                last_round      INTEGER,
                FOREIGN KEY (driver_id)     REFERENCES driver(id),
                FOREIGN KEY (team_entry_id) REFERENCES team_entry(id)
            )
        """)
        have = cols("contract")
        keep = ", ".join(c for c in ("id", "driver_id", "team_entry_id", "role", "priority_order",
                                     "salary", "duration_years", "race_number", "is_seed",
                                     "first_round", "last_round") if c in have)
        cur.execute("INSERT INTO contract_new (%s) SELECT %s FROM contract" % (keep, keep))
        cur.execute("DROP TABLE contract")
        cur.execute("ALTER TABLE contract_new RENAME TO contract")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_contract_driver ON contract(driver_id)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_contract_team_entry ON contract(team_entry_id)")
        conn.commit()
        cur.execute("PRAGMA foreign_keys = ON")


def _carry_cancelled_rounds(cur):
    """Once: a round whose weather says it was cancelled, and that holds
    no result, becomes a cancelled round. The weather text is left as it
    was written. Done once and marked, like the rule seed, so a round the
    user later restores is not cancelled again by the next start."""
    if cur.execute("SELECT 1 FROM app_setting WHERE key = 'cancelled_carried'").fetchone():
        return
    cur.execute("""
        UPDATE race SET is_cancelled = 1
        WHERE LOWER(TRIM(COALESCE(weather_tag, ''))) IN ('canceled', 'cancelled')
          AND id NOT IN (SELECT race_id FROM race_result)
    """)
    cur.execute("INSERT OR REPLACE INTO app_setting (key, value) "
                "VALUES ('cancelled_carried', '1')")


# The six CEOs and Technical Directors who share their full name with a
# driver, each confirmed by Sam as one person (2026-12-06, on stage 7: "you
# can also link all of those names"): (staff id, driver id, the name both
# carry), as they stand in his database.
CONFIRMED_IDENTITIES = (
    (104, 141, "Damian Walker"),
    (105, 126, "Darius Kucej"),
    (126, 100, "Jodie Higgins"),
    (145, 130, "Mateo Riccu"),
    (146, 157, "Michael Andretti"),
    (161, 127, "Samuel Dan"),
)


def _link_confirmed_identities(cur):
    """Once: link each pair of CONFIRMED_IDENTITIES, where the person and
    the driver are both there under that name and the person is linked to
    nobody. A pair whose ids or names differ is left for the identities
    page. Marked, like the cancelled rounds, so a pair unlinked later by
    hand is not linked again by the next start."""
    if cur.execute("SELECT 1 FROM app_setting WHERE key = 'identities_linked'").fetchone():
        return
    for sid, did, name in CONFIRMED_IDENTITIES:
        cur.execute("""UPDATE staff SET driver_id = ?
                       WHERE id = ? AND driver_id IS NULL AND TRIM(full_name) = ?
                         AND EXISTS (SELECT 1 FROM driver WHERE id = ? AND TRIM(full_name) = ?)""",
                    (did, sid, name, did, name))
    cur.execute("INSERT OR REPLACE INTO app_setting (key, value) VALUES ('identities_linked', '1')")


def _seed_defaults(cur):
    """Seed premade news categories and default settings (idempotent)."""
    categories = [
        ("record",         "#ffd166", 5),
        ("transfer",       "#00d4ff", 4),
        ("team change",    "#ff2e63", 4),
        ("engine change",  "#e8935c", 3),
        ("rule change",    "#8b5cf6", 3),
        ("info",           "#9ba1b6", 1),
        ("tech",           "#2fe6a8", 2),
        ("season_end",     "#4dd0a6", 3),
        ("driver_ban",     "#ff4d5e", 5),
        ("emergency_loan", "#ffb454", 4),
    ]
    # Only a category that is not there is inserted. INSERT OR IGNORE on
    # all ten did nothing visible - and moved the table's id counter by ten
    # on every start, to 3,791 for eleven rows, so the database file
    # changed each time the app opened and "has my data changed" could not
    # be read off the file.
    have = {r[0] for r in cur.execute("SELECT name FROM news_category")}
    for name, color, weight in categories:
        if name in have:
            continue
        cur.execute(
            "INSERT INTO news_category (name, color, weight) VALUES (?, ?, ?)",
            (name, color, weight),
        )

    settings = {
        "points_scheme":         "25,18,15,12,10,8,6,4,2,1",
        "tier1_champion_points": "100",
        "tier1_prize":           "10000000",
        "tier2_champion_points": "80",
        "tier2_prize":           "5000000",
        "tier3_champion_points": "60",
        "tier3_prize":           "2500000",
        "tier4_champion_points": "40",
        "tier4_prize":           "1000000",
        "tier5_champion_points": "20",
        "tier5_prize":           "500000",
        "nav_position":          "side",
    }
    for key, value in settings.items():
        cur.execute(
            "INSERT OR IGNORE INTO app_setting (key, value) VALUES (?, ?)",
            (key, value),
        )


if __name__ == "__main__":
    init_db()
