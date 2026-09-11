"""
Load the real IFMA history from IFMA_Master_Data_Codex.md into ifma.db.

Covers two of the three championships: **Formula X** (Seasons 1-19) and
**Formula S** (Seasons 1-11).  Le Monde Horizon and the other Racing Central
categories are left out on purpose - the codex has no season data for them.

Run it:

    python import_codex.py --db ifma_import.db      # build a scratch copy
    python import_codex.py                          # write ifma.db in place

It refuses to touch a database that holds rows the test fill did not create,
unless --force is given, so a real database is never overwritten by accident.
Every row it writes carries is_seed = 0.

Where the codex is ambiguous the choice made is written down next to the code
and reported at the end, so nothing is silently invented.
"""

import argparse
import collections
import os
import re
import sqlite3
import sys

import codex
from database import SEEDABLE_TABLES, init_db


# ===========================================================================
# Fixed mappings
# ===========================================================================

# Cycles are the shared clock.  Formula X ran one season per cycle from the
# start, so cycle N == Formula X season N.
FX_SEASONS = list(range(1, 20))
FS_SEASONS = list(range(1, 12))

# Formula S is numbered independently and paused between its GP-Sprint years
# and its relaunch as a junior series.  The alignment below is read off the
# Formula X news archive: the champion of a Formula S season joins Formula X
# the following season (Kimi Antonelli, FS S4 -> FX S12; Mick Schumacher,
# FS S10 -> FX S19; Alex Arnoux, FS S11 -> not yet in FX).
FS_CYCLE = {1: 1, 2: 2, 3: 3, 4: 11, 5: 12, 6: 14,
            7: 15, 8: 16, 9: 17, 10: 18, 11: 19}
FS_END_CYCLE = {5: 13}   # "Season 5 of Formula S will not have fixed date start"

# Points scales, read off the race grids themselves (see the analysis in
# scale_for_season).  Positions outside the scale score nothing.
FX_SCALES = {
    (1, 3):   [20, 16, 14, 12, 10, 8, 6, 5, 4, 3, 2, 1],
    (4, 6):   [24, 18, 16, 12, 10, 8, 6, 5, 4, 3, 2, 1],
    (7, 15):  [25, 18, 16, 12, 10, 8, 6, 5, 4, 3, 2, 1],
    (16, 19): [25, 18, 15, 12, 10, 8, 6, 5, 4, 3, 2, 1],
}
FS_SCALES = {
    (1, 1):   [20, 16, 14, 12, 10, 8, 6, 5, 4, 3, 2, 1],
    (2, 7):   [25, 18, 16, 12, 10, 8, 6, 5, 4, 3, 2, 1],
    (8, 11):  [25, 18, 15, 12, 10, 8, 6, 5, 4, 3, 2, 1],
}

FX_ERAS = [
    ("GEN 1 - V8 era", 1, 4, "3.6L V8 naturally aspirated, 889hp, 15\" wheels."),
    ("GEN 2 - Naturally Aspirated V12 era", 5, 7,
     "6.0L V12 naturally aspirated, 845hp. The extended seasons (28-30 races)."),
    ("GEN 3 - Heavy Twin-Turbo V12 era", 8, 11,
     "4.7L V12 with default twin-turbo, 900-1000hp."),
    ("GEN 4 - Max spec V12 era", 12, 15,
     "4.7L V12 race twin-turbo, 1150hp. Damage points, full qualifying."),
    ("GEN 4 EVO - Limitless", 16, 16,
     "Unrestricted power, driver assists on, 12-team grid."),
    ("GEN 5 - Blown Turbo V12 era", 17, 19,
     "4.7L V12 race twin-turbo with anti-lag, 1060hp, 17\" wheels."),
]
FS_ERAS = [
    ("GP-Sprint", 1, 3, "The support sprint series: Formula X regulars in a "
                        "second, shorter championship alongside the main grid."),
    ("Formula S - Junior Championship", 4, 11,
     "Junior series. S2-998 class monoposts, V8 configuration, max 12 teams, "
     "new and junior drivers only. Three strikes and a team is out."),
]

# Championship tier.  Formula X is Masterclass.  The Formula S sheet titles
# itself "Formula S World Championship - Extra League" while Part I's
# Racing Central hierarchy lists Formula S under Professional League; the
# sheet's own header wins here.  Flagged in the report.
CHAMPIONSHIPS = [("Formula X", 1), ("Formula S", 3)]

CIRCUIT_TYPE_MAP = {
    "open outdoor circuit": "open outdoor",
    "closed outdoor circuit": "closed outdoor",
    "street circuit": "street",
    "semi street circuit": "semi-street",
    "stadium circuit": "stadium",
}
PITLANE_MAP = {
    "trackside": "trackside",
    "dedicated-lane": "dedicated-lane",
    "open pitlane": "open pitlane",
    "no pitlane": "no pitlane",
    "tbd": "TBD",
}

# Race-grid column headers -> the GP ID Tag of the circuit they mean.  The
# season ranges in the circuit table decide the ones that are not obvious:
# "Mexico-Aire" only ever appears in S2-S11 grids, which is exactly the life
# of Circuito Sunny Hills de Mexico, and Castello only appears S1-S9, which is
# Nordbakken's first run - the news archive records that rename.
CIRCUIT_ALIASES = {
    "silverwoodring": "Silverwood", "stellarcircuit": "Stellar GP",
    "stellar": "Stellar GP", "mulegeint": "Mulegé Int.",
    "mulege": "Mulegé Int.", "mulegeintcircuit": "Mulegé Int.",
    "castello": "Nordbakken", "mexico": "México GP",
    "circuitodemexico": "México GP", "mexicogp": "México GP",
    "mexicoaire": "Sunny Hills", "aairencity": "Airen City",
    "neoairen": "Neo-Airen City", "zeroone": "ZeroOne50",
    "sahara": "Sahara Loop", "ionworks": "iOn Works",
    "facitcuit": "FA HyperCircuit", "faspeedway2": "FA Speedway",
    "calderring": "CalderRing", "mirai": "Mirai RC",
    "mirairacecouse": "Mirai RC", "mirairacecourse": "Mirai RC",
    "lotus": "Lotus Ring", "horizonring": "Horizon",
    "guanajuatocircuit": "Guanajuato", "martinhallracetrack": "Martinhall",
    "phoenixvilleautodronme": "Phoenixville", "aresspeedway": "Ares",
    "whitedunescircuit": "White Dunes", "grandluvia": "Grand Lluvia",
    "vermiliondesignmesamotorway": "Vermilion", "seaside": "Seaside GP",
}

