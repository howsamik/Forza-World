"""
IFMA -- Motorsport Management Application
Flask backend with CRUD routes, edit routes, and core season-end financial logic.
"""

import re
import sqlite3
from flask import (Flask, g, render_template, request, redirect, url_for,
                   flash, abort, session, jsonify)
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
from types import SimpleNamespace
from database import init_db, DATABASE_PATH, SEEDABLE_TABLES
import engine
from engine import (  # noqa: E402 - the scoring code; see engine.py
    fl_points_on_record, career_record, in_record_span,
    super_wins_on_record, record_flag, contradictions, SOURCE_NAMES,
    super_wins_known,
    _championship_of, _parse_scheme, banned_but_racing, compute_standings,
    constructor_ranks, era_rule_values, invalidate_standings, is_super_win,
    penalty_kinds, penalty_ledger, penalty_threshold, points_for_position,
    points_scheme, rank_by_countback, recompute_constructor_stats,
    recompute_driver_stats, recompute_slp, recompute_totals, rule_by_key,
    rule_catalogue, rule_is_on, RULE_KINDS, rule_options, season_ban_list,
    season_bans, season_neighbours, season_penalty_tally,
    season_rule_overrides, season_rule_value, season_scoring, season_titles,
    SLP_BY_LEAGUE, SLP_CLASSES, SLP_DEFAULT_CLASS, slp_for_championship, slp_class_of,
    super_win_rule, team_entry_stats, team_entry_titles,
    DEFAULT_POINTS_SCHEME, cars_per_team, covers,
)

import sys
import os
import io
import json
import time
import datetime

if getattr(sys, 'frozen', False):
    # Both are bundled into the exe by IFMA.spec; uploads and fonts are not,
    # they sit beside it.
    template_folder = os.path.join(sys._MEIPASS, 'templates')
    app = Flask(__name__, template_folder=template_folder,
                static_folder=os.path.join(sys._MEIPASS, 'static'))
else:
    app = Flask(__name__)

app.secret_key = "ifma-dev-secret-key"


# ---------------------------------------------------------------------------
# Template filters
# ---------------------------------------------------------------------------
@app.template_filter("count")
def fmt_count(value):
    """A count as it once finished counting up: whole, with thousands
    grouped. Anything that is not a number is printed as it is."""
    try:
        return f"{round(float(value)):,}"
    except (TypeError, ValueError):
        return value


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
# Race-day conditions. The tag stored on a race is terse; these give it a
# glyph and a full name for the tooltip on the Coming Up card.
WEATHER_INFO = {
    "clear":     ("☀", "Clear"),
    "overcast":  ("☁", "Overcast"),
    "l. rain":   ("🌧", "Light rain"),
    "h. rain":   ("🌧", "Heavy rain"),
    "storm":     ("⛈", "Storm"),
    "gale":      ("🌬", "Gale"),
    "fog":       ("🌫", "Fog"),
    "canceled":  ("⛔", "Cancelled"),
    "freeroam":  ("🗺", "Free roam"),
}
TIME_INFO = {
    "morning":   ("🌅", "Morning"),
    "noon":      ("☀", "Midday"),
    "afternoon": ("🌤", "Afternoon"),
    "sunset":    ("🌇", "Sunset"),
    "dusk":      ("🌆", "Dusk"),
    "night":     ("🌙", "Night"),
    "dawn":      ("🌄", "Dawn"),
}


def condition(kind, tag):
    """(glyph, label) for a weather or time-of-day tag, however it is cased."""
    table = WEATHER_INFO if kind == "weather" else TIME_INFO
    return table.get((tag or "").strip().lower(), ("•", tag or "Not set"))


COMPLEXITY_LABELS = {1: "Minimal", 2: "Slightly complex", 3: "Standard",
                     4: "Complex", 5: "Overly complex"}
DIFFICULTY_LABELS = {1: "Easy 1/5", 2: "Medium 2/5", 3: "Medium+ 3/5",
                     4: "Hard 4/5", 5: "Very Hard 5/5"}
CIRCUIT_TYPES = ["open outdoor", "closed outdoor", "street", "semi-street", "stadium"]
PITLANE_TYPES = ["trackside", "dedicated-lane", "open pitlane", "no pitlane", "TBD"]
CONTRACT_ROLES = ["Lead", "Second", "Reserve", "Test", "Substitution"]
SUBSTITUTION = "Substitution"   # a driver standing in for some rounds (Sam, on stage 7)
LOAN_TYPES = ["voluntary", "emergency"]
DRIVER_STATUSES = ["active", "benched", "retired"]
STAFF_ROLES = ["ceo", "engineer"]
STAFF_STATUSES = ["active", "retired"]
QUARTERS = [1, 2, 3, 4]
SPONSOR_TIERS = ["Title", "Main", "Driver", "Minor"]

# Country flags: ISO 3166-1 alpha-2 code -> (name, flag emoji).  A compact
# but broad set covering common motorsport nations; the picker also accepts
# free text so any nationality can still be entered.
# The application's version. The menu, Settings and the export read it;
# the README's title and "what's new" are written by hand, and the project
# folder is renamed "IFMA v<version>" at every bump (docs/build.md).
APP_VERSION = "3.0"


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
    "is": "Iceland", "lu": "Luxembourg", "mc": "Monaco", "sy": "Syria",
    # Added 2026-09-10 on request; each has drawn art below.
    "bg": "Bulgaria", "ma": "Morocco", "al": "Albania", "lt": "Lithuania",
    "ee": "Estonia", "ad": "Andorra", "ly": "Libya", "eg": "Egypt",
    "kz": "Kazakhstan", "ge": "Georgia", "am": "Armenia",
}


# Flag artwork, drawn rather than fetched.  Windows renders the regional-
# indicator emoji as the two letters, not as a flag, so `flag_emoji` alone
# is not a flag on the machine this runs on.  These specs draw one instead.
#
#   ("v"|"h", [colours...])  vertical or horizontal bands, equal width
#   ("q",     [bg, canton])  a plain field with a contrasting canton
#   ("s",     [c1, c2, canton]) alternating stripes with a canton (US)
#   ("uj",    [])            the Union Jack
#   ("cj",    [bg])          a field with a Union Jack canton and stars
#   ("cl",    [])            Chile
#   ("cn",    [])            China
#   ("d",     [top, bottom]) a diagonal split
#   ("c",     [bg, dot])     a centred disc
#   ("x",     [bg, cross])   a centred cross (Swiss style)
#   ("n",     [bg, cross])   an offset Nordic cross
# Anything without a spec falls back to a plate carrying the country code,
# which still reads as a deliberate badge rather than as a broken image.
FLAG_ART = {
    "at": ("h", ["#ed2939", "#ffffff", "#ed2939"]),
    "ae": ("h", ["#00732f", "#ffffff", "#000000"]),
    "ar": ("h", ["#74acdf", "#ffffff", "#74acdf"]),
    "au": ("cj", ["#00247d"]),
    "am": ("h", ["#d90012", "#0033a0", "#f2a800"]),
    "be": ("v", ["#000000", "#fdda24", "#ef3340"]),
    "bg": ("h", ["#ffffff", "#00966e", "#d62612"]),
    "ee": ("h", ["#0072ce", "#000000", "#ffffff"]),
    "lt": ("h", ["#fdb913", "#006a44", "#c1272d"]),
    "bh": ("v", ["#ffffff", "#ce1126"]),
    "br": ("c", ["#009b3a", "#002776"]),
    "ca": ("v", ["#d52b1e", "#ffffff", "#d52b1e"]),
    "ch": ("x", ["#d52b1e", "#ffffff"]),
    "cl": ("cl", []),
    "cn": ("cn", []),
    "co": ("h", ["#fcd116", "#003893", "#ce1126"]),
    "cz": ("d", ["#ffffff", "#d7141a"]),
    "de": ("h", ["#000000", "#dd0000", "#ffce00"]),
    "dk": ("n", ["#c8102e", "#ffffff"]),
    "es": ("h", ["#aa151b", "#f1bf00", "#aa151b"]),
    "fi": ("n", ["#ffffff", "#003580"]),
    "fr": ("v", ["#002395", "#ffffff", "#ed2939"]),
    "gb": ("uj", []),
    "gr": ("h", ["#0d5eaf", "#ffffff", "#0d5eaf"]),
    "hr": ("h", ["#ff0000", "#ffffff", "#171796"]),
    "hu": ("h", ["#ce2939", "#ffffff", "#477050"]),
    "id": ("h", ["#ff0000", "#ffffff"]),
    "ie": ("v", ["#169b62", "#ffffff", "#ff883e"]),
    "in": ("h", ["#ff9933", "#ffffff", "#138808"]),
    "is": ("n", ["#02529c", "#ffffff"]),
    "it": ("v", ["#008c45", "#f4f5f0", "#cd212a"]),
    "jp": ("c", ["#ffffff", "#bc002d"]),
    "kr": ("c", ["#ffffff", "#cd2e3a"]),
    "lu": ("h", ["#ed2939", "#ffffff", "#00a1de"]),
    "mc": ("h", ["#ce1126", "#ffffff"]),
    "mx": ("v", ["#006847", "#ffffff", "#ce1126"]),
    "my": ("s", ["#cc0001", "#ffffff", "#010066"]),
    "nl": ("h", ["#ae1c28", "#ffffff", "#21468b"]),
    "no": ("n", ["#ba0c2f", "#00205b"]),
    "nz": ("cj", ["#00247d"]),
    "pl": ("h", ["#ffffff", "#dc143c"]),
    "pt": ("v", ["#046a38", "#da291c"]),
    "qa": ("v", ["#ffffff", "#8a1538"]),
    "ro": ("v", ["#002b7f", "#fcd116", "#ce1126"]),
    "rs": ("h", ["#c6363c", "#0c4076", "#ffffff"]),
    "ru": ("h", ["#ffffff", "#0039a6", "#d52b1e"]),
    "sa": ("c", ["#006c35", "#ffffff"]),
    "se": ("n", ["#006aa7", "#fecc00"]),
    "sg": ("h", ["#ed2939", "#ffffff"]),
    "sk": ("h", ["#ffffff", "#0b4ea2", "#ee1c25"]),
    "sy": ("h", ["#ce1126", "#ffffff", "#000000"]),
    "th": ("h", ["#a51931", "#f4f5f8", "#2d2a4a"]),
    "tr": ("c", ["#e30a17", "#ffffff"]),
    "ua": ("h", ["#0057b7", "#ffd700"]),
    "us": ("s", ["#b31942", "#ffffff", "#0a3161"]),
    "za": ("d", ["#007a4d", "#002395"]),
}


def _star(cx, cy, r, points=5, inner=0.382, rot=-90.0):
    """A filled star as a path. rot -90 puts a point straight up."""
    import math
    out = []
    for i in range(points * 2):
        rad = r if i % 2 == 0 else r * inner
        a = math.radians(rot + i * 180.0 / points)
        out.append("%.2f %.2f" % (cx + rad * math.cos(a), cy + rad * math.sin(a)))
    return "M" + " L".join(out) + " Z"


def _pentagram(cx, cy, r, rot=-90.0):
    """The interlaced five-point line Morocco carries — a stroked path,
    not a filled star."""
    import math
    p = [(cx + r * math.cos(math.radians(rot + i * 72)),
          cy + r * math.sin(math.radians(rot + i * 72))) for i in range(5)]
    return "M" + " L".join("%.2f %.2f" % p[i] for i in (0, 2, 4, 1, 3, 0))


def _serrated(x, depth, n, h=21.0):
    """The saw-toothed hoist band of Qatar and Bahrain: a band ending in
    n triangular points that bite into the field."""
    step = h / (2.0 * n)
    d = ["M0 0", "L%.2f 0" % x]
    for i in range(n):
        d.append("L%.2f %.2f" % (x + depth, (2 * i + 1) * step))
        d.append("L%.2f %.2f" % (x, (2 * i + 2) * step))
    d.append("L0 %.2f Z" % h)
    return " ".join(d)


def _trigram(cx, cy, rot, pattern, fill="#0b0b0b"):
    """One of the four corner trigrams on the Korean flag. `pattern` is
    three characters, 1 for a whole bar and 0 for a broken one."""
    w, t, gap = 4.4, 0.8, 0.62
    bars = []
    for i, ch in enumerate(pattern):
        y = cy - 1.5 * t - gap + i * (t + gap)
        if ch == "1":
            bars.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f"/>'
                        % (cx - w / 2, y, w, t))
        else:
            half = (w - 1.2) / 2
            bars.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f"/>'
                        % (cx - w / 2, y, half, t))
            bars.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f"/>'
                        % (cx + w / 2 - half, y, half, t))
    return ('<g fill="%s" transform="rotate(%.1f %.2f %.2f)">%s</g>'
            % (fill, rot, cx, cy, "".join(bars)))


def _nordic(field, cross, inner=None):
    """A Nordic cross, offset toward the hoist. Norway and Iceland put a
    third colour inside the white one."""
    out = ('<rect width="30" height="21" fill="%s"/>'
           '<rect x="7.5" width="6" height="21" fill="%s"/>'
           '<rect y="7.5" width="30" height="6" fill="%s"/>' % (field, cross, cross))
    if inner:
        out += ('<rect x="9" width="3" height="21" fill="%s"/>'
                '<rect y="9" width="30" height="3" fill="%s"/>' % (inner, inner))
    return out


def _cross_small(cx, cy, fill="#ff0000"):
    """The little Bolnisi cross in each quarter of the Georgian flag."""
    a, b = 0.62, 1.7
    return ('<path d="M%.2f %.2f h%.2f v%.2f h%.2f v%.2f h-%.2f v%.2f h-%.2f '
            'v-%.2f h-%.2f v-%.2f h%.2f Z" fill="%s"/>'
            % (cx - a, cy - b, 2 * a, b - a, b - a, 2 * a, b - a, b - a,
               2 * a, b - a, b - a, 2 * a, b - a, fill))


# Flags whose geometry is more than bands. Each value is the SVG body for
# the 30x21 field; flag_svg checks this before FLAG_ART, so a code here
# overrides a simpler entry there.
FLAG_DRAWN = {
    # Canada. The banded table drew it as three equal red-white-red
    # stripes, which is nobody's flag: the pales are a quarter each and
    # the leaf is the flag.
    "ca": ('<rect width="30" height="21" fill="#ffffff"/>'
           '<rect width="7.5" height="21" fill="#d52b1e"/>'
           '<rect x="22.5" width="7.5" height="21" fill="#d52b1e"/>'
           '<path d="M15.00 4.90 L16.20 7.20 L17.70 6.50 L17.10 9.30 L19.70 8.00 L19.10 9.70 L20.40 10.30 L17.40 12.60 L18.00 13.70 L15.45 13.20 L15.45 16.10 L14.55 16.10 L14.55 13.20 L12.00 13.70 L12.60 12.60 L9.60 10.30 L10.90 9.70 L10.30 8.00 L12.90 9.30 L12.30 6.50 L13.80 7.20 Z" fill="#d52b1e"/>'),
    # ── Europe ──────────────────────────────────────────────────────
    "cz": ('<rect width="30" height="21" fill="#ffffff"/>'
           '<rect y="10.5" width="30" height="10.5" fill="#d7141a"/>'
           '<path d="M0 0 L13 10.5 L0 21 Z" fill="#11457e"/>'),
    "sk": ('<rect width="30" height="21" fill="#ffffff"/>'
           '<rect y="7" width="30" height="7" fill="#0b4ea2"/>'
           '<rect y="14" width="30" height="7" fill="#ee1c25"/>'
           '<path d="M6 4.6 h7.4 v6.6 c0 3.3 -3.7 4.9 -3.7 4.9 S6 14.5 6 11.2 Z"'
           ' fill="#ee1c25" stroke="#ffffff" stroke-width=".8"/>'
           '<path d="M9.7 6.2 v8 M8.2 8.1 h3 M7.5 10.2 h4.4" stroke="#ffffff"'
           ' stroke-width=".95" fill="none"/>'),
    "gr": ('<rect width="30" height="21" fill="#0d5eaf"/>'
           + "".join('<rect y="%.3f" width="30" height="2.333" fill="#ffffff"/>'
                     % (i * 2.333) for i in (1, 3, 5, 7))
           + '<rect width="11.667" height="11.667" fill="#0d5eaf"/>'
             '<rect x="4.667" width="2.333" height="11.667" fill="#ffffff"/>'
             '<rect y="4.667" width="11.667" height="2.333" fill="#ffffff"/>'),
    "pt": ('<rect width="30" height="21" fill="#da291c"/>'
           '<rect width="12" height="21" fill="#046a38"/>'
           '<circle cx="12" cy="10.5" r="4.3" fill="none" stroke="#ffe900"'
           ' stroke-width="1.1"/>'
           '<ellipse cx="12" cy="10.5" rx="1.9" ry="4.3" fill="none"'
           ' stroke="#ffe900" stroke-width=".6"/>'
           '<path d="M7.7 10.5 h8.6" stroke="#ffe900" stroke-width=".6"/>'
           '<path d="M10.3 8.3 h3.4 v2.6 c0 1.7 -1.7 2.6 -1.7 2.6 s-1.7 -.9 -1.7'
           ' -2.6 Z" fill="#ffffff" stroke="#da291c" stroke-width=".55"/>'),
    "no": _nordic("#ba0c2f", "#ffffff", "#00205b"),
    "is": _nordic("#02529c", "#ffffff", "#dc1e35"),
    "rs": ('<rect width="30" height="21" fill="#c6363c"/>'
           '<rect y="7" width="30" height="7" fill="#0c4076"/>'
           '<rect y="14" width="30" height="7" fill="#ffffff"/>'
           '<path d="M8.4 5.2 h6.4 v6.8 c0 3.2 -3.2 4.8 -3.2 4.8 s-3.2 -1.6 -3.2'
           ' -4.8 Z" fill="#c6363c" stroke="#ffffff" stroke-width=".7"/>'
           '<path d="M11.6 6.9 v6.6 M9.6 9.2 h4" stroke="#ffffff"'
           ' stroke-width=".85" fill="none"/>'
           '<path d="M9 4.6 h5.2 l-.7 -1.5 -1.3 .8 -1.2 -1.3 -1.2 1.3 -1.3 -.8 Z"'
           ' fill="#ffd700"/>'),
    "hr": ('<rect width="30" height="21" fill="#ff0000"/>'
           '<rect y="7" width="30" height="7" fill="#ffffff"/>'
           '<rect y="14" width="30" height="7" fill="#171796"/>'
           '<path d="M11.4 4.2 h7.2 v7.4 c0 3.4 -3.6 5.2 -3.6 5.2 s-3.6 -1.8 -3.6'
           ' -5.2 Z" fill="#ffffff" stroke="#ff0000" stroke-width=".6"/>'
           + "".join('<rect x="%.2f" y="%.2f" width="1.8" height="1.85" fill="#ff0000"/>'
                     % (11.4 + c * 1.8, 4.2 + r * 1.85)
                     for r in range(4) for c in range(4) if (r + c) % 2 == 0)
           + '<path d="M12.6 11.6 h4.8 c0 2.4 -2.4 3.9 -2.4 3.9 s-2.4 -1.5 -2.4'
             ' -3.9 Z" fill="#ff0000" opacity=".55"/>'),
    "al": ('<rect width="30" height="21" fill="#e41e20"/>'
           # Two heads facing out, a wide notched wing each side, one tail.
           '<path d="M15 9.4 L13.2 8.2 L11.6 5.6 L9.9 6.2 L11.2 7.4 L12.2 8.8'
           ' L8.6 9.4 L10.4 10.6 L8.2 11.6 L10.2 12.4 L8.8 13.8 L11.6 13.4'
           ' L12.6 15 L13.6 14.2 L15 17 L16.4 14.2 L17.4 15 L18.4 13.4'
           ' L21.2 13.8 L19.8 12.4 L21.8 11.6 L19.6 10.6 L21.4 9.4 L17.8 8.8'
           ' L18.8 7.4 L20.1 6.2 L18.4 5.6 L16.8 8.2 Z" fill="#000000"/>'),
    "ad": ('<rect width="30" height="21" fill="#fedd00"/>'
           '<rect width="10" height="21" fill="#10069f"/>'
           '<rect x="20" width="10" height="21" fill="#d0103a"/>'
           '<path d="M12.4 5.4 h5.2 v6.6 c0 2.9 -2.6 4.3 -2.6 4.3 s-2.6 -1.4 -2.6'
           ' -4.3 Z" fill="#ffffff" stroke="#c8a900" stroke-width=".7"/>'
           '<path d="M12.4 5.4 h2.6 v5.2 h-2.6 Z" fill="#d0103a" opacity=".8"/>'
           '<path d="M15 10.6 h2.6 v1.4 c0 2.9 -2.6 4.3 -2.6 4.3 Z"'
           ' fill="#d0103a" opacity=".8"/>'
           '<path d="M15 5.4 h2.6 v5.2 H15 Z" fill="#fedd00" opacity=".9"/>'),
    "ge": ('<rect width="30" height="21" fill="#ffffff"/>'
           '<rect x="12.5" width="5" height="21" fill="#ff0000"/>'
           '<rect y="8" width="30" height="5" fill="#ff0000"/>'
           + _cross_small(6.2, 4.1) + _cross_small(23.8, 4.1)
           + _cross_small(6.2, 16.9) + _cross_small(23.8, 16.9)),

    # ── Americas ────────────────────────────────────────────────────
    "br": ('<rect width="30" height="21" fill="#009b3a"/>'
           '<path d="M15 2.2 L27.4 10.5 L15 18.8 L2.6 10.5 Z" fill="#ffdf00"/>'
           '<circle cx="15" cy="10.5" r="4.5" fill="#002776"/>'
           '<path d="M10.8 9.1 A5.4 5.4 0 0 0 19.2 12.2 L19.4 11.2 A5.4 5.4 0 0 1'
           ' 10.7 8.1 Z" fill="#ffffff"/>'
           + "".join('<circle cx="%.1f" cy="%.1f" r=".38" fill="#ffffff"/>' % p
                     for p in ((13.2, 8.2), (16.4, 8.6), (17.8, 9.9), (12.4, 12.6),
                               (15.6, 13.4), (14.2, 7.5)))),
    "ar": ('<rect width="30" height="21" fill="#74acdf"/>'
           '<rect y="7" width="30" height="7" fill="#ffffff"/>'
           '<path d="' + _star(15, 10.5, 3.3, points=16, inner=0.62)
           + '" fill="#f6b40e"/>'
             '<circle cx="15" cy="10.5" r="1.75" fill="#f6b40e"'
             ' stroke="#c8860a" stroke-width=".3"/>'),
    "mx": ('<rect width="30" height="21" fill="#ffffff"/>'
           '<rect width="10" height="21" fill="#006847"/>'
           '<rect x="20" width="10" height="21" fill="#ce1126"/>'
           '<path d="M15 8.5 q-.5 .5 -.6 1.1 L12.5 9.2 L13.5 10.2 L12.2 10.6'
           ' L13.8 11.2 L13.1 12 L14.6 11.7 L15 12.8 L15.4 11.7 L16.9 12'
           ' L16.2 11.2 L17.8 10.6 L16.5 10.2 L17.5 9.2 L15.6 9.6'
           ' q-.1 -.6 -.6 -1.1 Z" fill="#6b4423"/>'
           '<path d="M12.4 12.2 a2.8 2.8 0 0 0 5.2 0" fill="none"'
           ' stroke="#2f6b2f" stroke-width=".85"/>'
           '<path d="M12.7 13.5 h4.6" stroke="#ce1126" stroke-width=".6"/>'),

    # ── Asia and the Middle East ────────────────────────────────────
    "kr": ('<rect width="30" height="21" fill="#ffffff"/>'
           '<circle cx="15" cy="10.5" r="4.2" fill="#cd2e3a"/>'
           '<path d="M10.8 10.5 a2.1 2.1 0 0 1 4.2 0 a2.1 2.1 0 0 0 4.2 0'
           ' a4.2 4.2 0 0 1 -8.4 0 Z" fill="#0047a0"/>'
           + _trigram(4.6, 4.2, -56, "111") + _trigram(25.4, 4.2, 56, "010")
           + _trigram(4.6, 16.8, -124, "101") + _trigram(25.4, 16.8, 124, "000")),
    "sa": ('<rect width="30" height="21" fill="#006c35"/>'
           '<path d="M5.4 7.6 q1.9 -1.7 3.8 0 t3.8 0 t3.8 0 t3.8 0" fill="none"'
           ' stroke="#ffffff" stroke-width=".9" stroke-linecap="round"/>'
           '<path d="M6.6 10.4 q1.6 -1.4 3.2 0 t3.2 0 t3.2 0" fill="none"'
           ' stroke="#ffffff" stroke-width=".8" stroke-linecap="round"/>'
           '<path d="M5 14.2 L8.2 13.2 H21.2 v2 H8.2 Z" fill="#ffffff"/>'
           '<rect x="21.2" y="12.6" width="1.1" height="3.2" rx=".3"'
           ' fill="#ffffff"/>'
           '<rect x="22.8" y="13.4" width="1.9" height="1.6" rx=".5"'
           ' fill="#ffffff"/>'),
    "tr": ('<rect width="30" height="21" fill="#e30a17"/>'
           '<circle cx="12.2" cy="10.5" r="4.6" fill="#ffffff"/>'
           '<circle cx="13.9" cy="10.5" r="3.7" fill="#e30a17"/>'
           '<path d="' + _star(19, 10.5, 2.5, rot=-90) + '" fill="#ffffff"/>'),
    "qa": ('<rect width="30" height="21" fill="#8a1538"/>'
           '<path d="' + _serrated(8, 3, 9) + '" fill="#ffffff"/>'),
    "bh": ('<rect width="30" height="21" fill="#ce1126"/>'
           '<path d="' + _serrated(8, 3.4, 5) + '" fill="#ffffff"/>'),
    "kz": ('<rect width="30" height="21" fill="#00afca"/>'
           '<path d="' + _star(16.5, 9, 5.6, points=18, inner=0.66)
           + '" fill="#fec50c" opacity=".95"/>'
             '<circle cx="16.5" cy="9" r="2.7" fill="#fec50c"/>'
             '<path d="M11.4 13.6 q2.6 -1.5 5.1 -.2 q2.5 -1.3 5.1 .2 q-2.4 .5'
             ' -4.3 1.5 h-1.6 q-1.9 -1 -4.3 -1.5 Z" fill="#fec50c"/>'
             '<path d="M2.2 3 v15 M3.4 4.5 v12 M2.2 5.4 h1.2 M2.2 10.5 h1.2'
             ' M2.2 15.6 h1.2" stroke="#fec50c" stroke-width=".5" fill="none"/>'),

    # ── Africa ──────────────────────────────────────────────────────
    "za": ('<rect width="30" height="21" fill="#de3831"/>'
           '<rect y="10.5" width="30" height="10.5" fill="#002395"/>'
           '<path d="M0 0 L16 10.5 L0 21 Z" fill="#ffffff"/>'
           '<rect x="9" y="7.3" width="21" height="6.4" fill="#ffffff"/>'
           '<path d="M0 3.4 L11.6 10.5 L0 17.6 Z" fill="#007a4d"/>'
           '<rect x="7.5" y="8.7" width="22.5" height="3.6" fill="#007a4d"/>'
           '<path d="M0 1.5 L8.6 10.5 L0 19.5 Z" fill="#ffb612"/>'
           '<path d="M0 3.7 L5.9 10.5 L0 17.3 Z" fill="#000000"/>'),
    "ma": ('<rect width="30" height="21" fill="#c1272d"/>'
           '<path d="' + _pentagram(15, 10.5, 5.2) + '" fill="none"'
           ' stroke="#006233" stroke-width="1.05" stroke-linejoin="round"/>'),
    "ly": ('<rect width="30" height="21" fill="#239e46"/>'
           '<rect width="30" height="15.75" fill="#000000"/>'
           '<rect width="30" height="5.25" fill="#e70013"/>'
           '<circle cx="13.6" cy="10.5" r="3.3" fill="#ffffff"/>'
           '<circle cx="14.9" cy="10.5" r="2.7" fill="#000000"/>'
           '<path d="' + _star(18.4, 10.5, 1.9) + '" fill="#ffffff"/>'),
    "eg": ('<rect width="30" height="21" fill="#ce1126"/>'
           '<rect y="7" width="30" height="7" fill="#ffffff"/>'
           '<rect y="14" width="30" height="7" fill="#000000"/>'
           '<path d="M15 7.6 q-.8 .6 -1 1.5 L10 8.6 L11.9 10 L9.6 10.7'
           ' L11.6 11.7 L10.4 13 L13.2 12.5 L13.4 14 L15 15.1 L16.6 14'
           ' L16.8 12.5 L19.6 13 L18.4 11.7 L20.4 10.7 L18.1 10 L20 8.6'
           ' L16 9.1 q-.2 -.9 -1 -1.5 Z" fill="#c09300"/>'
           '<rect x="14.2" y="11.1" width="1.6" height="2.4" rx=".3"'
           ' fill="#ce1126" stroke="#c09300" stroke-width=".25"/>'),
}


def _union_jack(x, y, w, h):
    """The Union Jack drawn into a w x h box at x, y. Five layers: field,
    white saltire, red saltire, white cross, red cross. Proportions are
    approximate but the read is unmistakable even at 20px."""
    sw, sh = w / 30.0, h / 21.0          # scale from the 30x21 reference
    def r(px, py, pw, ph, fill):
        return ('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s"/>'
                % (x + px * sw, y + py * sh, pw * sw, ph * sh, fill))
    def diag(width, fill):
        return ('<path d="M%.2f %.2f L%.2f %.2f M%.2f %.2f L%.2f %.2f" '
                'stroke="%s" stroke-width="%.2f" fill="none"/>'
                % (x, y, x + w, y + h, x + w, y, x, y + h, fill, width))
    return (r(0, 0, 30, 21, "#012169")
            + diag(4.2 * sw, "#ffffff")
            + diag(1.5 * sw, "#c8102e")
            + r(11.5, 0, 7, 21, "#ffffff") + r(0, 7, 30, 7, "#ffffff")
            + r(13, 0, 4, 21, "#c8102e") + r(0, 8.5, 30, 4, "#c8102e"))


def flag_svg(code, size=18):
    """A drawn flag for a 2-letter country code, as an inline SVG string.

    Returns markup, so callers must not escape it — the templates use the
    `flag_svg` global inside a `| safe`-free context by way of Markup.
    """
    from markupsafe import Markup, escape

    code = (code or "").lower()
    w, h = size, round(size * 0.7)
    spec = FLAG_ART.get(code) or (("h", []) if code in FLAG_DRAWN else None)
    rx = max(2, round(size * 0.14))
    # Size goes in a style attribute, not width/height: several context rules
    # in base.html set `svg { width: 15px }` and a stylesheet beats a
    # presentation attribute, so the attribute alone would be ignored.
    open_tag = (
        '<svg class="flag-svg" style="width:%dpx;height:%dpx" viewBox="0 0 30 21" '
        'role="img" aria-label="%s" preserveAspectRatio="none">'
        % (w, h, escape(COUNTRIES.get(code, code or "unknown")))
    )
    frame = ('<rect x=".5" y=".5" width="29" height="20" rx="2" fill="none" '
             'stroke="rgba(0,0,0,.45)"/></svg>')

    if spec is None:
        label = escape(code.upper() or "??")
        return Markup(
            '<span class="flag-plate" style="border-radius:%dpx;font-size:%dpx" '
            'title="%s">%s</span>'
            % (rx, max(8, round(size * 0.5)),
               escape(COUNTRIES.get(code, "Nationality not set")), label))

    # A drawn flag wins over the banded table: FLAG_ART still lists some
    # of these codes so the plate fallback never fires for them.
    drawn = FLAG_DRAWN.get(code)
    if drawn:
        return Markup(open_tag + drawn + frame)

    kind, cols = spec
    body = ""
    if kind in ("v", "h"):
        n = len(cols)
        for i, c in enumerate(cols):
            if kind == "v":
                body += '<rect x="%.3f" y="0" width="%.3f" height="21" fill="%s"/>' % (
                    30.0 * i / n, 30.0 / n, c)
            else:
                body += '<rect x="0" y="%.3f" width="30" height="%.3f" fill="%s"/>' % (
                    21.0 * i / n, 21.0 / n, c)
    elif kind == "q":
        body = ('<rect width="30" height="21" fill="%s"/>'
                '<rect width="13" height="9" fill="%s" opacity=".95"/>'
                % (cols[0], cols[1]))
    elif kind == "s":
        # Seven stripes read at this size where thirteen would smear.
        body = '<rect width="30" height="21" fill="%s"/>' % cols[1]
        for i in range(0, 7, 2):
            body += '<rect x="0" y="%d" width="30" height="3" fill="%s"/>' % (i * 3, cols[0])
        body += '<rect width="13" height="12" fill="%s"/>' % cols[2]
    elif kind == "uj":
        body = _union_jack(0, 0, 30, 21)
    elif kind == "cj":
        body = ('<rect width="30" height="21" fill="%s"/>' % cols[0]
                + _union_jack(0, 0, 14, 10)
                + ''.join('<circle cx="%s" cy="%s" r="1.1" fill="#fff"/>' % p
                          for p in (("22", "5"), ("26", "9"), ("21", "14"), ("25", "17"))))
    elif kind == "cl":
        body = ('<rect width="30" height="21" fill="#ffffff"/>'
                '<rect y="10.5" width="30" height="10.5" fill="#d52b1e"/>'
                '<rect width="10" height="10.5" fill="#0039a6"/>'
                '<circle cx="5" cy="5.25" r="1.8" fill="#fff"/>')
    elif kind == "cn":
        body = ('<rect width="30" height="21" fill="#de2910"/>'
                '<circle cx="6" cy="6" r="2.6" fill="#ffde00"/>'
                + ''.join('<circle cx="%s" cy="%s" r=".9" fill="#ffde00"/>' % p
                          for p in (("11", "3"), ("13", "6"), ("13", "9"), ("11", "12"))))
    elif kind == "d":
        body = ('<rect width="30" height="21" fill="%s"/>'
                '<path d="M0 0 L15 10.5 L0 21 Z" fill="%s"/>' % (cols[0], cols[1]))
    elif kind == "c":
        body = ('<rect width="30" height="21" fill="%s"/>'
                '<circle cx="15" cy="10.5" r="6" fill="%s"/>' % (cols[0], cols[1]))
    elif kind == "x":
        body = ('<rect width="30" height="21" fill="%s"/>'
                '<rect x="12.5" y="4" width="5" height="13" fill="%s"/>'
                '<rect x="8" y="8.5" width="14" height="4" fill="%s"/>'
                % (cols[0], cols[1], cols[1]))
    elif kind == "n":
        body = ('<rect width="30" height="21" fill="%s"/>'
                '<rect x="9" y="0" width="4.5" height="21" fill="%s"/>'
                '<rect x="0" y="8.25" width="30" height="4.5" fill="%s"/>'
                % (cols[0], cols[1], cols[1]))

    return Markup(open_tag + body + frame)


# Words that carry no identity, so they never become part of an initial.
_MARK_SKIP = {"the", "of", "and", "racing", "team", "motorsport", "motorsports",
              "sport", "sports", "automotive", "gp", "grand", "prix", "formula",
              "competition", "corse", "design", "movements"}


def mark_initials(name):
    """The one or two letters that stand for a name on a generated badge.

    'Formula X' keeps its X rather than collapsing to F, because the word
    Formula is what every championship here has in common and the letter
    after it is what tells them apart.
    """
    words = [w for w in "".join(
        c if (c.isalnum() or c.isspace()) else " " for c in (name or "")).split() if w]
    if not words:
        return "??"
    strong = [w for w in words if w.lower() not in _MARK_SKIP]
    # A lone trailing letter or number is the distinguishing token: keep the
    # word before it too, so "Formula X" reads FX rather than X.
    if len(words) > 1 and len(words[-1]) == 1:
        return (words[0][0] + words[-1][0]).upper()
    if not strong:
        strong = words
    if len(strong) == 1:
        return strong[0][:2].upper()
    return (strong[0][0] + strong[1][0]).upper()


def mark_hue(name):
    """A stable hue per name, so a team's generated badge never changes."""
    h = 0
    for ch in (name or ""):
        h = (h * 31 + ord(ch)) & 0xFFFFFFF
    return h % 360


@app.template_filter("nice")
def nice_label(value):
    """An enum value as a label: "dedicated-lane" reads "Dedicated lane".

    The stored values are a mix of styles — `street`, `open outdoor`,
    `dedicated-lane`, `TBD` — because they came from several documents.
    Normalising on display leaves the data as recorded while the page
    stops looking like three different databases.
    """
    v = (value or "").strip()
    if not v:
        return ""
    # The values actually in use, written the way they should read. The
    # generic fallback below covers anything added later.
    known = {
        "tbd": "To be decided", "n/a": "Not applicable",
        "closed outdoor": "Closed outdoor", "open outdoor": "Open outdoor",
        "semi-street": "Semi-street", "street": "Street", "stadium": "Stadium",
        "trackside": "Trackside", "dedicated-lane": "Dedicated lane",
        "open pitlane": "Open pitlane", "no pitlane": "No pitlane",
    }
    if v.lower() in known:
        return known[v.lower()]
    return v.replace("_", " ").capitalize()


@app.template_filter("unset")
def unset_label(value, word="Not entered"):
    """Say a field is empty rather than printing a dash that could mean
    anything. A blank in a reference database is a question, not a value."""
    from markupsafe import Markup, escape
    if value is None or (isinstance(value, str) and not value.strip()):
        return Markup('<span class="unset">%s</span>' % escape(word))
    return value


@app.template_filter("role")
def role_label(value):
    """A staff role as written. `capitalize` turns "ceo" into "Ceo".
    The stored `engineer` is the team's Technical Director (the user,
    2026-11-19: an engineer is someone else)."""
    v = (value or "").strip()
    return {"ceo": "CEO", "engineer": "Technical Director"}.get(v.lower(), v.capitalize())


def livery(color, name):
    """The colour that stands for a team in the UI.

    Its own livery when one is set; otherwise the stable hue its
    generated badge already uses, so the two never disagree. Only one
    team entry in the imported history has a real colour, so without the
    fallback every tinted row would come out the same shade and the
    colour would distinguish nothing.
    """
    c = (color or "").strip()
    return c if c else "hsl(%d, 58%%, 56%%)" % mark_hue(name or "")


def wordmark_svg(name, size=44, color=None, radius=None):
    """A drawn badge for a championship or franchise that has no logo file.

    Not a placeholder: it is the mark until someone uploads one, so it
    carries the same speed-streak motif as the rest of the UI and keeps a
    stable colour per name.
    """
    from markupsafe import Markup, escape

    label = mark_initials(name)
    hue = mark_hue(name)
    # Escaped: this is printed into an attribute, and a colour is a
    # stored value like any other.
    c1 = escape(color) if color else "hsl(%d 72%% 58%%)" % hue
    c2 = escape(color) if color else "hsl(%d 68%% 38%%)" % ((hue + 34) % 360)
    # From what the gradient draws, so it is the same on every start (hash()
    # is salted per process) and two marks share an id only if identical.
    import zlib
    uid = "wm%08x" % zlib.crc32(("%s|%s|%s" % (label, c1, c2)).encode())
    r = radius if radius is not None else round(size * 0.26)
    fs = size * (0.44 if len(label) > 1 else 0.56)

    return Markup(
        '<svg class="mark-svg" style="width:%dpx;height:%dpx" viewBox="0 0 64 64" '
        'role="img" aria-label="%s">'
        '<defs><linearGradient id="%s" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/>'
        '</linearGradient>'
        # The decoration is drawn wider than the plate on purpose, so it
        # runs off the edges instead of stopping short. Without this clip
        # it also fills the rounded corners the plate cuts away, and the
        # mark reads as a rounded square with square corners pinned to it.
        '<clipPath id="p%s"><rect width="64" height="64" rx="%d"/></clipPath>'
        '</defs>'
        '<g clip-path="url(#p%s)">'
        '<rect width="64" height="64" rx="%d" fill="url(#%s)"/>'
        '<path d="M-4 44 L34 30 L26 40 L70 26 L70 64 L-4 64 Z" fill="#000" opacity=".16"/>'
        '<path d="M2 20 L30 12 L22 20 L46 14" stroke="#fff" stroke-opacity=".38" '
        'stroke-width="2.6" fill="none" stroke-linecap="round"/>'
        '<text x="32" y="32" text-anchor="middle" dominant-baseline="central" '
        'font-family="Segoe UI, Helvetica Neue, Arial, sans-serif" font-size="%.1f" '
        'font-weight="900" font-style="italic" fill="#fff" '
        'letter-spacing="-1">%s</text>'
        '</g></svg>'
        % (size, size, escape(name or "Unnamed"), uid, c1, c2,
           uid, round(r * 64.0 / max(size, 1)), uid,
           round(r * 64.0 / max(size, 1)), uid, fs * 64.0 / max(size, 1),
           escape(label)))


def badge(row, name_field, size=44, color=None):
    """An uploaded logo where one exists, a drawn wordmark where it does not."""
    from markupsafe import Markup, escape

    try:
        fname = row["logo_image"]
    except (KeyError, IndexError, TypeError):
        fname = None
    name = row[name_field] if row is not None else ""
    if fname:
        return Markup(
            '<img class="badge-img" style="width:%dpx;height:%dpx" src="%s" alt="%s">'
            % (size, size, escape(url_for("uploaded_file", filename=fname)),
               escape(name or "")))
    return wordmark_svg(name, size, color)


app.jinja_env.globals.update(
    LEAGUES=LEAGUES, COMPLEXITY_LABELS=COMPLEXITY_LABELS,
    DIFFICULTY_LABELS=DIFFICULTY_LABELS, CIRCUIT_TYPES=CIRCUIT_TYPES,
    PITLANE_TYPES=PITLANE_TYPES, CONTRACT_ROLES=CONTRACT_ROLES,
    DRIVER_STATUSES=DRIVER_STATUSES, QUARTERS=QUARTERS,
    SPONSOR_TIERS=SPONSOR_TIERS, COUNTRIES=COUNTRIES, LOAN_TYPES=LOAN_TYPES,
    flag_svg=flag_svg, condition=condition,
    STAFF_ROLES=STAFF_ROLES, STAFF_STATUSES=STAFF_STATUSES,
    badge=badge, livery=livery, APP_VERSION=APP_VERSION,
)
app.jinja_env.filters["flagsvg"] = flag_svg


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

# Galleries are the first feature that invites uploading pictures by the
# handful, so the request body finally gets a ceiling. Werkzeug enforces
# it before the file reaches disk; without the handler it answers with a
# raw 413 page instead of the app's own flash.
app.config["MAX_CONTENT_LENGTH"] = 8 * MAX_UPLOAD_BYTES


def _error_page(code, title, text):
    """A wrong turn, shown inside the app with the way back - not the
    browser's bare "Not Found" on white, with no bar and nowhere to go."""
    try:
        return render_template("fw_error.html", code=code, title=title, text=text), code
    except Exception:                             # noqa: BLE001 - last resort
        # The page frame itself needs the database. If that is what broke,
        # say so plainly rather than fail a second time.
        return ("<!doctype html><title>%s</title><body style='font:16px sans-serif;"
                "background:#111;color:#f2f2f2;padding:48px'><h1>%s</h1><p>%s</p>"
                "<p><a style='color:#fff' href='/'>Back to the front page</a></p>"
                % (title, title, text)), code


@app.before_request
def _own_forms_only():
    """Refuse a form post that came from another website.

    The app has no login because it answers to one person on one machine.
    But a browser will send a form to 127.0.0.1 from ANY page that is open
    in it, and the app could not tell the difference: on 2026-11-15 a
    delete posted with another site's address in its Origin header went
    through. A browser states where a post comes from; if it names
    somewhere that is not this app, the post is refused before any route
    sees it. No Origin at all is the test client or a script on this
    machine, which is not what this guards against.
    """
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return None
    origin = request.headers.get("Origin")
    if origin is None:
        return None
    if urlsplit(origin).netloc == request.host:
        return None
    return _error_page(403, "That did not come from this app",
                       "A form was sent here from another page, so it was "
                       "refused and nothing was changed. Use the app's own "
                       "pages to make changes.")


RACE_CONTROL = "/race-control"


@app.before_request
def _forward_old_addresses():
    """Race control moved under /race-control in 3.0 (PLAN.md section 3).

    Each handler keeps its 1.6 and 2.0 address as a second route, written
    above the new one so that url_for builds the new one (the rule nearest
    the function is registered first, and the first is the one built). A
    page opened at an old address is forwarded to its new one, query and
    all; a form posted to an old address is still saved, so a page left
    open from before the move loses nothing."""
    rule = request.url_rule
    if rule is None or request.method not in ("GET", "HEAD") \
            or rule.rule.startswith(RACE_CONTROL):
        return None
    if not any(r.rule.startswith(RACE_CONTROL)
               for r in app.url_map.iter_rules(request.endpoint)):
        return None
    return redirect(url_for(request.endpoint, **(request.view_args or {}),
                            **request.args.to_dict(flat=False)))


@app.errorhandler(404)
def _not_found(_e):
    return _error_page(404, "That page is not here",
                       "The address may be mistyped, or what it named has been "
                       "deleted since the link was made.")


@app.errorhandler(405)
def _not_allowed(_e):
    return _error_page(405, "That address only takes a form",
                       "It is where a form is sent, not a page to open. "
                       "Go back and use the button on the page it belongs to.")


@app.errorhandler(500)
def _crashed(_e):
    return _error_page(500, "Something went wrong on this page",
                       "Nothing was saved by this request. The window that "
                       "runs IFMA shows what happened; the rest of the app "
                       "still works.")


@app.errorhandler(413)
def _too_large(_e):
    flash("That upload is too large - %d MB is the limit per file."
          % (MAX_UPLOAD_BYTES // (1024 * 1024)), "warn")
    return redirect(request.referrer or url_for("index")), 302


# A colour the app stores: #rgb or #rrggbb, nothing else. A colour box
# took any text, and that text is printed into style attributes and into
# the drawn badges - so a stray quote broke the page it was shown on, and
# anything after it arrived as markup.
COLOUR = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
NOT_A_COLOUR = ("'%s' is not a colour the app can use - write it as #rgb or "
                "#rrggbb. Nothing was changed.")


def clean_colour(raw):
    """The colour, or None for a blank box or anything that is not one."""
    v = (raw or "").strip()
    return v if COLOUR.match(v) else None


def posted_colour(key, keep=None):
    """A colour field as posted: the colour, None for a blank box, and for
    text that is not a colour a message and `keep` - what was there."""
    raw = (request.form.get(key, "") or "").strip()
    if not raw:
        return None
    if COLOUR.match(raw):
        return raw
    flash("'%s' is not a colour the app can use - write it as #rgb or "
          "#rrggbb. The colour was left as it was." % raw[:40], "warn")
    return keep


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


# Prestige tiers. Thresholds and colours live here; the five NAMES are
# settings, so each vocabulary can be renamed without touching code.
# Constructors lineages and staff keep separate names on purpose - they measure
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


# Constructor and manufacturer prestige, restored from 1.6 (d4bb0d0) for the
# Paddock of 3.0 (PLAN.md 4.6, 4.7). 1.6 fed them the stored totals; 3.0 hands
# them the figures counted from the results (fw_data.franchise_figures and
# maker_figures), under the same names, so the formula is unchanged. The tier
# colours are 1.6's and are not painted (PLAN.md section 6): the tier is said
# in words.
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


def prestige_rank(score):
    """Map a prestige score to a label + colour tier (franchises, makers)."""
    return _rank_from(FRANCHISE_TIERS, score)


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
    """True when two (year_id, quarter) ranges share any ground.

    Each bound is a (year NUMBER, quarter) tuple, or None for open-ended:
    a None start reaches back indefinitely, a None end means still
    running. The number is what means "when" - year.id agreed with it
    only until the calendar grew downwards to hold year 0, and a year 0
    inserted today carries the HIGHEST id of all.

    Two ranges overlap when each starts on or before the other ends.
    """
    if a_start is not None and b_end is not None and a_start > b_end:
        return False
    if b_start is not None and a_end is not None and b_start > a_end:
        return False
    return True


def year_order(year_id):
    """The year NUMBER behind a year id, for comparing two positions.

    Row ids ran in step with year numbers right up until the calendar
    had to hold year 0 - GP-Sprint season 1, which ran before Formula X
    existed - and that row took the highest id in the table. Anything
    that asks "which of these came first" has to ask the number.
    """
    cache = g.setdefault("_year_order", None)
    if cache is None:
        # year_number arrived in a migration, so a row can still be
        # missing one. Fall back to the id, which is exactly what
        # ordering used before the column existed - returning None makes
        # every comparison silently equal instead of loudly wrong.
        cache = {r["id"]: (r["year_number"] if r["year_number"] is not None
                           else r["id"])
                 for r in get_flask_db().execute(
                     "SELECT id, year_number FROM year")}
        g._year_order = cache
    return cache.get(year_id, year_id)


def season_span(season):
    """(start, end) position pair for a season row. A season may run into a
    later year, in which case end_year_id carries it."""
    start = (year_order(season["year_id"]), season["start_quarter"] or 1)
    end = (year_order(season["end_year_id"] or season["year_id"]),
           season["end_quarter"] or 4)
    return start, end


def appointment_span(appt):
    """(start, end) position pair for an appointment row.

    A null end_year_id means still in post, which is what makes an open
    appointment cover every future season with nothing to re-enter."""
    start = (None if appt["start_year_id"] is None
             else (year_order(appt["start_year_id"]), appt["start_quarter"] or 1))
    end = (None if appt["end_year_id"] is None
           else (year_order(appt["end_year_id"]), appt["end_quarter"] or 4))
    return start, end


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
    """Prestige score from results earned while the staff member was in post.

    Cached per request: the staff list asks for this once for the tier
    label and again for the score itself."""
    memo = g.setdefault("_staff_prestige", {})
    if staff_id in memo:
        return memo[staff_id]
    r = staff_record(staff_id)
    memo[staff_id] = prestige_score(r["wcc"], r["wdc"], r["wins"],
                                    r["podiums"], r["seasons"])
    return memo[staff_id]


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
    team_entry_stats=team_entry_stats,
    staff_tier=staff_tier,
)


# ---------------------------------------------------------------------------
# Settings helpers
# ---------------------------------------------------------------------------
SETTING_DEFAULTS = {
    "points_scheme": DEFAULT_POINTS_SCHEME,
    **{f"tier{t}_champion_points": v for t, v in
       zip(range(1, 6), ["100", "80", "60", "40", "20"])},
    **{f"tier{t}_prize": v for t, v in
       zip(range(1, 6), ["10000000", "5000000", "2500000", "1000000", "500000"])},
    # Prestige tier names. Two separate vocabularies on purpose.
    **{key: fallback for _t, key, fallback, _c in FRANCHISE_TIERS},
    **{key: fallback for _t, key, fallback, _c in STAFF_TIERS},
    # Dashboard presentation.
    "dash_wallpaper": "",          # blank = the ambient gradient, no photo
    "dash_motion": "drift",        # drift | rain | speed | off
    "dash_borders": "0",           # widget outlines on the dashboard
    "news_wallpaper": "",          # backdrop behind the newsstand
    # The money rules at season end. Off: parked (see money_on()).
    "money_on": "0",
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
    """Store one setting - unless it already stands at that value.

    A setting nobody has changed has no row: get_setting() answers with
    the built-in default. Saving the Settings page used to write a row for
    every field on it, so the first untouched save turned fourteen
    defaults into fourteen stored values, which then stopped following
    the defaults they were copies of.
    """
    value = str(value)
    if value == get_setting(key):
        return
    get_flask_db().execute(
        "INSERT INTO app_setting (key, value) VALUES (?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (key, value),
    )


# What a page asks before it prints a figure a record may disagree with.
app.jinja_env.globals["record_flag"] = record_flag


# ---------------------------------------------------------------------------
# Standings computation
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Flask-managed database connection  (auto-closed on teardown)
# ---------------------------------------------------------------------------
def search_rows(rows, q, *fields):
    """Rows whose any named field contains `q`, case-insensitively.

    Tolerant of fields a given query did not select, so one call site
    can name every plausible column without knowing which of them the
    route happens to fetch.
    """
    q = (q or "").strip().lower()
    if not q:
        return rows
    out = []
    for r in rows:
        keys = r.keys() if hasattr(r, "keys") else []
        for f in fields:
            v = r[f] if f in keys else None
            if v is not None and q in str(v).lower():
                out.append(r)
                break
    return out


def get_flask_db():
    """Return the request-scoped DB connection, creating one if needed."""
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


# The scoring engine reads the database through this same function, so the
# tests' redirect reaches it and a request holds one connection.
engine.bind(get_flask_db)


@app.teardown_appcontext
def close_connection(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


# ===========================================================================
#  CORE BUSINESS LOGIC
# ===========================================================================

def money_on():
    """True when the money rules are in play.

    Money - salaries, budgets, loans, prize money, driver value - is a
    layer on top of the record, and it has never been fed: every salary
    is 0 and there is no loan. It is parked behind one switch in Settings
    (the user's decision, 2026-11-16). Parked, ending a season changes no
    budget and no driver's value; what is stored is still shown.
    """
    return get_setting("money_on") == "1"


def _end_season_money(db, season, events):
    """The money rules of a season end, for each of its entries: sponsor
    income in, earlier loans repaid, salaries paid, the 1.5 M value floor,
    and an emergency loan for a budget left below zero. Only when the
    money switch is on. Writes; does not commit."""
    season_id, year_id = season["id"], season["year_id"]
    team_entries = db.execute(
        "SELECT * FROM team_entry WHERE season_id = ?", (season_id,)).fetchall()

    # Loans already repaid in this run: the same franchise can have
    # entries in more than one championship.
    repaid_loan_ids = set()

    for te in team_entries:
        te_id = te["id"]
        budget = te["current_budget"]

        sponsor_income = db.execute(
            "SELECT COALESCE(SUM(amount_per_season), 0) AS total FROM sponsor "
            "WHERE team_entry_id = ? AND status = 'active'", (te_id,)
        ).fetchone()["total"]
        if sponsor_income:
            budget += sponsor_income
            events.append(
                f"Team '{te['team_name']}' received {sponsor_income:,.0f} "
                f"in sponsorship income.")

        prior_loans = db.execute("""
            SELECT loan.* FROM loan
            JOIN team_entry ON loan.team_entry_id = team_entry.id
            WHERE team_entry.franchise_id = ?
              AND team_entry.season_id != ?
              AND loan.is_paid = 0
        """, (te["franchise_id"], season_id)).fetchall()
        for loan in prior_loans:
            if loan["id"] in repaid_loan_ids:
                continue
            repaid_loan_ids.add(loan["id"])
            repayment = loan["principal_amount"] * (1 + loan["interest_rate"])
            budget -= repayment
            db.execute("UPDATE loan SET is_paid = 1 WHERE id = ?", (loan["id"],))
            events.append(
                f"Team '{te['team_name']}' repaid loan #{loan['id']} "
                f"({repayment:,.0f} total incl. interest).")

        for con in db.execute(
                "SELECT * FROM contract WHERE team_entry_id = ?", (te_id,)).fetchall():
            driver = db.execute(
                "SELECT * FROM driver WHERE id = ?", (con["driver_id"],)).fetchone()
            drv_value = driver["base_value"]
            budget -= con["salary"]

            if drv_value < 0:
                # The team pays the debt off. The rule also says the driver
                # sits the next season out; nothing stores that ban, so the
                # line says so rather than announce one.
                debt = abs(drv_value)
                budget -= debt
                db.execute("UPDATE driver SET base_value = ? WHERE id = ?",
                           (DRIVER_MIN_VALUE, driver["id"]))
                events.append(
                    f"[WARNING] Driver '{driver['full_name']}' had NEGATIVE value "
                    f"({drv_value:,.0f}).  Team '{te['team_name']}' paid {debt:,.0f} "
                    f"debt.  The debt rule keeps the driver out of the next season; "
                    f"the app does not record that ban.")
            elif drv_value < DRIVER_MIN_VALUE:
                shortfall = DRIVER_MIN_VALUE - drv_value
                budget -= shortfall
                db.execute("UPDATE driver SET base_value = ? WHERE id = ?",
                           (DRIVER_MIN_VALUE, driver["id"]))
                events.append(
                    f"Driver '{driver['full_name']}' value was {drv_value:,.0f} "
                    f"(below 1.5 M).  Team '{te['team_name']}' covered shortfall "
                    f"of {shortfall:,.0f}.  Value reset to 1.5 M.")

        db.execute("UPDATE team_entry SET current_budget = ? WHERE id = ?",
                   (budget, te_id))

        if budget < 0:
            loan_amount = abs(budget)
            db.execute(
                "INSERT INTO loan (team_entry_id, principal_amount, interest_rate, "
                "is_paid, loan_type, taken_year_id, taken_quarter) "
                "VALUES (?, ?, ?, 0, 'emergency', ?, ?)",
                (te_id, loan_amount, EMERGENCY_LOAN_RATE,
                 year_id, season["end_quarter"]))
            db.execute("UPDATE team_entry SET current_budget = 0 WHERE id = ?", (te_id,))
            events.append(
                f"[ALERT] Team '{te['team_name']}' had negative budget.  "
                f"Emergency loan of {loan_amount:,.0f} issued at "
                f"{EMERGENCY_LOAN_RATE*100:.0f}% interest.")


def _end_season_core(db, season, money):
    """Everything ending a season does. Writes, does not commit, and says
    nothing to the newsroom. Returns the lines that say what it did.

    Kept apart from the commit so that the preview can run THIS, read off
    what changed, and take it back: what the preview shows and what the
    button does are one piece of code and cannot disagree.

    It used to file its own lines in the newsroom - "Season #20 has been
    officially completed." - with no masthead, beside 477 headlines the
    user wrote. It files nothing now. Stories are the user's.
    """
    season_id = season["id"]
    events = []
    era = db.execute("SELECT * FROM era WHERE id = ?", (season["era_id"],)).fetchone()
    championship_id = era["championship_id"] if era else None

    if money:
        _end_season_money(db, season, events)

    # Career totals of everyone who raced it, rebuilt from their results.
    recompute_driver_stats(r["driver_id"] for r in db.execute(
        "SELECT DISTINCT rr.driver_id FROM race_result rr "
        "JOIN race r ON rr.race_id = r.id WHERE r.season_id = ?", (season_id,)).fetchall())

    # The lineages and engine makers that raced it, for the same rebuild.
    fids, mids = set(), set()
    for te in db.execute(
            "SELECT DISTINCT te.franchise_id, te.manufacturer_id FROM race_result rr "
            "JOIN race r ON rr.race_id = r.id "
            "JOIN team_entry te ON te.id = rr.team_entry_id "
            "WHERE r.season_id = ?", (season_id,)).fetchall():
        if te["franchise_id"]:
            fids.add(te["franchise_id"])
        if te["manufacturer_id"]:
            mids.add(te["manufacturer_id"])

    driver_standings, team_standings, _, _ = compute_standings(season_id, 1.0)
    if driver_standings:
        champ_row = db.execute(
            "SELECT tier FROM championship WHERE id = ?", (championship_id,)
        ).fetchone() if championship_id else None
        tier = champ_row["tier"] if champ_row else 3
        tier = tier if tier in LEAGUES else 3

        champ_driver = driver_standings[0]
        # The title's licence points come from the licence table for this
        # league's class, like every other SLP in the app.
        title_slp = slp_for_championship(
            SLP_BY_LEAGUE.get(tier, SLP_DEFAULT_CLASS), 1, len(driver_standings))
        events.append(
            f"[OK] {champ_driver['name']} is champion "
            f"({champ_driver['points']} pts) and receives {title_slp} SLP.")

        _tranks, torder = constructor_ranks(season_id, team_standings)
        if torder:
            champ_team = next((r for r in team_standings if r["id"] == torder[0]),
                              None) or {"id": torder[0], "name": "", "points": 0}
            te_row = db.execute(
                "SELECT franchise_id, team_name FROM team_entry WHERE id = ?",
                (champ_team["id"],)).fetchone()
            if te_row and te_row["franchise_id"]:
                fids.add(te_row["franchise_id"])
            name = champ_team["name"] or (te_row["team_name"] if te_row else "")
            if money:
                prize = float(get_setting(f"tier{tier}_prize") or 0)
                db.execute(
                    "UPDATE team_entry SET current_budget = current_budget + ? WHERE id = ?",
                    (prize, champ_team["id"]))
                events.append(
                    f"[OK] {name} wins the Teams' title and a {prize:,.0f} prize.")
            else:
                events.append(f"[OK] {name} wins the Teams' title.")

    db.execute("UPDATE season SET is_completed = 1 WHERE id = ?", (season_id,))
    # A finished season has champions; nothing memoised knew that yet.
    invalidate_standings()

    # After the season is closed, so the title just won is counted, and
    # derived rather than added to.
    recompute_constructor_stats(fids, mids)
    recompute_slp()
    return events


def process_season_end(season_id, money=None):
    """End a season and commit. `money` forces the money rules on or off;
    left alone it follows the switch in Settings.

    The page that ends a season goes through end_season(), which also
    takes a snapshot and records what changed so it can be undone. This
    is the bare routine, for the tests and for a script.

    Returns {"season_id", "events"} or {"error"}.
    """
    db = get_flask_db()
    season = db.execute("SELECT * FROM season WHERE id = ?", (season_id,)).fetchone()
    if season is None:
        return {"error": "Season not found."}
    if season["is_completed"]:
        return {"error": "Season is already completed."}
    events = _end_season_core(db, season, money_on() if money is None else money)
    db.commit()
    events.append("[OK] Season end processing complete.")
    return {"season_id": season_id, "events": events}


# ---------------------------------------------------------------------------
# What an ending changes: read before, read after, compare
# ---------------------------------------------------------------------------
def season_end_state(db):
    """Every stored value a season end can touch, as it stands now."""
    def rows(sql):
        return db.execute(sql).fetchall()
    return {
        "budget": {r["id"]: (r["team_name"], r["current_budget"]) for r in rows(
            "SELECT id, team_name, current_budget FROM team_entry")},
        "value": {r["id"]: (r["full_name"], r["base_value"]) for r in rows(
            "SELECT id, full_name, base_value FROM driver")},
        "licence": {r["id"]: (r["full_name"], r["total_slp"]) for r in rows(
            "SELECT id, full_name, total_slp FROM driver")},
        "career": {r["id"]: (r["full_name"], (r["stat_races"], r["stat_wins"],
                                               r["stat_podiums"], r["stat_dnf"]))
                   for r in rows("SELECT id, full_name, stat_races, stat_wins, "
                                 "stat_podiums, stat_dnf FROM driver")},
        "lineage": {r["id"]: (r["original_name"], (r["stat_total_wins"],
                                                    r["stat_total_podiums"],
                                                    r["stat_championships"]))
                    for r in rows("SELECT id, original_name, stat_total_wins, "
                                  "stat_total_podiums, stat_championships FROM franchise")},
        "loan": {r["id"]: (r["team_entry_id"], r["principal_amount"], r["is_paid"],
                           r["loan_type"])
                 for r in rows("SELECT id, team_entry_id, principal_amount, is_paid, "
                               "loan_type FROM loan")},
        "stories": db.execute("SELECT COUNT(*) FROM news_log").fetchone()[0],
    }


def season_end_changes(before, after):
    """What moved between two states, as lists a page can print:
    [(id, name, was, now)] for budgets, values, licence, career totals
    and lineages; loans repaid and loans made; stories filed."""
    def moved(key):
        out = []
        for i, (name, now) in after[key].items():
            was = before[key].get(i, (name, None))[1]
            if was != now:
                out.append((i, name, was, now))
        return sorted(out, key=lambda r: r[1] or "")
    return {
        "budgets": moved("budget"), "values": moved("value"),
        "licence": moved("licence"), "career": moved("career"),
        "lineages": moved("lineage"),
        "loans_repaid": sorted(i for i, l in after["loan"].items()
                               if l[2] and i in before["loan"] and not before["loan"][i][2]),
        "loans_made": sorted(i for i in after["loan"] if i not in before["loan"]),
        "stories": after["stories"] - before["stories"],
    }


def season_end_missing(db, season_id):
    """What a season still lacks before it is ended: [{level, text}].

    `stop` is something that makes the ending meaningless - no calendar,
    no result at all - and has to be confirmed in words. `warn` is worth
    a look and does not stand in the way: a round still empty, a round
    with no winner, a place two drivers share.
    """
    rounds = db.execute("""
        SELECT race.id, race.round_number AS n, race.is_cancelled,
               circuit.name AS circuit,
               (SELECT COUNT(*) FROM race_result rr WHERE rr.race_id = race.id) AS results,
               (SELECT COUNT(*) FROM race_result rr WHERE rr.race_id = race.id
                  AND rr.finish_position = 1 AND rr.status = 'classified') AS winners
        FROM race JOIN circuit ON circuit.id = race.circuit_id
        WHERE race.season_id = ? ORDER BY race.round_number""", (season_id,)).fetchall()
    live = [r for r in rounds if not r["is_cancelled"]]
    out = []

    def names(rs):
        shown = ", ".join("round %d (%s)" % (r["n"], r["circuit"]) for r in rs[:6])
        return shown + (" and %d more" % (len(rs) - 6) if len(rs) > 6 else "")

    if not live:
        out.append({"level": "stop", "text": "The season has no calendar: there is "
                    "no round to end it on."})
    elif not any(r["results"] for r in live):
        out.append({"level": "stop", "text": "No round has a result. Ending it now "
                    "would close a season nobody raced."})
    else:
        empty = [r for r in live if not r["results"]]
        if empty:
            out.append({"level": "warn", "text": "%d round%s with no result: %s. Enter "
                        "them, or mark a round that was never run as cancelled." % (
                            len(empty), "" if len(empty) == 1 else "s", names(empty))})
        no_win = [r for r in live if r["results"] and not r["winners"]]
        if no_win:
            out.append({"level": "warn", "text": "No winner recorded in %s." % names(no_win)})
    # A round marked a dead heat shares its place on purpose.
    shared = db.execute("""
        SELECT ra.round_number AS n, rr.finish_position AS pos, COUNT(*) AS c
        FROM race_result rr JOIN race ra ON ra.id = rr.race_id
        WHERE ra.season_id = ? AND rr.status = 'classified' AND ra.dead_heat = 0
          AND rr.finish_position IS NOT NULL
        GROUP BY rr.race_id, rr.finish_position HAVING c > 1
        ORDER BY ra.round_number, rr.finish_position""", (season_id,)).fetchall()
    if shared:
        out.append({"level": "warn", "text": "A finishing place is shared in %s. Both "
                    "drivers are given its points." % ", ".join(
                        "round %d (place %d)" % (s["n"], s["pos"]) for s in shared[:8])})
    lonely = db.execute(
        "SELECT COUNT(*) FROM team_entry WHERE season_id = ? AND id NOT IN "
        "(SELECT team_entry_id FROM contract)", (season_id,)).fetchone()[0]
    if lonely:
        out.append({"level": "warn", "text": "%d season entr%s no driver signed." % (
            lonely, "y has" if lonely == 1 else "ies have")})
    return out


def season_end_preview(season_id):
    """What ending this season would do, found by doing it and taking it
    back.

    The ending runs for real inside a savepoint, the state is read before
    and after, and the savepoint is rolled back. So the preview is not a
    description of the routine kept in step by hand: it is the routine.
    Returns {"events", "changes", "titles"}.
    """
    db = get_flask_db()
    season = db.execute("SELECT * FROM season WHERE id = ?", (season_id,)).fetchone()
    before = season_end_state(db)
    db.execute("SAVEPOINT season_end_preview")
    try:
        events = _end_season_core(db, season, money_on())
        after = season_end_state(db)
        titles = _season_title_names(db, season_id)
    finally:
        db.execute("ROLLBACK TO season_end_preview")
        db.execute("RELEASE season_end_preview")
        # Everything memoised during the run described a finished season.
        invalidate_standings()
    # Whose season it is. A stored total can also be out of date for a
    # driver who was never in it - a rule changed since it was last rebuilt
    # - and the ending rebuilds those too; the page lists them apart, or
    # "ending season 20 changes Bruno Senna" reads as a fault.
    in_season = {r[0] for r in db.execute(
        "SELECT driver_id FROM contract WHERE team_entry_id IN "
        "(SELECT id FROM team_entry WHERE season_id = ?) "
        "UNION SELECT rr.driver_id FROM race_result rr JOIN race ra ON ra.id = rr.race_id "
        "WHERE ra.season_id = ?", (season_id, season_id))}
    return {"events": events, "changes": season_end_changes(before, after),
            "titles": titles, "in_season": in_season}


def _season_title_names(db, season_id):
    """Who took the titles of a finished season: {"wdc", "wcc", "crown"},
    names or None."""
    won = season_titles().get(season_id) or {}
    wdc = db.execute("SELECT full_name FROM driver WHERE id = ?",
                     (won.get("wdc"),)).fetchone() if won.get("wdc") else None
    wcc = db.execute("SELECT team_name FROM team_entry WHERE id = ?",
                     (won.get("wcc"),)).fetchone() if won.get("wcc") else None
    crown = bool(won.get("wcc")) and all(team_entry_titles(won["wcc"], season_id))
    return {"wdc": wdc["full_name"] if wdc else None,
            "wcc": wcc["team_name"] if wcc else None, "crown": crown}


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
        return "Season entry not found."

    if te["current_budget"] < 0:
        return "Team is in debt -- voluntary loans are not available (emergency loan required)."

    when = db.execute("""
        SELECT s.year_id, s.start_quarter FROM team_entry te
        JOIN season s ON te.season_id = s.id WHERE te.id = ?
    """, (team_entry_id,)).fetchone()
    db.execute(
        "INSERT INTO loan (team_entry_id, principal_amount, interest_rate, "
        "is_paid, loan_type, taken_year_id, taken_quarter) "
        "VALUES (?, ?, ?, 0, 'voluntary', ?, ?)",
        (team_entry_id, amount, VOLUNTARY_LOAN_RATE,
         when["year_id"] if when else None,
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

def _safe_delete(table, pk_col, pk_val, redirect_target, **values):
    """Delete a row, handling FK constraint violations gracefully.

    `values` are passed to url_for, so a delete can return to a page that
    needs an argument - a season's championship hub, say, which is the only
    place left that still knows the season existed."""
    db = get_flask_db()
    try:
        db.execute(f"DELETE FROM {table} WHERE {pk_col} = ?", (pk_val,))
        db.commit()
        flash(f"Record deleted from {table}.", "ok")
    except sqlite3.IntegrityError:
        flash("Cannot delete: this record has dependent data. Remove child records first.", "warn")
    return redirect(url_for(redirect_target, **values))


# ===========================================================================
#  ROUTES -- Dashboard & Navigation
# ===========================================================================

@app.route("/index")
def index():
    """The 1.6 dashboard is gone: the home page is fw_views.home, at "/".
    The name stays, so that url_for('index') still builds where it is used."""
    return redirect(url_for("fw.home"))


@app.route("/entry")
def entry():
    """The 1.6 quick-entry hub, forwarded: the Workshop is that page now."""
    return redirect(url_for("fw.workshop"))


@app.route("/world")
def world():
    """The 1.6 hub of the record's lists, forwarded to the Workshop."""
    return redirect(url_for("fw.workshop"))


# "/paddock" was 1.6's hub of people and teams, forwarded to the Workshop in
# 2.0. In 3.0 it is the Paddock door (fw_views.paddock).


# ===========================================================================
#  YEARS
# ===========================================================================

def timeline_model(only_championship=None):
    """Every championship as a lane, in year-fraction coordinates.

    A season that starts in Q3 of year 4 sits at x = 3.5 and a full year
    is 1.0 wide, so the template needs one pixels-per-year number and
    nothing else: compact and exploded are the same markup at two values
    of it. Pass only_championship to build a single-lane model for a hub.
    """
    db = get_flask_db()
    years = db.execute("SELECT * FROM year ORDER BY year_number").fetchall()
    yidx = {y["id"]: i for i, y in enumerate(years)}

    seasons = db.execute("""
        SELECT season.*, era.name AS era_name, era.id AS eid,
               era.championship_id AS cid
        FROM season JOIN era ON season.era_id = era.id
        ORDER BY era.championship_id, season.season_number
    """).fetchall()
    champs = db.execute("""
        SELECT c.*, (SELECT COUNT(*) FROM era e JOIN season s ON s.era_id = e.id
                     WHERE e.championship_id = c.id) AS season_count
        FROM championship c
    """).fetchall()
    eras = db.execute("SELECT * FROM era ORDER BY championship_id, id").fetchall()

    # Era colours are indexed within their own championship, so a series
    # keeps the same palette here as on its hub.
    era_color, seen = {}, {}
    for e in eras:
        n = seen.get(e["championship_id"], 0)
        era_color[e["id"]] = ERA_PALETTE[n % len(ERA_PALETTE)]
        seen[e["championship_id"]] = n + 1

    # Not `g`: that is the Flask request global, imported at module
    # scope, and binding it here makes it a LOCAL for the whole
    # function - so the next line anyone adds that reads g raises
    # UnboundLocalError at the top of the function, nowhere near the edit.
    pics = {"c": {}, "s": {}}
    for img in db.execute("SELECT * FROM gallery_image ORDER BY sort_order, id"):
        key = "s" if img["season_id"] else "c"
        pics[key].setdefault(img["season_id"] or img["championship_id"], []).append(
            url_for("uploaded_file", filename=img["image"]))

    def span(s):
        """(start, end) of one season in year fractions."""
        if s["year_id"] not in yidx:
            return None
        a = yidx[s["year_id"]] + ((s["start_quarter"] or 1) - 1) / 4.0
        ey = s["end_year_id"] if s["end_year_id"] in yidx else s["year_id"]
        b = yidx[ey] + (s["end_quarter"] or 4) / 4.0
        return (a, max(b, a + 0.25))

    by_champ = {}
    for s in seasons:
        sp = span(s)
        if sp:
            by_champ.setdefault(s["cid"], []).append((s, sp))

    lanes_in = []
    for c in champs:
        if only_championship and c["id"] != only_championship:
            continue
        rows = by_champ.get(c["id"], [])
        if not rows:
            continue
        x0 = min(sp[0] for _, sp in rows)
        x1 = max(sp[1] for _, sp in rows)
        width = max(x1 - x0, 0.25)
        tier = c["tier"] if c["tier"] in LEAGUES else 3
        accent = c["accent_color"] or LEAGUES[tier][1]

        # Era boundaries as percentages of this championship's own span,
        # so the ramp is invariant under zoom: the line paints one
        # gradient and the colour turns over where the era does.
        eb = []
        for _, e in sorted(
                {r[0]["eid"]: r[0] for r in rows}.items(),
                key=lambda kv: min(sp[0] for s2, sp in rows if s2["eid"] == kv[0])):
            mine = [sp for s2, sp in rows if s2["eid"] == e["eid"]]
            eb.append({"id": e["eid"], "name": e["era_name"],
                       "color": era_color[e["eid"]],
                       "a": (min(m[0] for m in mine) - x0) / width,
                       "b": (max(m[1] for m in mine) - x0) / width})
        stops = []
        for i, e in enumerate(eb):
            lo = 0.0 if i == 0 else e["a"] * 100 + 3
            hi = 100.0 if i == len(eb) - 1 else e["b"] * 100 - 3
            stops.append("%s %.2f%%, %s %.2f%%" % (e["color"], lo, e["color"], hi))

        ss = []
        for s, sp in sorted(rows, key=lambda r: r[1][0]):
            ss.append({
                "id": s["id"], "n": s["season_number"],
                "x": round(sp[0], 4), "w": round(sp[1] - sp[0], 4),
                "era": s["era_name"], "color": era_color[s["eid"]],
                "done": bool(s["is_completed"]),
                "live": not s["is_completed"],
                "year": years[int(sp[0])]["year_number"] if int(sp[0]) < len(years) else None,
                "pics": pics["s"].get(s["id"], []),
                "summary": s["summary"],
            })
        lanes_in.append({
            "id": c["id"], "name": c["name"], "tier": tier, "accent": accent,
            "league": LEAGUES[tier][0], "row": c,
            "flavour": c["flavour_text"], "showcar": c["showcar"] or "f1",
            "x": round(x0, 4), "w": round(width, 4),
            "end": x1, "ramp": ", ".join(stops) or (accent + " 0%, " + accent + " 100%"),
            "eras": eb, "seasons": ss, "count": len(ss),
            "live": any(s["live"] for s in ss),
            "pics": pics["c"].get(c["id"], []),
            "tint": eb[-1]["color"] if eb else accent,
        })

    # The brief's order, top to bottom: league level first, then the
    # longer-running series, then the one that ends later (so a series
    # that stopped sooner is pushed lower), then the name.
    lanes_in.sort(key=lambda L: (L["tier"], -L["count"], -L["end"], L["name"].lower()))

    # Greedy first-fit over that order, so two series that never overlap
    # share a lane and the stack stays as short as the history allows.
    lane_ends = []
    for L in lanes_in:
        for i, end in enumerate(lane_ends):
            if end <= L["x"]:
                L["lane"] = i
                lane_ends[i] = L["end"]
                break
        else:
            L["lane"] = len(lane_ends)
            lane_ends.append(L["end"])

    return {
        "years": years, "lanes": lanes_in,
        "lane_count": max(len(lane_ends), 1),
        "span": len(years) or 1,
        "now": (len(years) - 1) if years else 0,
        "era_color": era_color,
    }


@app.route("/1.6/timeline")
def timeline():
    """Forwarded: the timeline is fw_views.timeline now."""
    return redirect(url_for("fw.timeline"))


# ---------------------------------------------------------------------------
# The calendar is stored from 1 and shown from 0
#
# GP-Sprint season 1 ran before Formula X existed, so the first year of
# the history is "year 0" to the person reading it. Storing a literal 0
# was worse than this: zero is falsy, so every `if n` becomes a trap, and
# the row sorts by an id that no longer matches its meaning.
#
# So the column runs 1..n with no holes, and exactly two functions carry
# the offset. Nothing else may do the arithmetic.
# ---------------------------------------------------------------------------
YEAR_EPOCH = 1          # the stored number of the year shown as 0


def year_label(stored):
    """Stored year number -> the number a person reads. 1 -> 0."""
    if stored is None:
        return None
    return int(stored) - YEAR_EPOCH


def year_stored(shown):
    """The number a person typed -> the stored year number. 0 -> 1."""
    if shown is None or shown == "":
        return None
    return int(shown) + YEAR_EPOCH


def year_name(stored):
    """The derived display name of a stored year number."""
    return "Year %d" % year_label(stored)


app.jinja_env.globals.update(year_label=year_label, year_name=year_name)


def ensure_years(*numbers):
    """Make sure the calendar reaches the given year numbers.

    Years are not managed by hand: they exist because a season entered
    one. Asking for year 23 when the calendar stops at 20 creates 21, 22
    and 23, because a calendar with a hole in it cannot be ordered. A
    year's name is derived from its number, so there is nothing to name
    and nothing to get wrong.

    These are STORED numbers, which start at 1. What the customer calls
    "year 0" - GP-Sprint season 1, before Formula X existed - is stored
    as 1. See year_label / year_stored; nothing else may do that sum.

    Returns {year_number: year_id} for every number asked for.
    """
    # Stored numbers, always 1 or more. What the customer calls "year 0"
    # is stored as 1 - see year_label / year_stored.
    wanted = sorted({int(n) for n in numbers if n is not None and int(n) >= 1})
    db = get_flask_db()
    if not wanted:
        return {}
    have = {r["year_number"]: r["id"] for r in
            db.execute("SELECT id, year_number FROM year ORDER BY year_number")}
    # Fill in BOTH directions. A calendar with a hole in it cannot be
    # ordered, and the hole can now be at either end: asking for year 23
    # when it stops at 20 creates 21-23, and asking for year 0 when it
    # starts at 1 creates 0.
    # A calendar with a hole in it cannot be ordered, so asking for a
    # year past the end fills everything up to it. There is no hole at
    # the bottom to fill: the sequence always starts at 1.
    lowest = min(have) if have else 1
    highest = max(have) if have else 0
    for n in list(range(min(wanted), lowest)) + \
             list(range(highest + 1, max(wanted) + 1)):
        cur = db.execute("INSERT INTO year (name, year_number) VALUES (?, ?)",
                         (year_name(n), n))
        have[n] = cur.lastrowid
    return {n: have[n] for n in wanted if n in have}


def year_id_for(number):
    """The id of the year with this number, creating it if it is new."""
    if number is None or number == "":
        return None
    return ensure_years(number).get(int(number))

def posted_year_id(field_number, field_id):
    """Resolve a posted year, creating it if the season reaches past the end.

    A season form names the year by the number the customer READS - the
    one on the timeline, counted from 0. Entering a number the calendar
    has not reached yet is how a new year comes into existence; there is
    no other way to make one. The _id field is still read as a fallback,
    because several older forms and the tests address a year by its row
    id, and those are stored numbers already.
    """
    # The form shows and takes the LABEL - what the customer reads on the
    # timeline - so it is converted here, at the boundary, and nowhere else.
    n = request.form.get(field_number, type=int)
    if n is not None:
        return year_id_for(year_stored(n))
    return request.form.get(field_id, type=int) or None

# ===========================================================================
#  CHAMPIONSHIPS
# ===========================================================================


# ═══════════════════════════════════════════════════════════════════
#  Weather and time of day
# ═══════════════════════════════════════════════════════════════════
# race.weather_tag is free text written by hand over several years, and
# race.time_of_day is empty on every row - some of the weather values
# carry the time inside them instead ("Clear - Dawn"). Both are read
# through these tables rather than rewritten, because correcting the
# stored data is a separate job and the display does not need to wait
# for it.

WEATHER = [
    ("clear",      "Clear",           "i-w-clear"),
    ("overcast",   "Overcast",        "i-w-overcast"),
    ("cloudy",     "Cloudy",          "i-w-cloudy"),
    ("postrain",   "Cloudy post rain", "i-w-postrain"),
    ("gale",       "Gale",            "i-w-gale"),
    ("fog",        "Fog",             "i-w-fog"),
    ("lrain",      "Light rain",      "i-w-lrain"),
    ("hrain",      "Heavy rain",      "i-w-hrain"),
    ("storm",      "Storm",           "i-w-storm"),
    ("sandstorm",  "Sandstorm",       "i-w-sandstorm"),
    ("freeroam",   "Freeroam",        "i-w-freeroam"),
    ("cancelled",  "Cancelled",       "i-w-cancelled"),
    ("unknown",    "Not recorded",    "i-w-unknown"),
]
WEATHER_BY_KEY = {k: (label, icon) for k, label, icon in WEATHER}

TIMES = [
    ("afternoon", "Afternoon",      "i-t-afternoon"),
    ("late",      "Late afternoon",  "i-t-late"),
    ("sunset",    "Sunset",          "i-t-sunset"),
    ("evening",   "Evening",         "i-t-evening"),
    ("night",     "Night",           "i-t-night"),
    ("dawn",      "Dawn",            "i-t-dawn"),
    ("unknown",   "Not recorded",    "i-t-unknown"),
]
TIMES_BY_KEY = {k: (label, icon) for k, label, icon in TIMES}

# Longest first: "heavy rain" must be tested before "rain", and
# "late afternoon" before "afternoon".
_WEATHER_MATCH = [
    ("sandstorm", "sandstorm"),
    ("cancel",    "cancelled"),
    ("freeroam",  "freeroam"),
    ("overcast",  "overcast"),
    ("h. rain",   "hrain"),
    ("heavy rain", "hrain"),
    ("l. rain",   "lrain"),
    ("light rain", "lrain"),
    ("storm",     "storm"),
    ("gale",      "gale"),
    ("fog",       "fog"),
    # Any "cloudy" that also mentions rain afterwards is the post-rain
    # sky; a plain "cloudy" is not.
    ("cloudy post", "postrain"),
    ("cloudy-post", "postrain"),
    ("cloudy",    "cloudy"),
    ("clear",     "clear"),
    ("rain",      "lrain"),
]

_TIME_MATCH = [
    ("late afternoon", "late"),
    ("afternoon", "afternoon"),
    ("sunset",  "sunset"),
    ("evening", "evening"),
    ("eve",     "evening"),
    ("night",   "night"),
    ("dawn",    "dawn"),
]


def read_weather(raw):
    """(key, label, icon) for a stored weather_tag, however it was typed."""
    t = (raw or "").strip().lower()
    if not t:
        return ("unknown",) + WEATHER_BY_KEY["unknown"]
    for needle, key in _WEATHER_MATCH:
        if needle in t:
            return (key,) + WEATHER_BY_KEY[key]
    return ("unknown",) + WEATHER_BY_KEY["unknown"]


def read_time(raw_time, raw_weather=None):
    """(key, label, icon) for the time of day.

    time_of_day is the field for it, but it is empty everywhere, and a
    few weather tags carry the time instead - "Clear - Dawn". So the
    weather is read as a fallback, which is where the only time data in
    the database currently lives.
    """
    for source in (raw_time, raw_weather):
        t = (source or "").strip().lower()
        if not t:
            continue
        for needle, key in _TIME_MATCH:
            if needle in t:
                return (key,) + TIMES_BY_KEY[key]
    return ("unknown",) + TIMES_BY_KEY["unknown"]


def _keep_conditions(race):
    """(weather_tag, time_of_day) from the posted pickers. A picker posted
    back on the reading it opened with keeps the stored text: it opens on
    how "L. Rain" or "Clear - Dawn" READS, and saving it untouched must not
    rewrite the text or file a time nobody chose."""
    weather = request.form.get("weather_tag", "").strip() or None
    when = request.form.get("time_of_day", "").strip() or None
    if race is None:
        return weather, when
    if read_weather(weather)[0] == read_weather(race["weather_tag"])[0]:
        weather = race["weather_tag"]
    if read_time(when)[0] == read_time(race["time_of_day"], race["weather_tag"])[0]:
        when = race["time_of_day"]
    return weather, when


# The forms show the money fields only while money is switched on.
app.jinja_env.globals["money_on"] = money_on

app.jinja_env.globals.update(read_weather=read_weather, read_time=read_time,
                             WEATHER=WEATHER, TIMES=TIMES)

# ===================================================================
#  How a race ended, for one driver
# ===================================================================
# The stored values are 'classified', 'DNF' and 'DSQ'. DNS and DNQ are
# here because the grand table has to draw them and there is no reason
# to make the vocabulary smaller than the thing it describes. An
# unrecognised value falls through as "no entry" rather than being
# quietly treated as a finish.

STATUSES = [
    ("classified", "Classified", "Finished and classified"),
    ("DNF",        "DNF",        "Did not finish"),
    ("DNS",        "DNS",        "Did not start"),
    ("DSQ",        "DSQ",        "Disqualified"),
    ("DNQ",        "DNQ",        "Did not qualify"),
    ("none",       "\u2013",    "No entry recorded"),
]
STATUS_BY_KEY = {k: (label, tip) for k, label, tip in STATUSES}


def read_status(raw):
    """(key, label, tooltip) for a stored race_result.status."""
    t = (raw or "").strip().lower()
    for key, label, tip in STATUSES:
        if t == key.lower():
            return (key, label, tip)
    return ("none",) + STATUS_BY_KEY["none"]


app.jinja_env.globals.update(read_status=read_status, STATUSES=STATUSES)

# ===========================================================================
#  GALLERIES
# ===========================================================================
# Pictures belong to a championship or to one of its seasons. The timeline
# reads them as its wallpaper; where a subject has none it falls back to
# the drawn car blueprint, so an empty gallery is a plain state rather
# than a hole.


def _add_gallery_images(files, captions, championship_id=None, season_id=None):
    """Store an upload batch. Returns how many landed."""
    db = get_flask_db()
    nxt = db.execute(
        "SELECT COALESCE(MAX(sort_order), -1) + 1 AS n FROM gallery_image "
        "WHERE championship_id IS ? AND season_id IS ?",
        (championship_id, season_id)).fetchone()["n"]
    saved = 0
    for i, fs in enumerate(files):
        fname = save_upload(fs, "gallery")
        if not fname:
            continue
        cap = (captions[i].strip() or None) if i < len(captions) else None
        db.execute(
            "INSERT INTO gallery_image (championship_id, season_id, image, "
            "caption, sort_order) VALUES (?, ?, ?, ?, ?)",
            (championship_id, season_id, fname, cap, nxt + saved))
        saved += 1
    db.commit()
    return saved


@app.route("/championships/<int:cid>/images/add", methods=["POST"])
def add_champ_image(cid):
    n = _add_gallery_images(request.files.getlist("images"),
                            request.form.getlist("caption"),
                            championship_id=cid)
    flash(f"{n} picture{'' if n == 1 else 's'} added." if n
          else "Nothing was added - pick a PNG, JPG, GIF or WEBP.",
          "ok" if n else "warn")
    return redirect(url_for("championship_hub", cid=cid) + "#gallery")


@app.route("/seasons/<int:sid>/images/add", methods=["POST"])
def add_season_image(sid):
    n = _add_gallery_images(request.files.getlist("images"),
                            request.form.getlist("caption"),
                            season_id=sid)
    flash(f"{n} picture{'' if n == 1 else 's'} added." if n
          else "Nothing was added - pick a PNG, JPG, GIF or WEBP.",
          "ok" if n else "warn")
    return redirect(url_for("season_detail", sid=sid) + "#gallery")


@app.route("/images/<int:gid>/delete", methods=["POST"])
def delete_gallery_image(gid):
    db = get_flask_db()
    row = db.execute("SELECT * FROM gallery_image WHERE id = ?", (gid,)).fetchone()
    if row is None:
        flash("That picture is already gone.", "alert")
        return redirect(request.referrer or url_for("index"))
    db.execute("DELETE FROM gallery_image WHERE id = ?", (gid,))
    db.commit()
    delete_upload(row["image"])       # only after the row is certainly gone
    flash("Picture removed.", "ok")
    if row["season_id"]:
        return redirect(url_for("season_detail", sid=row["season_id"]) + "#gallery")
    return redirect(url_for("championship_hub", cid=row["championship_id"]) + "#gallery")

# ===========================================================================
#  EXPORT
# ===========================================================================

def _export_stamp():
    return datetime.datetime.now().strftime("%Y-%m-%d_%H%M")


def _table_names(db):
    return [r["name"] for r in db.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' "
        "AND name NOT LIKE 'sqlite_%' ORDER BY name")]


@app.route("/export")
@app.route("/race-control/export")
def export_index():
    """Getting a copy out, in two formats."""
    db = get_flask_db()
    tables = []
    for name in _table_names(db):
        tables.append((name, db.execute("SELECT COUNT(*) FROM %s" % name).fetchone()[0]))
    size = os.path.getsize(DATABASE_PATH) if os.path.exists(DATABASE_PATH) else 0
    return render_template("fw_ws_export.html", tables=tables, db_size=size,
                           db_path=DATABASE_PATH)


@app.route("/export/database")
@app.route("/race-control/export/database")
def export_database():
    """A consistent snapshot of the whole database.

    Taken through SQLite's backup API into a temporary file rather than
    copying ifma.db off disk, so a write in flight cannot produce a
    torn copy.
    """
    import sqlite3 as _sq, tempfile
    from flask import send_file
    fd, tmp = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    src = _sq.connect(DATABASE_PATH)
    dst = _sq.connect(tmp)
    try:
        src.backup(dst)
    finally:
        dst.close()
        src.close()
    # Read it back and delete at once rather than handing the path to
    # send_file: Windows will not remove a file that still has an open
    # handle, so streaming from disk left a temp copy behind on every
    # download. A snapshot of this size fits in memory comfortably.
    try:
        with open(tmp, "rb") as fh:
            blob = fh.read()
    finally:
        try:
            os.remove(tmp)
        except OSError:
            pass
    return send_file(io.BytesIO(blob), as_attachment=True,
                     mimetype="application/x-sqlite3",
                     download_name="ifma_%s.db" % _export_stamp())


@app.route("/export/csv")
@app.route("/race-control/export/csv")
def export_csv():
    """Every table as a CSV, in one zip.

    The point is longevity: a CSV is readable in thirty years and by
    anything, where a .db needs SQLite and a schema to make sense of.
    """
    import csv, zipfile
    from flask import send_file
    db = get_flask_db()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name in _table_names(db):
            rows = db.execute("SELECT * FROM %s" % name).fetchall()
            text = io.StringIO()
            w = csv.writer(text, lineterminator="\n")
            if rows:
                w.writerow(rows[0].keys())
                for r in rows:
                    w.writerow(list(r))
            else:
                cols = [c["name"] for c in db.execute("PRAGMA table_info(%s)" % name)]
                w.writerow(cols)
            z.writestr("%s.csv" % name, text.getvalue())
        z.writestr("README.txt",
                   "IFMA v%s export, %s\n\n"
                   "One CSV per table. The first row of each is its column names.\n"
                   "Relationships are by id: race_result.driver_id points at driver.id,\n"
                   "team_entry.franchise_id at franchise.id, and so on.\n"
                   % (APP_VERSION, _export_stamp()))
    buf.seek(0)
    return send_file(buf, as_attachment=True, mimetype="application/zip",
                     download_name="ifma_csv_%s.zip" % _export_stamp())


# ===========================================================================
#  DATA HEALTH
# ===========================================================================

def health_checks():
    """Everything worth knowing about the state of the data.

    Each check reports how many rows are wrong or missing out of how
    many could be, plus where to go about it. A check that returns zero
    is as informative as one that does not, so they all stay on screen.
    """
    db = get_flask_db()
    q = lambda sql, *a: db.execute(sql, a).fetchone()[0]
    groups = []

    # Where the fix for two of the loose ends is: the first season each
    # is about. They used to link the whole Races list, 560 rounds long.
    row = db.execute(
        "SELECT id FROM season WHERE is_completed = 0 AND id NOT IN "
        "(SELECT season_id FROM race) ORDER BY id LIMIT 1").fetchone()
    no_calendar = row["id"] if row else None
    row = db.execute(
        "SELECT race.season_id FROM race JOIN season ON season.id = race.season_id "
        "WHERE race.is_cancelled = 0 AND race.id NOT IN (SELECT race_id FROM race_result) "
        "ORDER BY season.is_completed, race.season_id, race.round_number LIMIT 1").fetchone()
    unraced = row["season_id"] if row else None

    # ── Contradictions: a figure that disagrees with its own source ──
    bad_drivers = q("""
        SELECT COUNT(*) FROM driver d WHERE
          d.stat_races   <> (SELECT COUNT(*) FROM race_result WHERE driver_id = d.id)
       OR d.stat_wins    <> (SELECT COUNT(*) FROM race_result WHERE driver_id = d.id
                             AND finish_position = 1 AND status = 'classified')
       OR d.stat_podiums <> (SELECT COUNT(*) FROM race_result WHERE driver_id = d.id
                             AND finish_position <= 3 AND status = 'classified')
       OR d.stat_dnf     <> (SELECT COUNT(*) FROM race_result WHERE driver_id = d.id AND status = 'DNF')""")
    # Classified wins, as the rebuild counts them. These two checks used
    # to count a first place whatever its status, so a disqualified win
    # would have read as a contradiction that no rebuild could clear.
    bad_frs = q("""
        SELECT COUNT(*) FROM franchise f WHERE
          f.stat_total_wins <> (SELECT COUNT(*) FROM race_result rr
              JOIN team_entry te ON te.id = rr.team_entry_id
              WHERE te.franchise_id = f.id AND rr.finish_position = 1
                AND rr.status = 'classified')""")
    dupes = q("""
        SELECT COUNT(*) FROM (
          SELECT te.season_id, COALESCE(c.race_number, d.preferred_number) AS num
          FROM contract c JOIN team_entry te ON te.id = c.team_entry_id
          JOIN driver d ON d.id = c.driver_id
          WHERE COALESCE(c.race_number, d.preferred_number) IS NOT NULL
          GROUP BY te.season_id, num HAVING COUNT(DISTINCT c.driver_id) > 1)""")
    untagged_circuits = q("""
        SELECT COUNT(*) FROM circuit c
        WHERE (c.gp_tag IS NULL OR c.gp_tag = '')
          AND EXISTS (SELECT 1 FROM race r WHERE r.circuit_id = c.id)""")
    # A season where some entries carry a recorded finish and others do
    # not. The merged order still names a champion - constructor_ranks
    # fills the gaps on points - but half the order is a reconstruction
    # standing in for a record that was started and not finished.
    # Binary, not a day count: "0 days since the last backup" is what an
    # absent backup reported, which is the most reassuring possible way
    # to say there is no backup.
    _kinds = arbitrary_counts()
    arbitrary_total = _kinds.get("arbitrary", 0)

    newest, age = newest_backup()
    backup_stale = 1 if (age is None or age > 86400) else 0
    if newest is None:
        backup_note = ("No snapshot has ever been written. One is taken "
                       "every time the app starts, so this should clear "
                       "on the next launch.")
    else:
        backup_note = ("Last snapshot %s, %s. The newest twenty are kept "
                       "in %s beside the database. Anything entered since "
                       "then exists in one file only."
                       % (datetime.datetime.fromtimestamp(
                              os.path.getmtime(newest)).strftime("%Y-%m-%d %H:%M"),
                          "today" if age < 86400 else "%d days ago" % (age // 86400),
                          BACKUP_DIRNAME))

    # A ban is only interesting where somebody drove through it, so the
    # count walks the seasons that actually have a threshold rather than
    # all of them.
    banned_contracts = 0
    for s in db.execute("SELECT id FROM season"):
        if not penalty_threshold(s["id"]):
            continue
        _p, nxt = season_neighbours(s["id"], _championship_of(s["id"]))
        if nxt:
            banned_contracts += len(banned_but_racing(nxt["id"]))

    partial_wcc = q("""
        SELECT COUNT(*) FROM (
            SELECT te.season_id
            FROM team_entry te
            JOIN season s ON s.id = te.season_id
            GROUP BY te.season_id
            HAVING SUM(CASE WHEN te.wcc_position IS NOT NULL THEN 1 ELSE 0 END) > 0
               AND SUM(CASE WHEN te.wcc_position IS NULL THEN 1 ELSE 0 END) > 0)""")
    orphan_sql = """
        FROM team_entry te WHERE te.wcc_position IS NOT NULL
          AND NOT EXISTS (SELECT 1 FROM race_result rr
            JOIN race r ON r.id = rr.race_id
            WHERE rr.team_entry_id = te.id AND r.season_id = te.season_id)"""
    orphan_pos = q("SELECT COUNT(*)" + orphan_sql)
    # No page lists season entries any more, so the link goes to the
    # first one at fault - on its form, where the position is typed.
    orphan_first = db.execute("SELECT te.id" + orphan_sql + " LIMIT 1").fetchone()

    # Two classified drivers given one place in one round. A round marked a
    # dead heat shares its place on purpose and is left out.
    shared_sql = """
        FROM race_result rr JOIN race ra ON ra.id = rr.race_id
        WHERE rr.status = 'classified' AND rr.finish_position IS NOT NULL
          AND ra.dead_heat = 0
        GROUP BY rr.race_id, rr.finish_position HAVING COUNT(*) > 1"""
    shared = q("SELECT COUNT(*) FROM (SELECT rr.race_id" + shared_sql + ")")
    shared_first = db.execute("SELECT ra.season_id" + shared_sql
                              + " ORDER BY ra.season_id LIMIT 1").fetchone()
    # A round with results and nobody classified first.
    winless_sql = """
        FROM race ra WHERE ra.is_cancelled = 0
          AND EXISTS (SELECT 1 FROM race_result rr WHERE rr.race_id = ra.id)
          AND NOT EXISTS (SELECT 1 FROM race_result rr WHERE rr.race_id = ra.id
                          AND rr.status = 'classified' AND rr.finish_position = 1)"""
    winless = q("SELECT COUNT(*)" + winless_sql)
    winless_first = db.execute("SELECT ra.season_id" + winless_sql
                               + " ORDER BY ra.season_id LIMIT 1").fetchone()
    # A lineage's stored title count against the seasons it finished top of
    # the merged constructors' order. "Rebuild totals" clears it.
    won = {}
    lineage_of = {r["id"]: r["franchise_id"]
                  for r in db.execute("SELECT id, franchise_id FROM team_entry")}
    for t in season_titles().values():
        if t["wcc"] is not None:
            f = lineage_of.get(t["wcc"])
            won[f] = won.get(f, 0) + 1
    bad_titles = sum(1 for f in db.execute("SELECT id, stat_championships FROM franchise")
                     if (f["stat_championships"] or 0) != won.get(f["id"], 0))
    # A story filed under a season but dated a year before it started.
    early_sql = """
        FROM news_log n JOIN season s ON s.id = n.season_id
        JOIN year ny ON ny.id = n.year_id JOIN year sy ON sy.id = s.year_id
        WHERE ny.year_number < sy.year_number"""
    early = q("SELECT COUNT(*)" + early_sql)
    # One person posted twice to one team over the same quarters.
    overlap = q("""
        SELECT COUNT(*) FROM appointment a JOIN appointment b
          ON b.staff_id = a.staff_id AND b.franchise_id = a.franchise_id AND b.id > a.id
        -- Same role only: one person may run a team and be its Technical
        -- Director at once. A post with no role of its own has the person's.
        JOIN staff s ON s.id = a.staff_id
         AND LOWER(COALESCE(b.role, s.role)) = LOWER(COALESCE(a.role, s.role))
        LEFT JOIN year as_ ON as_.id = a.start_year_id
        LEFT JOIN year ae  ON ae.id  = a.end_year_id
        LEFT JOIN year bs  ON bs.id  = b.start_year_id
        LEFT JOIN year be  ON be.id  = b.end_year_id
        WHERE as_.year_number IS NOT NULL AND bs.year_number IS NOT NULL
          AND (as_.year_number * 4 + a.start_quarter)
              <= COALESCE(be.year_number * 4 + COALESCE(b.end_quarter, 4), 1000000)
          AND (bs.year_number * 4 + b.start_quarter)
              <= COALESCE(ae.year_number * 4 + COALESCE(a.end_quarter, 4), 1000000)""")
    # The user's own records against the results (the ruling of
    # 2026-11-16: the app's figure wins, and each one is listed).
    disagree = len(contradictions())
    groups.append(("Contradictions", "i-shield",
        "A number that disagrees with what it is derived from. These are bugs, not backlog.", [
        ("Driver stats vs their results", bad_drivers, q("SELECT COUNT(*) FROM driver"),
         url_for("list_drivers"), "Recomputed at season end; a non-zero count means something wrote them by hand."),
        ("Constructor wins vs results", bad_frs, q("SELECT COUNT(*) FROM franchise"),
         url_for("list_franchises"), "Totals across every championship the lineage raced in."),
        ("Race numbers shared in one season", dupes, None,
         url_for("list_drivers"), "Two drivers claiming one number in the same season."),
        ("Recorded finishes with no results", orphan_pos, None,
         url_for("edit_team", tid=orphan_first["id"]) if orphan_first
         else url_for("list_franchises"),
         "A season entry with a final position but no races to support it."),
        ("Raced circuits with no GP tag", untagged_circuits, None,
         url_for("list_circuits"),
         "A season's results table has one column per round headed by the "
         "circuit's GP tag. Without one the column falls back to a "
         "truncated name, which is what the tag exists to avoid."),
        ("Banned drivers under contract", banned_contracts, None,
         url_for("list_contracts"),
         "A driver who passed a season's penalty threshold is signed for "
         "the next season of that championship anyway. The app reports it "
         "rather than refusing the contract - it may well be deliberate."),
        ("Seasons with a partial WCC record", partial_wcc, None,
         url_for("timeline"),
         "Some entries have a recorded finishing position and others do not. "
         "The rest are placed on points behind the ones that are recorded, "
         "so the order is a mixture - finish the record or clear it."),
        ("Title counts vs the standings", bad_titles, q("SELECT COUNT(*) FROM franchise"),
         url_for("list_franchises"),
         "A lineage's stored count of constructors' titles against the seasons "
         "it finished top of. Rebuild totals corrects it."),
    ]))

    # ── For you to rule on: the data disagrees with itself or with a record,
    # and only the user knows which side is right ──
    groups.append(("For you to rule on", "i-result",
        "Where the data disagrees with itself or with your records. Not bugs: only you know which side is right.", [
        ("Records that disagree with the results", disagree, None,
         url_for("health_records"),
         "Your codex, drivers' history and teams' history against what the "
         "app counts. The app's figure is the one shown, with a mark beside "
         "it; each line here gives both."),
        ("Places shared in one round", shared, None,
         url_for("season_detail", sid=shared_first["season_id"]) if shared_first
         else url_for("bulk_index"),
         "Two classified drivers given the same finishing place, both given "
         "its points. A round marked as a dead heat is left out."),
        ("Rounds with results and no winner", winless, None,
         url_for("season_results", sid=winless_first["season_id"]) if winless_first
         else url_for("bulk_index"),
         "Somebody is classified, nobody is classified first."),
        ("Stories dated before their season", early, None,
         url_for("list_news"),
         "A story filed under a season but dated in a year before that "
         "season started."),
        ("Overlapping posts", overlap, None,
         url_for("list_staff"),
         "One person appointed twice to one team, in the same role, for "
         "quarters that overlap."),
    ]))

    # Seasons whose fastest-lap points the codex's totals decide: their
    # rounds have nothing to fill in. Not season 19, whose rounds decide.
    by_totals = ",".join(str(int(r["id"])) for r in db.execute("SELECT id FROM season")
                         if fl_points_on_record(r["id"])) or "-1"  # not NULL: NOT IN (NULL) is never true

    # ── Gaps: fields that exist and are empty ───────────────────────
    groups.append(("Gaps to fill", "i-grip",
        "Fields the app shows and the data does not have yet. Bulk entry is the fast way in.", [
        ("Season entries with no livery",
         q("SELECT COUNT(*) FROM team_entry WHERE color_primary IS NULL OR color_primary = ''"),
         q("SELECT COUNT(*) FROM team_entry"), url_for("bulk_liveries"),
         "Until these are set, a team's colour on any table is derived from its name."),
        ("Circuit length", q("SELECT COUNT(*) FROM circuit WHERE length_km IS NULL"),
         q("SELECT COUNT(*) FROM circuit"), url_for("bulk_circuits"), ""),
        ("Circuit complexity", q("SELECT COUNT(*) FROM circuit WHERE complexity_score IS NULL"),
         q("SELECT COUNT(*) FROM circuit"), url_for("bulk_circuits"), ""),
        ("Circuit prestige rating", q("SELECT COUNT(*) FROM circuit WHERE rating IS NULL"),
         q("SELECT COUNT(*) FROM circuit"), url_for("bulk_circuits"), ""),
        ("Lap counts", q("SELECT COUNT(*) FROM race WHERE laps_count IS NULL"),
         q("SELECT COUNT(*) FROM race"), url_for("bulk_laps"), ""),
        ("Staff nationality",
         q("SELECT COUNT(*) FROM staff WHERE nationality IS NULL OR nationality = ''"),
         q("SELECT COUNT(*) FROM staff"), url_for("list_staff"),
         ""),
        # A season whose fastest laps are on record as season totals has
        # no round to fill in: which round each came from is not known.
        ("Rounds with no fastest lap recorded",
         q("SELECT COUNT(DISTINCT race.id) FROM race WHERE race.is_cancelled = 0 "
           "AND race.season_id NOT IN (%s) AND NOT EXISTS "
           "(SELECT 1 FROM race_result rr WHERE rr.race_id = race.id AND rr.fastest_lap = 1)"
           % by_totals),
         q("SELECT COUNT(*) FROM race WHERE is_cancelled = 0 AND season_id NOT IN (%s)"
           % by_totals), url_for("bulk_fastest_laps"),
         "Super wins cannot be counted for a race with no fastest lap. Seasons "
         "whose fastest laps are on record only as season totals are left out."),
        ("Championship rulebooks",
         q("SELECT COUNT(*) FROM championship WHERE rules_text IS NULL OR rules_text = ''"),
         q("SELECT COUNT(*) FROM championship"), url_for("list_championships"), ""),
        ("Contract salaries",
         q("SELECT COUNT(*) FROM contract WHERE salary IS NULL OR salary = 0"),
         q("SELECT COUNT(*) FROM contract"), url_for("list_contracts"),
         "Every wage bill, and so every budget that spends one, is fiction "
         "until these are entered. No bulk grid yet — deliberately deferred."),
    ]))

    # ── Structure: wired up but empty, or not wired up at all ───────
    groups.append(("Loose ends", "i-circuit",
        "Rows that exist but connect to nothing, and rows that should connect and do not.", [
        ("Running seasons with no calendar",
         q("SELECT COUNT(*) FROM season WHERE is_completed = 0 AND id NOT IN "
           "(SELECT season_id FROM race)"), None,
         (url_for("season_manage", sid=no_calendar) + "#calendar") if no_calendar
         else url_for("bulk_index"), ""),
        # A cancelled round was never run and never will be: it is not a
        # gap. Without that, one of them kept this at 1 for good.
        ("Rounds with no result",
         q("SELECT COUNT(*) FROM race WHERE is_cancelled = 0 "
           "AND id NOT IN (SELECT race_id FROM race_result)"),
         q("SELECT COUNT(*) FROM race WHERE is_cancelled = 0"),
         url_for("season_results", sid=unraced) if unraced else url_for("bulk_index"), ""),
        ("Season entries with no drivers",
         q("SELECT COUNT(*) FROM team_entry WHERE id NOT IN (SELECT team_entry_id FROM contract)"),
         q("SELECT COUNT(*) FROM team_entry"), url_for("list_contracts"), ""),
        ("Drivers who never raced",
         q("SELECT COUNT(*) FROM driver WHERE id NOT IN (SELECT driver_id FROM race_result)"),
         q("SELECT COUNT(*) FROM driver"), url_for("list_drivers"), ""),
        ("Circuits never raced on",
         q("SELECT COUNT(*) FROM circuit WHERE id NOT IN (SELECT circuit_id FROM race)"),
         q("SELECT COUNT(*) FROM circuit"), url_for("list_circuits"), ""),
        ("Constructors with no season entries",
         q("SELECT COUNT(*) FROM franchise WHERE id NOT IN (SELECT franchise_id FROM team_entry)"),
         q("SELECT COUNT(*) FROM franchise"), url_for("list_franchises"), ""),
        # A backup nobody has looked at in a month is not a backup. The
        # snapshot is taken on launch, so this reads "days since you last
        # started the app" - which is exactly the window of work at risk.
        ("Invented values still in the database", arbitrary_total, None,
         url_for("data_health"),
         "Placeholder values entered to make a feature testable, each one "
         "recorded in data_note with the table, row and column it sits in. "
         "They are fiction and should be replaced or removed; "
         "clear_arbitrary.py, in the project folder, removes every one of them. "
         "The list is specs/arbitrary-data.md."),
        ("Backup out of date", backup_stale, None,
         url_for("export_index"), backup_note),
        ("Mastheads with nothing filed",
         q("SELECT COUNT(*) FROM news_channel WHERE id NOT IN "
           "(SELECT channel_id FROM news_log WHERE channel_id IS NOT NULL)"),
         q("SELECT COUNT(*) FROM news_channel"), url_for("list_channels"), ""),
        ("Stories filed under no masthead",
         q("SELECT COUNT(*) FROM news_log WHERE channel_id IS NULL"),
         q("SELECT COUNT(*) FROM news_log"), url_for("list_news"), ""),
    ]))
    return groups


@app.route("/health")
@app.route("/race-control/health")
def data_health():
    """What is missing, what contradicts itself, and where to fix it."""
    groups = health_checks()
    return render_template("fw_ws_health.html", groups=groups,
                           contradictions=sum(c[1] for c in groups[0][3]),
                           rulings=sum(c[1] for c in groups[1][3]))


# What each kind of disagreement is about, in the order the page lists them.
RECORD_KINDS = [
    ("driver", "Drivers' careers", "The roster in the drivers' history, "
     "Formula X up to season 19, against the results here."),
    ("team", "Teams' seasons", "The teams' history, season by season, "
     "against the results here."),
    ("place", "Recorded constructors' places", "A place typed on a season "
     "entry, held by a team with no more points than the one recorded below it."),
    ("season", "Seasons", "Figures on record that cannot be right for the "
     "season they are filed under."),
]


@app.route("/health/records")
@app.route("/race-control/health/records")
def health_records():
    """Every place where one of the user's records and the app disagree.

    The app's own figure is the one every page shows (the ruling of
    2026-11-16); this lists both, with a link to where each is shown."""
    db = get_flask_db()
    found = contradictions()
    names = {}
    for subject, sql in (
            ("driver", "SELECT id, full_name AS name FROM driver"),
            ("team_entry", """SELECT te.id, te.team_name || ' · ' || c.name || ' S'
                              || s.season_number AS name
                              FROM team_entry te JOIN season s ON s.id = te.season_id
                              JOIN era e ON e.id = s.era_id
                              JOIN championship c ON c.id = e.championship_id"""),
            ("season", """SELECT s.id, c.name || ' S' || s.season_number AS name
                          FROM season s JOIN era e ON e.id = s.era_id
                          JOIN championship c ON c.id = e.championship_id""")):
        ids = {f["subject_id"] for f in found if f["subject"] == subject}
        if ids:
            names.update({(subject, r["id"]): r["name"] for r in db.execute(sql)
                          if r["id"] in ids})
    links = {"driver": lambda i: url_for("driver_profile", did=i),
             "team_entry": lambda i: url_for("team_profile", tid=i),
             "season": lambda i: url_for("season_detail", sid=i)}
    rows = []
    for f in found:
        rows.append(dict(f, name=names.get((f["subject"], f["subject_id"]),
                                           "#%s" % f["subject_id"]),
                         href=links[f["subject"]](f["subject_id"])))
    rows.sort(key=lambda r: (r["name"], r["figure"]))
    sources = db.execute("SELECT source, COUNT(*) AS n FROM recorded_figure "
                         "GROUP BY source ORDER BY source").fetchall()
    return render_template(
        "fw_ws_records.html",
        kinds=[(k, title, blurb, [r for r in rows if r["kind"] == k])
               for k, title, blurb in RECORD_KINDS],
        total=len(rows), sources=sources, source_names=SOURCE_NAMES)


# ===========================================================================
#  COMPARISON
# ===========================================================================


def _compare_drivers(ids):
    db = get_flask_db()
    titles = season_titles()
    out = []
    for did in ids:
        d = db.execute("SELECT * FROM driver WHERE id = ?", (did,)).fetchone()
        if d is None:
            continue
        rows = db.execute("""
            SELECT rr.finish_position, rr.status, rr.fastest_lap, rr.start_position,
                   rr.driver_id, race.season_id, championship.id AS champ_id,
                   championship.name AS champ_name, season.season_number
            FROM race_result rr
            JOIN race ON race.id = rr.race_id
            JOIN season ON season.id = race.season_id
            JOIN era ON era.id = season.era_id
            JOIN championship ON championship.id = era.championship_id
            WHERE rr.driver_id = ?
        """, (did,)).fetchall()
        e = _blank_entity(d["full_name"], url_for("driver_profile", did=did))
        e["sub"] = COUNTRIES.get(d["nationality"], "") or "Nationality not set"
        e["flag"] = d["nationality"]
        e["extra"] = [("Race number", d["preferred_number"]),
                      ("SLP", d["total_slp"]), ("Value", fmt_compact(d["base_value"]))]
        for r in rows:
            _tally(e, r, r["fastest_lap"])
        # Fastest laps on record as season totals; super wins on record as
        # a career total, where one covers some of these seasons.
        for sid in e["_seasons"]:
            e["fl"] += fl_points_on_record(sid).get(did, 0)
        rec = career_record(did, "super_wins")
        if rec is not None and any(in_record_span(s, rec["through_season_id"])
                                   for s in e["_seasons"]):
            e["supers"] += int(rec["value"])
        e["supers_unknown"] = sum(1 for s in e["_seasons"] if not super_wins_known(s)
                                  and not super_wins_on_record(did, s))
        for sid in e["_seasons"]:
            t = titles.get(sid)
            if t and t["wdc"] == did:
                e["titles"] += 1
            if t:
                e["pos"][sid] = t["drank"].get(did)
        _finish(e, rows)
        out.append(e)
    return out


def _compare_constructors(ids):
    db = get_flask_db()
    titles = season_titles()
    out = []
    for fid in ids:
        f = db.execute("SELECT * FROM franchise WHERE id = ?", (fid,)).fetchone()
        if f is None:
            continue
        rows = db.execute("""
            SELECT rr.finish_position, rr.status, rr.fastest_lap, rr.race_id,
                   rr.start_position,
                   te.id AS te_id, race.season_id, championship.id AS champ_id,
                   championship.name AS champ_name, season.season_number
            FROM race_result rr
            JOIN team_entry te ON te.id = rr.team_entry_id
            JOIN race ON race.id = rr.race_id
            JOIN season ON season.id = race.season_id
            JOIN era ON era.id = season.era_id
            JOIN championship ON championship.id = era.championship_id
            WHERE te.franchise_id = ?
        """, (fid,)).fetchall()
        e = _blank_entity(f["original_name"], url_for("franchise_profile", fid=fid))
        e["sub"] = "%s · %s" % (COUNTRIES.get(f["country"], "—"), (f["status"] or "").capitalize())
        e["colour"] = livery(None, f["original_name"])
        entries, _t = franchise_entries(fid)
        e["extra"] = [("Team entries", len(entries)),
                      ("Raced as", ", ".join(x["name"] for x in entries[:3])
                       + ("…" if len(entries) > 3 else ""))]
        by_race = {}
        for r in rows:
            _tally(e, r, r["fastest_lap"])
            if r["status"] == "classified" and r["finish_position"]:
                by_race.setdefault(r["race_id"], []).append(r["finish_position"])
        for positions in by_race.values():
            if 1 in positions and 2 in positions:
                e["one_two"] += 1
            if len([p for p in positions if p <= 3]) >= 2:
                e["dbl"] += 1
        own = {r["te_id"] for r in rows}
        e["supers_unknown"] = sum(1 for s in e["_seasons"] if not super_wins_known(s))
        for sid in e["_seasons"]:
            t = titles.get(sid)
            if not t:
                continue
            if t["wcc"] in own:
                e["titles"] += 1
                # No membership test: `sid` came from this entry's own
                # season list, which was built from `rows`, so it is
                # always in them.
                wdc_here = t["wdc"] is not None
                if wdc_here and _wdc_team(sid, t["wdc"]) in own:
                    e["crowns"] += 1
            best = min((t["trank"].get(te) for te in own if t["trank"].get(te)),
                       default=None)
            e["pos"][sid] = best
        _finish(e, rows)
        out.append(e)
    return out


def _wdc_team(season_id, driver_id):
    """The entry the season's champion started most races for."""
    row = get_flask_db().execute("""
        SELECT rr.team_entry_id, COUNT(*) AS n FROM race_result rr
        JOIN race r ON r.id = rr.race_id
        WHERE r.season_id = ? AND rr.driver_id = ?
        GROUP BY rr.team_entry_id ORDER BY n DESC LIMIT 1
    """, (season_id, driver_id)).fetchone()
    return row["team_entry_id"] if row else None


def _blank_entity(name, href):
    return {"name": name, "href": href, "sub": "", "flag": None, "colour": None,
            "extra": [], "titles": 0, "crowns": 0, "wins": 0, "supers": 0,
            "supers_unknown": 0,
            "podiums": 0, "one_two": 0, "dbl": 0, "fl": 0, "races": 0, "dnf": 0,
            "seasons": 0, "best_pos": None, "win_rate": 0, "pod_rate": 0,
            "pos": {}, "champs": {}, "_seasons": set()}


def _tally(e, r, fastest):
    cls = r["status"] == "classified"
    pos = r["finish_position"]
    e["races"] += 1
    e["_seasons"].add(r["season_id"])
    c = e["champs"].setdefault(r["champ_id"], {
        "name": r["champ_name"], "races": 0, "wins": 0, "podiums": 0, "seasons": set()})
    c["races"] += 1
    c["seasons"].add(r["season_id"])
    if r["status"] == "DNF":
        e["dnf"] += 1
    if fastest and not fl_points_on_record(r["season_id"]):
        e["fl"] += 1
    if cls and pos:
        if pos == 1:
            e["wins"] += 1
            c["wins"] += 1
            if is_super_win(super_win_rule(r["season_id"]), pos, r["status"],
                            fastest, r["start_position"]) and not (
                    "driver_id" in r.keys()
                    and super_wins_on_record(r["driver_id"], r["season_id"])):
                e["supers"] += 1
        if pos <= 3:
            e["podiums"] += 1
            c["podiums"] += 1
        if e["best_pos"] is None or pos < e["best_pos"]:
            e["best_pos"] = pos


def _finish(e, rows):
    e["seasons"] = len(e["_seasons"])
    e["win_rate"] = round(100.0 * e["wins"] / e["races"], 1) if e["races"] else 0
    e["pod_rate"] = round(100.0 * e["podiums"] / e["races"], 1) if e["races"] else 0
    for c in e["champs"].values():
        c["seasons"] = len(c["seasons"])
    e.pop("_seasons")


@app.route("/compare")
@app.route("/1.6/compare")
def compare():
    """1.6's Compare (`?kind=drivers&id=4&id=9`, up to four), forwarded to
    3.0's, beside the hall: the first two picked, across every championship,
    as 1.6 counted them."""
    kind = "constructors" if request.args.get("kind") == "constructors" else "drivers"
    ids = list(dict.fromkeys(request.args.getlist("id", type=int)))[:2]
    picked = dict(zip(("a", "b"), ids))
    return redirect(url_for("fw.compare", kind=kind, series="all", **picked))


# ===========================================================================
#  BULK ENTRY
# ===========================================================================

def _bulk_gaps(db):
    """How much of each attribute family is still empty, for the index."""
    q = lambda sql: db.execute(sql).fetchone()[0]
    return {
        "liveries": (q("SELECT COUNT(*) FROM team_entry WHERE color_primary IS NULL "
                       "OR color_primary = ''"),
                     q("SELECT COUNT(*) FROM team_entry")),
        "circuits": (q("SELECT COUNT(*) FROM circuit WHERE length_km IS NULL "
                       "OR circuit_type IS NULL OR complexity_score IS NULL "
                       "OR difficulty_score IS NULL OR rating IS NULL"),
                     q("SELECT COUNT(*) FROM circuit")),
        "laps":     (q("SELECT COUNT(*) FROM race WHERE laps_count IS NULL"),
                     q("SELECT COUNT(*) FROM race")),
        # "missing" here counts rounds whose lap is absent OR invented,
        # because an invented one is a gap that merely looks filled.
        "fastestlaps": (q("SELECT COUNT(*) FROM race ra WHERE NOT EXISTS "
                          "(SELECT 1 FROM race_result rr WHERE rr.race_id = ra.id "
                          "AND rr.fastest_lap = 1) OR EXISTS (SELECT 1 FROM race_result rr "
                          "JOIN data_note dn ON dn.table_name = 'race_result' "
                          "AND dn.column_name = 'fastest_lap' AND dn.row_id = rr.id "
                          "WHERE rr.race_id = ra.id)"),
                        q("SELECT COUNT(*) FROM race")),
    }


@app.route("/bulk")
@app.route("/race-control/bulk")
def bulk_index():
    """Where to go to fill something in across the board."""
    return render_template("fw_ws_bulk.html", gaps=_bulk_gaps(get_flask_db()))


@app.route("/bulk/fastestlaps", methods=["GET", "POST"])
@app.route("/race-control/bulk/fastestlaps", methods=["GET", "POST"])
def bulk_fastest_laps():
    """One fastest lap per round, a season at a time.

    Through the season's own results grid this costs a page load, a hunt
    through twelve drivers, one radio and a whole-round save, twenty-four
    times. Here it is one drop-down per round and one save.
    """
    db = get_flask_db()
    if request.method == "POST":
        season_id = request.form.get("season_id", type=int)
        rounds = db.execute(
            "SELECT id FROM race WHERE season_id = ?", (season_id,)).fetchall()
        set_n = cleared_n = 0
        for race in rounds:
            key = "fl_%d" % race["id"]
            if key not in request.form:
                continue
            driver_id = request.form.get(key, type=int)
            # A round whose drop-down still says what the database says
            # was not touched. Saving the page used to rewrite every round
            # on it and strike every one of them off the ledger of
            # invented values - 24 marks gone for one season, untouched.
            holder = db.execute(
                "SELECT driver_id FROM race_result WHERE race_id = ? AND fastest_lap = 1 "
                "ORDER BY id LIMIT 1", (race["id"],)).fetchone()
            if (holder["driver_id"] if holder else None) == (driver_id or None):
                continue
            db.execute("UPDATE race_result SET fastest_lap = 0 WHERE race_id = ?",
                       (race["id"],))
            if driver_id:
                db.execute(
                    "UPDATE race_result SET fastest_lap = 1 "
                    "WHERE race_id = ? AND driver_id = ?", (race["id"], driver_id))
                set_n += 1
            else:
                cleared_n += 1
            # Whatever was here before, it is hand-entered now, so the
            # ledger must stop calling it invented.
            db.execute(
                "DELETE FROM data_note WHERE table_name = 'race_result' "
                "AND column_name = 'fastest_lap' AND row_id IN "
                "(SELECT id FROM race_result WHERE race_id = ?)", (race["id"],))
        # A fastest lap makes a win a super win, which the licence pays
        # more for: the totals are rebuilt here too.
        recompute_totals()
        db.commit()
        flash("Fastest laps saved - %d set, %d cleared." % (set_n, cleared_n), "ok")
        return redirect(url_for("bulk_fastest_laps", season_id=season_id))

    season_id = request.args.get("season_id", type=int)
    seasons = db.execute("""
        SELECT season.id, season.season_number, season.fl_points,
               championship.name AS champ_name,
               (SELECT COUNT(*) FROM race WHERE race.season_id = season.id) AS rounds,
               (SELECT COUNT(*) FROM race ra WHERE ra.season_id = season.id
                  AND NOT EXISTS (SELECT 1 FROM race_result rr
                                  WHERE rr.race_id = ra.id AND rr.fastest_lap = 1)) AS missing,
               (SELECT COUNT(*) FROM race_result rr
                  JOIN race ra ON ra.id = rr.race_id
                  JOIN data_note dn ON dn.table_name = 'race_result'
                       AND dn.column_name = 'fastest_lap' AND dn.row_id = rr.id
                  WHERE ra.season_id = season.id) AS invented
        FROM season JOIN era ON era.id = season.era_id
        JOIN championship ON championship.id = era.championship_id
        ORDER BY championship.name, season.season_number
    """).fetchall()
    if season_id is None:
        nxt = next((s for s in seasons if s["missing"] or s["invented"]), None)
        season_id = nxt["id"] if nxt else (seasons[0]["id"] if seasons else None)

    rounds = []
    if season_id:
        for ra in db.execute("""
            SELECT race.id, race.round_number, circuit.name AS circuit_name,
                   circuit.gp_tag
            FROM race JOIN circuit ON circuit.id = race.circuit_id
            WHERE race.season_id = ? ORDER BY race.round_number
        """, (season_id,)):
            finishers = db.execute("""
                SELECT rr.id, rr.driver_id, rr.finish_position, rr.fastest_lap,
                       d.full_name, te.team_name, te.entry_name,
                       (SELECT 1 FROM data_note dn WHERE dn.table_name = 'race_result'
                          AND dn.column_name = 'fastest_lap' AND dn.row_id = rr.id) AS invented
                FROM race_result rr
                JOIN driver d ON d.id = rr.driver_id
                JOIN team_entry te ON te.id = rr.team_entry_id
                WHERE rr.race_id = ? AND rr.status = 'classified'
                  AND rr.finish_position IS NOT NULL
                ORDER BY rr.finish_position
            """, (ra["id"],)).fetchall()
            holder = next((f for f in finishers if f["fastest_lap"]), None)
            rounds.append({
                "id": ra["id"], "n": ra["round_number"],
                "circuit": ra["gp_tag"] or ra["circuit_name"],
                "finishers": finishers,
                "holder": holder["driver_id"] if holder else None,
                "invented": bool(holder and holder["invented"]),
            })
    current = next((s for s in seasons if s["id"] == season_id), None)
    return render_template("fw_ws_bulk_fl.html", seasons=seasons, rounds=rounds,
                           season_id=season_id, current=current,
                           current_fl_on=season_scoring(season_id)[0] if current else False)


@app.route("/bulk/liveries", methods=["GET", "POST"])
@app.route("/race-control/bulk/liveries", methods=["GET", "POST"])
def bulk_liveries():
    """One row per team entry; saving writes the colours to every season
    row in that entry."""
    db = get_flask_db()
    if request.method == "POST":
        touched = 0
        shown, refused = {}, []
        for key in request.form:
            if not key.startswith("cp_"):
                continue
            ident = key[3:]
            fid, _, entry = ident.partition("|")
            if fid not in shown:
                shown[fid] = {e["name"]: e["stored"] for e in
                              (franchise_entries(int(fid))[0] if fid.isdigit() else [])}
            was = shown[fid].get(entry, {})

            def typed(k):
                """A colour somebody put in the box. Blank is "leave it",
                and so is the value the page itself showed: saving a row
                nobody touched used to write the entry's latest livery
                over every earlier season's, and the page's own grey and
                cyan placeholders into 319 entries that had none."""
                raw = (request.form.get(k + "_" + ident) or "").strip()
                v = clean_colour(raw)
                if raw and v is None:
                    refused.append(raw[:24])
                return None if v is None or v == was.get(k) else v

            cp, cs, ca = typed("cp"), typed("cs"), typed("ca")
            if not (cp or cs or ca):
                continue
            rows = db.execute(
                "SELECT id FROM team_entry WHERE franchise_id = ? "
                "AND COALESCE(entry_name, team_name) = ?", (fid, entry)).fetchall()
            for r in rows:
                db.execute("UPDATE team_entry SET color_primary = COALESCE(?, color_primary), "
                           "color_secondary = COALESCE(?, color_secondary), "
                           "color_accent = COALESCE(?, color_accent) WHERE id = ?",
                           (cp, cs, ca, r["id"]))
            touched += len(rows)
        db.commit()
        if refused:
            flash("Not saved, because %s not a colour (#rgb or #rrggbb): %s." % (
                "it is" if len(refused) == 1 else "they are", ", ".join(refused[:6])), "warn")
        flash("Liveries saved - %d season entr%s updated." % (
            touched, "y" if touched == 1 else "ies") if touched
              else "Nothing changed - no colour was edited.",
              "ok" if touched else "info")
        return redirect(url_for("bulk_liveries"))

    rows = []
    for f in db.execute("SELECT id, original_name FROM franchise ORDER BY original_name"):
        entries, _totals = franchise_entries(f["id"])
        for e in entries:
            seasons = db.execute(
                "SELECT COUNT(*) AS n, SUM(color_primary IS NOT NULL AND color_primary <> '') AS set_n "
                "FROM team_entry WHERE franchise_id = ? AND COALESCE(entry_name, team_name) = ?",
                (f["id"], e["name"])).fetchone()
            rows.append({
                "ident": "%d|%s" % (f["id"], e["name"]),
                "lineage": f["original_name"], "fid": f["id"], "name": e["name"],
                "spans": e["spans"], "seasons": seasons["n"],
                "filled": seasons["set_n"] or 0,
                "cp": e["cp"], "stored": e["stored"],
            })
    return render_template("fw_ws_bulk_liveries.html", rows=rows)


@app.route("/bulk/circuits", methods=["GET", "POST"])
@app.route("/race-control/bulk/circuits", methods=["GET", "POST"])
def bulk_circuits():
    """Every circuit's specs on one screen."""
    db = get_flask_db()
    if request.method == "POST":
        n = 0
        for c in db.execute("SELECT id FROM circuit").fetchall():
            i = c["id"]
            vals = (
                request.form.get("len_%d" % i, type=float),
                request.form.get("type_%d" % i, "").strip() or None,
                request.form.get("pit_%d" % i, "").strip() or None,
                request.form.get("cx_%d" % i, type=int),
                request.form.get("df_%d" % i, type=int),
                request.form.get("rt_%d" % i, type=int),
            )
            if all(v is None for v in vals):
                continue
            db.execute("""UPDATE circuit SET
                length_km = COALESCE(?, length_km),
                circuit_type = COALESCE(?, circuit_type),
                pitlane_type = COALESCE(?, pitlane_type),
                complexity_score = COALESCE(?, complexity_score),
                difficulty_score = COALESCE(?, difficulty_score),
                rating = COALESCE(?, rating) WHERE id = ?""", vals + (i,))
            n += 1
        db.commit()
        flash("Circuit specs saved — %d circuits updated." % n, "ok")
        return redirect(url_for("bulk_circuits"))
    circuits = db.execute("SELECT * FROM circuit ORDER BY name").fetchall()
    return render_template("fw_ws_bulk_circuits.html", circuits=circuits)


@app.route("/bulk/laps", methods=["GET", "POST"])
@app.route("/race-control/bulk/laps", methods=["GET", "POST"])
def bulk_laps():
    """Lap counts, a season at a time — 560 rounds is not one screen."""
    db = get_flask_db()
    if request.method == "POST":
        n = 0
        for key in request.form:
            if not key.startswith("laps_"):
                continue
            v = request.form.get(key, type=int)
            if v is None:
                continue
            db.execute("UPDATE race SET laps_count = ? WHERE id = ?", (v, key[5:]))
            n += 1
        db.commit()
        flash("Lap counts saved — %d rounds updated." % n, "ok")
        return redirect(url_for("bulk_laps", season_id=request.form.get("season_id", type=int)))

    season_id = request.args.get("season_id", type=int)
    seasons = db.execute("""
        SELECT season.id, season.season_number, championship.name AS champ_name,
               (SELECT COUNT(*) FROM race WHERE race.season_id = season.id) AS rounds,
               (SELECT COUNT(*) FROM race WHERE race.season_id = season.id
                  AND race.laps_count IS NULL) AS missing
        FROM season JOIN era ON era.id = season.era_id
        JOIN championship ON championship.id = era.championship_id
        ORDER BY championship.name, season.season_number
    """).fetchall()
    if season_id is None:
        nxt = next((s for s in seasons if s["missing"]), None)
        season_id = nxt["id"] if nxt else (seasons[0]["id"] if seasons else None)
    races = db.execute("""
        SELECT race.*, circuit.name AS circuit_name
        FROM race JOIN circuit ON circuit.id = race.circuit_id
        WHERE race.season_id = ? ORDER BY race.round_number
    """, (season_id,)).fetchall() if season_id else []
    current = next((s for s in seasons if s["id"] == season_id), None)
    return render_template("fw_ws_bulk_laps.html", seasons=seasons, races=races,
                           season_id=season_id, current=current)


# ===========================================================================
#  GLOSSARY
# ===========================================================================

# The words the app uses for things that overlap, and what each one means
# on its own. Grouped, because "team" is ambiguous until you know which of
# three levels is meant.


@app.route("/1.6/glossary")
def glossary():
    """Forwarded: the glossary is fw_views.glossary now."""
    return redirect(url_for("fw.glossary"))


# ===========================================================================
#  CHAMPIONSHIPS — the front page and the hub
# ===========================================================================

# One select for every place a championship is summarised: the card rail,
# the carousel, the hub header. Counts are scoped to the championship
# through era -> season, which is the only path that exists.
CHAMP_SQL = """
    SELECT championship.*,
           (SELECT COUNT(*) FROM era JOIN season ON season.era_id = era.id
            WHERE era.championship_id = championship.id)                  AS season_count,
           (SELECT COUNT(*) FROM era
            WHERE era.championship_id = championship.id)                  AS era_count,
           (SELECT COUNT(DISTINCT te.franchise_id) FROM team_entry te
              JOIN season ON season.id = te.season_id
              JOIN era ON era.id = season.era_id
            WHERE era.championship_id = championship.id)                  AS team_count,
           (SELECT COUNT(DISTINCT rr.driver_id) FROM race_result rr
              JOIN race ON race.id = rr.race_id
              JOIN season ON season.id = race.season_id
              JOIN era ON era.id = season.era_id
            WHERE era.championship_id = championship.id)                  AS driver_count,
           (SELECT COUNT(DISTINCT race.circuit_id) FROM race
              JOIN season ON season.id = race.season_id
              JOIN era ON era.id = season.era_id
            WHERE era.championship_id = championship.id)                  AS circuit_count,
           (SELECT COUNT(DISTINCT rr.race_id) FROM race_result rr
              JOIN race ON race.id = rr.race_id
              JOIN season ON season.id = race.season_id
              JOIN era ON era.id = season.era_id
            WHERE era.championship_id = championship.id)                  AS race_count,
           (SELECT COUNT(*) FROM season JOIN era ON era.id = season.era_id
            WHERE era.championship_id = championship.id
              AND season.is_completed = 0)                                AS live_seasons
    FROM championship
"""

# Eras are told apart by colour on the hub timeline. Assigned in era order,
# so a championship's first era is always the first colour and the read is
# stable. The run is Formula X's generations: light blue, lime, light red,
# yellow, orange, red — cool early, hot late.
ERA_PALETTE = ["#4fc3f7", "#a3e635", "#f87171", "#ffd166",
               "#ff8a2b", "#e5322d", "#c084fc", "#22d3ee"]


def hero_counts(db):
    """The numbers under a wordmark: the same five the dashboard shows."""
    q = lambda sql: db.execute(sql).fetchone()[0]
    return {
        "championships": q("SELECT COUNT(*) FROM championship"),
        "circuits":      q("SELECT COUNT(*) FROM circuit"),
        "franchises":    q("SELECT COUNT(*) FROM franchise"),
        "drivers":       q("SELECT COUNT(*) FROM driver"),
        # Raced, not scheduled: a round with no result has not happened.
        "races_run":     q("SELECT COUNT(DISTINCT race_id) FROM race_result"),
    }


def league_rules():
    """What each league level pays: the title's licence points and the prize.

    The points are DERIVED from the licence class of the level, not read
    from a setting. They were a setting once, on a scale of their own
    (100 down to 20), and it advertised a reward the app no longer gives.
    """
    out = {}
    for t in LEAGUES:
        cls = SLP_BY_LEAGUE.get(t, SLP_DEFAULT_CLASS)
        pts = SLP_CLASSES[cls][3][0]
        prize = get_setting(f"tier{t}_prize") or SETTING_DEFAULTS[f"tier{t}_prize"]
        try:
            prize = int(float(prize))
        except (TypeError, ValueError):
            prize = 0
        out[t] = {"points": pts, "prize": prize, "cls": cls,
                  "needs": SLP_CLASSES[cls][1], "label": SLP_CLASSES[cls][0]}
    return out


def season_ranges(numbers):
    """[1, 2, 3, 5, 7, 8] -> 'S1–S3, S5, S7–S8'."""
    nums = sorted(set(numbers))
    out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append(f"S{nums[i]}" if i == j else f"S{nums[i]}–S{nums[j]}")
        i = j + 1
    return ", ".join(out)


def circuit_iteration(name):
    """'Vermilion Design: Mesa Motorway v3' -> 3; anything else is 1."""
    m = re.search(r"\bv(\d+)\s*$", name or "", re.I)
    return int(m.group(1)) if m else 1


@app.route("/workshop/championships")
@app.route("/race-control/championships")
def list_championships():
    """Race control's list of the championships and their eras. Its 1.6
    address, /championships, is the reading page of 3.0 (fw_views)."""
    db = get_flask_db()
    rows = db.execute(CHAMP_SQL + " ORDER BY tier, sort_order, name").fetchall()
    columns = {t: [] for t in LEAGUES}
    for r in rows:
        columns[r["tier"] if r["tier"] in LEAGUES else 3].append(r)
    return render_template("fw_ws_series_list.html", championships=rows,
                           columns=columns, league_rules=league_rules(),
                           counts=hero_counts(db))


# ---------------------------------------------------------------------------
#  A league move asks (3.0 stage 7, PLAN.md 4.13, docs/licence.md)
# ---------------------------------------------------------------------------
LICENCE_MOVES = ("recount", "keep")


def _champ_seasons(db, cid):
    return db.execute("""SELECT s.id, s.season_number, s.is_completed, s.slp_class
                         FROM season s JOIN era e ON e.id = s.era_id
                         WHERE e.championship_id = ? ORDER BY s.season_number""", (cid,)).fetchall()


def _licence_choice(db, cid, choice, before):
    """Write what a league move's answer means for the seasons' classes.
    recount: every season is priced at the championship's class as it now
    stands. keep: each finished season keeps the class it was raced under
    (`before`, unless an earlier move kept one already); a season not
    finished takes the new one."""
    eras = "SELECT id FROM era WHERE championship_id = ?"
    if choice == "recount":
        db.execute("UPDATE season SET slp_class = NULL WHERE era_id IN (%s)" % eras, (cid,))
    else:
        db.execute("UPDATE season SET slp_class = ? WHERE is_completed = 1 AND slp_class IS NULL "
                   "AND era_id IN (%s)" % eras, (before, cid))
        db.execute("UPDATE season SET slp_class = NULL WHERE is_completed = 0 AND era_id IN (%s)" % eras, (cid,))


def licence_move(db, cid, tier, preset):
    """What moving championship `cid` to league `tier`, with `preset` as its
    class of its own, does to its licence class; None when the class stays
    (a class of its own decides it, or both leagues race to one class).
    For each answer, how many drivers' licence totals change: the real
    routine run inside a savepoint and taken back."""
    c = db.execute("SELECT * FROM championship WHERE id = ?", (cid,)).fetchone()
    if c is None or tier not in LEAGUES:
        return None
    before = slp_class_of(c)
    after = slp_class_of({"tier": tier, "slp_rules_preset": preset})
    if before == after:
        return None
    seasons = _champ_seasons(db, cid)
    open_ = [x for x in seasons if not x["is_completed"]]
    effect = {}
    db.execute("SAVEPOINT league_move")
    try:
        was = recompute_slp()       # the totals as they stand, recounted
    finally:
        db.execute("ROLLBACK TO league_move")
        db.execute("RELEASE league_move")
    for choice in LICENCE_MOVES:
        db.execute("SAVEPOINT league_move")
        try:
            db.execute("UPDATE championship SET tier = ?, slp_rules_preset = ? WHERE id = ?",
                       (tier, preset, cid))
            _licence_choice(db, cid, choice, before)
            now = recompute_slp()
            moved = [d for d in set(was) | set(now) if round(was.get(d, 0)) != round(now.get(d, 0))]
            effect[choice] = {"drivers": len(moved),
                              "points": int(round(sum(now.get(d, 0) - was.get(d, 0) for d in moved)))}
        finally:
            db.execute("ROLLBACK TO league_move")
            db.execute("RELEASE league_move")
    return {"id": cid, "name": c["name"], "from": before, "to": after,
            "from_league": LEAGUES.get(c["tier"], ("League %s" % c["tier"],))[0], "to_league": LEAGUES[tier][0],
            "finished": sum(1 for x in seasons if x["is_completed"]),
            "kept": sum(1 for x in seasons if x["is_completed"] and x["slp_class"]),
            "from_season": open_[-1]["season_number"] if open_ else None,
            "next": (seasons[-1]["season_number"] + 1) if seasons else 1,
            "effect": effect}


def licence_move_words(m, choice):
    """One line saying what an answer did, for the message after a save."""
    if choice == "recount":
        return "%s: every season recounted at the %s class." % (m["name"], m["to"])
    return "%s: the seasons already raced keep their class; the %s class counts from season %d on." % (
        m["name"], m["to"], m["from_season"] or m["next"])


@app.route("/championships/tiers", methods=["POST"])
@app.route("/race-control/championships/tiers", methods=["POST"])
def set_championship_tiers():
    """The league columns of the Championships page, after a drag (1.6,
    restored for 3.0). Body: {"columns": {tier: [championship ids]},
    "licence": {championship id: "recount" | "keep"}}.

    Every column is sent, not just the two that changed, so the order and
    the tier are written together and a stale page cannot half-apply. A
    championship that is not sent keeps its league and its place.

    A move that changes a championship's licence class asks first (3.0
    stage 7): without an answer for it nothing is saved, and the answer is
    409 with `ask`, a line for each such move, what each answer does."""
    data = request.get_json(silent=True)
    cols = data.get("columns", {}) if isinstance(data, dict) else None
    if not isinstance(cols, dict):
        return jsonify(ok=False, updated=0), 400
    answers = data.get("licence") if isinstance(data.get("licence"), dict) else {}
    db = get_flask_db()
    known = {r["id"]: r for r in db.execute("SELECT id, tier, slp_rules_preset FROM championship")}
    plan = []
    for tier, ids in cols.items():
        try:
            tier = int(tier)
        except (TypeError, ValueError):
            continue
        if tier not in LEAGUES or not isinstance(ids, list):
            continue
        for order, cid in enumerate(ids):
            try:
                cid = int(cid)
            except (TypeError, ValueError):
                continue
            if cid in known:
                plan.append((cid, tier, order))
    moves, ask = {}, []
    for cid, tier, _order in plan:
        if known[cid]["tier"] != tier:
            m = licence_move(db, cid, tier, known[cid]["slp_rules_preset"])
            if m:
                moves[cid] = m
                if answers.get(str(cid)) not in LICENCE_MOVES:
                    ask.append(m)
    if ask:
        return jsonify(ok=False, updated=0, ask=ask), 409
    for cid, tier, order in plan:
        db.execute("UPDATE championship SET tier = ?, sort_order = ? WHERE id = ?",
                   (tier, order, cid))
    said = []
    for cid, m in moves.items():
        _licence_choice(db, cid, answers[str(cid)], m["from"])
        said.append(licence_move_words(m, answers[str(cid)]))
    if moves:
        recompute_slp()
    db.commit()
    return jsonify(ok=True, updated=len(plan), said=" ".join(said))


@app.route("/championships/<int:cid>")
def championship_hub(cid):
    """The 1.6 address of a series, forwarded to the new front."""
    return redirect(fw_views.address_of("series", cid))


@app.route("/championships/add", methods=["POST"])
@app.route("/race-control/championships/add", methods=["POST"])
def add_championship():
    name = request.form.get("name", "").strip()
    tier = request.form.get("tier", 1, type=int)
    slp = request.form.get("slp_rules_preset", "").strip() or None
    if not name:
        flash("Championship name is required.", "warn")
        return redirect(url_for("list_championships"))
    db = get_flask_db()
    cur = db.execute(
        "INSERT INTO championship (name, tier, slp_rules_preset) VALUES (?, ?, ?)",
        (name, tier, slp),
    )
    # A season needs an era and a new championship has none, so it starts
    # with one. Its preset is empty until someone fills it in on the Eras
    # page - which is where the championship's page points.
    db.execute("INSERT INTO era (championship_id, name) VALUES (?, 'Era 1')",
               (cur.lastrowid,))
    db.commit()
    flash(f"Championship '{name}' created, with a first era, 'Era 1' - "
          "set its spec and rules on the Eras page.", "ok")
    return redirect(url_for("list_championships"))


@app.route("/championships/<int:cid>/edit", methods=["GET", "POST"])
@app.route("/race-control/championships/<int:cid>/edit", methods=["GET", "POST"])
def edit_championship(cid):
    db = get_flask_db()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        tier = request.form.get("tier", 1, type=int)
        slp = request.form.get("slp_rules_preset", "").strip() or None
        if not name:
            flash("Championship name is required.", "warn")
            return redirect(url_for("edit_championship", cid=cid))
        existing = db.execute(
            "SELECT logo_image, showcar_image, accent_color, showcar FROM championship WHERE id = ?",
            (cid,)).fetchone()
        logo = existing["logo_image"] if existing else None
        new_logo = save_upload(request.files.get("logo_image"), "champ")
        if new_logo:
            delete_upload(logo)
            logo = new_logo
        elif request.form.get("remove_logo"):
            delete_upload(logo)
            logo = None
        car_img = existing["showcar_image"] if existing else None
        new_car = save_upload(request.files.get("showcar_image"), "showcar")
        if new_car:
            delete_upload(car_img)
            car_img = new_car
        elif request.form.get("remove_showcar_image"):
            delete_upload(car_img)
            car_img = None
        # A new league, or a class of its own, that changes the licence
        # class asks first (3.0 stage 7): no answer, nothing saved.
        move = licence_move(db, cid, tier, slp) if tier in LEAGUES else None
        choice = request.form.get("licence")
        if move and choice not in LICENCE_MOVES:
            flash("Nothing was saved: this changes %s's licence class from %s to %s. Choose whether every "
                  "season is recounted at %s, or the seasons already raced keep their class."
                  % (name, move["from"], move["to"], move["to"]), "warn")
            return redirect(url_for("edit_championship", cid=cid, tier=tier, cls=slp or "") + "#league-move")
        db.execute(
            "UPDATE championship SET name = ?, tier = ?, slp_rules_preset = ?, "
            "logo_image = ?, flavour_text = ?, showcar = ?, accent_color = ?, "
            "showcar_image = ? WHERE id = ?",
            (name, tier, slp, logo,
             request.form.get("flavour_text", "").strip() or None,
             (request.form.get("showcar", "").strip() or None) if "showcar" in request.form
             else (existing["showcar"] if existing else None),
             posted_colour("accent_color", existing["accent_color"] if existing else None),
             car_img, cid),
        )
        if move:
            _licence_choice(db, cid, choice, move["from"])
            recompute_slp()
        db.commit()
        flash("Championship updated." + (" " + licence_move_words(move, choice) if move else ""), "ok")
        return redirect(url_for("list_championships"))
    row = db.execute("SELECT * FROM championship WHERE id = ?", (cid,)).fetchone()
    if row is None:
        flash("Championship not found.", "alert")
        return redirect(url_for("list_championships"))
    eras = get_flask_db().execute("""
        SELECT e.id, e.name, (SELECT COUNT(*) FROM season s WHERE s.era_id = e.id) AS n
        FROM era e WHERE e.championship_id = ? ORDER BY e.id""", (cid,)).fetchall()
    seasons = _champ_seasons(db, cid)
    open_ = [x for x in seasons if not x["is_completed"]]
    # The league question, for each league and class the form can pick:
    # what each answer changes (a savepoint each, taken back).
    # The effect turns on the class alone, so one for each other class.
    moves = {}
    for cls in SLP_CLASSES:
        m = licence_move(db, cid, row["tier"], cls)
        if m:
            moves[cls] = m
    return render_template("fw_ws_series.html", championship=row, eras=eras, moves=moves,
                           by_league=SLP_BY_LEAGUE, classes=list(SLP_CLASSES),
                           finished=sum(1 for x in seasons if x["is_completed"]),
                           from_season=open_[-1]["season_number"] if open_ else
                           ((seasons[-1]["season_number"] + 1) if seasons else 1),
                           running=bool(open_))


@app.route("/championships/<int:cid>/delete", methods=["POST"])
@app.route("/race-control/championships/<int:cid>/delete", methods=["POST"])
def delete_championship(cid):
    return _safe_delete("championship", "id", cid, "list_championships")


# ===========================================================================
#  ERAS
# ===========================================================================

def era_spans():
    """{era_id: {"first": year label, "last": year label, "n": seasons,
    "numbers": [season numbers]}} - an era's dates come from its seasons.

    An era is a preset of rules, not a period someone types in: it runs
    from its first season's start to its last season's end, and an era no
    season uses yet has no dates at all.
    """
    out = {}
    for r in get_flask_db().execute("""
        SELECT s.era_id, s.season_number,
               ys.year_number AS y0, COALESCE(ye.year_number, ys.year_number) AS y1
        FROM season s JOIN year ys ON ys.id = s.year_id
        LEFT JOIN year ye ON ye.id = s.end_year_id"""):
        e = out.setdefault(r["era_id"], {"y0": r["y0"], "y1": r["y1"], "numbers": []})
        e["y0"], e["y1"] = min(e["y0"], r["y0"]), max(e["y1"], r["y1"])
        e["numbers"].append(r["season_number"])
    for e in out.values():
        e["numbers"].sort()
        e["n"] = len(e["numbers"])
        e["first"], e["last"] = year_label(e["y0"]), year_label(e["y1"])
    return out


def prune_era_copies(era_id):
    """Drop every season value that merely repeats its era's.

    A season stores only where it departs from its era - that is what the
    highlight on its form means, and what lets the era's preset reach it.
    After an era changes, some departures stop being departures; this
    lets those seasons follow the era again. Returns how many went.
    """
    db = get_flask_db()
    era = db.execute("SELECT * FROM era WHERE id = ?", (era_id,)).fetchone()
    if era is None:
        return 0
    gone = db.execute("""
        DELETE FROM season_rule_value
        WHERE season_id IN (SELECT id FROM season WHERE era_id = ?)
          AND EXISTS (SELECT 1 FROM era_rule_value ev
                      WHERE ev.era_id = ? AND ev.rule_id = season_rule_value.rule_id
                        AND ev.value = season_rule_value.value)""",
        (era_id, era_id)).rowcount
    for col in ["points_scheme"] + [f[0] for f in SPEC_FIELDS]:
        if era[col] not in (None, ""):
            gone += db.execute(
                f"UPDATE season SET {col} = NULL WHERE era_id = ? AND {col} = ?",
                (era_id, era[col])).rowcount
    return gone


@app.route("/eras")
@app.route("/race-control/eras")
def list_eras():
    """Eras are listed with their series, on one page of the Workshop."""
    return redirect(url_for("list_championships"))


@app.route("/eras/add", methods=["POST"])
@app.route("/race-control/eras/add", methods=["POST"])
def add_era():
    """An era is named and given a championship here; everything it sets -
    spec, scoring, rules - is filled in on its own page, which is where
    this sends you."""
    name = request.form.get("name", "").strip()
    champ_id = request.form.get("championship_id", type=int)
    if not name or not champ_id:
        flash("An era needs a name and a championship.", "warn")
        return redirect(url_for("list_eras"))
    db = get_flask_db()
    cur = db.execute("INSERT INTO era (championship_id, name) VALUES (?, ?)",
                     (champ_id, name))
    db.commit()
    flash(f"Era '{name}' created - now set what it brings.", "ok")
    return redirect(url_for("edit_era", eid=cur.lastrowid))


@app.route("/eras/<int:eid>/edit", methods=["GET", "POST"])
@app.route("/race-control/eras/<int:eid>/edit", methods=["GET", "POST"])
def edit_era(eid):
    db = get_flask_db()
    era = db.execute("SELECT * FROM era WHERE id = ?", (eid,)).fetchone()
    if era is None:
        flash("Era not found.", "alert")
        return redirect(url_for("list_eras"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        champ_id = request.form.get("championship_id", type=int)
        if not name or not champ_id:
            flash("An era needs a name and a championship.", "warn")
            return redirect(url_for("edit_era", eid=eid))
        scheme = request.form.get("points_scheme", "").strip() or None
        if scheme and _parse_scheme(scheme) is None:
            flash("Points scoring must be whole numbers separated by commas.", "warn")
            return redirect(url_for("edit_era", eid=eid))
        if scheme:
            scheme = ",".join(str(p) for p in _parse_scheme(scheme))
        spec = []
        for col, _label, _ph, kind in SPEC_FIELDS:
            raw = request.form.get(col, "").strip()
            if kind == "number":
                spec.append(int(raw) if raw.isdigit() and int(raw) > 0 else None)
            else:
                spec.append(raw or None)
        db.execute(
            "UPDATE era SET name = ?, championship_id = ?, base_rules = ?, "
            "points_scheme = ?, penalty_rolling = ?, track_qualifying = ?, track_poles = ?, "
            + ", ".join(f"{c} = ?" for c, *_ in SPEC_FIELDS)
            + " WHERE id = ?",
            [name, champ_id, request.form.get("base_rules", "").strip() or None,
             scheme,
             1 if request.form.get("penalty_rolling") else 0,
             1 if request.form.get("track_qualifying") else 0,
             1 if request.form.get("track_poles") else 0] + spec + [eid])
        save_rule_values("era_rule_value", "era_id", eid, request.form)
        followed = prune_era_copies(eid)
        g.pop("_scheme_cache", None)
        g.pop("_ledger_cache", None)
        db.commit()
        flash("Era saved." + (f" {followed} season setting%s now match the era "
                              "and follow it again." % ("" if followed == 1 else "s")
                              if followed else ""), "ok")
        return redirect(url_for("edit_era", eid=eid))

    championships = db.execute(
        "SELECT * FROM championship ORDER BY sort_order, tier, name COLLATE NOCASE").fetchall()
    seasons = db.execute("""
        SELECT s.id, s.season_number, s.is_completed FROM season s
        WHERE s.era_id = ? ORDER BY s.season_number""", (eid,)).fetchall()
    # How many seasons depart from this preset, rule by rule, so the form
    # can say what a change here will and will not reach.
    departs = {r["rule_id"]: r["n"] for r in db.execute("""
        SELECT v.rule_id, COUNT(*) AS n FROM season_rule_value v
        JOIN season s ON s.id = v.season_id WHERE s.era_id = ?
        GROUP BY v.rule_id""", (eid,))}
    return render_template("fw_ws_era.html", era=era, championships=championships,
                           seasons=seasons, span=era_spans().get(eid),
                           rules=rule_rows(era_id=eid), departs=departs,
                           spec_fields=SPEC_FIELDS,
                           default_scheme=", ".join(str(p) for p in points_scheme()))


@app.route("/eras/<int:eid>/delete", methods=["POST"])
@app.route("/race-control/eras/<int:eid>/delete", methods=["POST"])
def delete_era(eid):
    """The era's preset goes with it - but only if the era itself can go.
    One transaction: if seasons still use the era, the delete fails and
    the preset is rolled back with it, so a refused delete loses nothing."""
    db = get_flask_db()
    try:
        db.execute("DELETE FROM era_rule_value WHERE era_id = ?", (eid,))
        db.execute("DELETE FROM era WHERE id = ?", (eid,))
        db.commit()
        flash("Era deleted.", "ok")
    except sqlite3.IntegrityError:
        db.rollback()
        flash("Cannot delete this era: seasons still use it. Move them to "
              "another era first.", "warn")
    return redirect(url_for("list_eras"))


# ===========================================================================
#  SEASONS
# ===========================================================================

# ---------------------------------------------------------------------------
# Rules: a catalogue, an era's preset, and a season's departures from it
#
# The catalogue is edited in Settings and nowhere else. An era is a preset
# of rules (and of car spec and points scoring); a season plays by its
# era's preset except where it says otherwise. So every value lives in one
# of two tables, and a season's effective value for a rule is its own if it
# has one, otherwise its era's, otherwise not set:
#
#   era_rule_value     the preset
#   season_rule_value  the season's departures from it
#
# A season never stores a value equal to its era's. That is what makes a
# departure mean something - it is the only thing highlighted on the form -
# and what lets a change to the era's preset reach every season that did
# not choose otherwise.
# ---------------------------------------------------------------------------


def rule_rows(era_id=None, season_id=None):
    """Each listed rule, ready for a form or a page: the value in force,
    the era's value underneath it, and whether the season departs from it.
    With no season_id this is simply the era's preset."""
    era_vals = era_rule_values(era_id)
    own = season_rule_overrides(season_id)

    def one(r):
        ev, sv = era_vals.get(r["id"]), own.get(r["id"])
        return {"rule": r, "options": rule_options(r), "era": ev, "own": sv,
                "value": sv if sv is not None else ev, "custom": sv is not None}

    threshold = rule_by_key("penalty_threshold")
    out = []
    for r in rule_catalogue():
        row = one(r)
        if r["rule_key"] == "penalty_points" and threshold is not None:
            row["threshold"] = one(threshold)
        out.append(row)
    return out


def clean_rule_value(rule, raw):
    """A posted value, or None for "not set". Anything that is not one of
    the rule's options - or, for a number, not a whole number above zero -
    is not set, rather than stored as something the app cannot read."""
    raw = (raw or "").strip()
    if not raw:
        return None
    if rule["kind"] == "number":
        try:
            n = int(raw)
        except ValueError:
            return None
        return str(n) if n > 0 else None
    return raw if raw in rule_options(rule) else None


def save_rule_values(table, owner, owner_id, form, inherited=None):
    """Write every posted rule_<id> field for one era or one season.

    Only fields the form actually posted are touched. Blank means not set
    (an era) or inherit (a season). For a season, `inherited` is its era's
    preset and a value equal to it is not stored: a switch put back where
    the era has it is not a departure, and must follow the era if the era
    changes.
    """
    db = get_flask_db()
    inherited = inherited or {}
    changed = 0
    for r in rule_catalogue(listed=False):
        field = "rule_%d" % r["id"]
        if field not in form:
            continue
        value = clean_rule_value(r, form.get(field))
        if value is not None and inherited.get(r["id"]) == value:
            value = None
        if value is None:
            changed += db.execute(
                f"DELETE FROM {table} WHERE {owner} = ? AND rule_id = ?",
                (owner_id, r["id"])).rowcount
        else:
            db.execute(
                f"INSERT INTO {table} ({owner}, rule_id, value) VALUES (?, ?, ?) "
                f"ON CONFLICT({owner}, rule_id) DO UPDATE SET value = excluded.value",
                (owner_id, r["id"], value))
            changed += 1
    # Rules feed the scoring: every memoised figure is now stale.
    for key in ("_rule_value_cache", "_scoring_cache", "_threshold_cache"):
        g.pop(key, None)
    invalidate_standings()
    return changed


def set_season_rule(season_id, key, value):
    """Set one rule on one season by its key - the scoring switches on the
    season page, and the tests. Follows the same no-copy-of-the-era rule."""
    rule = rule_by_key(key)
    if rule is None:
        return
    era = get_flask_db().execute(
        "SELECT era_id FROM season WHERE id = ?", (season_id,)).fetchone()
    save_rule_values("season_rule_value", "season_id", season_id,
                     {"rule_%d" % rule["id"]: value or ""},
                     inherited=era_rule_values(era["era_id"]) if era else {})


# The car spec an era sets and a season may override, in the order the
# forms show them: (column, label, placeholder, input type).
SPEC_FIELDS = [
    ("spec_engine",    "Engine configuration", "e.g. 4.7L V12",         "text"),
    ("spec_induction", "Forced induction",     "None if aspirated",     "text"),
    ("spec_hp",        "Power (hp)",           "e.g. 1060",             "number"),
    ("spec_kg",        "Weight (kg)",          "e.g. 780",              "number"),
    ("spec_gearbox",   "Gearbox",              "e.g. 8 gears",          "text"),
    ("spec_drive",     "Drive",                "RWD, AWD or FWD",       "text"),
    ("spec_tyres",     "Tyre type",            "e.g. Default Slick/Wet", "text"),
    ("spec_disc",      "Disc size",            'e.g. 17"',              "text"),
]


def season_spec(season_row, era_row):
    """[(column, label, value, from_era)] - each spec field in force for a
    season: its own value if it has one, else its era's."""
    out = []
    for col, label, _ph, _t in SPEC_FIELDS:
        own = season_row[col] if col in season_row.keys() else None
        era = era_row[col] if era_row is not None and col in era_row.keys() else None
        value = own if own not in (None, "") else era
        out.append((col, label, value, own in (None, "") and value not in (None, "")))
    return out


# ---------------------------------------------------------------------------
# Season addresses
#
# A season's URL is /<championship>/season<n>, because those are the two
# things that identify it to a person. The id remains the handle every
# route and template passes around; the translation happens once, in the
# url_defaults hook below, so there is exactly one place that knows the
# shape of the address.
# ---------------------------------------------------------------------------
def slugify(name):
    """A URL segment from a name: 'Formula X' -> 'formula-x'."""
    out = re.sub(r"[^a-zA-Z0-9]+", "-", name or "").strip("-").lower()
    return out or "championship"


def champ_slugs():
    """(slug -> championship id, championship id -> slug).

    Two series whose names slug the same would otherwise claim one URL,
    so the later one carries its id. Built in id order, so the mapping
    does not shuffle when a row is renamed.
    """
    if "_champ_slugs" not in g:
        by_slug, by_id = {}, {}
        for row in get_flask_db().execute(
                "SELECT id, name FROM championship ORDER BY id"):
            s = slugify(row["name"])
            if s in by_slug:
                s = "%s-%d" % (s, row["id"])
            by_slug[s] = row["id"]
            by_id[row["id"]] = s
        g._champ_slugs = (by_slug, by_id)
    return g._champ_slugs


def season_address(sid):
    """(championship slug, season number) for one season id, or (None, None)."""
    cache = g.setdefault("_season_addr", {})
    if sid not in cache:
        row = get_flask_db().execute(
            "SELECT era.championship_id AS cid, season.season_number AS n "
            "FROM season JOIN era ON era.id = season.era_id "
            "WHERE season.id = ?", (sid,)).fetchone()
        _by_slug, by_id = champ_slugs()
        cache[sid] = ((by_id.get(row["cid"]), row["n"])
                      if row else (None, None))
    return cache[sid]


def season_by_address(champ, n):
    """The season id at one address, or None."""
    by_slug, _by_id = champ_slugs()
    cid = by_slug.get(champ)
    if cid is None:
        return None
    row = get_flask_db().execute(
        "SELECT season.id FROM season JOIN era ON era.id = season.era_id "
        "WHERE era.championship_id = ? AND season.season_number = ? "
        "ORDER BY season.id", (cid, n)).fetchone()
    return row["id"] if row else None


# Every page under a season takes the same two segments.
SEASON_ENDPOINTS = ("season_detail", "season_results", "carry_grid",
                    "season_manage", "season_end_page")


@app.url_defaults
def _season_pretty_url(endpoint, values):
    """Let url_for('season_detail', sid=...) build the pretty address.

    Every caller still says which season it means by id, which is the only
    thing it reliably knows. Doing the translation here rather than at the
    call sites means the address has one spelling in the whole app.
    """
    if endpoint not in SEASON_ENDPOINTS or "sid" not in values:
        return
    slug, n = season_address(values.pop("sid"))
    # A season that no longer exists has no address. Build one that 404s
    # rather than raising halfway through rendering a page that merely
    # mentions it.
    values["champ"] = slug or "unknown"
    values["n"] = n if n is not None else 0


def arbitrary_counts():
    """{kind: how many values} from the ledger."""
    try:
        return {r["kind"]: r["n"] for r in get_flask_db().execute(
            "SELECT kind, COUNT(*) AS n FROM data_note GROUP BY kind")}
    except sqlite3.OperationalError:
        return {}                      # table not migrated in yet


# ===================================================================
#  Penalties
# ===================================================================
# A penalty used to be a line of free text with a number typed beside
# it, which lets the same offence be worth two points in one race and
# three in the next with nothing to say which was meant. The offences
# are a list the user writes once - name and points - and a result names
# one of them.
#
# The result keeps its own copy of the number. Editing the catalogue
# later must not rewrite a season that has already been raced, so
# race_result.penalty_pts is a SNAPSHOT taken when the result is saved,
# not a lookup through penalty_kind_id.


@app.route("/penalties/add", methods=["POST"])
@app.route("/race-control/penalties/add", methods=["POST"])
def add_penalty_kind():
    name = request.form.get("name", "").strip()
    if not name:
        flash("A penalty needs a name.", "warn")
        return redirect(url_for("settings"))
    pts = max(0, request.form.get("points", type=int) or 0)
    db = get_flask_db()
    db.execute(
        "INSERT INTO penalty_kind (name, points, description) VALUES (?, ?, ?)",
        (name, pts, request.form.get("description", "").strip() or None))
    db.commit()
    flash("Penalty '%s' added, worth %d point%s."
          % (name, pts, "" if pts == 1 else "s"), "ok")
    return redirect(url_for("settings"))


@app.route("/penalties/<int:pid>/edit", methods=["POST"])
@app.route("/race-control/penalties/<int:pid>/edit", methods=["POST"])
def edit_penalty_kind(pid):
    """Editing the points changes what FUTURE results are worth.

    Results already saved keep the number they were given, because a
    season that has been raced is a record and not a query.
    """
    name = request.form.get("name", "").strip()
    if not name:
        flash("A penalty needs a name.", "warn")
        return redirect(url_for("settings"))
    db = get_flask_db()
    db.execute(
        "UPDATE penalty_kind SET name = ?, points = ?, description = ? WHERE id = ?",
        (name, max(0, request.form.get("points", type=int) or 0),
         request.form.get("description", "").strip() or None, pid))
    db.commit()
    flash("Penalty updated. Results already recorded keep the points they "
          "were given.", "ok")
    return redirect(url_for("settings"))


@app.route("/penalties/<int:pid>/archive", methods=["POST"])
@app.route("/race-control/penalties/<int:pid>/archive", methods=["POST"])
def archive_penalty_kind(pid):
    """Keep it off the entry form without disturbing the results that used it."""
    db = get_flask_db()
    row = db.execute("SELECT * FROM penalty_kind WHERE id = ?", (pid,)).fetchone()
    if row is None:
        flash("Penalty not found.", "alert")
        return redirect(url_for("settings"))
    now = 0 if row["is_archived"] else 1
    db.execute("UPDATE penalty_kind SET is_archived = ? WHERE id = ?", (now, pid))
    db.commit()
    flash("Penalty '%s' %s." % (row["name"], "archived" if now else "restored"), "ok")
    return redirect(url_for("settings"))


@app.route("/penalties/<int:pid>/delete", methods=["POST"])
@app.route("/race-control/penalties/<int:pid>/delete", methods=["POST"])
def delete_penalty_kind(pid):
    """Only ever possible while no result names it."""
    db = get_flask_db()
    used = db.execute(
        "SELECT COUNT(*) AS c FROM race_result WHERE penalty_kind_id = ?",
        (pid,)).fetchone()["c"]
    if used:
        flash("That penalty is on %d result%s - archive it instead, so the "
              "history stays intact." % (used, "" if used == 1 else "s"), "warn")
        return redirect(url_for("settings"))
    db.execute("DELETE FROM penalty_kind WHERE id = ?", (pid,))
    db.commit()
    flash("Penalty deleted.", "ok")
    return redirect(url_for("settings"))


# ===================================================================
#  The Super Licence
# ===================================================================
# A points ladder that says which class a driver has qualified to race
# in, and doubles as the prestige score for a career. Two halves:
#
#   race points          earned result by result, stored on the result
#   championship points  earned once, for where the season finished
#
# Nothing is ever deducted. The ruleset as first written took points off
# below 17th in Formula X and stripped fifteen from a former top-three
# finisher, which pushed good drivers out of the category for driving a
# slow car - half a twenty-car grid finishes below tenth by arithmetic.
#
# The championship award pays the top HALF of the field in Formula X, so
# a smaller grid pays fewer people rather than paying them differently.
# The value is fixed to the finishing POSITION: SLP is a career tally, so
# fifth in season 3 must be worth what fifth in season 19 is worth, or
# comparing two drivers' totals means nothing.

# The licence class IS the league level. The requirement descends with
# the league, so a championship's level is the only thing that decides
# what a season there is worth.
#
#   1  Masterclass   X    15 points to enter
#   2  Professional  S2    5
#   3  Extra         S1    1
#   4  4th League    A     0
#   5  Experimental  A     0


# ===================================================================
#  The season board
# ===================================================================
def season_splits(total):
    """The rounds a season's progressive leaderboards are taken at.

    The brief, in order - the first rule that matches wins, so a
    twenty-four round season divides into quarters rather than thirds
    even though both divide it evenly:

        under 6 rounds      the full season only
        6 to 15             half, then full
        16+ divisible by 4  quarters
        16+ divisible by 3  thirds
        16+ otherwise       an estimated half, then full

    Returns [(label, round_number), ...], always ending on the full
    distance.
    """
    if total <= 0:
        return []
    if total < 6:
        return [("Full season", total)]
    if total < 16:
        return [("Half", -(-total // 2)), ("Full season", total)]
    if total % 4 == 0:
        q = total // 4
        return [("Quarter", q), ("Half", 2 * q), ("Three quarters", 3 * q),
                ("Full season", total)]
    if total % 3 == 0:
        t = total // 3
        return [("First third", t), ("Two thirds", 2 * t), ("Full season", total)]
    return [("Half (est.)", -(-total // 2)), ("Full season", total)]


def season_board(sid):
    """Everything the season page prints, from one pass over its results.

    Four views of one set of rows - the grand table, the constructors'
    table, the progressive leaderboards and the awards - so they cannot
    disagree with each other, and the full-distance order is the one
    compute_standings already handed every other page.
    """
    db = get_flask_db()
    fl_on, pen_on = season_scoring(sid)
    scheme = points_scheme(sid)

    # -- the calendar, as table columns --
    rounds = []
    for r in db.execute("""
        SELECT race.id, race.round_number, race.weather_tag, race.time_of_day,
               race.is_cancelled,
               circuit.id AS circuit_id, circuit.name AS circuit_name,
               circuit.gp_tag
        FROM race JOIN circuit ON race.circuit_id = circuit.id
        WHERE race.season_id = ? ORDER BY race.round_number
    """, (sid,)):
        wk, wlabel, wicon = read_weather(r["weather_tag"])
        tk, tlabel, ticon = read_time(r["time_of_day"], r["weather_tag"])
        rounds.append({
            "id": r["id"], "n": r["round_number"],
            "circuit_id": r["circuit_id"], "circuit": r["circuit_name"],
            # Without a tag the header falls back to the full name, which
            # is the thing the tag exists to avoid - but a blank column
            # heading is worse than a long one.
            "tag": r["gp_tag"] or r["circuit_name"],
            "tagged": bool(r["gp_tag"]),
            # On the calendar and never run. Its column stays, because it
            # is part of what the season was; it is not a round to score.
            "cancelled": bool(r["is_cancelled"]),
            "weather": {"key": wk, "label": wlabel, "icon": wicon},
            "time": {"key": tk, "label": tlabel, "icon": ticon},
        })

    # -- every driver the season knows about --
    # A contracted driver who never took a start is a fact about the
    # season; a result whose contract was later deleted must not vanish
    # from the table. Both end up here.
    entries = {}
    for c in db.execute("""
        SELECT c.driver_id, c.team_entry_id, c.priority_order,
               COALESCE(c.race_number, d.preferred_number) AS number,
               d.full_name, d.nationality,
               te.team_name, te.entry_name, te.color_primary
        FROM contract c
        JOIN driver d ON d.id = c.driver_id
        JOIN team_entry te ON te.id = c.team_entry_id
        WHERE te.season_id = ?
        ORDER BY te.team_name, (c.priority_order IS NULL), c.priority_order
    """, (sid,)):
        entries[c["driver_id"]] = {
            "id": c["driver_id"], "name": c["full_name"],
            "nat": c["nationality"], "number": c["number"],
            "te": c["team_entry_id"], "team": c["entry_name"] or c["team_name"],
            "color": c["color_primary"], "seat": c["priority_order"],
        }

    results = db.execute("""
        SELECT rr.*, d.full_name, d.nationality, te.team_name, te.entry_name,
               te.color_primary, race.round_number, pk.name AS kind_name
        FROM race_result rr
        JOIN driver d ON d.id = rr.driver_id
        JOIN team_entry te ON te.id = rr.team_entry_id
        JOIN race ON race.id = rr.race_id
        LEFT JOIN penalty_kind pk ON pk.id = rr.penalty_kind_id
        WHERE race.season_id = ?
        ORDER BY race.round_number, (rr.finish_position IS NULL), rr.finish_position
    """, (sid,)).fetchall()

    def blank():
        return {"pts": 0, "fl": 0, "fl_pts": 0, "pen": 0, "pen_pts": 0,
                "wins": 0, "podiums": 0, "starts": 0, "dnf": 0, "cells": {}}

    # One source of fastest laps per season, as in compute_standings:
    # where the codex records them as season totals, those decide, and a
    # lap ticked on a round in that season counts for nothing.
    on_record = fl_points_on_record(sid) if fl_on else {}

    tally, by_round = {}, {}
    for r in results:
        did = r["driver_id"]
        if did not in entries:
            entries[did] = {
                "id": did, "name": r["full_name"], "nat": r["nationality"],
                "number": None, "te": r["team_entry_id"],
                "team": r["entry_name"] or r["team_name"],
                "color": r["color_primary"], "seat": None,
            }
        row = tally.setdefault(did, blank())
        classified = r["status"] == "classified"
        pos = r["finish_position"] if classified else None
        base = points_for_position(pos, scheme) if classified else 0
        flp = 1 if (fl_on and not on_record and classified
                    and r["fastest_lap"]) else 0
        penp = r["penalty_pts"] or 0
        key, label, tip = read_status(r["status"])
        row["cells"][r["race_id"]] = {
            "pos": pos, "status": key, "label": label, "tip": tip,
            "fl": bool(r["fastest_lap"]),
            # A cell is penalised if it names an offence OR carries a
            # note OR cost points. Keying the badge on the free-text
            # column alone meant a penalty picked from the catalogue -
            # the normal way to enter one - never lit it.
            "pen": bool(r["penalty_kind_id"] or r["penalty"] or penp),
            "pen_kind": r["kind_name"], "pen_note": r["penalty"],
            "pen_pts": penp, "pts": base + flp,
            "win": classified and pos == 1,
            "podium": classified and pos is not None and pos <= 3,
        }
        row["pts"] += base + flp
        row["fl_pts"] += flp
        row["fl"] += 1 if (r["fastest_lap"] and not on_record) else 0
        row["pen_pts"] += penp
        row["pen"] += 1 if (r["penalty"] or penp) else 0
        row["starts"] += 1
        if classified and pos == 1:
            row["wins"] += 1
        if classified and pos is not None and pos <= 3:
            row["podiums"] += 1
        if key == "DNF":
            row["dnf"] += 1
        by_round.setdefault(did, {})[r["race_id"]] = base + flp

    # The totals on record join the full-distance figures.
    for did, n in on_record.items():
        row = tally.get(did)
        if row is not None:
            row["fl_pts"] += n
            row["fl"] += n
            row["pts"] += n

    # The full-distance order is the one every other page already prints.
    order, team_rows, _u, _t = compute_standings(sid)
    placed = {d["id"] for d in order}
    drivers = [dict(entries[d["id"]], **(tally.get(d["id"]) or blank()))
               for d in order if d["id"] in entries]
    drivers += [dict(e, **(tally.get(did) or blank()))
                for did, e in entries.items() if did not in placed]
    # The place compute_standings gave, which two drivers can share; a
    # driver with no result yet follows on, in the order of the grid.
    place = {d["id"]: (d["rank"], d["level"]) for d in order}
    for i, row in enumerate(drivers):
        row["rank"], row["level"] = place.get(row["id"], (i + 1, False))

    # -- constructors --
    # constructor_ranks is the app's single answer to "who finished
    # where", so this table, the championship hub and the season's own
    # standings widget cannot print different placings for one season.
    tranks, torder = constructor_ranks(sid, team_rows)
    meta = {t["id"]: t for t in db.execute("""
        SELECT te.id, te.team_name, te.entry_name, te.color_primary,
               te.franchise_id, te.current_budget, te.wcc_position,
               m.name AS manufacturer
        FROM team_entry te JOIN manufacturer m ON m.id = te.manufacturer_id
        WHERE te.season_id = ?
    """, (sid,))}
    by_team = {}
    for row in drivers:
        if row["te"]:
            by_team.setdefault(row["te"], []).append(row)
    teams = []
    for te_id in torder + [i for i in meta if i not in tranks]:
        m = meta.get(te_id)
        if m is None:
            continue
        seats = sorted(by_team.get(te_id, []), key=lambda r: (-r["pts"], r["name"]))
        teams.append({
            "id": te_id, "rank": tranks.get(te_id, len(teams) + 1),
            "name": m["entry_name"] or m["team_name"],
            "franchise_id": m["franchise_id"], "color": m["color_primary"],
            "manufacturer": m["manufacturer"], "budget": m["current_budget"],
            "recorded": m["wcc_position"],
            "seats": seats,
            "pts": sum(r["pts"] for r in seats),
            "fl": sum(r["fl"] for r in seats),
            "wins": sum(r["wins"] for r in seats),
            "podiums": sum(r["podiums"] for r in seats),
        })
    seat_max = max([len(t["seats"]) for t in teams] or [0])

    # -- the progressive leaderboards --
    splits = []
    prev_rank, prev_pts = {}, {}
    # Over the rounds that were run: a cancelled one is not a quarter
    # of anything.
    run = [r for r in rounds if not r["cancelled"]]
    for si, (label, upto) in enumerate(season_splits(len(run))):
        ids = {r["id"] for r in run[:upto]}
        rows_out = []
        for row in drivers:
            got = sum(p for rid, p in by_round.get(row["id"], {}).items()
                      if rid in ids)
            # Season totals belong to the full distance only.
            if upto == len(run):
                got += on_record.get(row["id"], 0)
            cells = tally.get(row["id"], {}).get("cells", {})
            wins = sum(1 for rid, c in cells.items() if rid in ids and c["win"])
            pods = sum(1 for rid, c in cells.items() if rid in ids and c["podium"])
            places = {}
            for rid, c in cells.items():
                if rid in ids and c["status"] == "classified" and c["pos"]:
                    places[c["pos"]] = places.get(c["pos"], 0) + 1
            rows_out.append({"id": row["id"], "name": row["name"],
                             "team": row["team"], "color": row["color"],
                             "number": row["number"], "pts": got,
                             "points": got, "places": places,
                             "_w": wins, "_p": pods})
        # The same rule compute_standings uses, so the leaderboard at the
        # full distance IS the full standings and not a near miss.
        rows_out = rank_by_countback(rows_out)
        for r in rows_out:
            r["gained"] = r["pts"] - prev_pts.get(r["id"], 0)
            was = prev_rank.get(r["id"])
            if si == 0 or was is None:
                r["move"], r["places"] = "first", 0
            elif was == r["rank"]:
                r["move"], r["places"] = "same", 0
            elif was > r["rank"]:
                r["move"], r["places"] = "up", was - r["rank"]
            else:
                r["move"], r["places"] = "down", r["rank"] - was
        # Biggest three hauls of this stretch in podium colours, the
        # smallest in red. Distinct values, so a tie shares a colour
        # rather than pushing the third-best out of the list.
        gains = sorted({r["gained"] for r in rows_out if r["gained"] > 0},
                       reverse=True)[:3]
        low = min((r["gained"] for r in rows_out), default=None)
        for r in rows_out:
            r["gain_rank"] = gains.index(r["gained"]) + 1 if r["gained"] in gains else 0
            r["gain_worst"] = (low is not None and r["gained"] == low
                               and len(rows_out) > 1 and si > 0)
        splits.append({"label": label, "upto": upto, "total": len(rounds),
                       "first": si == 0, "rows": rows_out})
        prev_rank = {r["id"]: r["rank"] for r in rows_out}
        prev_pts = {r["id"]: r["pts"] for r in rows_out}

    # -- awards --
    # Four of them, all read off what is already computed. The Fastest
    # Lapper is the one the brief asked for - most fastest laps, ties
    # broken on wins - and the other three are the same panel's worth of
    # answers to "who had the season", which is the question somebody
    # opening this page is asking.
    fl_rank = sorted((r for r in drivers if r["fl"]),
                     key=lambda r: (-r["fl"], -r["wins"], r["name"]))
    win_rank = sorted((r for r in drivers if r["wins"]),
                      key=lambda r: (-r["wins"], -r["pts"], r["name"]))
    awards = {
        "champion": drivers[0] if drivers and drivers[0]["pts"] else None,
        "constructor": teams[0] if teams and teams[0]["pts"] else None,
        "most_wins": win_rank[0] if win_rank else None,
        "wins_shared": len(win_rank) > 1 and win_rank[0]["wins"] == win_rank[1]["wins"],
        "fastest_lapper": fl_rank[0] if fl_rank else None,
        "fl_total": sum(r["fl"] for r in drivers),
        "fl_shared": len(fl_rank) > 1 and fl_rank[0]["fl"] == fl_rank[1]["fl"]
                     and fl_rank[0]["wins"] == fl_rank[1]["wins"],
    }

    scored = sum(1 for r in rounds
                 if any(r["id"] in d["cells"] for d in drivers))

    # -- penalties, and the bans that follow from them --
    # Read off the ledger, which is the season's own tally unless the
    # era's points last a year - then it is what STANDS against each
    # driver now, last season's unexpired points included. `live` is the
    # figure the page prints; `over` is "banned", which is the round the
    # threshold was reached, not where the total happens to sit today.
    ledger = penalty_ledger(sid)
    threshold = ledger["threshold"]
    pen_rows = sorted((e for e in ledger["drivers"].values()
                       if e["count"] or e["carried_now"]),
                      key=lambda e: (-e["live"], -e["points"], -e["count"], e["name"]))
    for e in pen_rows:
        e["over"] = e["reached"] is not None
    for d in drivers:
        e = ledger["drivers"].get(d["id"])
        d["pen_carried"] = e["carried_now"] if e else 0
        d["pen_live"] = (d["pen_pts"] or 0) + d["pen_carried"]

    return {
        "rounds": rounds, "drivers": drivers, "teams": teams,
        "seat_max": seat_max, "splits": splits, "awards": awards,
        "fl_on": fl_on, "pen_on": pen_on, "scheme": scheme, "scored": scored,
        # Where this season's fastest-lap points come from: "totals" (the
        # codex, per driver; its rounds do not all say who set the lap),
        # "rounds", or "none" recorded at all.
        "fl_source": "totals" if on_record else (
            "rounds" if any(r["fastest_lap"] for r in results) else "none"),
        "penalties": pen_rows, "threshold": threshold,
        "pen_rolling": ledger["rolling"], "pen_from": ledger["prev"],
        "bans": season_bans(sid), "serving": season_ban_list(sid),
        "banned_racing": banned_but_racing(sid),
    }

def season_has_raced(season_id):
    """True once a season is over or holds a result. From then on it is a
    record, and nothing offers to carry a grid into it."""
    db = get_flask_db()
    row = db.execute("SELECT is_completed FROM season WHERE id = ?", (season_id,)).fetchone()
    if row is None or row["is_completed"]:
        return True
    return db.execute(
        "SELECT 1 FROM race_result rr JOIN race ra ON ra.id = rr.race_id "
        "WHERE ra.season_id = ? LIMIT 1", (season_id,)).fetchone() is not None


@app.route("/health/rebuild", methods=["POST"])
@app.route("/race-control/health/rebuild", methods=["POST"])
def rebuild_totals():
    """Rebuild every figure that is derived from results, on request.

    A save of results does this by itself now. The button is for totals
    that went stale some other way: a rule that changed how places are
    decided, a database restored from a snapshot, a correction made
    outside the app.
    """
    recompute_totals()
    get_flask_db().commit()
    flash("Totals rebuilt from the results: every driver's career figures and "
          "licence, every constructor's and engine maker's wins, podiums and titles.", "ok")
    return redirect(url_for("data_health"))


@app.route("/seasons")
def list_seasons():
    """The list page is gone; the timeline is the index of seasons.

    Kept as a redirect rather than deleted outright: it was the address in
    the bar for months, and a bookmark that 404s is a worse answer than the
    page that replaced it.
    """
    return redirect(url_for("timeline"))


@app.route("/seasons/<int:sid>")
def season_by_id(sid):
    """The old address, forwarded to the new one.

    Nothing in the app builds this any more, but the id form is what every
    link printed until now."""
    slug, n = season_address(sid)
    if slug is None:
        flash("Season not found.", "alert")
        return redirect(url_for("timeline"))
    return redirect(url_for("season_detail", champ=slug, n=n))


@app.route("/seasons/add", methods=["POST"])
@app.route("/race-control/seasons/add", methods=["POST"])
def add_season():
    era_id = request.form.get("era_id", type=int)
    year_id = posted_year_id("year_number", "year_id")
    season_number = request.form.get("season_number", type=int)
    extra_rules = request.form.get("extra_rules", "").strip() or None
    spec_kg = request.form.get("spec_kg", type=int)
    spec_hp = request.form.get("spec_hp", type=int)
    spec_engine = request.form.get("spec_engine", "").strip() or None
    start_quarter = request.form.get("start_quarter", 1, type=int)
    end_quarter = request.form.get("end_quarter", 4, type=int)
    end_year_id = posted_year_id("end_year_number", "end_year_id")
    back = request.form.get("back") or url_for("list_championships")
    if not era_id or not year_id or season_number is None:
        flash("Era, year, and season number are required.", "warn")
        return redirect(back)
    db = get_flask_db()
    db.execute(
        "INSERT INTO season (era_id, year_id, season_number, extra_rules, "
        "spec_kg, spec_hp, spec_engine, start_quarter, end_quarter, end_year_id) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (era_id, year_id, season_number, extra_rules, spec_kg, spec_hp,
         spec_engine, start_quarter, end_quarter, end_year_id),
    )
    new_id = db.execute("SELECT last_insert_rowid() AS id").fetchone()["id"]
    # Nothing to copy: a new season plays by its era's spec, scoring and
    # rules until its edit page says otherwise.
    db.commit()
    flash(f"Season #{season_number} created.", "ok")
    return redirect(url_for("season_detail", sid=new_id))


@app.route("/seasons/<int:sid>/edit", methods=["GET", "POST"])
@app.route("/race-control/seasons/<int:sid>/edit", methods=["GET", "POST"])
def edit_season(sid):
    """A season plays by its era - its spec, its scoring, its rules - and
    this form holds only what the season does differently. Every inherited
    value is shown faintly or plainly; everything the season changes is
    highlighted, and blank means "same as the era"."""
    db = get_flask_db()
    row = db.execute("SELECT * FROM season WHERE id = ?", (sid,)).fetchone()
    if row is None:
        abort(404)
    if request.method == "POST":
        era_id = request.form.get("era_id", type=int)
        year_id = posted_year_id("year_number", "year_id")
        season_number = request.form.get("season_number", type=int)
        if not era_id or not year_id or season_number is None:
            flash("A season needs an era, a starting year and a number.", "warn")
            return redirect(url_for("edit_season", sid=sid))
        scheme = request.form.get("points_scheme", "").strip() or None
        if scheme and _parse_scheme(scheme) is None:
            flash("Points scoring must be whole numbers separated by commas.", "warn")
            return redirect(url_for("edit_season", sid=sid))
        if scheme:
            scheme = ",".join(str(p) for p in _parse_scheme(scheme))
        spec = []
        for col, _label, _ph, kind in SPEC_FIELDS:
            raw = request.form.get(col, "").strip()
            if kind == "number":
                spec.append(int(raw) if raw.isdigit() and int(raw) > 0 else None)
            else:
                spec.append(raw or None)
        db.execute(
            "UPDATE season SET era_id = ?, year_id = ?, season_number = ?, "
            "start_quarter = ?, end_quarter = ?, end_year_id = ?, summary = ?, "
            "extra_rules = ?, points_scheme = ?, "
            + ", ".join(f"{c} = ?" for c, *_ in SPEC_FIELDS) + " WHERE id = ?",
            [era_id, year_id, season_number,
             request.form.get("start_quarter", 1, type=int),
             request.form.get("end_quarter", 4, type=int),
             posted_year_id("end_year_number", "end_year_id"),
             request.form.get("summary", "").strip() or None,
             request.form.get("extra_rules", "").strip() or None,
             scheme] + spec + [sid])
        # Measured against the era the season is in NOW - moving it to
        # another era keeps what it changed, and drops what the new era
        # already has.
        save_rule_values("season_rule_value", "season_id", sid, request.form,
                         inherited=era_rule_values(era_id))
        prune_era_copies(era_id)
        g.pop("_scheme_cache", None)
        db.commit()
        # The address carries the season number and the championship, and
        # this form can change both. Drop the memoised address so the
        # redirect below is built from what was just written, not from what
        # was read at the top of the request.
        g.pop("_season_addr", None)
        flash("Season updated.", "ok")
        return redirect(url_for("season_detail", sid=sid))

    era = db.execute("SELECT * FROM era WHERE id = ?", (row["era_id"],)).fetchone()
    eras = db.execute("""
        SELECT era.*, championship.name AS champ_name, championship.id AS champ_id
        FROM era JOIN championship ON era.championship_id = championship.id
        ORDER BY championship.sort_order, championship.name COLLATE NOCASE, era.id
    """).fetchall()
    years = db.execute("SELECT * FROM year ORDER BY year_number").fetchall()
    return render_template("fw_ws_season.html", season=row, era=era, eras=eras,
                           years=years, rules=rule_rows(era_id=row["era_id"], season_id=sid),
                           spec_fields=SPEC_FIELDS,
                           era_scheme=(era["points_scheme"] if era and era["points_scheme"]
                                       else ", ".join(str(p) for p in points_scheme())))


@app.route("/seasons/<int:sid>/delete", methods=["POST"])
@app.route("/race-control/seasons/<int:sid>/delete", methods=["POST"])
def delete_season(sid):
    row = get_flask_db().execute(
        "SELECT era.championship_id AS cid FROM season "
        "JOIN era ON era.id = season.era_id WHERE season.id = ?", (sid,)).fetchone()
    if row is None:
        abort(404)
    # Every season carries rule values now, so they go first - in the same
    # transaction as the season, so a season that still has races or
    # entries keeps its rules when its delete is refused.
    db = get_flask_db()
    # Says what is in the way, by name and number, before trying.
    blockers = _season_blockers(db, sid)
    if blockers:
        flash("Cannot delete this season while it still has %s. Nothing was "
              "deleted." % ", ".join(blockers), "warn")
        return redirect(url_for("season_manage", sid=sid))
    try:
        db.execute("DELETE FROM season_rule_value WHERE season_id = ?", (sid,))
        db.execute("DELETE FROM season_rule_state WHERE season_id = ?", (sid,))
        db.execute("DELETE FROM season_close WHERE season_id = ?", (sid,))
        db.execute("DELETE FROM season WHERE id = ?", (sid,))
        db.commit()
        flash("Season deleted.", "ok")
    except sqlite3.IntegrityError:
        db.rollback()
        flash("Cannot delete this season: other records still point at it. "
              "Nothing was deleted.", "warn")
        return redirect(url_for("season_manage", sid=sid))
    return redirect(url_for("championship_hub", cid=row["cid"]))


@app.route("/<champ>/season<int:n>")
def season_detail(champ, n):
    """The 1.6 address of a season, forwarded to its page in the new front.
    Every save that ends on a season still says url_for('season_detail')."""
    if season_by_address(champ, n) is None:
        abort(404)
    return redirect(url_for("fw.season", slug=champ, n=n))


@app.route("/seasons/<int:sid>/calendar", methods=["POST"])
@app.route("/race-control/seasons/<int:sid>/calendar", methods=["POST"])
def build_season_calendar(sid):
    """Create several rounds at once, numbered in the order given.

    One round per form submit, each redirecting to an unscoped /races,
    is what building a twenty-four round season used to cost. Which
    circuits a season visits is the customer's decision and nothing here
    chooses any of them - this only stops the choosing costing a page
    load a time.

    Appends: the first new round is one past the highest that exists, so
    running it twice extends rather than renumbers.
    """
    db = get_flask_db()
    if db.execute("SELECT 1 FROM season WHERE id = ?", (sid,)).fetchone() is None:
        abort(404)
    ids = request.form.getlist("circuit_ids", type=int)
    ids = [c for c in ids if c]
    if not ids:
        flash("Pick at least one circuit.", "warn")
        return redirect(url_for("season_detail", sid=sid))

    known = {r["id"] for r in db.execute("SELECT id FROM circuit")}
    unknown = [c for c in ids if c not in known]
    if unknown:
        flash("Ignored %d circuit(s) that do not exist." % len(unknown), "warn")
        ids = [c for c in ids if c in known]

    start = (db.execute("SELECT COALESCE(MAX(round_number), 0) AS n FROM race "
                        "WHERE season_id = ?", (sid,)).fetchone()["n"]) + 1
    made = 0
    for offset, circuit_id in enumerate(ids):
        try:
            db.execute(
                "INSERT INTO race (season_id, circuit_id, round_number) "
                "VALUES (?, ?, ?)", (sid, circuit_id, start + offset))
            made += 1
        except sqlite3.IntegrityError:
            # A round number already taken. Skip it rather than renumber
            # somebody else's calendar underneath them.
            pass
    db.commit()
    flash("Calendar extended - %d round%s added, numbered %d to %d."
          % (made, "" if made == 1 else "s", start, start + made - 1)
          if made else "No rounds added.", "ok" if made else "warn")
    return redirect(url_for("season_detail", sid=sid))


@app.route("/seasons/<int:sid>/scoring", methods=["POST"])
@app.route("/race-control/seasons/<int:sid>/scoring", methods=["POST"])
def save_season_scoring(sid):
    """The two scoring switches and the ban threshold, saved on their own.

    Deliberately NOT a slice of edit_season: that form rewrites every
    field on the season, so using it to flip one switch means every other
    value on the page has to be correct at the same moment. This touches
    three columns and nothing else.
    """
    db = get_flask_db()
    if db.execute("SELECT 1 FROM season WHERE id = ?", (sid,)).fetchone() is None:
        abort(404)
    fl = 1 if request.form.get("fl_points") else 0
    pen = 1 if request.form.get("penalty_points") else 0
    threshold = request.form.get("penalty_threshold", type=int)
    # Written as the season's rules, through the same save as the edit
    # form - so a switch put back where the era has it stops being a
    # departure from the era rather than becoming a copy of it.
    #
    # And only a switch that was MOVED is written. An unticked box on a
    # season whose rule is not set anywhere used to be saved as "No" - a
    # departure from the era stored by pressing Save on a form nobody had
    # touched, which the season's own edit form then showed as a change.
    for key, on in (("fl_points", fl), ("penalty_points", pen)):
        rule = rule_by_key(key)
        if rule is None:
            continue
        if bool(on) == rule_is_on(rule, season_rule_value(sid, key)):
            continue
        opts = rule_options(rule)
        set_season_rule(sid, key, opts[0] if on else opts[-1])
    set_season_rule(sid, "penalty_threshold",
                    str(threshold) if threshold and threshold > 0 else "")
    db.commit()
    bits = []
    bits.append("fastest lap %s" % ("scores a point" if fl else "scores nothing"))
    bits.append("penalty points %s" % ("counted" if pen else "not counted"))
    if pen and threshold:
        bits.append("ban at %d" % threshold)
    flash("Scoring updated - " + ", ".join(bits) + ".", "ok")
    return redirect(url_for("season_detail", sid=sid))


@app.route("/seasons/<int:sid>/end", methods=["POST"])
@app.route("/race-control/seasons/<int:sid>/end", methods=["POST"])
def end_season(sid):
    """End a season: snapshot, apply, record what changed.

    The page that leads here has already shown what will change
    (season_end_page). A season with no calendar or no result is refused
    unless the form says END in words - posting to this address used to
    close season 20 with no rounds in it, and nothing could undo it.
    """
    db = get_flask_db()
    season = db.execute("SELECT * FROM season WHERE id = ?", (sid,)).fetchone()
    if season is None:
        abort(404)
    if season["is_completed"]:
        flash("That season is already finished. Nothing was changed.", "warn")
        return redirect(url_for("season_manage", sid=sid))
    stops = [m for m in season_end_missing(db, sid) if m["level"] == "stop"]
    if stops and (request.form.get("confirm") or "").strip() != "END":
        flash("%s Type END to end it anyway. Nothing was changed." % stops[0]["text"],
              "warn")
        return redirect(url_for("season_end_page", sid=sid))

    slug, n = season_address(sid)
    snap = snapshot_database(label="before-ending-%s-season-%s" % (slug, n))
    before = season_end_state(db)
    _end_season_core(db, season, money_on())
    ch = season_end_changes(before, season_end_state(db))
    # What "Re-open season" puts back: every stored value this changed,
    # as it stood. Totals that are rebuilt from results are not in it -
    # re-opening rebuilds them again.
    record = {
        "budgets": {str(i): was for i, _n, was, _now in ch["budgets"]},
        "values": {str(i): was for i, _n, was, _now in ch["values"]},
        "loans_repaid": ch["loans_repaid"], "loans_made": ch["loans_made"],
    }
    db.execute(
        "INSERT INTO season_close (season_id, closed_at, money_on, record, snapshot) "
        "VALUES (?, ?, ?, ?, ?)",
        (sid, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
         1 if money_on() else 0, json.dumps(record),
         os.path.basename(snap) if snap else None))
    db.commit()
    flash("Season %d is finished. If that was a mistake, Manage season can "
          "re-open it and put back what this changed." % season["season_number"], "ok")
    return redirect(url_for("season_detail", sid=sid))


@app.route("/seasons/<int:sid>/reopen", methods=["POST"])
@app.route("/race-control/seasons/<int:sid>/reopen", methods=["POST"])
def reopen_season(sid):
    """Undo the ending of a season: put back what it changed, clear the
    mark, rebuild the totals.

    A season the import marked complete was never ended here, so there is
    nothing to put back and only the mark is cleared.
    """
    db = get_flask_db()
    season = db.execute("SELECT * FROM season WHERE id = ?", (sid,)).fetchone()
    if season is None:
        abort(404)
    if not season["is_completed"]:
        flash("That season is still running. Nothing was changed.", "warn")
        return redirect(url_for("season_manage", sid=sid))
    close = db.execute(
        "SELECT * FROM season_close WHERE season_id = ? AND reopened_at IS NULL "
        "ORDER BY id DESC LIMIT 1", (sid,)).fetchone()
    record = json.loads(close["record"]) if close else {}
    # A loan the ending made cannot be unmade once it has been repaid:
    # the money went somewhere after that.
    for lid in record.get("loans_made", []):
        row = db.execute("SELECT is_paid FROM loan WHERE id = ?", (lid,)).fetchone()
        if row is not None and row["is_paid"]:
            flash("Not re-opened: the emergency loan this season's ending made "
                  "(#%d) has since been repaid, so its money cannot be put back. "
                  "Nothing was changed." % lid, "warn")
            return redirect(url_for("season_manage", sid=sid))

    slug, n = season_address(sid)
    snapshot_database(label="before-reopening-%s-season-%s" % (slug, n))
    for te_id, was in record.get("budgets", {}).items():
        db.execute("UPDATE team_entry SET current_budget = ? WHERE id = ?", (was, int(te_id)))
    for did, was in record.get("values", {}).items():
        db.execute("UPDATE driver SET base_value = ? WHERE id = ?", (was, int(did)))
    for lid in record.get("loans_repaid", []):
        db.execute("UPDATE loan SET is_paid = 0 WHERE id = ?", (lid,))
    for lid in record.get("loans_made", []):
        db.execute("DELETE FROM loan WHERE id = ?", (lid,))
    if close:
        db.execute("UPDATE season_close SET reopened_at = ? WHERE id = ?",
                   (datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), close["id"]))
    db.execute("UPDATE season SET is_completed = 0 WHERE id = ?", (sid,))
    invalidate_standings()
    # It has no champions any more: the title counts and the licence
    # bonus that came with finishing go with the mark.
    recompute_constructor_stats(
        [r["franchise_id"] for r in db.execute(
            "SELECT DISTINCT franchise_id FROM team_entry WHERE season_id = ?", (sid,))],
        [r["manufacturer_id"] for r in db.execute(
            "SELECT DISTINCT manufacturer_id FROM team_entry WHERE season_id = ?", (sid,))])
    recompute_slp()
    db.commit()
    flash("Season %d is running again.%s" % (
        season["season_number"],
        " What its ending changed has been put back." if close else
        " It was marked finished by the import, so there was nothing else to undo."), "ok")
    return redirect(url_for("season_manage", sid=sid))


def _season_blockers(db, sid):
    """What a season still holds, in words - which is what stands in the
    way of deleting it. Empty when nothing does."""
    def count(sql):
        return db.execute(sql, (sid,)).fetchone()[0]
    found = [
        (count("SELECT COUNT(*) FROM race WHERE season_id = ?"), "round", "rounds"),
        (count("SELECT COUNT(*) FROM race_result WHERE race_id IN "
               "(SELECT id FROM race WHERE season_id = ?)"), "result", "results"),
        (count("SELECT COUNT(*) FROM team_entry WHERE season_id = ?"),
         "season entry", "season entries"),
        (count("SELECT COUNT(*) FROM news_log WHERE season_id = ?"), "story", "stories"),
        (count("SELECT COUNT(*) FROM gallery_image WHERE season_id = ?"),
         "picture", "pictures"),
    ]
    return ["%d %s" % (n, one if n == 1 else many) for n, one, many in found if n]


@app.route("/<champ>/season<int:n>/manage")
@app.route("/race-control/seasons/<champ>/<int:n>")
def season_manage(champ, n):
    """The tools that change a season, on one page: its calendar, ending
    it or re-opening it, deleting it. The season's own page is for
    reading (the user's decision, 2026-11-16)."""
    sid = season_by_address(champ, n)
    if sid is None:
        abort(404)
    db = get_flask_db()
    season = _season_brief(db, sid)
    rounds = db.execute("""
        SELECT race.id, race.round_number AS n, race.is_cancelled, race.circuit_id,
               circuit.name AS circuit,
               (SELECT COUNT(*) FROM race_result rr WHERE rr.race_id = race.id) AS results
        FROM race JOIN circuit ON circuit.id = race.circuit_id
        WHERE race.season_id = ? ORDER BY race.round_number""", (sid,)).fetchall()
    by_n = {r["n"]: r for r in rounds}
    highest = max(by_n) if by_n else 0
    # One row per round, up to the number asked for. A running season
    # opens with room for six more; a finished one with what it has.
    asked = request.args.get("rounds", type=int)
    span = max(highest, min(asked, 99)) if asked else (
        highest + (0 if season["is_completed"] else 6))
    close = db.execute(
        "SELECT * FROM season_close WHERE season_id = ? AND reopened_at IS NULL "
        "ORDER BY id DESC LIMIT 1", (sid,)).fetchone()
    undo = json.loads(close["record"]) if close else None
    live = [r for r in rounds if not r["is_cancelled"]]
    # The grid of the season before can be carried in until a result is in.
    carry_left, prev = 0, None
    if not season_has_raced(sid):
        prev, _next = season_neighbours(sid, season["champ_id"])
        if prev is not None:
            carry_left = db.execute(
                "SELECT COUNT(*) FROM team_entry WHERE season_id = ? AND franchise_id NOT IN "
                "(SELECT franchise_id FROM team_entry WHERE season_id = ?)",
                (prev["id"], sid)).fetchone()[0]
    # The staff check ends an open post at the end of this season.
    srow = db.execute("SELECT year_id, end_year_id, end_quarter FROM season WHERE id = ?",
                      (sid,)).fetchone()
    end_year = srow["end_year_id"] or srow["year_id"]
    end_at = {"year_id": end_year, "quarter": srow["end_quarter"] or 4,
              "name": db.execute("SELECT name FROM year WHERE id = ?", (end_year,)).fetchone()["name"]}
    return render_template(
        "fw_ws_desk.html", carry_left=carry_left, prev=prev,
        staff=fw_data.staff_check(sid), end_at=end_at,
        season=season, rounds=rounds, by_n=by_n, span=span,
        highest=highest, close=close, undo=undo,
        raced=sum(1 for r in live if r["results"]), live=len(live),
        entries=db.execute("SELECT COUNT(*) FROM team_entry WHERE season_id = ?",
                           (sid,)).fetchone()[0],
        missing=[] if season["is_completed"] else season_end_missing(db, sid),
        blockers=_season_blockers(db, sid), money=money_on(),
        circuits=db.execute("SELECT id, name FROM circuit ORDER BY name").fetchall())


@app.route("/<champ>/season<int:n>/end")
@app.route("/race-control/seasons/<champ>/<int:n>/end")
def season_end_page(champ, n):
    """Before a season is ended: what it still lacks, and every stored
    value the ending will change. The button is at the bottom of this."""
    sid = season_by_address(champ, n)
    if sid is None:
        abort(404)
    db = get_flask_db()
    season = _season_brief(db, sid)
    if season["is_completed"]:
        return redirect(url_for("season_manage", sid=sid))
    missing = season_end_missing(db, sid)
    return render_template(
        "fw_ws_season_end.html", season=season, missing=missing,
        stop=any(m["level"] == "stop" for m in missing),
        plan=season_end_preview(sid), money=money_on())


@app.route("/seasons/<int:sid>/calendar/save", methods=["POST"])
@app.route("/race-control/seasons/<int:sid>/calendar/save", methods=["POST"])
def save_season_calendar(sid):
    """The whole calendar from one form: one row per round.

    A row with a circuit and no round yet makes the round. A round whose
    circuit was changed is moved. A round whose box was emptied is
    removed - unless it has results, which are a record and stay. The
    cancelled mark is for a round that was scheduled and never run.
    Rows nobody touched change nothing.
    """
    db = get_flask_db()
    if db.execute("SELECT 1 FROM season WHERE id = ?", (sid,)).fetchone() is None:
        abort(404)
    known = {r["id"] for r in db.execute("SELECT id FROM circuit")}
    have = {r["round_number"]: r for r in db.execute(
        "SELECT race.*, (SELECT COUNT(*) FROM race_result rr WHERE rr.race_id = race.id) "
        "AS results FROM race WHERE season_id = ?", (sid,))}
    span = min(request.form.get("span", 0, type=int) or 0, 99)
    made = moved = removed = marked = 0
    kept = []
    for n in range(1, span + 1):
        if "circuit_%d" % n not in request.form:
            continue
        circuit = request.form.get("circuit_%d" % n, type=int)
        circuit = circuit if circuit in known else None
        cancelled = 1 if request.form.get("cancel_%d" % n) else 0
        row = have.get(n)
        if row is None:
            if circuit:
                db.execute("INSERT INTO race (season_id, circuit_id, round_number, "
                           "is_cancelled) VALUES (?, ?, ?, ?)", (sid, circuit, n, cancelled))
                made += 1
            continue
        if not circuit:
            if row["results"]:
                kept.append(n)
            else:
                db.execute("DELETE FROM race WHERE id = ?", (row["id"],))
                removed += 1
            continue
        if circuit != row["circuit_id"]:
            db.execute("UPDATE race SET circuit_id = ? WHERE id = ?", (circuit, row["id"]))
            moved += 1
        if cancelled != row["is_cancelled"]:
            if cancelled and row["results"]:
                kept.append(n)
            else:
                db.execute("UPDATE race SET is_cancelled = ? WHERE id = ?",
                           (cancelled, row["id"]))
                marked += 1
    db.commit()
    invalidate_standings()
    bits = [text % n for n, text in ((made, "%d added"), (moved, "%d moved to another circuit"),
                                      (removed, "%d removed"),
                                      (marked, "%d marked or unmarked as cancelled")) if n]
    if kept:
        flash("Round%s %s left as %s: a round with results is a record. Clear its "
              "results first if it really was not run." % (
                  "" if len(kept) == 1 else "s", ", ".join(str(k) for k in sorted(set(kept))),
                  "it was" if len(kept) == 1 else "they were"), "warn")
    flash("Calendar saved - %s." % ", ".join(bits) if bits
          else "Nothing changed - the calendar is as it was.", "ok" if bits else "info")
    return redirect(url_for("season_manage", sid=sid) + "#calendar")


# ===========================================================================
#  CIRCUITS
# ===========================================================================

@app.route("/circuits")
@app.route("/race-control/circuits")
def list_circuits():
    db = get_flask_db()
    rows = db.execute("""
        SELECT circuit.*, driver.full_name AS record_holder,
               year.name AS record_year_name,
               (SELECT COUNT(*) FROM race WHERE race.circuit_id = circuit.id) AS races
        FROM circuit
        LEFT JOIN driver ON circuit.lap_record_driver_id = driver.id
        LEFT JOIN year ON circuit.lap_record_year_id = year.id
        ORDER BY circuit.name
    """).fetchall()
    drivers = db.execute("SELECT id, full_name FROM driver ORDER BY full_name").fetchall()
    q = request.args.get("q", "").strip()
    rows = search_rows(rows, q, "name", "circuit_type", "pitlane_type")
    return render_template(
        "fw_ws_circuits.html", circuits=rows, drivers=drivers, q=q,
        years=db.execute("SELECT * FROM year ORDER BY year_number").fetchall())


@app.route("/circuits/add", methods=["POST"])
@app.route("/race-control/circuits/add", methods=["POST"])
def add_circuit():
    name = request.form.get("name", "").strip()
    gp_tag = request.form.get("gp_tag", "").strip()
    if not name:
        flash("Circuit name is required.", "warn")
        return redirect(url_for("list_circuits"))
    if not gp_tag:
        # A results table has one column per round; without the short
        # name that column has nothing readable to put in its head.
        flash("A GP tag is required - the short name results tables use.", "warn")
        return redirect(url_for("list_circuits"))
    db = get_flask_db()
    layout = save_upload(request.files.get("layout_image"), "circuit")
    db.execute(
        "INSERT INTO circuit (name, gp_tag, length_km, circuit_type, pitlane_type, "
        "complexity_score, difficulty_score, lap_record_time, lap_record_driver_id, "
        "rating, layout_image, lap_record_year_id, lap_record_quarter) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            name, gp_tag,
            request.form.get("length_km", type=float),
            request.form.get("circuit_type", "").strip() or None,
            request.form.get("pitlane_type", "").strip() or None,
            request.form.get("complexity_score", type=int),
            request.form.get("difficulty_score", type=int),
            request.form.get("lap_record_time", "").strip() or None,
            request.form.get("lap_record_driver_id", type=int) or None,
            request.form.get("rating", type=float),
            layout,
            request.form.get("lap_record_year_id", type=int) or None,
            request.form.get("lap_record_quarter", type=int) or None,
        ),
    )
    db.commit()
    flash(f"Circuit '{name}' created.", "ok")
    return redirect(url_for("list_circuits"))


@app.route("/circuits/<int:cid>/edit", methods=["GET", "POST"])
@app.route("/race-control/circuits/<int:cid>/edit", methods=["GET", "POST"])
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
            "UPDATE circuit SET name=?, gp_tag=?, length_km=?, circuit_type=?, pitlane_type=?, "
            "complexity_score=?, difficulty_score=?, lap_record_time=?, "
            "lap_record_driver_id=?, rating=?, layout_image=?, "
            "lap_record_year_id=?, lap_record_quarter=? WHERE id=?",
            (
                request.form.get("name", "").strip(),
                request.form.get("gp_tag", "").strip() or None,
                request.form.get("length_km", type=float),
                request.form.get("circuit_type", "").strip() or None,
                request.form.get("pitlane_type", "").strip() or None,
                request.form.get("complexity_score", type=int),
                request.form.get("difficulty_score", type=int),
                request.form.get("lap_record_time", "").strip() or None,
                request.form.get("lap_record_driver_id", type=int) or None,
                request.form.get("rating", type=float),
                layout,
                request.form.get("lap_record_year_id", type=int) or None,
                request.form.get("lap_record_quarter", type=int) or None,
                cid,
            ),
        )
        db.commit()
        flash("Circuit updated.", "ok")
        return redirect(url_for("list_circuits"))
    row = db.execute("SELECT * FROM circuit WHERE id = ?", (cid,)).fetchone()
    if row is None:
        flash("Circuit not found.", "alert")
        return redirect(url_for("list_circuits"))
    drivers = db.execute("SELECT id, full_name FROM driver ORDER BY full_name").fetchall()
    return render_template(
        "fw_ws_circuit.html", circuit=row, drivers=drivers,
        years=db.execute("SELECT * FROM year ORDER BY year_number").fetchall())


@app.route("/circuits/<int:cid>/delete", methods=["POST"])
@app.route("/race-control/circuits/<int:cid>/delete", methods=["POST"])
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
        SELECT c.driver_id, te.season_id, c.first_round, c.last_round,
               COALESCE(c.race_number, d.preferred_number) AS num
        FROM contract c
        JOIN team_entry te ON c.team_entry_id = te.id
        JOIN driver d ON c.driver_id = d.id
    """).fetchall()
    by_slot = {}
    for r in rows:
        if r["num"] is None:
            continue
        by_slot.setdefault((r["season_id"], r["num"]), []).append(r)
    conflicts = {}
    # Two drivers on one number clash only where their rounds meet: a
    # driver who takes over a seat from round 7 may carry the number of
    # the one who left after round 6 (3.0 stage 7).
    for (season_id, num), held in by_slot.items():
        for i, a in enumerate(held):
            for b in held[i + 1:]:
                if a["driver_id"] != b["driver_id"] and rounds_overlap(
                        a["first_round"], a["last_round"], b["first_round"], b["last_round"]):
                    conflicts.setdefault(a["driver_id"], set()).add(num)
                    conflicts.setdefault(b["driver_id"], set()).add(num)
    return conflicts


def local_path(value):
    """`value` if it is a path on this app, otherwise None.

    A return address travels through a query string and a hidden form
    field before anything redirects to it, so it is checked on the way
    back in: it must be a path, not a URL, and not a scheme-relative
    //host, which a browser would follow off the app.
    """
    if (not value or not value.startswith("/") or value.startswith("//")
            or "\\" in value):
        return None
    return value


def with_query(path, **params):
    """`path` with these query parameters set, replacing any already there.
    A parameter given as None is removed."""
    parts = urlsplit(path)
    kept = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
            if k not in params]
    kept += [(k, str(v)) for k, v in params.items() if v is not None]
    return urlunsplit(("", "", parts.path, urlencode(kept), parts.fragment))


def country_filter(rows, column, endpoint, **keep):
    """Count the countries in a list, then narrow it to the one chosen.

    Every list that carries a country filters the same way - drivers and
    staff by nationality, constructors and manufacturers by country - and
    this is the whole of it, so the lists cannot drift apart.

    The counts are taken from the rows BEFORE narrowing, so every country
    stays on offer while one is picked; otherwise choosing a country would
    leave it the only one left to choose. `keep` is the rest of the list's
    state - its sort, its search, its other filters - which every country
    link carries, so picking a country does not throw the rest away. The
    choice arrives as ?nat=<code> on every list.

    Returns (rows, cf), where cf has:
      chosen   the chosen code, or None
      counts   {code: rows with that country}
      unset    rows with no country
      href()   this list's address with a country chosen, or with none
               when given None
    """
    counts, unset = {}, 0
    for r in rows:
        code = r[column]
        if code:
            counts[code] = counts.get(code, 0) + 1
        else:
            unset += 1
    chosen = request.args.get("nat", "").strip() or None
    if chosen:
        rows = [r for r in rows if r[column] == chosen]
    kept = {k: v for k, v in keep.items() if v}

    def href(code):
        return url_for(endpoint, **kept, nat=code)

    return rows, SimpleNamespace(chosen=chosen, counts=counts, unset=unset,
                                 href=href)


DRIVER_SORTS = ("custom", "number", "nat", "name", "champs")


@app.route("/drivers")
@app.route("/race-control/drivers")
def list_drivers():
    db = get_flask_db()
    # The sort is remembered. Choosing one stores it; arriving without one
    # - from the navigation, or back from saving a driver - uses the last
    # choice, so the list is the way it was left. A nationality filter or
    # a search is deliberately NOT remembered: a list that quietly hides
    # most of the grid the next time it is opened reads as drivers having
    # gone missing. Those two survive a trip to edit a driver instead,
    # through the return address the row's links carry.
    sort = request.args.get("sort")
    if sort in DRIVER_SORTS:
        session["drivers_sort"] = sort
    else:
        sort = session.get("drivers_sort")
        if sort not in DRIVER_SORTS:
            sort = "custom"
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

    q = request.args.get("q", "").strip()
    rows = search_rows(rows, q, "full_name", "nationality", "status")

    rows, countries = country_filter(rows, "nationality", "list_drivers",
                                     sort=sort, q=q)
    nat = countries.chosen
    if groups is not None:
        # The championship grouping is its own query, so it has to be cut
        # down to what the search and the filter left - before this it
        # ignored the search box entirely.
        shown = {r["id"] for r in rows}
        groups = {name: [d for d in ds if d["id"] in shown]
                  for name, ds in groups.items()}
        groups = {name: ds for name, ds in groups.items() if ds}

    # Where this list is, exactly, for a row's links to come back to.
    here = url_for("list_drivers", sort=sort, nat=nat, q=q or None)
    return render_template("fw_ws_drivers.html", drivers=rows, sort=sort,
                           groups=groups, conflicts=_number_conflicts(), q=q,
                           nat=nat, countries=countries, here=here)


@app.route("/drivers/add", methods=["POST"])
@app.route("/race-control/drivers/add", methods=["POST"])
def add_driver():
    name = request.form.get("full_name", "").strip()
    if not name:
        flash("Driver name is required.", "warn")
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
    flash(f"Driver '{name}' added.", "ok")
    return redirect(url_for("list_drivers"))


@app.route("/drivers/<int:did>")
def driver_profile(did):
    """The 1.6 address of a driver, forwarded to the new front."""
    return redirect(fw_views.address_of("driver", did))


@app.route("/drivers/<int:did>/edit", methods=["GET", "POST"])
@app.route("/race-control/drivers/<int:did>/edit", methods=["GET", "POST"])
def edit_driver(did):
    db = get_flask_db()
    if request.method == "POST":
        db.execute(
            "UPDATE driver SET full_name=?, nationality=?, base_value=?, slp_tier=?, "
            "preferred_number=?, status=?, fallback_number=? WHERE id=?",
            (
                request.form.get("full_name", "").strip(),
                request.form.get("nationality", "").strip() or None,
                request.form.get("base_value", DRIVER_MIN_VALUE, type=float),
                request.form.get("slp_tier", "").strip() or None,
                request.form.get("preferred_number", type=int),
                request.form.get("status", "active"),
                # A form without the field leaves it as stored.
                request.form.get("fallback_number", type=int) if "fallback_number" in request.form
                else db.execute("SELECT fallback_number FROM driver WHERE id = ?", (did,)).fetchone()[0],
                did,
            ),
        )
        db.commit()
        flash("Driver updated.", "ok")
        # Back to the list exactly as it was left - sort, filter, search -
        # with the saved row put back where it was on screen and lit for
        # a moment. With no return address, the list still opens on its
        # remembered sort and finds the row.
        back = local_path(request.form.get("back")) or url_for("list_drivers")
        return redirect(with_query(back, row=did, shine=1))
    row = db.execute("SELECT * FROM driver WHERE id = ?", (did,)).fetchone()
    if row is None:
        flash("Driver not found.", "alert")
        return redirect(url_for("list_drivers"))
    return render_template("fw_ws_driver.html", driver=row,
                           back=local_path(request.args.get("back")))


@app.route("/drivers/<int:did>/delete", methods=["POST"])
@app.route("/race-control/drivers/<int:did>/delete", methods=["POST"])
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
    end_year = form.get("end_year_id", type=int) or None
    return {
        "franchise_id":   form.get("franchise_id", type=int),
        "role_select":    (form.get("role_select") or "").strip(),
        "role_custom":    (form.get("role_custom") or "").strip(),
        "start_year_id": form.get("start_year_id", type=int) or None,
        "start_quarter":  form.get("start_quarter", type=int),
        "end_year_id":   end_year,
        # A quarter with no end year would be a dangling half-date.
        "end_quarter":    form.get("end_quarter", type=int) if end_year else None,
    }


def _validate_appointment(v):
    """Return a message naming the bad field, or None when the dates hold.

    A missing END stays legal: an open appointment is what carries staff
    into every future season with nothing to re-enter. Only a missing
    START is rejected. Positions compare as (year number, quarter), the
    same pairing ranges_overlap uses."""
    if not v["franchise_id"]:
        return "Pick a constructor for the appointment."
    if not v["start_year_id"]:
        return "Start year is required."
    if v["start_quarter"] not in QUARTERS:
        return "Start quarter must be Q1-Q4."
    if v["end_year_id"]:
        if v["end_quarter"] not in QUARTERS:
            return "End quarter must be Q1-Q4."
        if ((year_order(v["end_year_id"]), v["end_quarter"])
                < (year_order(v["start_year_id"]), v["start_quarter"])):
            return "The appointment cannot end before it starts."
    return None


def _appointment_rows(staff_id):
    """A staff member's posts, oldest first, with year names resolved."""
    db = get_flask_db()
    return db.execute("""
        SELECT a.*, f.original_name AS franchise_name,
               sc.name AS start_year_name, ec.name AS end_year_name
        FROM appointment a
        JOIN franchise f ON a.franchise_id = f.id
        LEFT JOIN year sc ON a.start_year_id = sc.id
        LEFT JOIN year ec ON a.end_year_id = ec.id
        WHERE a.staff_id = ?
        ORDER BY sc.year_number, a.start_quarter
    """, (staff_id,)).fetchall()


def franchise_chain(fid):
    """The single succession path through fid, oldest ancestor first.

    franchise_lineage_ids returns an unordered set because a franchise can
    have several successors; this walks one line so the profile can print it
    as "Velocity Racing -> Vanwall Racing".  Where a franchise has more than
    one child the first by name is followed, which is enough for a headline.
    """
    db = get_flask_db()

    def row(i):
        return db.execute(
            "SELECT id, original_name, parent_franchise_id FROM franchise WHERE id = ?",
            (i,)).fetchone()

    here = row(fid)
    if here is None:
        return []

    back, node, guard = [], here["parent_franchise_id"], set()
    while node is not None and node not in guard:
        guard.add(node)
        r = row(node)
        if r is None:
            break
        back.append(r)
        node = r["parent_franchise_id"]
    back.reverse()

    forward, node, guard = [], fid, {fid}
    while True:
        kid = db.execute(
            "SELECT id, original_name, parent_franchise_id FROM franchise "
            "WHERE parent_franchise_id = ? ORDER BY original_name LIMIT 1",
            (node,)).fetchone()
        if kid is None or kid["id"] in guard:
            break
        guard.add(kid["id"])
        forward.append(kid)
        node = kid["id"]

    return back + [here] + forward


def timeline_lanes(rows, keyfn):
    """Group a season-by-season timeline into ranges, and into one lane
    per championship.

    A flat list of seasons gets two things wrong. It repeats — a driver
    who spent six seasons at one team is one stint, not six entries with
    the same name. And it interleaves — a career split across two
    championships reads as a single column that keeps switching series.
    So consecutive rows collapse while `keyfn` holds, and each
    championship gets its own line to run down.

    Each item carries `first`/`last` season numbers, the first `row` for
    display, and every `rows` in the span for totalling.
    """
    lanes, order = {}, []
    for r in rows:
        cols = r.keys()
        cid = r["champ_id"] if "champ_id" in cols else r["champ_name"]
        lane = lanes.get(cid)
        if lane is None:
            lane = lanes[cid] = {
                "id": cid, "champ": r["champ_name"],
                "tier": r["champ_tier"] if "champ_tier" in cols else 3,
                # Not "items": Jinja resolves attributes before keys, so a
                # dict key named `items` comes back as dict.items, the
                # method, and every `| length` on it fails.
                "stints": [],
            }
            order.append(cid)
        key, sn = keyfn(r), r["season_number"]
        last = lane["stints"][-1] if lane["stints"] else None
        # Only a run of consecutive seasons collapses: a team a driver
        # left and came back to is two stints, and should read as two.
        if last and last["key"] == key and sn <= last["last"] + 1:
            last["last"] = max(last["last"], sn)
            last["rows"].append(r)
        else:
            lane["stints"].append({"key": key, "first": sn, "last": sn,
                                   "row": r, "rows": [r]})
    return [lanes[c] for c in
            sorted(order, key=lambda c: (lanes[c]["tier"], lanes[c]["champ"]))]


def entry_key(r):
    """A team's identity across seasons: its entry name where one is set,
    otherwise the season's team name."""
    cols = r.keys()
    return ((r["entry_name"] if "entry_name" in cols else None)
            or r["team_name"])


def franchise_entries(fid):
    """A lineage's team entries, and its totals per championship.

    A constructor is not renamed season by season. It races under a name
    for a run of seasons, and that run is one *team entry* — the level
    the user thinks in. The per-season rows underneath are unchanged and
    still carry that season's budget, livery, manufacturer and line-up;
    this only groups them.

    The grouping key is `entry_name` where one is set, otherwise
    `team_name`. That default is right for an ordinary rename, which
    starts a new entry; the override exists for a name that changes
    without the entry changing, such as a title sponsor joining it
    (NEOM CycloneFox Motorsport, NEOM Audi Sport).

    Each entry carries its own colours and its own share of the stats.
    The constructor carries the totals, kept per championship because a
    lineage's record in one series says nothing about its record in
    another. Returns (entries, per-championship totals).
    """
    db = get_flask_db()
    rows = db.execute("""
        SELECT te.id, te.team_name, te.entry_name, te.color_primary,
               te.color_secondary, te.color_accent, te.logo_image,
               te.season_id, season.season_number, championship.id AS champ_id,
               championship.name AS champ_name, championship.tier AS champ_tier
        FROM team_entry te
        JOIN season ON season.id = te.season_id
        JOIN era ON era.id = season.era_id
        JOIN championship ON championship.id = era.championship_id
        WHERE te.franchise_id = ?
        ORDER BY championship.tier, championship.id, season.season_number
    """, (fid,)).fetchall()
    if not rows:
        return [], []

    ids = [r["id"] for r in rows]
    marks = ",".join("?" * len(ids))
    tally = {r["te"]: dict(r, supers=0) for r in db.execute(f"""
        SELECT rr.team_entry_id AS te, COUNT(*) races,
               SUM(CASE WHEN rr.finish_position = 1 AND rr.status = 'classified'
                        THEN 1 ELSE 0 END) wins,
               SUM(CASE WHEN rr.finish_position <= 3 AND rr.status = 'classified'
                        THEN 1 ELSE 0 END) podiums,
               SUM(CASE WHEN rr.status = 'DNF' THEN 1 ELSE 0 END) dnf
        FROM race_result rr WHERE rr.team_entry_id IN ({marks})
        GROUP BY rr.team_entry_id""", ids)}
    # Super wins by each season's own rule, which SQL cannot read.
    for w in db.execute(f"""
            SELECT rr.team_entry_id AS te, te.season_id, rr.finish_position,
                   rr.status, rr.fastest_lap, rr.start_position
            FROM race_result rr JOIN team_entry te ON te.id = rr.team_entry_id
            WHERE rr.team_entry_id IN ({marks}) AND rr.finish_position = 1
              AND rr.status = 'classified'""", ids):
        if w["te"] in tally and is_super_win(
                super_win_rule(w["season_id"]), w["finish_position"], w["status"],
                w["fastest_lap"], w["start_position"]):
            tally[w["te"]]["supers"] += 1

    entries, order, champs = {}, [], {}
    for r in rows:
        key = (r["entry_name"] or r["team_name"] or "").strip() or "Unnamed"
        e = entries.get(key)
        if e is None:
            e = entries[key] = {
                "name": key, "cp": None, "cs": None, "ca": None, "logo": None,
                "spans": [], "seasons": 0, "races": 0, "wins": 0, "podiums": 0,
                "supers": 0, "supers_unknown": 0, "dnf": 0, "names": [],
            }
            order.append(key)
        # The entry's colours are its most recent season's.
        e["cp"] = r["color_primary"] or e["cp"]
        e["cs"] = r["color_secondary"] or e["cs"]
        e["ca"] = r["color_accent"] or e["ca"]
        e["logo"] = r["logo_image"] or e["logo"]
        e["seasons"] += 1
        if r["team_name"] and r["team_name"] != key and r["team_name"] not in e["names"]:
            e["names"].append(r["team_name"])

        # Consecutive seasons in one championship read as a single span.
        sp = e["spans"][-1] if e["spans"] else None
        if sp and sp["champ_id"] == r["champ_id"] and r["season_number"] <= sp["last"] + 1:
            sp["last"] = max(sp["last"], r["season_number"])
        else:
            e["spans"].append({"champ_id": r["champ_id"], "champ": r["champ_name"],
                               "tier": r["champ_tier"], "first": r["season_number"],
                               "last": r["season_number"]})

        t = tally.get(r["id"])
        c = champs.setdefault(r["champ_id"], {
            "champ_id": r["champ_id"], "champ": r["champ_name"],
            "tier": r["champ_tier"], "seasons": 0, "races": 0, "wins": 0,
            "podiums": 0, "supers": 0, "dnf": 0, "entries": 0})
        c["seasons"] += 1
        if t:
            for k in ("races", "wins", "podiums", "supers", "dnf"):
                e[k] += t[k] or 0
                c[k] += t[k] or 0
            if not super_wins_known(r["season_id"]):
                e["supers_unknown"] += 1

    for key in order:
        e = entries[key]
        # What is stored, before anything is drawn in its place. A form
        # must show and post these - the fallbacks below are paint, and a
        # page that put them in its inputs wrote them into the database.
        e["stored"] = {"cp": e["cp"], "cs": e["cs"], "ca": e["ca"]}
        e["cp"] = livery(e["cp"], e["name"])
        e["cs"] = e["cs"] or "#5d6378"
        e["ca"] = e["ca"] or "#00d4ff"
    for c in champs.values():
        c["entries"] = sum(1 for k in order
                           if any(sp["champ_id"] == c["champ_id"]
                                  for sp in entries[k]["spans"]))
    return ([entries[k] for k in order],
            sorted(champs.values(), key=lambda c: (c["tier"], c["champ"])))


def lineage_seasons(fid):
    """Every season entry of one lineage, oldest first, with what each
    season came to.

    A season's team is not a thing of its own: it is one season of a
    constructor lineage. So everything that shows a lineage's seasons -
    the table and the timeline on the lineage page, the walker and the
    chips on a season entry's own page - reads this one row set, and they
    cannot disagree about which seasons there were.

    `pos` is the place in the merged constructor order, constructor_ranks(),
    the one answer to "who finished where": it agrees with the hub and the
    season page, and it exists for Formula S, which records no position
    at all. None means the entry has neither a result nor a recorded
    place. `crown` is both titles, and only once the season has finished -
    a leader is not a champion.
    """
    db = get_flask_db()
    rows = db.execute("""
        SELECT te.*, season.season_number, season.is_completed,
               year.name AS year_name, year.year_number,
               championship.name AS champ_name, championship.id AS champ_id,
               championship.tier AS champ_tier,
               manufacturer.name AS manufacturer_name,
               (SELECT COUNT(*) FROM race_result rr
                WHERE rr.team_entry_id = te.id AND rr.finish_position = 1
                  AND rr.status = 'classified')                       AS wins,
               (SELECT COUNT(*) FROM race_result rr
                WHERE rr.team_entry_id = te.id AND rr.finish_position <= 3
                  AND rr.status = 'classified')                       AS podiums,
               (SELECT GROUP_CONCAT(d.full_name, ', ') FROM contract c
                JOIN driver d ON c.driver_id = d.id
                WHERE c.team_entry_id = te.id)                        AS drivers
        FROM team_entry te
        JOIN season ON te.season_id = season.id
        JOIN year ON season.year_id = year.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        JOIN manufacturer ON te.manufacturer_id = manufacturer.id
        WHERE te.franchise_id = ?
        ORDER BY year.year_number, season.season_number
    """, (fid,)).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        ranks, _order = constructor_ranks(r["season_id"])
        d["pos"] = ranks.get(r["id"])
        d["crown"] = bool(d["pos"] == 1 and r["is_completed"]
                          and all(team_entry_titles(r["id"], r["season_id"])))
        out.append(d)
    return out


def lineage_neighbours(seasons, te_id):
    """(previous, next) season entry of the same lineage in the same
    championship as `te_id`, from lineage_seasons() rows.

    The neighbour that EXISTS, not the next number: a lineage sits seasons
    out, and one in two championships must not walk from one into the
    other."""
    here = next((r for r in seasons if r["id"] == te_id), None)
    if here is None:
        return None, None
    run = sorted((r for r in seasons if r["champ_id"] == here["champ_id"]),
                 key=lambda r: r["season_number"])
    i = run.index(here)
    return (run[i - 1] if i > 0 else None,
            run[i + 1] if i < len(run) - 1 else None)


def franchise_name_history(fid):
    """Every name the franchise has raced under, with the seasons it used it.

    The name history is not stored: team_entry.team_name already carries one
    name per season, so consecutive runs of the same name are the history.
    """
    db = get_flask_db()
    rows = db.execute("""
        SELECT te.team_name, season.season_number, championship.name AS champ_name,
               championship.id AS champ_id, year.year_number AS year_order
        FROM team_entry te
        JOIN season ON te.season_id = season.id
        JOIN year ON season.year_id = year.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        WHERE te.franchise_id = ?
        ORDER BY championship.id, year.year_number, season.season_number
    """, (fid,)).fetchall()

    spans = []
    for r in rows:
        last = spans[-1] if spans else None
        if (last and last["name"] == r["team_name"]
                and last["champ_id"] == r["champ_id"]):
            last["last"] = r["season_number"]
        else:
            spans.append({"name": r["team_name"], "champ": r["champ_name"],
                          "champ_id": r["champ_id"],
                          "first": r["season_number"], "last": r["season_number"]})
    return spans


@app.route("/staff")
@app.route("/race-control/staff")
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
            LEFT JOIN year sc ON a.start_year_id = sc.id
            WHERE a.staff_id = ? AND a.end_year_id IS NULL
            ORDER BY sc.year_number DESC, a.start_quarter DESC
        """, (s["id"],)).fetchone()
        meta[s["id"]] = {
            "tier": label, "color": color, "overridden": overridden,
            "score": staff_prestige(s["id"]), "current": current,
        }

    roles = [r["role"] for r in db.execute(
        "SELECT DISTINCT role FROM staff ORDER BY role COLLATE NOCASE").fetchall()]

    q = request.args.get("q", "").strip()
    rows = search_rows(rows, q, "full_name", "role", "nationality", "status")
    rows, countries = country_filter(rows, "nationality", "list_staff", sort=sort,
                                     role=role_filter, status=status_filter, q=q)
    return render_template("fw_ws_staff.html", staff=rows, meta=meta, sort=sort, q=q,
                           identity_pending=len(identity_pairs(db)[0]),
                           roles=roles, role_filter=role_filter,
                           status_filter=status_filter,
                           countries=countries, nat=countries.chosen,
                           franchises=db.execute(
                               "SELECT * FROM franchise ORDER BY original_name"
                           ).fetchall())


@app.route("/staff/add", methods=["POST"])
@app.route("/race-control/staff/add", methods=["POST"])
def add_staff():
    name = request.form.get("full_name", "").strip()
    if not name:
        flash("Staff name is required.", "warn")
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
    flash(f"Staff member '{name}' added.", "ok")
    return redirect(url_for("list_staff"))


@app.route("/staff/<int:sid>")
def staff_profile(sid):
    """The 1.6 address of a staff member, forwarded to the new front."""
    return redirect(fw_views.address_of("staff", sid))


def _staff_profile_page(sid, appt_form=None, status=200):
    """The Workshop page of one staff member: the person and their posts.
    appt_form carries back a rejected post, so the input is returned
    rather than discarded. (The name is from 1.6, when this was the
    profile; the profile is fw_views.person now.)"""
    db = get_flask_db()
    person = db.execute("SELECT * FROM staff WHERE id = ?", (sid,)).fetchone()
    if person is None:
        flash("Staff member not found.", "alert")
        return redirect(url_for("list_staff"))
    return render_template(
        "fw_ws_person.html", person=person, appointments=_appointment_rows(sid),
        appt_form=appt_form, tiers=list(enumerate(staff_tier_names(), start=1)),
        franchises=db.execute(
            "SELECT * FROM franchise ORDER BY original_name").fetchall(),
        years=db.execute("SELECT * FROM year ORDER BY year_number").fetchall(),
        drivers=db.execute("SELECT id, full_name FROM driver ORDER BY full_name COLLATE NOCASE").fetchall(),
    ), status


@app.route("/staff/<int:sid>/edit", methods=["GET", "POST"])
@app.route("/race-control/staff/<int:sid>/edit", methods=["GET", "POST"])
def edit_staff(sid):
    db = get_flask_db()
    if request.method == "POST":
        override = request.form.get("prestige_override", "").strip()
        # The driver this person is (3.0 stage 7): written only when the
        # form carries the field, so a form without it changes nothing.
        was = db.execute("SELECT driver_id FROM staff WHERE id = ?", (sid,)).fetchone()
        driver_id = was["driver_id"] if was else None
        if "driver_id" in request.form:
            driver_id = request.form.get("driver_id", type=int)
            if driver_id is not None and not db.execute(
                    "SELECT 1 FROM driver WHERE id = ?", (driver_id,)).fetchone():
                driver_id = None
        db.execute(
            "UPDATE staff SET full_name=?, role=?, nationality=?, "
            "experience_rating=?, achievements=?, founded_franchise_id=?, "
            "prestige_override=?, status=?, driver_id=? WHERE id=?",
            (
                request.form.get("full_name", "").strip(),
                _staff_role_from_form() or "engineer",
                request.form.get("nationality", "").strip() or None,
                _clamp_experience(request.form.get("experience_rating", type=int)),
                request.form.get("achievements", "").strip() or None,
                request.form.get("founded_franchise_id", type=int) or None,
                override or None,
                request.form.get("status", "active"),
                driver_id,
                sid,
            ),
        )
        db.commit()
        flash("Staff member updated.", "ok")
        return redirect(url_for("staff_profile", sid=sid))

    row = db.execute("SELECT * FROM staff WHERE id = ?", (sid,)).fetchone()
    if row is None:
        flash("Staff member not found.", "alert")
        return redirect(url_for("list_staff"))
    return _staff_profile_page(sid)


# ---------------------------------------------------------------------------
#  A driver's posts held (3.0 stage 7, PLAN.md 4.13)
# ---------------------------------------------------------------------------
def identity_pairs(db):
    """(to confirm, linked): the CEOs and Technical Directors who share
    their full name with a driver and are not linked to one yet, each with
    that driver; and every person linked to a driver. The app links none on
    its own: each pair is confirmed from this list."""
    def key(name):
        return " ".join((name or "").split()).lower()
    drivers = {}
    for d in db.execute("SELECT id, full_name, status FROM driver"):
        drivers.setdefault(key(d["full_name"]), []).append(d)
    posts = {r[0]: r[1] for r in db.execute("SELECT staff_id, COUNT(*) FROM appointment GROUP BY staff_id")}
    starts = {r[0]: r[1] for r in db.execute("SELECT driver_id, COUNT(*) FROM race_result GROUP BY driver_id")}
    pending, linked = [], []
    for p in db.execute("SELECT * FROM staff ORDER BY full_name COLLATE NOCASE"):
        if p["driver_id"]:
            d = db.execute("SELECT id, full_name FROM driver WHERE id = ?", (p["driver_id"],)).fetchone()
            linked.append({"p": p, "d": d, "posts": posts.get(p["id"], 0),
                           "starts": starts.get(p["driver_id"], 0)})
            continue
        for d in drivers.get(key(p["full_name"]), []):
            pending.append({"p": p, "d": d, "posts": posts.get(p["id"], 0), "starts": starts.get(d["id"], 0)})
    return pending, linked


@app.route("/race-control/identities")
def identities():
    """People who are also drivers (PLAN.md 4.13): each pair a name shares,
    with what the driver's page gains, linked only when confirmed."""
    db = get_flask_db()
    pending, linked = identity_pairs(db)
    for x in pending:
        x["held"] = fw_data._posts().get(x["p"]["id"], [])
    return render_template("fw_ws_identities.html", pending=pending, linked=linked)


@app.route("/race-control/identities/link", methods=["POST"])
def link_identity():
    """Link one CEO or Technical Director to the driver they are, or with
    `unlink`, take the link off. Nothing else is touched."""
    db = get_flask_db()
    sid = request.form.get("staff_id", type=int)
    p = db.execute("SELECT id, full_name, driver_id FROM staff WHERE id = ?", (sid,)).fetchone()
    if p is None:
        flash("That person is no longer in the record.", "alert")
        return redirect(url_for("identities"))
    if request.form.get("unlink"):
        db.execute("UPDATE staff SET driver_id = NULL WHERE id = ?", (sid,))
        db.commit()
        flash("%s is no longer linked to a driver. The driver's page no longer lists the posts." % p["full_name"], "ok")
        return redirect(url_for("identities"))
    did = request.form.get("driver_id", type=int)
    d = db.execute("SELECT id, full_name FROM driver WHERE id = ?", (did,)).fetchone()
    if d is None:
        flash("Choose the driver %s is." % p["full_name"], "warn")
        return redirect(url_for("identities"))
    db.execute("UPDATE staff SET driver_id = ? WHERE id = ?", (did, sid))
    db.commit()
    flash("Linked: %s the person is %s the driver. The driver's page lists the posts held."
          % (p["full_name"], d["full_name"]), "ok")
    return redirect(local_path(request.form.get("back")) or url_for("identities"))


@app.route("/staff/<int:sid>/delete", methods=["POST"])
@app.route("/race-control/staff/<int:sid>/delete", methods=["POST"])
def delete_staff(sid):
    return _safe_delete("staff", "id", sid, "list_staff")


# ---------------------------------------------------------------------------
#  Appointments — a staff member's spell at one franchise
# ---------------------------------------------------------------------------

@app.route("/staff/<int:sid>/appointments/add", methods=["POST"])
@app.route("/race-control/staff/<int:sid>/appointments/add", methods=["POST"])
def add_appointment(sid):
    db = get_flask_db()
    values = _appointment_form_values(request.form)
    error = _validate_appointment(values)
    if error:
        flash(error, "warn")
        # Hand the input back with the panel open, rather than dropping it.
        return _staff_profile_page(sid, appt_form=values, status=400)
    db.execute(
        "INSERT INTO appointment (staff_id, franchise_id, role, start_year_id, "
        "start_quarter, end_year_id, end_quarter) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            sid, values["franchise_id"],
            _staff_role_from_form(),
            values["start_year_id"],
            values["start_quarter"],
            values["end_year_id"],
            values["end_quarter"],
        ),
    )
    db.commit()
    flash("Appointment added.", "ok")
    return redirect(url_for("staff_profile", sid=sid))


@app.route("/appointments/<int:aid>/edit", methods=["GET", "POST"])
@app.route("/race-control/appointments/<int:aid>/edit", methods=["GET", "POST"])
def edit_appointment(aid):
    db = get_flask_db()
    appt = db.execute("SELECT * FROM appointment WHERE id = ?", (aid,)).fetchone()
    if appt is None:
        flash("Appointment not found.", "alert")
        return redirect(url_for("list_staff"))

    if request.method == "POST":
        values = _appointment_form_values(request.form)
        error = _validate_appointment(values)
        if error:
            flash(error, "warn")
            # Re-render with what was typed, not with what is stored.
            kept = dict(appt)
            kept.update({k: values[k] for k in
                         ("franchise_id", "start_year_id", "start_quarter",
                          "end_year_id", "end_quarter")})
            kept["role"] = _staff_role_from_form()
            return render_template(
                "fw_ws_post.html", appt=kept,
                person=db.execute("SELECT * FROM staff WHERE id = ?",
                                  (appt["staff_id"],)).fetchone(),
                franchises=db.execute(
                    "SELECT * FROM franchise ORDER BY original_name").fetchall(),
                years=db.execute("SELECT * FROM year ORDER BY year_number").fetchall(),
            ), 400
        # A post still held has no end quarter to speak of. Thirty posts
        # of the imported record carry one all the same; a save that leaves
        # the post open leaves that as it is rather than wiping it, so the
        # form saved as it opened changes nothing (found on a copy of the
        # real record, 2026-12-01).
        end_quarter = values["end_quarter"]
        if values["end_year_id"] is None and appt["end_year_id"] is None:
            end_quarter = appt["end_quarter"]
        db.execute(
            "UPDATE appointment SET franchise_id=?, role=?, start_year_id=?, "
            "start_quarter=?, end_year_id=?, end_quarter=? WHERE id=?",
            (
                values["franchise_id"],
                _staff_role_from_form(),
                values["start_year_id"],
                values["start_quarter"],
                values["end_year_id"],
                end_quarter,
                aid,
            ),
        )
        db.commit()
        flash("Appointment updated.", "ok")
        return redirect(url_for("staff_profile", sid=appt["staff_id"]))

    return render_template(
        "fw_ws_post.html", appt=appt,
        person=db.execute("SELECT * FROM staff WHERE id = ?",
                          (appt["staff_id"],)).fetchone(),
        franchises=db.execute(
            "SELECT * FROM franchise ORDER BY original_name").fetchall(),
        years=db.execute("SELECT * FROM year ORDER BY year_number").fetchall(),
    )


@app.route("/appointments/<int:aid>/end", methods=["POST"])
@app.route("/race-control/appointments/<int:aid>/end", methods=["POST"])
def end_appointment(aid):
    """Close an open post. Mirrors terminating a sponsorship."""
    db = get_flask_db()
    appt = db.execute("SELECT * FROM appointment WHERE id = ?", (aid,)).fetchone()
    if appt is None:
        flash("Appointment not found.", "alert")
        return redirect(url_for("list_staff"))
    end_year = request.form.get("end_year_id", type=int)
    if not end_year:
        flash("Pick the year the post ended in.", "warn")
        return redirect(url_for("staff_profile", sid=appt["staff_id"]))
    end_quarter = request.form.get("end_quarter", 4, type=int)
    if end_quarter not in QUARTERS:
        flash("End quarter must be Q1-Q4.", "warn")
        return redirect(url_for("staff_profile", sid=appt["staff_id"]))
    if appt["start_year_id"] and ((end_year, end_quarter)
                                   < (appt["start_year_id"],
                                      appt["start_quarter"] or 1)):
        flash("The appointment cannot end before it starts.", "warn")
        return redirect(url_for("staff_profile", sid=appt["staff_id"]))
    db.execute(
        "UPDATE appointment SET end_year_id = ?, end_quarter = ? WHERE id = ?",
        (end_year, end_quarter, aid),
    )
    db.commit()
    flash("Appointment ended.", "ok")
    # The season desk's staff check ends a post in place and stays there.
    return redirect(local_path(request.form.get("back"))
                    or url_for("staff_profile", sid=appt["staff_id"]))


@app.route("/appointments/<int:aid>/delete", methods=["POST"])
@app.route("/race-control/appointments/<int:aid>/delete", methods=["POST"])
def delete_appointment(aid):
    db = get_flask_db()
    appt = db.execute("SELECT staff_id FROM appointment WHERE id = ?", (aid,)).fetchone()
    target = appt["staff_id"] if appt else None
    db.execute("DELETE FROM appointment WHERE id = ?", (aid,))
    db.commit()
    flash("Appointment removed.", "ok")
    if target:
        return redirect(url_for("staff_profile", sid=target))
    return redirect(url_for("list_staff"))


# ===========================================================================
#  FRANCHISES
# ===========================================================================

@app.route("/franchises")
@app.route("/race-control/constructors")
def list_franchises():
    db = get_flask_db()
    # raced_as, entered_as and engines exist to be searched. This is the
    # only list of teams there is, so it has to find a lineage by any name
    # it ever raced under - "Alpine" has to find Renault Sport - and by
    # whose engines it ran, which the old list of season entries did.
    rows = db.execute("""
        SELECT f.*, pf.original_name AS parent_name,
               (SELECT COUNT(*) FROM team_entry WHERE team_entry.franchise_id = f.id) AS entries,
               (SELECT GROUP_CONCAT(DISTINCT te.team_name) FROM team_entry te
                WHERE te.franchise_id = f.id) AS raced_as,
               (SELECT GROUP_CONCAT(DISTINCT te.entry_name) FROM team_entry te
                WHERE te.franchise_id = f.id) AS entered_as,
               (SELECT GROUP_CONCAT(DISTINCT m.name) FROM team_entry te
                JOIN manufacturer m ON m.id = te.manufacturer_id
                WHERE te.franchise_id = f.id) AS engines
        FROM franchise f
        LEFT JOIN franchise pf ON f.parent_franchise_id = pf.id
        ORDER BY f.original_name
    """).fetchall()

    # Where each lineage raced, folded from ONE pass over the season
    # entries rather than a query per lineage: the spans it raced in, the
    # entries it has in a running season, and the names it used.
    raced = {}
    for r in db.execute("""
            SELECT te.franchise_id AS fid, te.id AS te_id, te.team_name,
                   te.entry_name, s.season_number AS n, s.is_completed,
                   c.id AS champ_id, c.name AS champ, c.tier
            FROM team_entry te
            JOIN season s ON s.id = te.season_id
            JOIN era e ON e.id = s.era_id
            JOIN championship c ON c.id = e.championship_id
            ORDER BY te.franchise_id, c.tier, c.name, s.season_number"""):
        e = raced.setdefault(r["fid"], {"spans": [], "running": [], "names": []})
        sp = e["spans"][-1] if e["spans"] else None
        if sp and sp["champ_id"] == r["champ_id"] and r["n"] <= sp["last"] + 1:
            sp["last"] = max(sp["last"], r["n"])
        else:
            sp = {"champ_id": r["champ_id"], "champ": r["champ"], "tier": r["tier"],
                  "first": r["n"], "last": r["n"], "running": None}
            e["spans"].append(sp)
        if not r["is_completed"]:
            # The span that reaches a running season is where the lineage
            # races NOW: it is marked, and opens that season's entry.
            live = {"te_id": r["te_id"], "champ": r["champ"],
                    "n": r["n"], "name": r["team_name"]}
            sp["running"] = live
            e["running"].append(live)
        for nm in (r["team_name"], r["entry_name"]):
            if nm and nm not in e["names"]:
                e["names"].append(nm)

    q = request.args.get("q", "").strip()
    rows = search_rows(rows, q, "original_name", "country", "status",
                       "raced_as", "entered_as", "engines")
    # A lineage found by something other than its own name says what it
    # was found by - a name it no longer carries, or whose engines it ran -
    # or the match looks like a mistake.
    via = {}
    if q:
        needle = q.lower()
        for r in rows:
            if needle in (r["original_name"] or "").lower():
                continue
            hits = [n for n in raced.get(r["id"], {}).get("names", [])
                    if needle in n.lower()]
            if hits:
                via[r["id"]] = "raced as " + ", ".join(hits[:3])
                continue
            makers = [m for m in (r["engines"] or "").split(",")
                      if needle in m.lower()]
            if makers:
                via[r["id"]] = "ran %s engines" % ", ".join(makers[:3])
    grid = request.args.get("grid") == "1"
    if grid:
        rows = [r for r in rows if raced.get(r["id"], {}).get("running")]
    rows, countries = country_filter(rows, "country", "list_franchises", q=q,
                                     grid="1" if grid else None)
    return render_template("fw_ws_constructors.html", franchises=rows, q=q,
                           countries=countries, nat=countries.chosen,
                           raced=raced, via=via, grid=grid)


@app.route("/franchises/add", methods=["POST"])
@app.route("/race-control/constructors/add", methods=["POST"])
def add_franchise():
    name = request.form.get("original_name", "").strip()
    if not name:
        flash("A lineage name is required.", "warn")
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
    flash(f"Constructors lineage '{name}' created.", "ok")
    return redirect(url_for("list_franchises"))


@app.route("/franchises/<int:fid>")
def franchise_profile(fid):
    """The 1.6 address of a constructor, forwarded to the new front."""
    return redirect(fw_views.address_of("constructor", fid))


@app.route("/franchises/<int:fid>/edit", methods=["GET", "POST"])
@app.route("/race-control/constructors/<int:fid>/edit", methods=["GET", "POST"])
def edit_franchise(fid):
    db = get_flask_db()
    if request.method == "POST":
        existing = db.execute(
            "SELECT logo_image FROM franchise WHERE id = ?", (fid,)).fetchone()
        logo = existing["logo_image"] if existing else None
        new_logo = save_upload(request.files.get("logo_image"), "franchise")
        if new_logo:
            delete_upload(logo)
            logo = new_logo
        elif request.form.get("remove_logo"):
            delete_upload(logo)
            logo = None
        db.execute(
            "UPDATE franchise SET original_name=?, parent_franchise_id=?, "
            "status=?, country=?, history=?, logo_image=?, "
            "color_primary=?, color_secondary=?, color_accent=? WHERE id=?",
            (
                request.form.get("original_name", "").strip(),
                request.form.get("parent_franchise_id", type=int) or None,
                request.form.get("status", "active"),
                request.form.get("country", "").strip() or None,
                request.form.get("history", "").strip() or None,
                logo,
                request.form.get("color_primary", "").strip() or None,
                request.form.get("color_secondary", "").strip() or None,
                request.form.get("color_accent", "").strip() or None,
                fid,
            ),
        )
        db.commit()
        flash("Constructors lineage updated.", "ok")
        return redirect(url_for("list_franchises"))
    row = db.execute("SELECT * FROM franchise WHERE id = ?", (fid,)).fetchone()
    if row is None:
        flash("Constructors lineage not found.", "alert")
        return redirect(url_for("list_franchises"))
    all_franchises = db.execute(
        "SELECT id, original_name FROM franchise WHERE id != ? ORDER BY original_name",
        (fid,),
    ).fetchall()
    # The colour combinations its seasons wore, each once, oldest first.
    worn = db.execute("""
        SELECT color_primary, color_secondary, color_accent, MIN(team_name) AS team_name
        FROM team_entry WHERE franchise_id = ? AND COALESCE(color_primary, '') != ''
        GROUP BY color_primary, color_secondary, color_accent ORDER BY MIN(season_id)""",
        (fid,)).fetchall()
    return render_template("fw_ws_constructor.html", franchise=row, franchises=all_franchises,
                           worn=worn)


@app.route("/franchises/<int:fid>/delete", methods=["POST"])
@app.route("/race-control/constructors/<int:fid>/delete", methods=["POST"])
def delete_franchise(fid):
    return _safe_delete("franchise", "id", fid, "list_franchises")


# ===========================================================================
#  MANUFACTURERS
# ===========================================================================

@app.route("/manufacturers")
@app.route("/race-control/manufacturers")
def list_manufacturers():
    db = get_flask_db()
    rows = db.execute("""
        SELECT manufacturer.*,
               (SELECT COUNT(*) FROM team_entry WHERE team_entry.manufacturer_id = manufacturer.id) AS supplied
        FROM manufacturer ORDER BY name
    """).fetchall()
    q = request.args.get("q", "").strip()
    rows = search_rows(rows, q, "name", "country", "status")
    rows, countries = country_filter(rows, "country", "list_manufacturers", q=q)
    return render_template("fw_ws_engines.html", manufacturers=rows, q=q,
                           countries=countries, nat=countries.chosen)


@app.route("/manufacturers/add", methods=["POST"])
@app.route("/race-control/manufacturers/add", methods=["POST"])
def add_manufacturer():
    name = request.form.get("name", "").strip()
    if not name:
        flash("Manufacturer name is required.", "warn")
        return redirect(url_for("list_manufacturers"))
    db = get_flask_db()
    db.execute(
        "INSERT INTO manufacturer (name, base_fee, status, country) "
        "VALUES (?, ?, ?, ?)",
        (
            name,
            request.form.get("base_fee", 0, type=float),
            request.form.get("status", "active"),
            request.form.get("country", "").strip() or None,
        ),
    )
    db.commit()
    flash(f"Manufacturer '{name}' added.", "ok")
    return redirect(url_for("list_manufacturers"))


@app.route("/manufacturers/<int:mid>")
def manufacturer_profile(mid):
    """The 1.6 address of an engine maker, forwarded to the new front."""
    return redirect(fw_views.address_of("engine", mid))


@app.route("/manufacturers/<int:mid>/edit", methods=["GET", "POST"])
@app.route("/race-control/manufacturers/<int:mid>/edit", methods=["GET", "POST"])
def edit_manufacturer(mid):
    db = get_flask_db()
    if request.method == "POST":
        # The badge (3.0): kept unless a new one is sent or it is taken
        # off, exactly as a constructor's is (edit_franchise).
        existing = db.execute(
            "SELECT logo_image FROM manufacturer WHERE id = ?", (mid,)).fetchone()
        logo = existing["logo_image"] if existing else None
        new_logo = save_upload(request.files.get("logo_image"), "maker")
        if new_logo:
            delete_upload(logo)
            logo = new_logo
        elif request.form.get("remove_logo"):
            delete_upload(logo)
            logo = None
        db.execute(
            "UPDATE manufacturer SET name=?, base_fee=?, status=?, country=?, "
            "logo_image=? WHERE id=?",
            (
                request.form.get("name", "").strip(),
                request.form.get("base_fee", 0, type=float),
                request.form.get("status", "active"),
                request.form.get("country", "").strip() or None,
                logo,
                mid,
            ),
        )
        db.commit()
        flash("Manufacturer updated.", "ok")
        return redirect(url_for("list_manufacturers"))
    row = db.execute("SELECT * FROM manufacturer WHERE id = ?", (mid,)).fetchone()
    if row is None:
        flash("Manufacturer not found.", "alert")
        return redirect(url_for("list_manufacturers"))
    return render_template("fw_ws_engine.html", manufacturer=row)


@app.route("/manufacturers/<int:mid>/delete", methods=["POST"])
@app.route("/race-control/manufacturers/<int:mid>/delete", methods=["POST"])
def delete_manufacturer(mid):
    row = get_flask_db().execute(
        "SELECT logo_image FROM manufacturer WHERE id = ?", (mid,)).fetchone()
    resp = _safe_delete("manufacturer", "id", mid, "list_manufacturers")
    # Its badge goes with it, and only if the row really went.
    if row and row["logo_image"] and get_flask_db().execute(
            "SELECT 1 FROM manufacturer WHERE id = ?", (mid,)).fetchone() is None:
        delete_upload(row["logo_image"])
    return resp


# ===========================================================================
#  SEASON ENTRIES
# ===========================================================================
#
# A season's team is one season of a constructor lineage. It has a page of
# its own - the line-up, the results and the money are all per season - but
# it is not a thing in its own right, and there is no list of them. It is
# reached through its lineage (Constructors) or through its season; it is
# created from one of those two; and its page says whose season it is.
#
# The table stays exactly as it was: one team_entry row per lineage per
# season. This is about where a row is found, not how it is stored.

@app.route("/teams")
def list_teams():
    """The flat list of every season's team is gone.

    It drew 321 rows as 321 teams, when they are 42 constructors and the
    seasons each one entered. The Constructors list is the registry. The
    old address forwards there so a bookmark still lands somewhere, and a
    search carries over, because that list finds a lineage by any name it
    raced under.
    """
    return redirect(url_for("list_franchises", q=request.args.get("q") or None))


def _season_brief(db, sid):
    """The few facts that name a season to a person, or None."""
    if not sid:
        return None
    return db.execute("""
        SELECT season.id, season.season_number, season.is_completed,
               year.name AS year_name, championship.id AS champ_id,
               championship.name AS champ_name
        FROM season
        JOIN year ON season.year_id = year.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        WHERE season.id = ?""", (sid,)).fetchone()


def _entry_season_choices(db, fid):
    """[(championship, [seasons])] the lineage can still enter, newest first.

    Every season is on offer, finished ones included: this is a history,
    and an entry missing from a season years ago has to be fillable. The
    seasons the lineage is already in are left out - a lineage enters a
    season once (UNIQUE franchise_id, season_id).
    """
    taken = {r["season_id"] for r in db.execute(
        "SELECT season_id FROM team_entry WHERE franchise_id = ?", (fid,))}
    groups, index = [], {}
    for s in db.execute("""
            SELECT season.id, season.season_number, season.is_completed,
                   year.name AS year_name, championship.name AS champ_name
            FROM season
            JOIN year ON season.year_id = year.id
            JOIN era ON season.era_id = era.id
            JOIN championship ON era.championship_id = championship.id
            ORDER BY championship.tier, championship.name,
                     season.season_number DESC"""):
        if s["id"] in taken:
            continue
        if s["champ_name"] not in index:
            index[s["champ_name"]] = []
            groups.append((s["champ_name"], index[s["champ_name"]]))
        index[s["champ_name"]].append(s)
    return groups


def _entry_to_carry(db, fid, season=None):
    """The season entry a new one for this lineage starts from, or None.

    A constructor does not arrive at a season as a stranger: it raced the
    one before under a name, with somebody's engines, in its colours.
    That is the nearest EARLIER season in the same championship; failing
    that the nearest later one (a gap being filled in), and failing that
    its latest entry anywhere.
    """
    rows = db.execute("""
        SELECT te.*, season.season_number, championship.id AS champ_id,
               championship.name AS champ_name
        FROM team_entry te
        JOIN season ON te.season_id = season.id
        JOIN year ON season.year_id = year.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        WHERE te.franchise_id = ?
        ORDER BY year.year_number DESC, season.season_number DESC""",
        (fid,)).fetchall()
    if not rows:
        return None
    if season is not None:
        same = [r for r in rows if r["champ_id"] == season["champ_id"]]
        earlier = [r for r in same if r["season_number"] < season["season_number"]]
        if earlier:
            return max(earlier, key=lambda r: r["season_number"])
        if same:
            return min(same, key=lambda r: r["season_number"])
    return rows[0]


def _entry_form_values(form):
    """The season-entry fields as posted, typed. A blank is None, so an
    untouched livery stores nothing rather than an empty string."""
    text = lambda k: (form.get(k, "") or "").strip() or None
    return {
        "team_name": (form.get("team_name", "") or "").strip(),
        "entry_name": text("entry_name"),
        "manufacturer_id": form.get("manufacturer_id", type=int),
        "car_model": text("car_model"),
        "engine_model": text("engine_model"),
        "current_budget": form.get("current_budget", type=float) or 0,
        "strikes": form.get("strikes", type=int) or 0,
        "wcc_position": form.get("wcc_position", type=int) or None,
        "color_primary": text("color_primary"),
        "color_secondary": text("color_secondary"),
        "color_accent": text("color_accent"),
        # The first box holding text that is not a colour. The forms
        # refuse on it, with what was typed still in them.
        "bad_colour": next((text(k) for k in ("color_primary", "color_secondary",
                                              "color_accent")
                            if text(k) and not COLOUR.match(text(k))), None),
    }


def _entry_form_page(db, franchise, season, back, values=None):
    """The registration form for one more season of `franchise`.

    With no posted `values` it opens on what the lineage carried into the
    season - its name, its team entry, its engine supplier and any livery
    it actually has. Never a placeholder: a colour nobody chose is left
    unset, and livery() derives one from the name until someone does.
    The car and the engine are named per season, so those start empty.
    """
    carried, continues = None, False
    if values is None:
        carried = _entry_to_carry(db, franchise["id"], season)
        # Budget and strikes run on from one season to the next - but only
        # along one series, and only forwards. An entry carried from
        # another championship, or from a LATER season while a gap is being
        # filled, lends its name and colours, not its money.
        continues = bool(carried and season is not None
                         and carried["champ_id"] == season["champ_id"]
                         and carried["season_number"] < season["season_number"])
        values = {
            "team_name": carried["team_name"] if carried else franchise["original_name"],
            "entry_name": carried["entry_name"] if carried else None,
            "manufacturer_id": carried["manufacturer_id"] if carried else None,
            "car_model": None, "engine_model": None,
            "current_budget": carried["current_budget"] if continues else None,
            "strikes": carried["strikes"] if continues else 0, "wcc_position": None,
            "color_primary": carried["color_primary"] if carried else None,
            "color_secondary": carried["color_secondary"] if carried else None,
            "color_accent": carried["color_accent"] if carried else None,
        }
    values = dict(values, id=None, logo_image=None,
                  franchise_id=franchise["id"],
                  season_id=season["id"] if season else None)
    return render_template(
        "fw_ws_entry_new.html", pick=False, franchise=franchise, season=season,
        team=values, carried=carried, continues=continues, is_new=True, back=back,
        seasons=_entry_season_choices(db, franchise["id"]),
        manufacturers=db.execute("SELECT * FROM manufacturer ORDER BY name").fetchall(),
        sibling_entries=[r["nm"] for r in db.execute(
            "SELECT DISTINCT COALESCE(entry_name, team_name) AS nm FROM team_entry "
            "WHERE franchise_id = ? ORDER BY nm", (franchise["id"],))])


def _entry_lineage_picker(db, season, back):
    """Step one of registering: whose season is it?

    Opened from a season page, the lineages that raced the season before
    come first - building a grid is mostly re-entering the same
    constructors - and the ones already entered are shown as done rather
    than offered again.
    """
    lineages = db.execute(
        "SELECT id, original_name, country, status FROM franchise "
        "ORDER BY original_name COLLATE NOCASE").fetchall()
    entered, last_ids, prev = set(), set(), None
    if season is not None:
        entered = {r["franchise_id"] for r in db.execute(
            "SELECT franchise_id FROM team_entry WHERE season_id = ?", (season["id"],))}
        prev, _next = season_neighbours(season["id"], season["champ_id"])
        if prev is not None:
            last_ids = {r["franchise_id"] for r in db.execute(
                "SELECT franchise_id FROM team_entry WHERE season_id = ?", (prev["id"],))}
    return render_template(
        "fw_ws_entry_new.html", pick=True, season=season, prev=prev, back=back,
        carry_left=(0 if season is not None and season_has_raced(season["id"]) else
                    len([f for f in lineages if f["id"] in last_ids and f["id"] not in entered])),
        returning=[f for f in lineages if f["id"] in last_ids and f["id"] not in entered],
        others=[f for f in lineages if f["id"] not in last_ids and f["id"] not in entered],
        already=[f for f in lineages if f["id"] in entered])


@app.route("/teams/new")
@app.route("/race-control/entries/new")
def new_team():
    """Register a season entry: one more season of a constructor lineage.

    The lineage comes first, because the entry is a season OF it. Opened
    with one (from the lineage's own page) this is the form; opened
    without (from a season page) it asks which lineage, then is the form.
    """
    db = get_flask_db()
    back = local_path(request.args.get("back"))
    season = _season_brief(db, request.args.get("season_id", type=int))
    fid = request.args.get("franchise_id", type=int)
    franchise = db.execute("SELECT * FROM franchise WHERE id = ?", (fid,)).fetchone() if fid else None
    if franchise is None:
        return _entry_lineage_picker(db, season, back)
    if season is not None:
        dup = db.execute(
            "SELECT id FROM team_entry WHERE franchise_id = ? AND season_id = ?",
            (fid, season["id"])).fetchone()
        if dup:
            flash("%s already has an entry in %s season %d." % (
                franchise["original_name"], season["champ_name"], season["season_number"]), "warn")
            return redirect(url_for("team_profile", tid=dup["id"]))
    return _entry_form_page(db, franchise, season, back)


@app.route("/teams/add", methods=["POST"])
@app.route("/race-control/entries/add", methods=["POST"])
def add_team():
    db = get_flask_db()
    back = local_path(request.form.get("back"))
    fid = request.form.get("franchise_id", type=int)
    franchise = db.execute("SELECT * FROM franchise WHERE id = ?", (fid,)).fetchone() if fid else None
    season = _season_brief(db, request.form.get("season_id", type=int))
    if franchise is None:
        flash("Choose the constructor this season belongs to first.", "warn")
        return redirect(url_for("new_team", season_id=season["id"] if season else None,
                                back=back))
    v = _entry_form_values(request.form)

    # Refusals put the form back with what was typed still in it. Sending
    # the user away to a list - which this used to do - loses the form.
    problem = None
    if season is None or not v["team_name"] or not v["manufacturer_id"]:
        problem = "A season entry needs a season, a name and a manufacturer."
    elif db.execute("SELECT 1 FROM team_entry WHERE franchise_id = ? AND season_id = ?",
                    (fid, season["id"])).fetchone():
        problem = ("%s already has an entry in %s season %d. A lineage enters "
                   "a season once." % (franchise["original_name"],
                                       season["champ_name"], season["season_number"]))
        season = None
    elif v["bad_colour"]:
        problem = NOT_A_COLOUR % v["bad_colour"][:40]
    if problem:
        flash(problem, "warn")
        return _entry_form_page(db, franchise, season, back, values=v)

    logo = save_upload(request.files.get("logo_image"), "team")
    try:
        cur = db.execute(
            "INSERT INTO team_entry (franchise_id, season_id, manufacturer_id, team_name, "
            "entry_name, car_model, engine_model, current_budget, strikes, wcc_position, "
            "color_primary, color_secondary, color_accent, logo_image, numbered_seats) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (fid, season["id"], v["manufacturer_id"], v["team_name"], v["entry_name"],
             v["car_model"], v["engine_model"], v["current_budget"], v["strikes"],
             v["wcc_position"], v["color_primary"], v["color_secondary"],
             v["color_accent"], logo, 1 if request.form.get("numbered_seats") else None))
        db.commit()
    except sqlite3.IntegrityError:
        db.rollback()
        delete_upload(logo)
        flash("That season entry could not be registered - check the season "
              "and the manufacturer.", "alert")
        return _entry_form_page(db, franchise, season, back, values=v)
    flash("Season entry '%s' registered for %s season %d." % (
        v["team_name"], season["champ_name"], season["season_number"]), "ok")
    if request.form.get("again"):
        # Building a grid: straight back to "which constructor?" for the
        # same season, with the way home kept.
        return redirect(url_for("new_team", season_id=season["id"], back=back))
    return redirect(back or url_for("team_profile", tid=cur.lastrowid))


@app.route("/teams/<int:tid>")
def team_profile(tid):
    """The 1.6 address of a season entry, forwarded to its constructor."""
    if get_flask_db().execute("SELECT 1 FROM team_entry WHERE id = ?", (tid,)).fetchone() is None:
        flash("Season entry not found.", "alert")
        return redirect(url_for("list_franchises"))
    return redirect(fw_views.address_of("entry", tid))


def _entry_blockers(db, tid):
    """What still hangs off a season entry and so stops it being deleted,
    in words: ['2 contracts', '44 results']. Empty means it can go."""
    out = []
    for table, one, many in (("contract", "contract", "contracts"),
                             ("race_result", "result", "results"),
                             ("loan", "loan", "loans"),
                             ("sponsor", "sponsor", "sponsors")):
        n = db.execute(f"SELECT COUNT(*) FROM {table} WHERE team_entry_id = ?",
                       (tid,)).fetchone()[0]
        if n:
            out.append("%d %s" % (n, one if n == 1 else many))
    return out


@app.route("/teams/<int:tid>/edit", methods=["GET", "POST"])
@app.route("/race-control/entries/<int:tid>/edit", methods=["GET", "POST"])
def edit_team(tid):
    db = get_flask_db()
    if request.method == "POST":
        existing = db.execute(
            "SELECT franchise_id, season_id, manufacturer_id, logo_image "
            "FROM team_entry WHERE id = ?", (tid,)).fetchone()
        if existing is None:
            flash("Season entry not found.", "alert")
            return redirect(url_for("list_franchises"))
        back = local_path(request.form.get("back"))
        v = _entry_form_values(request.form)
        new_fid = request.form.get("franchise_id", type=int) or existing["franchise_id"]
        # How its two seats are named (Sam, on stage 7): written only when
        # the form carries the field.
        numbered = (1 if request.form.get("numbered_seats") else None) if "numbered_seats" in request.form \
            else db.execute("SELECT numbered_seats FROM team_entry WHERE id = ?", (tid,)).fetchone()[0]
        if not v["team_name"] or not v["manufacturer_id"]:
            flash("A season entry needs a name and a manufacturer.", "warn")
            return redirect(url_for("edit_team", tid=tid, back=back))
        if v["bad_colour"]:
            flash(NOT_A_COLOUR % v["bad_colour"][:40], "ok")
            return redirect(url_for("edit_team", tid=tid, back=back))
        old_logo = existing["logo_image"]
        new_logo = save_upload(request.files.get("logo_image"), "team")
        logo = new_logo or (None if request.form.get("remove_logo") else old_logo)
        try:
            db.execute(
                "UPDATE team_entry SET team_name=?, entry_name=?, franchise_id=?, "
                "manufacturer_id=?, current_budget=?, strikes=?, color_primary=?, "
                "color_secondary=?, color_accent=?, logo_image=?, car_model=?, "
                "engine_model=?, wcc_position=?, numbered_seats=? WHERE id=?",
                # A blank team entry means "group me by my name", which is
                # what an ordinary rename wants.
                (v["team_name"], v["entry_name"], new_fid, v["manufacturer_id"],
                 v["current_budget"], v["strikes"], v["color_primary"],
                 v["color_secondary"], v["color_accent"], logo, v["car_model"],
                 v["engine_model"], v["wcc_position"], numbered, tid))
            db.commit()
        except sqlite3.IntegrityError:
            # Almost always: moved to a lineage that already has this
            # season. This used to be a bare error page - reached after the
            # old logo had already been deleted from disk.
            db.rollback()
            delete_upload(new_logo)
            taken = db.execute(
                "SELECT 1 FROM team_entry WHERE franchise_id = ? AND season_id = ? AND id != ?",
                (new_fid, existing["season_id"], tid)).fetchone()
            flash("That lineage already has an entry in this season - a lineage "
                  "enters a season once. Nothing was changed." if taken else
                  "That could not be saved - check the lineage and the "
                  "manufacturer. Nothing was changed.", "warn")
            return redirect(url_for("edit_team", tid=tid, back=back))
        # Only once the row is safely written does the old file go.
        if logo != old_logo:
            delete_upload(old_logo)
        # Its results now count for another lineage, or another engine
        # supplier. Those totals are cached, and a cache that outlives its
        # data is the bug - so both sides of the move are recounted.
        moved = new_fid != existing["franchise_id"]
        reengined = v["manufacturer_id"] != existing["manufacturer_id"]
        if moved or reengined:
            recompute_constructor_stats(
                franchise_ids=(existing["franchise_id"], new_fid) if moved else (),
                manufacturer_ids=(existing["manufacturer_id"], v["manufacturer_id"])
                if reengined else ())
            db.commit()
        flash("Season entry updated.", "ok")
        return redirect(back or url_for("team_profile", tid=tid))

    row = db.execute("""
        SELECT te.*, franchise.original_name AS franchise_name,
               season.season_number, season.is_completed,
               year.name AS year_name, championship.name AS champ_name
        FROM team_entry te
        JOIN franchise ON te.franchise_id = franchise.id
        JOIN season ON te.season_id = season.id
        JOIN year ON season.year_id = year.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        WHERE te.id = ?""", (tid,)).fetchone()
    if row is None:
        flash("Season entry not found.", "alert")
        return redirect(url_for("list_franchises"))
    franchises = db.execute("SELECT * FROM franchise ORDER BY original_name").fetchall()
    manufacturers = db.execute("SELECT * FROM manufacturer ORDER BY name").fetchall()
    # The entries this lineage already has, to pick from rather than retype.
    sibling_entries = [r["nm"] for r in db.execute(
        "SELECT DISTINCT COALESCE(entry_name, team_name) AS nm FROM team_entry "
        "WHERE franchise_id = ? ORDER BY nm", (row["franchise_id"],))]
    return render_template("fw_ws_entry.html", team=row, franchises=franchises,
                           manufacturers=manufacturers, sibling_entries=sibling_entries,
                           is_new=False, blockers=_entry_blockers(db, tid),
                           back=local_path(request.args.get("back")))


@app.route("/teams/<int:tid>/delete", methods=["POST"])
@app.route("/race-control/entries/<int:tid>/delete", methods=["POST"])
def delete_team(tid):
    """Delete a season entry, and land on the lineage it was a season of.

    Written out rather than left to _safe_delete, which has one address
    for success and refusal alike and names the table in its message. A
    refusal here says what is in the way and stays on the form; a success
    has only the lineage left to go back to.
    """
    db = get_flask_db()
    row = db.execute(
        "SELECT franchise_id, team_name, logo_image FROM team_entry WHERE id = ?",
        (tid,)).fetchone()
    if row is None:
        flash("Season entry not found.", "alert")
        return redirect(url_for("list_franchises"))
    blockers = _entry_blockers(db, tid)
    if blockers:
        flash("Cannot delete this season entry while it still has %s."
              % ", ".join(blockers), "warn")
        return redirect(url_for("edit_team", tid=tid))
    try:
        db.execute("DELETE FROM team_entry WHERE id = ?", (tid,))
        db.commit()
    except sqlite3.IntegrityError:
        db.rollback()
        flash("Cannot delete this season entry: other records still point at it.", "warn")
        return redirect(url_for("edit_team", tid=tid))
    delete_upload(row["logo_image"])
    flash("Season entry '%s' deleted." % row["team_name"], "ok")
    return redirect(url_for("franchise_profile", fid=row["franchise_id"]))


# ---------------------------------------------------------------------------
# Carrying the grid
#
# A new season is mostly last season's constructors and drivers again.
# Entering them one form at a time is eleven registrations and twenty-two
# contracts that repeat what the season before already holds, so one form
# offers the whole grid: untick who is not coming back, change what
# changed, save once.
#
# What "carried" means is read off the history itself. A constructor's
# budget and its strikes run on from one season to the next - every Formula
# X season 20 budget is its season 19 one - so they are carried, as are the
# team entry and the livery. The car and the engine are named afresh each
# season, so they are asked for. A contract is carried as the same deal:
# seat, role, number, salary and length.
# ---------------------------------------------------------------------------

def carry_plan(db, season, prev):
    """What season `prev` would bring into `season`.

    Returns (rows, already): a row per constructor that raced `prev` and is
    not in `season` yet, in the order they finished, each with its line-up;
    and the names of the ones already entered, which are not offered again
    - a lineage enters a season once.

    A driver starts ticked unless there is a reason not to, and the reason
    is said: retired; banned from this season by last season's penalties
    (reported, not enforced - the tick is there to be put back); or
    already signed for somebody in this season, which is the one that
    cannot be ticked, because a driver holds one contract a season.
    """
    entered = {r["franchise_id"] for r in db.execute(
        "SELECT franchise_id FROM team_entry WHERE season_id = ?", (season["id"],))}
    signed = {r["driver_id"]: r["team_name"] for r in db.execute("""
        SELECT c.driver_id, te.team_name FROM contract c
        JOIN team_entry te ON te.id = c.team_entry_id
        WHERE te.season_id = ?""", (season["id"],))}
    banned = {b["id"] for b in season_ban_list(season["id"], season["champ_id"])}
    ranks, _order = constructor_ranks(prev["id"])

    lineups = {}
    for c in db.execute("""
            SELECT c.*, d.full_name, d.nationality, d.preferred_number,
                   d.status AS driver_status
            FROM contract c
            JOIN driver d ON d.id = c.driver_id
            JOIN team_entry te ON te.id = c.team_entry_id
            WHERE te.season_id = ?
            ORDER BY (c.priority_order IS NULL), c.priority_order,
                     d.full_name COLLATE NOCASE""", (prev["id"],)):
        if c["driver_id"] in signed:
            why, blocked = "already signed for %s" % signed[c["driver_id"]], True
        elif c["last_round"] is not None:
            # Released in mid-season (3.0 stage 7): the seat went on with
            # whoever came after, and that is the contract carried.
            why, blocked = "left the team after round %d" % c["last_round"], True
        elif any(d["driver_id"] == c["driver_id"] and not d["blocked"]
                 for d in lineups.get(c["team_entry_id"], [])):
            why, blocked = "already listed for this team", True
        elif c["driver_status"] == "retired":
            why, blocked = "retired", False
        elif c["driver_id"] in banned:
            why, blocked = "banned from this season", False
        else:
            why, blocked = None, False
        lineups.setdefault(c["team_entry_id"], []).append({
            "contract": c["id"], "driver_id": c["driver_id"], "name": c["full_name"],
            "nationality": c["nationality"], "role": c["role"],
            "seat": c["priority_order"],
            "number": c["race_number"] if c["race_number"] is not None
            else c["preferred_number"],
            "row": c, "why": why, "blocked": blocked, "on": why is None})

    rows, already = [], []
    for te in db.execute("""
            SELECT te.*, f.original_name AS franchise_name
            FROM team_entry te JOIN franchise f ON f.id = te.franchise_id
            WHERE te.season_id = ?""", (prev["id"],)):
        if te["franchise_id"] in entered:
            already.append(te["franchise_name"])
            continue
        rows.append({"fid": te["franchise_id"], "name": te["franchise_name"],
                     "src": te, "pos": ranks.get(te["id"]),
                     "drivers": lineups.get(te["id"], [])})
    rows.sort(key=lambda r: (r["pos"] is None, r["pos"] or 0, r["name"].lower()))
    return rows, sorted(already, key=str.lower)


def _carry_page(db, season, prev, posted=None):
    """The carry form. With `posted` it comes back as it was sent, so a
    refusal loses nothing that was typed or unticked."""
    rows, already = carry_plan(db, season, prev) if prev is not None else ([], [])
    # The season it is carried from, with whether it has finished: a grid
    # carried out of a season still running is carried as it stands today.
    prev = _season_brief(db, prev["id"]) if prev is not None else None
    if posted is not None:
        entering = set(posted.getlist("enter", type=int))
        signing = set(posted.getlist("sign", type=int))
    for r in rows:
        f, src = r["fid"], r["src"]
        if posted is None:
            # 179000000, not 179000000.0: it is a number somebody reads.
            budget = src["current_budget"]
            if budget is not None and float(budget).is_integer():
                budget = int(budget)
            r["form"] = {"on": True, "name": src["team_name"],
                         "manufacturer_id": src["manufacturer_id"],
                         "car": "", "engine": "", "budget": budget}
        else:
            r["form"] = {"on": f in entering,
                         "name": posted.get("name_%d" % f, ""),
                         "manufacturer_id": posted.get("manufacturer_%d" % f, type=int),
                         "car": posted.get("car_%d" % f, ""),
                         "engine": posted.get("engine_%d" % f, ""),
                         "budget": posted.get("budget_%d" % f, "")}
            for d in r["drivers"]:
                d["on"] = d["contract"] in signing and not d["blocked"]
    return render_template(
        "fw_ws_carry.html", season=season, prev=prev, rows=rows, already=already,
        manufacturers=db.execute("SELECT id, name FROM manufacturer ORDER BY name").fetchall())


@app.route("/<champ>/season<int:n>/carry")
@app.route("/race-control/seasons/<champ>/<int:n>/carry")
def carry_grid(champ, n):
    sid = season_by_address(champ, n)
    if sid is None:
        abort(404)
    db = get_flask_db()
    season = _season_brief(db, sid)
    prev, _next = season_neighbours(sid, season["champ_id"])
    return _carry_page(db, season, prev)


@app.route("/seasons/<int:sid>/carry", methods=["POST"])
@app.route("/race-control/seasons/<int:sid>/carry", methods=["POST"])
def save_carried_grid(sid):
    """Enter every ticked constructor and sign every ticked driver, as one
    piece of work: either the whole grid is carried or none of it is."""
    db = get_flask_db()
    season = _season_brief(db, sid)
    if season is None:
        flash("Season not found.", "alert")
        return redirect(url_for("list_championships"))
    prev, _next = season_neighbours(sid, season["champ_id"])
    if prev is None:
        flash("There is no earlier season to carry a grid from.", "warn")
        return redirect(url_for("season_detail", sid=sid))

    # The plan is rebuilt here rather than trusted from the form: only a
    # constructor that raced last season and is not in this one can be
    # entered, and only a driver from its own line-up can be signed.
    rows, _already = carry_plan(db, season, prev)
    entering = set(request.form.getlist("enter", type=int))
    signing = set(request.form.getlist("sign", type=int))
    chosen = [r for r in rows if r["fid"] in entering]
    if not chosen:
        flash("Nothing was ticked, so nothing was carried.", "warn")
        return redirect(url_for("carry_grid", sid=sid))

    typed = {}
    for r in chosen:
        f = r["fid"]
        typed[f] = {
            "name": (request.form.get("name_%d" % f, "") or "").strip(),
            "manufacturer_id": request.form.get("manufacturer_%d" % f, type=int),
            "car": (request.form.get("car_%d" % f, "") or "").strip() or None,
            "engine": (request.form.get("engine_%d" % f, "") or "").strip() or None,
            "budget": request.form.get("budget_%d" % f, type=float) or 0,
        }
    short = [r["name"] for r in chosen
             if not typed[r["fid"]]["name"] or not typed[r["fid"]]["manufacturer_id"]]
    if short:
        flash("Nothing was carried yet: %s still need%s a name and a manufacturer."
              % (", ".join(short), "s" if len(short) == 1 else ""), "warn")
        return _carry_page(db, season, prev, posted=request.form)

    taken = {r["driver_id"] for r in db.execute("""
        SELECT c.driver_id FROM contract c JOIN team_entry te ON te.id = c.team_entry_id
        WHERE te.season_id = ?""", (sid,))}
    entered = signed = 0
    try:
        for r in chosen:
            src, t = r["src"], typed[r["fid"]]
            # A name left as it was continues the same team entry. A new
            # name starts a new one, which is what a rename means - so the
            # old entry's override is not dragged along under it.
            same_name = t["name"] == src["team_name"]
            cur = db.execute(
                "INSERT INTO team_entry (franchise_id, season_id, manufacturer_id, team_name, "
                "entry_name, car_model, engine_model, current_budget, strikes, "
                "color_primary, color_secondary, color_accent, numbered_seats) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (r["fid"], sid, t["manufacturer_id"], t["name"],
                 src["entry_name"] if same_name else None, t["car"], t["engine"],
                 t["budget"], src["strikes"], src["color_primary"],
                 src["color_secondary"], src["color_accent"], src["numbered_seats"]))
            entered += 1
            for d in r["drivers"]:
                if d["contract"] not in signing or d["driver_id"] in taken:
                    continue
                c = d["row"]
                db.execute(
                    "INSERT INTO contract (driver_id, team_entry_id, role, priority_order, "
                    "salary, duration_years, race_number) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    # A substitution stood in for a season; carried, the
                    # driver holds the seat as its own.
                    (c["driver_id"], cur.lastrowid,
                     SEAT_ROLES.get(c["priority_order"], c["role"]) if c["role"] == SUBSTITUTION else c["role"],
                     c["priority_order"], c["salary"], c["duration_years"], c["race_number"]))
                taken.add(d["driver_id"])
                signed += 1
        db.commit()
    except sqlite3.IntegrityError:
        db.rollback()
        flash("Nothing was carried: one of the rows could not be saved - check "
              "its manufacturer. Everything you typed is still here.", "alert")
        return _carry_page(db, season, prev, posted=request.form)

    flash("Grid carried into %s season %d: %d constructor%s entered, %d driver%s signed." % (
        season["champ_name"], season["season_number"],
        entered, "" if entered == 1 else "s", signed, "" if signed == 1 else "s"), "ok")
    clashes = [r["num"] for r in db.execute("""
        SELECT COALESCE(c.race_number, d.preferred_number) AS num
        FROM contract c
        JOIN team_entry te ON te.id = c.team_entry_id
        JOIN driver d ON d.id = c.driver_id
        WHERE te.season_id = ? AND COALESCE(c.race_number, d.preferred_number) IS NOT NULL
        GROUP BY num HAVING COUNT(DISTINCT c.driver_id) > 1 ORDER BY num""", (sid,))]
    if clashes:
        flash("[WARNING] Race number%s %s %s claimed by more than one driver in this "
              "season - resolve the clash." % (
                  "" if len(clashes) == 1 else "s",
                  ", ".join("#%d" % n for n in clashes),
                  "is" if len(clashes) == 1 else "are"), "warn")
    return redirect(url_for("season_detail", sid=sid))


# ===========================================================================
#  SPONSORS
# ===========================================================================

@app.route("/teams/<int:tid>/sponsors/add", methods=["POST"])
@app.route("/race-control/entries/<int:tid>/sponsors/add", methods=["POST"])
def add_sponsor(tid):
    db = get_flask_db()
    name = request.form.get("name", "").strip()
    tier = request.form.get("tier", "Main").strip()
    if not name:
        flash("Sponsor name is required.", "warn")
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
    flash(f"Sponsor '{name}' signed.", "ok")
    return redirect(url_for("team_profile", tid=tid))


@app.route("/sponsors/<int:sid>/terminate", methods=["POST"])
@app.route("/race-control/sponsors/<int:sid>/terminate", methods=["POST"])
def terminate_sponsor(sid):
    db = get_flask_db()
    sp = db.execute("SELECT * FROM sponsor WHERE id = ?", (sid,)).fetchone()
    if sp is None:
        flash("Sponsor not found.", "alert")
        return redirect(url_for("list_franchises"))
    db.execute("UPDATE sponsor SET status = 'terminated' WHERE id = ?", (sid,))
    db.commit()
    flash(f"Sponsorship with '{sp['name']}' terminated.", "ok")
    return redirect(url_for("team_profile", tid=sp["team_entry_id"]))


@app.route("/sponsors/<int:sid>/delete", methods=["POST"])
@app.route("/race-control/sponsors/<int:sid>/delete", methods=["POST"])
def delete_sponsor(sid):
    db = get_flask_db()
    sp = db.execute("SELECT * FROM sponsor WHERE id = ?", (sid,)).fetchone()
    if sp is None:
        flash("Sponsor not found.", "alert")
        return redirect(url_for("list_franchises"))
    db.execute("DELETE FROM sponsor WHERE id = ?", (sid,))
    db.commit()
    flash("Sponsor removed.", "ok")
    return redirect(url_for("team_profile", tid=sp["team_entry_id"]))


def _loan_answer(message):
    """(message, kind) for what take_voluntary_loan said. It answers in a
    sentence either way; only a granted loan begins with these words."""
    return message, "ok" if message.startswith("Voluntary loan of") else "warn"


def _grant_voluntary_loan(tid, amount):
    """Grant a voluntary loan from a form, and say what happened.

    Both entrances - the Credit panel on a season entry's page and the
    grant form on the ledger - come through here, so they cannot disagree
    about who may borrow: credit is for a season that is still running.
    A finished season's books are closed; its form is not offered, and a
    request that arrives anyway is refused rather than back-dated.
    """
    row = get_flask_db().execute("""
        SELECT season.is_completed FROM team_entry te
        JOIN season ON season.id = te.season_id WHERE te.id = ?""", (tid,)).fetchone()
    if row is None:
        return "Season entry not found."
    if row["is_completed"]:
        return ("No loan was made: that season is completed, and credit is "
                "only open while a season runs.")
    return take_voluntary_loan(tid, amount)


@app.route("/teams/<int:tid>/loan", methods=["POST"])
@app.route("/race-control/entries/<int:tid>/loan", methods=["POST"])
def team_loan(tid):
    """A voluntary loan, asked for on the season entry's own page."""
    flash(*_loan_answer(_grant_voluntary_loan(
        tid, request.form.get("amount", 0, type=float))))
    if get_flask_db().execute("SELECT 1 FROM team_entry WHERE id = ?", (tid,)).fetchone() is None:
        return redirect(url_for("list_franchises"))
    return redirect(url_for("team_profile", tid=tid))


# ===========================================================================
#  CONTRACTS
# ===========================================================================

@app.route("/contracts")
@app.route("/race-control/contracts")
def list_contracts():
    """2.0's list of every contract, replaced by the Driver market (PLAN.md
    4.11). "Sign a driver" on a season entry comes here with the entry
    named, and lands on that team's card in its season's market."""
    tid = request.args.get("team_entry_id", type=int)
    te = fw_data.entries().get(tid) if tid else None
    hit = fw_data.season_index().get(te["season_id"]) if te else None
    if hit:
        return redirect(url_for("fw.market", slug=hit[0]["slug"], n=hit[1]["n"]) + "#te-%d" % tid)
    return redirect(url_for("fw.market"))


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


# ---------------------------------------------------------------------------
#  A contract's rounds (3.0 stage 7, PLAN.md 4.13)
# ---------------------------------------------------------------------------
# A contract names its first and last round; NULL at either end is open, so
# a contract with neither is the whole season, as every contract made
# before stage 7 is. Two contracts in one seat may not share a round, and a
# contract always covers every round its driver raced for the team.
_NO_END = 10 ** 6


def rounds_overlap(a_first, a_last, b_first, b_last):
    """Whether two runs of rounds (None: open at that end) share a round."""
    return ((a_first or 1) <= (b_last if b_last is not None else _NO_END)
            and (b_first or 1) <= (a_last if a_last is not None else _NO_END))


def rounds_words(first, last):
    """'the whole season', 'from round 7', 'until round 6', 'rounds 3 to 5'."""
    if first is None and last is None:
        return "the whole season"
    if first is None:
        return "until round %d" % last
    if last is None:
        return "from round %d" % first
    return "round %d" % first if first == last else "rounds %d to %d" % (first, last)


def season_round_numbers(db, season_id):
    """The round numbers on a season's calendar, in order."""
    return [r[0] for r in db.execute(
        "SELECT round_number FROM race WHERE season_id = ? ORDER BY round_number", (season_id,))]


def _seat_clash(db, te_id, prio, first, last, skip=()):
    """The contracts already in seat `prio` of a season entry whose rounds
    meet `first`..`last`. A reserve has no seat and never clashes."""
    if prio is None:
        return []
    return [c for c in db.execute(
        """SELECT c.*, d.full_name FROM contract c JOIN driver d ON d.id = c.driver_id
           WHERE c.team_entry_id = ? AND c.priority_order = ? ORDER BY c.first_round, c.id""",
        (te_id, prio)) if c["id"] not in skip
        and rounds_overlap(first, last, c["first_round"], c["last_round"])]


def _team_clash(db, driver_id, te_id, first, last, skip=()):
    """The driver's other contracts with the same season entry whose rounds
    meet `first`..`last`: one driver, one contract a round at a team."""
    return [c for c in db.execute(
        "SELECT * FROM contract WHERE driver_id = ? AND team_entry_id = ?", (driver_id, te_id))
        if c["id"] not in skip and rounds_overlap(first, last, c["first_round"], c["last_round"])]


def _raced_rounds(db, driver_id, te_id):
    """The rounds a driver has a result in for one season entry, in order."""
    return [r[0] for r in db.execute("""
        SELECT DISTINCT race.round_number FROM race_result rr JOIN race ON race.id = rr.race_id
        WHERE rr.driver_id = ? AND rr.team_entry_id = ? ORDER BY race.round_number""",
        (driver_id, te_id))]


def _uncovered(db, driver_id, te_id, first, last):
    """The rounds a driver raced for a team that `first`..`last` leaves out."""
    return [n for n in _raced_rounds(db, driver_id, te_id) if not covers(first, last, n)]


def _rounds_list(numbers):
    return "round %d" % numbers[0] if len(numbers) == 1 else "rounds %s" % ", ".join(str(n) for n in numbers)


def sign_contract(db, driver_id, team_entry_id, role, priority_order, race_number=None,
                  salary=0, duration=1, done="Contract signed.", first=None, last=None):
    """Sign a driver to a season entry: the one way a contract is made, from
    the contract form and from the Driver market. Returns [(message, kind)]
    to flash. A number left empty takes the driver's own, as it always has.
    `first` and `last` are the rounds it covers, None at an open end."""
    if race_number is None:
        drv = db.execute(
            "SELECT preferred_number FROM driver WHERE id = ?", (driver_id,)
        ).fetchone()
        race_number = drv["preferred_number"] if drv else None
    if first is not None and last is not None and first > last:
        return [("A contract's first round comes before its last.", "warn")]
    clash = _seat_clash(db, team_entry_id, priority_order, first, last)
    if clash:
        if first is None and last is None and all(
                c["first_round"] is None and c["last_round"] is None for c in clash):
            return [(f"Priority #{priority_order} is already assigned for this season entry.", "warn")]
        return [("That seat is taken in those rounds: %s holds it %s." % (
            clash[0]["full_name"], rounds_words(clash[0]["first_round"], clash[0]["last_round"])), "warn")]
    if _team_clash(db, driver_id, team_entry_id, first, last):
        return [("This driver is already signed to that team in those rounds.", "warn")]
    try:
        db.execute(
            "INSERT INTO contract (driver_id, team_entry_id, role, priority_order, "
            "salary, duration_years, race_number, first_round, last_round) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (driver_id, team_entry_id, role, priority_order, salary, duration, race_number,
             first, last),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return [(f"Priority #{priority_order} is already assigned for this season entry.", "warn")]
    return [(done, "ok")] + _contract_warnings(db, driver_id, team_entry_id, race_number, first, last)


def _contract_warnings(db, driver_id, team_entry_id, race_number, first=None, last=None):
    """What a contract just made or moved should say beside it. `first`
    and `last` are its rounds: another seat, or another driver on the same
    number, only matters in the rounds they share."""
    out = []
    # Two seats in one season is allowed - a stand-in, a move in
    # mid-season - but it is said, because it used to be silent and
    # the results grid then showed one result on both rows.
    other = [r for r in db.execute("""
        SELECT te.team_name, c.first_round, c.last_round FROM contract c
        JOIN team_entry te ON te.id = c.team_entry_id
        WHERE c.driver_id = ? AND c.team_entry_id != ?
          AND te.season_id = (SELECT season_id FROM team_entry WHERE id = ?)
    """, (driver_id, team_entry_id, team_entry_id)) if rounds_overlap(
        first, last, r["first_round"], r["last_round"])]
    if other:
        out.append(("This driver already has a seat this season, with %s. Both stand; "
                    "each round's result goes on the row of the team it was driven for."
                    % " and ".join(r["team_name"] for r in other), "warn"))
    if race_number is not None:
        clash = {r["driver_id"] for r in db.execute("""
            SELECT c.driver_id, c.first_round, c.last_round
            FROM contract c
            JOIN team_entry te ON c.team_entry_id = te.id
            JOIN driver d ON c.driver_id = d.id
            WHERE te.season_id = (SELECT season_id FROM team_entry WHERE id = ?)
              AND COALESCE(c.race_number, d.preferred_number) = ?
        """, (team_entry_id, race_number)) if r["driver_id"] == driver_id
            or rounds_overlap(first, last, r["first_round"], r["last_round"])}
        if len(clash) > 1:
            out.append((f"[WARNING] Number #{race_number} is claimed by multiple drivers "
                        f"in this season — resolve the clash.", "warn"))
    return out


@app.route("/contracts/add", methods=["POST"])
@app.route("/race-control/contracts/add", methods=["POST"])
def add_contract():
    driver_id = request.form.get("driver_id", type=int)
    team_entry_id = request.form.get("team_entry_id", type=int)
    role, is_reserve, priority_order, race_number = _contract_form_fields()
    salary = request.form.get("salary", 0, type=float)
    duration = request.form.get("duration_years", 1, type=int)
    # Signed from a season entry's page, it goes back there.
    done = local_path(request.form.get("back")) or url_for("list_contracts")

    if not driver_id or not team_entry_id:
        flash("A contract needs a driver and a season entry.", "warn")
        return redirect(done)
    if not is_reserve and priority_order not in (1, 2):
        flash("Seat priority (1 or 2) is required for non-reserve roles.", "warn")
        return redirect(done)
    for text, kind in sign_contract(get_flask_db(), driver_id, team_entry_id, role,
                                    priority_order, race_number, salary, duration):
        flash(text, kind)
    return redirect(done)


# ---------------------------------------------------------------------------
#  The Driver market (3.0 stage 6, PLAN.md 4.11)
# ---------------------------------------------------------------------------
# A seat is named "<season entry>:<1|2|r>": the first car, the second car,
# or a reserve's place, which has no seat. Its contract is called by it.
SEAT_ROLES = {1: "Lead", 2: "Second", None: "Reserve"}


def _read_slot(value):
    """A place a driver can be signed to: '12:1' -> (12, 1, None, None),
    '12:r' -> (12, None, None, None), and with the rounds of an open part of
    a seat, '12:1:7:' -> (12, 1, 7, None), '12:2:3:5' -> (12, 2, 3, 5).
    Anything else None."""
    parts = (value or "").split(":")
    if len(parts) not in (2, 4) or not parts[0].isdigit() or parts[1] not in ("1", "2", "r"):
        return None
    bounds = [None, None]
    for i, raw in enumerate(parts[2:]):
        if raw and not raw.isdigit():
            return None
        bounds[i] = int(raw) if raw else None
    return int(parts[0]), (None if parts[1] == "r" else int(parts[1])), bounds[0], bounds[1]


def _read_seat(value):
    """'12:1' -> (12, 1), '12:r' -> (12, None); anything else None."""
    slot = _read_slot(value)
    return slot[:2] if slot else None


def _seat_words(team_name, seat, numbered=False, sub=False):
    """"Alpha as lead driver", "Alpha in seat #1", "Alpha as a substitution
    in the lead seat": a seat said as the team names it (Sam, on stage 7)."""
    if seat not in (1, 2):
        return "%s as a reserve" % team_name
    if sub:
        return "%s as a substitution in %s" % (
            team_name, ("seat #%d" % seat) if numbered else ("the %s seat" % SEAT_ROLES[seat].lower()))
    if numbered:
        return "%s in seat #%d" % (team_name, seat)
    return "%s as %s driver" % (team_name, SEAT_ROLES[seat].lower())


def _numbered(db, te_id):
    row = db.execute("SELECT numbered_seats FROM team_entry WHERE id = ?", (te_id,)).fetchone()
    return bool(row and row[0])


def _stand_ins(db, te_id, seat):
    """Who stands in for whom in one seat: a contract with the same other
    driver in the seat before it and after it (Kimi until round 2, Liam
    rounds 3 to 4, Kimi from round 5). {contract id: (its driver, the
    regular driver, its rounds, its role)}. A reserve has no seat to stand
    in."""
    if seat not in (1, 2):
        return {}
    rows = db.execute("""SELECT c.id, c.driver_id, c.first_round, c.last_round, c.role, d.full_name
                         FROM contract c JOIN driver d ON d.id = c.driver_id
                         WHERE c.team_entry_id = ? AND c.priority_order = ?""", (te_id, seat)).fetchall()
    out = {}
    for c in rows:
        if c["first_round"] is None or c["last_round"] is None:
            continue
        before = [o for o in rows if o["last_round"] is not None and o["last_round"] < c["first_round"]]
        after = [o for o in rows if o["first_round"] is not None and o["first_round"] > c["last_round"]]
        if not before or not after:
            continue
        b = max(before, key=lambda o: o["last_round"])
        a = min(after, key=lambda o: o["first_round"])
        if b["driver_id"] == a["driver_id"] != c["driver_id"]:
            out[c["id"]] = (c["full_name"], b["full_name"],
                            rounds_words(c["first_round"], c["last_round"]), c["role"])
    return out


def _stood_in(db, seats):
    """The contracts that stand in, in these seats [(team entry, seat)],
    before a change: only one that comes to stand in BY the change is
    marked, so a mark taken off stays off."""
    return {cid for te_id, seat in set(seats) for cid in _stand_ins(db, te_id, seat)}


def _new_stand_ins(db, seats, before, skip=()):
    """The contracts a change has just made stand in for the seat's regular
    driver and that still have their seat's own name: [(id, driver,
    regular driver, rounds)]."""
    out = []
    for te_id, seat in sorted(set(seats), key=str):
        for cid, (name, regular, rounds, role) in sorted(_stand_ins(db, te_id, seat).items()):
            if cid not in before and cid not in skip and (role or "") in ("", SEAT_ROLES[seat]):
                out.append((cid, name, regular, rounds))
    return out


def _mark_stand_ins(db, seats, before, skip=()):
    """Mark a substitution (Sam, on stage 7): each contract that a change
    has just made stand in for the seat's regular driver, if it still has
    its seat's own name, is marked Substitution, and said, with the way to
    take the mark off. Returns the contracts marked."""
    marked = []
    for cid, name, regular, rounds in _new_stand_ins(db, seats, before, skip):
        db.execute("UPDATE contract SET role = ? WHERE id = ?", (SUBSTITUTION, cid))
        marked.append(cid)
        flash("%s stands in for %s, %s, so the app marked the seat Substitution. If it is not "
              "one, press \"Not a substitution\" on the seat in the Driver market." % (name, regular, rounds),
              "info")
    if marked:
        db.commit()
    return marked


def _with_marked(url, marked):
    """A return address that shows the market card's notice for the
    contracts just marked."""
    return with_query(url, marked=",".join(map(str, marked))) if marked else url


def _market_back(te_id=None):
    """Where a change made in the market returns: the page it came from,
    on the team's card."""
    back = local_path(request.form.get("back"))
    if not back:
        te = fw_data.entries().get(te_id) if te_id else None
        hit = fw_data.season_index().get(te["season_id"]) if te else None
        back = url_for("fw.market", slug=hit[0]["slug"], n=hit[1]["n"]) if hit else url_for("fw.market")
    return back + ("#te-%d" % te_id if te_id and "#" not in back else "")


def _role_for(seat, role):
    """A contract's role in a new seat: the seat's own name, except that a
    role of the user's own (not one of CONTRACT_ROLES) is kept while it has
    a seat. A reserve has no seat, and is called one."""
    if seat is not None and role and (role not in CONTRACT_ROLES or role == SUBSTITUTION):
        return role
    return SEAT_ROLES[seat]


def _raced_for(db, driver_id, te_id):
    """How many rounds a driver has a result in for one season entry. The
    results screen lists a team's drivers by their contracts, so a contract
    under raced rounds stays where it is: deleted or moved to another team,
    those rounds would drop off the screen while still counting."""
    return db.execute("SELECT COUNT(*) FROM race_result WHERE driver_id = ? AND team_entry_id = ?",
                      (driver_id, te_id)).fetchone()[0]


def _stays_words(name, raced, team):
    return ("%s raced %s for %s this season, so the contract stays: the results screen lists a "
            "team's drivers by their contracts, and those rounds would drop off it. Release "
            "%s after a round instead: the rounds raced stay with the team."
            % (name, "1 round" if raced == 1 else "%d rounds" % raced, team, name))


@app.route("/race-control/market/sign", methods=["POST"])
def market_sign():
    """Sign a driver into a seat, from a card's open seat or from a free
    agent's row. A seat open only for some rounds carries them in its
    value; a whole-season seat may be signed from a round (3.0 stage 7)."""
    db = get_flask_db()
    driver_id = request.form.get("driver_id", type=int)
    slot = _read_slot(request.form.get("seat"))
    if not driver_id or slot is None:
        flash("Choose a driver and a seat to sign.", "warn")
        return redirect(_market_back())
    te_id, prio, first, last = slot
    chosen = request.form.get("first_round", type=int)
    if chosen is not None:
        first = chosen
    te = db.execute("SELECT id, team_name FROM team_entry WHERE id = ?", (te_id,)).fetchone()
    drv = db.execute("SELECT id, full_name FROM driver WHERE id = ?", (driver_id,)).fetchone()
    if te is None or drv is None:
        flash("That driver or that team is no longer in the record.", "alert")
        return redirect(_market_back())
    if first is not None and last is not None and first > last:
        flash("That seat is open %s: sign from one of those rounds." % rounds_words(slot[2], last), "warn")
        return redirect(_market_back(te_id))
    if _team_clash(db, driver_id, te_id, first, last):
        flash("%s is already signed to %s." % (drv["full_name"], te["team_name"]), "warn")
        return redirect(_market_back(te_id))
    held = _seat_clash(db, te_id, prio, first, last)
    if held:
        flash("That seat is taken: %s holds it %s. Move or release its driver first, sign "
              "from a later round, or sign a reserve." % (
                  held[0]["full_name"], rounds_words(held[0]["first_round"], held[0]["last_round"])), "warn")
        return redirect(_market_back(te_id))
    # A driver standing in for the regular one (Sam, on stage 7): the
    # seat reads Substitution. Only a seat has a regular driver to stand in for.
    role = SUBSTITUTION if request.form.get("substitute") and prio is not None else SEAT_ROLES[prio]
    words = _seat_words(te["team_name"], prio, _numbered(db, te_id), role == SUBSTITUTION)
    if first is not None or last is not None:
        words += ", " + rounds_words(first, last)
    before = _stood_in(db, [(te_id, prio)])
    said = sign_contract(db, driver_id, te_id, role, prio,
                         done="Signed %s to %s." % (drv["full_name"], words), first=first, last=last)
    for text, kind in said:
        flash(text, kind)
    marked = _mark_stand_ins(db, [(te_id, prio)], before) if said and said[0][1] == "ok" else []
    return redirect(_with_marked(_market_back(te_id), marked))


@app.route("/race-control/market/move", methods=["POST"])
def market_move():
    """Move a signed driver to another seat of the same season. A seat that
    is taken is swapped: its driver takes the seat the mover left. The
    number and the terms go with each driver."""
    db = get_flask_db()
    c = db.execute("""SELECT c.*, d.full_name, te.team_name, te.season_id FROM contract c
                      JOIN driver d ON d.id = c.driver_id JOIN team_entry te ON te.id = c.team_entry_id
                      WHERE c.id = ?""", (request.form.get("contract_id", type=int),)).fetchone()
    seat = _read_seat(request.form.get("seat"))
    if c is None:
        flash("That contract is no longer in the record.", "alert")
        return redirect(_market_back())
    if seat is None:
        flash("Choose the seat to move %s to." % c["full_name"], "warn")
        return redirect(_market_back(c["team_entry_id"]))
    te_id, prio = seat
    te = db.execute("SELECT id, team_name, season_id FROM team_entry WHERE id = ?", (te_id,)).fetchone()
    if te is None or te["season_id"] != c["season_id"]:
        flash("A driver moves within one season: that seat is in another.", "warn")
        return redirect(_market_back(c["team_entry_id"]))
    if (te_id, prio) == (c["team_entry_id"], c["priority_order"]):
        flash("%s is already in that seat." % c["full_name"], "info")
        return redirect(_market_back(te_id))
    if te_id != c["team_entry_id"] and _team_clash(db, c["driver_id"], te_id, c["first_round"],
                                                   c["last_round"], skip=(c["id"],)):
        flash("%s already has a contract with %s." % (c["full_name"], te["team_name"]), "warn")
        return redirect(_market_back(c["team_entry_id"]))
    if te_id != c["team_entry_id"]:
        raced = _raced_for(db, c["driver_id"], c["team_entry_id"])
        if raced:
            flash(_stays_words(c["full_name"], raced, c["team_name"])
                  + " Then sign %s to %s from the next round." % (c["full_name"], te["team_name"]), "warn")
            return redirect(_market_back(c["team_entry_id"]))
    other = None
    held = _seat_clash(db, te_id, prio, c["first_round"], c["last_round"], skip=(c["id"],))
    if len(held) > 1 or (held and (held[0]["first_round"], held[0]["last_round"])
                         != (c["first_round"], c["last_round"])):
        # A swap trades two contracts of the same rounds. A seat held by
        # someone else for other rounds is not swapped into.
        flash("That seat is held %s, which %s's contract does not match round for round: "
              "release or move its driver first." % (
                  " and ".join("by %s %s" % (h["full_name"], rounds_words(h["first_round"], h["last_round"]))
                               for h in held), c["full_name"]), "warn")
        return redirect(_market_back(c["team_entry_id"]))
    if held:
        other = held[0]
    if other is not None and te_id != c["team_entry_id"]:
        raced = _raced_for(db, other["driver_id"], te_id)
        if raced:
            flash(_stays_words(other["full_name"], raced, te["team_name"])
                  + " Choose a seat that is free, or a reserve.", "warn")
            return redirect(_market_back(c["team_entry_id"]))
    if other is not None and c["team_entry_id"] != te_id and _team_clash(
            db, other["driver_id"], c["team_entry_id"], other["first_round"], other["last_round"],
            skip=(other["id"],)):
        flash("%s cannot take the seat %s leaves: %s already has a contract with %s."
              % (other["full_name"], c["full_name"], other["full_name"], c["team_name"]), "warn")
        return redirect(_market_back(c["team_entry_id"]))
    seats = [(te_id, prio), (c["team_entry_id"], c["priority_order"])]
    before = _stood_in(db, seats)
    try:
        ids = [c["id"]] + ([other["id"]] if other is not None else [])
        db.execute("UPDATE contract SET priority_order = NULL WHERE id IN (%s)"
                   % ",".join("?" * len(ids)), ids)
        if other is not None:
            db.execute("UPDATE contract SET team_entry_id = ?, priority_order = ?, role = ? WHERE id = ?",
                       (c["team_entry_id"], c["priority_order"],
                        _role_for(c["priority_order"], other["role"]), other["id"]))
        db.execute("UPDATE contract SET team_entry_id = ?, priority_order = ?, role = ? WHERE id = ?",
                   (te_id, prio, _role_for(prio, c["role"]), c["id"]))
        db.commit()
    except sqlite3.IntegrityError:
        db.rollback()
        flash("Nothing was moved: the seats did not fit together.", "warn")
        return redirect(_market_back(c["team_entry_id"]))
    said = "Moved %s to %s." % (c["full_name"], _seat_words(
        te["team_name"], prio, _numbered(db, te_id), _role_for(prio, c["role"]) == SUBSTITUTION))
    if other is not None:
        said += " %s takes the seat left: %s." % (other["full_name"], _seat_words(
            c["team_name"], c["priority_order"], _numbered(db, c["team_entry_id"]),
            _role_for(c["priority_order"], other["role"]) == SUBSTITUTION))
    flash(said, "ok")
    for text, kind in _contract_warnings(db, c["driver_id"], te_id, None, c["first_round"], c["last_round"]):
        flash(text, kind)
    return redirect(_with_marked(_market_back(te_id), _mark_stand_ins(db, seats, before)))


@app.route("/race-control/market/seats/<int:te_id>", methods=["POST"])
def market_seat_names(te_id):
    """How one season entry names its two seats (Sam, on stage 7): Lead and
    Second, or #1 and #2 for a team whose drivers are equal."""
    db = get_flask_db()
    te = db.execute("SELECT id, team_name FROM team_entry WHERE id = ?", (te_id,)).fetchone()
    if te is None:
        flash("That season entry is no longer in the record.", "alert")
        return redirect(_market_back())
    numbered = 1 if request.form.get("numbered") else None
    db.execute("UPDATE team_entry SET numbered_seats = ? WHERE id = ?", (numbered, te_id))
    db.commit()
    flash("%s's seats are now %s." % (te["team_name"], "#1 and #2" if numbered else "Lead and Second"), "ok")
    return redirect(_market_back(te_id))


@app.route("/race-control/market/<int:cid>/release", methods=["POST"])
def market_release(cid):
    """Release a driver. With `after` (a round), the contract ends after
    that round and keeps every round raced under it (3.0 stage 7, PLAN.md
    4.13: contracts change in mid-season). Without, the contract goes,
    which a driver who has raced for the team this season cannot have
    (_raced_for): those rounds would drop off the results screen."""
    db = get_flask_db()
    c = db.execute("""SELECT c.*, d.full_name, te.team_name FROM contract c
                      JOIN driver d ON d.id = c.driver_id JOIN team_entry te ON te.id = c.team_entry_id
                      WHERE c.id = ?""", (cid,)).fetchone()
    if c is None:
        flash("That contract is no longer in the record.", "alert")
        return redirect(_market_back())
    after = request.form.get("after", type=int)
    if after is not None:
        raced = _raced_rounds(db, c["driver_id"], c["team_entry_id"])
        if raced and after < raced[-1]:
            flash("%s raced round %d for %s, so the contract runs at least until then."
                  % (c["full_name"], raced[-1], c["team_name"]), "warn")
        elif c["first_round"] is not None and after < c["first_round"]:
            flash("%s's contract starts in round %d: release after that round or later, or "
                  "release the contract whole." % (c["full_name"], c["first_round"]), "warn")
        elif c["last_round"] is not None and after >= c["last_round"]:
            flash("%s's contract already ends after round %d." % (c["full_name"], c["last_round"]), "info")
        else:
            db.execute("UPDATE contract SET last_round = ? WHERE id = ?", (after, cid))
            db.commit()
            flash("Released %s from %s after round %d: the contract now covers %s, and the seat "
                  "is open from round %d." % (c["full_name"], c["team_name"], after,
                                              rounds_words(c["first_round"], after), after + 1), "ok")
        return redirect(_market_back(c["team_entry_id"]))
    raced = _raced_for(db, c["driver_id"], c["team_entry_id"])
    if raced:
        flash(_stays_words(c["full_name"], raced, c["team_name"]), "warn")
        return redirect(_market_back(c["team_entry_id"]))
    db.execute("DELETE FROM contract WHERE id = ?", (cid,))
    db.commit()
    flash("Released %s from %s." % (c["full_name"], c["team_name"]), "ok")
    return redirect(_market_back(c["team_entry_id"]))


@app.route("/race-control/market/<int:cid>/substitution", methods=["POST"])
def market_substitution(cid):
    """Mark a seat's driver a substitution, or take the mark off (Sam, on
    stage 7): the app marks a driver standing in between two contracts of
    the regular one, and says so; this is how it is told it is not one.
    Only a seat has a regular driver to stand in for."""
    db = get_flask_db()
    c = db.execute("""SELECT c.*, d.full_name, te.team_name FROM contract c
                      JOIN driver d ON d.id = c.driver_id JOIN team_entry te ON te.id = c.team_entry_id
                      WHERE c.id = ?""", (cid,)).fetchone()
    if c is None:
        flash("That contract is no longer in the record.", "alert")
        return redirect(_market_back())
    if c["priority_order"] not in (1, 2):
        flash("A reserve has no seat to stand in for.", "warn")
        return redirect(_market_back(c["team_entry_id"]))
    role = SUBSTITUTION if request.form.get("on") else SEAT_ROLES[c["priority_order"]]
    db.execute("UPDATE contract SET role = ? WHERE id = ?", (role, cid))
    db.commit()
    shown = fw_data.role_shown(role, c["priority_order"], _numbered(db, c["team_entry_id"]))
    flash("%s's seat at %s reads %s." % (c["full_name"], c["team_name"], shown), "ok")
    return redirect(_market_back(c["team_entry_id"]))


@app.route("/race-control/market/table", methods=["POST"])
def bulk_contracts():
    """The market's plain table, saved: every seat of one season a row.
    Only a row somebody changed does anything. A seat set to Empty is
    released, another driver chosen replaces the one there (a new contract
    in the same seat), a driver chosen for an empty seat is signed, and a
    changed number or term is written. Every change is listed."""
    db = get_flask_db()
    sid = request.form.get("season_id", type=int)
    hit = fw_data.season_index().get(sid)
    if hit is None:
        flash("That season is no longer in the record.", "alert")
        return redirect(url_for("fw.market"))
    back = url_for("fw.market", slug=hit[0]["slug"], n=hit[1]["n"], view="table")
    names = {r["id"]: r["full_name"] for r in db.execute("SELECT id, full_name FROM driver")}
    teams = {r["id"]: r["team_name"] for r in db.execute(
        "SELECT id, team_name FROM team_entry WHERE season_id = ?", (sid,))}
    stored = db.execute("""SELECT c.* FROM contract c JOIN team_entry te ON te.id = c.team_entry_id
                           WHERE te.season_id = ?""", (sid,)).fetchall()
    form = request.form

    def number(key):
        raw = (form.get(key) or "").strip()
        return int(raw) if raw.lstrip("-").isdigit() else None

    said, signs, money = [], [], money_on()
    for c in stored:
        raw = form.get("c%d_driver" % c["id"])
        if raw is None or raw == str(c["driver_id"]):
            continue
        raced = _raced_for(db, c["driver_id"], c["team_entry_id"])
        if raced:
            flash("Nothing was saved. " + _stays_words(names.get(c["driver_id"], "?"), raced,
                  teams.get(c["team_entry_id"], "?")), "warn")
            return redirect(back)
    try:
        for c in stored:
            k = "c%d" % c["id"]
            if k + "_driver" not in form:
                continue
            raw = form.get(k + "_driver", "")
            did = int(raw) if raw.isdigit() and int(raw) in names else None
            team = teams.get(c["team_entry_id"], "?")
            if did is None:
                db.execute("DELETE FROM contract WHERE id = ?", (c["id"],))
                said.append("released %s from %s" % (names.get(c["driver_id"], "?"), team))
                continue
            no = number(k + "_no")
            if did != c["driver_id"]:
                db.execute("DELETE FROM contract WHERE id = ?", (c["id"],))
                # The new driver takes the seat for the rounds it was held.
                signs.append((did, c["team_entry_id"], c["priority_order"], c["role"],
                              no if no != c["race_number"] else None,
                              "replaced %s with %s at %s" % (names.get(c["driver_id"], "?"), names[did], team),
                              c["first_round"], c["last_round"]))
                continue
            sets = {}
            if no != c["race_number"]:
                sets["race_number"] = no
            years = number(k + "_years")
            if years is not None and years >= 1 and years != c["duration_years"]:
                sets["duration_years"] = years
            if money and k + "_salary" in form:
                sal = form.get(k + "_salary", type=float)
                if sal is not None and sal != c["salary"]:
                    sets["salary"] = sal
            if sets:
                db.execute("UPDATE contract SET %s WHERE id = ?" % ", ".join("%s = ?" % x for x in sets),
                           list(sets.values()) + [c["id"]])
                said.append("changed the terms of %s at %s" % (names.get(c["driver_id"], "?"), team))
        for te_id in teams:
            for key, prio in (("1", 1), ("2", 2), ("r", None)):
                k = "s%d_%s" % (te_id, key)
                raw = form.get(k + "_driver", "")
                if not raw.isdigit() or int(raw) not in names:
                    continue
                signs.append((int(raw), te_id, prio, SEAT_ROLES[prio], number(k + "_no"),
                              "signed %s to %s" % (names[int(raw)], _seat_words(teams[te_id], prio, _numbered(db, te_id))),
                              None, None))
        warnings = []
        for did, te_id, prio, role, no, words, first, last in signs:
            if _seat_clash(db, te_id, prio, first, last) or _team_clash(db, did, te_id, first, last):
                raise sqlite3.IntegrityError("seat taken")
            if no is None:
                row = db.execute("SELECT preferred_number FROM driver WHERE id = ?", (did,)).fetchone()
                no = row["preferred_number"] if row else None
            db.execute("INSERT INTO contract (driver_id, team_entry_id, role, priority_order, salary, "
                       "duration_years, race_number, first_round, last_round) "
                       "VALUES (?, ?, ?, ?, 0, 1, ?, ?, ?)",
                       (did, te_id, _role_for(prio, role), prio, no, first, last))
            said.append(words)
            warnings.append((did, te_id, no, first, last))
        db.commit()
    except sqlite3.IntegrityError:
        db.rollback()
        flash("Nothing was saved: two drivers were put in one seat.", "warn")
        return redirect(back)
    if not said:
        flash("Nothing changed: no seat was edited.", "info")
        return redirect(back)
    flash("Saved %d change%s: %s." % (len(said), "" if len(said) == 1 else "s", "; ".join(said)), "ok")
    seen = set()
    for did, te_id, no, first, last in warnings:
        for text, kind in _contract_warnings(db, did, te_id, no, first, last):
            if text not in seen:
                seen.add(text)
                flash(text, kind)
    return redirect(back)


# ---------------------------------------------------------------------------
#  Replacing a driver entered by mistake (3.0 stage 7, PLAN.md 4.13)
# ---------------------------------------------------------------------------
# Plan, preview, apply, record, undo, as ending a season is: the preview runs
# the real routine inside a savepoint and takes it back, and the record holds
# every stored value it changed, so the undo puts back exactly that. Totals,
# titles and licence points are not in the record: they are recounted from
# the results.

def _result_points(sid, r):
    """The championship points one result is worth, as compute_standings
    counts them."""
    scheme = points_scheme(sid)
    fl_on, _pen = season_scoring(sid)
    pts = points_for_position(r["finish_position"], scheme) if r["status"] == "classified" else 0
    if fl_on and not fl_points_on_record(sid) and r["status"] == "classified" and r["fastest_lap"]:
        pts += 1
    return pts


def _number_holders(db, sid, number, span, skip=()):
    """Who else carries `number` on the grid of season `sid` in the rounds
    of `span` (first, last; None at an open end): their names."""
    return sorted({r["full_name"] for r in db.execute("""
        SELECT d.id, d.full_name, c.first_round, c.last_round FROM contract c
        JOIN team_entry te ON te.id = c.team_entry_id JOIN driver d ON d.id = c.driver_id
        WHERE te.season_id = ? AND COALESCE(c.race_number, d.preferred_number) = ?""", (sid, number))
        if r["id"] not in skip and rounds_overlap(span[0], span[1], r["first_round"], r["last_round"])})


def possessive(name, mark="'"):
    """A name's possessive: Thayakaran's, and Higgins' for a name ending in
    s (Sam, on stage 7: the common rule, not every rule of English)."""
    return name + mark if name[-1:].lower() == "s" else name + mark + "s"


app.add_template_filter(possessive, "possessive")

_POSSESSIVE = re.compile(r"(['\u2019])(s(?![A-Za-z]))?")


def swap_name(parts, wrong, right_name):
    """A post's parts (fw_data._segments) with driver `wrong` named
    `right_name` instead: [{"t": text, "in": True for the new name}]. A
    possessive follows the new name: "Jodie Higgins' win" becomes "Yuwan
    Thayakaran's win", and back. An apostrophe after a name ending in s
    counts as one only when no quote mark opens just before the name."""
    out, i = [], 0
    while i < len(parts):
        p = parts[i]
        if p.get("k") != "driver" or p.get("id") != wrong:
            out.append({"t": p["t"]})
            i += 1
            continue
        nxt = parts[i + 1]["t"] if i + 1 < len(parts) and "k" not in parts[i + 1] else None
        before = out[-1]["t"][-1:] if out else ""
        m = _POSSESSIVE.match(nxt or "")
        if m and (m.group(2) or (p["t"][-1:].lower() == "s" and before not in ("'", "\u2018") )):
            out.append({"t": possessive(right_name, m.group(1)), "in": True})
            out.append({"t": nxt[m.end():]})
            i += 2
            continue
        out.append({"t": right_name, "in": True})
        i += 1
    return out


def replacement_plan(db, te_id, wrong, right, first=None, last=None, whole=True, fallback=None):
    """What replacing driver `wrong` by `right` on season entry `te_id`
    would change: for the whole season, or for rounds `first` to `last`.
    Every row is listed with what happens to it; `blockers` says why it
    cannot be done. Nothing is written."""
    te = db.execute("""SELECT te.*, s.id AS sid, s.season_number, s.year_id, s.end_year_id
                       FROM team_entry te JOIN season s ON s.id = te.season_id WHERE te.id = ?""",
                    (te_id,)).fetchone()
    if te is None:
        return None
    sid = te["sid"]
    names = {r["id"]: r["full_name"] for r in db.execute(
        "SELECT id, full_name FROM driver WHERE id IN (?, ?)", (wrong, right))}
    rounds = season_round_numbers(db, sid)
    plan = {"te": te, "sid": sid, "wrong": wrong, "right": right, "whole": whole,
            "first": None if whole else first, "last": None if whole else last,
            "wrong_name": names.get(wrong, "?"), "right_name": names.get(right, "?"),
            "results": [], "contracts": [], "laps": [], "figures": [], "posts": [],
            "blockers": [], "notes": []}
    if wrong not in names or right not in names:
        plan["blockers"].append("Choose both drivers: the one entered by mistake and the right one.")
        return plan
    if wrong == right:
        plan["blockers"].append("The right driver is the one already entered: there is nothing to replace.")
        return plan
    if not whole:
        if not rounds:
            plan["blockers"].append("The season has no calendar, so there is no round to choose: replace for the whole season.")
            return plan
        first = first if first is not None else rounds[0]
        last = last if last is not None else rounds[-1]
        if first > last:
            plan["blockers"].append("The first round chosen comes after the last.")
            return plan
        plan["first"], plan["last"] = first, last
    inside = (lambda n: True) if whole else (lambda n: first <= n <= last)
    W, R = plan["wrong_name"], plan["right_name"]

    # The results, with their points, penalties and fastest laps.
    kinds = {k["id"]: k["name"] for k in db.execute("SELECT id, name FROM penalty_kind")}
    for r in db.execute("""
            SELECT rr.*, race.round_number AS rnd, race.circuit_id, c.name AS circuit
            FROM race_result rr JOIN race ON race.id = rr.race_id
            LEFT JOIN circuit c ON c.id = race.circuit_id
            WHERE rr.driver_id = ? AND rr.team_entry_id = ? ORDER BY race.round_number""",
            (wrong, te_id)):
        if inside(r["rnd"]):
            plan["results"].append(dict(r, points=_result_points(sid, r),
                                        kind=kinds.get(r["penalty_kind_id"])))
    moved = {r["rnd"] for r in plan["results"]}
    for r in db.execute("""
            SELECT race.round_number AS rnd, te.team_name FROM race_result rr
            JOIN race ON race.id = rr.race_id JOIN team_entry te ON te.id = rr.team_entry_id
            WHERE rr.driver_id = ? AND race.season_id = ? ORDER BY race.round_number""", (right, sid)):
        if r["rnd"] in moved:
            plan["blockers"].append("%s already has a result in round %d, for %s: one driver has one "
                                    "result a round." % (R, r["rnd"], r["team_name"]))

    # The contract: moved for the whole season, split for chosen rounds. The
    # right driver carries their own number, as a contract signed for them
    # would; with none of their own, the seat's number stays. When another
    # driver on the grid carries it in those rounds, their fallback number;
    # with no fallback that is free, the user gives one, kept as their
    # fallback (Sam, 2026-12-06, on stage 7).
    span = (None, None) if whole else (first, last)
    drv = db.execute("SELECT preferred_number, fallback_number FROM driver WHERE id = ?", (right,)).fetchone()
    own, fb = drv["preferred_number"], drv["fallback_number"]
    plan.update(number=own, number_kind="own", ask_number=None, new_fallback=None)
    held = _number_holders(db, sid, own, span, skip=(wrong, right)) if own is not None else []
    if held:
        fb_held = _number_holders(db, sid, fb, span, skip=(wrong, right)) if fb is not None else []
        why = "%s own number, %d, is carried by %s in those rounds" % (possessive(R), own, " and ".join(held))
        if fallback is not None:
            taken = _number_holders(db, sid, fallback, span, skip=(wrong, right))
            if taken:
                plan["blockers"].append("Number %d is carried by %s in those rounds too: give another."
                                        % (fallback, " and ".join(taken)))
            plan.update(number=fallback, number_kind="given", new_fallback=fallback)
            plan["notes"].append("%s, so %s carries %d, kept as %s fallback number." % (why, R, fallback, possessive(R)))
        elif fb is not None and not fb_held:
            plan.update(number=fb, number_kind="fallback")
            plan["notes"].append("%s, so %s carries their fallback number, %d." % (why, R, fb))
        else:
            plan["number"] = None
            plan["ask_number"] = {"why": why + (", and the fallback, %d, by %s" % (fb, " and ".join(fb_held))
                                                if fb is not None else "")}

    def numbered(c):
        if plan["ask_number"]:
            return ", with the number you give below"
        n = plan["number"]
        if n is None or n == c["race_number"]:
            return ""
        if plan["number_kind"] == "given":
            return ", with number %s" % n
        return ", with %s %s number, %s" % (possessive(R), plan["number_kind"], n)
    s0, sN = (rounds[0], rounds[-1]) if rounds else (1, _NO_END)
    for c in db.execute("SELECT * FROM contract WHERE driver_id = ? AND team_entry_id = ? "
                        "ORDER BY COALESCE(first_round, 0), id", (wrong, te_id)):
        ef, el = c["first_round"] or s0, c["last_round"] if c["last_round"] is not None else sN
        if whole or (ef >= first and el <= last):
            plan["contracts"].append({"op": "move", "c": dict(c), "words": "%s contract (%s) becomes %s%s"
                                      % (possessive(W), rounds_words(c["first_round"], c["last_round"]),
                                         possessive(R), numbered(c))})
            continue
        if el < first or ef > last:
            continue
        keep = []
        if ef < first:
            keep.append((c["first_round"], first - 1))
        if el > last:
            keep.append((last + 1, c["last_round"]))
        rf = c["first_round"] if c["first_round"] is not None and c["first_round"] >= first else (
            None if c["first_round"] is None and first <= s0 else first)
        rl = c["last_round"] if c["last_round"] is not None and c["last_round"] <= last else (
            None if c["last_round"] is None and last >= sN else last)
        plan["contracts"].append({"op": "split", "c": dict(c), "keep": keep, "right": (rf, rl),
                                  "words": "%s contract (%s) is split: %s keeps %s, %s takes %s%s" % (
                                      possessive(W), rounds_words(c["first_round"], c["last_round"]), W,
                                      " and ".join(rounds_words(a, b) for a, b in keep),
                                      R, rounds_words(rf, rl), numbered(c))})
    if _team_clash(db, right, te_id, *span):
        plan["blockers"].append("%s is already signed to %s in those rounds." % (R, te["team_name"]))
    if not plan["results"] and not plan["contracts"]:
        plan["blockers"].append("%s has no result and no contract with %s %s: there is nothing to replace."
                                % (W, te["team_name"], "this season" if whole else "in those rounds"))
    for c in db.execute("""SELECT te.team_name, c.first_round, c.last_round FROM contract c
                           JOIN team_entry te ON te.id = c.team_entry_id
                           WHERE c.driver_id = ? AND te.season_id = ? AND te.id != ?""", (right, sid, te_id)):
        if rounds_overlap(span[0], span[1], c["first_round"], c["last_round"]):
            plan["notes"].append("%s is also signed to %s %s, so the results screen lists them for both "
                                 "teams in those rounds." % (R, c["team_name"], rounds_words(c["first_round"], c["last_round"])))

    # A circuit's lap record set in those rounds: held by the wrong driver,
    # dated in the season's years, at a circuit where the moved rounds ran.
    years = [r[0] for r in db.execute("SELECT year_number FROM year WHERE id IN (?, ?)",
                                      (te["year_id"], te["end_year_id"] or te["year_id"]))]
    lo, hi = (min(years), max(years)) if years else (None, None)
    there = {r["circuit_id"] for r in plan["results"]}
    for c in db.execute("""SELECT c.id, c.name, c.lap_record_time, y.year_number, c.lap_record_quarter
                           FROM circuit c LEFT JOIN year y ON y.id = c.lap_record_year_id
                           WHERE c.lap_record_driver_id = ?""", (wrong,)):
        if c["id"] in there and c["year_number"] is not None and lo is not None and lo <= c["year_number"] <= hi:
            plan["laps"].append(dict(c, year=year_label(c["year_number"])))
        elif c["id"] in there and c["year_number"] is None:
            plan["notes"].append("%s holds the lap record at %s, but the record is not dated in this "
                                 "season, so it stays with %s." % (W, c["name"], W))

    # The season's recorded figures (Sam's own records): the whole season only.
    if whole:
        for f in db.execute("""SELECT * FROM recorded_figure WHERE subject = 'driver'
                               AND subject_id = ? AND season_id = ?""", (wrong, sid)):
            plan["figures"].append(dict(f))
            if db.execute("""SELECT 1 FROM recorded_figure WHERE subject = 'driver' AND subject_id = ?
                             AND season_id = ? AND figure = ? AND source = ?""",
                          (right, sid, f["figure"], f["source"])).fetchone():
                plan["blockers"].append("%s already has a recorded %s for this season." % (R, f["figure"].replace("_", " ")))
    elif db.execute("SELECT 1 FROM recorded_figure WHERE subject = 'driver' AND subject_id = ? "
                    "AND season_id = ?", (wrong, sid)).fetchone():
        plan["notes"].append("%s recorded figures for the season stay: they are moved only when the "
                             "whole season is replaced." % possessive(W))

    # The posts of the season that name the wrong driver, before and after.
    for n in db.execute("""SELECT n.id, n.description, y.year_number, ch.name AS paper
                           FROM news_log n LEFT JOIN year y ON y.id = n.year_id
                           LEFT JOIN news_channel ch ON ch.id = n.channel_id
                           WHERE n.season_id = ? ORDER BY n.id""", (sid,)):
        parts, found = fw_data._segments(n["description"] or "")
        if ("driver", wrong) not in found:
            continue
        swapped = swap_name(parts, wrong, R)
        plan["posts"].append({"id": n["id"], "before": n["description"],
                              "after": "".join(x["t"] for x in swapped), "after_parts": swapped,
                              "parts": parts, "year": year_label(n["year_number"]) if n["year_number"] else None,
                              "paper": n["paper"]})
    return plan


def _replace_core(db, plan, posts):
    """Make the replacement `plan` describes, with the posts whose ids are
    in `posts`. Writes, does not commit. Returns the record: every value it
    changed as it was and as it was left, for the undo."""
    right = plan["right"]
    rec = {"results": [], "contracts": {"moved": [], "deleted": [], "inserted": []},
           "laps": [], "figures": [], "posts": []}
    for r in plan["results"]:
        db.execute("UPDATE race_result SET driver_id = ? WHERE id = ?", (right, r["id"]))
        rec["results"].append(r["id"])
    cols = ("driver_id", "team_entry_id", "role", "priority_order", "salary", "duration_years",
            "race_number", "is_seed", "first_round", "last_round")

    def insert(row, **over):
        vals = dict((k, row[k]) for k in cols)
        vals.update(over)
        cur = db.execute("INSERT INTO contract (%s) VALUES (%s)" % (", ".join(cols), ", ".join("?" * len(cols))),
                         [vals[k] for k in cols])
        rec["contracts"]["inserted"].append(cur.lastrowid)

    own = plan.get("number")
    for a in plan["contracts"]:
        c = a["c"]
        number = own if own is not None else c["race_number"]
        if a["op"] == "move":
            db.execute("UPDATE contract SET driver_id = ?, race_number = ? WHERE id = ?",
                       (right, number, c["id"]))
            rec["contracts"]["moved"].append([c["id"], c["race_number"]])
            continue
        db.execute("DELETE FROM contract WHERE id = ?", (c["id"],))
        rec["contracts"]["deleted"].append(c)
        for f, l in a["keep"]:
            insert(c, first_round=f, last_round=l)
        insert(c, driver_id=right, first_round=a["right"][0], last_round=a["right"][1],
               race_number=number)
    if plan.get("new_fallback") is not None:
        was = db.execute("SELECT fallback_number FROM driver WHERE id = ?", (right,)).fetchone()[0]
        db.execute("UPDATE driver SET fallback_number = ? WHERE id = ?", (plan["new_fallback"], right))
        rec["fallback"] = [was, plan["new_fallback"]]
    for c in plan["laps"]:
        db.execute("UPDATE circuit SET lap_record_driver_id = ? WHERE id = ?", (right, c["id"]))
        rec["laps"].append(c["id"])
    for f in plan["figures"]:
        db.execute("UPDATE recorded_figure SET subject_id = ? WHERE id = ?", (right, f["id"]))
        rec["figures"].append(f["id"])
    for p in plan["posts"]:
        if p["id"] in posts:
            db.execute("UPDATE news_log SET description = ? WHERE id = ?", (p["after"], p["id"]))
            rec["posts"].append([p["id"], p["before"], p["after"]])
    recompute_totals()
    return rec


def _replacement_effect(db, plan):
    """What the replacement does to the season's table, its titles and the
    two drivers' licences: the routine run inside a savepoint, read, and
    taken back (as season_end_preview)."""
    sid, who = plan["sid"], (plan["wrong"], plan["right"])

    def state():
        invalidate_standings()
        g.pop("season_titles", None)
        table = {d["id"]: d for d in compute_standings(sid)[0]}
        lic = {r["id"]: r["total_slp"] for r in db.execute(
            "SELECT id, total_slp FROM driver WHERE id IN (?, ?)", who)}
        won = season_titles().get(sid) or {}
        return {"table": {d: (table[d]["points"], table[d]["rank"]) if d in table else (None, None) for d in who},
                "licence": lic, "wdc": won.get("wdc")}

    before = state()
    seats = _replace_seats(plan)
    stood = _stood_in(db, seats)
    db.execute("SAVEPOINT replace_preview")
    try:
        _replace_core(db, plan, {p["id"] for p in plan["posts"]})
        after = state()
        stands_in = [{"name": n, "regular": r, "rounds": w} for _i, n, r, w in _new_stand_ins(db, seats, stood)]
    finally:
        db.execute("ROLLBACK TO replace_preview")
        db.execute("RELEASE replace_preview")
        invalidate_standings()
        g.pop("season_titles", None)
    names = {plan["wrong"]: plan["wrong_name"], plan["right"]: plan["right_name"]}
    rows = [{"name": names[d], "points": (before["table"][d][0], after["table"][d][0]),
             "rank": (before["table"][d][1], after["table"][d][1]),
             "licence": (before["licence"].get(d), after["licence"].get(d))} for d in who]
    champ = None
    if before["wdc"] != after["wdc"]:
        champ = [db.execute("SELECT full_name FROM driver WHERE id = ?", (x,)).fetchone() if x else None
                 for x in (before["wdc"], after["wdc"])]
        champ = [c["full_name"] if c else "nobody" for c in champ]
    return {"rows": rows, "champion": champ, "stands_in": stands_in}


def _replace_seats(plan):
    """The seats a replacement changes: [(team entry, seat)]."""
    return [(plan["te"]["id"], a["c"]["priority_order"]) for a in plan["contracts"]]


def _replace_args(src):
    """(wrong, right, whole, first, last) from a query string or a form."""
    scope = src.get("scope")
    return (src.get("wrong", type=int), src.get("right", type=int),
            None if scope not in ("season", "rounds") else scope == "season",
            src.get("first", type=int), src.get("last", type=int))


@app.route("/race-control/replace/<int:te_id>")
def replace_driver(te_id):
    """Replace a driver entered by mistake on one team's season (PLAN.md
    4.13): choose the wrong driver and the right one, for the whole season
    or for chosen rounds; the preview lists every row that changes."""
    db = get_flask_db()
    te = db.execute("SELECT * FROM team_entry WHERE id = ?", (te_id,)).fetchone()
    if te is None:
        abort(404)
    sid = te["season_id"]
    wrong, right, whole, first, last = _replace_args(request.args)
    plan = effect = None
    if wrong and right and whole is not None:
        plan = replacement_plan(db, te_id, wrong, right, first, last, whole)
        if plan and not plan["blockers"]:
            effect = _replacement_effect(db, plan)
    entered = db.execute("""
        SELECT DISTINCT d.id, d.full_name FROM driver d WHERE d.id IN (
            SELECT driver_id FROM contract WHERE team_entry_id = ?
            UNION SELECT driver_id FROM race_result WHERE team_entry_id = ?)
        ORDER BY d.full_name COLLATE NOCASE""", (te_id, te_id)).fetchall()
    made = db.execute("""
        SELECT r.*, w.full_name AS wrong_name, g.full_name AS right_name, te.team_name
        FROM driver_replacement r JOIN team_entry te ON te.id = r.team_entry_id
        LEFT JOIN driver w ON w.id = r.wrong_id LEFT JOIN driver g ON g.id = r.right_id
        WHERE r.season_id = ? ORDER BY r.id DESC""", (sid,)).fetchall()
    slug, n = season_address(sid)
    return render_template(
        "fw_ws_replace.html", te=te, season=_season_brief(db, sid), slug=slug, n=n,
        entered=entered, everyone=db.execute("SELECT id, full_name FROM driver ORDER BY full_name COLLATE NOCASE").fetchall(),
        rounds=season_round_numbers(db, sid), wrong=wrong, right=right, whole=whole,
        first=first, last=last, plan=plan, effect=effect, made=made,
        rounds_words=rounds_words)


@app.route("/race-control/replace/<int:te_id>", methods=["POST"])
def apply_replacement(te_id):
    """Make the replacement the preview showed: snapshot, apply, record.
    The plan is built again here rather than trusted from the form."""
    db = get_flask_db()
    wrong, right, whole, first, last = _replace_args(request.form)
    if whole is None:
        flash("Choose the whole season or the rounds. Nothing was changed.", "warn")
        return redirect(url_for("replace_driver", te_id=te_id))
    plan = replacement_plan(db, te_id, wrong, right, first, last, whole,
                            fallback=request.form.get("fallback", type=int))
    if plan is None:
        abort(404)
    back = url_for("replace_driver", te_id=te_id, wrong=wrong, right=right,
                   scope="season" if whole else "rounds", first=first, last=last)
    if plan["blockers"]:
        flash("Nothing was changed: %s" % " ".join(plan["blockers"]), "warn")
        return redirect(back)
    if plan["ask_number"]:
        flash("Nothing was changed: %s. Give %s a fallback number." % (plan["ask_number"]["why"], plan["right_name"]),
              "warn")
        return redirect(back)
    posts = set(request.form.getlist("post", type=int))
    slug, n = season_address(plan["sid"])
    snap = snapshot_database(label="before-replacing-%s-with-%s-%s-season-%s" % (
        plan["wrong_name"], plan["right_name"], slug, n))
    seats = _replace_seats(plan)
    stood = _stood_in(db, seats)
    rec = _replace_core(db, plan, posts)
    db.execute(
        "INSERT INTO driver_replacement (season_id, team_entry_id, wrong_id, right_id, first_round, "
        "last_round, made_at, record, snapshot) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (plan["sid"], te_id, wrong, right, plan["first"], plan["last"],
         datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), json.dumps(rec),
         os.path.basename(snap) if snap else None))
    db.commit()
    invalidate_standings()
    flash("Replaced %s with %s at %s, %s: %s, %s%s%s%s. Totals, titles and licence points are recounted."
          % (plan["wrong_name"], plan["right_name"], plan["te"]["team_name"],
             rounds_words(plan["first"], plan["last"]),
             _count(len(rec["results"]), "result"),
             _count(len(rec["contracts"]["moved"]) + len(rec["contracts"]["deleted"]), "contract"),
             ", " + _count(len(rec["laps"]), "lap record") if rec["laps"] else "",
             ", " + _count(len(rec["figures"]), "recorded figure") if rec["figures"] else "",
             ", " + _count(len(rec["posts"]), "post") if rec["posts"] else ""), "ok")
    # The right driver standing in between the wrong one's rounds is marked,
    # after the record: the undo takes the contract it made away whole.
    _mark_stand_ins(db, seats, stood)
    return redirect(url_for("replace_driver", te_id=te_id) + "#made")


def _count(n, word):
    return "%d %s%s" % (n, word, "" if n == 1 else "s")


@app.route("/race-control/replace/<int:rid>/undo", methods=["POST"])
def undo_replacement(rid):
    """Put back what one replacement changed: each value still as the
    replacement left it. A value changed since is left as it is, and named."""
    db = get_flask_db()
    r = db.execute("SELECT * FROM driver_replacement WHERE id = ?", (rid,)).fetchone()
    if r is None:
        abort(404)
    back = url_for("replace_driver", te_id=r["team_entry_id"]) + "#made"
    if r["undone_at"]:
        flash("That replacement was already undone. Nothing was changed.", "warn")
        return redirect(back)
    rec = json.loads(r["record"])
    wrong, right, te_id = r["wrong_id"], r["right_id"], r["team_entry_id"]
    snapshot_database(label="before-undoing-replacement-%d" % rid)
    left = []
    for i in rec["results"]:
        row = db.execute("SELECT driver_id, team_entry_id FROM race_result WHERE id = ?", (i,)).fetchone()
        if row and row["driver_id"] == right and row["team_entry_id"] == te_id:
            db.execute("UPDATE race_result SET driver_id = ? WHERE id = ?", (wrong, i))
        else:
            left.append("a result changed since")
    for i, number in rec["contracts"]["moved"]:
        row = db.execute("SELECT driver_id FROM contract WHERE id = ?", (i,)).fetchone()
        if row and row["driver_id"] == right:
            db.execute("UPDATE contract SET driver_id = ?, race_number = ? WHERE id = ?", (wrong, number, i))
        else:
            left.append("a contract changed since")
    for i in rec["contracts"]["inserted"]:
        db.execute("DELETE FROM contract WHERE id = ?", (i,))
    for c in rec["contracts"]["deleted"]:
        if db.execute("SELECT 1 FROM contract WHERE id = ?", (c["id"],)).fetchone():
            left.append("a contract whose place is taken")
            continue
        keys = [k for k in c if k in ("id", "driver_id", "team_entry_id", "role", "priority_order", "salary",
                                      "duration_years", "race_number", "is_seed", "first_round", "last_round")]
        db.execute("INSERT INTO contract (%s) VALUES (%s)" % (", ".join(keys), ", ".join("?" * len(keys))),
                   [c[k] for k in keys])
    if rec.get("fallback"):
        was, given = rec["fallback"]
        if db.execute("SELECT 1 FROM driver WHERE id = ? AND fallback_number = ?", (right, given)).fetchone():
            db.execute("UPDATE driver SET fallback_number = ? WHERE id = ?", (was, right))
        else:
            left.append("a fallback number changed since")
    for i in rec["laps"]:
        if db.execute("SELECT 1 FROM circuit WHERE id = ? AND lap_record_driver_id = ?", (i, right)).fetchone():
            db.execute("UPDATE circuit SET lap_record_driver_id = ? WHERE id = ?", (wrong, i))
        else:
            left.append("a lap record changed since")
    for i in rec["figures"]:
        if db.execute("SELECT 1 FROM recorded_figure WHERE id = ? AND subject_id = ?", (i, right)).fetchone():
            db.execute("UPDATE recorded_figure SET subject_id = ? WHERE id = ?", (wrong, i))
        else:
            left.append("a recorded figure changed since")
    for i, before, after in rec["posts"]:
        if db.execute("SELECT 1 FROM news_log WHERE id = ? AND description = ?", (i, after)).fetchone():
            db.execute("UPDATE news_log SET description = ? WHERE id = ?", (before, i))
        else:
            left.append("a post edited since")
    db.execute("UPDATE driver_replacement SET undone_at = ? WHERE id = ?",
               (datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), rid))
    recompute_totals()
    db.commit()
    invalidate_standings()
    if left:
        flash("Undone, except what changed after it: %s. Those were left as they are."
              % ", ".join(sorted(set(left))), "warn")
    else:
        flash("Undone: every value the replacement changed is as it was, and the totals are recounted.", "ok")
    return redirect(back)


@app.route("/contracts/<int:cid>/edit", methods=["GET", "POST"])
@app.route("/race-control/contracts/<int:cid>/edit", methods=["GET", "POST"])
def edit_contract(cid):
    db = get_flask_db()
    if request.method == "POST":
        role, is_reserve, priority_order, race_number = _contract_form_fields()
        if not is_reserve and priority_order not in (1, 2):
            flash("Seat priority (1 or 2) is required for non-reserve roles.", "warn")
            return redirect(url_for("edit_contract", cid=cid))
        was = db.execute("""SELECT c.*, d.full_name, te.team_name FROM contract c
                            JOIN driver d ON d.id = c.driver_id JOIN team_entry te ON te.id = c.team_entry_id
                            WHERE c.id = ?""", (cid,)).fetchone()
        if was is None:
            flash("Contract not found.", "alert")
            return redirect(url_for("list_contracts"))
        # The rounds it covers (3.0 stage 7). A form that does not carry
        # them leaves them as they are.
        first, last = was["first_round"], was["last_round"]
        if "first_round" in request.form:
            first = request.form.get("first_round", type=int)
        if "last_round" in request.form:
            last = request.form.get("last_round", type=int)
        if first is not None and last is not None and first > last:
            flash("The first round comes before the last: nothing was saved.", "warn")
            return redirect(url_for("edit_contract", cid=cid, back=local_path(request.form.get("back"))))
        left = _uncovered(db, was["driver_id"], was["team_entry_id"], first, last)
        if left:
            flash("Nothing was saved: %s raced %s for %s, so the contract has to cover %s."
                  % (was["full_name"], _rounds_list(left), was["team_name"],
                     "it" if len(left) == 1 else "them"), "warn")
            return redirect(url_for("edit_contract", cid=cid, back=local_path(request.form.get("back"))))
        marked = []
        held = _seat_clash(db, was["team_entry_id"], priority_order, first, last, skip=(cid,))
        if held:
            flash("Priority conflict: that priority is already assigned for this season entry "
                  "(%s, %s)." % (held[0]["full_name"], rounds_words(held[0]["first_round"], held[0]["last_round"])),
                  "warn")
        elif _team_clash(db, was["driver_id"], was["team_entry_id"], first, last, skip=(cid,)):
            flash("Nothing was saved: %s has another contract with %s in those rounds."
                  % (was["full_name"], was["team_name"]), "warn")
        else:
            seats = [(was["team_entry_id"], was["priority_order"]), (was["team_entry_id"], priority_order)]
            before = _stood_in(db, seats)
            db.execute(
                "UPDATE contract SET role=?, priority_order=?, salary=?, "
                "duration_years=?, race_number=?, first_round=?, last_round=? WHERE id=?",
                (
                    role,
                    priority_order,
                    request.form.get("salary", 0, type=float),
                    request.form.get("duration_years", 1, type=int),
                    race_number,
                    first,
                    last,
                    cid,
                ),
            )
            db.commit()
            flash("Contract updated.", "ok")
            # A role chosen on this form is the user's: the app marks only the others.
            marked = _mark_stand_ins(db, seats, before, skip=(cid,) if role != was["role"] else ())
        # Back to where it was opened (the Driver market), else to the
        # market on the team's card.
        te = db.execute("SELECT team_entry_id FROM contract WHERE id = ?", (cid,)).fetchone()
        return redirect(_with_marked(local_path(request.form.get("back"))
                        or url_for("list_contracts", team_entry_id=te["team_entry_id"] if te else None),
                        marked))
    row = db.execute("""
        SELECT contract.*, driver.full_name AS driver_name, te.team_name
        FROM contract
        JOIN driver ON contract.driver_id = driver.id
        JOIN team_entry te ON contract.team_entry_id = te.id
        WHERE contract.id = ?
    """, (cid,)).fetchone()
    if row is None:
        flash("Contract not found.", "alert")
        return redirect(url_for("list_contracts"))
    te = db.execute("SELECT season_id FROM team_entry WHERE id = ?", (row["team_entry_id"],)).fetchone()
    return render_template("fw_ws_contract.html", contract=row,
                           back=local_path(request.args.get("back")),
                           rounds=season_round_numbers(db, te["season_id"]) if te else [],
                           raced=_raced_rounds(db, row["driver_id"], row["team_entry_id"]))


@app.route("/contracts/<int:cid>/delete", methods=["POST"])
@app.route("/race-control/contracts/<int:cid>/delete", methods=["POST"])
def delete_contract(cid):
    db = get_flask_db()
    te = db.execute("""SELECT c.team_entry_id, c.driver_id, d.full_name, t.team_name FROM contract c
                       JOIN driver d ON d.id = c.driver_id JOIN team_entry t ON t.id = c.team_entry_id
                       WHERE c.id = ?""", (cid,)).fetchone()
    raced = _raced_for(db, te["driver_id"], te["team_entry_id"]) if te else 0
    if raced:
        flash(_stays_words(te["full_name"], raced, te["team_name"]), "warn")
        return redirect(url_for("edit_contract", cid=cid))
    return _safe_delete("contract", "id", cid, "list_contracts",
                        team_entry_id=te["team_entry_id"] if te else None)


# ===========================================================================
#  RACES
# ===========================================================================

@app.route("/races")
@app.route("/race-control/rounds")
def list_races():
    db = get_flask_db()
    # Arriving from a season keeps that season: the whole point of the
    # button there is "the rounds of THIS season", and dropping the
    # customer into every round ever run is not that.
    only = request.args.get("season_id", type=int)
    if only is None:
        # One season at a time. Unscoped, this page drew all 560 rounds
        # and 6,698 results: 4.4 MB, 52,000 elements, 300,000 pixels tall -
        # and it was where the app sent you when a season had no calendar.
        # It opens on the season that is running, else the latest one;
        # the switcher on the page reaches every other.
        latest = db.execute("""
            SELECT season.id FROM season JOIN year ON year.id = season.year_id
            ORDER BY season.is_completed, year.year_number DESC, season.id DESC
            LIMIT 1""").fetchone()
        if latest is not None:
            return redirect(url_for("list_races", season_id=latest["id"]))
    rows = db.execute("""
        SELECT race.*, circuit.name AS circuit_name,
               season.season_number, year.name AS year_name,
               championship.name AS champ_name, season.id AS season_id
        FROM race
        JOIN circuit      ON race.circuit_id  = circuit.id
        JOIN season       ON race.season_id   = season.id
        JOIN year        ON season.year_id  = year.id
        JOIN era          ON season.era_id    = era.id
        JOIN championship ON era.championship_id = championship.id
        WHERE (? IS NULL OR season.id = ?)
        ORDER BY championship.name, season.season_number, race.round_number
    """, (only, only)).fetchall()
    scope = db.execute("""
        SELECT season.id, season.season_number, championship.name AS champ_name
        FROM season JOIN era ON era.id = season.era_id
        JOIN championship ON championship.id = era.championship_id
        WHERE season.id = ?""", (only,)).fetchone() if only else None
    circuits = db.execute("SELECT id, name FROM circuit ORDER BY name").fetchall()
    seasons = db.execute("""
        SELECT season.id, season.season_number, year.name AS year_name,
               championship.name AS champ_name
        FROM season
        JOIN year ON season.year_id = year.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        WHERE season.is_completed = 0
        ORDER BY year.year_number DESC
    """).fetchall()
    results_by_race = {}
    for r in db.execute("""
        SELECT rr.*, driver.full_name AS driver_name, te.team_name, te.color_primary
        FROM race_result rr
        JOIN race ON race.id = rr.race_id
        JOIN driver ON rr.driver_id = driver.id
        JOIN team_entry te ON rr.team_entry_id = te.id
        WHERE (? IS NULL OR race.season_id = ?)
        ORDER BY (rr.finish_position IS NULL), rr.finish_position
    """, (only, only)).fetchall():
        results_by_race.setdefault(r["race_id"], []).append(r)
    every_season = db.execute("""
        SELECT season.id, season.season_number, season.is_completed,
               championship.name AS champ_name
        FROM season JOIN era ON era.id = season.era_id
        JOIN championship ON championship.id = era.championship_id
        ORDER BY championship.tier, championship.name, season.season_number DESC
    """).fetchall()
    return render_template("fw_ws_rounds.html", races=rows, circuits=circuits, scope=scope,
                           seasons=seasons, results_by_race=results_by_race,
                           every_season=every_season)


@app.route("/races/add", methods=["POST"])
@app.route("/race-control/rounds/add", methods=["POST"])
def add_race():
    season_id = request.form.get("season_id", type=int)
    circuit_id = request.form.get("circuit_id", type=int)
    round_number = request.form.get("round_number", type=int)
    if not season_id or not circuit_id or round_number is None:
        flash("Season, circuit, and round number are required.", "warn")
        return redirect(url_for("list_races", season_id=season_id))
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
        flash(f"Race round {round_number} added.", "ok")
    except sqlite3.IntegrityError:
        flash(f"Round {round_number} already exists in this season.", "warn")
    # The scope is the filter the customer arrived with; dropping it
    # reloads every round ever run and makes them pick the season again.
    return redirect(url_for("list_races", season_id=season_id))


@app.route("/races/<int:rid>/edit", methods=["GET", "POST"])
@app.route("/race-control/rounds/<int:rid>/edit", methods=["GET", "POST"])
def edit_race(rid):
    db = get_flask_db()
    # Read it before the write: the season is where the customer came
    # from, and the redirects below must land back in that scope.
    owner = db.execute("SELECT season_id FROM race WHERE id = ?", (rid,)).fetchone()
    scope = owner["season_id"] if owner else None
    if request.method == "POST":
        try:
            db.execute(
                "UPDATE race SET circuit_id=?, round_number=?, laps_count=?, "
                "weather_tag=?, time_of_day=? WHERE id=?",
                (
                    request.form.get("circuit_id", type=int),
                    request.form.get("round_number", type=int),
                    request.form.get("laps_count", type=int),
                    *_keep_conditions(db.execute(
                        "SELECT weather_tag, time_of_day FROM race WHERE id = ?", (rid,)).fetchone()),
                    rid,
                ),
            )
            db.commit()
            flash("Race updated.", "ok")
        except sqlite3.IntegrityError:
            flash("Round number conflict in this season.", "warn")
        return redirect(url_for("list_races", season_id=scope))
    row = db.execute("SELECT * FROM race WHERE id = ?", (rid,)).fetchone()
    if row is None:
        flash("Race not found.", "alert")
        return redirect(url_for("list_races"))
    circuits = db.execute("SELECT id, name FROM circuit ORDER BY name").fetchall()
    return render_template("fw_ws_round.html", race=row, circuits=circuits)


@app.route("/races/<int:rid>/delete", methods=["POST"])
@app.route("/race-control/rounds/<int:rid>/delete", methods=["POST"])
def delete_race(rid):
    owner = get_flask_db().execute(
        "SELECT season_id FROM race WHERE id = ?", (rid,)).fetchone()
    return _safe_delete("race", "id", rid, "list_races",
                        season_id=owner["season_id"] if owner else None)


# ===========================================================================
#  RESULTS - entered against the season they belong to
# ===========================================================================
# There is no /results any more. It listed every result in the database,
# which is not a thing anybody wanted to read, and carried the entry grid
# for one race as a sidecar. The grid is the only part that was doing
# work, so it lives at the season now: the rounds are a rail, the round's
# own conditions are edited beside its results, and saving offers the
# next round rather than sending you back through a list.

@app.route("/<champ>/season<int:n>/results")
@app.route("/race-control/seasons/<champ>/<int:n>/results")
def season_results(champ, n):
    sid = season_by_address(champ, n)
    if sid is None:
        abort(404)
    db = get_flask_db()
    season = db.execute("""
        SELECT season.*, era.name AS era_name, championship.name AS champ_name,
               championship.id AS champ_id, championship.tier AS champ_tier,
               championship.accent_color AS champ_accent,
               era.track_qualifying, era.track_poles
        FROM season
        JOIN era ON era.id = season.era_id
        JOIN championship ON championship.id = era.championship_id
        WHERE season.id = ?
    """, (sid,)).fetchone()

    rounds = db.execute("""
        SELECT race.id, race.round_number, race.laps_count, race.weather_tag,
               race.time_of_day, race.circuit_id, race.is_cancelled, race.dead_heat,
               circuit.name AS circuit_name, circuit.gp_tag,
               (SELECT COUNT(*) FROM race_result rr WHERE rr.race_id = race.id) AS filled
        FROM race JOIN circuit ON circuit.id = race.circuit_id
        WHERE race.season_id = ? ORDER BY race.round_number
    """, (sid,)).fetchall()

    # Open on the round asked for; otherwise the first one with nothing
    # recorded, which is the one the customer came here to fill in.
    want = request.args.get("race_id", type=int)
    ids = [r["id"] for r in rounds]
    if want not in ids:
        want = next((r["id"] for r in rounds if not r["filled"] and not r["is_cancelled"]),
                    ids[0] if ids else None)
    race = next((r for r in rounds if r["id"] == want), None)

    grid, next_round = [], None
    if race is not None:
        i = ids.index(race["id"])
        next_round = rounds[i + 1] if i < len(rounds) - 1 else None
        # By driver AND season entry: a row of the grid is a contract, and
        # only a contract that covers this round (3.0 stage 7), or holds a
        # result in it, is a row.
        existing = {(r["driver_id"], r["team_entry_id"]): r for r in db.execute(
            "SELECT * FROM race_result WHERE race_id = ?", (race["id"],))}
        for c in round_contracts(db, sid, race["round_number"], existing):
            grid.append({"c": c, "r": existing.get((c["driver_id"], c["team_entry_id"]))})

    circuits = db.execute(
        "SELECT id, name, gp_tag FROM circuit ORDER BY name COLLATE NOCASE").fetchall()
    return render_template("fw_ws_results.html", season=season, rounds=rounds,
                           race=race, grid=grid, next_round=next_round,
                           cars=cars_per_team(sid),
                           circuits=circuits, penalties=penalty_kinds(),
                           threshold=penalty_threshold(sid),
                           tally=season_penalty_tally(sid),
                           scoring=season_scoring(sid),
                           scheme=points_scheme(sid),
                           problems=round_problems(db, race["id"]) if race else [])


def round_contracts(db, sid, round_number, existing=None):
    """The contracts the results screen lists for one round (3.0 stage 7,
    PLAN.md 4.13): those whose rounds cover it, in team and seat order, and
    any other that already holds a result in it, so no result is ever
    hidden. `existing` is the round's results by (driver, season entry)."""
    existing = existing or {}
    rows = db.execute("""
            SELECT c.id AS contract_id, c.driver_id, c.team_entry_id,
                   c.priority_order, c.first_round, c.last_round,
                   COALESCE(c.race_number, d.preferred_number) AS number,
                   d.full_name AS driver_name,
                   te.team_name, te.entry_name, te.color_primary
            FROM contract c
            JOIN driver d ON d.id = c.driver_id
            JOIN team_entry te ON te.id = c.team_entry_id
            WHERE te.season_id = ?
            ORDER BY te.team_name, (c.priority_order IS NULL), c.priority_order, c.first_round
        """, (sid,)).fetchall()
    keep = {c["contract_id"] for c in rows if covers(c["first_round"], c["last_round"], round_number)}
    seen = {(c["driver_id"], c["team_entry_id"]) for c in rows if c["contract_id"] in keep}
    for c in rows:
        key = (c["driver_id"], c["team_entry_id"])
        if key in existing and key not in seen:
            keep.add(c["contract_id"])
            seen.add(key)
    return [c for c in rows if c["contract_id"] in keep]


def _row_touched(form, cid):
    """Whether a row of the results screen comes back with a result in it:
    a place, a status, or a penalty. The save keeps such a row and deletes
    the rest (save_season_results)."""
    status = (form.get("status_%d" % cid) or "").strip()
    return (form.get("pos_%d" % cid, type=int) is not None or (status and status != "-")
            or bool((form.get("pen_%d" % cid) or "").strip())
            or form.get("penkind_%d" % cid, type=int) is not None
            or bool(form.get("penpts_%d" % cid, type=int)))


def round_problems(db, race_id):
    """What looks wrong in one round's results: [text]. A place two
    drivers share (unless the round is marked a dead heat), no winner,
    and a gap in the places."""
    race = db.execute("SELECT dead_heat FROM race WHERE id = ?", (race_id,)).fetchone()
    rows = db.execute("""
        SELECT rr.finish_position AS pos, d.full_name AS name
        FROM race_result rr JOIN driver d ON d.id = rr.driver_id
        WHERE rr.race_id = ? AND rr.status = 'classified'
          AND rr.finish_position IS NOT NULL
        ORDER BY rr.finish_position, d.full_name""", (race_id,)).fetchall()
    if not rows:
        return []
    out, by_pos = [], {}
    for r in rows:
        by_pos.setdefault(r["pos"], []).append(r["name"])
    shared = {p: names for p, names in by_pos.items() if len(names) > 1}
    if shared and not (race and race["dead_heat"]):
        out.append("%s. If they finished level, tick Dead heat and save; "
                   "otherwise correct one of them." % "; ".join(
                       "place %d is shared by %s" % (p, " and ".join(n))
                       for p, n in sorted(shared.items())))
    if 1 not in by_pos:
        out.append("nobody is first")
    # With a shared place the next one is skipped on purpose (1, 1, 3).
    expect, missing = 1, []
    for p in sorted(by_pos):
        while expect < p:
            missing.append(expect)
            expect += 1
        expect = p + len(by_pos[p])
    missing = [m for m in missing if m != 1]
    if missing:
        out.append("no driver in place %s" % ", ".join(str(m) for m in missing[:6]))
    return out


@app.route("/seasons/<int:sid>/results/save", methods=["POST"])
@app.route("/race-control/seasons/<int:sid>/results/save", methods=["POST"])
def save_season_results(sid):
    """Save one round: its conditions and its whole result grid, together.

    A row that comes back empty was emptied on purpose - the grid prefills
    whatever is recorded - so it is deleted rather than skipped. Skipping
    it left the old result in the standings while the customer believed
    it was gone.

    A row is one CONTRACT: a driver in one season entry. Results are found
    by driver and entry together. They used to be found by driver alone,
    so a driver with a second contract that season showed one result on
    both rows, and saving the round untouched moved a win to the other
    team.
    """
    db = get_flask_db()
    race_id = request.form.get("race_id", type=int)
    race = db.execute("SELECT * FROM race WHERE id = ? AND season_id = ?",
                      (race_id, sid)).fetchone()
    if race is None:
        abort(404)

    existing = {(r["driver_id"], r["team_entry_id"]): r for r in db.execute(
        "SELECT * FROM race_result WHERE race_id = ?", (race_id,))}
    contracts = round_contracts(db, sid, race["round_number"], existing)

    # Cars per team (3.0 stage 7, PLAN.md 4.13): a round where a team would
    # have more drivers than the season's rule allows is refused whole,
    # before anything is written, and the screen says why.
    limit, per_team = cars_per_team(sid), {}
    listed = set()
    for c in contracts:
        listed.add((c["driver_id"], c["team_entry_id"]))
        if _row_touched(request.form, c["contract_id"]):
            per_team.setdefault(c["team_entry_id"], []).append(c["driver_name"])
    for (did, te_id), r in existing.items():
        if (did, te_id) not in listed:
            per_team.setdefault(te_id, []).append("a driver with no contract")
    over = {te_id: names for te_id, names in per_team.items() if len(names) > limit}
    if over:
        teams = {r["id"]: r["team_name"] for r in db.execute(
            "SELECT id, team_name FROM team_entry WHERE season_id = ?", (sid,))}
        db.rollback()
        flash("Nothing was saved: %s, and this season races %d car%s per team (the rule "
              "Cars per team). Clear a driver, or change the rule for the season." % (
                  "; ".join("%s has %d drivers in round %d (%s)" % (
                      teams.get(te_id, "a team"), len(names), race["round_number"], ", ".join(names))
                            for te_id, names in sorted(over.items(), key=lambda x: teams.get(x[0], ""))),
                  limit, "" if limit == 1 else "s"), "warn")
        slug, n = season_address(sid)
        return redirect(url_for("season_results", champ=slug, n=n, race_id=race_id))

    # -- the round's own conditions --
    # Weather and time are written only when a different one was chosen.
    # The boxes open on how the stored text READS ("L. Rain" as Light
    # rain, a time found inside "Clear - Dawn"), so posting them back
    # untouched used to rewrite the text - and file a time nobody typed.
    circuit_id = request.form.get("circuit_id", type=int) or race["circuit_id"]
    weather, when = _keep_conditions(race)
    db.execute(
        "UPDATE race SET circuit_id = ?, laps_count = ?, weather_tag = ?, "
        "time_of_day = ?, dead_heat = ? WHERE id = ?",
        (circuit_id, request.form.get("laps_count", type=int), weather, when,
         1 if request.form.get("dead_heat") else 0, race_id))

    # The fastest lap: a contract's id, or 0 for "nobody" - which is how a
    # lap marked by mistake is taken off again. Absent, it is left alone.
    fl_contract = request.form.get("fastest_lap", type=int)
    if fl_contract is not None:
        db.execute("UPDATE race_result SET fastest_lap = 0 WHERE race_id = ?", (race_id,))

    # The catalogue, read once. A chosen offence sets the points, so the
    # same offence cannot be worth two points in one round and three in
    # the next; the number is then stored on the result, because editing
    # the catalogue later must not rewrite a season already raced.
    kinds = {k["id"]: k for k in db.execute(
        "SELECT id, points FROM penalty_kind")}

    # Where each driver started, when the form asked. An era that tracks
    # qualifying has a box per row; one that tracks poles only has one
    # radio, and the driver it names started first. A season whose era
    # tracks neither posts nothing, and what is stored is left alone.
    pole = request.form.get("pole", type=int)
    asked_start = pole is not None or any(k.startswith("start_") for k in request.form)

    saved = cleared = 0
    twice = []
    for c in contracts:
        cid = c["contract_id"]
        pos = request.form.get("pos_%d" % cid, type=int)
        status = request.form.get("status_%d" % cid, "").strip()
        penalty = request.form.get("pen_%d" % cid, "").strip() or None
        kind_id = request.form.get("penkind_%d" % cid, type=int)
        if kind_id not in kinds:
            kind_id = None
        typed = request.form.get("penpts_%d" % cid, type=int)
        # The typed number wins where it is given - a one-off can differ
        # from the tariff - and the catalogue fills it in otherwise.
        pen_pts = typed if typed is not None else (
            kinds[kind_id]["points"] if kind_id else 0)
        start = request.form.get("start_%d" % cid, type=int)
        if pole is not None:
            start = 1 if pole == cid else None
        # Licence points are not in this test and not in the form: the app
        # works them out. While the box was a field that arrived filled
        # in, emptying a driver's place and status left a ghost - a start
        # with no position, still counted. A starting position does not
        # make a result by itself either: a driver who was on the grid and
        # has no finish and no status has no row to keep it on.
        touched = (pos is not None or (status and status != "-")
                   or penalty is not None or kind_id is not None or pen_pts)
        mine = (race_id, c["driver_id"], c["team_entry_id"])
        if not touched:
            db.execute("DELETE FROM race_result WHERE race_id = ? AND driver_id = ? "
                       "AND team_entry_id = ?", mine)
            cleared += db.execute("SELECT changes()").fetchone()[0]
            continue
        # One result a round for a driver, whichever entry it is under.
        if db.execute("SELECT 1 FROM race_result WHERE race_id = ? AND driver_id = ? "
                      "AND team_entry_id != ?", mine).fetchone():
            twice.append(c["driver_name"])
            continue
        status = status if status and status != "-" else "classified"
        fastest = 1 if fl_contract == cid else 0
        row = db.execute(
            "SELECT id, fastest_lap, start_position FROM race_result WHERE race_id = ? "
            "AND driver_id = ? AND team_entry_id = ?", mine).fetchone()
        if fl_contract is None and row:
            fastest = row["fastest_lap"]
        if not asked_start:
            start = row["start_position"] if row else None
        if row:
            db.execute(
                "UPDATE race_result SET finish_position=?, status=?, fastest_lap=?, "
                "penalty=?, penalty_kind_id=?, penalty_pts=?, start_position=? WHERE id=?",
                (pos, status, fastest, penalty, kind_id, pen_pts, start, row["id"]))
        else:
            db.execute(
                "INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                "finish_position, status, fastest_lap, penalty, penalty_kind_id, "
                "penalty_pts, start_position) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (race_id, c["driver_id"], c["team_entry_id"], pos, status,
                 fastest, penalty, kind_id, pen_pts, start))
        saved += 1
    # Every total that hangs off a result, now - not when the season ends.
    recompute_totals()
    db.commit()

    if twice:
        flash("Not saved for %s: there is already a result in this round under "
              "another team. Clear that one first." % ", ".join(twice), "warn")
    problems = round_problems(db, race_id)
    if problems:
        flash("Round %d was saved, but look at it again: %s." % (
            race["round_number"], "; ".join(problems)), "warn")
    flash("Round %d saved - %d entries recorded%s."
          % (race["round_number"], saved,
             ", %d cleared" % cleared if cleared else ""), "ok")

    slug, n = season_address(sid)
    go = request.form.get("go", "")
    if go == "done":
        return redirect(url_for("season_detail", sid=sid))
    return redirect(url_for("season_results", champ=slug, n=n,
                            race_id=(int(go) if go.isdigit() else None) or race_id))


# ===========================================================================
#  LOANS
# ===========================================================================

@app.route("/loans")
@app.route("/race-control/loans")
def list_loans():
    db = get_flask_db()
    rows = db.execute("""
        SELECT loan.*, te.team_name, te.current_budget,
               season.season_number, championship.name AS champ_name,
               year.name AS taken_year_name
        FROM loan
        JOIN team_entry te ON loan.team_entry_id = te.id
        JOIN season ON te.season_id = season.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        LEFT JOIN year ON loan.taken_year_id = year.id
        ORDER BY loan.is_paid, loan.id DESC
    """).fetchall()
    # Who can borrow now: the entries of seasons still running.
    borrowers = db.execute("""
        SELECT te.id, te.team_name, te.current_budget, season.season_number,
               championship.name AS champ_name
        FROM team_entry te
        JOIN season ON te.season_id = season.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        WHERE season.is_completed = 0
        ORDER BY championship.tier, championship.name, te.team_name COLLATE NOCASE
    """).fetchall()
    return render_template("fw_ws_loans.html", loans=rows, borrowers=borrowers)


@app.route("/loans/grant", methods=["POST"])
@app.route("/race-control/loans/grant", methods=["POST"])
def grant_loan():
    """A voluntary loan, granted from the ledger: the borrower is chosen
    in the form rather than named by the address."""
    tid = request.form.get("team_entry_id", type=int)
    if not tid:
        flash("Choose who is borrowing.", "warn")
    else:
        flash(*_loan_answer(_grant_voluntary_loan(
            tid, request.form.get("amount", 0, type=float))))
    return redirect(url_for("list_loans"))


@app.route("/loans/<int:lid>/edit", methods=["GET", "POST"])
@app.route("/race-control/loans/<int:lid>/edit", methods=["GET", "POST"])
def edit_loan(lid):
    """Correct a loan's type or the date it was taken.

    Both are set automatically when a loan is created — emergency loans by
    process_season_end, voluntary ones by the team credit form — so this
    exists to fix a record, not to enter one."""
    db = get_flask_db()
    loan = db.execute("SELECT * FROM loan WHERE id = ?", (lid,)).fetchone()
    if loan is None:
        flash("Loan not found.", "alert")
        return redirect(url_for("list_loans"))

    if request.method == "POST":
        loan_type = request.form.get("loan_type", "voluntary")
        db.execute(
            "UPDATE loan SET loan_type=?, taken_year_id=?, taken_quarter=? "
            "WHERE id=?",
            (loan_type if loan_type in LOAN_TYPES else "voluntary",
             request.form.get("taken_year_id", type=int) or None,
             request.form.get("taken_quarter", type=int) or None,
             lid),
        )
        db.commit()
        flash("Loan updated.", "ok")
        return redirect(url_for("list_loans"))

    return render_template(
        "fw_ws_loan.html", loan=loan,
        team=db.execute("SELECT team_name FROM team_entry WHERE id = ?",
                        (loan["team_entry_id"],)).fetchone(),
        years=db.execute("SELECT * FROM year ORDER BY year_number").fetchall(),
    )


@app.route("/loans/<int:lid>/terminate", methods=["POST"])
@app.route("/race-control/loans/<int:lid>/terminate", methods=["POST"])
def terminate_loan(lid):
    """Repay a loan immediately: full amount (incl. interest) is deducted
    from the team's budget right away."""
    db = get_flask_db()
    loan = db.execute("SELECT * FROM loan WHERE id = ?", (lid,)).fetchone()
    if loan is None:
        flash("Loan not found.", "alert")
        return redirect(url_for("list_loans"))
    if loan["is_paid"]:
        flash("This loan is already repaid.", "warn")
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
          f"'{te['team_name']}' (new budget {te['current_budget']:,.0f}).", "ok")
    return redirect(url_for("list_loans"))


# ===========================================================================
#  NEWS LOG
# ===========================================================================

def _news_query(db):
    """All news with joined names, category colour and hotness score."""
    return db.execute("""
        SELECT news_log.*, year.name AS year_name,
               championship.name AS champ_name,
               season.season_number,
               nc.color AS cat_color, COALESCE(nc.weight, 2) AS cat_weight,
               (COALESCE(nc.weight, 2) * 100000 + news_log.id) AS hotness
        FROM news_log
        LEFT JOIN year        ON news_log.year_id        = year.id
        LEFT JOIN championship ON news_log.championship_id = championship.id
        LEFT JOIN season       ON news_log.season_id       = season.id
        LEFT JOIN news_category nc ON news_log.category_tag = nc.name
        ORDER BY news_log.id DESC
    """).fetchall()


# The codex import left a few dozen rows whose description is a bare number,
# a stray "True"/"False", or a dangling label. They are real rows and are
# left alone in the database, but they are not headlines and must not be
# what a masthead leads with.
def is_headline(text):
    t = (text or "").strip()
    if len(t) < 12:
        return False
    if t.lower() in ("true", "false", "none", "null"):
        return False
    if t.endswith(":"):
        return False
    # Nothing but digits, separators and whitespace.
    return any(ch.isalpha() for ch in t)


def build_newsroom(db, pick_limit=8):
    """Return (rows, latest_picks, champ_tabs, worldwide) for the newsroom.
    Championship news groups by season; worldwide groups by year."""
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
            key = n["year_name"] or "Unplaced"
            if key not in world_groups:
                world_groups[key] = []
                world_order.append(key)
            world_groups[key].append(n)
    worldwide = [(k, world_groups[k]) for k in world_order]
    return rows, latest_picks, champ_tabs, worldwide


@app.route("/channels")
@app.route("/race-control/newsdesk/papers")
def list_channels():
    """The papers are managed on the Newsdesk, beside the posts."""
    return redirect(url_for("list_news") + "#papers")


@app.route("/channels/add", methods=["POST"])
@app.route("/race-control/newsdesk/papers/add", methods=["POST"])
def add_channel():
    name = request.form.get("name", "").strip()
    if not name:
        flash("A paper needs a name.", "warn")
        return redirect(url_for("list_news") + "#papers")
    db = get_flask_db()
    nxt = db.execute("SELECT COALESCE(MAX(sort_order), 0) + 1 FROM news_channel"
                     ).fetchone()[0]
    db.execute("INSERT INTO news_channel (name, tagline, remit, color, sort_order) "
               "VALUES (?, ?, ?, ?, ?)",
               (name, request.form.get("tagline", "").strip() or None,
                request.form.get("remit", "").strip() or None,
                posted_colour("color") or "#9ba1b6", nxt))
    db.commit()
    flash(f"Paper '{name}' added.", "ok")
    return redirect(url_for("list_news") + "#papers")


@app.route("/channels/<int:chid>/edit", methods=["GET", "POST"])
@app.route("/race-control/newsdesk/papers/<int:chid>/edit", methods=["GET", "POST"])
def edit_channel(chid):
    db = get_flask_db()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if not name:
            flash("A paper needs a name.", "warn")
            return redirect(url_for("edit_channel", chid=chid))
        existing = db.execute("SELECT artwork, color FROM news_channel WHERE id = ?",
                              (chid,)).fetchone()
        art = existing["artwork"] if existing else None
        new_art = save_upload(request.files.get("artwork"), "channel")
        if new_art:
            delete_upload(art)
            art = new_art
        elif request.form.get("remove_artwork"):
            delete_upload(art)
            art = None
        db.execute(
            "UPDATE news_channel SET name=?, tagline=?, remit=?, color=?, "
            "artwork=?, sort_order=? WHERE id=?",
            (name,
             request.form.get("tagline", "").strip() or None,
             request.form.get("remit", "").strip() or None,
             posted_colour("color", existing["color"] if existing else None) or "#9ba1b6",
             art,
             request.form.get("sort_order", 0, type=int),
             chid))
        db.commit()
        flash("Paper saved.", "ok")
        return redirect(url_for("list_news") + "#papers")
    row = db.execute("SELECT * FROM news_channel WHERE id = ?", (chid,)).fetchone()
    if row is None:
        flash("Paper not found.", "alert")
        return redirect(url_for("list_news") + "#papers")
    return render_template("fw_ws_paper.html", channel=row)


@app.route("/channels/<int:chid>/delete", methods=["POST"])
@app.route("/race-control/newsdesk/papers/<int:chid>/delete", methods=["POST"])
def delete_channel(chid):
    # Stories outlive their masthead: unfile them rather than lose them.
    db = get_flask_db()
    db.execute("UPDATE news_log SET channel_id = NULL WHERE channel_id = ?", (chid,))
    db.execute("DELETE FROM news_channel WHERE id = ?", (chid,))
    db.commit()
    flash("Paper deleted; its posts stay, under no paper.", "ok")
    return redirect(url_for("list_news") + "#papers")


@app.route("/news")
@app.route("/race-control/newsdesk")
def list_news():
    """The Newsdesk (PLAN.md 4.11): write a post; every post, each marked
    where it leads its issue and pinned from here; the papers with their
    covers; the kinds of story. `paper` narrows the posts to one paper, or
    to those under none."""
    db = get_flask_db()
    paper = request.args.get("paper") or None
    if paper and paper != "none" and fw_data.paper_by_slug(paper) is None:
        paper = None
    years = db.execute("SELECT * FROM year ORDER BY year_number").fetchall()
    championships = db.execute("SELECT * FROM championship ORDER BY name").fetchall()
    seasons = db.execute("""
        SELECT season.id, season.season_number, year.name AS year_name,
               championship.name AS champ_name
        FROM season
        JOIN year ON season.year_id = year.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        ORDER BY year.year_number DESC, season.season_number DESC
    """).fetchall()
    categories = db.execute("""
        SELECT news_category.*, (SELECT COUNT(*) FROM news_log
                                 WHERE news_log.category_tag = news_category.name) AS posts
        FROM news_category ORDER BY id""").fetchall()
    return render_template("fw_ws_news.html", v=fw_data.newsdesk_view(paper, request.args.get("year") or None),
                           paper=paper,
                           years=years, championships=championships,
                           seasons=seasons, categories=categories)


@app.route("/race-control/newsdesk/posts/<int:nid>/lead", methods=["POST"])
def lead_news(nid):
    """Pin a post as the lead of its issue (its paper's posts of its year),
    or take the pin off. One pin to an issue: pinning a post unpins the one
    that led before. A post under no paper, or one that is not a headline,
    has no issue to lead."""
    db = get_flask_db()
    row = db.execute("SELECT * FROM news_log WHERE id = ?", (nid,)).fetchone()
    back = local_path(request.form.get("back")) or url_for("list_news")
    if row is None:
        flash("Post not found.", "alert")
        return redirect(back)
    if row["is_lead"]:
        db.execute("UPDATE news_log SET is_lead = 0 WHERE id = ?", (nid,))
        db.commit()
        flash("The pin is off: the issue leads with its newest headline again.", "ok")
        return redirect(back)
    if row["channel_id"] is None:
        flash("This post is under no paper, so it has no issue to lead. File it under a paper first.", "warn")
        return redirect(back)
    if not is_headline(row["description"]):
        flash("This post is not a headline, so it cannot lead an issue.", "warn")
        return redirect(back)
    db.execute("UPDATE news_log SET is_lead = 0 WHERE channel_id = ? AND year_id IS ? AND id != ?",
               (row["channel_id"], row["year_id"], nid))
    db.execute("UPDATE news_log SET is_lead = 1 WHERE id = ?", (nid,))
    db.commit()
    flash("Pinned: it leads its paper's issue of that year, on the covers and the paper's page.", "ok")
    return redirect(back)


@app.route("/news/add", methods=["POST"])
@app.route("/race-control/newsdesk/posts/add", methods=["POST"])
def add_news():
    desc = request.form.get("description", "").strip()
    year_id = request.form.get("year_id", type=int)
    champ_id = request.form.get("championship_id", type=int) or None
    season_id = request.form.get("season_id", type=int) or None
    tag = request.form.get("category_tag", "").strip() or None
    if not desc or not year_id:
        flash("A post needs its text and its year.", "warn")
        return redirect(url_for("list_news") + "#compose")
    db = get_flask_db()
    db.execute(
        "INSERT INTO news_log (year_id, championship_id, season_id, description, "
        "category_tag, channel_id) VALUES (?, ?, ?, ?, ?, ?)",
        (year_id, champ_id, season_id, desc, tag,
         request.form.get("channel_id", type=int) or None),
    )
    db.commit()
    flash("Post published.", "ok")
    return redirect(url_for("list_news") + "#posts")


@app.route("/news/<int:nid>/edit", methods=["GET", "POST"])
@app.route("/race-control/newsdesk/posts/<int:nid>/edit", methods=["GET", "POST"])
def edit_news(nid):
    db = get_flask_db()
    if request.method == "POST":
        desc = request.form.get("description", "").strip()
        year_id = request.form.get("year_id", type=int)
        champ_id = request.form.get("championship_id", type=int) or None
        season_id = request.form.get("season_id", type=int) or None
        tag = request.form.get("category_tag", "").strip() or None
        if not desc or not year_id:
            flash("A post needs its text and its year.", "warn")
            return redirect(url_for("edit_news", nid=nid))
        before = db.execute("SELECT * FROM news_log WHERE id = ?", (nid,)).fetchone()
        db.execute(
            "UPDATE news_log SET year_id=?, championship_id=?, season_id=?, "
            "description=?, category_tag=? WHERE id=?",
            (year_id, champ_id, season_id, desc, tag, nid),
        )
        # The paper it is filed under. A form that does not carry the field
        # leaves it where it was.
        if "channel_id" in request.form:
            db.execute("UPDATE news_log SET channel_id = ? WHERE id = ?",
                       (request.form.get("channel_id", type=int) or None, nid))
        # A pin leads one issue, a paper's year: moved to another, the post
        # leaves the pin behind (and the issue its newest headline).
        moved = before is not None and before["is_lead"] and (
            before["year_id"] != year_id
            or ("channel_id" in request.form
                and before["channel_id"] != (request.form.get("channel_id", type=int) or None)))
        if moved:
            db.execute("UPDATE news_log SET is_lead = 0 WHERE id = ?", (nid,))
        db.commit()
        flash("Post saved." + (" It moved to another issue, so it no longer leads one." if moved else ""), "ok")
        return redirect(local_path(request.form.get("back")) or url_for("list_news") + "#posts")
    row = db.execute("SELECT * FROM news_log WHERE id = ?", (nid,)).fetchone()
    if row is None:
        flash("Post not found.", "alert")
        return redirect(url_for("list_news"))
    years = db.execute("SELECT * FROM year ORDER BY year_number").fetchall()
    championships = db.execute("SELECT * FROM championship ORDER BY name").fetchall()
    seasons = db.execute("""
        SELECT season.id, season.season_number, year.name AS year_name,
               championship.name AS champ_name
        FROM season
        JOIN year ON season.year_id = year.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        ORDER BY year.year_number DESC, season.season_number DESC
    """).fetchall()
    categories = db.execute("SELECT * FROM news_category ORDER BY id").fetchall()
    return render_template("fw_ws_story.html", item=row, years=years,
                           championships=championships, seasons=seasons,
                           categories=categories, back=local_path(request.args.get("back")))


@app.route("/news/<int:nid>/delete", methods=["POST"])
@app.route("/race-control/newsdesk/posts/<int:nid>/delete", methods=["POST"])
def delete_news(nid):
    return _safe_delete("news_log", "id", nid, "list_news")


@app.route("/news/categories/add", methods=["POST"])
@app.route("/race-control/newsdesk/kinds/add", methods=["POST"])
def add_news_category():
    name = request.form.get("name", "").strip().lower()
    color = posted_colour("color") or "#9ba1b6"
    if not name:
        flash("Category name is required.", "warn")
        return redirect(url_for("list_news"))
    db = get_flask_db()
    try:
        db.execute(
            "INSERT INTO news_category (name, color, weight) VALUES (?, ?, 3)",
            (name, color),
        )
        db.commit()
        flash(f"Category '{name}' created.", "ok")
    except sqlite3.IntegrityError:
        flash(f"Category '{name}' already exists.", "warn")
    return redirect(url_for("list_news"))


# ===========================================================================
#  SETTINGS
# ===========================================================================

def parse_rule_options(raw):
    """"Yes / No", "Yes|No" or "Yes, No" -> ["Yes", "No"], without repeats."""
    out, seen = [], set()
    for part in re.split(r"\s*[|/,]\s*", (raw or "").strip()):
        if part and part.lower() not in seen:
            out.append(part)
            seen.add(part.lower())
    return out


def rule_kind_for(options, show_as):
    """What a rule is follows from its options: none is a number, two is a
    switch, more are buttons or - if asked for - a slider. One option is
    no choice at all, and is refused (None)."""
    if not options:
        return "number"
    if len(options) == 1:
        return None
    if len(options) == 2:
        return "switch"
    return "scale" if show_as == "scale" else "choice"


def _remap_rule_values(rule_id, old, new):
    """Carry stored values across an edit of a rule's options.

    Same number of options: each value follows its option by position, so
    renaming "Yes" to "On" relabels every era and season that had "Yes".
    Done through placeholders, so a swap ("Yes|No" -> "No|Yes") cannot
    turn both into one. A different number: values that are still an
    option stay; the rest are cleared, and counted.
    """
    db = get_flask_db()
    cleared = 0
    for table in ("era_rule_value", "season_rule_value"):
        if old and len(old) == len(new):
            for i, o in enumerate(old):
                db.execute(f"UPDATE {table} SET value = ? WHERE rule_id = ? AND value = ?",
                           ("\x00%d" % i, rule_id, o))
            for i, n in enumerate(new):
                db.execute(f"UPDATE {table} SET value = ? WHERE rule_id = ? AND value = ?",
                           (n, rule_id, "\x00%d" % i))
        else:
            if new:
                marks = ",".join("?" * len(new))
                cleared += db.execute(
                    f"DELETE FROM {table} WHERE rule_id = ? AND value NOT IN ({marks})",
                    [rule_id] + new).rowcount
            else:
                # Now a number: an option label is not one.
                cleared += db.execute(
                    f"DELETE FROM {table} WHERE rule_id = ? AND value GLOB '*[^0-9]*'",
                    (rule_id,)).rowcount
    return cleared


@app.route("/settings/rules/add", methods=["POST"])
@app.route("/race-control/settings/rules/add", methods=["POST"])
def add_season_rule():
    name = request.form.get("name", "").strip()
    options = parse_rule_options(request.form.get("options"))
    kind = rule_kind_for(options, request.form.get("show_as"))
    if not name:
        flash("A rule needs a name.", "warn")
        return redirect(url_for("settings") + "#rules")
    if kind is None:
        flash("A rule needs two options or more - or none at all, to be a number.", "warn")
        return redirect(url_for("settings") + "#rules")
    db = get_flask_db()
    last = db.execute("SELECT COALESCE(MAX(sort_order), 0) AS m FROM season_rule").fetchone()["m"]
    db.execute(
        "INSERT INTO season_rule (name, description, kind, options, sort_order) "
        "VALUES (?, ?, ?, ?, ?)",
        (name, request.form.get("description", "").strip() or None, kind,
         "|".join(options) or None, last + 10))
    invalidate_standings()
    db.commit()
    flash(f"Rule '{name}' added - every era and season can now set it.", "ok")
    return redirect(url_for("settings") + "#rules")


@app.route("/rules/<int:rid>/edit", methods=["POST"])
@app.route("/race-control/settings/rules/<int:rid>/edit", methods=["POST"])
def edit_season_rule(rid):
    db = get_flask_db()
    rule = db.execute("SELECT * FROM season_rule WHERE id = ?", (rid,)).fetchone()
    if rule is None:
        flash("Rule not found.", "alert")
        return redirect(url_for("settings") + "#rules")
    name = request.form.get("name", "").strip()
    if not name:
        flash("A rule needs a name.", "warn")
        return redirect(url_for("settings") + "#rules")
    old = rule_options(rule)
    new = parse_rule_options(request.form.get("options"))
    kind = rule_kind_for(new, request.form.get("show_as"))
    if kind is None:
        flash("A rule needs two options or more - or none at all, to be a number.", "warn")
        return redirect(url_for("settings") + "#rules")
    # The app reads the system rules to score seasons, so they keep their
    # shape: a switch stays a switch of two, the threshold stays a number.
    # Their names, descriptions and option labels are still yours.
    # A system choice keeps its number of options too: the app reads it by
    # position, so a fourth option would mean nothing and a lost one would
    # shift the meaning of the rest.
    if rule["is_system"] and (kind != rule["kind"] or (
            rule["kind"] == "choice" and len(new) != len(old))):
        flash(f"'{rule['name']}' is used to score seasons, so it has to stay "
              + ("a number." if rule["kind"] == "number" else
                 "a switch of two options." if rule["kind"] == "switch" else
                 "a choice of %d options, in this order. Their wording is yours." % len(old)),
              "warn")
        return redirect(url_for("settings") + "#rules")
    cleared = _remap_rule_values(rid, old, new) if new != old else 0
    db.execute("UPDATE season_rule SET name = ?, description = ?, kind = ?, options = ? "
               "WHERE id = ?",
               (name, request.form.get("description", "").strip() or None, kind,
                "|".join(new) or None, rid))
    invalidate_standings()
    db.commit()
    flash(f"Rule '{name}' saved."
          + (f" {cleared} setting{'s' if cleared != 1 else ''} no longer matched an "
             "option and were cleared." if cleared else ""), "ok")
    return redirect(url_for("settings") + "#rules")


@app.route("/rules/<int:rid>/delete", methods=["POST"])
@app.route("/race-control/settings/rules/<int:rid>/delete", methods=["POST"])
def delete_season_rule(rid):
    """Remove a rule and every era's and season's setting for it. The bin's
    confirmation says how many that is; the system rules cannot go."""
    db = get_flask_db()
    rule = db.execute("SELECT * FROM season_rule WHERE id = ?", (rid,)).fetchone()
    if rule is None:
        flash("Rule not found.", "alert")
        return redirect(url_for("settings") + "#rules")
    if rule["is_system"]:
        flash(f"'{rule['name']}' is used to score seasons and cannot be removed.", "warn")
        return redirect(url_for("settings") + "#rules")
    gone = db.execute("DELETE FROM era_rule_value WHERE rule_id = ?", (rid,)).rowcount
    gone += db.execute("DELETE FROM season_rule_value WHERE rule_id = ?", (rid,)).rowcount
    db.execute("DELETE FROM season_rule_state WHERE season_rule_id = ?", (rid,))
    db.execute("DELETE FROM season_rule WHERE id = ?", (rid,))
    invalidate_standings()
    db.commit()
    flash(f"Rule '{rule['name']}' removed"
          + (f", with {gone} era and season setting{'s' if gone != 1 else ''}." if gone else "."), "ok")
    return redirect(url_for("settings") + "#rules")


@app.route("/settings/remove-test-data", methods=["POST"])
@app.route("/race-control/settings/remove-test-data", methods=["POST"])
def remove_test_data():
    """Delete every row the test fill created. Unrecoverable, so it needs the
    word REMOVE typed in."""
    if request.form.get("confirm", "").strip() != "REMOVE":
        flash("Type REMOVE to confirm. Nothing was deleted.", "warn")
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
        # Rule values are not seeded either, and hang off seeded seasons
        # and eras the same way.
        dependent += db.execute("""
            DELETE FROM season_rule_value
            WHERE season_id IN (SELECT id FROM season WHERE is_seed = 1)
        """).rowcount
        dependent += db.execute("""
            DELETE FROM era_rule_value
            WHERE era_id IN (SELECT id FROM era WHERE is_seed = 1)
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
              "Nothing was deleted.", "alert")
        return redirect(url_for("settings"))

    if total:
        flash(f"Removed {total} test rows — " + ", ".join(removed) + ".", "ok")
    else:
        flash("No test data found. Nothing was deleted.", "warn")
    return redirect(url_for("settings"))


@app.route("/settings", methods=["GET", "POST"])
@app.route("/race-control/settings", methods=["GET", "POST"])
def settings():
    db = get_flask_db()
    if request.method == "POST":
        # Points scoring is not an app setting any more: it belongs to an
        # era, and a season overrides it where the history changed.
        for tier in LEAGUES:
            # The champion's SLP is derived from the league's licence
            # class now, so only the prize is read here. This line went
            # out with the SLP one beside it on 2026-09-15, and every save
            # of this page crashed on the name for two months.
            prize = request.form.get(f"tier{tier}_prize", type=float)
            if prize is not None:
                # Whole euros stay whole: 10000000, not 10000000.0.
                set_setting(f"tier{tier}_prize",
                            int(prize) if float(prize).is_integer() else prize)
        # Prestige tier names. A blank box falls back to the built-in name
        # rather than leaving a tier unlabelled.
        for _t, key, fallback, _c in FRANCHISE_TIERS + STAFF_TIERS:
            set_setting(key, (request.form.get(key, "") or "").strip() or fallback)
        set_setting("money_on", "1" if request.form.get("money_on") else "0")
        db.commit()
        flash("Settings saved.", "ok")
        return redirect(url_for("settings"))
    seed_rows = 0
    for table in SEEDABLE_TABLES:
        seed_rows += db.execute(
            f"SELECT COUNT(*) AS c FROM {table} WHERE is_seed = 1"
        ).fetchone()["c"]

    rules = rule_catalogue(listed=False)
    rule_usage = {}
    for table, key in (("era_rule_value", "eras"), ("season_rule_value", "seasons")):
        for r in db.execute(f"SELECT rule_id, COUNT(*) AS c FROM {table} "
                            "WHERE value IS NOT NULL GROUP BY rule_id"):
            rule_usage.setdefault(r["rule_id"], {"eras": 0, "seasons": 0})[key] = r["c"]
    penalties = penalty_kinds(include_archived=True)
    penalty_usage = {r["penalty_kind_id"]: r["c"] for r in db.execute(
        "SELECT penalty_kind_id, COUNT(*) AS c FROM race_result "
        "WHERE penalty_kind_id IS NOT NULL GROUP BY penalty_kind_id").fetchall()}

    return render_template("fw_ws_settings.html", values=get_all_settings(),
                           league_rules=league_rules(),
                           franchise_tiers=FRANCHISE_TIERS,
                           staff_tiers=STAFF_TIERS,
                           seed_rows=seed_rows,
                           rules=rules, rule_usage=rule_usage, rule_kinds=RULE_KINDS,
                           penalties=penalties, penalty_usage=penalty_usage)


# ===========================================================================
#  FORZA WORLD 2.0 - the front of the app since 2026-12-01. Its pages are
#  their own module (fw_views.py, data in fw_data.py). What is left above
#  of the 1.6 pages is the saving of forms, and old addresses forwarded.
# ===========================================================================
import fw_data  # noqa: E402
import fw_views  # noqa: E402
import fw_work  # noqa: E402 - its routes join fw_views.bp

# fw_data reads a few helpers of this module (staff prestige, the rule
# sheets). It is handed the module itself, because run as "python app.py"
# this file is __main__, and an "import app" over there would load a
# second copy of it.
fw_data.bind_core(sys.modules[__name__])
assert fw_work.bp is fw_views.bp
app.register_blueprint(fw_views.bp)


# ===========================================================================
#  BOOT
# ===========================================================================

import webbrowser
from threading import Timer

# 3.0 has a port of its own, so the three versions can be open side by side:
# 1.6 on 8080, 2.0 on 8081, 3.0 on 8082 (PLAN.md section 10). IFMA_PORT is
# for trying a new build while the user's own copy is open.
PORT = int(os.environ.get("IFMA_PORT") or 8082)


def open_browser():
    webbrowser.open_new("http://127.0.0.1:%d/" % PORT)


def already_running(port=None):
    """True when something already answers on our port: a second copy
    would otherwise open the browser onto the FIRST one, which may be an
    older version, and nobody could tell."""
    import socket
    try:
        socket.create_connection(("127.0.0.1", port or PORT), timeout=0.5).close()
        return True
    except OSError:
        return False

# ---------------------------------------------------------------------------
# Launch guards
#
# These run once, from the launch path - never from init_db(), which the
# test suite calls against a throwaway file several hundred times a run.
# ---------------------------------------------------------------------------
BACKUP_DIRNAME = "backups"
BACKUP_KEEP = 20
# What the app itself writes: ifma-YYYYMMDD-HHMMSS.db and nothing after the
# stamp. Only these are ever pruned. A snapshot somebody renamed or copied
# in by hand - "ifma-20260918-121624-before-rule-sheets.db" - is a restore
# point with a reason in its name, and it used to be deleted in turn with
# the rest, by date, because the prune took every "ifma-*.db" it found.
AUTO_SNAPSHOT = re.compile(r"^ifma-\d{8}-\d{6}\.db$")


def backup_dir():
    """Where snapshots live: a folder beside the database itself."""
    return os.path.join(os.path.dirname(os.path.abspath(DATABASE_PATH)),
                        BACKUP_DIRNAME)


def snapshot_database(stamp=None, keep=BACKUP_KEEP, label=None):
    """Copy the database aside before the app touches it, and prune.

    `label` names the snapshot for what it precedes - "before-ending-
    formula-x-season-20". A labelled snapshot is not one of the app's
    twenty rolling ones: the clean-up never counts or deletes it.

    Taken through SQLite's backup API rather than by copying the file, so
    a snapshot is consistent even if something else holds the database
    open. Returns the path written, or None when there was nothing to
    copy.

    Failure here must never stop the app starting. A missing backup is a
    risk; an app that will not open because a backup failed is an
    outage.
    """
    if not os.path.exists(DATABASE_PATH):
        return None
    try:
        out = backup_dir()
        os.makedirs(out, exist_ok=True)
        if stamp is None:
            stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        tail = re.sub(r"[^a-z0-9]+", "-", (label or "").lower()).strip("-")
        path = os.path.join(out, "ifma-%s%s.db" % (stamp, "-" + tail if tail else ""))
        src = sqlite3.connect(DATABASE_PATH)
        try:
            dst = sqlite3.connect(path)
            try:
                src.backup(dst)
            finally:
                dst.close()
        finally:
            src.close()

        # Keep the newest `keep` of the app's OWN snapshots. Sorted by name,
        # which sorts by time because the stamp is fixed-width and
        # big-endian. Anything not named exactly as the app names them is
        # somebody's restore point: never counted, never deleted.
        kept = sorted(f for f in os.listdir(out) if AUTO_SNAPSHOT.match(f))
        for old in kept[:-keep] if keep else []:
            try:
                os.remove(os.path.join(out, old))
            except OSError:
                pass
        return path
    except Exception as exc:                      # noqa: BLE001 - see docstring
        print("WARNING: could not write a backup (%s). Starting anyway." % exc)
        return None


def snapshot_on_launch():
    """The one snapshot a start takes. Returns its path, or None.

    Run from source, Flask's reloader starts the program twice: once as
    the watcher and once as the server it watches, which it then restarts
    on every saved file. Each of those ran the launch path, so an evening
    of edits wrote a snapshot per save and pushed the older ones out of
    the folder. The watcher takes the snapshot; the server it starts
    (marked by WERKZEUG_RUN_MAIN) does not. The packaged exe has no
    reloader and is always the first case.
    """
    if os.environ.get("WERKZEUG_RUN_MAIN"):
        return None
    return snapshot_database()


def newest_backup():
    """(path, age in seconds) of the most recent snapshot, or (None, None)."""
    out = backup_dir()
    if not os.path.isdir(out):
        return (None, None)
    files = [os.path.join(out, f) for f in os.listdir(out)
             if f.startswith("ifma-") and f.endswith(".db")]
    if not files:
        return (None, None)
    newest = max(files, key=os.path.getmtime)
    return (newest, time.time() - os.path.getmtime(newest))


def refuse_empty_database():
    r"""Stop rather than invent a blank history in the wrong folder.

    When frozen, DATABASE_PATH resolves next to the executable. A copy of
    the exe sitting anywhere else - dist\IFMA.exe, a USB stick, a
    Downloads folder - would otherwise open on an empty database and look
    like every season had been lost. Creating a genuinely new database is
    still possible; it just has to be asked for.

    Returns True when the caller should carry on.
    """
    if os.path.exists(DATABASE_PATH):
        return True
    if os.environ.get("IFMA_NEW_DB"):
        print("Creating a new, empty database at %s" % DATABASE_PATH)
        return True
    print("")
    print("  IFMA found no database where it expected one.")
    print("")
    print("      looked for: %s" % DATABASE_PATH)
    print("")
    print("  Your history is in the ifma.db that sits beside the copy of")
    print("  IFMA.exe you normally launch. Move this executable next to it,")
    print("  or launch the one that is already there.")
    print("")
    print("  If you really do want a new, empty database here, start it")
    print("  again with IFMA_NEW_DB=1 set.")
    print("")
    return False


if __name__ == "__main__":
    # First of all: a second copy must not snapshot or migrate the database
    # the first one is serving. The reloader's child skips it (its parent ran it).
    if not os.environ.get("WERKZEUG_RUN_MAIN") and already_running():
        print("\nIFMA is already running at http://127.0.0.1:%d/ - this copy will not start.\n"
              "Use the one that is open, or close its window first.\n" % PORT)
        try:
            input("Press Enter to close.")
        except EOFError:
            pass
        sys.exit(1)
    # Refuse before init_db(), which would otherwise create the very
    # empty database this guard exists to prevent.
    if not refuse_empty_database():
        sys.exit(1)
    snapshot_on_launch()
    init_db()
    
    is_frozen = getattr(sys, 'frozen', False)
    debug_mode = not is_frozen
    
    # Skip auto-open in the debug reloader's child process, or when the
    # IFMA_NO_BROWSER environment variable is set (e.g. headless testing).
    if not os.environ.get("WERKZEUG_RUN_MAIN") and not os.environ.get("IFMA_NO_BROWSER"):
        Timer(1.5, open_browser).start()
        
    app.run(debug=debug_mode, port=PORT)
