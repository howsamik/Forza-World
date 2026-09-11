"""
Check an imported database against the codex it came from.

Recomputes each season's driver points from the stored finishing positions,
using that season's own scale, and compares them with the season totals the
codex records.  Also checks per-team wins and podiums for Formula X.

    python verify_codex.py --db ifma_import.db
"""

import argparse
import collections
import os
import re
import sqlite3

import codex
import import_codex as ic


def fx_fastest_lap_points(lines):
    """{season: {driver: fastest-lap points}} - the codex banks these in a
    season column rather than in the race cells, so a season total is
    position points + this."""
    out = {}
    hi = codex.heading_index(lines)
    starts = [(i, t) for i, lvl, t in hi
              if lvl == 2 and re.fullmatch(r"Season \d+", t)]
    part_vi = next(i for i, lvl, t in hi if lvl == 1 and t.startswith("Part VI"))
    for k, (i, title) in enumerate(starts):
        num = int(title.split()[1])
        end = starts[k + 1][0] if k + 1 < len(starts) else part_vi
        j, table, hdr_i = i, None, None
        while j < end and table is None:
            if lines[j].lstrip().startswith("|"):
                rows, j = codex.read_table(lines, j)
                found = ic.find_grid(rows)
                if found:
                    table, (hdr_i, _c, dcol) = rows, found
            else:
                j += 1
        if table is None:
            continue
        fcol = next((c for c, n in enumerate(table[hdr_i])
                     if codex.clean(n).startswith("Fastest lap points")), None)
        got = {}
        if fcol is not None:
            for r in ic.grid_rows(table, hdr_i, dcol):
                name = ic.GRID_NAME_OVERRIDES.get(
                    ("Formula X", num, codex.fold(r[dcol])),
                    ic.canon_driver(r[dcol]))
                if fcol < len(r):
                    got[codex.fold(name)] = codex.as_int(r[fcol], 0)
        out[num] = got
    return out


def codex_driver_totals(lines):
    """{(championship, season): {driver: total}} straight from the codex."""
    out = {}
    hi = codex.heading_index(lines)
    starts = [(i, t) for i, lvl, t in hi
              if lvl == 2 and re.fullmatch(r"Season \d+", t)]
    part_vi = next(i for i, lvl, t in hi if lvl == 1 and t.startswith("Part VI"))
    for k, (i, title) in enumerate(starts):
        num = int(title.split()[1])
        end = starts[k + 1][0] if k + 1 < len(starts) else part_vi
        j, table, hdr_i = i, None, None
        while j < end and table is None:
            if lines[j].lstrip().startswith("|"):
                rows, j = codex.read_table(lines, j)
                found = ic.find_grid(rows)
                if found:
                    table, (hdr_i, _cols, dcol) = rows, found
            else:
                j += 1
        if table is None:
            continue
        tcol = next((c for c, name in enumerate(table[hdr_i])
                     if codex.clean(name) in ("Championship end result:",
                                              "Championship points:")), None)
        totals = {}
        for r in ic.grid_rows(table, hdr_i, dcol):
            name = ic.canon_driver(r[dcol])
            name = ic.GRID_NAME_OVERRIDES.get(
                ("Formula X", num, codex.fold(r[dcol])), name)
            if tcol is not None and tcol < len(r):
                v = codex.as_int(r[tcol])
                if v is not None:
                    totals[name] = v
        out[("Formula X", num)] = totals

    for num, grid in ic.read_fs_season_grids(lines).items():
        out[("Formula S", num)] = {}
    blocks = codex.named_blocks(lines, "Formula S")
    for bn in sorted(blocks):
        rows = blocks[bn]
        pos = 0
        while True:
            found = ic.find_grid(rows, pos)
            if not found:
                break
            hdr_i, _cols, dcol = found
            pos = hdr_i + 1
            m = re.fullmatch(r"Season (\d+)", codex.clean(rows[hdr_i][0]))
            if not m:
                continue
            num = int(m.group(1))
            tcol = next((c for c, name in enumerate(rows[hdr_i])
                         if codex.clean(name).startswith("Championship end")),
                        None)
            totals = {}
            for r in ic.grid_rows(rows, hdr_i, dcol):
                if tcol is not None and tcol < len(r):
                    v = codex.as_float(r[tcol])
                    if v is not None:
                        totals[ic.canon_driver(r[dcol])] = v
            out[("Formula S", num)] = totals
    return out


