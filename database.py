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


def init_db():
    """Create all tables if they don't exist."""
    conn = get_db()
    cur = conn.cursor()

    # ── CYCLE ────────────────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS cycle (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            name            TEXT NOT NULL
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
    # start/end cycle mark which cycles of its championship the era covers
    # (end NULL = ongoing).
    cur.execute("""
        CREATE TABLE IF NOT EXISTS era (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            championship_id INTEGER NOT NULL,
            name            TEXT NOT NULL,
            base_rules      TEXT,
            start_cycle_id  INTEGER,
            end_cycle_id    INTEGER,
            FOREIGN KEY (championship_id) REFERENCES championship(id),
            FOREIGN KEY (start_cycle_id)  REFERENCES cycle(id),
            FOREIGN KEY (end_cycle_id)    REFERENCES cycle(id)
        )
    """)

    # ── SEASON ────────────────────────────────────────────────────────────
    # start/end quarters position the season on the cycle timeline; a season
    # may end in a later cycle via end_cycle_id (NULL = same as cycle_id).
    cur.execute("""
        CREATE TABLE IF NOT EXISTS season (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            era_id          INTEGER NOT NULL,
            cycle_id        INTEGER NOT NULL,
            season_number   INTEGER NOT NULL,
            extra_rules     TEXT,
            spec_kg         INTEGER,
            spec_hp         INTEGER,
            spec_engine     TEXT,
            is_completed    INTEGER NOT NULL DEFAULT 0,
            start_quarter   INTEGER NOT NULL DEFAULT 1,
            end_quarter     INTEGER NOT NULL DEFAULT 4,
            end_cycle_id    INTEGER,
            FOREIGN KEY (era_id)   REFERENCES era(id),
            FOREIGN KEY (cycle_id) REFERENCES cycle(id),
            FOREIGN KEY (end_cycle_id) REFERENCES cycle(id)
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
            UNIQUE (team_entry_id, priority_order),
            FOREIGN KEY (driver_id)     REFERENCES driver(id),
            FOREIGN KEY (team_entry_id) REFERENCES team_entry(id)
        )
    """)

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
            cycle_id        INTEGER NOT NULL,
            championship_id INTEGER,
            description     TEXT NOT NULL,
            category_tag    TEXT,
            season_id       INTEGER,
            FOREIGN KEY (cycle_id)        REFERENCES cycle(id),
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
    # One staff member's spell at one franchise, as a cycle+quarter range.
    # Attaches to the franchise, not a team_entry: staff belong to the team
    # lineage across seasons.  end_cycle_id NULL means still in post, and an
    # open appointment covers every future season with nothing to re-enter.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS appointment (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            staff_id       INTEGER NOT NULL,
            franchise_id   INTEGER NOT NULL,
            role           TEXT,
            start_cycle_id INTEGER,
            start_quarter  INTEGER NOT NULL DEFAULT 1,
            end_cycle_id   INTEGER,
            end_quarter    INTEGER,
            FOREIGN KEY (staff_id)       REFERENCES staff(id),
            FOREIGN KEY (franchise_id)   REFERENCES franchise(id),
            FOREIGN KEY (start_cycle_id) REFERENCES cycle(id),
            FOREIGN KEY (end_cycle_id)   REFERENCES cycle(id)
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

    # ── INDEXES ───────────────────────────────────────────────────────────
    index_statements = [
        "CREATE INDEX IF NOT EXISTS idx_era_championship ON era(championship_id)",
        "CREATE INDEX IF NOT EXISTS idx_season_era ON season(era_id)",
        "CREATE INDEX IF NOT EXISTS idx_season_cycle ON season(cycle_id)",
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
        "CREATE INDEX IF NOT EXISTS idx_news_log_cycle ON news_log(cycle_id)",
        "CREATE INDEX IF NOT EXISTS idx_news_log_championship ON news_log(championship_id)",
        "CREATE INDEX IF NOT EXISTS idx_sponsor_team_entry ON sponsor(team_entry_id)",
        "CREATE INDEX IF NOT EXISTS idx_appointment_staff ON appointment(staff_id)",
        "CREATE INDEX IF NOT EXISTS idx_appointment_franchise ON appointment(franchise_id)",
        "CREATE INDEX IF NOT EXISTS idx_staff_founded ON staff(founded_franchise_id)",
        "CREATE INDEX IF NOT EXISTS idx_rule_state_season ON season_rule_state(season_id)",
        "CREATE INDEX IF NOT EXISTS idx_rule_state_rule ON season_rule_state(season_rule_id)",
    ]
    for stmt in index_statements:
        cur.execute(stmt)

    _migrate(conn, cur)
    _seed_defaults(cur)

    conn.commit()
    conn.close()
    print("SUCCESS: IFMA database initialized successfully.")


