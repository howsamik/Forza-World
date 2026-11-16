"""
IFMA -- Motorsport Management Application
Flask backend with CRUD routes, edit routes, and core season-end financial logic.
"""

import re
import sqlite3
from flask import (Flask, g, render_template, request, redirect, url_for,
                   flash, jsonify, abort, session)
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
from types import SimpleNamespace
from database import init_db, DATABASE_PATH, SEEDABLE_TABLES
from showcars import showcar_choices, showcar_svg

import sys
import os
import io
import json
import time
import datetime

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


# One line per league, shown as the tooltip on a championship's level.
LEAGUE_BLURB = {
    1: "The pinnacle of the sport: the most complex rulesets, the most "
       "advanced cars, and the most skilled drivers on any grid.",
    2: "A full professional tier — serious machinery and serious money, one "
       "step below the very top.",
    3: "The proving ground. Competitive cars, tighter budgets, and the series "
       "most drivers use to be noticed.",
    4: "Regional and semi-pro racing. Small teams, older cars, and the widest "
       "spread of talent anywhere.",
    5: "Where the odd ideas run. Unusual rulesets and machinery that would "
       "never pass scrutineering elsewhere.",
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
# The application's version. Everything that shows a version reads
# this, so a bump is one edit here plus the folder name.
APP_VERSION = "1.5"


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


def flag_emoji(code):
    """Regional-indicator flag emoji from a 2-letter country code."""
    if not code or len(code) != 2 or not code.isalpha():
        return ""
    return "".join(chr(0x1F1E6 + ord(c) - ord("a")) for c in code.lower())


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
    """A staff role as written. `capitalize` turns "ceo" into "Ceo"."""
    v = (value or "").strip()
    return "CEO" if v.lower() == "ceo" else v.capitalize()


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
    uid = "wm%d%d" % (hue, abs(hash(label)) % 9973)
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
    COMPLEXITY_EMOJI=COMPLEXITY_EMOJI, SCALE_COLORS=SCALE_COLORS,
    DIFFICULTY_LABELS=DIFFICULTY_LABELS, CIRCUIT_TYPES=CIRCUIT_TYPES,
    PITLANE_TYPES=PITLANE_TYPES, CONTRACT_ROLES=CONTRACT_ROLES,
    DRIVER_STATUSES=DRIVER_STATUSES, QUARTERS=QUARTERS,
    SPONSOR_TIERS=SPONSOR_TIERS, COUNTRIES=COUNTRIES, flag_emoji=flag_emoji,
    LOAN_TYPES=LOAN_TYPES, flag_svg=flag_svg, LEAGUE_BLURB=LEAGUE_BLURB,
    condition=condition,
    STAFF_ROLES=STAFF_ROLES, STAFF_STATUSES=STAFF_STATUSES,
    wordmark_svg=wordmark_svg, badge=badge, mark_initials=mark_initials,
    livery=livery, APP_VERSION=APP_VERSION,
    showcar_svg=showcar_svg, SHOWCAR_CHOICES=showcar_choices(),
)
app.jinja_env.filters["flag"] = flag_emoji
app.jinja_env.filters["flagsvg"] = flag_svg


# ---------------------------------------------------------------------------
# Image uploads — stored next to the DB so they travel with the portable app
# ---------------------------------------------------------------------------
if getattr(sys, "frozen", False):
    UPLOAD_DIR = os.path.join(os.path.dirname(sys.executable), "uploads")
else:
    UPLOAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Inter, served off disk rather than inlined: the two variable faces are
# 1.8 MB together, which as base64 would ride along with every page load.
# The folder sits beside the exe the way uploads does, so it needs no
# change to IFMA.spec and travels with the portable copy.
if getattr(sys, "frozen", False):
    FONT_DIR = os.path.join(os.path.dirname(sys.executable), "fonts")
else:
    FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")


@app.route("/fonts/<path:filename>")
def font_file(filename):
    from flask import send_from_directory
    # Immutable: the filename changes when the face does.
    return send_from_directory(FONT_DIR, filename, max_age=31536000)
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
        return render_template("error.html", code=code, title=title, text=text), code
    except Exception:                             # noqa: BLE001 - last resort
        # The page frame itself needs the database. If that is what broke,
        # say so plainly rather than fail a second time.
        return ("<!doctype html><title>%s</title><body style='font:16px sans-serif;"
                "background:#14171f;color:#e8ebf2;padding:48px'><h1>%s</h1><p>%s</p>"
                "<p><a style='color:#ffd166' href='/'>Back to the dashboard</a></p>"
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


@app.context_processor
def inject_globals():
    """Presentation preferences every template needs to render the chrome."""
    try:
        nav = get_setting("nav_position") or "side"
        wall = get_setting("dash_wallpaper") or ""
        news_wall = get_setting("news_wallpaper") or ""
        motion = get_setting("dash_motion") or "drift"
        borders = (get_setting("dash_borders") or "0") == "1"
    except Exception:
        # Before the settings table exists there is nothing to read, and the
        # page still has to render.
        nav, wall, motion, borders = "side", "", "drift", False
        news_wall = ""
    return {"nav_position": nav, "dash_wallpaper": wall,
            "dash_motion": motion, "dash_borders": borders,
            "news_wallpaper": news_wall}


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


def prestige_rank(score):
    """Map a prestige score to a label + colour tier (franchises, makers)."""
    return _rank_from(FRANCHISE_TIERS, score)


def team_entry_stats(te_id, season_id=None):
    """Compute rich team stats from race results for one team entry.
    A Crown Championship is both titles - drivers' and teams' - taken in
    the same season by the same team (needs season_id)."""
    db = get_flask_db()
    rows = db.execute("""
        SELECT rr.race_id, rr.driver_id, rr.finish_position, rr.status, rr.fastest_lap,
               rr.start_position, te.season_id
        FROM race_result rr JOIN team_entry te ON te.id = rr.team_entry_id
        WHERE rr.team_entry_id = ?
    """, (te_id,)).fetchall()

    p1 = p2 = p3 = super_wins = 0
    by_race = {}
    for r in rows:
        cls = r["status"] == "classified"
        pos = r["finish_position"]
        if cls and pos == 1:
            p1 += 1
            if is_super_win(super_win_rule(r["season_id"]), pos, r["status"],
                            r["fastest_lap"], r["start_position"]):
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


def recompute_constructor_stats(franchise_ids=(), manufacturer_ids=()):
    """Rebuild cached constructor totals from the results themselves.

    The same rule the drivers follow: if a figure can be derived, derive
    it. These three were increments, and an increment drifts - ending a
    season twice counts it twice, and editing or deleting a result after
    the season closed subtracts nothing. A driver self-heals at the next
    season end; a franchise never did.

    stat_championships counts seasons this lineage finished top of the
    MERGED order, so a recorded wcc_position decides the title here the
    same way it decides it on every page.

    Called at season end for the constructors that raced, and callable
    over everything for a repair pass.
    """
    db = get_flask_db()
    invalidate_standings()          # read the results as they are now

    for fid in sorted(set(franchise_ids)):
        db.execute("""
            UPDATE franchise SET
                stat_total_wins = (
                    SELECT COUNT(*) FROM race_result rr
                    JOIN team_entry te ON te.id = rr.team_entry_id
                    WHERE te.franchise_id = franchise.id AND rr.finish_position = 1
                      AND rr.status = 'classified'),
                stat_total_podiums = (
                    SELECT COUNT(*) FROM race_result rr
                    JOIN team_entry te ON te.id = rr.team_entry_id
                    WHERE te.franchise_id = franchise.id AND rr.finish_position <= 3
                      AND rr.status = 'classified')
            WHERE id = ?
        """, (fid,))

    for mid in sorted(set(manufacturer_ids)):
        db.execute("""
            UPDATE manufacturer SET
                stat_total_wins = (
                    SELECT COUNT(*) FROM race_result rr
                    JOIN team_entry te ON te.id = rr.team_entry_id
                    WHERE te.manufacturer_id = manufacturer.id AND rr.finish_position = 1
                      AND rr.status = 'classified'),
                stat_total_podiums = (
                    SELECT COUNT(*) FROM race_result rr
                    JOIN team_entry te ON te.id = rr.team_entry_id
                    WHERE te.manufacturer_id = manufacturer.id AND rr.finish_position <= 3
                      AND rr.status = 'classified')
            WHERE id = ?
        """, (mid,))

    if franchise_ids:
        # Titles cannot be counted in SQL: the merged order needs the
        # recorded position and the reconstruction together.
        won = {}
        for srow in db.execute("SELECT id FROM season WHERE is_completed = 1"):
            _ranks, order = constructor_ranks(srow["id"])
            if not order:
                continue
            top = db.execute("SELECT franchise_id FROM team_entry WHERE id = ?",
                             (order[0],)).fetchone()
            if top and top["franchise_id"]:
                won[top["franchise_id"]] = won.get(top["franchise_id"], 0) + 1
        for fid in sorted(set(franchise_ids)):
            db.execute("UPDATE franchise SET stat_championships = ? WHERE id = ?",
                       (won.get(fid, 0), fid))

def constructor_ranks(season_id, team_rows=None):
    """The final constructor order for one season, as a single ranking.

    A recorded `team_entry.wcc_position` is the fact; compute_standings
    only reconstructs one from today's points scheme, and where the two
    disagree the record wins. Everything that needs to know who finished
    where reads this, so two pages cannot answer the question
    differently - which is exactly how a crown once appeared beside a
    recorded second place.

    The merge RENUMBERS rather than layers. Writing one position by hand
    is an ordinary action - the team form offers a plain number field -
    and layering left a season with a recorded 2 and no recorded 1 with
    nobody at position 1 at all, so it lost its champion on every page
    at once. After renumbering somebody always holds 1, and a partial
    record degrades to "these few are pinned, the rest follow on
    points".

    Returns (ranks, order): {team_entry_id: 1..n} and the ids in
    finishing order. order[0] is the champion where the season has one.
    """
    cache = g.setdefault("_ranks_cache", {})
    if season_id in cache:
        return cache[season_id]

    db = get_flask_db()
    if team_rows is None:
        _d, team_rows, _u, _t = compute_standings(season_id)
    recorded = {r["id"]: r["wcc_position"] for r in db.execute(
        "SELECT id, wcc_position FROM team_entry "
        "WHERE season_id = ? AND wcc_position IS NOT NULL", (season_id,))}
    computed = {r["id"]: i + 1 for i, r in enumerate(team_rows)}
    points = {r["id"]: r["points"] for r in team_rows}

    # An entry can carry a recorded finish and no results behind it; it
    # still belongs in the order. /health flags that separately.
    ids = list(computed) + [i for i in recorded if i not in computed]

    # An assignment, not a sort. Sorting on "recorded position, else
    # computed rank" reads plausibly and is wrong: record one team as
    # SECOND and nobody else claims first, so the renumber promotes them
    # straight back to first - the opposite of what was typed. Recorded
    # entries take the slots they name; everyone else fills the gaps
    # that are left, in the order the points put them.
    slots = {}
    for te, pos in sorted(recorded.items(), key=lambda kv: kv[1]):
        p = max(1, pos)
        while p in slots:           # two entries recorded at one position
            p += 1
        slots[p] = te

    rest = sorted((te for te in ids if te not in recorded),
                  key=lambda te: (computed.get(te, 10 ** 6), -points.get(te, 0)))
    p = 1
    for te in rest:
        while p in slots:
            p += 1
        slots[p] = te
        p += 1

    # Renumber to close any gap a recorded position left behind.
    order = [slots[k] for k in sorted(slots)]
    out = ({te: i + 1 for i, te in enumerate(order)}, order)
    cache[season_id] = out
    return out

def team_entry_titles(te_id, season_id):
    """(won_wcc, won_wdc) for one team entry in one season.

    WCC - the entry finished top of the merged constructor order, which
    respects a recorded wcc_position wherever one exists. Reading
    compute_standings alone here is what printed a crown beside a
    recorded second place: the hub had the merge and this did not.

    WDC - the drivers' champion that season raced for this entry. Resolved
    through race_result rather than compute_standings' driver rows, which
    carry a driver id and a team NAME but no team_entry id."""
    driver_standings, _teams, _, _ = compute_standings(season_id, 1.0)

    ranks, _order = constructor_ranks(season_id)
    wcc = ranks.get(te_id) == 1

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
    # Dashboard presentation.
    "dash_wallpaper": "",          # blank = the ambient gradient, no photo
    "dash_motion": "drift",        # drift | rain | speed | off
    "dash_borders": "0",           # widget outlines on the dashboard
    "news_wallpaper": "",          # backdrop behind the newsstand
    # The money rules at season end. Off: parked (see money_on()).
    "money_on": "0",
}


def wallpapers():
    """Every wallpaper in the upload folder, newest naming first.

    Files, not a table: dropping a JPEG into uploads/ is the whole of
    adding one, and the picker finds it on the next page load.
    """
    try:
        names = sorted(f for f in os.listdir(UPLOAD_DIR)
                       if f.lower().startswith("wallpaper-")
                       and f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
                       and "-thumb." not in f.lower())
    except OSError:
        return []
    out = []
    for n in names:
        stem, ext = os.path.splitext(n)
        thumb = stem + "-thumb" + ext
        out.append({
            "file": n,
            "thumb": thumb if os.path.exists(os.path.join(UPLOAD_DIR, thumb)) else n,
            "label": stem.replace("wallpaper-", "Capture ").replace("-", " "),
        })
    return out


# What the motion layer over the wallpaper does. Off is a real choice, not
# a fallback: a still photograph behind a dense dashboard is easier to read.
DASH_MOTION = [
    ("drift", "Drift", "Slow parallax haze, like heat off the tarmac"),
    ("speed", "Speed lines", "Light streaks pulling toward the horizon"),
    ("rain",  "Rain",  "Fine drifting rain across the frame"),
    ("off",   "Still", "No motion at all"),
]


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


def _parse_scheme(raw):
    try:
        out = [int(p.strip()) for p in (raw or "").split(",") if p.strip()]
    except ValueError:
        return None
    return out or None


def points_scheme(season_id=None):
    """The finishing-position points list, e.g. [25, 18, 15, ...].

    A season may carry its own. The championship has used four schemes
    over twenty seasons - the top step alone went 20, 24, 25 - so one
    global list cannot describe the history, and a standing computed
    under the wrong one is wrong by a few points per race. A season that
    names no scheme falls back to the app default, which is what every
    season does until the backfill gives it one.
    """
    # A season's own scheme, else its era's, else the built-in default.
    # There is no app-wide scheme any more: scoring belongs to an era, and
    # a season overrides it where the history says it changed mid-era.
    if season_id is not None:
        cache = g.setdefault("_scheme_cache", {})
        if season_id not in cache:
            row = get_flask_db().execute("""
                SELECT s.points_scheme AS own, e.points_scheme AS era
                FROM season s LEFT JOIN era e ON e.id = s.era_id
                WHERE s.id = ?""", (season_id,)).fetchone()
            cache[season_id] = ((_parse_scheme(row["own"]) or _parse_scheme(row["era"]))
                                if row else None)
        own = cache[season_id]
        if own:
            return own
    return _parse_scheme(SETTING_DEFAULTS["points_scheme"])


def season_scoring(season_id):
    """(fastest_lap_points_on, penalty_points_on) for one season, as its
    rules stand: the season's own switch, else its era's. Not set is off."""
    cache = g.setdefault("_scoring_cache", {})
    if season_id not in cache:
        cache[season_id] = (
            rule_is_on(rule_by_key("fl_points"),
                       season_rule_value(season_id, "fl_points")),
            rule_is_on(rule_by_key("penalty_points"),
                       season_rule_value(season_id, "penalty_points")))
    return cache[season_id]


# What the three settings of the super-win rule ask for, by position:
# (needs the fastest lap, needs pole). Read by position like a switch, so
# Settings can reword the options without changing what they mean.
SUPER_WIN_RULES = [(True, False), (False, True), (True, True)]


def super_win_rule(season_id):
    """(needs_fastest_lap, needs_pole) in one season, as its rules stand:
    the season's own setting, else its era's, else the first option -
    a win with the fastest lap, the user's own definition (2026-11-15)."""
    cache = g.setdefault("_super_cache", {})
    if season_id not in cache:
        rule = rule_by_key("super_win")
        opts = rule_options(rule) if rule is not None else []
        value = season_rule_value(season_id, "super_win")
        i = opts.index(value) if value in opts else 0
        cache[season_id] = SUPER_WIN_RULES[i] if i < len(SUPER_WIN_RULES) else SUPER_WIN_RULES[0]
    return cache[season_id]


def super_win_label(season_id):
    """The super-win rule of a season, in the words Settings gives it."""
    rule = rule_by_key("super_win")
    opts = rule_options(rule) if rule is not None else []
    value = season_rule_value(season_id, "super_win")
    return value if value in opts else (opts[0] if opts else "Win and fastest lap")


app.jinja_env.globals["super_win_label"] = super_win_label