def db_driver_totals(conn):
    """{(championship, season): {driver: total}} recomputed from the database."""
    rows = conn.execute("""
        SELECT ch.name AS champ, s.season_number AS season,
               d.full_name AS driver, rr.finish_position AS pos, rr.status
        FROM race_result rr
        JOIN race r      ON rr.race_id = r.id
        JOIN season s    ON r.season_id = s.id
        JOIN era e       ON s.era_id = e.id
        JOIN championship ch ON e.championship_id = ch.id
        JOIN driver d    ON rr.driver_id = d.id
    """).fetchall()
    out = collections.defaultdict(lambda: collections.defaultdict(float))
    for r in rows:
        scales = ic.FX_SCALES if r["champ"] == "Formula X" else ic.FS_SCALES
        scale = ic.scale_for(r["season"], scales)
        pts = 0
        if r["status"] == "classified" and r["pos"] and r["pos"] <= len(scale):
            pts = scale[r["pos"] - 1]
        out[(r["champ"], r["season"])][r["driver"]] += pts
        out[(r["champ"], r["season"])].setdefault(r["driver"], 0)
    return out


def codex_team_results(lines):
    """{(season, team name): (wins, podiums)} from the Formula X team stats."""
    out = {}
    for f in ic.read_fx_team_seasons(lines):
        for season, d in f["seasons"].items():
            wins = codex.as_int(d.get("Wins scored"))
            pods = codex.as_int(d.get("Podiums scored"))
            if wins is None and pods is None:
                continue
            out[(season, codex.fold(d["Team name"]))] = (wins or 0, pods or 0)
    return out


def db_team_results(conn):
    rows = conn.execute("""
        SELECT s.season_number AS season, te.team_name AS team,
               SUM(CASE WHEN rr.status='classified' AND rr.finish_position=1
                        THEN 1 ELSE 0 END) AS wins,
               SUM(CASE WHEN rr.status='classified' AND rr.finish_position<=3
                        THEN 1 ELSE 0 END) AS podiums
        FROM team_entry te
        JOIN season s ON te.season_id = s.id
        JOIN era e ON s.era_id = e.id
        JOIN championship ch ON e.championship_id = ch.id
        LEFT JOIN race_result rr ON rr.team_entry_id = te.id
        WHERE ch.name = 'Formula X'
        GROUP BY te.id
    """).fetchall()
    return {(r["season"], codex.fold(r["team"])): (r["wins"] or 0,
                                                   r["podiums"] or 0)
            for r in rows}


def main(db_path):
    lines = codex.load_lines()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    want = codex_driver_totals(lines)
    got = db_driver_totals(conn)
    fl = fx_fastest_lap_points(lines)

    print("=== Driver season totals (recomputed vs codex) ===")
    bad_seasons = 0
    for key in sorted(want, key=lambda k: (k[0], k[1])):
        champ, season = key
        expected = {codex.fold(k): v for k, v in want[key].items()}
        actual = {codex.fold(k): v for k, v in got.get(key, {}).items()}
        bonus = fl.get(season, {}) if champ == "Formula X" else {}
        diffs = []
        for name, total in expected.items():
            have = actual.get(name)
            if have is None:
                if total:
                    diffs.append(f"{name}: missing")
                continue
            have += bonus.get(name) or 0
            if abs(have - total) > 0.01:
                diffs.append(f"{name}: {have:g} vs {total:g}")
        extra = [n for n in actual if n not in expected]
        flag = "OK " if not diffs and not extra else "!! "
        if diffs or extra:
            bad_seasons += 1
        print(f"{flag}{champ} S{season:<3} drivers={len(expected):<3} "
              f"{'; '.join(diffs[:4])}"
              f"{'  extra: ' + ', '.join(extra[:3]) if extra else ''}")

    print("\n=== Formula X team wins / podiums per season ===")
    tw, tg = codex_team_results(lines), db_team_results(conn)
    mismatch = 0
    for key in sorted(tw):
        if key not in tg:
            print(f"!! S{key[0]} {key[1]}: no team entry in db")
            mismatch += 1
            continue
        if tw[key] != tg[key]:
            print(f"!! S{key[0]} {key[1]}: db {tg[key]} vs codex {tw[key]}")
            mismatch += 1
    print(f"{len(tw) - mismatch}/{len(tw)} team-seasons match")

    print(f"\nSeasons with any driver difference: {bad_seasons}/{len(want)}")
    conn.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="ifma_import.db")
    args = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    main(os.path.join(here, args.db))
