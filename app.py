"""
IFMA -- Motorsport Management Application
Flask backend with CRUD routes, edit routes, and core season-end financial logic.
"""

import sqlite3
from flask import Flask, g, render_template, request, redirect, url_for, flash
from database import (get_db as _standalone_db, init_db, DATABASE_PATH,
                      SEEDABLE_TABLES)

import sys
import os

if getattr(sys, 'frozen', False):
    template_folder = os.path.join(sys._MEIPASS, 'templates')
    app = Flask(__name__, template_folder=template_folder)
else:
    app = Flask(__name__)

app.secret_key = "ifma-dev-secret-key"


# ---------------------------------------------------------------------------
# Template filters
# ---------------------------------------------------------------------------
@app.template_filter("money")
def fmt_money(value):
    """Format a numeric value as a thousands-separated credit amount."""
    if value is None:
        return "—"
    try:
        return f"{float(value):,.0f}"
    except (TypeError, ValueError):
        return value


@app.template_filter("compact")
def fmt_compact(value):
    """Format large numbers as 1.5M / 250K style short strings."""
    if value is None:
        return "—"
    try:
        value = float(value)
    except (TypeError, ValueError):
        return value
    sign = "-" if value < 0 else ""
    value = abs(value)
    if value >= 1_000_000_000:
        return f"{sign}{value / 1_000_000_000:.2f}B".replace(".00", "")
    if value >= 1_000_000:
        return f"{sign}{value / 1_000_000:.1f}M".replace(".0M", "M")
    if value >= 1_000:
        return f"{sign}{value / 1_000:.0f}K"
    return f"{sign}{value:,.0f}"


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
DRIVER_MIN_VALUE = 1_500_000          # 1.5 M
VOLUNTARY_LOAN_MAX = 50_000_000       # 50 M
VOLUNTARY_LOAN_RATE = 0.10            # 10 %
EMERGENCY_LOAN_RATE = 0.20            # 20 %

# League levels (championship.tier 1-5)
LEAGUES = {
    1: ("Masterclass",  "#ffd166"),
    2: ("Professional", "#8b5cf6"),
    3: ("Extra",        "#00d4ff"),
    4: ("4th League",   "#9ba1b6"),
    5: ("Experimental", "#2fe6a8"),
}
# Scale colours + emoji shared by complexity and difficulty sliders.
SCALE_COLORS = ["#2fe6a8", "#ffd166", "#ffb454", "#ff4d5e", "#8b5cf6"]  # green→purple
COMPLEXITY_LABELS = {1: "Minimal", 2: "Slightly complex", 3: "Standard",
                     4: "Complex", 5: "Overly complex"}
COMPLEXITY_EMOJI = {1: "🟢", 2: "🟡", 3: "🟠", 4: "🔴", 5: "🟣"}
DIFFICULTY_LABELS = {1: "Easy 1/5", 2: "Medium 2/5", 3: "Medium+ 3/5",
                     4: "Hard 4/5", 5: "Very Hard 5/5"}
CIRCUIT_TYPES = ["open outdoor", "closed outdoor", "street", "semi-street", "stadium"]
PITLANE_TYPES = ["trackside", "dedicated-lane", "open pitlane", "no pitlane", "TBD"]
CONTRACT_ROLES = ["Lead", "Second", "Reserve", "Test"]
LOAN_TYPES = ["voluntary", "emergency"]
DRIVER_STATUSES = ["active", "benched", "retired"]
STAFF_ROLES = ["ceo", "engineer"]
STAFF_STATUSES = ["active", "retired"]
QUARTERS = [1, 2, 3, 4]
SPONSOR_TIERS = ["Title", "Main", "Driver", "Minor"]

# Country flags: ISO 3166-1 alpha-2 code -> (name, flag emoji).  A compact
# but broad set covering common motorsport nations; the picker also accepts
# free text so any nationality can still be entered.
COUNTRIES = {
    "gb": "United Kingdom", "de": "Germany", "it": "Italy", "fr": "France",
    "es": "Spain", "nl": "Netherlands", "be": "Belgium", "at": "Austria",
    "ch": "Switzerland", "pt": "Portugal", "ie": "Ireland", "fi": "Finland",
    "se": "Sweden", "no": "Norway", "dk": "Denmark", "pl": "Poland",
    "cz": "Czechia", "sk": "Slovakia", "hu": "Hungary", "ro": "Romania",
    "gr": "Greece", "hr": "Croatia", "rs": "Serbia", "ua": "Ukraine",
    "ru": "Russia", "us": "United States", "ca": "Canada", "mx": "Mexico",
    "br": "Brazil", "ar": "Argentina", "cl": "Chile", "co": "Colombia",
    "au": "Australia", "nz": "New Zealand", "jp": "Japan", "cn": "China",
    "kr": "South Korea", "in": "India", "th": "Thailand", "id": "Indonesia",
    "my": "Malaysia", "sg": "Singapore", "ae": "UAE", "sa": "Saudi Arabia",
    "qa": "Qatar", "bh": "Bahrain", "za": "South Africa", "tr": "Turkey",
    "is": "Iceland", "lu": "Luxembourg", "mc": "Monaco",
}


def flag_emoji(code):
    """Regional-indicator flag emoji from a 2-letter country code."""
    if not code or len(code) != 2 or not code.isalpha():
        return ""
    return "".join(chr(0x1F1E6 + ord(c) - ord("a")) for c in code.lower())


app.jinja_env.globals.update(
    LEAGUES=LEAGUES, COMPLEXITY_LABELS=COMPLEXITY_LABELS,
    COMPLEXITY_EMOJI=COMPLEXITY_EMOJI, SCALE_COLORS=SCALE_COLORS,
    DIFFICULTY_LABELS=DIFFICULTY_LABELS, CIRCUIT_TYPES=CIRCUIT_TYPES,
    PITLANE_TYPES=PITLANE_TYPES, CONTRACT_ROLES=CONTRACT_ROLES,
    DRIVER_STATUSES=DRIVER_STATUSES, QUARTERS=QUARTERS,
    SPONSOR_TIERS=SPONSOR_TIERS, COUNTRIES=COUNTRIES, flag_emoji=flag_emoji,
    LOAN_TYPES=LOAN_TYPES,
    STAFF_ROLES=STAFF_ROLES, STAFF_STATUSES=STAFF_STATUSES,
)
app.jinja_env.filters["flag"] = flag_emoji


# ---------------------------------------------------------------------------
# Image uploads — stored next to the DB so they travel with the portable app
# ---------------------------------------------------------------------------
if getattr(sys, "frozen", False):
    UPLOAD_DIR = os.path.join(os.path.dirname(sys.executable), "uploads")
else:
    UPLOAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
ALLOWED_IMG = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}
MAX_UPLOAD_BYTES = 6 * 1024 * 1024  # 6 MB


def save_upload(file_storage, prefix):
    """Persist an uploaded image and return its stored filename, or None."""
    if not file_storage or not file_storage.filename:
        return None
    ext = os.path.splitext(file_storage.filename)[1].lower()
    if ext not in ALLOWED_IMG:
        return None
    import uuid
    fname = f"{prefix}_{uuid.uuid4().hex[:12]}{ext}"
    file_storage.save(os.path.join(UPLOAD_DIR, fname))
    return fname


def delete_upload(fname):
    if not fname:
        return
    try:
        os.remove(os.path.join(UPLOAD_DIR, fname))
    except OSError:
        pass


@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    from flask import send_from_directory
    return send_from_directory(UPLOAD_DIR, filename)


@app.context_processor
def inject_globals():
    """Expose the nav-position preference to every template."""
    try:
        nav = get_setting("nav_position") or "side"
    except Exception:
        nav = "side"
    return {"nav_position": nav}


# ---------------------------------------------------------------------------
# Prestige & team-stat computation
# ---------------------------------------------------------------------------
def franchise_prestige(row, entries=0):
    """A weighted prestige score for a franchise."""
    return int((row["stat_championships"] or 0) * 100
               + (row["stat_total_wins"] or 0) * 10
               + (row["stat_total_podiums"] or 0) * 3
               + entries * 5)


def manufacturer_prestige(row, supplied=0):
    return int((row["stat_total_wins"] or 0) * 10
               + (row["stat_total_podiums"] or 0) * 3
               + (row["stat_total_points"] or 0) * 0.1
               + supplied * 5)


# Prestige tiers. Thresholds and colours live here; the five NAMES are
# settings, so each vocabulary can be renamed without touching code.
# Franchises and staff keep separate names on purpose - they measure
# different things.
FRANCHISE_TIERS = [
    (600, "franchise_tier1_name", "Legendary",   "#ffd166"),
    (300, "franchise_tier2_name", "Elite",       "#8b5cf6"),
    (120, "franchise_tier3_name", "Established", "#00d4ff"),
    (30,  "franchise_tier4_name", "Rising",      "#2fe6a8"),
    (0,   "franchise_tier5_name", "Newcomer",    "#9ba1b6"),
]

STAFF_TIERS = [
    (600, "staff_tier1_name", "Diamond", "#b9f2ff"),
    (300, "staff_tier2_name", "Gold",    "#ffd166"),
    (120, "staff_tier3_name", "Silver",  "#c0c8d8"),
    (30,  "staff_tier4_name", "Bronze",  "#cd7f32"),
    (0,   "staff_tier5_name", "White",   "#eef1f6"),
]


def _tier_name(key, fallback):
    """The configured name for one tier, cached for the request.

    prestige_rank runs once per row on list pages, so the settings table is
    read once per request rather than once per call."""
    cache = None
    try:
        cache = getattr(g, "_tier_names", None)
        if cache is None:
            cache = {}
            for row in get_flask_db().execute(
                    "SELECT key, value FROM app_setting").fetchall():
                cache[row["key"]] = row["value"]
            g._tier_names = cache
    except Exception:
        # No app context, or no settings table yet: fall back to built-ins.
        cache = cache or {}
    return (cache.get(key) or "").strip() or fallback


def _rank_from(table, score):
    for threshold, key, fallback, color in table:
        if score >= threshold:
            return _tier_name(key, fallback), color
    last = table[-1]
    return _tier_name(last[1], last[2]), last[3]


def prestige_rank(score):
    """Map a prestige score to a label + colour tier (franchises, makers)."""
    return _rank_from(FRANCHISE_TIERS, score)


def team_entry_stats(te_id, season_id=None):
    """Compute rich team stats from race results for one team entry.
    Crown = won both driver & team title in the season (needs season_id)."""
    db = get_flask_db()
    rows = db.execute("""
        SELECT rr.race_id, rr.driver_id, rr.finish_position, rr.status, rr.fastest_lap
        FROM race_result rr
        WHERE rr.team_entry_id = ?
    """, (te_id,)).fetchall()

    p1 = p2 = p3 = super_wins = 0
    by_race = {}
    for r in rows:
        cls = r["status"] == "classified"
        pos = r["finish_position"]
        if cls and pos == 1:
            p1 += 1
            if r["fastest_lap"]:
                super_wins += 1
        elif cls and pos == 2:
            p2 += 1
        elif cls and pos == 3:
            p3 += 1
        if cls and pos:
            by_race.setdefault(r["race_id"], []).append(pos)

    one_two = 0
    double_podium = 0
    for positions in by_race.values():
        top = sorted(p for p in positions if p <= 3)
        if 1 in positions and 2 in positions:
            one_two += 1
        if len(top) >= 2:
            double_podium += 1

    stats = {
        "wins": p1, "p1": p1, "p2": p2, "p3": p3,
        "podiums": p1 + p2 + p3, "super_wins": super_wins,
        "one_two": one_two, "double_podium": double_podium, "crowns": 0,
    }
    if season_id:
        # A Crown is both titles in one season. This used to compare the
        # champion DRIVER's id against a TEAM ENTRY id - different id spaces,
        # both small autoincrement integers, so it fired on collisions.
        wcc, wdc = team_entry_titles(te_id, season_id)
        stats["crowns"] = 1 if (wcc and wdc) else 0
    return stats


# ---------------------------------------------------------------------------
# Staff prestige
#
# Same score formula and thresholds as franchises, so equal scores mean equal
# standing; only the tier vocabulary differs (see FEATURES.md 7).
# ---------------------------------------------------------------------------
def staff_prestige_rank(score):
    """Map a staff prestige score to a tier label + colour."""
    return _rank_from(STAFF_TIERS, score)


def staff_tier_names():
    """The five staff tier names as currently configured, best first."""
    return [_tier_name(key, fallback) for _t, key, fallback, _c in STAFF_TIERS]


def ranges_overlap(a_start, a_end, b_start, b_end):
    """True when two (cycle_id, quarter) ranges share any ground.

    Each bound is a (cycle_id, quarter) tuple, or None for open-ended: a None
    start reaches back indefinitely, a None end means still running. Cycles
    order by cycle.id (CLAUDE.md), so the pairs compare directly.

    Two ranges overlap when each starts on or before the other ends.
    """
    if a_start is not None and b_end is not None and a_start > b_end:
        return False
    if b_start is not None and a_end is not None and b_start > a_end:
        return False
    return True


def season_span(season):
    """(start, end) position pair for a season row. A season may run into a
    later cycle, in which case end_cycle_id carries it."""
    start = (season["cycle_id"], season["start_quarter"] or 1)
    end = (season["end_cycle_id"] or season["cycle_id"], season["end_quarter"] or 4)
    return start, end


def appointment_span(appt):
    """(start, end) position pair for an appointment row.

    A null end_cycle_id means still in post, which is what makes an open
    appointment cover every future season with nothing to re-enter."""
    start = (None if appt["start_cycle_id"] is None
             else (appt["start_cycle_id"], appt["start_quarter"] or 1))
    end = (None if appt["end_cycle_id"] is None
           else (appt["end_cycle_id"], appt["end_quarter"] or 4))
    return start, end


def team_entry_titles(te_id, season_id):
    """(won_wcc, won_wdc) for one team entry in one season.

    WCC - the entry topped the team standings. Same test process_season_end
    uses when it increments franchise.stat_championships.

    WDC - the drivers' champion that season raced for this entry. Resolved
    through race_result rather than compute_standings' driver rows, which
    carry a driver id and a team NAME but no team_entry id."""
    driver_standings, team_standings, _, _ = compute_standings(season_id, 1.0)

    wcc = bool(team_standings) and team_standings[0]["id"] == te_id

    wdc = False
    if driver_standings:
        champ_driver = driver_standings[0]["id"]
        row = get_flask_db().execute("""
            SELECT rr.team_entry_id, COUNT(*) AS starts
            FROM race_result rr
            JOIN race r ON rr.race_id = r.id
            WHERE r.season_id = ? AND rr.driver_id = ?
            GROUP BY rr.team_entry_id
            ORDER BY starts DESC
            LIMIT 1
        """, (season_id, champ_driver)).fetchone()
        wdc = bool(row) and row["team_entry_id"] == te_id

    return wcc, wdc


def team_entry_won_title(te_id, season_id):
    """Back-compat shim: the constructors' title alone."""
    return team_entry_titles(te_id, season_id)[0]


def staff_season_entries(staff_id):
    """Every team entry a staff member's appointments cover, newest first.

    One row per team entry even when two appointments at the same franchise
    overlap the same season, so nothing is counted twice."""
    db = get_flask_db()
    appts = db.execute(
        "SELECT * FROM appointment WHERE staff_id = ?", (staff_id,)
    ).fetchall()

    seen, out = set(), []
    for appt in appts:
        a_start, a_end = appointment_span(appt)
        rows = db.execute("""
            SELECT te.id AS te_id, s.*
            FROM team_entry te
            JOIN season s ON s.id = te.season_id
            WHERE te.franchise_id = ?
        """, (appt["franchise_id"],)).fetchall()
        for s in rows:
            if s["te_id"] in seen:
                continue
            s_start, s_end = season_span(s)
            if ranges_overlap(a_start, a_end, s_start, s_end):
                seen.add(s["te_id"])
                out.append((appt, s))
    return out


# A constructors' title is the team's own achievement; a drivers' title
# belongs to the driver, and staff contributed to it less directly. So a WDC
# counts for less than a WCC.
WCC_POINTS = 100
WDC_POINTS = 60


def prestige_score(wcc, wdc, wins, podiums, seasons):
    """The staff prestige formula, kept separate so it can be tested alone."""
    return int(wcc * WCC_POINTS + wdc * WDC_POINTS
               + wins * 10 + podiums * 3 + seasons * 5)


def staff_record(staff_id):
    """Career totals from the seasons a staff member's posts cover.

    WCC and WDC are tracked separately - a team can win one without the
    other - and they carry different weights (see prestige_score)."""
    rec = {"wcc": 0, "wdc": 0, "wins": 0, "podiums": 0, "seasons": 0}
    for _appt, s in staff_season_entries(staff_id):
        stats = team_entry_stats(s["te_id"])
        rec["wins"] += stats["wins"]
        rec["podiums"] += stats["podiums"]
        rec["seasons"] += 1
        wcc, wdc = team_entry_titles(s["te_id"], s["id"])
        rec["wcc"] += 1 if wcc else 0
        rec["wdc"] += 1 if wdc else 0
    return rec


def staff_prestige(staff_id):
    """Prestige score from results earned while the staff member was in post."""
    r = staff_record(staff_id)
    return prestige_score(r["wcc"], r["wdc"], r["wins"],
                          r["podiums"], r["seasons"])