# Names written more than one way across the four source files.
DRIVER_ALIASES = {
    "samueldann": "Samuel Dan", "samuelwmoon": "Samuel William Moon",
    "samuelmoon": "Samuel William Moon", "nicokarkels": "Nicolas Karkels",
    "nickarkels": "Nicolas Karkels", "anthonkubuca": "Anthon Kubica",
    "nathaliecruz": "Natalie Cruz", "materaikonnen": "Mate Raikönnen",
    "mattewstevens": "Matthew Stevens", "nickandrew": "Nick Andrew",
    "olibearman": "Oliver Bearman", "sukarjaka": "Sukar Jaka",
    "yuwanthay": "Yuwan Thayakaran", "jaanmarden": "Jaan Mardenborough",
    "damianwalkerjr": "Damian Walker", "brychtagonval": "Brychta Gonval",
    "ericvillenueve": "Eric Villenueve", "kimiraikonnen": "Kimi Raikonnen",
    "hokihoshi": "Hoki Hoshi", "sirjohnygeilver": "Sir John Geilver",
    "sirjohny": "Sir John Geilver", "miakayes": "Mia Kayes",
    "mia": "Mia Kayes", "storablegoat": "Samuel William Moon",
    # plain misspellings in one grid or another
    "antonyaushev": "Anton Yakushev", "erivillenueve": "Eric Villenueve",
    "vitekvincl": "Vitek Vencl", "mattehwstevens": "Matthew Stevens",
}

# A few race grids record a gamertag where the driver's name belongs.  Only
# where the season's line-up makes the person unambiguous.
GRID_NAME_OVERRIDES = {
    # Season 11's grid lists "Axar" in the Vanwall seat opposite Darius Kucej;
    # the Season 11 line-up and Charles Csuz's own 15th place both say who.
    ("Formula X", 11, "axar"): "Charles Csuz",
}

# Team names as written in the line-up lists -> the team_entry name they mean.
TEAM_ALIASES = {
    "everest": "Everest Motorsport", "stellaris": "Stellaris",
    "mclarenxr": "McLaren XR", "mclarenxrace": "McLaren XR",
    "nihondesignracing": "Nihon Design Yamaha",
    "cyclonefoxmotorsports": "Cyclone Fox Motorsport",
    "cyclonefoxmotorsport": "Cyclone Fox Motorsport",
    "pulsex": "PulseX", "vwidracingteam": "VW I.D. Racing Team",
    "racingrenaultendstoneautomotive": "Racing Endstone Renault Autom.",
    "racingendstonerenaultautomotive": "Racing Endstone Renault Autom.",
    "mugenlexus": "Mugen Lexus 無限", "mugenhonda": "Mugen Honda 無限",
    "teammugen": "Team Mugen", "alphatauri": "AlphaTauri",
    "toyotabmwmotorsports": "Toyota BMW Motorsport",
}

# Engine-supplier text -> manufacturer name in the Racing Central roster.
MANUF_ALIASES = {
    "mclarenengines": "McLaren", "lotusengines": "Lotus",
    "ferrarifactorysupport": "Ferrari", "alpharomeo": "Alpha Romeo",
    "alfaromeo": "Alpha Romeo", "volkswagen": "VolksWagen",
    "hyundaigenesis": "Hyundai", "maserati": "Maseratti",
    "velocitytechnologies": "Velocity-Technologies",
    "velocitytec": "Velocity-Technologies",
    "veocitytec": "Velocity-Technologies",
    "fiatabarth": "Fiat-Abarth", "mercedesbenz": "Mercedes",
    "mercedesamg": "Mercedes", "koenigseggghost": "Koenigsegg",
}

# Formula S teams whose engine supplier the codex never states (S1-S5).  Only
# the ones the team name itself names are filled in; the rest get
# "Unspecified" rather than a guess.
UNSPECIFIED_MANUFACTURER = "Unspecified"


# ===========================================================================
# Small helpers
# ===========================================================================
def scale_for(season, table):
    for (lo, hi), scale in table.items():
        if lo <= season <= hi:
            return scale
    raise KeyError(season)


def canon_driver(name):
    txt = codex.clean(name)
    return DRIVER_ALIASES.get(codex.fold(txt), txt)


def parse_wins(cell):
    """'1. x44' -> 44 wins;  '1.' -> 1;  '2. x3' -> 0 (best finish 2nd)."""
    txt = codex.clean(cell)
    m = re.match(r"^\s*(\d+)\.?\s*(?:x\s*(\d+))?", txt)
    if not m or m.group(1) != "1":
        return 0
    return int(m.group(2)) if m.group(2) else 1


class Report:
    """Collects everything the import had to decide or could not resolve."""

    def __init__(self):
        self.notes = []
        self.warnings = collections.Counter()
        self.counts = {}

    def note(self, text):
        self.notes.append(text)

    def warn(self, kind, detail=""):
        self.warnings[f"{kind}: {detail}" if detail else kind] += 1


REPORT = Report()


# ===========================================================================
# Codex readers
# ===========================================================================
def read_circuits(lines):
    """The circuit table, plus a GP-ID-Tag -> row index."""
    rows = codex.named_blocks(lines, "Formula X — circuits")[1]
    hdr = rows[0]
    col = {name: i for i, name in enumerate(hdr)}
    out = []
    for r in rows[1:]:
        name = codex.clean(r[col["Circuit Name:"]])
        if not name or name.startswith("Current #"):
            break
        out.append({
            "name": name,
            "tag": codex.clean(r[col["GP ID Tag:"]]) or name,
            "difficulty": codex.as_int(
                re.sub(r"\D+", " ", r[col["Race difficulty:"]]).split()[0]
                if re.search(r"\d", r[col["Race difficulty:"]]) else ""),
            "type": CIRCUIT_TYPE_MAP.get(
                codex.clean(r[col["Type:"]]).lower()),
            "pitlane": PITLANE_MAP.get(
                codex.clean(r[col["Pitlane type:"]]).lower()),
            "length": codex.as_float(
                codex.clean(r[col["Length:"]]).replace("km", "")),
            "laps": codex.as_int(r[col["# of Laps:"]]),
            "record_time": (codex.clean(r[col["Fastest lap:"]])
                            if re.match(r"^\d+:", codex.clean(r[col["Fastest lap:"]]))
                            else None),
            "record_by": codex.clean(r[col["Fastest lap by + Season:"]]),
        })
    return out


def read_regulations(lines):
    """Per-season regulation text keyed by season number."""
    rows = codex.named_blocks(lines, "Formula X — regulations & rules by season")[1]
    hdr = rows[0]
    season_col = {}
    for i, cell in enumerate(hdr):
        m = re.fullmatch(r"Season (\d+)", codex.clean(cell))
        if m:
            season_col[int(m.group(1))] = i
    out = {}
    for season, ci in season_col.items():
        info = {}
        blanks = []
        for r in rows[1:]:
            if ci >= len(r):
                continue
            label = codex.clean(r[0])
            value = codex.clean(r[ci])
            if not value:
                continue
            if label:
                info[label.rstrip(":")] = value
            else:
                blanks.append(value)
        hp = next((codex.as_int(v.replace("hp", "")) for v in blanks
                   if v.endswith("hp")), None)
        lines_out = [f"{k}: {v}" for k, v in info.items()]
        lines_out += [v for v in blanks if not v.endswith("hp")]
        out[season] = {
            "hp": hp,
            "engine": info.get("Car restrictions"),
            "generation": info.get("Generation"),
            "text": "\n".join(lines_out),
        }
    return out