# Every table the test fill writes to. Ordered so that deleting straight
# down the list never breaks a foreign key: children before their parents.
SEEDABLE_TABLES = [
    "race_result", "contract", "sponsor", "loan", "appointment", "news_log",
    "race", "team_entry", "staff", "season", "era", "championship",
    "circuit", "driver", "manufacturer", "franchise", "cycle",
]


def _migrate(conn, cur):
    """Upgrade a pre-v1.1 database in place (adds columns, rebuilds contract)."""
    def cols(table):
        return {row[1] for row in cur.execute(f"PRAGMA table_info({table})").fetchall()}

    additions = [
        ("season",     "start_quarter",    "INTEGER NOT NULL DEFAULT 1"),
        ("season",     "end_quarter",      "INTEGER NOT NULL DEFAULT 4"),
        ("season",     "end_cycle_id",     "INTEGER"),
        ("era",        "start_cycle_id",   "INTEGER"),
        ("era",        "end_cycle_id",     "INTEGER"),
        ("driver",     "preferred_number", "INTEGER"),
        ("driver",     "status",           "TEXT NOT NULL DEFAULT 'active'"),
        ("team_entry", "color_primary",    "TEXT"),
        ("team_entry", "color_secondary",  "TEXT"),
        ("team_entry", "color_accent",     "TEXT"),
        ("team_entry", "logo_image",       "TEXT"),
        ("contract",   "race_number",      "INTEGER"),
        ("news_log",   "season_id",        "INTEGER"),
        ("circuit",    "layout_image",     "TEXT"),
        # A team's country belongs to the lineage, not to one season's entry.
        ("franchise",  "country",          "TEXT"),
        ("loan",       "loan_type",        "TEXT NOT NULL DEFAULT 'voluntary'"),
        ("loan",       "taken_cycle_id",   "INTEGER"),
        ("loan",       "taken_quarter",    "INTEGER"),
        ("circuit",    "lap_record_cycle_id", "INTEGER"),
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
        ("loan", "taken_cycle_id"): [
            "UPDATE loan SET taken_cycle_id = ("
            "  SELECT s.cycle_id FROM team_entry te"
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
                UNIQUE (team_entry_id, priority_order),
                FOREIGN KEY (driver_id)     REFERENCES driver(id),
                FOREIGN KEY (team_entry_id) REFERENCES team_entry(id)
            )
        """)
        cur.execute("""
            INSERT INTO contract_new (id, driver_id, team_entry_id, role,
                                      priority_order, salary, duration_years, race_number)
            SELECT id, driver_id, team_entry_id, role,
                   priority_order, salary, duration_years, race_number
            FROM contract
        """)
        cur.execute("DROP TABLE contract")
        cur.execute("ALTER TABLE contract_new RENAME TO contract")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_contract_driver ON contract(driver_id)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_contract_team_entry ON contract(team_entry_id)")
        cur.execute("PRAGMA foreign_keys = ON")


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
    for name, color, weight in categories:
        cur.execute(
            "INSERT OR IGNORE INTO news_category (name, color, weight) VALUES (?, ?, ?)",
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