def staff_tier(staff_row):
    """(label, colour, is_override) for a staff row, honouring the override.

    An override is stored as the tier's slot key (tier1..tier5) so renaming
    a tier in Settings does not orphan it. Older rows holding a literal
    name are still matched by name."""
    override = (staff_row["prestige_override"] or "").strip()
    if override:
        for idx, (_t, key, fallback, color) in enumerate(STAFF_TIERS, start=1):
            slot = "tier%d" % idx
            if override.lower() in (slot, fallback.lower(),
                                    _tier_name(key, fallback).lower()):
                return _tier_name(key, fallback), color, True
        # Unrecognised value: show it as-is rather than silently downgrading.
        return override, STAFF_TIERS[-1][3], True
    label, color = staff_prestige_rank(staff_prestige(staff_row["id"]))
    return label, color, False


app.jinja_env.globals.update(
    franchise_prestige=franchise_prestige,
    manufacturer_prestige=manufacturer_prestige,
    prestige_rank=prestige_rank,
    team_entry_stats=team_entry_stats,
    staff_prestige=staff_prestige,
    staff_prestige_rank=staff_prestige_rank,
    staff_tier=staff_tier,
)


# ---------------------------------------------------------------------------
# Settings helpers
# ---------------------------------------------------------------------------
SETTING_DEFAULTS = {
    "points_scheme": "25,18,15,12,10,8,6,4,2,1",
    **{f"tier{t}_champion_points": v for t, v in
       zip(range(1, 6), ["100", "80", "60", "40", "20"])},
    **{f"tier{t}_prize": v for t, v in
       zip(range(1, 6), ["10000000", "5000000", "2500000", "1000000", "500000"])},
    # Prestige tier names. Two separate vocabularies on purpose.
    **{key: fallback for _t, key, fallback, _c in FRANCHISE_TIERS},
    **{key: fallback for _t, key, fallback, _c in STAFF_TIERS},
}


def get_setting(key):
    row = get_flask_db().execute(
        "SELECT value FROM app_setting WHERE key = ?", (key,)
    ).fetchone()
    return row["value"] if row else SETTING_DEFAULTS.get(key)


def get_all_settings():
    values = dict(SETTING_DEFAULTS)
    for row in get_flask_db().execute("SELECT key, value FROM app_setting").fetchall():
        values[row["key"]] = row["value"]
    return values


def set_setting(key, value):
    get_flask_db().execute(
        "INSERT INTO app_setting (key, value) VALUES (?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (key, str(value)),
    )


def points_scheme():
    """Return the finishing-position points list, e.g. [25, 18, 15, ...]."""
    raw = get_setting("points_scheme") or ""
    try:
        return [int(p.strip()) for p in raw.split(",") if p.strip()]
    except ValueError:
        return [int(p) for p in SETTING_DEFAULTS["points_scheme"].split(",")]


def points_for_position(pos, scheme):
    if pos is None or pos < 1 or pos > len(scheme):
        return 0
    return scheme[pos - 1]


# ---------------------------------------------------------------------------
# Standings computation
# ---------------------------------------------------------------------------
def compute_standings(season_id, fraction=1.0):
    """
    Compute driver and team standings for a season, using only the first
    ceil(total_races * fraction) races by round order.  Returns
    (driver_rows, team_rows, races_used, races_total).
    """
    import math
    db = get_flask_db()
    races = db.execute(
        "SELECT id FROM race WHERE season_id = ? ORDER BY round_number", (season_id,)
    ).fetchall()
    total = len(races)
    if total == 0:
        return [], [], 0, 0
    used = max(1, math.ceil(total * fraction))
    race_ids = [r["id"] for r in races[:used]]
    marks = ",".join("?" * len(race_ids))
    results = db.execute(f"""
        SELECT rr.*, driver.full_name AS driver_name,
               te.team_name, te.color_primary, te.id AS te_id
        FROM race_result rr
        JOIN driver ON rr.driver_id = driver.id
        JOIN team_entry te ON rr.team_entry_id = te.id
        WHERE rr.race_id IN ({marks})
    """, race_ids).fetchall()
    scheme = points_scheme()

    drivers, teams = {}, {}
    for r in results:
        pts = points_for_position(r["finish_position"], scheme) \
            if r["status"] == "classified" else 0
        d = drivers.setdefault(r["driver_id"], {
            "id": r["driver_id"], "name": r["driver_name"],
            "team": r["team_name"], "color": r["color_primary"],
            "points": 0, "wins": 0, "podiums": 0, "races": 0,
        })
        d["points"] += pts
        d["races"] += 1
        if r["finish_position"] == 1 and r["status"] == "classified":
            d["wins"] += 1
        if r["finish_position"] is not None and r["finish_position"] <= 3 \
                and r["status"] == "classified":
            d["podiums"] += 1

        t = teams.setdefault(r["te_id"], {
            "id": r["te_id"], "name": r["team_name"],
            "color": r["color_primary"],
            "points": 0, "wins": 0, "podiums": 0,
        })
        t["points"] += pts
        if r["finish_position"] == 1 and r["status"] == "classified":
            t["wins"] += 1
        if r["finish_position"] is not None and r["finish_position"] <= 3 \
                and r["status"] == "classified":
            t["podiums"] += 1

    key = lambda x: (-x["points"], -x["wins"], -x["podiums"], x["name"])
    return sorted(drivers.values(), key=key), sorted(teams.values(), key=key), used, total


# ---------------------------------------------------------------------------
# Flask-managed database connection  (auto-closed on teardown)
# ---------------------------------------------------------------------------
def get_flask_db():
    """Return the request-scoped DB connection, creating one if needed."""
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_connection(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


# ===========================================================================
#  CORE BUSINESS LOGIC
# ===========================================================================

def process_season_end(season_id):
    """
    Master end-of-season routine.  Called when a season's is_completed flag
    is set to True.  Executes the following steps in order:

    1. Repay any outstanding loans from *previous* seasons (same franchise).
    2. Pay driver salaries and apply driver-value rules (1.5 M floor,
       debt -> OUT-season ban).
    3. Apply team-budget rules (forced emergency loan if negative balance).
    4. Aggregate race-result statistics for drivers, franchises, manufacturers.
    5. Log summary events into news_log.

    Returns a summary dict for flash-message / API consumption.
    """
    db = get_flask_db()
    summary = {"season_id": season_id, "events": []}

    # -- 0. Verify the season exists and is not already completed -----------
    season = db.execute(
        "SELECT * FROM season WHERE id = ?", (season_id,)
    ).fetchone()
    if season is None:
        return {"error": "Season not found."}
    if season["is_completed"]:
        return {"error": "Season is already completed."}

    cycle_id = season["cycle_id"]

    # Fetch championship_id via era for news logging
    era = db.execute(
        "SELECT * FROM era WHERE id = ?", (season["era_id"],)
    ).fetchone()
    championship_id = era["championship_id"] if era else None

    # -- 1. Gather all team entries for this season ------------------------
    team_entries = db.execute(
        "SELECT * FROM team_entry WHERE season_id = ?", (season_id,)
    ).fetchall()

    # Track loan IDs we have already repaid this run (prevents double-repay
    # when the same franchise has entries in multiple championships).
    repaid_loan_ids = set()

    for te in team_entries:
        te_id = te["id"]
        budget = te["current_budget"]

        # -- 1a0. Collect active sponsorship income -----------------------
        sponsor_income = db.execute(
            "SELECT COALESCE(SUM(amount_per_season), 0) AS total FROM sponsor "
            "WHERE team_entry_id = ? AND status = 'active'", (te_id,)
        ).fetchone()["total"]
        if sponsor_income:
            budget += sponsor_income
            summary["events"].append(
                f"Team '{te['team_name']}' received {sponsor_income:,.0f} "
                f"in sponsorship income."
            )

        # -- 1a. Repay outstanding loans from previous seasons -------------
        franchise_id = te["franchise_id"]
        prior_loans = db.execute("""
            SELECT loan.* FROM loan
            JOIN team_entry ON loan.team_entry_id = team_entry.id
            WHERE team_entry.franchise_id = ?
              AND team_entry.season_id != ?
              AND loan.is_paid = 0
        """, (franchise_id, season_id)).fetchall()

        for loan in prior_loans:
            if loan["id"] in repaid_loan_ids:
                continue
            repaid_loan_ids.add(loan["id"])

            repayment = loan["principal_amount"] * (1 + loan["interest_rate"])
            budget -= repayment
            db.execute(
                "UPDATE loan SET is_paid = 1 WHERE id = ?", (loan["id"],)
            )
            summary["events"].append(
                f"Team '{te['team_name']}' repaid loan #{loan['id']} "
                f"({repayment:,.0f} total incl. interest)."
            )

        # -- 1b. Process contracts / driver value adjustments --------------
        contracts = db.execute(
            "SELECT * FROM contract WHERE team_entry_id = ?", (te_id,)
        ).fetchall()

        for con in contracts:
            driver_id = con["driver_id"]
            driver = db.execute(
                "SELECT * FROM driver WHERE id = ?", (driver_id,)
            ).fetchone()

            drv_value = driver["base_value"]

            # Pay salary
            budget -= con["salary"]

            # -- Driver value floor rule -----------------------------------
            if drv_value < 0:
                # Negative value -> team pays off debt, driver banned next season
                debt = abs(drv_value)
                budget -= debt
                db.execute(
                    "UPDATE driver SET base_value = ? WHERE id = ?",
                    (DRIVER_MIN_VALUE, driver_id),
                )
                summary["events"].append(
                    f"[WARNING] Driver '{driver['full_name']}' had NEGATIVE value "
                    f"({drv_value:,.0f}).  Team '{te['team_name']}' paid {debt:,.0f} "
                    f"debt.  Driver is BANNED for the next season."
                )
                db.execute(
                    "INSERT INTO news_log (cycle_id, championship_id, season_id, description, category_tag) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (cycle_id, championship_id, season_id,
                     f"Driver '{driver['full_name']}' enters OUT-season after negative value.",
                     "driver_ban"),
                )

            elif drv_value < DRIVER_MIN_VALUE:
                # Below 1.5 M -> team pays the difference
                shortfall = DRIVER_MIN_VALUE - drv_value
                budget -= shortfall
                db.execute(
                    "UPDATE driver SET base_value = ? WHERE id = ?",
                    (DRIVER_MIN_VALUE, driver_id),
                )
                summary["events"].append(
                    f"Driver '{driver['full_name']}' value was {drv_value:,.0f} "
                    f"(below 1.5 M).  Team '{te['team_name']}' covered shortfall "
                    f"of {shortfall:,.0f}.  Value reset to 1.5 M."
                )

        # -- 1c. Write final budget ---------------------------------------
        db.execute(
            "UPDATE team_entry SET current_budget = ? WHERE id = ?",
            (budget, te_id),
        )

        # -- 1d. Team budget rules -----------------------------------------
        if budget < 0:
            # Forced emergency loan to clear the debt
            loan_amount = abs(budget)
            db.execute(
                "INSERT INTO loan (team_entry_id, principal_amount, interest_rate, "
                "is_paid, loan_type, taken_cycle_id, taken_quarter) "
                "VALUES (?, ?, ?, 0, 'emergency', ?, ?)",
                (te_id, loan_amount, EMERGENCY_LOAN_RATE,
                 cycle_id, season["end_quarter"]),
            )
            budget += loan_amount  # clears to zero
            db.execute(
                "UPDATE team_entry SET current_budget = ? WHERE id = ?",
                (budget, te_id),
            )
            summary["events"].append(
                f"[ALERT] Team '{te['team_name']}' had negative budget.  "
                f"Emergency loan of {loan_amount:,.0f} issued at "
                f"{EMERGENCY_LOAN_RATE*100:.0f}% interest."
            )
            db.execute(
                "INSERT INTO news_log (cycle_id, championship_id, season_id, description, category_tag) "
                "VALUES (?, ?, ?, ?, ?)",
                (cycle_id, championship_id, season_id,
                 f"Team '{te['team_name']}' forced into emergency loan ({loan_amount:,.0f}).",
                 "emergency_loan"),
            )

    # -- 2. Update aggregate driver stats from this season's results -------
    results = db.execute("""
        SELECT rr.driver_id,
               COUNT(*)                                                   AS races,
               SUM(CASE WHEN rr.finish_position = 1 THEN 1 ELSE 0 END)   AS wins,
               SUM(CASE WHEN rr.finish_position <= 3 THEN 1 ELSE 0 END)  AS podiums,
               SUM(CASE WHEN rr.status = 'DNF' THEN 1 ELSE 0 END)        AS dnfs,
               SUM(rr.slp_gained)                                         AS slp
        FROM race_result rr
        JOIN race r ON rr.race_id = r.id
        WHERE r.season_id = ?
        GROUP BY rr.driver_id
    """, (season_id,)).fetchall()

    for row in results:
        db.execute("""
            UPDATE driver SET
                stat_races   = stat_races   + ?,
                stat_wins    = stat_wins    + ?,
                stat_podiums = stat_podiums + ?,
                stat_dnf     = stat_dnf     + ?,
                total_slp    = total_slp    + ?
            WHERE id = ?
        """, (row["races"], row["wins"], row["podiums"], row["dnfs"],
              int(row["slp"] or 0), row["driver_id"]))

    # -- 3. Update aggregate team / franchise / manufacturer stats ---------
    team_results = db.execute("""
        SELECT rr.team_entry_id,
               SUM(CASE WHEN rr.finish_position = 1 THEN 1 ELSE 0 END)  AS wins,
               SUM(CASE WHEN rr.finish_position <= 3 THEN 1 ELSE 0 END) AS podiums
        FROM race_result rr
        JOIN race r ON rr.race_id = r.id
        WHERE r.season_id = ?
        GROUP BY rr.team_entry_id
    """, (season_id,)).fetchall()

    for row in team_results:
        te = db.execute(
            "SELECT * FROM team_entry WHERE id = ?", (row["team_entry_id"],)
        ).fetchone()
        if te:
            db.execute("""
                UPDATE franchise SET
                    stat_total_wins    = stat_total_wins    + ?,
                    stat_total_podiums = stat_total_podiums + ?
                WHERE id = ?
            """, (row["wins"], row["podiums"], te["franchise_id"]))

            db.execute("""
                UPDATE manufacturer SET
                    stat_total_wins    = stat_total_wins    + ?,
                    stat_total_podiums = stat_total_podiums + ?
                WHERE id = ?
            """, (row["wins"], row["podiums"], te["manufacturer_id"]))

    # -- 3b. Crown champions: award league-level points and prize money ----
    driver_standings, team_standings, _, _ = compute_standings(season_id, 1.0)
    if driver_standings:
        champ_row = db.execute(
            "SELECT tier FROM championship WHERE id = ?", (championship_id,)
        ).fetchone() if championship_id else None
        tier = champ_row["tier"] if champ_row else 3
        tier = tier if tier in LEAGUES else 3
        champion_points = int(float(get_setting(f"tier{tier}_champion_points") or 0))
        prize = float(get_setting(f"tier{tier}_prize") or 0)

        champ_driver = driver_standings[0]
        db.execute(
            "UPDATE driver SET total_slp = total_slp + ? WHERE id = ?",
            (champion_points, champ_driver["id"]),
        )
        summary["events"].append(
            f"[OK] {champ_driver['name']} is champion "
            f"({champ_driver['points']} pts) and receives {champion_points} SLP."
        )
        db.execute(
            "INSERT INTO news_log (cycle_id, championship_id, season_id, description, category_tag) "
            "VALUES (?, ?, ?, ?, ?)",
            (cycle_id, championship_id, season_id,
             f"{champ_driver['name']} crowned Drivers' Champion of Season "
             f"#{season['season_number']} ({LEAGUES[tier][0]}).",
             "record"),
        )

        if team_standings:
            champ_team = team_standings[0]
            db.execute(
                "UPDATE team_entry SET current_budget = current_budget + ? WHERE id = ?",
                (prize, champ_team["id"]),
            )
            te_row = db.execute(
                "SELECT franchise_id FROM team_entry WHERE id = ?", (champ_team["id"],)
            ).fetchone()
            if te_row:
                db.execute(
                    "UPDATE franchise SET stat_championships = stat_championships + 1 "
                    "WHERE id = ?", (te_row["franchise_id"],)
                )
            summary["events"].append(
                f"[OK] {champ_team['name']} wins the Teams' title and "
                f"a {prize:,.0f} prize."
            )
            db.execute(
                "INSERT INTO news_log (cycle_id, championship_id, season_id, description, category_tag) "
                "VALUES (?, ?, ?, ?, ?)",
                (cycle_id, championship_id, season_id,
                 f"{champ_team['name']} crowned Teams' Champion of Season "
                 f"#{season['season_number']} — prize {prize:,.0f}.",
                 "record"),
            )

    # -- 4. Mark season as completed ---------------------------------------
    db.execute(
        "UPDATE season SET is_completed = 1 WHERE id = ?", (season_id,)
    )

    db.execute(
        "INSERT INTO news_log (cycle_id, championship_id, season_id, description, category_tag) "
        "VALUES (?, ?, ?, ?, ?)",
        (cycle_id, championship_id, season_id,
         f"Season #{season['season_number']} has been officially completed.",
         "season_end"),
    )

    db.commit()

    summary["events"].append("[OK] Season end processing complete.")
    return summary