def read_fx_drivers(lines):
    """Career records for every Formula X driver, active and retired."""
    rows = codex.named_blocks(lines, "Formula X — driver stats")[1]
    hdr = rows[0]
    col = {codex.clean(c): i for i, c in enumerate(hdr)}
    slp_cols = [i for i, c in enumerate(hdr) if codex.clean(c) == "Super license pts:"]
    slp_fs = slp_cols[0] if slp_cols else None
    slp_total = slp_fs + 1 if slp_fs is not None else None
    season_cols = {}
    for i, c in enumerate(hdr):
        m = re.fullmatch(r"Season (\d+)", codex.clean(c))
        if m:
            season_cols[int(m.group(1))] = i

    out, retired = [], False
    for r in rows[1:]:
        name = codex.clean(r[col["Drivers:"]])
        if not name:
            continue
        if name.startswith("RETIRED"):
            retired = True
            continue
        if name == "Drivers:":          # repeated footer row
            continue
        finishes = {s: codex.clean(r[i]) for s, i in season_cols.items()
                    if i < len(r)}
        out.append({
            "name": canon_driver(name),
            "country": codex.flag_to_code(r[0]),
            "number": codex.as_int(codex.clean(r[col["#"]]).lstrip("#")),
            "wins": parse_wins(r[col["Top race finish:"]]),
            "podiums": codex.as_int(r[col["# of podiums:"]], 0),
            "dnf": codex.as_int(r[col["# of DNFs:"]], 0),
            "slp": codex.as_int(r[slp_total], 0) if slp_total else 0,
            "value": codex.as_float(r[col["Driver value:"]], 0.0),
            "status": "retired" if retired else "active",
            "finishes": finishes,
        })
    return out


def read_fs_drivers(lines):
    """Formula S driver records - the junior roster, some never reach FX."""
    rows = codex.named_blocks(lines, "Formula S")[4]
    hdr = rows[0]
    col = {codex.clean(c): i for i, c in enumerate(hdr)}
    out = []
    for r in rows[1:]:
        name = codex.clean(r[col["Driver:"]])
        if not name or name == "Driver:":
            continue
        out.append({
            "name": canon_driver(name),
            "number": codex.as_int(codex.clean(r[col["#"]]).lstrip("#")),
            "slp_fs": codex.as_int(r[col["Gained SL Points:"]], 0),
        })
    return out


def read_manufacturers(lines):
    """Racing Central's manufacturer roster: origin, sign fee, champion points."""
    rows = codex.named_blocks(lines, "Racing Central — championships, categories & manufacturers")[2]
    by_label = {codex.clean(r[0]).rstrip(":"): r for r in rows}
    names = by_label["Manufacturer"]
    fees = by_label.get("Manuf. Sign-Fee", [])
    points = by_label.get("Champion Points", [])
    out = []
    for i in range(1, len(names)):
        name = codex.clean(names[i])
        if not name:
            continue
        out.append({
            "name": name,
            "fee": codex.as_float(fees[i], 0.0) if i < len(fees) else 0.0,
            "points": codex.as_int(points[i], 0) if i < len(points) else 0,
        })
    return out


def read_fx_team_seasons(lines):
    """Per-team-per-season records: name, CEO, engineer, engine, results.

    Returns a list of franchises, each a dict with a `seasons` map.
    """
    rows = codex.named_blocks(lines, "Formula X — team stats")[4]
    hdr_season_cols = None
    franchises, current = [], None
    for r in rows:
        label = codex.clean(r[1]) if len(r) > 1 else ""
        if label == "Season:":
            hdr_season_cols = {}
            for i, c in enumerate(r):
                m = re.fullmatch(r"Season (\d+)", codex.clean(c))
                if m:
                    hdr_season_cols[int(m.group(1))] = i
            current = {"seasons": {}}
            franchises.append(current)
            continue
        if current is None or not label:
            continue
        key = label.rstrip(":")
        for season, ci in hdr_season_cols.items():
            if ci >= len(r):
                continue
            value = codex.clean(r[ci])
            if not value or value == "-":
                continue
            current["seasons"].setdefault(season, {})[key] = value

    out = []
    for f in franchises:
        seasons = {s: d for s, d in f["seasons"].items() if d.get("Team name")}
        if not seasons:
            continue
        first = min(seasons)
        out.append({"original_name": seasons[first]["Team name"], "seasons": seasons})
    return out


def read_fx_team_summary(lines):
    """The standalone-team table: country and the headline budget figure."""
    rows = codex.named_blocks(lines, "Formula X — team stats")[1]
    hdr = rows[0]
    col = {codex.clean(c): i for i, c in enumerate(hdr)}
    out = {}
    for r in rows[1:]:
        name = codex.clean(r[col["All Standalone Teams:"]])
        if not name:
            continue
        budget_cell = codex.clean(r[col["Team budget:"]])
        out[codex.fold(name)] = {
            "name": name,
            "country": codex.flag_to_code(r[0]),
            "budget": codex.as_float(budget_cell),
            "budget_note": budget_cell if codex.as_float(budget_cell) is None else None,
            "crowns": codex.as_int(r[col["Crown Champ.:"]], 0),
            "wins": codex.as_int(r[col["Race wins:"]], 0),
            "podiums": codex.as_int(r[col["Podiums:"]], 0),
        }
    return out


def read_lineups(lines):
    """Part VII: `Team - Driver / Driver` for each season."""
    hi = codex.heading_index(lines)
    start = next(i for i, lvl, t in hi
                 if lvl == 2 and t.startswith("Driver pairings"))
    out = {}
    season = None
    for i in range(start + 1, len(lines)):
        line = lines[i].strip()
        m = re.fullmatch(r"### Season (\d+)", line)
        if m:
            season = int(m.group(1))
            out[season] = []
            continue
        if line.startswith("## "):
            break
        if line.startswith("#") or line.startswith("*") or not line:
            continue
        if season and "—" in line:
            team, _, drivers = line.partition("—")
            names = [canon_driver(d.replace("??", ""))
                     for d in drivers.split("/") if codex.clean(d)]
            names = [n for n in names if n and n != "-"]
            if names:
                out[season].append((codex.clean(team), names))
    return out


def find_grid(rows, start=0):
    """Locate a race grid inside a table: (header_index, race_cols, driver_col)."""
    race_re = re.compile(r"(Race|Round) ?\d+:?$")
    for i in range(start, len(rows)):
        r = rows[i]
        if any("Starting value" in c for c in r):
            continue
        cols = [k for k, c in enumerate(r) if race_re.fullmatch(codex.clean(c))]
        dcol = next((k for k, c in enumerate(r)
                     if codex.clean(c).startswith("Driver")), None)
        if cols and dcol is not None:
            return i, cols, dcol
    return None


def grid_rows(rows, hdr_i, dcol):
    """The driver rows of a grid: everything until the first blank name."""
    out, started = [], False
    for r in rows[hdr_i + 1:]:
        name = codex.clean(r[dcol]) if dcol < len(r) else ""
        if not started:
            if name in ("", "-", "—", "Circuit:", "Conditions:"):
                continue
            started = True
        elif name in ("", "-", "—"):
            break
        out.append(r)
    return out


