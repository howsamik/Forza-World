"""The token sheet: DESIGN.md's token block, drawn.

    python checks/design_sheet.py          writes docs/design-sheet.html

The sheet is made from the block in DESIGN.md every time, so it cannot show
a value the document does not hold. Open it in a browser: it shows the
colours, the inks on each surface, the four warm hues side by side, the
buttons, fields, chips and table rows in their states, a strip, and the
type scale. It does not show motion, and glass only over the band drawn
behind it.

`read_tokens()` is the one reader of the block; the check that the new
look's stylesheet uses no value outside it (plan 4C) reads it too.
"""
import html
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESIGN = os.path.join(HERE, "DESIGN.md")
OUT = os.path.join(HERE, "docs", "design-sheet.html")

# Team colours measured on 2026-11-16 as the ones that test the rules: the
# worst two fallback hues (Everest Motorsport's yellow-green behind text,
# Stellaris as a full fill) and the only two real liveries in the data.
SAMPLE_LIVERIES = [
    ("Everest Motorsport", "hsl(63, 58%, 56%)", "#3a3d16", "#e6ea9a"),
    ("Stellaris", "hsl(279, 58%, 56%)", "#3b1c4a", "#d6a6ee"),
    ("Aston Martin RedBull Racing", "#069d78", "#135d44", "#00ff1e"),
    ("Team Lotus", "#b6995b", "#3f3a3b", "#ccb27a"),
]