def take_voluntary_loan(team_entry_id, amount):
    """
    Allow a team to take a voluntary loan (max 50 M, 10 % interest).
    Returns a status message.
    """
    if amount <= 0 or amount > VOLUNTARY_LOAN_MAX:
        return f"Loan amount must be between 1 and {VOLUNTARY_LOAN_MAX:,.0f}."

    db = get_flask_db()
    te = db.execute(
        "SELECT * FROM team_entry WHERE id = ?", (team_entry_id,)
    ).fetchone()
    if te is None:
        return "Team entry not found."

    if te["current_budget"] < 0:
        return "Team is in debt -- voluntary loans are not available (emergency loan required)."

    when = db.execute("""
        SELECT s.cycle_id, s.start_quarter FROM team_entry te
        JOIN season s ON te.season_id = s.id WHERE te.id = ?
    """, (team_entry_id,)).fetchone()
    db.execute(
        "INSERT INTO loan (team_entry_id, principal_amount, interest_rate, "
        "is_paid, loan_type, taken_cycle_id, taken_quarter) "
        "VALUES (?, ?, ?, 0, 'voluntary', ?, ?)",
        (team_entry_id, amount, VOLUNTARY_LOAN_RATE,
         when["cycle_id"] if when else None,
         when["start_quarter"] if when else None),
    )
    db.execute(
        "UPDATE team_entry SET current_budget = current_budget + ? WHERE id = ?",
        (amount, team_entry_id),
    )
    db.commit()
    return f"Voluntary loan of {amount:,.0f} granted at {VOLUNTARY_LOAN_RATE*100:.0f}% interest."


# ===========================================================================
#  HELPER – safe delete with FK error handling
# ===========================================================================

def _safe_delete(table, pk_col, pk_val, redirect_target):
    """Delete a row, handling FK constraint violations gracefully."""
    db = get_flask_db()
    try:
        db.execute(f"DELETE FROM {table} WHERE {pk_col} = ?", (pk_val,))
        db.commit()
        flash(f"Record deleted from {table}.")
    except sqlite3.IntegrityError:
        flash(f"Cannot delete: this record has dependent data. Remove child records first.")
    return redirect(url_for(redirect_target))


# ===========================================================================
#  ROUTES -- Dashboard & Navigation
# ===========================================================================

@app.route("/")
def index():
    """Command Centre dashboard: championship timeline, live sessions,
    standings and stat widgets — all draggable/editable client-side."""
    db = get_flask_db()
    cycles = db.execute("SELECT * FROM cycle ORDER BY id").fetchall()
    cycle_index = {c["id"]: i for i, c in enumerate(cycles)}
    current_cycle = cycles[-1] if cycles else None
    current_cycle_i = len(cycles) - 1 if cycles else 0

    # Championship spans across cycles (founding -> latest activity). No seasons.
    champ_rows = db.execute("""
        SELECT championship.id, championship.name, championship.tier,
               MIN(cycle.id) AS first_cycle, MAX(cycle.id) AS last_cycle,
               COUNT(DISTINCT season.id) AS season_count
        FROM championship
        LEFT JOIN era    ON era.championship_id = championship.id
        LEFT JOIN season ON season.era_id = era.id
        LEFT JOIN cycle  ON season.cycle_id = cycle.id
        GROUP BY championship.id
        ORDER BY championship.tier, championship.name
    """).fetchall()
    champ_spans = []
    for c in champ_rows:
        if c["first_cycle"] is None:
            continue
        start = cycle_index.get(c["first_cycle"], 0)
        end = cycle_index.get(c["last_cycle"], start)
        champ_spans.append({
            "id": c["id"], "name": c["name"],
            "tier": c["tier"] if c["tier"] in LEAGUES else 3,
            "start": start, "span": end - start + 1,
            "season_count": c["season_count"] or 0,
        })

    live_sessions = db.execute("""
        SELECT season.*, era.name AS era_name, cycle.name AS cycle_name,
               championship.name AS champ_name, championship.tier AS champ_tier,
               (SELECT COUNT(*) FROM race WHERE race.season_id = season.id) AS race_count,
               (SELECT COUNT(*) FROM team_entry WHERE team_entry.season_id = season.id) AS team_count
        FROM season
        JOIN era   ON season.era_id  = era.id
        JOIN cycle ON season.cycle_id = cycle.id
        JOIN championship ON era.championship_id = championship.id
        WHERE season.is_completed = 0
        ORDER BY cycle.id DESC, championship.tier, season.season_number
        LIMIT 8
    """).fetchall()

    championships = db.execute("""
        SELECT championship.*,
               (SELECT COUNT(*) FROM era JOIN season ON season.era_id = era.id
                WHERE era.championship_id = championship.id) AS season_count,
               (SELECT MIN(cycle.name) FROM era
                  JOIN season ON season.era_id = era.id
                  JOIN cycle ON season.cycle_id = cycle.id
                WHERE era.championship_id = championship.id) AS founded_cycle
        FROM championship ORDER BY tier, name
    """).fetchall()

    cur_id = current_cycle["id"] if current_cycle else -1
    counts = {
        "circuits":      db.execute("SELECT COUNT(*) AS c FROM circuit").fetchone()["c"],
        "drivers":       db.execute("SELECT COUNT(*) AS c FROM driver").fetchone()["c"],
        "franchises":    db.execute("SELECT COUNT(*) AS c FROM franchise").fetchone()["c"],
        "manufacturers": db.execute("SELECT COUNT(*) AS c FROM manufacturer").fetchone()["c"],
        "teams":         db.execute("SELECT COUNT(*) AS c FROM team_entry").fetchone()["c"],
        "seasons":       db.execute("SELECT COUNT(*) AS c FROM season").fetchone()["c"],
        "races_all":     db.execute("SELECT COUNT(*) AS c FROM race").fetchone()["c"],
        "races_cycle":   db.execute(
            "SELECT COUNT(*) AS c FROM race JOIN season ON race.season_id = season.id "
            "WHERE season.cycle_id = ?", (cur_id,)).fetchone()["c"],
    }

    _, latest_picks, champ_tabs, worldwide = build_newsroom(db, pick_limit=6)

    return render_template(
        "index.html", cycles=cycles, current_cycle=current_cycle,
        current_cycle_i=current_cycle_i, champ_spans=champ_spans,
        live_sessions=live_sessions, championships=championships, counts=counts,
        latest_picks=latest_picks, champ_tabs=champ_tabs, worldwide=worldwide,
    )


@app.route("/entry")
def entry():
    """Hub page linking to all entity management pages."""
    return render_template("entry.html")


# ===========================================================================
#  CYCLES
# ===========================================================================

@app.route("/cycles")
def list_cycles():
    db = get_flask_db()
    rows = db.execute("SELECT * FROM cycle ORDER BY id").fetchall()

    # Build the horizontal timeline: each cycle is 4 quarters wide; every
    # season becomes a bar spanning (cycle, start_quarter) -> (cycle, end_quarter).
    cycle_index = {c["id"]: i for i, c in enumerate(rows)}
    seasons = db.execute("""
        SELECT season.*, championship.name AS champ_name, championship.tier AS tier
        FROM season
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
    """).fetchall()

    bars = []
    for s in seasons:
        if s["cycle_id"] not in cycle_index:
            continue
        start = cycle_index[s["cycle_id"]] * 4 + ((s["start_quarter"] or 1) - 1)
        end_cycle = s["end_cycle_id"] if s["end_cycle_id"] in cycle_index else s["cycle_id"]
        end = cycle_index[end_cycle] * 4 + (s["end_quarter"] or 4)
        if end <= start:
            end = start + 1
        bars.append({
            "season_id": s["id"], "start": start, "span": end - start,
            "label": f"{s['champ_name']} · S{s['season_number']}",
            "tier": s["tier"] if s["tier"] in LEAGUES else 3,
            "completed": s["is_completed"],
        })

    # Lane assignment: earliest first; lane 0 renders at the bottom.
    bars.sort(key=lambda b: (b["start"], b["start"] + b["span"]))
    lane_ends = []
    for b in bars:
        for lane, lane_end in enumerate(lane_ends):
            if lane_end <= b["start"]:
                b["lane"] = lane
                lane_ends[lane] = b["start"] + b["span"]
                break
        else:
            b["lane"] = len(lane_ends)
            lane_ends.append(b["start"] + b["span"])

    return render_template("cycles.html", cycles=rows, bars=bars,
                           lane_count=max(len(lane_ends), 1))


@app.route("/cycles/add", methods=["POST"])
def add_cycle():
    name = request.form.get("name", "").strip()
    if not name:
        flash("Cycle name is required.")
        return redirect(url_for("list_cycles"))
    db = get_flask_db()
    db.execute("INSERT INTO cycle (name) VALUES (?)", (name,))
    db.commit()
    flash(f"Cycle '{name}' created.")
    return redirect(url_for("list_cycles"))


@app.route("/cycles/<int:cid>/edit", methods=["GET", "POST"])
def edit_cycle(cid):
    db = get_flask_db()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if not name:
            flash("Cycle name is required.")
            return redirect(url_for("edit_cycle", cid=cid))
        db.execute("UPDATE cycle SET name = ? WHERE id = ?", (name, cid))
        db.commit()
        flash(f"Cycle updated.")
        return redirect(url_for("list_cycles"))
    row = db.execute("SELECT * FROM cycle WHERE id = ?", (cid,)).fetchone()
    if row is None:
        flash("Cycle not found.")
        return redirect(url_for("list_cycles"))
    return render_template("edit_cycle.html", cycle=row)


@app.route("/cycles/<int:cid>/delete", methods=["POST"])
def delete_cycle(cid):
    return _safe_delete("cycle", "id", cid, "list_cycles")


# ===========================================================================
#  CHAMPIONSHIPS
# ===========================================================================

@app.route("/championships")
def list_championships():
    db = get_flask_db()
    rows = db.execute("SELECT * FROM championship ORDER BY tier, name").fetchall()
    return render_template("championships.html", championships=rows)


@app.route("/championships/add", methods=["POST"])
def add_championship():
    name = request.form.get("name", "").strip()
    tier = request.form.get("tier", 1, type=int)
    slp = request.form.get("slp_rules_preset", "").strip() or None
    if not name:
        flash("Championship name is required.")
        return redirect(url_for("list_championships"))
    db = get_flask_db()
    db.execute(
        "INSERT INTO championship (name, tier, slp_rules_preset) VALUES (?, ?, ?)",
        (name, tier, slp),
    )
    db.commit()
    flash(f"Championship '{name}' created.")
    return redirect(url_for("list_championships"))


@app.route("/championships/<int:cid>/edit", methods=["GET", "POST"])
def edit_championship(cid):
    db = get_flask_db()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        tier = request.form.get("tier", 1, type=int)
        slp = request.form.get("slp_rules_preset", "").strip() or None
        if not name:
            flash("Championship name is required.")
            return redirect(url_for("edit_championship", cid=cid))
        db.execute(
            "UPDATE championship SET name = ?, tier = ?, slp_rules_preset = ? WHERE id = ?",
            (name, tier, slp, cid),
        )
        db.commit()
        flash("Championship updated.")
        return redirect(url_for("list_championships"))
    row = db.execute("SELECT * FROM championship WHERE id = ?", (cid,)).fetchone()
    if row is None:
        flash("Championship not found.")
        return redirect(url_for("list_championships"))
    return render_template("edit_championship.html", championship=row)


@app.route("/championships/<int:cid>/delete", methods=["POST"])
def delete_championship(cid):
    return _safe_delete("championship", "id", cid, "list_championships")


# ===========================================================================
#  ERAS
# ===========================================================================

@app.route("/eras")
def list_eras():
    db = get_flask_db()
    rows = db.execute("""
        SELECT era.*, championship.name AS champ_name,
               sc.name AS start_cycle_name, ec.name AS end_cycle_name
        FROM era
        JOIN championship ON era.championship_id = championship.id
        LEFT JOIN cycle sc ON era.start_cycle_id = sc.id
        LEFT JOIN cycle ec ON era.end_cycle_id = ec.id
        ORDER BY championship.name, era.name
    """).fetchall()
    championships = db.execute("SELECT * FROM championship ORDER BY name").fetchall()
    cycles = db.execute("SELECT * FROM cycle ORDER BY id").fetchall()
    return render_template("eras.html", eras=rows, championships=championships,
                           cycles=cycles)


@app.route("/eras/add", methods=["POST"])
def add_era():
    name = request.form.get("name", "").strip()
    champ_id = request.form.get("championship_id", type=int)
    base_rules = request.form.get("base_rules", "").strip() or None
    start_cycle = request.form.get("start_cycle_id", type=int) or None
    end_cycle = request.form.get("end_cycle_id", type=int) or None
    if not name or not champ_id:
        flash("Era name and championship are required.")
        return redirect(url_for("list_eras"))
    db = get_flask_db()
    db.execute(
        "INSERT INTO era (championship_id, name, base_rules, start_cycle_id, end_cycle_id) "
        "VALUES (?, ?, ?, ?, ?)",
        (champ_id, name, base_rules, start_cycle, end_cycle),
    )
    db.commit()
    flash(f"Era '{name}' created.")
    return redirect(url_for("list_eras"))


@app.route("/eras/<int:eid>/edit", methods=["GET", "POST"])
def edit_era(eid):
    db = get_flask_db()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        champ_id = request.form.get("championship_id", type=int)
        base_rules = request.form.get("base_rules", "").strip() or None
        start_cycle = request.form.get("start_cycle_id", type=int) or None
        end_cycle = request.form.get("end_cycle_id", type=int) or None
        if not name or not champ_id:
            flash("Era name and championship are required.")
            return redirect(url_for("edit_era", eid=eid))
        db.execute(
            "UPDATE era SET championship_id = ?, name = ?, base_rules = ?, "
            "start_cycle_id = ?, end_cycle_id = ? WHERE id = ?",
            (champ_id, name, base_rules, start_cycle, end_cycle, eid),
        )
        db.commit()
        flash("Era updated.")
        return redirect(url_for("list_eras"))
    row = db.execute("SELECT * FROM era WHERE id = ?", (eid,)).fetchone()
    if row is None:
        flash("Era not found.")
        return redirect(url_for("list_eras"))
    championships = db.execute("SELECT * FROM championship ORDER BY name").fetchall()
    cycles = db.execute("SELECT * FROM cycle ORDER BY id").fetchall()
    return render_template("edit_era.html", era=row, championships=championships,
                           cycles=cycles)


@app.route("/eras/<int:eid>/delete", methods=["POST"])
def delete_era(eid):
    return _safe_delete("era", "id", eid, "list_eras")


# ===========================================================================
#  SEASONS
# ===========================================================================

# ---------------------------------------------------------------------------
# Season rules
#
# A season's rules are a set of named toggles the user defines, kept apart
# from the free-text extra_rules note, which stays exactly as it was.
# ---------------------------------------------------------------------------
def season_rules(include_archived=False):
    """The rule catalogue, archived ones last."""
    db = get_flask_db()
    clause = "" if include_archived else "WHERE is_archived = 0"
    return db.execute(f"""
        SELECT * FROM season_rule {clause}
        ORDER BY is_archived, name COLLATE NOCASE
    """).fetchall()


def season_rule_states(season_id):
    """{rule_id: True} for the rules switched on. A missing row means off."""
    db = get_flask_db()
    return {r["season_rule_id"]: bool(r["is_on"]) for r in db.execute(
        "SELECT season_rule_id, is_on FROM season_rule_state WHERE season_id = ?",
        (season_id,)).fetchall()}


def save_season_rule_states(season_id, form):
    """Store one row per rule the form displayed, on or off.

    The form says which rules it showed, in rules_shown. That matters for a
    rule archived while a season still had it switched on: it is rendered so
    the season's history stays visible and editable, and unticking it has to
    actually take. Walking the live catalogue instead would silently drop
    that edit. A form without rules_shown falls back to the non-archived
    catalogue."""
    db = get_flask_db()
    shown = (form.get("rules_shown") or "").strip()
    if shown:
        ids = [int(part) for part in shown.split(",") if part.strip().isdigit()]
    else:
        ids = [r["id"] for r in season_rules()]

    for rule_id in ids:
        on = 1 if form.get("rule_%d" % rule_id) else 0
        db.execute(
            "INSERT INTO season_rule_state (season_id, season_rule_id, is_on) "
            "VALUES (?, ?, ?) ON CONFLICT(season_id, season_rule_id) "
            "DO UPDATE SET is_on = excluded.is_on",
            (season_id, rule_id, on),
        )


def inherit_season_rules(new_season_id, era_id):
    """Copy the toggles from the most recent earlier season in the same era.

    A starting point, not a rule: the user can change any of them straight
    away on the season's edit form."""
    db = get_flask_db()
    previous = db.execute("""
        SELECT s.id FROM season s
        JOIN cycle c ON s.cycle_id = c.id
        WHERE s.era_id = ? AND s.id != ?
        ORDER BY c.id DESC, s.season_number DESC
        LIMIT 1
    """, (era_id, new_season_id)).fetchone()
    if previous is None:
        return 0
    copied = db.execute("""
        INSERT INTO season_rule_state (season_id, season_rule_id, is_on)
        SELECT ?, season_rule_id, is_on FROM season_rule_state
        WHERE season_id = ?
    """, (new_season_id, previous["id"])).rowcount
    return copied


@app.route("/seasons")
def list_seasons():
    db = get_flask_db()
    rows = db.execute("""
        SELECT season.*, era.name AS era_name, cycle.name AS cycle_name,
               championship.name AS champ_name
        FROM season
        JOIN era ON season.era_id = era.id
        JOIN cycle ON season.cycle_id = cycle.id
        JOIN championship ON era.championship_id = championship.id
        ORDER BY cycle.id, championship.name, season.season_number
    """).fetchall()
    eras = db.execute("""
        SELECT era.*, championship.name AS champ_name
        FROM era JOIN championship ON era.championship_id = championship.id
        ORDER BY championship.name, era.name
    """).fetchall()
    cycles = db.execute("SELECT * FROM cycle ORDER BY id").fetchall()
    return render_template("seasons.html", seasons=rows, eras=eras,
                           cycles=cycles, rules=season_rules())