def is_super_win(rule, position, status, fastest_lap, start_position):
    """Whether one result is a super win under `rule` (super_win_rule()).
    The one place that answers it: the season's entry, Compare, the hub,
    the constructor's page and the licence all ask here. A pole is
    starting position 1; a result with no starting position recorded has
    no pole."""
    if status != "classified" or position != 1:
        return False
    needs_fl, needs_pole = rule
    return (bool(fastest_lap) or not needs_fl) and (start_position == 1 or not needs_pole)


def points_for_position(pos, scheme):
    if pos is None or pos < 1 or pos > len(scheme):
        return 0
    return scheme[pos - 1]


# ---------------------------------------------------------------------------
# Standings computation
# ---------------------------------------------------------------------------
def compute_standings(season_id, fraction=1.0, upto=None):
    """
    Compute driver and team standings for a season, using only the first
    ceil(total_races * fraction) races by round order.  Returns
    (driver_rows, team_rows, races_used, races_total).

    `upto` names a round count outright and wins over `fraction`. A
    fraction can only say "the first ceil(n x f) rounds", so "the
    standings after round six" could not be asked for - and that is
    exactly what the season page's progressive leaderboards are.
    """
    import math
    db = get_flask_db()
    # Full-distance standings are asked for over and over in one request:
    # every staff member's prestige walks their seasons, and each walk
    # recomputed the same season from scratch. Memoised per request, which
    # took the staff list from 4.3s to well under one. The interval views
    # (a quarter, a half) are rare and not worth caching.
    cache = None
    if fraction == 1.0 and upto is None:
        cache = g.setdefault("_standings_cache", {})
        if season_id in cache:
            return cache[season_id]
    # A cancelled round was never run: it is not one of the rounds a
    # season is scored over, or one a quarter-distance table counts.
    races = db.execute(
        "SELECT id FROM race WHERE season_id = ? AND is_cancelled = 0 "
        "ORDER BY round_number", (season_id,)
    ).fetchall()
    total = len(races)
    if total == 0:
        empty = ([], [], 0, 0)
        if cache is not None:
            cache[season_id] = empty
        return empty
    used = (max(1, min(int(upto), total)) if upto
            else max(1, math.ceil(total * fraction)))
    race_ids = [r["id"] for r in races[:used]]
    marks = ",".join("?" * len(race_ids))
    # In round order. The team printed beside a driver is the one they
    # LAST raced for; with no order it was whichever result the database
    # happened to return first, which nothing had tested because nobody
    # has changed seat mid-season yet.
    results = db.execute(f"""
        SELECT rr.*, driver.full_name AS driver_name,
               te.team_name, te.color_primary, te.id AS te_id
        FROM race_result rr
        JOIN race ra ON ra.id = rr.race_id
        JOIN driver ON rr.driver_id = driver.id
        JOIN team_entry te ON rr.team_entry_id = te.id
        WHERE rr.race_id IN ({marks})
        ORDER BY ra.round_number, rr.id
    """, race_ids).fetchall()
    scheme = points_scheme(season_id)
    fl_on, _pen_on = season_scoring(season_id)

    drivers, teams = {}, {}
    for r in results:
        pts = points_for_position(r["finish_position"], scheme) \
            if r["status"] == "classified" else 0
        # A fastest lap is worth a point where the season says so. The
        # bonus is only ever awarded to a classified finisher.
        if fl_on and r["status"] == "classified" and r["fastest_lap"]:
            pts += 1
        d = drivers.setdefault(r["driver_id"], {
            "id": r["driver_id"], "name": r["driver_name"],
            "points": 0, "wins": 0, "podiums": 0, "races": 0, "places": {},
        })
        d["team"], d["color"] = r["team_name"], r["color_primary"]
        d["points"] += pts
        d["races"] += 1
        if r["status"] == "classified" and r["finish_position"]:
            p = r["finish_position"]
            d["places"][p] = d["places"].get(p, 0) + 1
        if r["finish_position"] == 1 and r["status"] == "classified":
            d["wins"] += 1
        if r["finish_position"] is not None and r["finish_position"] <= 3 \
                and r["status"] == "classified":
            d["podiums"] += 1

        t = teams.setdefault(r["te_id"], {
            "id": r["te_id"], "name": r["team_name"],
            "color": r["color_primary"],
            "points": 0, "wins": 0, "podiums": 0, "places": {},
        })
        t["points"] += pts
        if r["status"] == "classified" and r["finish_position"]:
            p = r["finish_position"]
            t["places"][p] = t["places"].get(p, 0) + 1
        if r["finish_position"] == 1 and r["status"] == "classified":
            t["wins"] += 1
        if r["finish_position"] is not None and r["finish_position"] <= 3 \
                and r["status"] == "classified":
            t["podiums"] += 1

    out = (rank_by_countback(drivers.values()),
           rank_by_countback(teams.values()), used, total)
    if cache is not None:
        cache[season_id] = out
    return out


def rank_by_countback(rows):
    """Rows in finishing order, each given its `rank`.

    Points decide. Level on points, a COUNTBACK of finishing places
    decides: most wins, then most second places, then most thirds, and so
    on down the field - the user's rule, recorded 2026-11-15. Until then
    the order was points, wins, podiums and then the driver's NAME, and
    fifteen final places in the history rested on the alphabet; in three
    of them it handed two drivers with the same points, wins and podiums
    different licence points.

    Rows level on every place SHARE the place: both carry the same
    `rank`, `level` is True on each, and the next row's rank skips (1, 2,
    2, 4). They are listed by name, which decides the order on the page
    and nothing else. Each row needs `points`, `places` ({position:
    count}, classified finishes only) and `name`.
    """
    rows = list(rows)
    deepest = max([p for r in rows for p in r["places"]] or [0])

    def standing(r):
        return (-r["points"],) + tuple(-r["places"].get(p, 0)
                                       for p in range(1, deepest + 1))

    rows.sort(key=lambda r: (standing(r), r["name"]))
    for i, r in enumerate(rows):
        same = i > 0 and standing(rows[i - 1]) == standing(r)
        r["rank"] = rows[i - 1]["rank"] if same else i + 1
        r["level"] = same
        if same:
            rows[i - 1]["level"] = True
    return rows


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


def invalidate_standings():
    """Drop the per-request standings cache.

    Anything that writes race_result must call this, or a later read in
    the same request would answer from before the write. Cheap insurance:
    the cache only has to survive a single request to do its job.
    """
    g.pop("_standings_cache", None)
    g.pop("_ranks_cache", None)
    g.pop("_scheme_cache", None)
    g.pop("_scoring_cache", None)
    g.pop("_threshold_cache", None)
    g.pop("_ledger_cache", None)
    g.pop("_super_cache", None)
    # Rules feed the scoring too: a season's rule values, and the catalogue
    # they are read through.
    g.pop("_rule_value_cache", None)
    g.pop("_rule_catalogue", None)
    g.pop("_year_order", None)
    g.pop("_staff_prestige", None)
    g.pop("season_titles", None)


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

def money_on():
    """True when the money rules are in play.

    Money - salaries, budgets, loans, prize money, driver value - is a
    layer on top of the record, and it has never been fed: every salary
    is 0 and there is no loan. It is parked behind one switch in Settings
    (the user's decision, 2026-11-16). Parked, ending a season changes no
    budget and no driver's value; what is stored is still shown.
    """
    return get_setting("money_on") == "1"


def recompute_driver_stats(driver_ids=None):
    """Rebuild drivers' cached career totals from the results themselves.

    Recomputed from every result the driver has, not added to what is
    stored. Incrementing drifts: a season ended twice counts twice, an
    edited result is never subtracted, and an import that writes totals
    directly is overwritten by the next increment. Sixty-six of
    eighty-three drivers once disagreed with their own results that way.
    With no ids, every driver.
    """
    db = get_flask_db()
    sql = """
        UPDATE driver SET
            stat_races   = (SELECT COUNT(*) FROM race_result
                            WHERE driver_id = driver.id),
            stat_wins    = (SELECT COUNT(*) FROM race_result
                            WHERE driver_id = driver.id AND finish_position = 1
                              AND status = 'classified'),
            stat_podiums = (SELECT COUNT(*) FROM race_result
                            WHERE driver_id = driver.id AND finish_position <= 3
                              AND status = 'classified'),
            stat_dnf     = (SELECT COUNT(*) FROM race_result
                            WHERE driver_id = driver.id AND status = 'DNF')
    """
    if driver_ids is None:
        db.execute(sql)
        return
    for did in set(driver_ids):
        db.execute(sql + " WHERE id = ?", (did,))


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

@app.route("/")
def index():
    """Command Centre dashboard: championship timeline, live sessions,
    standings and stat widgets — all draggable/editable client-side."""
    db = get_flask_db()
    years = db.execute("SELECT * FROM year ORDER BY year_number").fetchall()
    year_index = {c["id"]: i for i, c in enumerate(years)}
    current_year = years[-1] if years else None
    current_year_i = len(years) - 1 if years else 0

    # Championship spans across years (founding -> latest activity). No seasons.
    champ_rows = db.execute("""
        SELECT championship.id, championship.name, championship.tier,
               MIN(year.id) AS first_year, MAX(year.id) AS last_year,
               COUNT(DISTINCT season.id) AS season_count
        FROM championship
        LEFT JOIN era    ON era.championship_id = championship.id
        LEFT JOIN season ON season.era_id = era.id
        LEFT JOIN year  ON season.year_id = year.id
        GROUP BY championship.id
        ORDER BY championship.tier, championship.name
    """).fetchall()
    champ_spans = []
    for c in champ_rows:
        if c["first_year"] is None:
            continue
        start = year_index.get(c["first_year"], 0)
        end = year_index.get(c["last_year"], start)
        champ_spans.append({
            "id": c["id"], "name": c["name"],
            "tier": c["tier"] if c["tier"] in LEAGUES else 3,
            "start": start, "span": end - start + 1,
            "season_count": c["season_count"] or 0,
        })

    live_sessions = db.execute("""
        SELECT season.*, era.name AS era_name, year.name AS year_name,
               championship.name AS champ_name, championship.tier AS champ_tier,
               (SELECT COUNT(*) FROM race WHERE race.season_id = season.id) AS race_count,
               (SELECT COUNT(*) FROM team_entry WHERE team_entry.season_id = season.id) AS team_count
        FROM season
        JOIN era   ON season.era_id  = era.id
        JOIN year ON season.year_id = year.id
        JOIN championship ON era.championship_id = championship.id
        WHERE season.is_completed = 0
        ORDER BY year.year_number DESC, championship.tier, season.season_number
        LIMIT 8
    """).fetchall()

    championships = db.execute("""
        SELECT championship.*,
               (SELECT COUNT(*) FROM era JOIN season ON season.era_id = era.id
                WHERE era.championship_id = championship.id) AS season_count,
               (SELECT COUNT(*) FROM era
                WHERE era.championship_id = championship.id) AS era_count,
               (SELECT COUNT(DISTINCT te.franchise_id) FROM team_entry te
                  JOIN season ON season.id = te.season_id
                  JOIN era ON era.id = season.era_id
                WHERE era.championship_id = championship.id) AS team_count,
               (SELECT COUNT(*) FROM race
                  JOIN season ON season.id = race.season_id
                  JOIN era ON era.id = season.era_id
                WHERE era.championship_id = championship.id) AS race_count,
               (SELECT MIN(year.name) FROM era
                  JOIN season ON season.era_id = era.id
                  JOIN year ON season.year_id = year.id
                WHERE era.championship_id = championship.id) AS founded_year,
               (SELECT COUNT(*) FROM season
                  JOIN era ON era.id = season.era_id
                WHERE era.championship_id = championship.id
                  AND season.is_completed = 0)               AS live_seasons
        FROM championship ORDER BY tier, name
    """).fetchall()

    # "Nothing coming up" has three causes and they are not the same
    # thing: no season running, a running season with no calendar yet, or
    # every scheduled round already scored. The panel used to assert the
    # third whatever the truth was.
    running = db.execute("""
        SELECT season.id, season.season_number, championship.name AS champ_name,
               (SELECT COUNT(*) FROM race WHERE race.season_id = season.id) AS rounds
        FROM season JOIN era ON era.id = season.era_id
        JOIN championship ON championship.id = era.championship_id
        WHERE season.is_completed = 0
    """).fetchall()
    live_season_count = len(running)
    seasons_without_rounds = ["%s S%s" % (r["champ_name"], r["season_number"])
                              for r in running if not r["rounds"]]

    cur_id = current_year["id"] if current_year else -1
    counts = {
        "circuits":      db.execute("SELECT COUNT(*) AS c FROM circuit").fetchone()["c"],
        "drivers":       db.execute("SELECT COUNT(*) AS c FROM driver").fetchone()["c"],
        "franchises":    db.execute("SELECT COUNT(*) AS c FROM franchise").fetchone()["c"],
        "manufacturers": db.execute("SELECT COUNT(*) AS c FROM manufacturer").fetchone()["c"],
        "teams":         db.execute("SELECT COUNT(*) AS c FROM team_entry").fetchone()["c"],
        "seasons":       db.execute("SELECT COUNT(*) AS c FROM season").fetchone()["c"],
        "races_all":     db.execute(
            "SELECT COUNT(*) AS c FROM race WHERE is_cancelled = 0").fetchone()["c"],
        "races_year":   db.execute(
            "SELECT COUNT(*) AS c FROM race JOIN season ON race.season_id = season.id "
            "WHERE season.year_id = ?", (cur_id,)).fetchone()["c"],
        "championships": db.execute("SELECT COUNT(*) AS c FROM championship").fetchone()["c"],
        # Races actually run, not races scheduled: a round with no result
        # has not been raced.
        "races_run":     db.execute(
            "SELECT COUNT(DISTINCT race_id) AS c FROM race_result").fetchone()["c"],
    }

    # ── Coming up: the next unraced round of every running season ──
    # "Next" means the lowest round number with no result yet; a season with
    # every round scored has nothing coming and drops out.
    upcoming = db.execute("""
        SELECT race.id, race.round_number, race.laps_count, race.weather_tag,
               race.time_of_day,
               circuit.name AS circuit_name, circuit.length_km,
               circuit.circuit_type, circuit.layout_image,
               circuit.complexity_score, circuit.difficulty_score,
               season.id AS season_id, season.season_number,
               championship.name AS champ_name, championship.tier AS champ_tier,
               championship.accent_color, championship.logo_image,
               era.name AS era_name,
               (SELECT COUNT(*) FROM race r2 WHERE r2.season_id = season.id) AS rounds
        FROM race
        JOIN season ON season.id = race.season_id
        JOIN era ON era.id = season.era_id
        JOIN championship ON championship.id = era.championship_id
        JOIN circuit ON circuit.id = race.circuit_id
        WHERE season.is_completed = 0
          AND race.is_cancelled = 0
          AND NOT EXISTS (SELECT 1 FROM race_result rr WHERE rr.race_id = race.id)
          AND race.round_number = (
              SELECT MIN(r3.round_number) FROM race r3
              WHERE r3.season_id = season.id AND r3.is_cancelled = 0
                AND NOT EXISTS (SELECT 1 FROM race_result rr2 WHERE rr2.race_id = r3.id))
        ORDER BY championship.tier, championship.name
    """).fetchall()

    _, latest_picks, champ_tabs, worldwide = build_newsroom(db, pick_limit=6)
    stand = newsstand(db)

    return render_template(
        "index.html", tl=timeline_model(),
        years=years, current_year=current_year,
        current_year_i=current_year_i, champ_spans=champ_spans,
        live_season_count=live_season_count,
        seasons_without_rounds=seasons_without_rounds,
        first_without_rounds=next((r["id"] for r in running if not r["rounds"]), None),
        live_sessions=live_sessions, championships=championships, counts=counts,
        upcoming=upcoming, stand=stand,
        latest_picks=latest_picks, champ_tabs=champ_tabs, worldwide=worldwide,
    )


@app.route("/entry")
def entry():
    """Hub page linking to all entity management pages."""
    return render_template("entry.html")


# ---------------------------------------------------------------------------
# Nav hubs. The bar carries five destinations; two of them are groups with
# no page of their own, so each gets a landing page that counts what is
# inside it. Counts, not bare links: a hub that only lists names tells the
# reader nothing they could not guess from the menu.
# ---------------------------------------------------------------------------
def _hub_counts(db, spec):
    """[(label, blurb, icon, endpoint, count_sql)] -> rows with counts."""
    out = []
    for label, blurb, icon, endpoint, sql in spec:
        out.append({
            "label": label, "blurb": blurb, "icon": icon, "endpoint": endpoint,
            "count": db.execute(sql).fetchone()[0],
        })
    return out


@app.route("/world")
def world():
    """Everything that exists independently of a season."""
    db = get_flask_db()
    cards = _hub_counts(db, [
        ("Drivers", "The grid roster, numbers and career stats", "i-helmet",
         "list_drivers", "SELECT COUNT(*) FROM driver"),
        ("Constructors", "Lineages, every season they entered, and how "
                         "they passed on", "i-shield",
         "list_franchises", "SELECT COUNT(*) FROM franchise"),
        ("Staff", "CEOs and engineers, and where they served", "i-shield",
         "list_staff", "SELECT COUNT(*) FROM staff"),
        ("Circuits", "Tracks, layouts and lap records", "i-circuit",
         "list_circuits", "SELECT COUNT(*) FROM circuit"),
        ("Manufacturers", "Engine suppliers and what they powered", "i-factory",
         "list_manufacturers", "SELECT COUNT(*) FROM manufacturer"),
    ])
    return render_template("hub.html", hub={
        "eyebrow": "World", "title": "World registry", "accent": "",
        "sub": "The permanent record — everyone and everything that persists "
               "between seasons.",
    }, cards=cards)