def read_tokens(path=DESIGN):
    """{group: {name: (value, comment)}} from the ```yaml block in DESIGN.md.

    A small reader on purpose: the block is two levels deep, every value is
    quoted, and the app does not need a YAML library for it."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    m = re.search(r"```yaml\n(.*?)\n```", text, re.S)
    if not m:
        raise ValueError("DESIGN.md has no ```yaml token block")
    groups, group = {}, None
    for n, line in enumerate(m.group(1).splitlines(), 1):
        if not line.strip():
            continue
        g = re.fullmatch(r"([a-z][a-z0-9-]*):\s*", line)
        if g:
            group = groups.setdefault(g.group(1), {})
            continue
        t = re.fullmatch(r'  ([a-z][a-z0-9-]*):\s*"([^"]*)"\s*(?:#\s*(.*))?', line)
        if not t or group is None:
            raise ValueError("token block, line %d not understood: %r" % (n, line))
        if t.group(1) in group:
            raise ValueError("token %r twice" % t.group(1))
        group[t.group(1)] = (t.group(2), (t.group(3) or "").strip())
    names = [k for g in groups.values() for k in g]
    dupes = {k for k in names if names.count(k) > 1}
    if dupes:
        raise ValueError("token names used in two groups: %s" % ", ".join(sorted(dupes)))
    return groups


def css_variables(groups):
    """The tokens that are plain CSS values, as custom properties."""
    out = []
    for gname in ("color", "ink", "control", "result", "signal", "space", "radius", "motion", "layout"):
        for k, (v, _c) in groups.get(gname, {}).items():
            if re.fullmatch(r"[#a-z0-9(),.%\s-]+", v) and " to " not in v:
                out.append("  --%s: %s;" % (k, v))
    for k, (v, _c) in groups.get("type", {}).items():
        m = re.fullmatch(r"(\d+px)/(\d+px) (\d00)", v)
        if m:
            out.append("  --%s: %s %s/%s var(--family);" % (k, m.group(3), m.group(1), m.group(2)))
    out.append('  --family: "%s", "Segoe UI", system-ui, sans-serif;' % groups["type"]["family"][0])
    e = groups["elevation"]
    out.append("  --shadow-float: %s;" % e["shadow-float"][0])
    out.append("  --glow-hover: %s;" % e["glow-hover"][0])
    out.append("  --focus-ring: 0 0 0 2px var(--ground), 0 0 0 4px var(--sand);")
    gl = groups["glass"]
    out.append("  --glass-filter: blur(%s) saturate(%s);" % (gl["blur"][0], gl["saturate"][0]))
    return "\n".join(out)


def swatch(name, value, role, ink="var(--ink-1)"):
    return ('<div class="sw"><div class="chip-c" style="background:%s"></div>'
            '<div><b>%s</b><code>%s</code><span>%s</span></div></div>'
            % (value, html.escape(name), html.escape(value), html.escape(role)))


def build():
    g = read_tokens()
    parts = []
    add = parts.append

    add('<section><h2>Colour</h2><div class="grid">')
    for gname in ("color", "ink", "control", "result", "signal"):
        for k, (v, c) in g[gname].items():
            add(swatch(k, v, c))
    add("</div></section>")

    add('<section><h2>Ink on every surface</h2><div class="surfaces">')
    for s in ("ground", "surface-1", "surface-2", "surface-3"):
        add('<div class="surf" style="background:var(--%s)"><h3>%s</h3>' % (s, s))
        for ink in ("ink-1", "ink-2", "ink-3", "sand-ink", "warn", "error"):
            add('<p style="color:var(--%s)">%s · 15 px · Formula X season 6</p>' % (ink, ink))
        add('<p class="small" style="color:var(--ink-3)">ink-3 at 12 px, the floor</p></div>')
    add('<div class="surf glassy"><div class="band"></div><div class="glass"><h3>glass</h3>')
    for ink in ("ink-1", "ink-2", "sand-ink", "warn"):
        add('<p style="color:var(--%s)">%s on glass</p>' % (ink, ink))
    add('<p class="small" style="color:var(--ink-2)">over a picture, ink-3 and error are not used</p></div></div>')
    add("</div></section>")

    add('<section><h2>The four warm hues, side by side</h2><div class="row">'
        '<button class="btn primary">Enter results</button>'
        '<span class="pos p1">1</span><span class="pos p2">2</span><span class="pos p3">3</span>'
        '<span class="fig">412 <span class="mark warn-mark" title="disputed">!</span></span>'
        '<span class="chipx sel">Formula X</span>'
        '<span style="color:var(--warn)">Warning: two records disagree</span>'
        '<span class="crown">👑 Crown Championship</span>'
        "</div></section>")

    add('<section><h2>Buttons</h2><table class="states"><tr><th></th>'
        '<th>rest</th><th>hover</th><th>pressed</th><th>focus</th><th>disabled</th></tr>')
    for kind, label in (("primary", "Save round"), ("secondary", "Manage season"),
                        ("quiet", "Discard"), ("danger", "Delete")):
        add("<tr><th>%s</th>" % kind)
        for st in ("", "hover", "pressed", "focus", "disabled"):
            add('<td><button class="btn %s %s">%s</button></td>' % (kind, st, label))
        add("</tr>")
    add("</table></section>")

    add('<section><h2>Fields, chips, tabs</h2><div class="row">'
        '<label class="fld"><span>Driver</span><input value="Samuel Dan"></label>'
        '<label class="fld"><span>Focused</span><input class="focus" value="Round 7"></label>'
        '<label class="fld"><span>Invalid</span><input class="bad" value="31 Feb"><em>Not a date</em></label>'
        '<label class="fld"><span>Disabled</span><input disabled value="Locked"></label>'
        '</div><div class="row">'
        '<span class="chipx">All seasons</span><span class="chipx sel">Formula X</span>'
        '<span class="chipx">Formula S</span>'
        '<span class="tabs"><span class="tab sel">Drivers</span><span class="tab">Constructors</span>'
        '<span class="tab">Rounds</span></span>'
        "</div></section>")

    add('<section><h2>A results table (the gallery, 40 px rows)</h2>'
        '<div class="card glass-card"><table class="tbl"><thead><tr><th>Pos</th><th>Driver</th>'
        '<th>Constructor</th><th class="n">Wins</th><th class="n">Points</th></tr></thead><tbody>')
    rows = [(1, "Jodie Higgins", 0, 9, "412"), (2, "Mateo Riccu", 1, 4, "267"),
            (3, "Darius Kucej", 2, 3, "251"), (4, "Natalie Cruz", 3, 1, "198")]
    for pos, who, li, wins, pts in rows:
        name, cp, _cs, _ca = SAMPLE_LIVERIES[li]
        cls = "pos p%d" % pos if pos <= 3 else "pos"
        mark = ' <span class="mark warn-mark">!</span>' if pos == 2 else ""
        add('<tr class="livery" style="--cp:%s"><td><span class="%s">%d</span></td><td>%s</td>'
            '<td class="tint">%s</td><td class="n">%d</td><td class="n">%s%s</td></tr>'
            % (cp, cls, pos, who, html.escape(name), wins, pts, mark))
    add('<tr class="dim"><td><span class="pos">—</span></td><td>Logan Sargeant</td><td>benched</td>'
        '<td class="n">—</td><td class="n">—</td></tr>')
    add("</tbody></table></div></section>")

    add('<section><h2>A strip (seasons across, in livery)</h2><div class="strip">')
    for i, (name, cp, cs, ca) in enumerate(SAMPLE_LIVERIES):
        crown = i == 0
        add('<div class="col%s"><div class="lband" style="background:linear-gradient(90deg,%s 0 60%%,%s 60%% 85%%,%s 85%%)"></div>'
            '<div class="plate" style="--cp:%s"><b>Season %d</b><span>%s</span></div>'
            '<p>Wins <b>%d</b></p><p>Points <b>%d</b></p><p>Finish <span class="%s">%s</span></p></div>'
            % (" crown-col" if crown else "", cp, cs, ca, cp, 6 + i, html.escape(name),
               9 - 2 * i, 412 - 60 * i, "pos p1" if crown else ("pos p3" if i == 2 else "pos"),
               "1" if crown else ("3" if i == 2 else str(4 + i))))
    add("</div><p class=\"note\">The first column is a Crown Championship season: nameplate, frame and finish "
        "in gold. A full livery fill carries no small text.</p></section>")

    add('<section><h2>Type</h2>')
    for k, (v, c) in g["type"].items():
        if re.fullmatch(r"\d+px/\d+px \d00", v):
            add('<p style="font:var(--%s);color:var(--ink-1)">%s · %s <span class="dim2">%s</span></p>'
                % (k, k, v, html.escape(c)))
    add("</section>")

    add('<section><h2>Space and corners</h2><div class="row">')
    for k, (v, _c) in g["space"].items():
        add('<span class="sp" style="width:%s"></span><code>%s</code>' % (v, k))
    add('</div><div class="row">')
    for k, (v, c) in g["radius"].items():
        if v.endswith("px"):
            pill = " round" if k == "radius-pill" else ""
            add('<span class="rad%s" style="border-radius:%s"><code>%s</code></span>' % (pill, v, k))
    add("</div></section>")

    return g, "\n".join(parts)


CSS = """
:root {
%(vars)s
}
@font-face { font-family: "Inter"; src: url("../fonts/Inter.ttf"); font-weight: 100 900; }
* { box-sizing: border-box; margin: 0; corner-shape: squircle; }
.pos, .mark, .rad.round { corner-shape: round; }
body { background: var(--ground); color: var(--ink-1); font: var(--body); padding: var(--space-8);
       font-variant-numeric: tabular-nums; }