@app.route("/seasons/add", methods=["POST"])
def add_season():
    era_id = request.form.get("era_id", type=int)
    cycle_id = request.form.get("cycle_id", type=int)
    season_number = request.form.get("season_number", type=int)
    extra_rules = request.form.get("extra_rules", "").strip() or None
    spec_kg = request.form.get("spec_kg", type=int)
    spec_hp = request.form.get("spec_hp", type=int)
    spec_engine = request.form.get("spec_engine", "").strip() or None
    start_quarter = request.form.get("start_quarter", 1, type=int)
    end_quarter = request.form.get("end_quarter", 4, type=int)
    end_cycle_id = request.form.get("end_cycle_id", type=int) or None
    if not era_id or not cycle_id or season_number is None:
        flash("Era, cycle, and season number are required.")
        return redirect(url_for("list_seasons"))
    db = get_flask_db()
    db.execute(
        "INSERT INTO season (era_id, cycle_id, season_number, extra_rules, "
        "spec_kg, spec_hp, spec_engine, start_quarter, end_quarter, end_cycle_id) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (era_id, cycle_id, season_number, extra_rules, spec_kg, spec_hp,
         spec_engine, start_quarter, end_quarter, end_cycle_id),
    )
    new_id = db.execute("SELECT last_insert_rowid() AS id").fetchone()["id"]

    # The form posts the toggles it was shown, already pre-filled from the
    # previous season. If it posted none at all - an older form, or a season
    # created before any rules existed - fall back to inheriting directly.
    if request.form.get("rules_present"):
        save_season_rule_states(new_id, request.form)
    else:
        inherit_season_rules(new_id, era_id)
    db.commit()
    flash(f"Season #{season_number} created.")
    return redirect(url_for("list_seasons"))


@app.route("/seasons/<int:sid>/edit", methods=["GET", "POST"])
def edit_season(sid):
    db = get_flask_db()
    if request.method == "POST":
        era_id = request.form.get("era_id", type=int)
        cycle_id = request.form.get("cycle_id", type=int)
        season_number = request.form.get("season_number", type=int)
        extra_rules = request.form.get("extra_rules", "").strip() or None
        spec_kg = request.form.get("spec_kg", type=int)
        spec_hp = request.form.get("spec_hp", type=int)
        spec_engine = request.form.get("spec_engine", "").strip() or None
        start_quarter = request.form.get("start_quarter", 1, type=int)
        end_quarter = request.form.get("end_quarter", 4, type=int)
        end_cycle_id = request.form.get("end_cycle_id", type=int) or None
        db.execute(
            "UPDATE season SET era_id=?, cycle_id=?, season_number=?, extra_rules=?, "
            "spec_kg=?, spec_hp=?, spec_engine=?, start_quarter=?, end_quarter=?, "
            "end_cycle_id=? WHERE id=?",
            (era_id, cycle_id, season_number, extra_rules, spec_kg, spec_hp,
             spec_engine, start_quarter, end_quarter, end_cycle_id, sid),
        )
        save_season_rule_states(sid, request.form)
        db.commit()
        flash("Season updated.")
        return redirect(url_for("list_seasons"))
    row = db.execute("SELECT * FROM season WHERE id = ?", (sid,)).fetchone()
    if row is None:
        flash("Season not found.")
        return redirect(url_for("list_seasons"))
    eras = db.execute("""
        SELECT era.*, championship.name AS champ_name
        FROM era JOIN championship ON era.championship_id = championship.id
        ORDER BY championship.name, era.name
    """).fetchall()
    cycles = db.execute("SELECT * FROM cycle ORDER BY id").fetchall()
    states = season_rule_states(sid)
    # Archived rules stay visible on a season that actually used one.
    shown = list(season_rules())
    shown += [r for r in season_rules(include_archived=True)
              if r["is_archived"] and states.get(r["id"])]
    return render_template("edit_season.html", season=row, eras=eras,
                           cycles=cycles, rules=shown, rule_states=states)


@app.route("/seasons/<int:sid>/delete", methods=["POST"])
def delete_season(sid):
    return _safe_delete("season", "id", sid, "list_seasons")


@app.route("/seasons/<int:sid>")
def season_detail(sid):
    """Season hub: races timeline, per-race result widgets, interval standings."""
    db = get_flask_db()
    season = db.execute("""
        SELECT season.*, era.name AS era_name, cycle.name AS cycle_name,
               ec.name AS end_cycle_name,
               championship.name AS champ_name, championship.tier AS champ_tier,
               championship.id AS champ_id
        FROM season
        JOIN era   ON season.era_id  = era.id
        JOIN cycle ON season.cycle_id = cycle.id
        LEFT JOIN cycle ec ON season.end_cycle_id = ec.id
        JOIN championship ON era.championship_id = championship.id
        WHERE season.id = ?
    """, (sid,)).fetchone()
    if season is None:
        flash("Season not found.")
        return redirect(url_for("list_seasons"))

    races = db.execute("""
        SELECT race.*, circuit.name AS circuit_name
        FROM race JOIN circuit ON race.circuit_id = circuit.id
        WHERE race.season_id = ?
        ORDER BY race.round_number
    """, (sid,)).fetchall()

    results_by_race = {}
    for r in db.execute("""
        SELECT rr.*, driver.full_name AS driver_name, te.team_name, te.color_primary
        FROM race_result rr
        JOIN driver ON rr.driver_id = driver.id
        JOIN team_entry te ON rr.team_entry_id = te.id
        JOIN race ON rr.race_id = race.id
        WHERE race.season_id = ?
        ORDER BY (rr.finish_position IS NULL), rr.finish_position
    """, (sid,)).fetchall():
        results_by_race.setdefault(r["race_id"], []).append(r)

    standings = {}
    for label, frac in [("q1", 0.25), ("half", 0.5), ("q3", 0.75), ("full", 1.0)]:
        d, t, used, total = compute_standings(sid, frac)
        standings[label] = {"drivers": d, "teams": t, "used": used, "total": total}

    teams = db.execute("""
        SELECT te.*, franchise.original_name AS franchise_name,
               manufacturer.name AS manufacturer_name
        FROM team_entry te
        JOIN franchise ON te.franchise_id = franchise.id
        JOIN manufacturer ON te.manufacturer_id = manufacturer.id
        WHERE te.season_id = ?
        ORDER BY te.team_name
    """, (sid,)).fetchall()

    # Confirmation checkpoint, not a copy step: open appointments already
    # carry forward on their own, so nothing here duplicates anything. The
    # panel exists so a CEO who should have left gets noticed.
    staff_in_post = {}
    for t in teams:
        staff_in_post[t["franchise_id"]] = franchise_appointments(
            t["franchise_id"], open_only=True)

    states = season_rule_states(sid)
    active_rules = [r for r in season_rules(include_archived=True)
                    if states.get(r["id"])]

    return render_template("season_detail.html", season=season, races=races,
                           results_by_race=results_by_race, standings=standings,
                           teams=teams, staff_in_post=staff_in_post,
                           active_rules=active_rules)


@app.route("/seasons/<int:sid>/end", methods=["POST"])
def end_season(sid):
    """Trigger end-of-season processing."""
    result = process_season_end(sid)
    if "error" in result:
        flash(f"Error: {result['error']}")
    else:
        for evt in result["events"]:
            flash(evt)
    return redirect(url_for("list_seasons"))


# ===========================================================================
#  CIRCUITS
# ===========================================================================

@app.route("/circuits")
def list_circuits():
    db = get_flask_db()
    rows = db.execute("""
        SELECT circuit.*, driver.full_name AS record_holder,
               cycle.name AS record_cycle_name
        FROM circuit
        LEFT JOIN driver ON circuit.lap_record_driver_id = driver.id
        LEFT JOIN cycle ON circuit.lap_record_cycle_id = cycle.id
        ORDER BY circuit.name
    """).fetchall()
    drivers = db.execute("SELECT id, full_name FROM driver ORDER BY full_name").fetchall()
    return render_template(
        "circuits.html", circuits=rows, drivers=drivers,
        cycles=db.execute("SELECT * FROM cycle ORDER BY id").fetchall())


@app.route("/circuits/add", methods=["POST"])
def add_circuit():
    name = request.form.get("name", "").strip()
    if not name:
        flash("Circuit name is required.")
        return redirect(url_for("list_circuits"))
    db = get_flask_db()
    layout = save_upload(request.files.get("layout_image"), "circuit")
    db.execute(
        "INSERT INTO circuit (name, length_km, circuit_type, pitlane_type, "
        "complexity_score, difficulty_score, lap_record_time, lap_record_driver_id, "
        "rating, layout_image, lap_record_cycle_id, lap_record_quarter) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            name,
            request.form.get("length_km", type=float),
            request.form.get("circuit_type", "").strip() or None,
            request.form.get("pitlane_type", "").strip() or None,
            request.form.get("complexity_score", type=int),
            request.form.get("difficulty_score", type=int),
            request.form.get("lap_record_time", "").strip() or None,
            request.form.get("lap_record_driver_id", type=int) or None,
            request.form.get("rating", type=float),
            layout,
            request.form.get("lap_record_cycle_id", type=int) or None,
            request.form.get("lap_record_quarter", type=int) or None,
        ),
    )
    db.commit()
    flash(f"Circuit '{name}' created.")
    return redirect(url_for("list_circuits"))


@app.route("/circuits/<int:cid>/edit", methods=["GET", "POST"])
def edit_circuit(cid):
    db = get_flask_db()
    if request.method == "POST":
        existing = db.execute("SELECT layout_image FROM circuit WHERE id = ?", (cid,)).fetchone()
        layout = existing["layout_image"] if existing else None
        new_img = save_upload(request.files.get("layout_image"), "circuit")
        if new_img:
            delete_upload(layout)
            layout = new_img
        elif request.form.get("remove_layout"):
            delete_upload(layout)
            layout = None
        db.execute(
            "UPDATE circuit SET name=?, length_km=?, circuit_type=?, pitlane_type=?, "
            "complexity_score=?, difficulty_score=?, lap_record_time=?, "
            "lap_record_driver_id=?, rating=?, layout_image=?, "
            "lap_record_cycle_id=?, lap_record_quarter=? WHERE id=?",
            (
                request.form.get("name", "").strip(),
                request.form.get("length_km", type=float),
                request.form.get("circuit_type", "").strip() or None,
                request.form.get("pitlane_type", "").strip() or None,
                request.form.get("complexity_score", type=int),
                request.form.get("difficulty_score", type=int),
                request.form.get("lap_record_time", "").strip() or None,
                request.form.get("lap_record_driver_id", type=int) or None,
                request.form.get("rating", type=float),
                layout,
                request.form.get("lap_record_cycle_id", type=int) or None,
                request.form.get("lap_record_quarter", type=int) or None,
                cid,
            ),
        )
        db.commit()
        flash("Circuit updated.")
        return redirect(url_for("list_circuits"))
    row = db.execute("SELECT * FROM circuit WHERE id = ?", (cid,)).fetchone()
    if row is None:
        flash("Circuit not found.")
        return redirect(url_for("list_circuits"))
    drivers = db.execute("SELECT id, full_name FROM driver ORDER BY full_name").fetchall()
    return render_template(
        "edit_circuit.html", circuit=row, drivers=drivers,
        cycles=db.execute("SELECT * FROM cycle ORDER BY id").fetchall())


@app.route("/circuits/<int:cid>/delete", methods=["POST"])
def delete_circuit(cid):
    return _safe_delete("circuit", "id", cid, "list_circuits")


# ===========================================================================
#  DRIVERS
# ===========================================================================

def _number_conflicts():
    """Driver ids whose race number collides with another driver's in the
    same season.  Returns {driver_id: set(conflicting numbers)}."""
    db = get_flask_db()
    rows = db.execute("""
        SELECT c.driver_id, te.season_id,
               COALESCE(c.race_number, d.preferred_number) AS num
        FROM contract c
        JOIN team_entry te ON c.team_entry_id = te.id
        JOIN driver d ON c.driver_id = d.id
    """).fetchall()
    by_slot = {}
    for r in rows:
        if r["num"] is None:
            continue
        by_slot.setdefault((r["season_id"], r["num"]), set()).add(r["driver_id"])
    conflicts = {}
    for (season_id, num), driver_ids in by_slot.items():
        if len(driver_ids) > 1:
            for did in driver_ids:
                conflicts.setdefault(did, set()).add(num)
    return conflicts


@app.route("/drivers")
def list_drivers():
    db = get_flask_db()
    sort = request.args.get("sort", "custom")
    order = {
        "custom": "id",
        "name":   "full_name COLLATE NOCASE",
        "nat":    "nationality IS NULL, nationality COLLATE NOCASE, full_name",
        "number": "preferred_number IS NULL, preferred_number, full_name",
    }.get(sort, "id")
    rows = db.execute(f"SELECT * FROM driver ORDER BY {order}").fetchall()

    groups = None
    if sort == "champs":
        grouped_rows = db.execute("""
            SELECT DISTINCT championship.name AS champ_name, driver.*
            FROM driver
            JOIN contract ON contract.driver_id = driver.id
            JOIN team_entry ON contract.team_entry_id = team_entry.id
            JOIN season ON team_entry.season_id = season.id
            JOIN era ON season.era_id = era.id
            JOIN championship ON era.championship_id = championship.id
            ORDER BY championship.name, driver.full_name
        """).fetchall()
        groups = {}
        seen = set()
        for r in grouped_rows:
            groups.setdefault(r["champ_name"], []).append(r)
            seen.add(r["id"])
        unassigned = [d for d in rows if d["id"] not in seen]
        if unassigned:
            groups["No championship entered"] = unassigned

    return render_template("drivers.html", drivers=rows, sort=sort,
                           groups=groups, conflicts=_number_conflicts())


@app.route("/drivers/add", methods=["POST"])
def add_driver():
    name = request.form.get("full_name", "").strip()
    if not name:
        flash("Driver name is required.")
        return redirect(url_for("list_drivers"))
    db = get_flask_db()
    db.execute(
        "INSERT INTO driver (full_name, nationality, base_value, preferred_number, status) "
        "VALUES (?, ?, ?, ?, ?)",
        (
            name,
            request.form.get("nationality", "").strip() or None,
            request.form.get("base_value", DRIVER_MIN_VALUE, type=float),
            request.form.get("preferred_number", type=int),
            request.form.get("status", "active"),
        ),
    )
    db.commit()
    flash(f"Driver '{name}' added.")
    return redirect(url_for("list_drivers"))


@app.route("/drivers/<int:did>")
def driver_profile(did):
    db = get_flask_db()
    driver = db.execute("SELECT * FROM driver WHERE id = ?", (did,)).fetchone()
    if driver is None:
        flash("Driver not found.")
        return redirect(url_for("list_drivers"))

    career = db.execute("""
        SELECT c.*, te.team_name, te.color_primary, te.id AS te_id,
               season.season_number, season.id AS season_id, season.is_completed,
               cycle.name AS cycle_name, championship.name AS champ_name,
               championship.tier AS champ_tier
        FROM contract c
        JOIN team_entry te ON c.team_entry_id = te.id
        JOIN season ON te.season_id = season.id
        JOIN cycle ON season.cycle_id = cycle.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        WHERE c.driver_id = ?
        ORDER BY cycle.id, season.season_number
    """, (did,)).fetchall()

    season_stats = {}
    for r in db.execute("""
        SELECT race.season_id,
               COUNT(*) AS races,
               SUM(CASE WHEN rr.finish_position = 1 AND rr.status = 'classified' THEN 1 ELSE 0 END) AS wins,
               SUM(CASE WHEN rr.finish_position <= 3 AND rr.status = 'classified' THEN 1 ELSE 0 END) AS podiums,
               SUM(CASE WHEN rr.status = 'DNF' THEN 1 ELSE 0 END) AS dnfs,
               SUM(rr.slp_gained) AS slp
        FROM race_result rr
        JOIN race ON rr.race_id = race.id
        WHERE rr.driver_id = ?
        GROUP BY race.season_id
    """, (did,)).fetchall():
        season_stats[r["season_id"]] = r

    # Number timeline: everyone who has used this driver's preferred number.
    number_history = []
    if driver["preferred_number"] is not None:
        number_history = db.execute("""
            SELECT d.full_name AS driver_name, d.id AS driver_id,
                   te.team_name, season.season_number, cycle.name AS cycle_name,
                   championship.name AS champ_name
            FROM contract c
            JOIN driver d ON c.driver_id = d.id
            JOIN team_entry te ON c.team_entry_id = te.id
            JOIN season ON te.season_id = season.id
            JOIN cycle ON season.cycle_id = cycle.id
            JOIN era ON season.era_id = era.id
            JOIN championship ON era.championship_id = championship.id
            WHERE COALESCE(c.race_number, d.preferred_number) = ?
            ORDER BY cycle.id, season.season_number
        """, (driver["preferred_number"],)).fetchall()

    return render_template("driver_profile.html", driver=driver, career=career,
                           season_stats=season_stats, number_history=number_history,
                           conflicts=_number_conflicts().get(did, set()))