@app.route("/paddock")
def paddock():
    """The dealings of a season: who signed for whom, and who borrowed.

    The teams themselves are not here. A season's team is one season of a
    constructor lineage, and is reached through its lineage or through
    its season - there is no list of them as things in their own right."""
    db = get_flask_db()
    cards = _hub_counts(db, [
        ("Contracts", "Who drove for whom, and in which seat", "i-contract",
         "list_contracts", "SELECT COUNT(*) FROM contract"),
        ("Loans", "The credit ledger", "i-loan",
         "list_loans", "SELECT COUNT(*) FROM loan"),
    ])
    return render_template("hub.html", hub={
        "eyebrow": "Paddock", "title": "Paddock", "accent": "",
        "sub": "The dealings of a season: who each constructor signed, and "
               "what it borrowed.",
    }, cards=cards)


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


def timeline_cards(m):
    """What the hover card shows: a season in a sentence, and two podiums.

    Only the timeline page asks for this. It walks compute_standings for
    every season on the stage, which is the same work the championship
    hub already does for one series, memoised per request.
    """
    cards = {}
    for L in m["lanes"]:
        logo = str(badge(L["row"], "name", 34, L["accent"]))
        for s in L["seasons"]:
            drivers, teams, _, _ = compute_standings(s["id"])
            cards[str(s["id"])] = {
                "champ": L["name"], "league": L["league"],
                "leagueColor": LEAGUES[L["tier"]][1], "accent": L["accent"],
                "logo": logo, "n": s["n"], "year": s["year"],
                "era": s["era"], "eraColor": s["color"], "live": s["live"],
                "summary": s["summary"],
                # Season pictures first; the championship's own are the
                # fallback so a card is never a blank rectangle.
                "pics": s["pics"] or L["pics"],
                "showcar": str(showcar_svg(L["showcar"], L["accent"], 420)),
                "podD": [{"name": r["name"], "sub": r["team"] or "",
                          "pts": r["points"], "href": url_for("driver_profile", did=r["id"])}
                         for r in drivers[:3]],
                "podT": [{"name": r["name"], "sub": "",
                          "pts": r["points"], "href": url_for("team_profile", tid=r["id"])}
                         for r in teams[:3]],
                "href": url_for("season_detail", sid=s["id"]),
            }
    return cards

@app.route("/timeline")
def timeline():
    db = get_flask_db()
    m = timeline_model()
    live = sum(1 for L in m["lanes"] for s in L["seasons"] if s["live"])
    longest = max((L["count"] for L in m["lanes"]), default=0)
    stats = [
        ("Years",         len(m["years"]),                       None),
        ("Championships", len(m["lanes"]),                       url_for("list_championships")),
        ("Seasons",       sum(L["count"] for L in m["lanes"]),   url_for("timeline")),
        ("Eras",          db.execute("SELECT COUNT(*) c FROM era").fetchone()["c"],
                                                                 url_for("list_eras")),
        ("Running now",   live,                                  None),
        ("Longest run",   longest,                               None),
    ]
    # The fallback wallpaper: each series' own car, drawn once here
    # rather than N times in the template, and swapped by the script as
    # the pointer moves between lanes.
    blueprints = {str(L["id"]): str(showcar_svg(L["showcar"], L["accent"], 1100))
                  for L in m["lanes"]}
    return render_template("timeline.html", m=m, stats=stats,
                           blueprints=blueprints, cards=timeline_cards(m))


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

def gallery_for(championship_id=None, season_id=None):
    """Every picture attached to one championship or one season."""
    db = get_flask_db()
    if season_id:
        return db.execute(
            "SELECT * FROM gallery_image WHERE season_id = ? "
            "ORDER BY sort_order, id", (season_id,)).fetchall()
    return db.execute(
        "SELECT * FROM gallery_image WHERE championship_id = ? "
        "ORDER BY sort_order, id", (championship_id,)).fetchall()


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
def export_index():
    """Getting a copy out, in two formats."""
    db = get_flask_db()
    tables = []
    for name in _table_names(db):
        tables.append((name, db.execute("SELECT COUNT(*) FROM %s" % name).fetchone()[0]))
    size = os.path.getsize(DATABASE_PATH) if os.path.exists(DATABASE_PATH) else 0
    return render_template("export.html", tables=tables, db_size=size,
                           db_path=DATABASE_PATH)


@app.route("/export/database")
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
    ]))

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
         "Invented characters are deliberately unset; this is not all backlog."),
        ("Fastest laps recorded",
         q("SELECT COUNT(DISTINCT race.id) FROM race WHERE race.is_cancelled = 0 AND NOT EXISTS "
           "(SELECT 1 FROM race_result rr WHERE rr.race_id = race.id AND rr.fastest_lap = 1)"),
         q("SELECT COUNT(*) FROM race WHERE is_cancelled = 0"), url_for("bulk_fastest_laps"),
         "Super wins cannot be counted for a race with no fastest lap."),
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
         "scratchpad/clear_arbitrary.py removes every one of them."),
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
def data_health():
    """What is missing, what contradicts itself, and where to fix it."""
    groups = health_checks()
    contradictions = sum(c[1] for c in groups[0][3])
    return render_template("health.html", groups=groups,
                           contradictions=contradictions)


# ===========================================================================
#  COMPARISON
# ===========================================================================

def season_titles():
    """Who won each completed season, cached for the request.

    Both titles come from the same pass so they cannot disagree, and the
    constructors' order respects a recorded wcc_position wherever one
    exists — the same rule the championship hub follows.
    """
    if "season_titles" in g:
        return g.season_titles
    db = get_flask_db()
    out = {}
    for s in db.execute("SELECT id, is_completed FROM season"):
        d, t, _u, total = compute_standings(s["id"])
        if not total:
            continue
        trank, torder = constructor_ranks(s["id"], t)
        wcc = torder[0] if torder else None
        out[s["id"]] = {
            "done": bool(s["is_completed"]),
            "wdc": d[0]["id"] if d and s["is_completed"] else None,
            "wcc": wcc if s["is_completed"] else None,
            "drank": {r["id"]: r["rank"] for r in d},
            "trank": trank,
        }
    g.season_titles = out
    return out


# The shared vocabulary. Both kinds are measured the same way wherever
# the measure means the same thing; a row that only applies to one kind
# carries `only`.
COMPARE_METRICS = [
    ("titles",   "Titles",          "higher", None,
     "Seasons finished top of the championship"),
    ("crowns",   "Crown Championships", "higher", "constructors",
     "Both titles in one season"),
    ("wins",     "Wins",            "higher", None, "Race wins"),
    ("supers",   "Super wins",      "higher", None, "A win that meets its season's super-win rule"),
    ("podiums",  "Podiums",         "higher", None, "Finishes in the top three"),
    ("one_two",  "One-twos",        "higher", "constructors",
     "Both cars first and second in one race"),
    ("dbl",      "Double podiums",  "higher", "constructors",
     "Both cars on the podium in one race"),
    ("fl",       "Fastest laps",    "higher", "drivers", "Fastest lap of a race"),
    ("races",    "Starts",          "higher", None, "Entries in a classified race"),
    ("dnf",      "DNFs",            "lower",  "drivers", "Races not finished"),
    ("seasons",  "Seasons",         "higher", None, "Seasons with at least one start"),
    ("best_pos", "Best finish",     "lower",  None, "Best single race result"),
    ("win_rate", "Win rate",        "higher", None, "Wins as a share of starts"),
    ("pod_rate", "Podium rate",     "higher", None, "Podiums as a share of starts"),
]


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
                   race.season_id, championship.id AS champ_id,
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
    if fastest:
        e["fl"] += 1
    if cls and pos:
        if pos == 1:
            e["wins"] += 1
            c["wins"] += 1
            if is_super_win(super_win_rule(r["season_id"]), pos, r["status"],
                            fastest, r["start_position"]):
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
def compare():
    """Two to four drivers, or two to four constructors, side by side."""
    kind = request.args.get("kind", "drivers")
    kind = kind if kind in ("drivers", "constructors") else "drivers"
    raw = request.args.getlist("id", type=int)
    ids = list(dict.fromkeys(raw))[:4]
    db = get_flask_db()
    entities = (_compare_drivers(ids) if kind == "drivers"
                else _compare_constructors(ids)) if ids else []

    # Every season either side of the comparison has raced in, so the
    # position strips line up column to column.
    season_ids = sorted({sid for e in entities for sid in e["pos"]})
    seasons = []
    if season_ids:
        marks = ",".join("?" * len(season_ids))
        seasons = db.execute(f"""
            SELECT season.id, season.season_number, championship.name AS champ_name,
                   championship.id AS champ_id, championship.tier AS champ_tier
            FROM season JOIN era ON era.id = season.era_id
            JOIN championship ON championship.id = era.championship_id
            WHERE season.id IN ({marks})
            ORDER BY championship.tier, championship.name, season.season_number
        """, season_ids).fetchall()

    metrics = [m for m in COMPARE_METRICS if m[3] in (None, kind)]
    best = {}
    for key, _label, dirn, _only, _tip in metrics:
        vals = [e[key] for e in entities if e[key] is not None]
        if vals:
            best[key] = min(vals) if dirn == "lower" else max(vals)

    choices = (db.execute("SELECT id, full_name AS name FROM driver ORDER BY full_name")
               if kind == "drivers" else
               db.execute("SELECT id, original_name AS name FROM franchise ORDER BY original_name")
               ).fetchall()
    return render_template("compare.html", kind=kind, entities=entities,
                           metrics=metrics, best=best, seasons=seasons,
                           choices=choices, ids=ids)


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
def bulk_index():
    """Where to go to fill something in across the board."""
    return render_template("bulk.html", gaps=_bulk_gaps(get_flask_db()))


@app.route("/bulk/fastestlaps", methods=["GET", "POST"])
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
    return render_template("bulk_fastestlaps.html", seasons=seasons, rounds=rounds,
                           season_id=season_id, current=current,
                           current_fl_on=season_scoring(season_id)[0] if current else False)


@app.route("/bulk/liveries", methods=["GET", "POST"])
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
    return render_template("bulk_liveries.html", rows=rows)


@app.route("/bulk/circuits", methods=["GET", "POST"])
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
    return render_template("bulk_circuits.html", circuits=circuits)


@app.route("/bulk/laps", methods=["GET", "POST"])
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
    return render_template("bulk_laps.html", seasons=seasons, races=races,
                           season_id=season_id, current=current)


# ===========================================================================
#  GLOSSARY
# ===========================================================================

# The words the app uses for things that overlap, and what each one means
# on its own. Grouped, because "team" is ambiguous until you know which of
# three levels is meant.
GLOSSARY = [
    ("The shape of time", "i-year", [
        ("Year", "The top-level unit of time, divided into quarters Q1–Q4. "
                  "Everything is dated by year and quarter, not by year."),
        ("Championship", "A racing series with its own rules and a league "
                         "level — Formula X, Formula S."),
        ("Era", "A preset inside one championship: the car spec, the points "
                "scoring and the rules its seasons play by. It has no dates "
                "of its own - it runs from its first season to its last. "
                "Eras colour the timeline."),
        ("Season", "One championship year. Belongs to an era and plays by "
                   "its preset, except for anything it changes for itself - "
                   "those show highlighted on its edit page. Starts and ends "
                   "at a year and quarter."),
        ("Round", "One race in a season's calendar. A round with no result "
                  "has not been run yet."),
    ]),
    ("Who races", "i-shield", [
        ("Constructor lineage", "The permanent identity — the whole thing, "
            "across every rename and every championship. This is what a "
            "constructor's totals belong to, and what the Constructors page "
            "lists. Called a lineage because it survives its own names. It "
            "is the only one of the three with a list of its own: there is "
            "no list of teams."),
        ("Team entry", "One run of seasons the lineage raced under a single "
            "name. Alpine and Renault Sport are two entries of one lineage; "
            "a title sponsor joining the name does not start a new one. Each "
            "entry has its own colours and its own share of the record. It "
            "has no page: it is a panel on its lineage's page."),
        ("Season entry", "One season of a lineage, carrying that season's "
            "budget, livery, manufacturer, car and line-up. Changing engine "
            "supplier between seasons makes a new season entry, never an "
            "edit to the last one. It is a page under its lineage, reached "
            "from the lineage's Season entries or from the season it was "
            "entered in - never from a list of its own."),
        ("Manufacturer", "The engine supplier. A manufacturer powers teams; "
            "it does not enter the championship itself."),
        ("Driver contract", "One driver at one season entry: the seat, the "
            "role, the race number and the salary for that season."),
        ("Succession", "One lineage taking over another — a buyout or a slot "
            "handover — where the successor starts its own ledger. Shown as "
            "a chain on the lineage page, and not the same as a rename."),
    ]),
    ("How results are counted", "i-trophy", [
        ("WDC", "The drivers' championship: the driver who finished a season "
                "top of the points."),
        ("WCC", "The constructors' championship: the season entry that "
                "finished top. Where the source documents record a final position, "
                "that record is the truth and the app follows it."),
        ("Crown Championship", "Both titles in one season - the drivers' "
                  "champion raced for the team that also won the "
                  "constructors'. The full name is the term: \"crown\" on its "
                  "own says nothing, and never means a single title. Where the "
                  "double is already clear, the histories shorten it to a "
                  "capitalised Crown - \"their second Crown\". Shown as the "
                  "deeper gold cell in a season grid."),
        ("Super win", "A win taken with the fastest lap of the race - unless the "
            "season says otherwise. Its Super win rule can make it a win from "
            "pole, or a win from pole with the fastest lap. A super win pays "
            "more licence points than a win."),
        ("Penalty points", "A tally kept against a driver, apart from "
            "championship points, which it never touches. Reach the "
            "season's ban threshold and the driver finishes the season but "
            "misses the next one of that championship - and one more for "
            "each further threshold reached before the season ends: with a "
            "threshold of 5, ten points is two seasons out. Ordinarily a "
            "season counts its own and everybody starts the next on "
            "nothing; in an era whose points last a year, each one counts "
            "for a year from the round it was earned in - through that same "
            "round of the next season - so a driver can reach the threshold "
            "sooner. There, reaching it wipes the driver's points when that "
            "season ends, so none of them is carried into the next."),
        ("Podium", "A finish in the top three. The breakdown by gold, silver "
                   "and bronze is on hover wherever a podium count appears."),
        ("SLP", "Super Licence points, earned per result and accumulating "
                "over a career. They gate entry to the higher leagues."),
        ("Prestige", "A computed standing for a lineage or a staff member, "
                     "derived from titles, wins and longevity."),
        ("League level", "Masterclass down to Experimental. The level sets a "
                         "championship's champion points and prize money."),
    ]),
]


@app.route("/glossary")
def glossary():
    """What each word means, since several of them are nearly the same."""
    return render_template("glossary.html", groups=GLOSSARY)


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


@app.route("/championships")
def list_championships():
    db = get_flask_db()
    rows = db.execute(CHAMP_SQL + " ORDER BY tier, sort_order, name").fetchall()
    columns = {t: [] for t in LEAGUES}
    for r in rows:
        columns[r["tier"] if r["tier"] in LEAGUES else 3].append(r)
    return render_template("championships.html", championships=rows,
                           columns=columns, league_rules=league_rules(),
                           counts=hero_counts(db))


@app.route("/championships/tiers", methods=["POST"])
def set_championship_tiers():
    """The league columns, after a drag. Body: {"columns": {tier: [ids]}}.

    Every column is sent, not just the two that changed, so the order and
    the tier are written together and a stale page cannot half-apply."""
    data = request.get_json(silent=True) or {}
    cols = data.get("columns") or {}
    db = get_flask_db()
    updated = 0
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
            db.execute("UPDATE championship SET tier = ?, sort_order = ? WHERE id = ?",
                       (tier, order, cid))
            updated += 1
    db.commit()
    return jsonify(ok=True, updated=updated)