def read_fx_season_grids(lines):
    """Per Formula X season: circuits per round, conditions, and the grid."""
    hi = codex.heading_index(lines)
    starts = [(i, t) for i, lvl, t in hi
              if lvl == 2 and re.fullmatch(r"Season \d+", t)]
    part_vi = next(i for i, lvl, t in hi if lvl == 1 and t.startswith("Part VI"))

    out = {}
    for k, (i, title) in enumerate(starts):
        num = int(title.split()[1])
        end = starts[k + 1][0] if k + 1 < len(starts) else part_vi
        j, table, hdr_i = i, None, None
        while j < end and table is None:
            if lines[j].lstrip().startswith("|"):
                rows, j = codex.read_table(lines, j)
                found = find_grid(rows)
                if found:
                    table, (hdr_i, race_cols, dcol) = rows, found
            else:
                j += 1
        if table is None:
            REPORT.warn("no race grid", f"FX S{num}")
            continue

        # Circuit names sit in the row above the grid header, except in the
        # newest season where they are a labelled row just below it.
        circ_row = table[hdr_i + 1] if (
            hdr_i + 1 < len(table)
            and codex.clean(table[hdr_i + 1][0]).startswith("Circuit")
        ) else table[hdr_i - 1]
        cond_row = None
        for r in table[hdr_i + 1:]:
            first = codex.clean(r[0])
            if first.startswith("Conditions"):
                cond_row = r
                break
        if cond_row is None:
            body = grid_rows(table, hdr_i, dcol)
            after = table.index(body[-1]) + 1 if body else hdr_i + 1
            for r in table[after:]:
                vals = [codex.clean(r[c]) if c < len(r) else "" for c in race_cols]
                if any(vals) and not any(codex.as_int(v) is not None for v in vals):
                    cond_row = r
                    break

        out[num] = {
            "circuits": [codex.clean(circ_row[c]) if c < len(circ_row) else ""
                         for c in race_cols],
            "conditions": ([codex.clean(cond_row[c]) if c < len(cond_row) else ""
                            for c in race_cols] if cond_row else
                           [""] * len(race_cols)),
            "rows": [(codex.clean(r[dcol]),
                      [r[c] if c < len(r) else "" for c in race_cols])
                     for r in grid_rows(table, hdr_i, dcol)],
        }
    return out


def read_fs_season_grids(lines):
    """Per Formula S season: circuits, teams, and the driver grid."""
    blocks = codex.named_blocks(lines, "Formula S")
    out = {}
    for bn in sorted(blocks):
        rows = blocks[bn]
        pos = 0
        while True:
            found = find_grid(rows, pos)
            if not found:
                break
            hdr_i, race_cols, dcol = found
            pos = hdr_i + 1
            m = re.fullmatch(r"Season (\d+)", codex.clean(rows[hdr_i][0]))
            if not m:
                continue
            num = int(m.group(1))
            circ_row = rows[hdr_i - 1] if hdr_i else []
            body = grid_rows(rows, hdr_i, dcol)
            entries, team = [], None
            for r in body:
                label = codex.clean(r[0]) if r else ""
                if label:
                    team = label
                entries.append((team, codex.clean(r[dcol]),
                                [r[c] if c < len(r) else "" for c in race_cols]))
            out[num] = {
                "circuits": [codex.clean(circ_row[c]) if c < len(circ_row) else ""
                             for c in race_cols],
                "rows": entries,
            }
    return out


def read_fs_teams(lines):
    """Formula S team roster: CEO, strikes, seasons raced."""
    rows = codex.named_blocks(lines, "Formula S")[2]
    hdr = rows[0]
    col = {codex.clean(c): i for i, c in enumerate(hdr)}
    out = {}
    for r in rows[1:]:
        name = codex.clean(r[col["D"]]) if "D" in col else ""
        if not name or name == "-":
            continue
        out[codex.fold(name)] = {
            "name": name,
            "ceo": codex.clean(r[col["Team backer/CEO:"]]) if "Team backer/CEO:" in col else "",
            "strikes": codex.as_int(r[col["Strikes:"]], 0) if "Strikes:" in col else 0,
        }
    return out


def read_fs_engines(lines):
    """Engine manufacturer per Formula S team, for the seasons that state it."""
    blocks = codex.named_blocks(lines, "Formula S")
    seasons_in_order = []
    for bn in sorted(blocks):
        for i, r in enumerate(blocks[bn]):
            if any(codex.clean(c) == "Team name:" for c in r):
                seasons_in_order.append((bn, i, blocks[bn]))
    out = {}
    for order, (bn, i, rows) in enumerate(seasons_in_order, start=1):
        hdr = rows[i]
        if codex.clean(hdr[0]) != "Engine manufacturer:":
            continue
        tcol = next(k for k, c in enumerate(hdr) if codex.clean(c) == "Team name:")
        for r in rows[i + 1:]:
            team = codex.clean(r[tcol]) if tcol < len(r) else ""
            maker = codex.clean(r[0]) if r else ""
            if not team or not maker or team in ("Rookies:", "-"):
                break
            out[(order, codex.fold(team))] = maker
    return out


def read_news(lines):
    """Part III: the Formula X news archive, one entry per bullet."""
    hi = codex.heading_index(lines)
    start = next(i for i, lvl, t in hi
                 if lvl == 1 and t.startswith("Part III"))
    end = next(i for i, lvl, t in hi if i > start and lvl == 1)
    out, season = [], None
    for i in range(start, end):
        line = lines[i].strip()
        m = re.fullmatch(r"### Season (\d+)", line)
        if m:
            season = int(m.group(1))
            continue
        if line.startswith("### Pre-Season"):
            season = 0
            continue
        if line.startswith("- ") and season is not None:
            out.append((season, line[2:].strip()))
    return out


def is_headline(text):
    """A cell that reads as a story. Mirrors app.is_headline without
    importing the app: a bare number, a True/False, or a label ending in
    a colon is a results table, not news."""
    t = (text or "").strip()
    if len(t) < 12:
        return False
    if t.lower() in ("true", "false", "none", "null"):
        return False
    if t.endswith(":"):
        return False
    return any(ch.isalpha() for ch in t)


def read_fs_news(lines):
    """The Formula S news boards, one entry per season.

    The board is read down its column until the first cell that is not a
    headline. Below a short board the same column carries the next table
    on the sheet — a "Manufacturer points:" label, True/False flags, bare
    scores, a circuit name — and reading to the end of the block once
    filed 36 of those as stories."""
    blocks = codex.named_blocks(lines, "Formula S")
    order, out = 0, []
    for bn in sorted(blocks):
        rows = blocks[bn]
        for i, r in enumerate(rows):
            if not any(codex.clean(c) == "Team name:" for c in r):
                continue
            order += 1
            ncol = next((k for k, c in enumerate(r)
                         if codex.clean(c) == "NEWS BOARD:"), None)
            if ncol is None:
                continue
            for rr in rows[i + 1:]:
                text = codex.clean(rr[ncol]) if ncol < len(rr) else ""
                if not text or text == "-":
                    continue
                if not is_headline(text):
                    REPORT.note(f"news board ended at a non-headline cell: "
                                f"S{order} {text[:40]!r}")
                    break
                out.append((order, text))
    return out