@app.route("/drivers/<int:did>/edit", methods=["GET", "POST"])
def edit_driver(did):
    db = get_flask_db()
    if request.method == "POST":
        db.execute(
            "UPDATE driver SET full_name=?, nationality=?, base_value=?, slp_tier=?, "
            "preferred_number=?, status=? WHERE id=?",
            (
                request.form.get("full_name", "").strip(),
                request.form.get("nationality", "").strip() or None,
                request.form.get("base_value", DRIVER_MIN_VALUE, type=float),
                request.form.get("slp_tier", "").strip() or None,
                request.form.get("preferred_number", type=int),
                request.form.get("status", "active"),
                did,
            ),
        )
        db.commit()
        flash("Driver updated.")
        return redirect(url_for("list_drivers"))
    row = db.execute("SELECT * FROM driver WHERE id = ?", (did,)).fetchone()
    if row is None:
        flash("Driver not found.")
        return redirect(url_for("list_drivers"))
    return render_template("edit_driver.html", driver=row)


@app.route("/drivers/<int:did>/delete", methods=["POST"])
def delete_driver(did):
    return _safe_delete("driver", "id", did, "list_drivers")


# ===========================================================================
#  STAFF  (CEOs, engineers and custom roles)
# ===========================================================================

def _clamp_experience(value):
    """Experience is a manual 1-10 rating. Keep it in range whatever is posted."""
    if value is None:
        return None
    return max(1, min(10, value))


def _staff_role_from_form():
    """Role dropdown + custom text, the same pattern contracts use."""
    role_sel = request.form.get("role_select", "").strip()
    if role_sel == "__custom":
        return request.form.get("role_custom", "").strip() or None
    return role_sel or None


def _appointment_form_values(form):
    """Everything the appointment forms post, parsed but not yet judged."""
    end_cycle = form.get("end_cycle_id", type=int) or None
    return {
        "franchise_id":   form.get("franchise_id", type=int),
        "role_select":    (form.get("role_select") or "").strip(),
        "role_custom":    (form.get("role_custom") or "").strip(),
        "start_cycle_id": form.get("start_cycle_id", type=int) or None,
        "start_quarter":  form.get("start_quarter", type=int),
        "end_cycle_id":   end_cycle,
        # A quarter with no end cycle would be a dangling half-date.
        "end_quarter":    form.get("end_quarter", type=int) if end_cycle else None,
    }


def _validate_appointment(v):
    """Return a message naming the bad field, or None when the dates hold.

    A missing END stays legal: an open appointment is what carries staff
    into every future season with nothing to re-enter. Only a missing
    START is rejected. Positions compare as (cycle order, quarter), the
    same pairing ranges_overlap uses - cycles order by cycle.id."""
    if not v["franchise_id"]:
        return "Pick a team for the appointment."
    if not v["start_cycle_id"]:
        return "Start cycle is required."
    if v["start_quarter"] not in QUARTERS:
        return "Start quarter must be Q1-Q4."
    if v["end_cycle_id"]:
        if v["end_quarter"] not in QUARTERS:
            return "End quarter must be Q1-Q4."
        if ((v["end_cycle_id"], v["end_quarter"])
                < (v["start_cycle_id"], v["start_quarter"])):
            return "The appointment cannot end before it starts."
    return None


def _appointment_rows(staff_id):
    """A staff member's posts, oldest first, with cycle names resolved."""
    db = get_flask_db()
    return db.execute("""
        SELECT a.*, f.original_name AS franchise_name,
               sc.name AS start_cycle_name, ec.name AS end_cycle_name
        FROM appointment a
        JOIN franchise f ON a.franchise_id = f.id
        LEFT JOIN cycle sc ON a.start_cycle_id = sc.id
        LEFT JOIN cycle ec ON a.end_cycle_id = ec.id
        WHERE a.staff_id = ?
        ORDER BY a.start_cycle_id, a.start_quarter
    """, (staff_id,)).fetchall()


def franchise_appointments(franchise_ids, open_only=False):
    """Appointments at one or more franchises, with staff and cycle names.

    Ordered so current posts read first, then most recent history."""
    ids = [franchise_ids] if isinstance(franchise_ids, int) else list(franchise_ids)
    if not ids:
        return []
    db = get_flask_db()
    marks = ",".join("?" * len(ids))
    clause = "AND a.end_cycle_id IS NULL" if open_only else ""
    return db.execute(f"""
        SELECT a.*, s.full_name, s.role AS staff_role, s.status AS staff_status,
               s.nationality, s.prestige_override,
               f.original_name AS franchise_name,
               sc.name AS start_cycle_name, ec.name AS end_cycle_name
        FROM appointment a
        JOIN staff s ON a.staff_id = s.id
        JOIN franchise f ON a.franchise_id = f.id
        LEFT JOIN cycle sc ON a.start_cycle_id = sc.id
        LEFT JOIN cycle ec ON a.end_cycle_id = ec.id
        WHERE a.franchise_id IN ({marks}) {clause}
        ORDER BY (a.end_cycle_id IS NOT NULL), a.start_cycle_id DESC,
                 a.start_quarter DESC
    """, ids).fetchall()


def franchise_lineage_ids(fid):
    """Every franchise id in one lineage: ancestors, self and descendants."""
    db = get_flask_db()
    ids = {fid}

    node = fid
    while True:
        row = db.execute(
            "SELECT parent_franchise_id FROM franchise WHERE id = ?", (node,)
        ).fetchone()
        parent = row["parent_franchise_id"] if row else None
        if parent is None or parent in ids:
            break
        ids.add(parent)
        node = parent

    frontier = [fid]
    while frontier:
        marks = ",".join("?" * len(frontier))
        kids = [r["id"] for r in db.execute(
            f"SELECT id FROM franchise WHERE parent_franchise_id IN ({marks})",
            frontier).fetchall()]
        kids = [k for k in kids if k not in ids]
        ids.update(kids)
        frontier = kids

    return sorted(ids)


@app.route("/staff")
def list_staff():
    db = get_flask_db()
    sort = request.args.get("sort", "custom")
    order = {
        "custom": "id",
        "name":   "full_name COLLATE NOCASE",
        "nat":    "nationality IS NULL, nationality COLLATE NOCASE, full_name",
        "exp":    "experience_rating IS NULL, experience_rating DESC, full_name",
        "role":   "role COLLATE NOCASE, full_name",
    }.get(sort, "id")

    role_filter = request.args.get("role", "")
    status_filter = request.args.get("status", "")
    where, params = [], []
    if role_filter:
        where.append("role = ?")
        params.append(role_filter)
    if status_filter:
        where.append("status = ?")
        params.append(status_filter)
    clause = ("WHERE " + " AND ".join(where)) if where else ""

    rows = db.execute(
        f"SELECT * FROM staff {clause} ORDER BY {order}", params
    ).fetchall()

    # Current post + prestige per person, resolved once for the table.
    meta = {}
    for s in rows:
        label, color, overridden = staff_tier(s)
        current = db.execute("""
            SELECT f.original_name AS franchise_name, f.id AS franchise_id, a.role
            FROM appointment a
            JOIN franchise f ON a.franchise_id = f.id
            WHERE a.staff_id = ? AND a.end_cycle_id IS NULL
            ORDER BY a.start_cycle_id DESC, a.start_quarter DESC
        """, (s["id"],)).fetchone()
        meta[s["id"]] = {
            "tier": label, "color": color, "overridden": overridden,
            "score": staff_prestige(s["id"]), "current": current,
        }

    roles = [r["role"] for r in db.execute(
        "SELECT DISTINCT role FROM staff ORDER BY role COLLATE NOCASE").fetchall()]

    return render_template("staff.html", staff=rows, meta=meta, sort=sort,
                           roles=roles, role_filter=role_filter,
                           status_filter=status_filter,
                           franchises=db.execute(
                               "SELECT * FROM franchise ORDER BY original_name"
                           ).fetchall())


@app.route("/staff/add", methods=["POST"])
def add_staff():
    name = request.form.get("full_name", "").strip()
    if not name:
        flash("Staff name is required.")
        return redirect(url_for("list_staff"))
    db = get_flask_db()
    db.execute(
        "INSERT INTO staff (full_name, role, nationality, experience_rating, "
        "achievements, founded_franchise_id, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            name,
            _staff_role_from_form() or "engineer",
            request.form.get("nationality", "").strip() or None,
            _clamp_experience(request.form.get("experience_rating", type=int)),
            request.form.get("achievements", "").strip() or None,
            request.form.get("founded_franchise_id", type=int) or None,
            request.form.get("status", "active"),
        ),
    )
    db.commit()
    flash(f"Staff member '{name}' added.")
    return redirect(url_for("list_staff"))


@app.route("/staff/<int:sid>")
def staff_profile(sid):
    return _staff_profile_page(sid)


def _staff_profile_page(sid, appt_form=None, status=200):
    """Render a staff profile. appt_form carries back a rejected add so the
    user gets their input returned rather than discarded."""
    db = get_flask_db()
    person = db.execute("SELECT * FROM staff WHERE id = ?", (sid,)).fetchone()
    if person is None:
        flash("Staff member not found.")
        return redirect(url_for("list_staff"))

    label, color, overridden = staff_tier(person)
    founded = None
    if person["founded_franchise_id"]:
        founded = db.execute(
            "SELECT * FROM franchise WHERE id = ?", (person["founded_franchise_id"],)
        ).fetchone()

    # Seasons the posts cover, with the results that earned the prestige.
    covered = []
    for appt, s in staff_season_entries(sid):
        te = db.execute("""
            SELECT te.team_name, te.id AS te_id, cycle.name AS cycle_name,
                   championship.name AS champ_name, championship.tier AS champ_tier,
                   season.season_number, season.is_completed
            FROM team_entry te
            JOIN season ON te.season_id = season.id
            JOIN cycle ON season.cycle_id = cycle.id
            JOIN era ON season.era_id = era.id
            JOIN championship ON era.championship_id = championship.id
            WHERE te.id = ?
        """, (s["te_id"],)).fetchone()
        if te is None:
            continue
        stats = team_entry_stats(s["te_id"])
        wcc, wdc = team_entry_titles(s["te_id"], s["id"])
        covered.append({
            "entry": te, "stats": stats, "wcc": wcc, "wdc": wdc,
            "role": appt["role"] or person["role"],
        })
    covered.sort(key=lambda c: (c["entry"]["cycle_name"],
                                c["entry"]["season_number"]))

    return render_template(
        "staff_profile.html", person=person, appointments=_appointment_rows(sid),
        covered=covered, tier_label=label, tier_color=color,
        tier_overridden=overridden, score=staff_prestige(sid), founded=founded,
        record=staff_record(sid), appt_form=appt_form,
        franchises=db.execute(
            "SELECT * FROM franchise ORDER BY original_name").fetchall(),
        cycles=db.execute("SELECT * FROM cycle ORDER BY id").fetchall(),
    ), status


@app.route("/staff/<int:sid>/edit", methods=["GET", "POST"])
def edit_staff(sid):
    db = get_flask_db()
    if request.method == "POST":
        override = request.form.get("prestige_override", "").strip()
        db.execute(
            "UPDATE staff SET full_name=?, role=?, nationality=?, "
            "experience_rating=?, achievements=?, founded_franchise_id=?, "
            "prestige_override=?, status=? WHERE id=?",
            (
                request.form.get("full_name", "").strip(),
                _staff_role_from_form() or "engineer",
                request.form.get("nationality", "").strip() or None,
                _clamp_experience(request.form.get("experience_rating", type=int)),
                request.form.get("achievements", "").strip() or None,
                request.form.get("founded_franchise_id", type=int) or None,
                override or None,
                request.form.get("status", "active"),
                sid,
            ),
        )
        db.commit()
        flash("Staff member updated.")
        return redirect(url_for("staff_profile", sid=sid))

    row = db.execute("SELECT * FROM staff WHERE id = ?", (sid,)).fetchone()
    if row is None:
        flash("Staff member not found.")
        return redirect(url_for("list_staff"))
    return render_template(
        "edit_staff.html", person=row,
        tiers=list(enumerate(staff_tier_names(), start=1)),
        franchises=db.execute(
            "SELECT * FROM franchise ORDER BY original_name").fetchall(),
    )


@app.route("/staff/<int:sid>/delete", methods=["POST"])
def delete_staff(sid):
    return _safe_delete("staff", "id", sid, "list_staff")


# ---------------------------------------------------------------------------
#  Appointments — a staff member's spell at one franchise
# ---------------------------------------------------------------------------

@app.route("/staff/<int:sid>/appointments/add", methods=["POST"])
def add_appointment(sid):
    db = get_flask_db()
    values = _appointment_form_values(request.form)
    error = _validate_appointment(values)
    if error:
        flash(error)
        # Hand the input back with the panel open, rather than dropping it.
        return _staff_profile_page(sid, appt_form=values, status=400)
    db.execute(
        "INSERT INTO appointment (staff_id, franchise_id, role, start_cycle_id, "
        "start_quarter, end_cycle_id, end_quarter) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            sid, values["franchise_id"],
            _staff_role_from_form(),
            values["start_cycle_id"],
            values["start_quarter"],
            values["end_cycle_id"],
            values["end_quarter"],
        ),
    )
    db.commit()
    flash("Appointment added.")
    return redirect(url_for("staff_profile", sid=sid))


@app.route("/appointments/<int:aid>/edit", methods=["GET", "POST"])
def edit_appointment(aid):
    db = get_flask_db()
    appt = db.execute("SELECT * FROM appointment WHERE id = ?", (aid,)).fetchone()
    if appt is None:
        flash("Appointment not found.")
        return redirect(url_for("list_staff"))

    if request.method == "POST":
        values = _appointment_form_values(request.form)
        error = _validate_appointment(values)
        if error:
            flash(error)
            # Re-render with what was typed, not with what is stored.
            kept = dict(appt)
            kept.update({k: values[k] for k in
                         ("franchise_id", "start_cycle_id", "start_quarter",
                          "end_cycle_id", "end_quarter")})
            kept["role"] = _staff_role_from_form()
            return render_template(
                "edit_appointment.html", appt=kept,
                person=db.execute("SELECT * FROM staff WHERE id = ?",
                                  (appt["staff_id"],)).fetchone(),
                franchises=db.execute(
                    "SELECT * FROM franchise ORDER BY original_name").fetchall(),
                cycles=db.execute("SELECT * FROM cycle ORDER BY id").fetchall(),
            ), 400
        db.execute(
            "UPDATE appointment SET franchise_id=?, role=?, start_cycle_id=?, "
            "start_quarter=?, end_cycle_id=?, end_quarter=? WHERE id=?",
            (
                values["franchise_id"],
                _staff_role_from_form(),
                values["start_cycle_id"],
                values["start_quarter"],
                values["end_cycle_id"],
                values["end_quarter"],
                aid,
            ),
        )
        db.commit()
        flash("Appointment updated.")
        return redirect(url_for("staff_profile", sid=appt["staff_id"]))

    return render_template(
        "edit_appointment.html", appt=appt,
        person=db.execute("SELECT * FROM staff WHERE id = ?",
                          (appt["staff_id"],)).fetchone(),
        franchises=db.execute(
            "SELECT * FROM franchise ORDER BY original_name").fetchall(),
        cycles=db.execute("SELECT * FROM cycle ORDER BY id").fetchall(),
    )


@app.route("/appointments/<int:aid>/end", methods=["POST"])
def end_appointment(aid):
    """Close an open post. Mirrors terminating a sponsorship."""
    db = get_flask_db()
    appt = db.execute("SELECT * FROM appointment WHERE id = ?", (aid,)).fetchone()
    if appt is None:
        flash("Appointment not found.")
        return redirect(url_for("list_staff"))
    end_cycle = request.form.get("end_cycle_id", type=int)
    if not end_cycle:
        flash("Pick the cycle the post ended in.")
        return redirect(url_for("staff_profile", sid=appt["staff_id"]))
    end_quarter = request.form.get("end_quarter", 4, type=int)
    if end_quarter not in QUARTERS:
        flash("End quarter must be Q1-Q4.")
        return redirect(url_for("staff_profile", sid=appt["staff_id"]))
    if appt["start_cycle_id"] and ((end_cycle, end_quarter)
                                   < (appt["start_cycle_id"],
                                      appt["start_quarter"] or 1)):
        flash("The appointment cannot end before it starts.")
        return redirect(url_for("staff_profile", sid=appt["staff_id"]))
    db.execute(
        "UPDATE appointment SET end_cycle_id = ?, end_quarter = ? WHERE id = ?",
        (end_cycle, end_quarter, aid),
    )
    db.commit()
    flash("Appointment ended.")
    return redirect(url_for("staff_profile", sid=appt["staff_id"]))


@app.route("/appointments/<int:aid>/delete", methods=["POST"])
def delete_appointment(aid):
    db = get_flask_db()
    appt = db.execute("SELECT staff_id FROM appointment WHERE id = ?", (aid,)).fetchone()
    target = appt["staff_id"] if appt else None
    db.execute("DELETE FROM appointment WHERE id = ?", (aid,))
    db.commit()
    flash("Appointment removed.")
    if target:
        return redirect(url_for("staff_profile", sid=target))
    return redirect(url_for("list_staff"))


# ===========================================================================
#  FRANCHISES
# ===========================================================================

@app.route("/franchises")
def list_franchises():
    db = get_flask_db()
    rows = db.execute("""
        SELECT f.*, pf.original_name AS parent_name,
               (SELECT COUNT(*) FROM team_entry WHERE team_entry.franchise_id = f.id) AS entries
        FROM franchise f
        LEFT JOIN franchise pf ON f.parent_franchise_id = pf.id
        ORDER BY f.original_name
    """).fetchall()
    return render_template("franchises.html", franchises=rows)