@app.route("/championships/<int:cid>")
def championship_hub(cid):
    """Everything one championship is: its timeline, every constructor and
    driver that ever raced in it, its circuits, showcars and records.

    Standings are computed once per season here and every table reads
    from that, so a driver's WDC position and a team's WCC position in the
    same season always agree with each other and with the season page."""
    import collections
    db = get_flask_db()
    ch = db.execute(CHAMP_SQL + " WHERE championship.id = ?", (cid,)).fetchone()
    if ch is None:
        flash("Championship not found.", "alert")
        return redirect(url_for("list_championships"))
    lg = LEAGUES.get(ch["tier"], LEAGUES[3])

    seasons = db.execute("""
        SELECT season.*, era.id AS era_id, era.name AS era_name,
               year.name AS year_name
        FROM season
        JOIN era   ON era.id = season.era_id
        JOIN year ON year.id = season.year_id
        WHERE era.championship_id = ?
        ORDER BY season.season_number, season.id
    """, (cid,)).fetchall()
    eras = db.execute(
        "SELECT * FROM era WHERE championship_id = ? ORDER BY start_year_id, id",
        (cid,)).fetchall()
    era_color = {e["id"]: ERA_PALETTE[i % len(ERA_PALETTE)] for i, e in enumerate(eras)}
    snum = {s["id"]: s["season_number"] for s in seasons}
    latest = seasons[-1] if seasons else None
    live_ids = {s["id"] for s in seasons if not s["is_completed"]}

    # The documents recorded a final WCC position for most Formula X
    # seasons. Where one exists it is the truth and compute_standings is
    # only a reconstruction, which can disagree: season 3 puts McLaren top
    # on reconstructed points but second in the record. Letting the two
    # sources diverge printed a 2 in the grid and a crown beside it, so the
    # recorded order now decides the rank, the title and the crown alike.
    stored_wcc = {}
    for r in db.execute("""
        SELECT te.id, te.season_id, te.wcc_position
        FROM team_entry te
        JOIN season ON season.id = te.season_id
        JOIN era    ON era.id = season.era_id
        WHERE era.championship_id = ? AND te.wcc_position IS NOT NULL
    """, (cid,)):
        stored_wcc.setdefault(r["season_id"], {})[r["id"]] = r["wcc_position"]

    # ── Standings, once per season ────────────────────────────────────
    st = {}
    for s in seasons:
        d, t, _used, total = compute_standings(s["id"])
        done = bool(s["is_completed"])
        trank, torder = constructor_ranks(s["id"], t)
        champion = torder[0] if torder else None
        st[s["id"]] = {
            "drank": {r["id"]: r["rank"] for r in d},
            "dpts":  {r["id"]: r["points"] for r in d},
            "trank": trank,
            "tpts":  {r["id"]: r["points"] for r in t},
            "wdc": d[0]["id"] if d and done else None,
            "wcc": champion if done else None,
            "raced": total > 0,
        }

    # ── Results, once ─────────────────────────────────────────────────
    res = db.execute("""
        SELECT rr.race_id, rr.team_entry_id, rr.driver_id, rr.finish_position,
               rr.status, rr.fastest_lap, rr.start_position,
               race.season_id, race.circuit_id, race.round_number,
               te.franchise_id
        FROM race_result rr
        JOIN race   ON race.id = rr.race_id
        JOIN season ON season.id = race.season_id
        JOIN era    ON era.id = season.era_id
        JOIN team_entry te ON te.id = rr.team_entry_id
        WHERE era.championship_id = ?
    """, (cid,)).fetchall()

    # The champion driver's team that season: the entry they started for
    # most. A crown is that entry also topping the team standings.
    starts = {}
    for r in res:
        starts.setdefault((r["season_id"], r["driver_id"]),
                          collections.Counter())[r["team_entry_id"]] += 1
    for sid, S in st.items():
        S["wdc_te"] = None
        if S["wdc"] and (sid, S["wdc"]) in starts:
            S["wdc_te"] = starts[(sid, S["wdc"])].most_common(1)[0][0]
        S["crown_te"] = S["wcc"] if S["wcc"] and S["wcc"] == S["wdc_te"] else None

    # ── Constructors: every lineage with an entry here ────────────────
    entries = db.execute("""
        SELECT te.*, franchise.original_name, franchise.status AS fr_status,
               franchise.logo_image AS fr_logo, franchise.country,
               season.season_number
        FROM team_entry te
        JOIN season    ON season.id = te.season_id
        JOIN era       ON era.id = season.era_id
        JOIN franchise ON franchise.id = te.franchise_id
        WHERE era.championship_id = ?
        ORDER BY season.season_number, te.id
    """, (cid,)).fetchall()
    cons = {}
    for e in entries:
        c = cons.setdefault(e["franchise_id"], {
            "id": e["franchise_id"], "name": e["team_name"],
            "original": e["original_name"], "country": e["country"],
            "cp": None, "cs": None, "ca": None, "logo": None,
            "entries": {}, "p1": 0, "p2": 0, "p3": 0, "super": 0,
            "one_two": 0, "dbl": 0, "crowns": 0, "titles": 0,
            "by_race": {}, "pos": {}, "active": False,
            "pb": 0, "pb_sid": None, "seasons": 0,
        })
        # The latest entry names and colours the row.
        c["name"] = e["team_name"]
        # Left unresolved here: the fallback hue is derived from the
        # constructor's final name, which is only known once every entry
        # has been seen.
        c["cp"] = e["color_primary"] or c["cp"]
        c["cs"] = e["color_secondary"] or c["cs"]
        c["ca"] = e["color_accent"] or c["ca"]
        c["logo"] = e["logo_image"] or e["fr_logo"] or c["logo"]
        c["entries"][e["season_id"]] = e["id"]
        c["seasons"] += 1
        if latest is not None and e["season_id"] == latest["id"] \
                and e["fr_status"] != "defunct":
            c["active"] = True
        S = st[e["season_id"]]
        # trank already carries the recorded position where there is one.
        pos = S["trank"].get(e["id"])
        if pos:
            c["pos"][e["season_id"]] = {
                "pos": pos, "live": e["season_id"] in live_ids,
                "super": S["crown_te"] == e["id"],
            }
        if S["wcc"] == e["id"]:
            c["titles"] += 1
        if S["crown_te"] == e["id"]:
            c["crowns"] += 1
        pts = S["tpts"].get(e["id"], 0)
        if c["pb_sid"] is None or pts > c["pb"]:
            c["pb"], c["pb_sid"] = pts, e["season_id"]

    # ── Drivers and per-race tallies ──────────────────────────────────
    drv = {}
    for r in res:
        cls = r["status"] == "classified"
        pos = r["finish_position"]
        c = cons.get(r["franchise_id"])
        d = drv.setdefault(r["driver_id"], {
            "id": r["driver_id"], "p1": 0, "p2": 0, "p3": 0, "super": 0,
            "fl": 0, "dnf": 0, "best": None, "best_n": 0, "races": 0,
            "pos": {}, "seasons": set(), "pb": 0, "pb_sid": None,
        })
        d["races"] += 1
        d["seasons"].add(r["season_id"])
        if r["status"] == "DNF":
            d["dnf"] += 1
        if r["fastest_lap"]:
            d["fl"] += 1
        if cls and pos:
            if pos <= 3:
                d[f"p{pos}"] += 1
                if c:
                    c[f"p{pos}"] += 1
            if is_super_win(super_win_rule(r["season_id"]), pos, r["status"],
                            r["fastest_lap"], r["start_position"]):
                d["super"] += 1
                if c:
                    c["super"] += 1
            if d["best"] is None or pos < d["best"]:
                d["best"], d["best_n"] = pos, 1
            elif pos == d["best"]:
                d["best_n"] += 1
            if c:
                c["by_race"].setdefault(r["race_id"], []).append(pos)
    for c in cons.values():
        c["cp"] = livery(c["cp"], c["name"])
        c["cs"] = c["cs"] or "#5d6378"
        c["ca"] = c["ca"] or "#00d4ff"
        for positions in c["by_race"].values():
            if 1 in positions and 2 in positions:
                c["one_two"] += 1
            if len([p for p in positions if p <= 3]) >= 2:
                c["dbl"] += 1
        c.pop("by_race")

    # Signed for the latest season — the drivers still on the grid, even
    # before that season has a result to its name.
    current_drivers = {r["driver_id"] for r in db.execute("""
        SELECT DISTINCT c.driver_id
        FROM contract c
        JOIN team_entry te ON te.id = c.team_entry_id
        WHERE te.season_id = ?
    """, (latest["id"] if latest is not None else -1,))}

    dinfo = {r["id"]: r for r in db.execute(
        "SELECT id, full_name, nationality, preferred_number FROM driver")}
    # The number a driver raced under here most often.
    dnum = {}
    for r in db.execute("""
        SELECT c.driver_id, c.race_number, COUNT(*) AS n
        FROM contract c
        JOIN team_entry te ON te.id = c.team_entry_id
        JOIN season ON season.id = te.season_id
        JOIN era ON era.id = season.era_id
        WHERE era.championship_id = ? AND c.race_number IS NOT NULL
        GROUP BY c.driver_id, c.race_number
        ORDER BY n DESC
    """, (cid,)):
        dnum.setdefault(r["driver_id"], r["race_number"])
    for d in drv.values():
        best, n = None, 0
        for sid in d["seasons"]:
            S = st[sid]
            p = S["drank"].get(d["id"])
            if p:
                d["pos"][sid] = {"pos": p, "live": sid in live_ids,
                                 "super": S["wdc"] == d["id"] and S["crown_te"] is not None}
                if sid not in live_ids:
                    if best is None or p < best:
                        best, n = p, 1
                    elif p == best:
                        n += 1
            pts = S["dpts"].get(d["id"], 0)
            if d["pb_sid"] is None or pts > d["pb"]:
                d["pb"], d["pb_sid"] = pts, sid
        d["wdc"], d["wdc_n"] = best, n
        info = dinfo.get(d["id"])
        d["name"] = info["full_name"] if info else "?"
        d["nat"] = info["nationality"] if info else None
        d["num"] = dnum.get(d["id"], info["preferred_number"] if info else None)
        d["titles"] = sum(1 for sid in d["seasons"] if st[sid]["wdc"] == d["id"])
        d["podiums"] = d["p1"] + d["p2"] + d["p3"]

    # Both tables read as a grid in motion rather than a hall of fame:
    # whoever is racing now comes first, in the order they finished the
    # last completed season. Everyone else follows in the order they left
    # — the most recent departures first, and within one season by where
    # they finished it.
    latest_done = next((x for x in reversed(seasons) if x["is_completed"]), None)
    done_sid = latest_done["id"] if latest_done else None

    def last_stint(posmap, seen):
        """(season number last raced, finishing position that season)."""
        sids = set(posmap) | set(seen or ())
        if not sids:
            return 0, 999
        last = max(sids, key=lambda x: snum.get(x, 0))
        p = posmap.get(last)
        return snum.get(last, 0), (p["pos"] if p else 999)

    def grid_key(active, posmap, seen, name):
        if active:
            p = posmap.get(done_sid)
            # On the grid but not in the last finished season: a new entry,
            # so it sits after the placed ones rather than at the top.
            return 0, (p["pos"] if p else 998), name.lower()
        num, pos = last_stint(posmap, seen)
        return 1, -num, pos, name.lower()

    constructors = sorted(cons.values(), key=lambda c: grid_key(
        c["active"], c["pos"], c["entries"], c["name"]))
    for d in drv.values():
        d["active"] = d["id"] in current_drivers
    drivers = sorted(drv.values(), key=lambda d: grid_key(
        d["active"], d["pos"], d["seasons"], d["name"]))

    # ── Circuits ──────────────────────────────────────────────────────
    races = db.execute("""
        SELECT race.id, race.circuit_id, race.laps_count, race.round_number,
               season.season_number
        FROM race
        JOIN season ON season.id = race.season_id
        JOIN era ON era.id = season.era_id
        WHERE era.championship_id = ?
    """, (cid,)).fetchall()
    visits, laps_at = {}, {}
    for r in races:
        visits.setdefault(r["circuit_id"], set()).add(r["season_number"])
        if r["laps_count"]:
            laps_at.setdefault(r["circuit_id"], collections.Counter())[r["laps_count"]] += 1
    wins_at, latest_win = {}, {}
    for r in res:
        if r["status"] == "classified" and r["finish_position"] == 1:
            wins_at.setdefault(r["circuit_id"], collections.Counter())[r["driver_id"]] += 1
            key = (snum[r["season_id"]], r["round_number"] or 0)
            if r["circuit_id"] not in latest_win or key > latest_win[r["circuit_id"]][:2]:
                latest_win[r["circuit_id"]] = (key[0], key[1], r["driver_id"], r["season_id"])
    circuits = []
    if visits:
        marks = ",".join("?" * len(visits))
        for c in db.execute(f"""
            SELECT circuit.*, d.full_name AS rec_driver, cyc.name AS rec_year
            FROM circuit
            LEFT JOIN driver d ON d.id = circuit.lap_record_driver_id
            LEFT JOIN year cyc ON cyc.id = circuit.lap_record_year_id
            WHERE circuit.id IN ({marks})
            ORDER BY circuit.name
        """, list(visits)):
            row = dict(c)
            row["iteration"] = circuit_iteration(c["name"])
            row["seasons"] = season_ranges(visits[c["id"]])
            row["visits"] = len(visits[c["id"]])
            row["laps"] = laps_at[c["id"]].most_common(1)[0][0] if c["id"] in laps_at else None
            top = wins_at.get(c["id"])
            if top:
                did, n = top.most_common(1)[0]
                row["most_wins"] = {"id": did, "name": dinfo[did]["full_name"] if did in dinfo else "?", "n": n}
                lw = latest_win[c["id"]]
                row["latest_win"] = {"id": lw[2], "name": dinfo[lw[2]]["full_name"] if lw[2] in dinfo else "?",
                                     "snum": lw[0], "sid": lw[3]}
            else:
                row["most_wins"] = row["latest_win"] = None
            circuits.append(row)

    # ── Timeline: this championship's window of the universe ──────────
    years = db.execute("SELECT * FROM year ORDER BY year_number").fetchall()
    cidx = {c["id"]: i for i, c in enumerate(years)}
    bounds = []
    for s in seasons:
        if s["year_id"] in cidx:
            bounds.append(cidx[s["year_id"]])
            bounds.append(cidx.get(s["end_year_id"], cidx[s["year_id"]]))
    for e in eras:
        for k in ("start_year_id", "end_year_id"):
            if e[k] in cidx:
                bounds.append(cidx[e[k]])
    lo, hi = (min(bounds), max(bounds)) if bounds else (0, max(len(years) - 1, 0))
    off = lo * 4
    bars = []
    for s in seasons:
        if s["year_id"] not in cidx:
            continue
        start = cidx[s["year_id"]] * 4 + ((s["start_quarter"] or 1) - 1) - off
        endc = s["end_year_id"] if s["end_year_id"] in cidx else s["year_id"]
        end = cidx[endc] * 4 + (s["end_quarter"] or 4) - off
        if end <= start:
            end = start + 1
        bars.append({"season_id": s["id"], "start": start, "span": end - start,
                     "label": f"S{s['season_number']}", "title": f"Season {s['season_number']} · {s['era_name']}",
                     "color": era_color[s["era_id"]], "completed": s["is_completed"]})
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
    era_bands = []
    for e in eras:
        own = [s for s in seasons if s["era_id"] == e["id"] and s["year_id"] in cidx]
        a = cidx[e["start_year_id"]] if e["start_year_id"] in cidx else \
            (min(cidx[s["year_id"]] for s in own) if own else None)
        z = cidx[e["end_year_id"]] if e["end_year_id"] in cidx else \
            (max(cidx.get(s["end_year_id"], cidx[s["year_id"]]) for s in own) if own else None)
        if a is None:
            continue
        if z is None or z < a:
            z = a
        era_bands.append({"id": e["id"], "name": e["name"], "color": era_color[e["id"]],
                          "start": a * 4 - off, "span": (z - a + 1) * 4})
    year_color = {}
    for band in era_bands:
        for q in range(band["start"], band["start"] + band["span"], 4):
            year_color.setdefault((q + off) // 4, band["color"])
    year_rows = [{"id": c["id"], "name": c["name"], "color": year_color.get(i)}
                  for i, c in enumerate(years) if lo <= i <= hi]

    # ── Showcars ──────────────────────────────────────────────────────
    showcars = db.execute("""
        SELECT cs.*, era.name AS era_name, season.season_number
        FROM champ_showcar cs
        LEFT JOIN era ON era.id = cs.era_id
        LEFT JOIN season ON season.id = cs.season_id
        WHERE cs.championship_id = ?
        ORDER BY cs.id DESC
    """, (cid,)).fetchall()
    current = None
    if latest is not None:
        current = next((s for s in showcars if s["season_id"] == latest["id"]), None) \
            or next((s for s in showcars if s["era_id"] == latest["era_id"] and not s["season_id"]), None)
    if current is None:
        current = next((s for s in showcars if not s["season_id"] and not s["era_id"]), None)

    # ── Points records ────────────────────────────────────────────────
    pb_drivers = [{"id": d["id"], "name": d["name"], "points": d["pb"],
                   "sid": d["pb_sid"], "snum": snum.get(d["pb_sid"])} for d in drv.values()]
    pb_teams = [{"id": c["id"], "name": c["name"], "points": c["pb"],
                 "sid": c["pb_sid"], "snum": snum.get(c["pb_sid"]), "cp": c["cp"]} for c in cons.values()]
    if latest is not None and not latest["is_completed"]:
        # Signed for the running season but yet to score: on the list at 0.
        for r in db.execute("""
            SELECT DISTINCT c.driver_id, driver.full_name
            FROM contract c
            JOIN team_entry te ON te.id = c.team_entry_id
            JOIN driver ON driver.id = c.driver_id
            WHERE te.season_id = ?
        """, (latest["id"],)):
            if r["driver_id"] not in drv:
                pb_drivers.append({"id": r["driver_id"], "name": r["full_name"], "points": 0,
                                   "sid": latest["id"], "snum": latest["season_number"]})
    pb_drivers.sort(key=lambda x: (-x["points"], x["name"]))
    pb_teams.sort(key=lambda x: (-x["points"], x["name"]))

    quick = [
        ("Seasons",      ch["season_count"],  "#seasons"),
        ("Eras",         ch["era_count"],     url_for("list_eras")),
        ("Constructors", ch["team_count"],    url_for("list_franchises")),
        ("Drivers",      ch["driver_count"],  url_for("list_drivers")),
        ("Races raced",  ch["race_count"],    url_for("list_races")),
        ("Circuits",     ch["circuit_count"], url_for("list_circuits")),
    ]
    # The season form lives here now, so the hub carries what it needs:
    # the rule catalogue, this series' own slug for the address hint, and
    # the last year on the calendar as the sensible default start.
    _bs, by_id = champ_slugs()
    last_year = db.execute(
        "SELECT MAX(year_number) AS n FROM year").fetchone()["n"]
    return render_template(
        "championship_hub.html", ch=ch, lg=lg, quick=quick,
        champ_slug=by_id.get(cid, ""),
        latest_year=last_year,
        tl=timeline_model(only_championship=cid),
        champ_images=gallery_for(championship_id=cid),
        seasons=seasons, eras=eras, era_color=era_color, latest=latest,
        year_rows=year_rows, bars=bars, lane_count=max(len(lane_ends), 1),
        era_bands=era_bands, constructors=constructors, drivers=drivers,
        circuits=circuits, showcars=showcars, current_showcar=current,
        pb_drivers=pb_drivers, pb_teams=pb_teams)


@app.route("/championships/<int:cid>/showcars/add", methods=["POST"])
def add_champ_showcar(cid):
    db = get_flask_db()
    key = request.form.get("showcar", "").strip() or None
    image = save_upload(request.files.get("image"), "showcar")
    if not key and not image:
        flash("Pick a blueprint or upload a photo of the car.", "warn")
        return redirect(url_for("championship_hub", cid=cid) + "#showcar")
    db.execute(
        "INSERT INTO champ_showcar (championship_id, era_id, season_id, label, showcar, image) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (cid, request.form.get("era_id", type=int) or None,
         request.form.get("season_id", type=int) or None,
         request.form.get("label", "").strip() or None, key, image))
    db.commit()
    flash("Showcar saved.", "ok")
    return redirect(url_for("championship_hub", cid=cid) + "#showcar")