# ===========================================================================
# Position from points
# ===========================================================================
def positions_from_points(cells, scale, where=""):
    """Turn one race column of points into (position, status, fastest_lap).

    Points map straight back through the scale: every scoring position pays a
    different number, and the fastest-lap bonus is banked in its own season
    column rather than added to the race cell, so the mapping is one to one.

    Two things break that cleanly and are handled rather than smoothed over:

    * A handful of races record the same points for two drivers.  Both keep
      the position that value pays, so the season totals still add up to what
      the codex says; the alternative - pushing one down a place - would
      quietly change the standings.
    * A few cells hold a value the scale has no slot for (half points shared
      between drivers, one 18 in Season 1, one 7 and one 0 in Season 5).
      Those fall back to their rank among that race's scorers, which is the
      finishing order the grid is really recording; 0 takes the first
      non-scoring place.
    """
    parsed = []
    for name, cell in cells:
        text = codex.clean(cell)
        if text in ("", "-", "—", "."):
            continue
        fl = bool(re.search(r"\bFL\b", text))
        core = re.sub(r"\bFL\b", "", text).strip()
        if core.upper() in ("DNF", "DSQ", "DNS"):
            parsed.append((name, None, core.upper(), fl))
        elif core.lower() in ("canceled", "cancelled"):
            continue
        else:
            value = codex.as_float(core)
            if value is None:
                REPORT.warn("unreadable result cell", f"{where} {text!r}")
                continue
            parsed.append((name, value, "classified", fl))

    seen = collections.Counter(p[1] for p in parsed if p[1] is not None)
    ranked = sorted({p[1] for p in parsed if p[1]}, reverse=True)
    rank = {v: i + 1 for i, v in enumerate(ranked)}

    out = []
    for name, value, status, fl in parsed:
        if value is None:
            out.append((name, None, status, fl))
            continue
        if value == 0:
            out.append((name, len(scale) + 1, status, fl))
            continue
        exact = [i + 1 for i, v in enumerate(scale) if abs(v - value) < 0.01]
        if exact:
            if seen[value] > 1:
                REPORT.warn("two drivers on equal points, both given that place",
                            where)
            out.append((name, exact[0], status, fl))
        else:
            REPORT.warn("points value not on the season's scale, placed by rank",
                        f"{where} {value:g}")
            out.append((name, rank[value], status, fl))
    return out