@app.route("/franchises/add", methods=["POST"])
def add_franchise():
    name = request.form.get("original_name", "").strip()
    if not name:
        flash("Franchise name is required.")
        return redirect(url_for("list_franchises"))
    parent_id = request.form.get("parent_franchise_id", type=int) or None
    db = get_flask_db()
    db.execute(
        "INSERT INTO franchise (original_name, parent_franchise_id, status, "
        "country) VALUES (?, ?, ?, ?)",
        (name, parent_id, request.form.get("status", "active"),
         request.form.get("country", "").strip() or None),
    )
    db.commit()
    flash(f"Franchise '{name}' created.")
    return redirect(url_for("list_franchises"))


@app.route("/franchises/<int:fid>")
def franchise_profile(fid):
    db = get_flask_db()
    franchise = db.execute("""
        SELECT f.*, pf.original_name AS parent_name
        FROM franchise f
        LEFT JOIN franchise pf ON f.parent_franchise_id = pf.id
        WHERE f.id = ?
    """, (fid,)).fetchone()
    if franchise is None:
        flash("Franchise not found.")
        return redirect(url_for("list_franchises"))

    timeline = db.execute("""
        SELECT te.*, season.season_number, season.is_completed,
               cycle.name AS cycle_name, cycle.id AS cycle_order,
               championship.name AS champ_name, championship.tier AS champ_tier,
               manufacturer.name AS manufacturer_name,
               (SELECT COUNT(*) FROM race_result rr JOIN race r ON rr.race_id = r.id
                WHERE rr.team_entry_id = te.id AND rr.finish_position = 1
                  AND rr.status = 'classified')                       AS wins,
               (SELECT COUNT(*) FROM race_result rr JOIN race r ON rr.race_id = r.id
                WHERE rr.team_entry_id = te.id AND rr.finish_position <= 3
                  AND rr.status = 'classified')                       AS podiums,
               (SELECT GROUP_CONCAT(d.full_name, ', ') FROM contract c
                JOIN driver d ON c.driver_id = d.id
                WHERE c.team_entry_id = te.id)                        AS drivers
        FROM team_entry te
        JOIN season ON te.season_id = season.id
        JOIN cycle ON season.cycle_id = cycle.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        JOIN manufacturer ON te.manufacturer_id = manufacturer.id
        WHERE te.franchise_id = ?
        ORDER BY cycle.id, season.season_number
    """, (fid,)).fetchall()

    children = db.execute(
        "SELECT * FROM franchise WHERE parent_franchise_id = ? ORDER BY original_name",
        (fid,),
    ).fetchall()

    prestige = franchise_prestige(franchise, len(timeline))
    rank_label, rank_color = prestige_rank(prestige)
    staff_timeline = franchise_appointments(franchise_lineage_ids(fid))
    return render_template("franchise_profile.html", franchise=franchise,
                           timeline=timeline, children=children,
                           prestige=prestige, rank_label=rank_label,
                           rank_color=rank_color,
                           staff_timeline=staff_timeline)


@app.route("/franchises/<int:fid>/edit", methods=["GET", "POST"])
def edit_franchise(fid):
    db = get_flask_db()
    if request.method == "POST":
        db.execute(
            "UPDATE franchise SET original_name=?, parent_franchise_id=?, "
            "status=?, country=? WHERE id=?",
            (
                request.form.get("original_name", "").strip(),
                request.form.get("parent_franchise_id", type=int) or None,
                request.form.get("status", "active"),
                request.form.get("country", "").strip() or None,
                fid,
            ),
        )
        db.commit()
        flash("Franchise updated.")
        return redirect(url_for("list_franchises"))
    row = db.execute("SELECT * FROM franchise WHERE id = ?", (fid,)).fetchone()
    if row is None:
        flash("Franchise not found.")
        return redirect(url_for("list_franchises"))
    all_franchises = db.execute(
        "SELECT id, original_name FROM franchise WHERE id != ? ORDER BY original_name",
        (fid,),
    ).fetchall()
    return render_template("edit_franchise.html", franchise=row, franchises=all_franchises)


@app.route("/franchises/<int:fid>/delete", methods=["POST"])
def delete_franchise(fid):
    return _safe_delete("franchise", "id", fid, "list_franchises")


# ===========================================================================
#  MANUFACTURERS
# ===========================================================================

@app.route("/manufacturers")
def list_manufacturers():
    db = get_flask_db()
    rows = db.execute("""
        SELECT manufacturer.*,
               (SELECT COUNT(*) FROM team_entry WHERE team_entry.manufacturer_id = manufacturer.id) AS supplied
        FROM manufacturer ORDER BY name
    """).fetchall()
    return render_template("manufacturers.html", manufacturers=rows)


@app.route("/manufacturers/add", methods=["POST"])
def add_manufacturer():
    name = request.form.get("name", "").strip()
    if not name:
        flash("Manufacturer name is required.")
        return redirect(url_for("list_manufacturers"))
    db = get_flask_db()
    db.execute(
        "INSERT INTO manufacturer (name, base_fee, status) VALUES (?, ?, ?)",
        (
            name,
            request.form.get("base_fee", 0, type=float),
            request.form.get("status", "active"),
        ),
    )
    db.commit()
    flash(f"Manufacturer '{name}' added.")
    return redirect(url_for("list_manufacturers"))


@app.route("/manufacturers/<int:mid>")
def manufacturer_profile(mid):
    db = get_flask_db()
    manufacturer = db.execute(
        "SELECT * FROM manufacturer WHERE id = ?", (mid,)
    ).fetchone()
    if manufacturer is None:
        flash("Manufacturer not found.")
        return redirect(url_for("list_manufacturers"))

    timeline = db.execute("""
        SELECT te.*, season.season_number, season.is_completed,
               cycle.name AS cycle_name,
               championship.name AS champ_name, championship.tier AS champ_tier,
               franchise.original_name AS franchise_name,
               (SELECT COUNT(*) FROM race_result rr JOIN race r ON rr.race_id = r.id
                WHERE rr.team_entry_id = te.id AND rr.finish_position = 1
                  AND rr.status = 'classified')                       AS wins,
               (SELECT COUNT(*) FROM race_result rr JOIN race r ON rr.race_id = r.id
                WHERE rr.team_entry_id = te.id AND rr.finish_position <= 3
                  AND rr.status = 'classified')                       AS podiums
        FROM team_entry te
        JOIN season ON te.season_id = season.id
        JOIN cycle ON season.cycle_id = cycle.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        JOIN franchise ON te.franchise_id = franchise.id
        WHERE te.manufacturer_id = ?
        ORDER BY cycle.id, season.season_number
    """, (mid,)).fetchall()

    prestige = manufacturer_prestige(manufacturer, len(timeline))
    rank_label, rank_color = prestige_rank(prestige)
    return render_template("manufacturer_profile.html", manufacturer=manufacturer,
                           timeline=timeline, prestige=prestige,
                           rank_label=rank_label, rank_color=rank_color)


@app.route("/manufacturers/<int:mid>/edit", methods=["GET", "POST"])
def edit_manufacturer(mid):
    db = get_flask_db()
    if request.method == "POST":
        db.execute(
            "UPDATE manufacturer SET name=?, base_fee=?, status=? WHERE id=?",
            (
                request.form.get("name", "").strip(),
                request.form.get("base_fee", 0, type=float),
                request.form.get("status", "active"),
                mid,
            ),
        )
        db.commit()
        flash("Manufacturer updated.")
        return redirect(url_for("list_manufacturers"))
    row = db.execute("SELECT * FROM manufacturer WHERE id = ?", (mid,)).fetchone()
    if row is None:
        flash("Manufacturer not found.")
        return redirect(url_for("list_manufacturers"))
    return render_template("edit_manufacturer.html", manufacturer=row)


@app.route("/manufacturers/<int:mid>/delete", methods=["POST"])
def delete_manufacturer(mid):
    return _safe_delete("manufacturer", "id", mid, "list_manufacturers")


# ===========================================================================
#  TEAM ENTRIES
# ===========================================================================

@app.route("/teams")
def list_teams():
    db = get_flask_db()
    rows = db.execute("""
        SELECT te.*,
               franchise.original_name AS franchise_name,
               manufacturer.name       AS manufacturer_name,
               season.season_number,
               cycle.name              AS cycle_name,
               championship.name       AS champ_name
        FROM team_entry te
        JOIN franchise    ON te.franchise_id    = franchise.id
        JOIN manufacturer ON te.manufacturer_id = manufacturer.id
        JOIN season       ON te.season_id       = season.id
        JOIN cycle        ON season.cycle_id    = cycle.id
        JOIN era          ON season.era_id      = era.id
        JOIN championship ON era.championship_id = championship.id
        ORDER BY cycle.id DESC, championship.name, te.team_name
    """).fetchall()
    franchises = db.execute("SELECT * FROM franchise ORDER BY original_name").fetchall()
    manufacturers = db.execute("SELECT * FROM manufacturer ORDER BY name").fetchall()
    seasons = db.execute("""
        SELECT season.*, cycle.name AS cycle_name, championship.name AS champ_name
        FROM season
        JOIN cycle ON season.cycle_id = cycle.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        WHERE season.is_completed = 0
        ORDER BY cycle.id DESC, championship.name
    """).fetchall()
    return render_template(
        "teams.html", teams=rows, franchises=franchises,
        manufacturers=manufacturers, seasons=seasons,
    )


@app.route("/teams/add", methods=["POST"])
def add_team():
    team_name = request.form.get("team_name", "").strip()
    franchise_id = request.form.get("franchise_id", type=int)
    season_id = request.form.get("season_id", type=int)
    manufacturer_id = request.form.get("manufacturer_id", type=int)
    budget = request.form.get("current_budget", 0, type=float)
    if not team_name or not franchise_id or not season_id or not manufacturer_id:
        flash("All team entry fields are required.")
        return redirect(url_for("list_teams"))
    db = get_flask_db()
    logo = save_upload(request.files.get("logo_image"), "team")
    try:
        db.execute(
            "INSERT INTO team_entry (franchise_id, season_id, manufacturer_id, team_name, "
            "current_budget, color_primary, color_secondary, color_accent, logo_image) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (franchise_id, season_id, manufacturer_id, team_name, budget,
             request.form.get("color_primary", "").strip() or None,
             request.form.get("color_secondary", "").strip() or None,
             request.form.get("color_accent", "").strip() or None,
             logo),
        )
        db.commit()
        flash(f"Team entry '{team_name}' registered.")
    except sqlite3.IntegrityError:
        delete_upload(logo)
        flash("This franchise already has an entry in the selected season.")
    return redirect(url_for("list_teams"))


@app.route("/teams/<int:tid>")
def team_profile(tid):
    db = get_flask_db()
    team = db.execute("""
        SELECT te.*, franchise.original_name AS franchise_name,
               franchise.id AS fr_id,
               manufacturer.name AS manufacturer_name,
               season.season_number, season.is_completed, season.id AS season_id,
               cycle.name AS cycle_name,
               championship.name AS champ_name, championship.tier AS champ_tier
        FROM team_entry te
        JOIN franchise ON te.franchise_id = franchise.id
        JOIN manufacturer ON te.manufacturer_id = manufacturer.id
        JOIN season ON te.season_id = season.id
        JOIN cycle ON season.cycle_id = cycle.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        WHERE te.id = ?
    """, (tid,)).fetchone()
    if team is None:
        flash("Team entry not found.")
        return redirect(url_for("list_teams"))

    roster = db.execute("""
        SELECT c.*, d.full_name, d.nationality, d.preferred_number, d.status AS driver_status
        FROM contract c JOIN driver d ON c.driver_id = d.id
        WHERE c.team_entry_id = ?
        ORDER BY (c.priority_order IS NULL), c.priority_order
    """, (tid,)).fetchall()

    results = db.execute("""
        SELECT rr.*, d.full_name AS driver_name, race.round_number,
               circuit.name AS circuit_name
        FROM race_result rr
        JOIN driver d ON rr.driver_id = d.id
        JOIN race ON rr.race_id = race.id
        JOIN circuit ON race.circuit_id = circuit.id
        WHERE rr.team_entry_id = ?
        ORDER BY race.round_number, (rr.finish_position IS NULL), rr.finish_position
    """, (tid,)).fetchall()

    # Franchise lineage timeline: every entry of the same franchise.
    franchise_timeline = db.execute("""
        SELECT te.*, season.season_number, cycle.name AS cycle_name,
               championship.name AS champ_name, championship.tier AS champ_tier,
               manufacturer.name AS manufacturer_name,
               (SELECT COUNT(*) FROM race_result rr JOIN race r ON rr.race_id = r.id
                WHERE rr.team_entry_id = te.id AND rr.finish_position = 1
                  AND rr.status = 'classified')  AS wins,
               (SELECT COUNT(*) FROM race_result rr JOIN race r ON rr.race_id = r.id
                WHERE rr.team_entry_id = te.id AND rr.finish_position <= 3
                  AND rr.status = 'classified')  AS podiums,
               (SELECT GROUP_CONCAT(d.full_name, ', ') FROM contract c
                JOIN driver d ON c.driver_id = d.id
                WHERE c.team_entry_id = te.id)   AS drivers
        FROM team_entry te
        JOIN season ON te.season_id = season.id
        JOIN cycle ON season.cycle_id = cycle.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        JOIN manufacturer ON te.manufacturer_id = manufacturer.id
        WHERE te.franchise_id = ?
        ORDER BY cycle.id, season.season_number
    """, (team["fr_id"],)).fetchall()

    loans = db.execute(
        "SELECT * FROM loan WHERE team_entry_id = ? ORDER BY is_paid, id DESC", (tid,)
    ).fetchall()

    sponsors = db.execute("""
        SELECT sponsor.*, d.full_name AS driver_name
        FROM sponsor LEFT JOIN driver d ON sponsor.driver_id = d.id
        WHERE sponsor.team_entry_id = ?
        ORDER BY sponsor.status, CASE sponsor.tier
            WHEN 'Title' THEN 1 WHEN 'Main' THEN 2 WHEN 'Driver' THEN 3 ELSE 4 END
    """, (tid,)).fetchall()
    sponsor_income = sum(
        s["amount_per_season"] for s in sponsors if s["status"] == "active"
    )

    stats = team_entry_stats(tid, team["season_id"])
    drivers = db.execute("""
        SELECT DISTINCT d.id, d.full_name FROM contract c
        JOIN driver d ON c.driver_id = d.id WHERE c.team_entry_id = ?
    """, (tid,)).fetchall()

    all_staff = franchise_appointments(team["fr_id"])
    staff_current = [a for a in all_staff if a["end_cycle_id"] is None]
    staff_past = [a for a in all_staff if a["end_cycle_id"] is not None]

    return render_template("team_profile.html", team=team, roster=roster,
                           results=results, franchise_timeline=franchise_timeline,
                           loans=loans, sponsors=sponsors,
                           sponsor_income=sponsor_income, stats=stats,
                           drivers=drivers, staff_current=staff_current,
                           staff_past=staff_past)


@app.route("/teams/<int:tid>/edit", methods=["GET", "POST"])
def edit_team(tid):
    db = get_flask_db()
    if request.method == "POST":
        existing = db.execute("SELECT logo_image FROM team_entry WHERE id = ?", (tid,)).fetchone()
        logo = existing["logo_image"] if existing else None
        new_logo = save_upload(request.files.get("logo_image"), "team")
        if new_logo:
            delete_upload(logo)
            logo = new_logo
        elif request.form.get("remove_logo"):
            delete_upload(logo)
            logo = None
        db.execute(
            "UPDATE team_entry SET team_name=?, franchise_id=?, manufacturer_id=?, "
            "current_budget=?, strikes=?, color_primary=?, color_secondary=?, "
            "color_accent=?, logo_image=? WHERE id=?",
            (
                request.form.get("team_name", "").strip(),
                request.form.get("franchise_id", type=int),
                request.form.get("manufacturer_id", type=int),
                request.form.get("current_budget", 0, type=float),
                request.form.get("strikes", 0, type=int),
                request.form.get("color_primary", "").strip() or None,
                request.form.get("color_secondary", "").strip() or None,
                request.form.get("color_accent", "").strip() or None,
                logo,
                tid,
            ),
        )
        db.commit()
        flash("Team entry updated.")
        return redirect(url_for("team_profile", tid=tid))
    row = db.execute("SELECT * FROM team_entry WHERE id = ?", (tid,)).fetchone()
    if row is None:
        flash("Team entry not found.")
        return redirect(url_for("list_teams"))
    franchises = db.execute("SELECT * FROM franchise ORDER BY original_name").fetchall()
    manufacturers = db.execute("SELECT * FROM manufacturer ORDER BY name").fetchall()
    return render_template("edit_team.html", team=row, franchises=franchises, manufacturers=manufacturers)


@app.route("/teams/<int:tid>/delete", methods=["POST"])
def delete_team(tid):
    return _safe_delete("team_entry", "id", tid, "list_teams")


# ===========================================================================
#  SPONSORS
# ===========================================================================