@app.route("/championships/<int:cid>/showcars/<int:sid>/delete", methods=["POST"])
def delete_champ_showcar(cid, sid):
    db = get_flask_db()
    row = db.execute("SELECT image FROM champ_showcar WHERE id = ? AND championship_id = ?",
                     (sid, cid)).fetchone()
    if row is not None:
        delete_upload(row["image"])
        db.execute("DELETE FROM champ_showcar WHERE id = ?", (sid,))
        db.commit()
        flash("Showcar removed.", "ok")
    return redirect(url_for("championship_hub", cid=cid) + "#showcar")


@app.route("/championships/add", methods=["POST"])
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
            "SELECT logo_image, showcar_image, accent_color FROM championship WHERE id = ?",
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
        db.execute(
            "UPDATE championship SET name = ?, tier = ?, slp_rules_preset = ?, "
            "logo_image = ?, flavour_text = ?, showcar = ?, accent_color = ?, "
            "showcar_image = ? WHERE id = ?",
            (name, tier, slp, logo,
             request.form.get("flavour_text", "").strip() or None,
             request.form.get("showcar", "").strip() or None,
             posted_colour("accent_color", existing["accent_color"] if existing else None),
             car_img, cid),
        )
        db.commit()
        flash("Championship updated.", "ok")
        return redirect(url_for("list_championships"))
    row = db.execute("SELECT * FROM championship WHERE id = ?", (cid,)).fetchone()
    if row is None:
        flash("Championship not found.", "alert")
        return redirect(url_for("list_championships"))
    eras = get_flask_db().execute("""
        SELECT e.id, e.name, (SELECT COUNT(*) FROM season s WHERE s.era_id = e.id) AS n
        FROM era e WHERE e.championship_id = ? ORDER BY e.id""", (cid,)).fetchall()
    return render_template("edit_championship.html", championship=row, eras=eras)


@app.route("/championships/<int:cid>/delete", methods=["POST"])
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
def list_eras():
    """Every championship as a row across the years, its eras laid along it."""
    db = get_flask_db()
    m = timeline_model()
    lanes = {L["id"]: L for L in m["lanes"]}
    spans = era_spans()
    champs = db.execute("""
        SELECT * FROM championship ORDER BY sort_order, tier, name COLLATE NOCASE
    """).fetchall()
    eras = db.execute("SELECT * FROM era ORDER BY championship_id, id").fetchall()
    rows = []
    for c in champs:
        L = lanes.get(c["id"])
        placed = {e["id"]: e for e in (L["eras"] if L else [])}
        bars, unused = [], []
        for e in (e for e in eras if e["championship_id"] == c["id"]):
            p = placed.get(e["id"])
            item = {"era": e, "color": m["era_color"].get(e["id"], ERA_PALETTE[0]),
                    "span": spans.get(e["id"])}
            if p is not None:
                item["x"] = L["x"] + p["a"] * L["w"]
                item["w"] = max((p["b"] - p["a"]) * L["w"], 0.25)
                bars.append(item)
            else:
                unused.append(item)
        tier = c["tier"] if c["tier"] in LEAGUES else 3
        rows.append({"champ": c, "bars": bars, "unused": unused,
                     "accent": c["accent_color"] or LEAGUES[tier][1]})
    return render_template("eras.html", rows=rows, years=m["years"],
                           span=m["span"], now=m["now"], championships=champs,
                           era_count=len(eras),
                           seasons_covered=sum(s["n"] for s in spans.values()))


@app.route("/eras/add", methods=["POST"])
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
    return render_template("edit_era.html", era=era, championships=championships,
                           seasons=seasons, span=era_spans().get(eid),
                           rules=rule_rows(era_id=eid), departs=departs,
                           spec_fields=SPEC_FIELDS,
                           default_scheme=", ".join(str(p) for p in points_scheme()))


@app.route("/eras/<int:eid>/delete", methods=["POST"])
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
RULE_KINDS = {"switch": "Toggle", "choice": "Buttons",
              "scale": "Slider", "number": "Number"}
# Drawn inside another rule's row rather than listed on their own.
INLINE_RULES = ("penalty_threshold",)


def rule_options(rule):
    """A rule's options, in order. For a switch the first one is "on"."""
    return [o.strip() for o in (rule["options"] or "").split("|") if o.strip()]


def rule_catalogue(listed=True):
    """Every rule in Settings order. `listed` leaves out the ones drawn
    inside another rule's row - the ban threshold lives with Penalty points."""
    rows = g.get("_rule_catalogue")
    if rows is None:
        rows = get_flask_db().execute(
            "SELECT * FROM season_rule WHERE is_archived = 0 "
            "ORDER BY sort_order, id").fetchall()
        g._rule_catalogue = rows
    if listed:
        return [r for r in rows if r["rule_key"] not in INLINE_RULES]
    return rows


def rule_by_key(key):
    return next((r for r in rule_catalogue(listed=False)
                 if r["rule_key"] == key), None)


def _rule_values(table, owner, owner_id):
    if not owner_id:
        return {}
    return {r["rule_id"]: r["value"] for r in get_flask_db().execute(
        f"SELECT rule_id, value FROM {table} WHERE {owner} = ? "
        "AND value IS NOT NULL", (owner_id,))}


def era_rule_values(era_id):
    """{rule_id: value} - the era's preset."""
    return _rule_values("era_rule_value", "era_id", era_id)


def season_rule_overrides(season_id):
    """{rule_id: value} - only where the season departs from its era."""
    return _rule_values("season_rule_value", "season_id", season_id)


def season_rule_value(season_id, key):
    """The value a season plays by for one rule: its own, else its era's,
    else None. What the scoring reads."""
    cache = g.setdefault("_rule_value_cache", {})
    if (season_id, key) not in cache:
        rule, value = rule_by_key(key), None
        if rule is not None:
            row = get_flask_db().execute("""
                SELECT COALESCE(
                    (SELECT value FROM season_rule_value
                     WHERE season_id = s.id AND rule_id = ?),
                    (SELECT value FROM era_rule_value
                     WHERE era_id = s.era_id AND rule_id = ?)) AS v
                FROM season s WHERE s.id = ?""",
                (rule["id"], rule["id"], season_id)).fetchone()
            value = row["v"] if row else None
        cache[(season_id, key)] = value
    return cache[(season_id, key)]


def rule_is_on(rule, value):
    """True when a switch rule stands at its first option."""
    opts = rule_options(rule) if rule is not None else []
    return bool(opts) and value == opts[0]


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



# ---------------------------------------------------------------------------
# Values that were not typed by hand
#
# Placeholder data looks exactly like real data six months later, so it
# is written down rather than remembered. `derived` was read off
# something the user already wrote; `arbitrary` is fiction entered to
# make a feature testable, and /health counts it until it is gone.
# ---------------------------------------------------------------------------
def note_data(db, table, row_id, column, kind="arbitrary", note=None, stamp=None):
    """Record that one value was not entered by hand. Idempotent."""
    db.execute(
        "INSERT INTO data_note (table_name, row_id, column_name, kind, note, stamped) "
        "VALUES (?, ?, ?, ?, ?, ?) "
        "ON CONFLICT(table_name, row_id, column_name) DO UPDATE SET "
        "kind = excluded.kind, note = excluded.note, stamped = excluded.stamped",
        (table, row_id, column, kind, note,
         stamp or datetime.datetime.now().strftime("%Y-%m-%d")))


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

def penalty_kinds(include_archived=False):
    """The offence catalogue, heaviest first, archived ones last."""
    clause = "" if include_archived else "WHERE is_archived = 0"
    return get_flask_db().execute(
        "SELECT * FROM penalty_kind %s "
        "ORDER BY is_archived, points DESC, name COLLATE NOCASE" % clause
    ).fetchall()


def penalty_threshold(season_id):
    """Penalty points that earn a ban, or None where a season sets none."""
    cache = g.setdefault("_threshold_cache", {})
    if season_id not in cache:
        raw = season_rule_value(season_id, "penalty_threshold")
        try:
            n = int(raw) if raw is not None else None
        except ValueError:
            n = None
        cache[season_id] = n if n and n > 0 else None
    return cache[season_id]


def season_neighbours(sid, cid):
    """(previous, next) season of the same championship, by number.

    A season page is somewhere you arrive from the timeline and then walk
    along; making that walk go back through the timeline every time is
    the kind of friction a hub is supposed to remove. The ban needs it
    too: "the next season of that championship" is the next one that
    EXISTS, not the next number, so a gap in the numbering cannot serve
    a ban twice or skip it.
    """
    rows = championship_seasons(cid)
    ids = [r["id"] for r in rows]
    i = ids.index(sid) if sid in ids else -1
    return (rows[i - 1] if i > 0 else None,
            rows[i + 1] if 0 <= i < len(rows) - 1 else None)


def championship_seasons(cid):
    """A championship's seasons in order: (id, season_number) rows. The
    seasons that EXIST - a ban counts along these, not along the numbers."""
    return get_flask_db().execute("""
        SELECT season.id, season.season_number FROM season
        JOIN era ON era.id = season.era_id
        WHERE era.championship_id = ? ORDER BY season.season_number
    """, (cid,)).fetchall()


def _championship_of(season_id):
    row = get_flask_db().execute(
        "SELECT era.championship_id AS cid FROM season "
        "JOIN era ON era.id = season.era_id WHERE season.id = ?",
        (season_id,)).fetchone()
    return row["cid"] if row else None


def season_penalty_tally(season_id):
    """{driver_id: {points, count, kinds}} for one season.

    Counts every penalty recorded, whatever the season's penalty-points
    switch says. The switch decides whether the season page prints the
    column; it does not decide whether the offence happened.
    """
    rows = get_flask_db().execute("""
        SELECT rr.driver_id, rr.penalty_pts, rr.penalty,
               pk.name AS kind_name, d.full_name, race.round_number
        FROM race_result rr
        JOIN race ON race.id = rr.race_id
        JOIN driver d ON d.id = rr.driver_id
        LEFT JOIN penalty_kind pk ON pk.id = rr.penalty_kind_id
        WHERE race.season_id = ?
          AND (rr.penalty_pts > 0 OR rr.penalty_kind_id IS NOT NULL
               OR (rr.penalty IS NOT NULL AND rr.penalty != ''))
        ORDER BY race.round_number
    """, (season_id,)).fetchall()
    out = {}
    for r in rows:
        e = out.setdefault(r["driver_id"], {
            "id": r["driver_id"], "name": r["full_name"],
            "points": 0, "count": 0, "kinds": []})
        e["points"] += r["penalty_pts"] or 0
        e["count"] += 1
        e["kinds"].append({
            "round": r["round_number"], "pts": r["penalty_pts"] or 0,
            "name": r["kind_name"] or r["penalty"] or "Penalty",
            "note": r["penalty"] if r["kind_name"] else None})
    return out


def penalties_last_a_year(season_id):
    """Whether penalty points in this season's era last a year.

    The era's own switch, and only while the season counts penalty points
    at all - "if enabled". It is read off the season being tallied: that
    season decides whether it inherits what the one before left standing.
    """
    row = get_flask_db().execute(
        "SELECT era.penalty_rolling FROM season JOIN era ON era.id = season.era_id "
        "WHERE season.id = ?", (season_id,)).fetchone()
    return bool(row and row["penalty_rolling"] and season_scoring(season_id)[1])


def penalty_ledger(season_id, championship_id=None):
    """Penalty points as they stand against each driver through a season.

    Ordinarily a season counts its own and starts everybody on nothing.
    In an era whose points LAST A YEAR, a point lives for one season's
    worth of rounds from the round it was earned in:

        earned in season 19, round 7   counts through season 20's round 7
                                       and is gone before round 8
        earned in season 16, round 24  season 17 has only 20 rounds, so it
                                       counts through round 20 and expires
                                       after that final round

    So it never outlives the season after its own, and a driver can reach
    the ban threshold sooner: what is compared with the threshold is the
    points standing against them at that round, last season's included.

    Reaching the threshold, as in F1, wipes the driver's points - but not
    on the spot. The driver finishes the season with them still standing
    (and still mounting), and they are wiped when THAT SEASON ENDS: none
    of them is carried into the next. So nobody starts a season already
    over the limit for offences a ban has answered.

    And each threshold reached is one season's ban. The points keep
    standing after the first, so the next is twice the threshold, then
    three times: with a threshold of 5, five standing is one season out,
    ten is two. `bans` is that count - the most thresholds the standing
    total has held, at any round where the driver was GIVEN points. Given,
    because a ban is earned, not inherited: points carried in cannot ban
    anybody by themselves.

    Returns a dict:
      rolling    this season's points last a year
      prev       the season points are carried in from, or None
      rounds     how many rounds the season has (0 with no calendar yet)
      run        the last round that has a result
      threshold  the ban threshold, or None
      drivers    {driver_id: entry}; an entry is the season's own tally
                 (points, count, kinds) plus:
                   carried      what came in: [{round, pts, name, until,
                                live}] - `until` is the last round of THIS
                                season it counts in, `live` whether it
                                still counts going into the next round
                   carried_now  the sum of the live ones
                   live         points + carried_now: what stands now
                   bans         how many thresholds were reached - the
                                number of seasons the driver is banned for
                   reached      None, or {round, points, carried} at the
                                round the threshold was FIRST reached
                   last_reach   the same, for the latest one reached
    """
    cache = g.setdefault("_ledger_cache", {})
    if season_id in cache:
        return cache[season_id]
    db = get_flask_db()
    if championship_id is None:
        championship_id = _championship_of(season_id)
    threshold = penalty_threshold(season_id)
    rolling = penalties_last_a_year(season_id)
    prev = None
    if rolling and championship_id is not None:
        prev, _nxt = season_neighbours(season_id, championship_id)
        # A season that did not count penalty points has none to hand on.
        if prev is not None and not season_scoring(prev["id"])[1]:
            prev = None

    span = db.execute("""
        SELECT MAX(race.round_number) AS rounds,
               MAX(CASE WHEN EXISTS (SELECT 1 FROM race_result rr WHERE rr.race_id = race.id)
                        THEN race.round_number END) AS run,
               (SELECT is_completed FROM season WHERE id = ?) AS done
        FROM race WHERE race.season_id = ?""", (season_id, season_id)).fetchone()
    rounds, run = span["rounds"] or 0, span["run"] or 0
    # What still counts going into the NEXT round. A finished season has
    # no next round, so nothing carried is left standing in it.
    upcoming = None if span["done"] else run + 1

    fresh = {"carried": [], "carried_now": 0, "bans": 0, "reached": None,
             "last_reach": None}
    drivers = {did: dict(e, **dict(fresh, carried=[]))
               for did, e in season_penalty_tally(season_id).items()}
    if prev is not None:
        # Whoever reached the threshold last season had their points wiped
        # when it ended. Last season's own ledger says who - which reads
        # the one before it in turn, so a wipe is never missed down a run
        # of seasons.
        wiped = {did for did, e in
                 penalty_ledger(prev["id"], championship_id)["drivers"].items()
                 if e["bans"]}
        for did, e in season_penalty_tally(prev["id"]).items():
            if did in wiped:
                continue
            for k in e["kinds"]:
                if not k["pts"]:
                    continue
                # With no calendar yet there is nothing to cap it at.
                until = min(k["round"], rounds) if rounds else k["round"]
                d = drivers.setdefault(did, dict(
                    fresh, id=did, name=e["name"], points=0, count=0,
                    kinds=[], carried=[]))
                d["carried"].append({
                    "round": k["round"], "pts": k["pts"], "name": k["name"],
                    "until": until,
                    "live": upcoming is not None and until >= upcoming})

    for d in drivers.values():
        d["carried_now"] = sum(c["pts"] for c in d["carried"] if c["live"])
        d["live"] = d["points"] + d["carried_now"]
        if not threshold:
            continue
        own = 0
        for k in d["kinds"]:                      # in round order
            own += k["pts"]
            if not k["pts"]:
                continue
            carried = sum(c["pts"] for c in d["carried"] if c["until"] >= k["round"])
            # How many thresholds what stands now amounts to. Nothing is
            # wiped mid-season, so the count only ever climbs.
            held = (own + carried) // threshold
            if held > d["bans"]:
                hit = {"round": k["round"], "points": own + carried,
                       "carried": carried}
                if d["reached"] is None:
                    d["reached"] = hit
                d["last_reach"] = hit
                d["bans"] = held

    out = {"rolling": rolling, "prev": dict(prev) if prev is not None else None,
           "rounds": rounds, "run": run, "threshold": threshold, "drivers": drivers}
    cache[season_id] = out
    return out