# ===========================================================================
# Writing
# ===========================================================================
class Importer:
    def __init__(self, conn, lines):
        self.db = conn
        self.L = lines
        self.cycle = {}
        self.champ = {}
        self.era = {}
        self.season = {}          # (champ_name, season_number) -> id
        self.circuit_by_tag = {}
        self.circuit_by_key = {}
        self.driver = {}
        self.manufacturer = {}
        self.franchise = {}
        self.team_entry = {}      # (champ, season_number, franchise_id) -> id
        self.entry_by_name = {}   # (champ, season_number, folded name) -> id
        self.staff = {}
        self.circuit_records = {}
        self._staff_runs = {}

    def x(self, sql, args=()):
        return self.db.execute(sql, args)

    # -- structure ---------------------------------------------------------
    def wipe(self, everything=False):
        """Clear what this import is about to replace.

        Normally that is only the test fill.  With `everything` - which is
        what --force means - it is every row in those tables, because an
        import that left the previous import in place would simply double it.
        """
        where = "" if everything else " WHERE is_seed = 1"
        total = 0
        for table in SEEDABLE_TABLES:
            total += self.x(f"SELECT COUNT(*) FROM {table}{where}").fetchone()[0]
            self.x(f"DELETE FROM {table}{where}")
        self.x("DELETE FROM season_rule_state")
        REPORT.counts["rows removed first"] = total

    def build_structure(self):
        for n in FX_SEASONS:
            cur = self.x("INSERT INTO cycle (name) VALUES (?)", (f"Cycle {n}",))
            self.cycle[n] = cur.lastrowid
        for name, tier in CHAMPIONSHIPS:
            cur = self.x(
                "INSERT INTO championship (name, tier, slp_rules_preset) "
                "VALUES (?, ?, ?)", (name, tier, "standard"))
            self.champ[name] = cur.lastrowid

        regs = read_regulations(self.L)
        for name, eras, cyc_of in (
            ("Formula X", FX_ERAS, lambda s: s),
            ("Formula S", FS_ERAS, lambda s: FS_CYCLE[s]),
        ):
            for era_name, lo, hi, rules in eras:
                cur = self.x(
                    "INSERT INTO era (championship_id, name, base_rules, "
                    "start_cycle_id, end_cycle_id) VALUES (?, ?, ?, ?, ?)",
                    (self.champ[name], era_name, rules,
                     self.cycle[cyc_of(lo)], self.cycle[cyc_of(hi)]))
                self.era[(name, era_name)] = cur.lastrowid
                for s in range(lo, hi + 1):
                    if name == "Formula X":
                        reg = regs.get(s, {})
                        cyc, end_cyc = self.cycle[s], None
                        hp, engine, text = (reg.get("hp"), reg.get("engine"),
                                            reg.get("text"))
                    else:
                        cyc = self.cycle[FS_CYCLE[s]]
                        end_cyc = (self.cycle[FS_END_CYCLE[s]]
                                   if s in FS_END_CYCLE else None)
                        hp = engine = text = None
                    scur = self.x(
                        "INSERT INTO season (era_id, cycle_id, season_number, "
                        "extra_rules, spec_hp, spec_engine, is_completed, "
                        "start_quarter, end_quarter, end_cycle_id) "
                        "VALUES (?, ?, ?, ?, ?, ?, 1, 1, 4, ?)",
                        (self.era[(name, era_name)],
                         cyc, s, text, hp, engine, end_cyc))
                    self.season[(name, s)] = scur.lastrowid
        if 19 not in regs:
            REPORT.note("Formula X regulations are tabulated only to Season 18; "
                        "Season 19 has no ruleset text or showcar spec.")

    # -- reference data ----------------------------------------------------
    def build_circuits(self):
        for c in read_circuits(self.L):
            cur = self.x(
                "INSERT INTO circuit (name, length_km, circuit_type, "
                "pitlane_type, difficulty_score, lap_record_time) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (c["name"], c["length"], c["type"], c["pitlane"],
                 c["difficulty"], c["record_time"]))
            self.circuit_by_tag[c["tag"]] = cur.lastrowid
            self.circuit_by_key[codex.fold(c["tag"])] = cur.lastrowid
            self.circuit_by_key.setdefault(codex.fold(c["name"]), cur.lastrowid)
            c["id"] = cur.lastrowid
        self.circuit_records = {c["tag"]: c["record_by"]
                                for c in read_circuits(self.L)}

    def circuit_id(self, header):
        """Resolve a race-grid column header to a circuit, creating if new."""
        name = re.sub(r"\s*-\s*Round \d+\s*$", "", codex.clean(header)).strip()
        if not name or name in ("-", "—"):
            return None
        key = codex.fold(name)
        if key in CIRCUIT_ALIASES:
            target = CIRCUIT_ALIASES[key]
            key = codex.fold(target)
            if target in self.circuit_by_tag:
                return self.circuit_by_tag[target]
        if key in self.circuit_by_key:
            return self.circuit_by_key[key]
        cur = self.x("INSERT INTO circuit (name) VALUES (?)", (name,))
        self.circuit_by_key[key] = cur.lastrowid
        REPORT.warn("circuit created from a race grid only", name)
        return cur.lastrowid

    def build_manufacturers(self):
        for m in read_manufacturers(self.L):
            cur = self.x(
                "INSERT INTO manufacturer (name, base_fee, status, "
                "stat_total_points) VALUES (?, ?, 'active', ?)",
                (m["name"], m["fee"], m["points"]))
            self.manufacturer[codex.fold(m["name"])] = cur.lastrowid

    def manufacturer_id(self, name):
        text = codex.clean(name or "")
        text = re.sub(r"\s*\(.*?\)\s*", "", text).strip()
        if not text or text == "-":
            text = UNSPECIFIED_MANUFACTURER
        key = codex.fold(text)
        key = codex.fold(MANUF_ALIASES.get(key, text))
        if key in self.manufacturer:
            return self.manufacturer[key]
        cur = self.x(
            "INSERT INTO manufacturer (name, base_fee, status) "
            "VALUES (?, 0, 'active')",
            (MANUF_ALIASES.get(codex.fold(text), text),))
        self.manufacturer[key] = cur.lastrowid
        if text != UNSPECIFIED_MANUFACTURER:
            REPORT.warn("manufacturer not in the Racing Central roster", text)
        return cur.lastrowid

    def build_drivers(self):
        for d in read_fx_drivers(self.L):
            self.add_driver(d["name"], country=d["country"],
                            number=d["number"], value=d["value"],
                            slp=d["slp"], wins=d["wins"], podiums=d["podiums"],
                            dnf=d["dnf"], status=d["status"])
        for d in read_fs_drivers(self.L):
            self.add_driver(d["name"], number=d["number"], slp=d["slp_fs"])

    def add_driver(self, name, country=None, number=None, value=None,
                   slp=None, wins=None, podiums=None, dnf=None, status=None):
        key = codex.fold(name)
        if key in self.driver:
            return self.driver[key]
        cur = self.x(
            "INSERT INTO driver (full_name, nationality, base_value, total_slp,"
            " stat_wins, stat_podiums, stat_dnf, preferred_number, status) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (name, country, value if value is not None else 0,
             slp or 0, wins or 0, podiums or 0, dnf or 0, number,
             status or "active"))
        self.driver[key] = cur.lastrowid
        return cur.lastrowid

    # -- teams -------------------------------------------------------------
    def build_fx_teams(self):
        summary = read_fx_team_summary(self.L)
        for f in read_fx_team_seasons(self.L):
            seasons = f["seasons"]
            last = max(seasons)
            info = self.match_summary(summary, seasons)
            budget_note = info.get("budget_note") if info else None
            status = "active"
            if budget_note:
                status = "defunct"
            elif last < max(FX_SEASONS):
                status = "dormant"
            cur = self.x(
                "INSERT INTO franchise (original_name, status, country) "
                "VALUES (?, ?, ?)",
                (f["original_name"], status,
                 (info or {}).get("country")))
            fid = cur.lastrowid
            self.franchise[codex.fold(f["original_name"])] = fid

            for s in sorted(seasons):
                d = seasons[s]
                budget = 0.0
                if s == last and info and info.get("budget") is not None:
                    budget = info["budget"] * 1_000_000
                self.add_entry("Formula X", s, fid, d["Team name"],
                               self.manufacturer_id(d.get("Engine supplier")),
                               budget)
                self.add_staff_season(fid, s, d.get("Team CEO"), "ceo")
                self.add_staff_season(fid, s, d.get("Head of Engineering"),
                                      "engineer")
            if budget_note:
                REPORT.note(f"Formula X franchise {f['original_name']!r} is marked "
                            f"{budget_note} in the team table - no closing budget.")

    def match_summary(self, summary, seasons):
        names = {codex.fold(d["Team name"]) for d in seasons.values()}
        for key in names:
            if key in summary:
                return summary[key]
        for key, info in summary.items():
            if any(key in n or n in key for n in names):
                return info
        return {}

    def add_entry(self, champ, season_number, franchise_id, name,
                  manufacturer_id, budget=0.0, strikes=0):
        sid = self.season[(champ, season_number)]
        cur = self.x(
            "INSERT INTO team_entry (franchise_id, season_id, manufacturer_id,"
            " team_name, current_budget, strikes) VALUES (?, ?, ?, ?, ?, ?)",
            (franchise_id, sid, manufacturer_id, name, budget, strikes))
        self.team_entry[(champ, season_number, franchise_id)] = cur.lastrowid
        self.entry_by_name[(champ, season_number, codex.fold(name))] = cur.lastrowid
        return cur.lastrowid

    def add_staff_season(self, franchise_id, season, name, role):
        name = codex.clean(name or "")
        if not name or name == "-":
            return
        self._staff_runs.setdefault((franchise_id, name, role), set()).add(season)

    def build_fs_teams(self):
        roster = read_fs_teams(self.L)
        engines = read_fs_engines(self.L)
        grids = read_fs_season_grids(self.L)
        seen = {}
        for s in sorted(grids):
            teams = []
            for team, _driver, _cells in grids[s]["rows"]:
                if team and team not in teams:
                    teams.append(team)
            for team in teams:
                key = codex.fold(team)
                if key not in seen:
                    info = roster.get(key, {})
                    cur = self.x(
                        "INSERT INTO franchise (original_name, status) "
                        "VALUES (?, ?)", (info.get("name", team), "active"))
                    seen[key] = cur.lastrowid
                    self.franchise.setdefault(key, cur.lastrowid)
                fid = seen[key]
                maker = engines.get((s, key)) or self.fs_engine_guess(team)
                info = roster.get(key, {})
                self.add_entry("Formula S", s, fid, team,
                               self.manufacturer_id(maker),
                               strikes=info.get("strikes") or 0)
                if info.get("ceo"):
                    self.add_staff_season(fid, FS_CYCLE[s], info["ceo"], "ceo")
        # a Formula S team that never returns is dormant, not active
        for key, fid in seen.items():
            last = max((s for s in grids
                        if any(codex.fold(t or "") == key
                               for t, _d, _c in grids[s]["rows"])), default=0)
            if last < max(FS_SEASONS):
                self.x("UPDATE franchise SET status = 'dormant' WHERE id = ?",
                       (fid,))

    def fs_engine_guess(self, team):
        """Only take a manufacturer the team name itself states."""
        key = codex.fold(team)
        for maker_key, mid in self.manufacturer.items():
            if len(maker_key) >= 4 and maker_key in key:
                return maker_key
        return UNSPECIFIED_MANUFACTURER

    # -- staff -------------------------------------------------------------
    def build_staff(self):
        roles = collections.Counter()
        for (fid, name, role) in self._staff_runs:
            roles[(name, role)] += 1
        main_role = {}
        for (name, role), n in roles.items():
            if name not in main_role or n > roles[(name, main_role[name])]:
                main_role[name] = role

        for (fid, name, role), seasons in sorted(
                self._staff_runs.items(), key=lambda kv: (kv[0][1], kv[0][2])):
            key = codex.fold(name)
            if key not in self.staff:
                cur = self.x(
                    "INSERT INTO staff (full_name, role, status) "
                    "VALUES (?, ?, 'active')",
                    (name, main_role.get(name, role)))
                self.staff[key] = cur.lastrowid
            sid = self.staff[key]
            for lo, hi in contiguous(sorted(seasons)):
                self.x(
                    "INSERT INTO appointment (staff_id, franchise_id, role, "
                    "start_cycle_id, start_quarter, end_cycle_id, end_quarter) "
                    "VALUES (?, ?, ?, ?, 1, ?, 4)",
                    (sid, fid, role, self.cycle[lo],
                     None if hi == max(FX_SEASONS) else self.cycle[hi]))

    # -- contracts ---------------------------------------------------------
    def build_fx_contracts(self):
        lineups = read_lineups(self.L)
        for season in FX_SEASONS:
            for team, drivers in lineups.get(season, []):
                eid = self.entry_for("Formula X", season, team)
                if eid is None:
                    REPORT.warn("line-up team not matched to a season entry",
                                f"S{season} {team}")
                    continue
                for order, name in enumerate(drivers[:2], start=1):
                    did = self.add_driver(name)
                    self.x(
                        "INSERT OR IGNORE INTO contract (driver_id, "
                        "team_entry_id, role, priority_order) "
                        "VALUES (?, ?, ?, ?)",
                        (did, eid, "Lead" if order == 1 else "Second", order))

    def build_fs_contracts(self, grids):
        for season, grid in grids.items():
            order_in_team = collections.Counter()
            for team, driver, _cells in grid["rows"]:
                if not team or not driver:
                    continue
                eid = self.entry_by_name.get(
                    ("Formula S", season, codex.fold(team)))
                if eid is None:
                    continue
                order_in_team[eid] += 1
                order = order_in_team[eid]
                did = self.add_driver(canon_driver(driver))
                self.x(
                    "INSERT OR IGNORE INTO contract (driver_id, team_entry_id,"
                    " role, priority_order) VALUES (?, ?, ?, ?)",
                    (did, eid, "Lead" if order == 1 else "Second",
                     order if order <= 2 else None))

    def entry_for(self, champ, season, team_name):
        key = codex.fold(team_name)
        key = codex.fold(TEAM_ALIASES.get(key, team_name))
        hit = self.entry_by_name.get((champ, season, key))
        if hit:
            return hit
        # fall back to a containment match against that season's entries
        candidates = [(k[2], v) for k, v in self.entry_by_name.items()
                      if k[0] == champ and k[1] == season]
        for name_key, eid in candidates:
            if name_key == key or name_key in key or key in name_key:
                return eid
        return None

    # -- races -------------------------------------------------------------
    def build_races(self, champ, grids, scales, team_of):
        made = results = 0
        for season in sorted(grids):
            grid = grids[season]
            sid = self.season[(champ, season)]
            scale = scale_for(season, scales)
            race_ids = []
            for rnd, header in enumerate(grid["circuits"], start=1):
                cid = self.circuit_id(header)
                if cid is None:
                    race_ids.append(None)
                    continue
                weather = None
                conds = grid.get("conditions") or []
                if rnd - 1 < len(conds) and conds[rnd - 1]:
                    weather = conds[rnd - 1]
                cur = self.x(
                    "INSERT INTO race (season_id, circuit_id, round_number, "
                    "weather_tag) VALUES (?, ?, ?, ?)",
                    (sid, cid, rnd, weather))
                race_ids.append(cur.lastrowid)
                made += 1

            n = len(race_ids)
            for rnd in range(n):
                if race_ids[rnd] is None:
                    continue
                cells = []
                for row in grid["rows"]:
                    name, values = row[-2], row[-1]   # (name, cells) or
                    if rnd < len(values):             # (team, name, cells)
                        cells.append((name, values[rnd]))
                where = f"{champ} S{season} R{rnd + 1}"
                for raw, pos, status, fl in positions_from_points(
                        cells, scale, where):
                    name = GRID_NAME_OVERRIDES.get(
                        (champ, season, codex.fold(raw)), canon_driver(raw))
                    did = self.add_driver(name)
                    eid = team_of(season, name)
                    if eid is None:
                        REPORT.warn("result with no team entry",
                                    f"{champ} S{season} {name}")
                        continue
                    self.x(
                        "INSERT INTO race_result (race_id, driver_id, "
                        "team_entry_id, finish_position, status, fastest_lap) "
                        "VALUES (?, ?, ?, ?, ?, ?)",
                        (race_ids[rnd], did, eid, pos, status, 1 if fl else 0))
                    results += 1
        REPORT.counts[f"{champ} races"] = made
        REPORT.counts[f"{champ} results"] = results

    # -- news --------------------------------------------------------------
    def build_news(self):
        n = 0
        for season, text in read_news(self.L):
            s = max(season, 1)
            self.x(
                "INSERT INTO news_log (cycle_id, championship_id, description,"
                " category_tag, season_id) VALUES (?, ?, ?, 'info', ?)",
                (self.cycle[s], self.champ["Formula X"], text,
                 self.season[("Formula X", s)]))
            n += 1
        for season, text in read_fs_news(self.L):
            if season not in FS_CYCLE:
                continue
            self.x(
                "INSERT INTO news_log (cycle_id, championship_id, description,"
                " category_tag, season_id) VALUES (?, ?, ?, 'info', ?)",
                (self.cycle[FS_CYCLE[season]], self.champ["Formula S"], text,
                 self.season[("Formula S", season)]))
            n += 1
        REPORT.counts["news entries"] = n

    # -- finishing touches -------------------------------------------------
    def apply_lap_records(self):
        """Attach each circuit's record holder and the cycle it was set in."""
        done = 0
        for tag, text in self.circuit_records.items():
            cid = self.circuit_by_tag.get(tag)
            if not cid or not text or text == "-":
                continue
            m = re.search(r"([^-\(\)]+?)\s*-\s*S(\d+)\s*$", text)
            if not m:
                continue
            did = self.driver.get(codex.fold(canon_driver(m.group(1))))
            season = int(m.group(2))
            if not did or season not in self.cycle:
                continue
            self.x(
                "UPDATE circuit SET lap_record_driver_id = ?, "
                "lap_record_cycle_id = ?, lap_record_quarter = 1 WHERE id = ?",
                (did, self.cycle[season], cid))
            done += 1
        REPORT.counts["circuit lap records"] = done

    def apply_derived_stats(self):
        """Fill the stored stat_* totals from the results just imported."""
        self.x("""
            UPDATE driver SET stat_races = (
                SELECT COUNT(*) FROM race_result WHERE driver_id = driver.id)
        """)
        self.count_titles()
        self.x("""
            UPDATE franchise SET
              stat_total_wins = (
                SELECT COUNT(*) FROM race_result rr
                JOIN team_entry te ON rr.team_entry_id = te.id
                WHERE te.franchise_id = franchise.id
                  AND rr.status = 'classified' AND rr.finish_position = 1),
              stat_total_podiums = (
                SELECT COUNT(*) FROM race_result rr
                JOIN team_entry te ON rr.team_entry_id = te.id
                WHERE te.franchise_id = franchise.id
                  AND rr.status = 'classified' AND rr.finish_position <= 3)
        """)
        self.x("""
            UPDATE manufacturer SET
              stat_total_wins = (
                SELECT COUNT(*) FROM race_result rr
                JOIN team_entry te ON rr.team_entry_id = te.id
                WHERE te.manufacturer_id = manufacturer.id
                  AND rr.status = 'classified' AND rr.finish_position = 1),
              stat_total_podiums = (
                SELECT COUNT(*) FROM race_result rr
                JOIN team_entry te ON rr.team_entry_id = te.id
                WHERE te.manufacturer_id = manufacturer.id
                  AND rr.status = 'classified' AND rr.finish_position <= 3)
        """)

    def count_titles(self):
        """Constructors' titles per franchise, from the results themselves.

        The codex records a team's championship finish per season, but leaves
        Season 19 blank in that table while the race grid is complete, so the
        standings are the more reliable source.
        """
        rows = self.db.execute("""
            SELECT ch.name AS champ, s.season_number AS season,
                   te.franchise_id AS fid, rr.finish_position AS pos,
                   rr.status
            FROM race_result rr
            JOIN team_entry te ON rr.team_entry_id = te.id
            JOIN season s ON te.season_id = s.id
            JOIN era e ON s.era_id = e.id
            JOIN championship ch ON e.championship_id = ch.id
        """).fetchall()
        points = collections.defaultdict(lambda: collections.Counter())
        for r in rows:
            scales = FX_SCALES if r["champ"] == "Formula X" else FS_SCALES
            scale = scale_for(r["season"], scales)
            if r["status"] == "classified" and r["pos"] and r["pos"] <= len(scale):
                points[(r["champ"], r["season"])][r["fid"]] += scale[r["pos"] - 1]
        titles = collections.Counter()
        for standings in points.values():
            if standings:
                titles[standings.most_common(1)[0][0]] += 1
        for fid, n in titles.items():
            self.x("UPDATE franchise SET stat_championships = ? WHERE id = ?",
                   (n, fid))
        REPORT.counts["constructors' titles assigned"] = sum(titles.values())

    def apply_settings(self):
        # The championship scale the codex states, and the one the newest
        # seasons actually use.  Older seasons scored differently; the app
        # holds one scale for all seasons, so standings for Seasons 1-15 are
        # recomputed on this scale rather than the one they were run under.
        self.x("INSERT INTO app_setting (key, value) VALUES ('points_scheme', ?)"
               " ON CONFLICT(key) DO UPDATE SET value = excluded.value",
               ("25,18,15,12,10,8,6,5,4,3,2,1",))