@app.route("/teams/<int:tid>/sponsors/add", methods=["POST"])
def add_sponsor(tid):
    db = get_flask_db()
    name = request.form.get("name", "").strip()
    tier = request.form.get("tier", "Main").strip()
    if not name:
        flash("Sponsor name is required.")
        return redirect(url_for("team_profile", tid=tid))
    db.execute(
        "INSERT INTO sponsor (team_entry_id, name, tier, amount_per_season, "
        "duration_years, condition, driver_id, status) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, 'active')",
        (tid, name, tier if tier in SPONSOR_TIERS else "Main",
         request.form.get("amount_per_season", 0, type=float),
         request.form.get("duration_years", 1, type=int),
         request.form.get("condition", "").strip() or None,
         request.form.get("driver_id", type=int) or None),
    )
    db.commit()
    flash(f"Sponsor '{name}' signed.")
    return redirect(url_for("team_profile", tid=tid))


@app.route("/sponsors/<int:sid>/terminate", methods=["POST"])
def terminate_sponsor(sid):
    db = get_flask_db()
    sp = db.execute("SELECT * FROM sponsor WHERE id = ?", (sid,)).fetchone()
    if sp is None:
        flash("Sponsor not found.")
        return redirect(url_for("list_teams"))
    db.execute("UPDATE sponsor SET status = 'terminated' WHERE id = ?", (sid,))
    db.commit()
    flash(f"Sponsorship with '{sp['name']}' terminated.")
    return redirect(url_for("team_profile", tid=sp["team_entry_id"]))


@app.route("/sponsors/<int:sid>/delete", methods=["POST"])
def delete_sponsor(sid):
    db = get_flask_db()
    sp = db.execute("SELECT * FROM sponsor WHERE id = ?", (sid,)).fetchone()
    if sp is None:
        flash("Sponsor not found.")
        return redirect(url_for("list_teams"))
    db.execute("DELETE FROM sponsor WHERE id = ?", (sid,))
    db.commit()
    flash("Sponsor removed.")
    return redirect(url_for("team_profile", tid=sp["team_entry_id"]))


@app.route("/teams/<int:tid>/loan", methods=["POST"])
def team_loan(tid):
    """Take a voluntary loan for a team."""
    amount = request.form.get("amount", 0, type=float)
    msg = take_voluntary_loan(tid, amount)
    flash(msg)
    return redirect(url_for("list_teams"))


# ===========================================================================
#  CONTRACTS
# ===========================================================================

@app.route("/contracts")
def list_contracts():
    db = get_flask_db()
    rows = db.execute("""
        SELECT contract.*,
               driver.full_name   AS driver_name,
               te.team_name       AS team_name,
               season.season_number,
               cycle.name         AS cycle_name
        FROM contract
        JOIN driver     ON contract.driver_id     = driver.id
        JOIN team_entry te ON contract.team_entry_id = te.id
        JOIN season     ON te.season_id            = season.id
        JOIN cycle      ON season.cycle_id         = cycle.id
        ORDER BY cycle.id DESC, te.team_name,
                 (contract.priority_order IS NULL), contract.priority_order
    """).fetchall()
    drivers = db.execute(
        "SELECT id, full_name, preferred_number FROM driver ORDER BY full_name"
    ).fetchall()
    teams = db.execute("""
        SELECT te.id, te.team_name, season.season_number, cycle.name AS cycle_name
        FROM team_entry te
        JOIN season ON te.season_id = season.id
        JOIN cycle ON season.cycle_id = cycle.id
        WHERE season.is_completed = 0
        ORDER BY te.team_name
    """).fetchall()
    return render_template("contracts.html", contracts=rows, drivers=drivers, teams=teams)


def _contract_form_fields():
    """Read role / priority / race number from a contract form.
    Reserve contracts carry no seat priority (NULL)."""
    role_sel = request.form.get("role_select", "").strip()
    if role_sel == "__custom":
        role = request.form.get("role_custom", "").strip() or None
    else:
        role = role_sel or None
    is_reserve = (role or "").lower() == "reserve"
    priority = None if is_reserve else request.form.get("priority_order", type=int)
    race_number = request.form.get("race_number", type=int)
    return role, is_reserve, priority, race_number


@app.route("/contracts/add", methods=["POST"])
def add_contract():
    driver_id = request.form.get("driver_id", type=int)
    team_entry_id = request.form.get("team_entry_id", type=int)
    role, is_reserve, priority_order, race_number = _contract_form_fields()
    salary = request.form.get("salary", 0, type=float)
    duration = request.form.get("duration_years", 1, type=int)

    if not driver_id or not team_entry_id:
        flash("Driver and team are required.")
        return redirect(url_for("list_contracts"))
    if not is_reserve and priority_order not in (1, 2):
        flash("Seat priority (1 or 2) is required for non-reserve roles.")
        return redirect(url_for("list_contracts"))

    db = get_flask_db()
    if race_number is None:
        drv = db.execute(
            "SELECT preferred_number FROM driver WHERE id = ?", (driver_id,)
        ).fetchone()
        race_number = drv["preferred_number"] if drv else None
    try:
        db.execute(
            "INSERT INTO contract (driver_id, team_entry_id, role, priority_order, "
            "salary, duration_years, race_number) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (driver_id, team_entry_id, role, priority_order, salary, duration, race_number),
        )
        db.commit()
        flash("Contract signed.")
        if race_number is not None:
            clash = db.execute("""
                SELECT COUNT(DISTINCT c.driver_id) AS n
                FROM contract c
                JOIN team_entry te ON c.team_entry_id = te.id
                JOIN driver d ON c.driver_id = d.id
                WHERE te.season_id = (SELECT season_id FROM team_entry WHERE id = ?)
                  AND COALESCE(c.race_number, d.preferred_number) = ?
            """, (team_entry_id, race_number)).fetchone()
            if clash and clash["n"] > 1:
                flash(f"[WARNING] Number #{race_number} is claimed by multiple drivers "
                      f"in this season — resolve the clash.")
    except sqlite3.IntegrityError:
        flash(f"Priority #{priority_order} is already assigned for this team entry.")
    return redirect(url_for("list_contracts"))


@app.route("/contracts/<int:cid>/edit", methods=["GET", "POST"])
def edit_contract(cid):
    db = get_flask_db()
    if request.method == "POST":
        role, is_reserve, priority_order, race_number = _contract_form_fields()
        if not is_reserve and priority_order not in (1, 2):
            flash("Seat priority (1 or 2) is required for non-reserve roles.")
            return redirect(url_for("edit_contract", cid=cid))
        try:
            db.execute(
                "UPDATE contract SET role=?, priority_order=?, salary=?, "
                "duration_years=?, race_number=? WHERE id=?",
                (
                    role,
                    priority_order,
                    request.form.get("salary", 0, type=float),
                    request.form.get("duration_years", 1, type=int),
                    race_number,
                    cid,
                ),
            )
            db.commit()
            flash("Contract updated.")
        except sqlite3.IntegrityError:
            flash("Priority conflict: that priority is already assigned for this team entry.")
        return redirect(url_for("list_contracts"))
    row = db.execute("""
        SELECT contract.*, driver.full_name AS driver_name, te.team_name
        FROM contract
        JOIN driver ON contract.driver_id = driver.id
        JOIN team_entry te ON contract.team_entry_id = te.id
        WHERE contract.id = ?
    """, (cid,)).fetchone()
    if row is None:
        flash("Contract not found.")
        return redirect(url_for("list_contracts"))
    return render_template("edit_contract.html", contract=row)


@app.route("/contracts/<int:cid>/delete", methods=["POST"])
def delete_contract(cid):
    return _safe_delete("contract", "id", cid, "list_contracts")


# ===========================================================================
#  RACES
# ===========================================================================

@app.route("/races")
def list_races():
    db = get_flask_db()
    rows = db.execute("""
        SELECT race.*, circuit.name AS circuit_name,
               season.season_number, cycle.name AS cycle_name,
               championship.name AS champ_name
        FROM race
        JOIN circuit      ON race.circuit_id  = circuit.id
        JOIN season       ON race.season_id   = season.id
        JOIN cycle        ON season.cycle_id  = cycle.id
        JOIN era          ON season.era_id    = era.id
        JOIN championship ON era.championship_id = championship.id
        ORDER BY cycle.id DESC, championship.name, race.round_number
    """).fetchall()
    circuits = db.execute("SELECT id, name FROM circuit ORDER BY name").fetchall()
    seasons = db.execute("""
        SELECT season.id, season.season_number, cycle.name AS cycle_name,
               championship.name AS champ_name
        FROM season
        JOIN cycle ON season.cycle_id = cycle.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        WHERE season.is_completed = 0
        ORDER BY cycle.id DESC
    """).fetchall()
    results_by_race = {}
    for r in db.execute("""
        SELECT rr.*, driver.full_name AS driver_name, te.team_name, te.color_primary
        FROM race_result rr
        JOIN driver ON rr.driver_id = driver.id
        JOIN team_entry te ON rr.team_entry_id = te.id
        ORDER BY (rr.finish_position IS NULL), rr.finish_position
    """).fetchall():
        results_by_race.setdefault(r["race_id"], []).append(r)
    return render_template("races.html", races=rows, circuits=circuits,
                           seasons=seasons, results_by_race=results_by_race)


@app.route("/races/add", methods=["POST"])
def add_race():
    season_id = request.form.get("season_id", type=int)
    circuit_id = request.form.get("circuit_id", type=int)
    round_number = request.form.get("round_number", type=int)
    if not season_id or not circuit_id or round_number is None:
        flash("Season, circuit, and round number are required.")
        return redirect(url_for("list_races"))
    db = get_flask_db()
    try:
        db.execute(
            "INSERT INTO race (season_id, circuit_id, round_number, laps_count, weather_tag, time_of_day) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (
                season_id, circuit_id, round_number,
                request.form.get("laps_count", type=int),
                request.form.get("weather_tag", "").strip() or None,
                request.form.get("time_of_day", "").strip() or None,
            ),
        )
        db.commit()
        flash(f"Race round {round_number} added.")
    except sqlite3.IntegrityError:
        flash(f"Round {round_number} already exists in this season.")
    return redirect(url_for("list_races"))


@app.route("/races/<int:rid>/edit", methods=["GET", "POST"])
def edit_race(rid):
    db = get_flask_db()
    if request.method == "POST":
        try:
            db.execute(
                "UPDATE race SET circuit_id=?, round_number=?, laps_count=?, "
                "weather_tag=?, time_of_day=? WHERE id=?",
                (
                    request.form.get("circuit_id", type=int),
                    request.form.get("round_number", type=int),
                    request.form.get("laps_count", type=int),
                    request.form.get("weather_tag", "").strip() or None,
                    request.form.get("time_of_day", "").strip() or None,
                    rid,
                ),
            )
            db.commit()
            flash("Race updated.")
        except sqlite3.IntegrityError:
            flash("Round number conflict in this season.")
        return redirect(url_for("list_races"))
    row = db.execute("SELECT * FROM race WHERE id = ?", (rid,)).fetchone()
    if row is None:
        flash("Race not found.")
        return redirect(url_for("list_races"))
    circuits = db.execute("SELECT id, name FROM circuit ORDER BY name").fetchall()
    return render_template("edit_race.html", race=row, circuits=circuits)


@app.route("/races/<int:rid>/delete", methods=["POST"])
def delete_race(rid):
    return _safe_delete("race", "id", rid, "list_races")


# ===========================================================================
#  RACE RESULTS
# ===========================================================================

@app.route("/results")
def list_results():
    db = get_flask_db()
    race_id = request.args.get("race_id", type=int)

    # Grid data: every contracted driver of the selected race's season gets a
    # premade row; existing results prefill it.
    grid_race, grid_rows = None, []
    if race_id:
        grid_race = db.execute("""
            SELECT race.*, circuit.name AS circuit_name, season.season_number,
                   season.id AS season_id, cycle.name AS cycle_name,
                   championship.name AS champ_name
            FROM race
            JOIN circuit ON race.circuit_id = circuit.id
            JOIN season ON race.season_id = season.id
            JOIN cycle ON season.cycle_id = cycle.id
            JOIN era ON season.era_id = era.id
            JOIN championship ON era.championship_id = championship.id
            WHERE race.id = ?
        """, (race_id,)).fetchone()
        if grid_race:
            contracts = db.execute("""
                SELECT c.id AS contract_id, c.driver_id, c.team_entry_id,
                       c.priority_order, c.role,
                       COALESCE(c.race_number, d.preferred_number) AS number,
                       d.full_name AS driver_name,
                       te.team_name, te.color_primary
                FROM contract c
                JOIN driver d ON c.driver_id = d.id
                JOIN team_entry te ON c.team_entry_id = te.id
                WHERE te.season_id = ?
                ORDER BY te.team_name, (c.priority_order IS NULL), c.priority_order
            """, (grid_race["season_id"],)).fetchall()
            existing = {r["driver_id"]: r for r in db.execute(
                "SELECT * FROM race_result WHERE race_id = ?", (race_id,)
            ).fetchall()}
            for c in contracts:
                grid_rows.append({"c": c, "r": existing.get(c["driver_id"])})

    rows = db.execute("""
        SELECT rr.*,
               driver.full_name AS driver_name,
               te.team_name,
               circuit.name     AS circuit_name,
               race.round_number,
               season.season_number,
               cycle.name       AS cycle_name
        FROM race_result rr
        JOIN driver     ON rr.driver_id     = driver.id
        JOIN team_entry te ON rr.team_entry_id = te.id
        JOIN race       ON rr.race_id       = race.id
        JOIN circuit    ON race.circuit_id   = circuit.id
        JOIN season     ON race.season_id    = season.id
        JOIN cycle      ON season.cycle_id   = cycle.id
        ORDER BY cycle.id DESC, race.round_number, rr.finish_position
    """).fetchall()
    races = db.execute("""
        SELECT race.id, race.round_number, circuit.name AS circuit_name,
               season.season_number, cycle.name AS cycle_name
        FROM race
        JOIN circuit ON race.circuit_id = circuit.id
        JOIN season  ON race.season_id  = season.id
        JOIN cycle   ON season.cycle_id = cycle.id
        ORDER BY cycle.id DESC, race.round_number
    """).fetchall()
    drivers = db.execute("SELECT id, full_name FROM driver ORDER BY full_name").fetchall()
    teams = db.execute("""
        SELECT te.id, te.team_name, season.season_number
        FROM team_entry te
        JOIN season ON te.season_id = season.id
        ORDER BY te.team_name
    """).fetchall()
    return render_template("results.html", results=rows, races=races,
                           drivers=drivers, teams=teams,
                           grid_race=grid_race, grid_rows=grid_rows)


@app.route("/results/bulk", methods=["POST"])
def bulk_results():
    """Save the premade result grid for one race in a single submit."""
    db = get_flask_db()
    race_id = request.form.get("race_id", type=int)
    race = db.execute("SELECT * FROM race WHERE id = ?", (race_id,)).fetchone()
    if race is None:
        flash("Race not found.")
        return redirect(url_for("list_results"))

    contracts = db.execute("""
        SELECT c.id AS contract_id, c.driver_id, c.team_entry_id
        FROM contract c
        JOIN team_entry te ON c.team_entry_id = te.id
        WHERE te.season_id = ?
    """, (race["season_id"],)).fetchall()

    fl_contract = request.form.get("fastest_lap", type=int)  # radio: contract id
    if fl_contract is not None:
        db.execute("UPDATE race_result SET fastest_lap = 0 WHERE race_id = ?", (race_id,))
    saved = 0
    for c in contracts:
        cid = c["contract_id"]
        pos = request.form.get(f"pos_{cid}", type=int)
        status = request.form.get(f"status_{cid}", "").strip()
        penalty = request.form.get(f"pen_{cid}", "").strip() or None
        slp = request.form.get(f"slp_{cid}", type=float)
        touched = pos is not None or (status and status != "-") \
            or penalty is not None or (slp is not None and slp != 0)
        if not touched:
            continue
        status = status if status and status != "-" else "classified"
        fastest = 1 if fl_contract == cid else 0
        existing = db.execute(
            "SELECT id FROM race_result WHERE race_id = ? AND driver_id = ?",
            (race_id, c["driver_id"]),
        ).fetchone()
        if existing:
            db.execute(
                "UPDATE race_result SET team_entry_id=?, finish_position=?, status=?, "
                "fastest_lap=?, penalty=?, slp_gained=? WHERE id=?",
                (c["team_entry_id"], pos, status, fastest, penalty, slp or 0,
                 existing["id"]),
            )
        else:
            db.execute(
                "INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                "finish_position, status, fastest_lap, penalty, slp_gained) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (race_id, c["driver_id"], c["team_entry_id"], pos, status,
                 fastest, penalty, slp or 0),
            )
        saved += 1
    db.commit()
    flash(f"Race grid saved — {saved} classified entries recorded.")
    return redirect(url_for("list_results", race_id=race_id))


@app.route("/results/add", methods=["POST"])
def add_result():
    race_id = request.form.get("race_id", type=int)
    driver_id = request.form.get("driver_id", type=int)
    team_entry_id = request.form.get("team_entry_id", type=int)
    position = request.form.get("finish_position", type=int)
    status = request.form.get("status", "classified").strip()
    fastest = 1 if request.form.get("fastest_lap") else 0
    penalty = request.form.get("penalty", "").strip() or None
    slp = request.form.get("slp_gained", 0, type=float)

    if not race_id or not driver_id or not team_entry_id:
        flash("Race, driver, and team are required.")
        return redirect(url_for("list_results"))

    db = get_flask_db()
    db.execute(
        "INSERT INTO race_result (race_id, driver_id, team_entry_id, finish_position, "
        "status, fastest_lap, penalty, slp_gained) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (race_id, driver_id, team_entry_id, position, status, fastest, penalty, slp),
    )
    db.commit()
    flash("Race result recorded.")
    return redirect(url_for("list_results"))