def season_bans(season_id, championship_id=None):
    """Who this season's penalties ban, and from which season.

    A driver who reaches the season's threshold finishes the season and
    misses the next one of that championship - and one more for every
    further threshold reached before it ends: `seasons` is how many,
    `misses_all` the seasons themselves as far as they exist yet, and
    `misses` the first of them. A season with no threshold bans nobody,
    which is every season until one is given a number. Where points last a
    year the threshold is met by what stands against the driver at that
    round, so `points` is that figure and `carried_in` how much of it came
    from the season before; otherwise `points` is the season's own total.
    """
    threshold = penalty_threshold(season_id)
    if not threshold:
        return []
    if championship_id is None:
        championship_id = _championship_of(season_id)
    if championship_id is None:
        return []
    seasons = championship_seasons(championship_id)
    ids = [s["id"] for s in seasons]
    later = seasons[ids.index(season_id) + 1:] if season_id in ids else []
    ledger = penalty_ledger(season_id, championship_id)
    out = []
    for e in ledger["drivers"].values():
        if not e["bans"]:
            continue
        hit = e["last_reach"]
        missed = [dict(s) for s in later[:e["bans"]]]
        out.append(dict(
            e, threshold=threshold, seasons=e["bans"],
            misses=missed[0] if missed else None, misses_all=missed,
            points=hit["points"] if ledger["rolling"] else e["points"],
            at_round=hit["round"], carried_in=hit["carried"],
            carried_from=ledger["prev"]))
    out.sort(key=lambda e: (-e["seasons"], -e["points"], e["name"]))
    return out


def season_ban_list(season_id, championship_id=None):
    """Drivers banned FROM this season.

    By the season before - and by any earlier one whose ban runs this
    long: two thresholds reached in season 19 keep a driver out of 20 and
    21. Each entry says which season banned them (`from_season`) and which
    season of that ban this is (`serving`, 1-based, of `seasons`). A
    driver banned twice over is listed once, by the nearer season.
    """
    if championship_id is None:
        championship_id = _championship_of(season_id)
    if championship_id is None:
        return []
    seasons = championship_seasons(championship_id)
    ids = [s["id"] for s in seasons]
    if season_id not in ids:
        return []
    here = ids.index(season_id)
    out, seen = [], set()
    for back in range(1, here + 1):
        source = seasons[here - back]
        for b in season_bans(source["id"], championship_id):
            if b["seasons"] >= back and b["id"] not in seen:
                seen.add(b["id"])
                out.append(dict(b, from_season=dict(source), serving=back))
    return out


def banned_but_racing(season_id, championship_id=None):
    """Banned drivers who nonetheless hold a contract in this season.

    Reported, not enforced. The app refusing to save a contract because
    of a threshold the customer typed last month is a worse afternoon
    than a warning they can read and overrule.
    """
    banned = {b["id"]: b for b in season_ban_list(season_id, championship_id)}
    if not banned:
        return []
    signed = get_flask_db().execute("""
        SELECT DISTINCT c.driver_id FROM contract c
        JOIN team_entry te ON te.id = c.team_entry_id
        WHERE te.season_id = ?
    """, (season_id,)).fetchall()
    return [banned[r["driver_id"]] for r in signed if r["driver_id"] in banned]


@app.route("/penalties/add", methods=["POST"])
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

SLP_CLASSES = {
    # key: (label, points needed to enter, race table, championship
    #       table, pay only the top half?)
    "A":  ("A Class / Extra League", 0, {},
           [3, 2, 1], False),
    "S1": ("S1 Class / Extra League", 1, {},
           [5, 3, 2], False),
    "S2": ("S2 Class / Pro League", 5,
           {"win": 2, "podium": 1},
           [10, 8, 6, 4, 3, 2, 1, 1], False),
    "X":  ("X Class / Masterclass League", 15,
           {"super": 8, "win": 5, "second": 3, "third": 2},
           [32, 20, 16, 12, 10, 8, 7, 6, 5, 4, 3, 2], True),
}
# The licence class IS the league level. The requirement descends with
# the league, so a championship's level is the only thing that decides
# what a season there is worth.
#
#   1  Masterclass   X    15 points to enter
#   2  Professional  S2    5
#   3  Extra         S1    1
#   4  4th League    A     0
#   5  Experimental  A     0
SLP_BY_LEAGUE = {1: "X", 2: "S2", 3: "S1", 4: "A", 5: "A"}
SLP_DEFAULT_CLASS = "S1"


def slp_class_of(championship_row):
    """Which licence class a championship races at.

    The league level decides it. `slp_rules_preset` survives as an
    override for a series that genuinely races to another class's rules -
    Formula S is one, sitting at league level 3 while racing to S2 rules -
    but it is empty on anything that does not need it, and the level is
    the answer.
    """
    keys = championship_row.keys()
    named = ((championship_row["slp_rules_preset"] or "").strip().upper()
             if "slp_rules_preset" in keys else "")
    if named in SLP_CLASSES:
        return named
    tier = championship_row["tier"] if "tier" in keys else None
    return SLP_BY_LEAGUE.get(tier, SLP_DEFAULT_CLASS)


def slp_for_result(cls, position, status, super_win):
    """Race points for one result. A non-finisher scores nothing.

    `super_win` says whether this win is a super win, which is the
    season's rule to decide (is_super_win); the class only says what one
    pays. Called with the fastest lap, it reads as it always did - the
    rule's default IS a win with the fastest lap."""
    table = SLP_CLASSES[cls][2]
    if status != "classified" or position is None:
        return 0
    if position == 1:
        # A super win pays more where the class names a figure for one;
        # otherwise a win is a win.
        return table.get("super", table.get("win", 0)) if super_win \
            else table.get("win", 0)
    if position == 2:
        return table.get("second", table.get("podium", 0))
    if position == 3:
        return table.get("third", table.get("podium", 0))
    return 0


