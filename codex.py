"""
Reader for IFMA_Master_Data_Codex.md.

Parsing only: turns the codex markdown into plain Python structures.  Nothing
here touches the database - see import_codex.py for that.

The codex is a set of markdown tables grouped under headings.  Two shapes
recur:

  * "blocks"  - `**Block N - sheet rows a-b**` followed by one table
  * "sections"- `### <title>` followed by one table

Both are just a heading line and the next table, so one helper covers them.
"""

import os
import re
import unicodedata

# The codex lives with the project, in docs_data/source/, since 2026-11-15.
# Until then it was read from Downloads, where one tidy-up would have left
# nineteen seasons of results with nothing to be checked against. IFMA_CODEX
# still names another copy; Downloads is only the fallback for a checkout
# that has no source folder.
_HERE = os.path.dirname(os.path.abspath(__file__))
_IN_PROJECT = os.path.join(_HERE, "docs_data", "source", "IFMA_Master_Data_Codex.md")
_IN_DOWNLOADS = os.path.join(os.path.expanduser("~"), "Downloads",
                             "IFMA_Master_Data_Codex.md")
CODEX_PATH = os.environ.get(
    "IFMA_CODEX", _IN_PROJECT if os.path.exists(_IN_PROJECT) else _IN_DOWNLOADS)


# ---------------------------------------------------------------------------
# Table reading
# ---------------------------------------------------------------------------
def load_lines(path=None):
    with open(path or CODEX_PATH, encoding="utf-8") as fh:
        return fh.read().split("\n")


def split_row(line):
    """`| a | b |` -> ['a', 'b'].  Leading/trailing pipes dropped."""
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    return [c.strip() for c in body.split("|")]


def is_rule(cells):
    return bool(cells) and all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c != "")


def read_table(lines, start):
    """Read the first markdown table at or after `start`.

    Returns (rows, end_index).  The `---|---` rule row is dropped; every other
    row is kept, header rows included, because the codex puts real data in
    what looks like a header often enough that the caller must decide.
    """
    i = start
    while i < len(lines) and not lines[i].lstrip().startswith("|"):
        if lines[i].startswith("#") and i > start:
            return [], i          # ran into the next heading first
        i += 1
    rows = []
    while i < len(lines) and lines[i].lstrip().startswith("|"):
        cells = split_row(lines[i])
        if not is_rule(cells):
            rows.append(cells)
        i += 1
    return rows, i


def heading_index(lines):
    """Map every heading line to its line number, in order."""
    out = []
    for i, line in enumerate(lines):
        m = re.match(r"^(#{1,6})\s+(.*?)\s*$", line)
        if m:
            out.append((i, len(m.group(1)), m.group(2)))
    return out


def find_heading(lines, text, level=None, after=0):
    """Line number of the first heading whose text equals `text`."""
    for i, lvl, title in heading_index(lines):
        if i < after:
            continue
        if title == text and (level is None or lvl == level):
            return i
    raise KeyError(f"heading not found: {text!r}")


def section_table(lines, text, level=None, after=0):
    """The table that follows a `### <text>` heading."""
    i = find_heading(lines, text, level, after)
    rows, _ = read_table(lines, i + 1)
    return rows


def blocks_after(lines, heading_line, stop_line=None):
    """Every `**Block N ...**` table between a heading and the next section.

    Returns a list of (label, rows).
    """
    out = []
    i = heading_line
    limit = stop_line if stop_line is not None else len(lines)
    while i < limit:
        m = re.match(r"^\*\*Block (\d+)[^*]*\*\*\s*$", lines[i])
        if m:
            rows, i = read_table(lines, i + 1)
            out.append((int(m.group(1)), rows))
            continue
        if re.match(r"^#{1,3} ", lines[i]) and i > heading_line:
            break
        i += 1
    return out


def named_blocks(lines, heading_text, level=3):
    """`blocks_after` keyed by the heading text."""
    i = find_heading(lines, heading_text, level)
    # stop at the next heading of the same or higher level
    stop = len(lines)
    for j, lvl, _t in heading_index(lines):
        if j > i and lvl <= level:
            stop = j
            break
    return dict(blocks_after(lines, i, stop))


# ---------------------------------------------------------------------------
# Cell values
# ---------------------------------------------------------------------------
FLAG_RE = re.compile(r"[\U0001F1E6-\U0001F1FF]{2}")
TAG_RE = re.compile(r"`([A-Za-z]+)`")


def strip_tags(cell):
    """Remove the backtick status flags the codex uses (`DNF`, `MVD`, ...)."""
    return TAG_RE.sub("", cell).strip()


def tags(cell):
    return TAG_RE.findall(cell)


def flag_to_code(cell):
    """Regional-indicator flag emoji -> two-letter country code."""
    m = FLAG_RE.search(cell or "")
    if not m:
        return None
    return "".join(chr(ord(c) - 0x1F1E6 + ord("a")) for c in m.group(0))


def blank(cell):
    return cell.strip() in ("", "-", "/", "x", "X", "—", "–", "TBA", "TBD", "N/A", "#N/A")


def as_int(cell, default=None):
    if cell is None:
        return default
    txt = strip_tags(str(cell)).replace(",", "").replace(" ", "")
    m = re.fullmatch(r"[-+]?\d+", txt)
    return int(m.group(0)) if m else default


def as_float(cell, default=None):
    if cell is None:
        return default
    txt = strip_tags(str(cell)).replace(",", "").replace(" ", "")
    m = re.fullmatch(r"[-+]?\d*\.?\d+", txt)
    return float(m.group(0)) if m else default


def clean(cell):
    """Text with flags, backtick tags and non-breaking spaces removed."""
    txt = FLAG_RE.sub("", strip_tags(cell or ""))
    txt = txt.replace(" ", " ").replace("’", "'")
    return re.sub(r"\s+", " ", txt).strip()


def fold(name):
    """Loose key for matching names written slightly differently."""
    txt = unicodedata.normalize("NFKD", clean(name).lower())
    txt = "".join(c for c in txt if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "", txt)