@app.route("/results/<int:rid>/edit", methods=["GET", "POST"])
def edit_result(rid):
    db = get_flask_db()
    if request.method == "POST":
        db.execute(
            "UPDATE race_result SET finish_position=?, status=?, fastest_lap=?, "
            "penalty=?, slp_gained=? WHERE id=?",
            (
                request.form.get("finish_position", type=int),
                request.form.get("status", "classified").strip(),
                1 if request.form.get("fastest_lap") else 0,
                request.form.get("penalty", "").strip() or None,
                request.form.get("slp_gained", 0, type=float),
                rid,
            ),
        )
        db.commit()
        flash("Race result updated.")
        return redirect(url_for("list_results"))
    row = db.execute("""
        SELECT rr.*, driver.full_name AS driver_name, te.team_name,
               circuit.name AS circuit_name, race.round_number
        FROM race_result rr
        JOIN driver ON rr.driver_id = driver.id
        JOIN team_entry te ON rr.team_entry_id = te.id
        JOIN race ON rr.race_id = race.id
        JOIN circuit ON race.circuit_id = circuit.id
        WHERE rr.id = ?
    """, (rid,)).fetchone()
    if row is None:
        flash("Race result not found.")
        return redirect(url_for("list_results"))
    return render_template("edit_result.html", result=row)


@app.route("/results/<int:rid>/delete", methods=["POST"])
def delete_result(rid):
    return _safe_delete("race_result", "id", rid, "list_results")


# ===========================================================================
#  LOANS
# ===========================================================================

@app.route("/loans")
def list_loans():
    db = get_flask_db()
    rows = db.execute("""
        SELECT loan.*, te.team_name, te.current_budget,
               cycle.name AS taken_cycle_name
        FROM loan
        JOIN team_entry te ON loan.team_entry_id = te.id
        LEFT JOIN cycle ON loan.taken_cycle_id = cycle.id
        ORDER BY loan.is_paid, loan.id DESC
    """).fetchall()
    return render_template("loans.html", loans=rows)


@app.route("/loans/<int:lid>/edit", methods=["GET", "POST"])
def edit_loan(lid):
    """Correct a loan's type or the date it was taken.

    Both are set automatically when a loan is created — emergency loans by
    process_season_end, voluntary ones by the team credit form — so this
    exists to fix a record, not to enter one."""
    db = get_flask_db()
    loan = db.execute("SELECT * FROM loan WHERE id = ?", (lid,)).fetchone()
    if loan is None:
        flash("Loan not found.")
        return redirect(url_for("list_loans"))

    if request.method == "POST":
        loan_type = request.form.get("loan_type", "voluntary")
        db.execute(
            "UPDATE loan SET loan_type=?, taken_cycle_id=?, taken_quarter=? "
            "WHERE id=?",
            (loan_type if loan_type in LOAN_TYPES else "voluntary",
             request.form.get("taken_cycle_id", type=int) or None,
             request.form.get("taken_quarter", type=int) or None,
             lid),
        )
        db.commit()
        flash("Loan updated.")
        return redirect(url_for("list_loans"))

    return render_template(
        "edit_loan.html", loan=loan,
        team=db.execute("SELECT team_name FROM team_entry WHERE id = ?",
                        (loan["team_entry_id"],)).fetchone(),
        cycles=db.execute("SELECT * FROM cycle ORDER BY id").fetchall(),
    )


@app.route("/loans/<int:lid>/terminate", methods=["POST"])
def terminate_loan(lid):
    """Repay a loan immediately: full amount (incl. interest) is deducted
    from the team's budget right away."""
    db = get_flask_db()
    loan = db.execute("SELECT * FROM loan WHERE id = ?", (lid,)).fetchone()
    if loan is None:
        flash("Loan not found.")
        return redirect(url_for("list_loans"))
    if loan["is_paid"]:
        flash("This loan is already repaid.")
        return redirect(url_for("list_loans"))
    repayment = loan["principal_amount"] * (1 + loan["interest_rate"])
    db.execute(
        "UPDATE team_entry SET current_budget = current_budget - ? WHERE id = ?",
        (repayment, loan["team_entry_id"]),
    )
    db.execute("UPDATE loan SET is_paid = 1 WHERE id = ?", (lid,))
    db.commit()
    te = db.execute(
        "SELECT team_name, current_budget FROM team_entry WHERE id = ?",
        (loan["team_entry_id"],),
    ).fetchone()
    flash(f"Loan #{lid} terminated — {repayment:,.0f} deducted from "
          f"'{te['team_name']}' (new budget {te['current_budget']:,.0f}).")
    return redirect(url_for("list_loans"))


# ===========================================================================
#  NEWS LOG
# ===========================================================================

def _news_query(db):
    """All news with joined names, category colour and hotness score."""
    return db.execute("""
        SELECT news_log.*, cycle.name AS cycle_name,
               championship.name AS champ_name,
               season.season_number,
               nc.color AS cat_color, COALESCE(nc.weight, 2) AS cat_weight,
               (COALESCE(nc.weight, 2) * 100000 + news_log.id) AS hotness
        FROM news_log
        LEFT JOIN cycle        ON news_log.cycle_id        = cycle.id
        LEFT JOIN championship ON news_log.championship_id = championship.id
        LEFT JOIN season       ON news_log.season_id       = season.id
        LEFT JOIN news_category nc ON news_log.category_tag = nc.name
        ORDER BY news_log.id DESC
    """).fetchall()


def build_newsroom(db, pick_limit=8):
    """Return (latest_picks, champ_tabs, worldwide) for the newsroom views.
    Championship news groups by season; worldwide groups by cycle."""
    rows = _news_query(db)
    latest_picks = sorted(rows, key=lambda r: -r["hotness"])[:pick_limit]

    champ_tabs, champ_news = [], {}
    for n in rows:
        if n["championship_id"]:
            champ_news.setdefault(n["championship_id"], []).append(n)
    for champ_id, items in champ_news.items():
        groups, order = {}, []
        for n in items:  # already newest-first
            key = n["season_number"] if n["season_id"] else None
            if key not in groups:
                groups[key] = []
                order.append(key)
            groups[key].append(n)
        champ_tabs.append({
            "id": champ_id, "name": items[0]["champ_name"],
            "groups": [(k, groups[k]) for k in order],
        })
    champ_tabs.sort(key=lambda t: t["name"] or "")

    world_groups, world_order = {}, []
    for n in rows:
        if not n["championship_id"]:
            key = n["cycle_name"] or "Unplaced"
            if key not in world_groups:
                world_groups[key] = []
                world_order.append(key)
            world_groups[key].append(n)
    worldwide = [(k, world_groups[k]) for k in world_order]
    return rows, latest_picks, champ_tabs, worldwide


@app.route("/news")
def list_news():
    db = get_flask_db()
    rows, latest_picks, champ_tabs, worldwide = build_newsroom(db)

    cycles = db.execute("SELECT * FROM cycle ORDER BY id").fetchall()
    championships = db.execute("SELECT * FROM championship ORDER BY name").fetchall()
    seasons = db.execute("""
        SELECT season.id, season.season_number, cycle.name AS cycle_name,
               championship.name AS champ_name
        FROM season
        JOIN cycle ON season.cycle_id = cycle.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        ORDER BY cycle.id DESC, season.season_number DESC
    """).fetchall()
    categories = db.execute("SELECT * FROM news_category ORDER BY id").fetchall()

    return render_template("news.html", news=rows, latest_picks=latest_picks,
                           champ_tabs=champ_tabs, worldwide=worldwide,
                           cycles=cycles, championships=championships,
                           seasons=seasons, categories=categories)


@app.route("/news/add", methods=["POST"])
def add_news():
    desc = request.form.get("description", "").strip()
    cycle_id = request.form.get("cycle_id", type=int)
    champ_id = request.form.get("championship_id", type=int) or None
    season_id = request.form.get("season_id", type=int) or None
    tag = request.form.get("category_tag", "").strip() or None
    if not desc or not cycle_id:
        flash("Description and cycle are required.")
        return redirect(url_for("list_news"))
    db = get_flask_db()
    db.execute(
        "INSERT INTO news_log (cycle_id, championship_id, season_id, description, category_tag) "
        "VALUES (?, ?, ?, ?, ?)",
        (cycle_id, champ_id, season_id, desc, tag),
    )
    db.commit()
    flash("News story published.")
    return redirect(url_for("list_news"))


@app.route("/news/<int:nid>/edit", methods=["GET", "POST"])
def edit_news(nid):
    db = get_flask_db()
    if request.method == "POST":
        desc = request.form.get("description", "").strip()
        cycle_id = request.form.get("cycle_id", type=int)
        champ_id = request.form.get("championship_id", type=int) or None
        season_id = request.form.get("season_id", type=int) or None
        tag = request.form.get("category_tag", "").strip() or None
        if not desc or not cycle_id:
            flash("Description and cycle are required.")
            return redirect(url_for("edit_news", nid=nid))
        db.execute(
            "UPDATE news_log SET cycle_id=?, championship_id=?, season_id=?, "
            "description=?, category_tag=? WHERE id=?",
            (cycle_id, champ_id, season_id, desc, tag, nid),
        )
        db.commit()
        flash("News story updated.")
        return redirect(url_for("list_news"))
    row = db.execute("SELECT * FROM news_log WHERE id = ?", (nid,)).fetchone()
    if row is None:
        flash("News story not found.")
        return redirect(url_for("list_news"))
    cycles = db.execute("SELECT * FROM cycle ORDER BY id").fetchall()
    championships = db.execute("SELECT * FROM championship ORDER BY name").fetchall()
    seasons = db.execute("""
        SELECT season.id, season.season_number, cycle.name AS cycle_name,
               championship.name AS champ_name
        FROM season
        JOIN cycle ON season.cycle_id = cycle.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        ORDER BY cycle.id DESC, season.season_number DESC
    """).fetchall()
    categories = db.execute("SELECT * FROM news_category ORDER BY id").fetchall()
    return render_template("edit_news.html", item=row, cycles=cycles,
                           championships=championships, seasons=seasons,
                           categories=categories)


@app.route("/news/<int:nid>/delete", methods=["POST"])
def delete_news(nid):
    return _safe_delete("news_log", "id", nid, "list_news")


@app.route("/news/categories/add", methods=["POST"])
def add_news_category():
    name = request.form.get("name", "").strip().lower()
    color = request.form.get("color", "#9ba1b6").strip()
    if not name:
        flash("Category name is required.")
        return redirect(url_for("list_news"))
    db = get_flask_db()
    try:
        db.execute(
            "INSERT INTO news_category (name, color, weight) VALUES (?, ?, 3)",
            (name, color),
        )
        db.commit()
        flash(f"Category '{name}' created.")
    except sqlite3.IntegrityError:
        flash(f"Category '{name}' already exists.")
    return redirect(url_for("list_news"))


# ===========================================================================
#  SETTINGS
# ===========================================================================

@app.route("/settings/rules/add", methods=["POST"])
def add_season_rule():
    name = request.form.get("name", "").strip()
    if not name:
        flash("A rule needs a name.")
        return redirect(url_for("settings"))
    db = get_flask_db()
    db.execute(
        "INSERT INTO season_rule (name, description) VALUES (?, ?)",
        (name, request.form.get("description", "").strip() or None),
    )
    db.commit()
    flash(f"Rule '{name}' added.")
    return redirect(url_for("settings"))


@app.route("/rules/<int:rid>/edit", methods=["POST"])
def edit_season_rule(rid):
    name = request.form.get("name", "").strip()
    if not name:
        flash("A rule needs a name.")
        return redirect(url_for("settings"))
    db = get_flask_db()
    db.execute(
        "UPDATE season_rule SET name = ?, description = ? WHERE id = ?",
        (name, request.form.get("description", "").strip() or None, rid),
    )
    db.commit()
    flash("Rule updated.")
    return redirect(url_for("settings"))


@app.route("/rules/<int:rid>/archive", methods=["POST"])
def archive_season_rule(rid):
    """Hide a rule from new seasons. History keeps it."""
    db = get_flask_db()
    rule = db.execute("SELECT * FROM season_rule WHERE id = ?", (rid,)).fetchone()
    if rule is None:
        flash("Rule not found.")
        return redirect(url_for("settings"))
    now = 0 if rule["is_archived"] else 1
    db.execute("UPDATE season_rule SET is_archived = ? WHERE id = ?", (now, rid))
    db.commit()
    flash(f"Rule '{rule['name']}' " + ("archived." if now else "restored."))
    return redirect(url_for("settings"))


@app.route("/rules/<int:rid>/delete", methods=["POST"])
def delete_season_rule(rid):
    """Only ever possible while no season references the rule."""
    db = get_flask_db()
    used = db.execute(
        "SELECT COUNT(*) AS c FROM season_rule_state WHERE season_rule_id = ?",
        (rid,)).fetchone()["c"]
    if used:
        flash(f"That rule is used by {used} season(s) — archive it instead, "
              "so the history stays intact.")
        return redirect(url_for("settings"))
    db.execute("DELETE FROM season_rule WHERE id = ?", (rid,))
    db.commit()
    flash("Rule deleted.")
    return redirect(url_for("settings"))


@app.route("/settings/remove-test-data", methods=["POST"])
def remove_test_data():
    """Delete every row the test fill created. Unrecoverable, so it needs the
    word REMOVE typed in."""
    if request.form.get("confirm", "").strip() != "REMOVE":
        flash("Type REMOVE to confirm. Nothing was deleted.")
        return redirect(url_for("settings"))

    db = get_flask_db()
    removed, total = [], 0
    try:
        # season_rule_state is not seeded, but its rows hang off seasons that
        # are. Clear those first or the foreign key check aborts everything.
        dependent = db.execute("""
            DELETE FROM season_rule_state
            WHERE season_id IN (SELECT id FROM season WHERE is_seed = 1)
        """).rowcount
        if dependent > 0:
            removed.append("season rule states %d" % dependent)
            total += dependent

        for table in SEEDABLE_TABLES:
            n = db.execute(
                f"SELECT COUNT(*) AS c FROM {table} WHERE is_seed = 1"
            ).fetchone()["c"]
            if n:
                db.execute(f"DELETE FROM {table} WHERE is_seed = 1")
                removed.append(f"{table} {n}")
                total += n
        db.commit()
    except sqlite3.IntegrityError:
        db.rollback()
        flash("Could not remove the test data: real rows still point at it. "
              "Nothing was deleted.")
        return redirect(url_for("settings"))

    if total:
        flash(f"Removed {total} test rows — " + ", ".join(removed) + ".")
    else:
        flash("No test data found. Nothing was deleted.")
    return redirect(url_for("settings"))


@app.route("/settings", methods=["GET", "POST"])
def settings():
    db = get_flask_db()
    if request.method == "POST":
        scheme = request.form.get("points_scheme", "").strip()
        try:
            parsed = [int(p.strip()) for p in scheme.split(",") if p.strip()]
            if not parsed:
                raise ValueError
            set_setting("points_scheme", ",".join(str(p) for p in parsed))
        except ValueError:
            flash("Points scheme must be a comma-separated list of integers.")
            return redirect(url_for("settings"))
        for tier in LEAGUES:
            pts = request.form.get(f"tier{tier}_champion_points", type=int)
            prize = request.form.get(f"tier{tier}_prize", type=float)
            if pts is not None:
                set_setting(f"tier{tier}_champion_points", pts)
            if prize is not None:
                set_setting(f"tier{tier}_prize", prize)
        # Prestige tier names. A blank box falls back to the built-in name
        # rather than leaving a tier unlabelled.
        for _t, key, fallback, _c in FRANCHISE_TIERS + STAFF_TIERS:
            set_setting(key, (request.form.get(key, "") or "").strip() or fallback)
        nav = request.form.get("nav_position", "side")
        set_setting("nav_position", "top" if nav == "top" else "side")
        db.commit()
        flash("Settings saved.")
        return redirect(url_for("settings"))
    seed_rows = 0
    for table in SEEDABLE_TABLES:
        seed_rows += db.execute(
            f"SELECT COUNT(*) AS c FROM {table} WHERE is_seed = 1"
        ).fetchone()["c"]

    rules = season_rules(include_archived=True)
    rule_usage = {r["season_rule_id"]: r["c"] for r in db.execute(
        "SELECT season_rule_id, COUNT(*) AS c FROM season_rule_state "
        "WHERE is_on = 1 GROUP BY season_rule_id").fetchall()}

    return render_template("settings.html", values=get_all_settings(),
                           franchise_tiers=FRANCHISE_TIERS,
                           staff_tiers=STAFF_TIERS,
                           seed_rows=seed_rows,
                           rules=rules, rule_usage=rule_usage)


# ===========================================================================
#  BOOT
# ===========================================================================

import webbrowser
from threading import Timer

def open_browser():
    webbrowser.open_new("http://127.0.0.1:8080/")

if __name__ == "__main__":
    init_db()
    
    is_frozen = getattr(sys, 'frozen', False)
    debug_mode = not is_frozen
    
    # Skip auto-open in the debug reloader's child process, or when the
    # IFMA_NO_BROWSER environment variable is set (e.g. headless testing).
    if not os.environ.get("WERKZEUG_RUN_MAIN") and not os.environ.get("IFMA_NO_BROWSER"):
        Timer(1.5, open_browser).start()
        
    app.run(debug=debug_mode, port=8080)