def slp_for_championship(cls, rank, field_size):
    """Points for finishing a season in `rank` out of `field_size`.

    Where the class pays the top half, a smaller grid pays fewer people -
    the value of a position never changes, only how far down the list the
    money reaches.
    """
    _label, _need, _race, table, half = SLP_CLASSES[cls]
    if rank is None or rank < 1:
        return 0
    slots = len(table)
    if half and field_size:
        slots = min(slots, max(1, -(-int(field_size) // 2)))
    return table[rank - 1] if rank <= slots else 0


def recompute_slp(driver_ids=None):
    """Rebuild every driver's licence from the results themselves.

    Idempotent by construction: it derives the whole tally rather than
    adding to it, so running it twice gives the same answer, and an
    edited or deleted result is reflected the next time it runs. This is
    the rule the rest of the app already follows for wins and podiums.

    Returns {driver_id: total}.
    """
    db = get_flask_db()
    seasons = db.execute("""
        SELECT s.id, s.is_completed, c.id AS cid, c.tier, c.slp_rules_preset
        FROM season s JOIN era e ON e.id = s.era_id
        JOIN championship c ON c.id = e.championship_id
        ORDER BY s.id
    """).fetchall()

    race_total, champ_total = {}, {}
    for s in seasons:
        cls = slp_class_of(s)
        # -- the race half, written onto each result --
        rule = super_win_rule(s["id"])
        for r in db.execute("""
            SELECT rr.id, rr.driver_id, rr.finish_position, rr.status, rr.fastest_lap,
                   rr.start_position
            FROM race_result rr JOIN race ra ON ra.id = rr.race_id
            WHERE ra.season_id = ?""", (s["id"],)).fetchall():
            got = slp_for_result(cls, r["finish_position"], r["status"],
                                 is_super_win(rule, r["finish_position"], r["status"],
                                              r["fastest_lap"], r["start_position"]))
            db.execute("UPDATE race_result SET slp_gained = ? WHERE id = ?",
                       (got, r["id"]))
            race_total[r["driver_id"]] = race_total.get(r["driver_id"], 0) + got

        # -- the championship half, once per driver per season --
        # For a season that has FINISHED. A final place does not exist
        # until then: with a season cut to three rounds and left open, its
        # leader already held the champion's 32 points. Drivers who share
        # a place are paid for the place they share.
        if not s["is_completed"]:
            continue
        drivers, _teams, _u, _n = compute_standings(s["id"])
        field = len(drivers)
        for d in drivers:
            got = slp_for_championship(cls, d["rank"], field)
            if got:
                champ_total[d["id"]] = champ_total.get(d["id"], 0) + got

    everyone = set(race_total) | set(champ_total)
    if driver_ids is not None:
        everyone &= set(driver_ids)
    totals = {}
    for did in everyone:
        totals[did] = race_total.get(did, 0) + champ_total.get(did, 0)
        db.execute("UPDATE driver SET total_slp = ? WHERE id = ?", (totals[did], did))
    # A driver with no results at all holds no licence.
    db.execute("UPDATE driver SET total_slp = 0 WHERE id NOT IN (%s)"
               % (",".join("?" * len(everyone)) or "SELECT NULL"),
               list(everyone))
    return totals


def driver_slp_rows(driver_id):
    """Season by season, how a driver's licence was earned."""
    db = get_flask_db()
    out = []
    for s in db.execute("""
        SELECT DISTINCT s.id, s.season_number, s.is_completed,
               c.name AS champ, c.id AS cid,
               c.tier, c.slp_rules_preset, y.year_number, s.start_quarter
        FROM season s JOIN era e ON e.id = s.era_id
        JOIN championship c ON c.id = e.championship_id
        JOIN year y ON y.id = s.year_id
        JOIN race ra ON ra.season_id = s.id
        JOIN race_result rr ON rr.race_id = ra.id
        WHERE rr.driver_id = ?
        -- Chronological, NOT by season id. Formula S rows were created
        -- after every Formula X row, so id order interleaves a career
        -- wrongly: a driver's Formula S seasons would all appear after
        -- their Formula X ones however they actually ran.
        ORDER BY y.year_number, s.start_quarter, s.id""", (driver_id,)).fetchall():
        cls = slp_class_of(s)
        race = db.execute("""
            SELECT COALESCE(SUM(rr.slp_gained), 0) FROM race_result rr
            JOIN race ra ON ra.id = rr.race_id
            WHERE ra.season_id = ? AND rr.driver_id = ?""",
            (s["id"], driver_id)).fetchone()[0]
        drivers, _t, _u, _n = compute_standings(s["id"])
        rank = next((d["rank"] for d in drivers if d["id"] == driver_id), None)
        # Nothing for a place the season has not finished deciding.
        champ = slp_for_championship(cls, rank, len(drivers)) if s["is_completed"] else 0
        out.append({"season_id": s["id"], "n": s["season_number"],
                    "champ": s["champ"], "cls": cls, "rank": rank,
                    "done": bool(s["is_completed"]),
                    "field": len(drivers), "race": race, "bonus": champ,
                    "total": race + champ})
    return out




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
        flp = 1 if (fl_on and classified and r["fastest_lap"]) else 0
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
        row["fl"] += 1 if r["fastest_lap"] else 0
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
    return render_template("edit_season.html", season=row, era=era, eras=eras,
                           years=years, rules=rule_rows(era_id=row["era_id"], season_id=sid),
                           spec_fields=SPEC_FIELDS,
                           era_scheme=(era["points_scheme"] if era and era["points_scheme"]
                                       else ", ".join(str(p) for p in points_scheme())))


@app.route("/seasons/<int:sid>/delete", methods=["POST"])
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
    """One season, at /formula-x/season12.

    The two segments are what a person says out loud, and both are stable:
    a season number never changes, and the slug follows the championship's
    name. url_for still takes `sid` - see _season_pretty_url - so callers
    do not have to know either of them.
    """
    sid = season_by_address(champ, n)
    if sid is None:
        abort(404)
    db = get_flask_db()
    season = db.execute("""
        SELECT season.*, era.name AS era_name, year.name AS year_name,
               ec.name AS end_year_name,
               championship.name AS champ_name, championship.tier AS champ_tier,
               championship.id AS champ_id, championship.accent_color AS champ_accent
        FROM season
        JOIN era   ON season.era_id  = era.id
        JOIN year ON season.year_id = year.id
        LEFT JOIN year ec ON season.end_year_id = ec.id
        JOIN championship ON era.championship_id = championship.id
        WHERE season.id = ?
    """, (sid,)).fetchone()
    if season is None:
        abort(404)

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

    # Where the documents recorded a final WCC order it is the truth, and
    # the championship hub already follows it. Applying it here too keeps
    # the two pages from printing different placings for the same season.
    # Only the full-season panel: the quarter marks are reconstructions by
    # definition, and there is no recorded order for a part-run season.
    # sorted() into a new list, never .sort(): this list is the one
    # compute_standings memoised in g for the whole request, and
    # reordering it in place hands the next caller an order it did not
    # ask for.
    if "full" in standings:
        franks, _forder = constructor_ranks(sid, standings["full"]["teams"])
        standings["full"]["teams"] = sorted(
            standings["full"]["teams"],
            key=lambda x: franks.get(x["id"], 10 ** 6))

    teams = db.execute("""
        SELECT te.*, franchise.original_name AS franchise_name,
               manufacturer.name AS manufacturer_name,
               (SELECT COUNT(*) FROM contract c WHERE c.team_entry_id = te.id)
                   AS driver_count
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

    # What the season plays by: its own rules and spec where it has them,
    # its era's everywhere else.
    era_row = db.execute("SELECT * FROM era WHERE id = ?", (season["era_id"],)).fetchone()
    rules_in_force = rule_rows(era_id=season["era_id"], season_id=sid)
    spec_in_force = season_spec(season, era_row)
    fl_on, pen_on = season_scoring(sid)

    # The ground is the era's colour. Eras are coloured by their index
    # WITHIN their own championship, the same way the timeline and the
    # hub do it, so a season's page, its block on the timeline and its
    # column on the hub are all the same shade.
    era_ids = [r["id"] for r in db.execute(
        "SELECT id FROM era WHERE championship_id = ? ORDER BY id",
        (season["champ_id"],))]
    era_color = ERA_PALETTE[(era_ids.index(season["era_id"])
                             if season["era_id"] in era_ids else 0)
                            % len(ERA_PALETTE)]

    makes = db.execute(
        "SELECT COUNT(DISTINCT manufacturer_id) AS n FROM team_entry "
        "WHERE season_id = ?", (sid,)).fetchone()["n"]

    # How many of last season's constructors are not in this one yet -
    # what "Carry the grid" would still bring.
    #
    # Offered only while this season has not raced. "A constructor from
    # the season before is not in this one" is true for ever once a team
    # has left, so the loudest button on twenty finished seasons proposed
    # to change history.
    neighbours = season_neighbours(sid, season["champ_id"])
    carry_left = 0
    if neighbours[0] is not None and not season_has_raced(sid):
        carry_left = db.execute(
            "SELECT COUNT(*) FROM team_entry p WHERE p.season_id = ? "
            "AND p.franchise_id NOT IN (SELECT franchise_id FROM team_entry "
            "WHERE season_id = ?)", (neighbours[0]["id"], sid)).fetchone()[0]

    board = season_board(sid)
    return render_template("season_detail.html", season=season, races=races,
                           # Places mean something once a round is scored,
                           # or the season is over and its order recorded.
                           placed=bool(board["scored"] or season["is_completed"]),
                           season_images=gallery_for(season_id=sid),
                           results_by_race=results_by_race, standings=standings,
                           teams=teams, staff_in_post=staff_in_post,
                           rules_in_force=rules_in_force, spec_in_force=spec_in_force,
                           fl_on=fl_on, pen_on=pen_on,
                           ban_at=penalty_threshold(sid), board=board,
                           all_circuits=db.execute(
                               "SELECT id, name, gp_tag FROM circuit "
                               "ORDER BY name COLLATE NOCASE").fetchall(),
                           era_color=era_color, makes=makes,
                           prev_next=neighbours, carry_left=carry_left)



@app.route("/seasons/<int:sid>/calendar", methods=["POST"])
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
    return render_template(
        "season_manage.html", season=season, rounds=rounds, by_n=by_n, span=span,
        highest=highest, close=close, undo=undo,
        raced=sum(1 for r in live if r["results"]), live=len(live),
        entries=db.execute("SELECT COUNT(*) FROM team_entry WHERE season_id = ?",
                           (sid,)).fetchone()[0],
        missing=[] if season["is_completed"] else season_end_missing(db, sid),
        blockers=_season_blockers(db, sid), money=money_on(),
        circuits=db.execute("SELECT id, name FROM circuit ORDER BY name").fetchall())


@app.route("/<champ>/season<int:n>/end")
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
        "season_end.html", season=season, missing=missing,
        stop=any(m["level"] == "stop" for m in missing),
        plan=season_end_preview(sid), money=money_on())


@app.route("/seasons/<int:sid>/calendar/save", methods=["POST"])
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
        "circuits.html", circuits=rows, drivers=drivers, q=q,
        years=db.execute("SELECT * FROM year ORDER BY year_number").fetchall())


@app.route("/circuits/add", methods=["POST"])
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
        "edit_circuit.html", circuit=row, drivers=drivers,
        years=db.execute("SELECT * FROM year ORDER BY year_number").fetchall())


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
    return render_template("drivers.html", drivers=rows, sort=sort,
                           groups=groups, conflicts=_number_conflicts(), q=q,
                           nat=nat, countries=countries, here=here)


@app.route("/drivers/add", methods=["POST"])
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
    db = get_flask_db()
    # The list this profile was opened from, if it was - carried on to the
    # Edit button and used by Back, so neither loses the list's place.
    back = local_path(request.args.get("back"))
    driver = db.execute("SELECT * FROM driver WHERE id = ?", (did,)).fetchone()
    if driver is None:
        flash("Driver not found.", "alert")
        return redirect(url_for("list_drivers"))

    career = db.execute("""
        SELECT c.*, te.team_name, te.entry_name, te.color_primary, te.id AS te_id,
               te.franchise_id,
               season.season_number, season.id AS season_id, season.is_completed,
               year.name AS year_name, championship.name AS champ_name,
               championship.id AS champ_id, championship.tier AS champ_tier
        FROM contract c
        JOIN team_entry te ON c.team_entry_id = te.id
        JOIN season ON te.season_id = season.id
        JOIN year ON season.year_id = year.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        WHERE c.driver_id = ?
        ORDER BY year.year_number, season.season_number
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
                   te.team_name, te.entry_name, season.season_number,
                   year.name AS year_name, championship.name AS champ_name,
                   championship.id AS champ_id, championship.tier AS champ_tier
            FROM contract c
            JOIN driver d ON c.driver_id = d.id
            JOIN team_entry te ON c.team_entry_id = te.id
            JOIN season ON te.season_id = season.id
            JOIN year ON season.year_id = year.id
            JOIN era ON season.era_id = era.id
            JOIN championship ON era.championship_id = championship.id
            WHERE COALESCE(c.race_number, d.preferred_number) = ?
            ORDER BY year.year_number, season.season_number
        """, (driver["preferred_number"],)).fetchall()

    career_lanes = timeline_lanes(career, entry_key)
    number_lanes = timeline_lanes(number_history, lambda r: r["driver_id"])
    return render_template("driver_profile.html", driver=driver, career=career,
                           career_lanes=career_lanes, number_lanes=number_lanes,
                           season_stats=season_stats, number_history=number_history,
                           conflicts=_number_conflicts().get(did, set()),
                           back=back,
                           back_to_list=with_query(back or url_for("list_drivers"),
                                                   row=did))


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
    return render_template("edit_driver.html", driver=row,
                           back=local_path(request.args.get("back")))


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
        ORDER BY a.start_year_id, a.start_quarter
    """, (staff_id,)).fetchall()


def franchise_appointments(franchise_ids, open_only=False):
    """Appointments at one or more franchises, with staff and year names.

    Ordered so current posts read first, then most recent history."""
    ids = [franchise_ids] if isinstance(franchise_ids, int) else list(franchise_ids)
    if not ids:
        return []
    db = get_flask_db()
    marks = ",".join("?" * len(ids))
    clause = "AND a.end_year_id IS NULL" if open_only else ""
    return db.execute(f"""
        SELECT a.*, s.full_name, s.role AS staff_role, s.status AS staff_status,
               s.nationality, s.prestige_override,
               f.original_name AS franchise_name,
               sc.name AS start_year_name, ec.name AS end_year_name
        FROM appointment a
        JOIN staff s ON a.staff_id = s.id
        JOIN franchise f ON a.franchise_id = f.id
        LEFT JOIN year sc ON a.start_year_id = sc.id
        LEFT JOIN year ec ON a.end_year_id = ec.id
        WHERE a.franchise_id IN ({marks}) {clause}
        ORDER BY (a.end_year_id IS NOT NULL), a.start_year_id DESC,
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
               season.season_number, championship.id AS champ_id,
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
                "supers": 0, "dnf": 0, "names": [],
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
               year.name AS year_name,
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
               championship.id AS champ_id, year.id AS year_order
        FROM team_entry te
        JOIN season ON te.season_id = season.id
        JOIN year ON season.year_id = year.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        WHERE te.franchise_id = ?
        ORDER BY championship.id, year.id, season.season_number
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
            WHERE a.staff_id = ? AND a.end_year_id IS NULL
            ORDER BY a.start_year_id DESC, a.start_quarter DESC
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
    return render_template("staff.html", staff=rows, meta=meta, sort=sort, q=q,
                           roles=roles, role_filter=role_filter,
                           status_filter=status_filter,
                           countries=countries, nat=countries.chosen,
                           franchises=db.execute(
                               "SELECT * FROM franchise ORDER BY original_name"
                           ).fetchall())


@app.route("/staff/add", methods=["POST"])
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
    return _staff_profile_page(sid)


def _staff_profile_page(sid, appt_form=None, status=200):
    """Render a staff profile. appt_form carries back a rejected add so the
    user gets their input returned rather than discarded."""
    db = get_flask_db()
    person = db.execute("SELECT * FROM staff WHERE id = ?", (sid,)).fetchone()
    if person is None:
        flash("Staff member not found.", "alert")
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
            SELECT te.team_name, te.id AS te_id, year.name AS year_name,
                   championship.name AS champ_name, championship.tier AS champ_tier,
                   season.season_number, season.is_completed
            FROM team_entry te
            JOIN season ON te.season_id = season.id
            JOIN year ON season.year_id = year.id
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
    # Championship first: a post that spans two series should read as two
    # blocks, not one column that keeps switching.
    covered.sort(key=lambda c: (c["entry"]["champ_tier"], c["entry"]["champ_name"],
                                c["entry"]["season_number"]))

    return render_template(
        "staff_profile.html", person=person, appointments=_appointment_rows(sid),
        covered=covered, tier_label=label, tier_color=color,
        tier_overridden=overridden, score=staff_prestige(sid), founded=founded,
        record=staff_record(sid), appt_form=appt_form,
        franchises=db.execute(
            "SELECT * FROM franchise ORDER BY original_name").fetchall(),
        years=db.execute("SELECT * FROM year ORDER BY year_number").fetchall(),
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
        flash("Staff member updated.", "ok")
        return redirect(url_for("staff_profile", sid=sid))

    row = db.execute("SELECT * FROM staff WHERE id = ?", (sid,)).fetchone()
    if row is None:
        flash("Staff member not found.", "alert")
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
                "edit_appointment.html", appt=kept,
                person=db.execute("SELECT * FROM staff WHERE id = ?",
                                  (appt["staff_id"],)).fetchone(),
                franchises=db.execute(
                    "SELECT * FROM franchise ORDER BY original_name").fetchall(),
                years=db.execute("SELECT * FROM year ORDER BY year_number").fetchall(),
            ), 400
        db.execute(
            "UPDATE appointment SET franchise_id=?, role=?, start_year_id=?, "
            "start_quarter=?, end_year_id=?, end_quarter=? WHERE id=?",
            (
                values["franchise_id"],
                _staff_role_from_form(),
                values["start_year_id"],
                values["start_quarter"],
                values["end_year_id"],
                values["end_quarter"],
                aid,
            ),
        )
        db.commit()
        flash("Appointment updated.", "ok")
        return redirect(url_for("staff_profile", sid=appt["staff_id"]))

    return render_template(
        "edit_appointment.html", appt=appt,
        person=db.execute("SELECT * FROM staff WHERE id = ?",
                          (appt["staff_id"],)).fetchone(),
        franchises=db.execute(
            "SELECT * FROM franchise ORDER BY original_name").fetchall(),
        years=db.execute("SELECT * FROM year ORDER BY year_number").fetchall(),
    )


@app.route("/appointments/<int:aid>/end", methods=["POST"])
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
    return redirect(url_for("staff_profile", sid=appt["staff_id"]))


@app.route("/appointments/<int:aid>/delete", methods=["POST"])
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
    return render_template("franchises.html", franchises=rows, q=q,
                           countries=countries, nat=countries.chosen,
                           raced=raced, via=via, grid=grid)


@app.route("/franchises/add", methods=["POST"])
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
    db = get_flask_db()
    franchise = db.execute("""
        SELECT f.*, pf.original_name AS parent_name
        FROM franchise f
        LEFT JOIN franchise pf ON f.parent_franchise_id = pf.id
        WHERE f.id = ?
    """, (fid,)).fetchone()
    if franchise is None:
        flash("Constructors lineage not found.", "alert")
        return redirect(url_for("list_franchises"))

    timeline = lineage_seasons(fid)

    children = db.execute(
        "SELECT * FROM franchise WHERE parent_franchise_id = ? ORDER BY original_name",
        (fid,),
    ).fetchall()

    entries, champ_totals = franchise_entries(fid)
    prestige = franchise_prestige(franchise, len(timeline))
    rank_label, rank_color = prestige_rank(prestige)
    staff_timeline = franchise_appointments(franchise_lineage_ids(fid))
    return render_template("franchise_profile.html", franchise=franchise,
                           timeline=timeline, children=children,
                           prestige=prestige, rank_label=rank_label,
                           rank_color=rank_color,
                           staff_timeline=staff_timeline,
                           chain=franchise_chain(fid),
                           entries=entries, champ_totals=champ_totals,
                           entry_lanes=timeline_lanes(timeline, entry_key))


@app.route("/franchises/<int:fid>/edit", methods=["GET", "POST"])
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
            "status=?, country=?, history=?, logo_image=? WHERE id=?",
            (
                request.form.get("original_name", "").strip(),
                request.form.get("parent_franchise_id", type=int) or None,
                request.form.get("status", "active"),
                request.form.get("country", "").strip() or None,
                request.form.get("history", "").strip() or None,
                logo,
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
    q = request.args.get("q", "").strip()
    rows = search_rows(rows, q, "name", "country", "status")
    rows, countries = country_filter(rows, "country", "list_manufacturers", q=q)
    return render_template("manufacturers.html", manufacturers=rows, q=q,
                           countries=countries, nat=countries.chosen)


@app.route("/manufacturers/add", methods=["POST"])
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
    db = get_flask_db()
    manufacturer = db.execute(
        "SELECT * FROM manufacturer WHERE id = ?", (mid,)
    ).fetchone()
    if manufacturer is None:
        flash("Manufacturer not found.", "alert")
        return redirect(url_for("list_manufacturers"))

    timeline = db.execute("""
        SELECT te.*, season.season_number, season.is_completed,
               year.name AS year_name,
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
        JOIN year ON season.year_id = year.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        JOIN franchise ON te.franchise_id = franchise.id
        WHERE te.manufacturer_id = ?
        ORDER BY year.year_number, season.season_number
    """, (mid,)).fetchall()

    prestige = manufacturer_prestige(manufacturer, len(timeline))
    rank_label, rank_color = prestige_rank(prestige)
    return render_template("manufacturer_profile.html", manufacturer=manufacturer,
                           timeline=timeline, prestige=prestige,
                           supply_lanes=timeline_lanes(timeline, lambda r: r["franchise_id"]),
                           rank_label=rank_label, rank_color=rank_color)


@app.route("/manufacturers/<int:mid>/edit", methods=["GET", "POST"])
def edit_manufacturer(mid):
    db = get_flask_db()
    if request.method == "POST":
        db.execute(
            "UPDATE manufacturer SET name=?, base_fee=?, status=?, country=? "
            "WHERE id=?",
            (
                request.form.get("name", "").strip(),
                request.form.get("base_fee", 0, type=float),
                request.form.get("status", "active"),
                request.form.get("country", "").strip() or None,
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
    return render_template("edit_manufacturer.html", manufacturer=row)


@app.route("/manufacturers/<int:mid>/delete", methods=["POST"])
def delete_manufacturer(mid):
    return _safe_delete("manufacturer", "id", mid, "list_manufacturers")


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
        "new_team.html", pick=False, franchise=franchise, season=season,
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
        "new_team.html", pick=True, season=season, prev=prev, back=back,
        carry_left=(0 if season is not None and season_has_raced(season["id"]) else
                    len([f for f in lineages if f["id"] in last_ids and f["id"] not in entered])),
        returning=[f for f in lineages if f["id"] in last_ids and f["id"] not in entered],
        others=[f for f in lineages if f["id"] not in last_ids and f["id"] not in entered],
        already=[f for f in lineages if f["id"] in entered])


@app.route("/teams/new")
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
            "color_primary, color_secondary, color_accent, logo_image) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (fid, season["id"], v["manufacturer_id"], v["team_name"], v["entry_name"],
             v["car_model"], v["engine_model"], v["current_budget"], v["strikes"],
             v["wcc_position"], v["color_primary"], v["color_secondary"],
             v["color_accent"], logo))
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
    """One season of a constructor lineage.

    The endpoint keeps its old name so the links into it did not have to
    change, but the page is not a "team profile": it is a lineage's season,
    with both of its parents one click away - the lineage it is a season
    of, and the season it was entered in.
    """
    db = get_flask_db()
    team = db.execute("""
        SELECT te.*, franchise.original_name AS franchise_name,
               franchise.id AS fr_id, franchise.logo_image AS fr_logo,
               manufacturer.name AS manufacturer_name,
               season.season_number, season.is_completed,
               year.name AS year_name, championship.id AS champ_id,
               championship.name AS champ_name, championship.tier AS champ_tier
        FROM team_entry te
        JOIN franchise ON te.franchise_id = franchise.id
        JOIN manufacturer ON te.manufacturer_id = manufacturer.id
        JOIN season ON te.season_id = season.id
        JOIN year ON season.year_id = year.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        WHERE te.id = ?
    """, (tid,)).fetchone()
    if team is None:
        flash("Season entry not found.", "alert")
        return redirect(url_for("list_franchises"))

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

    # Every season of the lineage, from the one helper the lineage page
    # reads too: the chips, the walker and this season's own place.
    seasons = lineage_seasons(team["fr_id"])
    here = next((r for r in seasons if r["id"] == tid), None)
    before, after = lineage_neighbours(seasons, tid)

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
    staff_current = [a for a in all_staff if a["end_year_id"] is None]
    staff_past = [a for a in all_staff if a["end_year_id"] is not None]

    return render_template("team_profile.html", team=team, roster=roster,
                           results=results,
                           lineage_lanes=timeline_lanes(seasons, entry_key),
                           lineage_count=len(seasons),
                           pos=here["pos"] if here else None,
                           crown=bool(here and here["crown"]),
                           before=before, after=after,
                           loans=loans, sponsors=sponsors,
                           sponsor_income=sponsor_income, stats=stats,
                           drivers=drivers, staff_current=staff_current,
                           staff_past=staff_past)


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
                "engine_model=?, wcc_position=? WHERE id=?",
                # A blank team entry means "group me by my name", which is
                # what an ordinary rename wants.
                (v["team_name"], v["entry_name"], new_fid, v["manufacturer_id"],
                 v["current_budget"], v["strikes"], v["color_primary"],
                 v["color_secondary"], v["color_accent"], logo, v["car_model"],
                 v["engine_model"], v["wcc_position"], tid))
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
    return render_template("edit_team.html", team=row, franchises=franchises,
                           manufacturers=manufacturers, sibling_entries=sibling_entries,
                           is_new=False, blockers=_entry_blockers(db, tid),
                           back=local_path(request.args.get("back")))


@app.route("/teams/<int:tid>/delete", methods=["POST"])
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
        "carry_grid.html", season=season, prev=prev, rows=rows, already=already,
        manufacturers=db.execute("SELECT id, name FROM manufacturer ORDER BY name").fetchall())


@app.route("/<champ>/season<int:n>/carry")
def carry_grid(champ, n):
    sid = season_by_address(champ, n)
    if sid is None:
        abort(404)
    db = get_flask_db()
    season = _season_brief(db, sid)
    prev, _next = season_neighbours(sid, season["champ_id"])
    return _carry_page(db, season, prev)


@app.route("/seasons/<int:sid>/carry", methods=["POST"])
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
                "color_primary, color_secondary, color_accent) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (r["fid"], sid, t["manufacturer_id"], t["name"],
                 src["entry_name"] if same_name else None, t["car"], t["engine"],
                 t["budget"], src["strikes"], src["color_primary"],
                 src["color_secondary"], src["color_accent"]))
            entered += 1
            for d in r["drivers"]:
                if d["contract"] not in signing or d["driver_id"] in taken:
                    continue
                c = d["row"]
                db.execute(
                    "INSERT INTO contract (driver_id, team_entry_id, role, priority_order, "
                    "salary, duration_years, race_number) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (c["driver_id"], cur.lastrowid, c["role"], c["priority_order"],
                     c["salary"], c["duration_years"], c["race_number"]))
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
def list_contracts():
    db = get_flask_db()
    rows = db.execute("""
        SELECT contract.*,
               driver.full_name   AS driver_name,
               te.team_name       AS team_name,
               season.season_number,
               year.name         AS year_name,
               championship.name AS champ_name
        FROM contract
        JOIN driver     ON contract.driver_id     = driver.id
        JOIN team_entry te ON contract.team_entry_id = te.id
        JOIN season     ON te.season_id            = season.id
        JOIN year      ON season.year_id         = year.id
        JOIN era        ON season.era_id           = era.id
        JOIN championship ON era.championship_id   = championship.id
        ORDER BY year.year_number DESC, te.team_name,
                 (contract.priority_order IS NULL), contract.priority_order
    """).fetchall()
    drivers = db.execute(
        "SELECT id, full_name, preferred_number FROM driver ORDER BY full_name"
    ).fetchall()
    # Who can be signed for: the season entries of running seasons - plus
    # the one this page was opened for, whatever its season. "Sign a
    # driver" on a season entry's page comes here with that entry named,
    # and an entry filled in for a finished season needs a line-up too.
    pick = request.args.get("team_entry_id", type=int)
    teams = db.execute("""
        SELECT te.id, te.team_name, season.season_number,
               championship.name AS champ_name
        FROM team_entry te
        JOIN season ON te.season_id = season.id
        JOIN era ON season.era_id = era.id
        JOIN championship ON era.championship_id = championship.id
        WHERE season.is_completed = 0 OR te.id = ?
        ORDER BY te.team_name COLLATE NOCASE
    """, (pick,)).fetchall()
    if pick not in [t["id"] for t in teams]:
        pick = None
    q = request.args.get("q", "").strip()
    rows = search_rows(rows, q, "driver_name", "team_name", "role", "champ_name")
    return render_template("contracts.html", contracts=rows, drivers=drivers,
                           teams=teams, q=q, pick=pick,
                           back=local_path(request.args.get("back")))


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
    # Signed from a season entry's page, it goes back there.
    done = local_path(request.form.get("back")) or url_for("list_contracts")

    if not driver_id or not team_entry_id:
        flash("A contract needs a driver and a season entry.", "warn")
        return redirect(done)
    if not is_reserve and priority_order not in (1, 2):
        flash("Seat priority (1 or 2) is required for non-reserve roles.", "warn")
        return redirect(done)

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
        flash("Contract signed.", "ok")
        # Two seats in one season is allowed - a stand-in, a move in
        # mid-season - but it is said, because it used to be silent and
        # the results grid then showed one result on both rows.
        other = db.execute("""
            SELECT te.team_name FROM contract c
            JOIN team_entry te ON te.id = c.team_entry_id
            WHERE c.driver_id = ? AND c.team_entry_id != ?
              AND te.season_id = (SELECT season_id FROM team_entry WHERE id = ?)
        """, (driver_id, team_entry_id, team_entry_id)).fetchall()
        if other:
            flash("This driver already has a seat this season, with %s. Both stand; "
                  "each round's result goes on the row of the team it was driven for."
                  % " and ".join(r["team_name"] for r in other), "warn")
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
                      f"in this season — resolve the clash.", "warn")
    except sqlite3.IntegrityError:
        flash(f"Priority #{priority_order} is already assigned for this season entry.", "warn")
    return redirect(done)


@app.route("/contracts/<int:cid>/edit", methods=["GET", "POST"])
def edit_contract(cid):
    db = get_flask_db()
    if request.method == "POST":
        role, is_reserve, priority_order, race_number = _contract_form_fields()
        if not is_reserve and priority_order not in (1, 2):
            flash("Seat priority (1 or 2) is required for non-reserve roles.", "warn")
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
            flash("Contract updated.", "ok")
        except sqlite3.IntegrityError:
            flash("Priority conflict: that priority is already assigned for this season entry.", "warn")
        return redirect(url_for("list_contracts"))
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
    return render_template("races.html", races=rows, circuits=circuits, scope=scope,
                           seasons=seasons, results_by_race=results_by_race,
                           every_season=every_season)


@app.route("/races/add", methods=["POST"])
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
                    request.form.get("weather_tag", "").strip() or None,
                    request.form.get("time_of_day", "").strip() or None,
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
    return render_template("edit_race.html", race=row, circuits=circuits)


@app.route("/races/<int:rid>/delete", methods=["POST"])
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
        # By driver AND season entry: a row of the grid is a contract.
        existing = {(r["driver_id"], r["team_entry_id"]): r for r in db.execute(
            "SELECT * FROM race_result WHERE race_id = ?", (race["id"],))}
        for c in db.execute("""
            SELECT c.id AS contract_id, c.driver_id, c.team_entry_id,
                   c.priority_order,
                   COALESCE(c.race_number, d.preferred_number) AS number,
                   d.full_name AS driver_name,
                   te.team_name, te.entry_name, te.color_primary
            FROM contract c
            JOIN driver d ON d.id = c.driver_id
            JOIN team_entry te ON te.id = c.team_entry_id
            WHERE te.season_id = ?
            ORDER BY te.team_name, (c.priority_order IS NULL), c.priority_order
        """, (sid,)):
            grid.append({"c": c, "r": existing.get((c["driver_id"], c["team_entry_id"]))})

    circuits = db.execute(
        "SELECT id, name, gp_tag FROM circuit ORDER BY name COLLATE NOCASE").fetchall()
    return render_template("season_results.html", season=season, rounds=rounds,
                           race=race, grid=grid, next_round=next_round,
                           circuits=circuits, penalties=penalty_kinds(),
                           threshold=penalty_threshold(sid),
                           tally=season_penalty_tally(sid),
                           scoring=season_scoring(sid),
                           scheme=points_scheme(sid),
                           problems=round_problems(db, race["id"]) if race else [])


def recompute_totals():
    """Rebuild every cached figure that is derived from results: drivers'
    career totals, lineages' and engine makers' wins, podiums and titles,
    and every licence. A quarter of a second on the full history.

    Called after anything saves a result. These used to be rebuilt only
    when a season ended - which no page could do - so a corrected result
    left the profile headers and the lists on the old totals: one driver
    stood on 55 stored wins against 54 in her results.
    """
    db = get_flask_db()
    invalidate_standings()
    recompute_driver_stats()
    recompute_constructor_stats(
        [r["id"] for r in db.execute("SELECT id FROM franchise")],
        [r["id"] for r in db.execute("SELECT id FROM manufacturer")])
    recompute_slp()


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

    # -- the round's own conditions --
    # Weather and time are written only when a different one was chosen.
    # The boxes open on how the stored text READS ("L. Rain" as Light
    # rain, a time found inside "Clear - Dawn"), so posting them back
    # untouched used to rewrite the text - and file a time nobody typed.
    circuit_id = request.form.get("circuit_id", type=int) or race["circuit_id"]
    weather = request.form.get("weather_tag", "").strip() or None
    if read_weather(weather)[0] == read_weather(race["weather_tag"])[0]:
        weather = race["weather_tag"]
    when = request.form.get("time_of_day", "").strip() or None
    if read_time(when)[0] == read_time(race["time_of_day"], race["weather_tag"])[0]:
        when = race["time_of_day"]
    db.execute(
        "UPDATE race SET circuit_id = ?, laps_count = ?, weather_tag = ?, "
        "time_of_day = ?, dead_heat = ? WHERE id = ?",
        (circuit_id, request.form.get("laps_count", type=int), weather, when,
         1 if request.form.get("dead_heat") else 0, race_id))

    contracts = db.execute("""
        SELECT c.id AS contract_id, c.driver_id, c.team_entry_id,
               d.full_name AS driver_name
        FROM contract c JOIN team_entry te ON te.id = c.team_entry_id
        JOIN driver d ON d.id = c.driver_id
        WHERE te.season_id = ?
    """, (sid,)).fetchall()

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
    return render_template("loans.html", loans=rows, borrowers=borrowers)


@app.route("/loans/grant", methods=["POST"])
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
        "edit_loan.html", loan=loan,
        team=db.execute("SELECT team_name FROM team_entry WHERE id = ?",
                        (loan["team_entry_id"],)).fetchone(),
        years=db.execute("SELECT * FROM year ORDER BY year_number").fetchall(),
    )


@app.route("/loans/<int:lid>/terminate", methods=["POST"])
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


def newsstand(db, per_channel=3):
    """Each masthead with its hottest few stories.

    Every channel comes back whether or not it has anything to run — an
    empty masthead is a prompt to file something, not a reason to hide a
    magazine that exists.
    """
    channels = db.execute(
        "SELECT * FROM news_channel ORDER BY sort_order, name").fetchall()
    out = []
    for ch in channels:
        stories = db.execute("""
            SELECT news_log.id, news_log.description, news_log.category_tag,
                   year.name AS year_name,
                   championship.name AS champ_name,
                   season.season_number,
                   COALESCE(nc.weight, 2) AS cat_weight
            FROM news_log
            LEFT JOIN year        ON year.id = news_log.year_id
            LEFT JOIN championship ON championship.id = news_log.championship_id
            LEFT JOIN season       ON season.id = news_log.season_id
            LEFT JOIN news_category nc ON nc.name = news_log.category_tag
            WHERE news_log.channel_id = ?
            ORDER BY COALESCE(nc.weight, 2) DESC, news_log.id DESC
            LIMIT ?
        """, (ch["id"], per_channel * 8)).fetchall()
        stories = [r for r in stories if is_headline(r["description"])][:per_channel]
        total = db.execute("SELECT COUNT(*) FROM news_log WHERE channel_id = ?",
                           (ch["id"],)).fetchone()[0]
        out.append({"ch": ch, "stories": stories, "total": total})
    return out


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
def list_channels():
    """The mastheads, with how much each one is carrying."""
    db = get_flask_db()
    rows = db.execute("""
        SELECT news_channel.*,
               (SELECT COUNT(*) FROM news_log
                WHERE news_log.channel_id = news_channel.id) AS stories
        FROM news_channel ORDER BY sort_order, name
    """).fetchall()
    unfiled = db.execute(
        "SELECT COUNT(*) FROM news_log WHERE channel_id IS NULL").fetchone()[0]
    return render_template("channels.html", channels=rows, unfiled=unfiled)


@app.route("/channels/add", methods=["POST"])
def add_channel():
    name = request.form.get("name", "").strip()
    if not name:
        flash("A masthead needs a name.", "warn")
        return redirect(url_for("list_channels"))
    db = get_flask_db()
    nxt = db.execute("SELECT COALESCE(MAX(sort_order), 0) + 1 FROM news_channel"
                     ).fetchone()[0]
    db.execute("INSERT INTO news_channel (name, tagline, remit, color, sort_order) "
               "VALUES (?, ?, ?, ?, ?)",
               (name, request.form.get("tagline", "").strip() or None,
                request.form.get("remit", "").strip() or None,
                posted_colour("color") or "#9ba1b6", nxt))
    db.commit()
    flash(f"Masthead '{name}' created.", "ok")
    return redirect(url_for("list_channels"))


@app.route("/channels/<int:chid>/edit", methods=["GET", "POST"])
def edit_channel(chid):
    db = get_flask_db()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if not name:
            flash("A masthead needs a name.", "warn")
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
        flash("Masthead updated.", "ok")
        return redirect(url_for("list_channels"))
    row = db.execute("SELECT * FROM news_channel WHERE id = ?", (chid,)).fetchone()
    if row is None:
        flash("Masthead not found.", "alert")
        return redirect(url_for("list_channels"))
    return render_template("edit_channel.html", channel=row)


@app.route("/channels/<int:chid>/delete", methods=["POST"])
def delete_channel(chid):
    # Stories outlive their masthead: unfile them rather than lose them.
    db = get_flask_db()
    db.execute("UPDATE news_log SET channel_id = NULL WHERE channel_id = ?", (chid,))
    db.execute("DELETE FROM news_channel WHERE id = ?", (chid,))
    db.commit()
    flash("Masthead deleted; its stories are now unfiled.", "ok")
    return redirect(url_for("list_channels"))


@app.route("/news")
def list_news():
    db = get_flask_db()
    rows, latest_picks, champ_tabs, worldwide = build_newsroom(db)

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

    q = request.args.get("q", "").strip()
    rows = search_rows(rows, q, "description", "champ_name", "year_name", "category_tag")
    return render_template("news.html", news=rows, latest_picks=latest_picks,
                           champ_tabs=champ_tabs, worldwide=worldwide,
                           years=years, championships=championships,
                           seasons=seasons, categories=categories, q=q)


@app.route("/news/add", methods=["POST"])
def add_news():
    desc = request.form.get("description", "").strip()
    year_id = request.form.get("year_id", type=int)
    champ_id = request.form.get("championship_id", type=int) or None
    season_id = request.form.get("season_id", type=int) or None
    tag = request.form.get("category_tag", "").strip() or None
    if not desc or not year_id:
        flash("Description and year are required.", "warn")
        return redirect(url_for("list_news"))
    db = get_flask_db()
    db.execute(
        "INSERT INTO news_log (year_id, championship_id, season_id, description, category_tag) "
        "VALUES (?, ?, ?, ?, ?)",
        (year_id, champ_id, season_id, desc, tag),
    )
    db.commit()
    flash("News story published.", "ok")
    return redirect(url_for("list_news"))


@app.route("/news/<int:nid>/edit", methods=["GET", "POST"])
def edit_news(nid):
    db = get_flask_db()
    if request.method == "POST":
        desc = request.form.get("description", "").strip()
        year_id = request.form.get("year_id", type=int)
        champ_id = request.form.get("championship_id", type=int) or None
        season_id = request.form.get("season_id", type=int) or None
        tag = request.form.get("category_tag", "").strip() or None
        if not desc or not year_id:
            flash("Description and year are required.", "warn")
            return redirect(url_for("edit_news", nid=nid))
        db.execute(
            "UPDATE news_log SET year_id=?, championship_id=?, season_id=?, "
            "description=?, category_tag=? WHERE id=?",
            (year_id, champ_id, season_id, desc, tag, nid),
        )
        db.commit()
        flash("News story updated.", "ok")
        return redirect(url_for("list_news"))
    row = db.execute("SELECT * FROM news_log WHERE id = ?", (nid,)).fetchone()
    if row is None:
        flash("News story not found.", "alert")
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
    return render_template("edit_news.html", item=row, years=years,
                           championships=championships, seasons=seasons,
                           categories=categories)


@app.route("/news/<int:nid>/delete", methods=["POST"])
def delete_news(nid):
    return _safe_delete("news_log", "id", nid, "list_news")


@app.route("/news/categories/add", methods=["POST"])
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
        # Dashboard presentation. The wallpaper must name a file that is
        # actually there, so a deleted image cannot leave a broken page.
        wanted = (request.form.get("dash_wallpaper", "") or "").strip()
        set_setting("dash_wallpaper",
                    wanted if any(w["file"] == wanted for w in wallpapers()) else "")
        motion = request.form.get("dash_motion", "drift")
        set_setting("dash_motion",
                    motion if motion in {k for k, _l, _d in DASH_MOTION} else "drift")
        set_setting("dash_borders", "1" if request.form.get("dash_borders") else "0")
        set_setting("money_on", "1" if request.form.get("money_on") else "0")
        nw = (request.form.get("news_wallpaper", "") or "").strip()
        set_setting("news_wallpaper",
                    nw if any(w["file"] == nw for w in wallpapers()) else "")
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

    return render_template("settings.html", values=get_all_settings(),
                           league_rules=league_rules(),
                           franchise_tiers=FRANCHISE_TIERS,
                           staff_tiers=STAFF_TIERS,
                           seed_rows=seed_rows,
                           rules=rules, rule_usage=rule_usage, rule_kinds=RULE_KINDS,
                           penalties=penalties, penalty_usage=penalty_usage,
                           wallpapers=wallpapers(), motions=DASH_MOTION)


# ===========================================================================
#  BOOT
# ===========================================================================

import webbrowser
from threading import Timer

def open_browser():
    webbrowser.open_new("http://127.0.0.1:8080/")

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
        
    app.run(debug=debug_mode, port=8080)