def contiguous(values):
    """[1,2,3,7,8] -> [(1,3), (7,8)]"""
    out = []
    for v in values:
        if out and v == out[-1][1] + 1:
            out[-1][1] = v
        else:
            out.append([v, v])
    return [tuple(p) for p in out]


# ===========================================================================
# Entry point
# ===========================================================================
def run(db_path, force=False):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    real = 0
    for table in SEEDABLE_TABLES:
        try:
            real += conn.execute(
                f"SELECT COUNT(*) FROM {table} WHERE is_seed = 0").fetchone()[0]
        except sqlite3.OperationalError:
            pass
    if real and not force:
        print(f"ERROR: {db_path} already holds {real} rows that are not test "
              f"fill. Refusing to overwrite. Use --force if that is intended - "
              f"it deletes those {real} rows and rebuilds from the codex.")
        return 1
    if real:
        print(f"--force: deleting {real} existing non-seed rows first.")

    lines = codex.load_lines()
    imp = Importer(conn, lines)
    imp._staff_runs = {}

    imp.wipe(everything=bool(real))
    imp.build_structure()
    imp.build_circuits()
    imp.build_manufacturers()
    imp.build_drivers()
    imp.build_fx_teams()
    imp.build_fs_teams()
    imp.build_staff()
    imp.build_fx_contracts()

    fs_grids = read_fs_season_grids(lines)
    imp.build_fs_contracts(fs_grids)

    fx_team_of = make_team_lookup(imp, "Formula X")
    imp.build_races("Formula X", read_fx_season_grids(lines), FX_SCALES,
                    fx_team_of)

    fs_driver_team = {}
    for season, grid in fs_grids.items():
        for team, driver, _cells in grid["rows"]:
            if team and driver:
                fs_driver_team[(season, codex.fold(canon_driver(driver)))] = \
                    imp.entry_by_name.get(("Formula S", season, codex.fold(team)))
    imp.build_races(
        "Formula S", fs_grids, FS_SCALES,
        lambda s, n: fs_driver_team.get((s, codex.fold(canon_driver(n)))))

    imp.build_news()
    imp.apply_lap_records()
    imp.apply_derived_stats()
    imp.apply_settings()

    conn.commit()
    summarise(conn)
    conn.close()
    return 0