h1 { font: var(--title); margin-bottom: var(--space-2); }
.lede { color: var(--ink-2); max-width: 760px; margin-bottom: var(--space-8); }
h2 { font: var(--heading); margin: 0 0 var(--space-4); }
h3 { font: var(--caption); color: var(--ink-3); margin-bottom: var(--space-2); }
section { background: var(--surface-1); border-radius: var(--radius-lg); padding: var(--space-6);
          margin-bottom: var(--space-6); max-width: var(--content-max); }
code { font-size: 12px; color: var(--ink-3); }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: var(--space-3); }
.sw { display: flex; gap: var(--space-3); align-items: center; }
.sw .chip-c { width: 44px; height: 44px; border-radius: var(--radius-sm); flex: none;
              box-shadow: inset 0 0 0 1px var(--line); }
.sw div:last-child { display: flex; flex-direction: column; font: var(--small); }
.sw span { color: var(--ink-3); font-size: 12px; }
.surfaces { display: grid; grid-template-columns: repeat(5, 1fr); gap: var(--space-3); }
.surf { border-radius: var(--radius-md); padding: var(--space-4); position: relative; overflow: hidden;
        box-shadow: inset 0 0 0 1px var(--line); }
.surf p { font: var(--body-dense); margin: 2px 0; } .small { font: var(--caption) !important; }
.glassy { padding: 0; background: var(--ground); }
.band { position: absolute; inset: 0; background: linear-gradient(135deg, #069d78, #5a5a5e 40%%, #b6995b 70%%, #8a3fb0); }
.glass { position: relative; margin: var(--space-4); padding: var(--space-4); border-radius: var(--radius-md);
         background: var(--glass-fill); backdrop-filter: var(--glass-filter);
         box-shadow: inset 0 1px 0 var(--glass-edge), var(--shadow-float); }
.row { display: flex; gap: var(--space-4); align-items: center; flex-wrap: wrap; margin-bottom: var(--space-4); }
.btn { font: 500 14px/20px var(--family); height: 36px; padding: 0 var(--space-4); border: 0;
       border-radius: var(--radius-pill); cursor: pointer; }
.btn.primary { background: var(--sand); color: var(--ink-dark); }
.btn.primary.hover { background: color-mix(in srgb, var(--sand) 92%%, white); box-shadow: var(--glow-hover); }
.btn.primary.pressed { background: color-mix(in srgb, var(--sand) 92%%, black); transform: scale(.97); }
.btn.secondary, .btn.danger { background: var(--surface-3); color: var(--ink-1); }
.btn.danger { color: var(--error); }
.btn.secondary.hover, .btn.danger.hover { background: color-mix(in srgb, var(--surface-3) 85%%, white); }
.btn.danger.hover { background: color-mix(in srgb, var(--error) 18%%, var(--surface-3)); color: var(--ink-1); }
.btn.quiet { background: none; color: var(--ink-2); }
.btn.quiet.hover { background: var(--surface-2); color: var(--ink-1); }
.btn.pressed { transform: scale(.97); }
.btn.focus { box-shadow: var(--focus-ring); }
.btn.disabled { background: var(--surface-3); color: var(--ink-disabled); box-shadow: none; }
.btn.quiet.disabled { background: none; }
.states th { font: var(--caption); color: var(--ink-3); text-align: left; padding: var(--space-2); }
.states td { padding: var(--space-2); }
.pos { display: inline-grid; place-items: center; width: 26px; height: 26px; border-radius: 50%%;
       font: 600 13px/1 var(--family); color: var(--ink-2); }
.pos.p1 { background: var(--gold); color: var(--ink-dark); }
.pos.p2 { background: var(--silver); color: var(--ink-dark); }
.pos.p3 { background: var(--bronze); color: var(--ink-dark); }
.mark { display: inline-grid; place-items: center; width: 16px; height: 16px; border-radius: 50%%;
        font: 700 11px/1 var(--family); vertical-align: 2px; }
.warn-mark { background: var(--warn); color: var(--ink-dark); }
.fig { font: 700 20px/1 var(--family); }
.crown { color: var(--gold); font: var(--subheading); }
.chipx { font: var(--caption); height: 28px; display: inline-flex; align-items: center; padding: 0 var(--space-3);
         border-radius: var(--radius-pill); background: var(--surface-2); color: var(--ink-2); }
.chipx.sel { background: var(--sand-soft); color: var(--sand-ink); }
.tabs { display: inline-flex; gap: 2px; padding: 3px; background: var(--surface-3); border-radius: var(--radius-sm); }
.tab { font: var(--caption); padding: 6px var(--space-3); border-radius: 9px; color: var(--ink-2); }
.tab.sel { background: var(--surface-1); color: var(--ink-1); }
.fld { display: flex; flex-direction: column; gap: 4px; font: var(--caption); color: var(--ink-2); }
.fld input { font: var(--body-dense); height: 36px; padding: 0 var(--space-3); border: 0; color: var(--ink-1);
             background: var(--surface-3); border-radius: var(--radius-sm); width: 200px; }
.fld input.focus { box-shadow: var(--focus-ring); outline: none; }
.fld input.bad { box-shadow: inset 0 -2px 0 var(--error); }
.fld input:disabled { background: none; color: var(--ink-disabled); }
.fld em { font-style: normal; color: var(--error); }
.card.glass-card { position: relative; border-radius: var(--radius-xl); padding: var(--space-4);
       background: var(--glass-fill); backdrop-filter: var(--glass-filter);
       box-shadow: inset 0 1px 0 var(--glass-edge), var(--shadow-float),
                   0 0 48px -20px color-mix(in srgb, hsl(102, 58%%, 56%%) 40%%, transparent); }
.tbl { width: 100%%; border-collapse: collapse; font: var(--body-dense); }
.tbl th { font: var(--caption); color: var(--ink-3); text-align: left; background: var(--surface-2);
          padding: var(--space-2) var(--space-3); }
.tbl td { height: var(--row-gallery); padding: 0 var(--space-3); }
.tbl .n { text-align: right; }
.tbl tr.livery td.tint { background: linear-gradient(90deg,
          color-mix(in srgb, var(--cp) %(tint)s, var(--surface-1)), transparent); }
.tbl tr.dim td { color: var(--ink-3); }
.strip { display: grid; grid-template-columns: repeat(4, 180px); gap: var(--space-3); }
.strip .col { background: var(--surface-2); border-radius: var(--radius-md); overflow: hidden; padding-bottom: var(--space-3); }
.strip .crown-col { box-shadow: inset 0 0 0 2px var(--gold); }
.lband { height: 6px; }
.plate { padding: var(--space-3); background: color-mix(in srgb, var(--cp) %(tintmax)s, var(--surface-2)); }
.plate b { display: block; font: var(--subheading); } .plate span { font: var(--caption); color: var(--ink-2); }
.crown-col .plate b { color: var(--gold); }
.strip p { display: flex; justify-content: space-between; padding: 6px var(--space-3); font: var(--body-dense); color: var(--ink-2); }
.strip p b { color: var(--ink-1); font-weight: 600; }
.note, .dim2 { color: var(--ink-3); font: var(--caption); margin-top: var(--space-3); }
.sp { display: inline-block; height: 16px; background: var(--sand); border-radius: 2px; }
.rad { display: inline-grid; place-items: center; width: 132px; height: 88px; padding: 6px;
       background: var(--surface-3); }
"""


def main():
    groups, body = build()
    css = CSS % {"vars": css_variables(groups),
                 "tint": groups["livery"]["tint-row"][0],
                 "tintmax": groups["livery"]["tint-max"][0]}
    page = ("<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<title>IFMA · token sheet</title><style>%s</style></head><body>"
            "<h1>IFMA · the new look, token sheet</h1>"
            "<p class=\"lede\">Drawn from the token block in DESIGN.md by checks/design_sheet.py; "
            "nothing here is typed by hand. It shows colour, contrast, states and type. It does not "
            "show motion, and glass only over the band behind it. The team colours are the four that "
            "test the rules hardest.</p>%s</body></html>") % (css, body)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    print("wrote %s (%d tokens)" % (os.path.relpath(OUT, HERE),
                                     sum(len(v) for v in groups.values())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