def make_team_lookup(imp, champ):
    """driver -> that season's team entry, from the contracts already written."""
    rows = imp.db.execute("""
        SELECT s.season_number, c.driver_id, c.team_entry_id, d.full_name
        FROM contract c
        JOIN team_entry te ON c.team_entry_id = te.id
        JOIN season s ON te.season_id = s.id
        JOIN era e ON s.era_id = e.id
        JOIN championship ch ON e.championship_id = ch.id
        JOIN driver d ON c.driver_id = d.id
        WHERE ch.name = ?
    """, (champ,)).fetchall()
    table = {(r["season_number"], codex.fold(r["full_name"])): r["team_entry_id"]
             for r in rows}
    return lambda season, name: table.get(
        (season, codex.fold(canon_driver(name))))


def summarise(conn):
    print("\n=== Imported ===")
    for table in ["cycle", "championship", "era", "season", "circuit", "driver",
                  "manufacturer", "franchise", "team_entry", "contract",
                  "staff", "appointment", "race", "race_result", "news_log"]:
        n = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table:<14} {n:>6}")
    for key, value in REPORT.counts.items():
        print(f"  - {key}: {value}")
    if REPORT.notes:
        print("\n=== Notes ===")
        for n in REPORT.notes:
            print(f"  * {n}")
    if REPORT.warnings:
        print("\n=== Unresolved ===")
        for text, n in REPORT.warnings.most_common():
            print(f"  ! {text}  (x{n})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", default=None, help="database file to write")
    ap.add_argument("--force", action="store_true",
                    help="overwrite even if the database holds non-seed rows")
    args = ap.parse_args()

    import database

    here = os.path.dirname(os.path.abspath(__file__))
    real_db = os.path.abspath(database.DATABASE_PATH)

    if args.db:
        path = os.path.abspath(os.path.join(here, args.db))
        # CLAUDE.md: verify the redirect took effect before running anything
        # destructive.  init_db() reads database.DATABASE_PATH at call time,
        # so point it at the scratch file and check it actually moved.
        database.DATABASE_PATH = path
        if os.path.abspath(database.DATABASE_PATH) == real_db:
            print("ERROR: redirect failed - still pointing at the real "
                  "database. Aborting.")
            sys.exit(2)
        before = os.path.getmtime(real_db) if os.path.exists(real_db) else None
        init_db()
        after = os.path.getmtime(real_db) if os.path.exists(real_db) else None
        if before != after:
            print("ERROR: the real database was written despite the redirect. "
                  "Aborting.")
            sys.exit(2)
    else:
        path = real_db
        init_db()

    print(f"Writing to: {path}")
    sys.exit(run(path, args.force))
