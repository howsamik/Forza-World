"""Showcar blueprints — the car a championship's regulations are built on.

Pure data plus one renderer. Every car is drawn to the same 260x100 canvas
with the ground at y=84 and facing left, so swapping one for another on a
card never shifts the layout.

Blueprint, not illustration: thin strokes, no fills, a dashed axle line.
That reads as a technical drawing at card size, where a shaded render would
just look muddy.
"""

GROUND_Y = 80

# key -> (label, body path, [(cx, cy, r, rim_r)], [detail paths])
SHOWCARS = {
    "f1": (
        "Formula 1",
        "M8 70 L34 68 L54 66 Q66 64 74 58 L88 52 L104 50 L118 49 "
        "L130 40 L150 38 L164 40 L166 50 L196 52 L214 54 L238 56 L246 62 L248 70 "
        "L214 72 L186 71 L120 71 L74 72 Z",
        [(58, 70, 18, 8), (206, 70, 18, 8)],
        ["M4 74 L44 74 M4 79 L44 79 M6 74 L6 79 M42 74 L42 79",      # front wing
         "M228 24 L256 24 M228 31 L256 31 M232 24 L232 56 M252 24 L252 31",  # rear wing
         "M118 49 Q142 26 168 40",                                    # halo
         "M150 38 L152 26 L164 28 L164 40"],                          # airbox
    ),
    "f2": (
        "Formula 2",
        "M10 70 L36 68 L58 66 Q70 64 78 59 L92 54 L108 52 L122 51 "
        "L134 43 L152 41 L166 43 L168 52 L198 54 L216 56 L238 58 L246 64 L248 71 "
        "L214 72 L186 71 L120 71 L76 72 Z",
        [(60, 70, 18, 8), (206, 70, 18, 8)],
        ["M6 75 L46 75 M6 80 L46 80 M8 75 L8 80 M44 75 L44 80",
         "M230 30 L256 30 M230 36 L256 36 M234 30 L234 58",
         "M122 51 Q144 32 168 43"],
    ),
    "blade": (
        "Bad to the Blade",
        "M6 72 L30 62 L74 52 L120 44 L170 40 L212 42 L244 50 L250 62 L250 74 "
        "L200 76 L120 76 L40 76 Z",
        [(66, 72, 15, 7), (208, 72, 17, 8)],
        ["M120 44 L150 30 L196 32 L212 42",     # blade canopy
         "M232 26 L256 26 M236 26 L236 44",     # rear blade
         "M6 72 L2 78 L28 78"],                 # splitter
    ),
    "mono": (
        "BAC Mono",
        "M10 70 L34 64 L62 58 L92 54 L114 52 L128 42 L150 40 L162 44 L166 54 "
        "L196 56 L222 58 L244 62 L248 70 L214 73 L120 73 L60 73 Z",
        [(58, 70, 16, 7), (206, 70, 16, 7)],
        ["M128 42 Q146 30 164 42",              # roll hoop
         "M4 74 L38 74 M4 78 L38 78",
         "M226 40 L252 40 M230 40 L230 58"],
    ),
    "rsr": (
        "Porsche 911 RSR",
        "M14 72 L26 58 L54 46 Q86 32 128 30 Q172 30 200 42 L228 52 L246 58 "
        "L250 68 L250 74 L200 76 L120 76 L46 76 Z",
        [(62, 72, 18, 9), (204, 72, 18, 9)],
        ["M54 46 Q92 38 132 38 Q166 38 190 48",   # glasshouse
         "M128 30 L128 38",                        # b-pillar
         "M224 34 L254 34 M228 34 L228 52",        # rear wing
         "M14 72 L8 78 L36 78"],
    ),
    "valkyrie": (
        "Valkyrie AMR Pro",
        "M6 74 L24 60 L56 48 L96 40 L134 36 L166 38 L196 44 L226 52 L248 60 "
        "L252 72 L252 78 L190 78 L110 78 L36 78 Z",
        [(60, 74, 16, 7), (208, 74, 17, 8)],
        ["M96 40 Q126 26 160 32 L166 38",          # canopy
         "M2 74 L2 80 L40 80",                     # splitter
         "M218 18 L256 18 M222 18 L222 52 M250 18 L250 24",  # high rear wing
         "M166 38 L196 30 L218 30"],               # engine cover fin
    ),
    "yaris": (
        "GR Yaris (rally)",
        # Short nose, near-vertical tailgate, roof carried flat to the back:
        # the profile that separates a hatch from every coupe on this list.
        "M12 66 L20 52 L44 40 L74 30 L120 27 L166 28 L196 33 L214 38 "
        "L222 30 L226 30 L228 62 L226 70 L190 71 L110 71 L40 71 Z",
        [(58, 70, 18, 8), (196, 70, 18, 8)],
        ["M50 40 L78 34 L120 32 L162 33 L190 38 L192 56 L52 56 Z",  # glasshouse
         "M104 32 L104 56",                                          # b-pillar
         "M12 66 L4 71 L30 71",                                      # splitter
         "M204 16 L246 16 M208 16 L208 32 M242 16 L242 22"],         # roof wing
    ),
    "trophy": (
        "Trophy truck",
        # Body sits high and stops short of the axles — the gap between arch
        # and tyre is the whole visual point of a desert truck.
        "M8 46 L18 32 L44 26 L92 24 L120 27 L128 40 L128 52 "
        "L214 52 L232 50 L242 44 L246 34 L250 40 L250 56 L236 60 "
        "L128 60 L120 60 L34 60 L14 58 Z",
        [(60, 64, 24, 10), (204, 64, 24, 10)],
        ["M44 26 L58 14 L104 14 L118 26 Z",              # cab
         "M128 40 L128 14 L214 14 L214 52",              # bed cage
         "M128 14 L214 14 M160 14 L160 52 M188 14 L188 52",
         "M30 60 L52 74 M90 60 L70 74",                  # front a-arms
         "M176 60 L196 74 M232 60 L214 74"],             # rear trailing arms
    ),
    "bike": (
        "Yamaha (moto)",
        # One continuous line nose-to-tail: fairing, tank, seat, tail unit.
        "M44 46 L58 30 L86 24 L116 26 L134 34 L156 32 L188 28 L214 26 "
        "L222 32 L200 38 L168 42 L140 44 L120 46 Z",
        [(56, 62, 26, 11), (200, 62, 26, 11)],
        ["M58 30 L44 46 L40 58",                    # screen down to fork top
         "M48 34 L58 62 M66 32 L74 62",             # fork legs
         "M120 46 L126 66 L166 68 L176 56 L156 48", # engine + swingarm pivot
         "M166 68 L200 62",                         # swingarm
         "M134 34 L138 44 M116 26 L120 46",         # tank seam
         "M188 28 L196 20 L220 22 L222 32"],        # tail unit
    ),
    "kart": (
        "Go-kart",
        "M28 74 L48 72 L96 70 L124 62 L152 60 L170 62 L172 70 L206 72 L228 74 "
        "L228 78 L40 78 Z",
        [(48, 74, 12, 5), (206, 74, 14, 6)],
        ["M124 62 Q142 50 166 58",                 # driver back
         "M96 70 L92 60 L108 58",                  # steering column
         "M172 62 L196 56 L206 60"],               # engine
    ),
    "499p": (
        "Ferrari 499P",
        "M6 72 L20 58 L52 46 L94 38 L138 34 L180 36 L212 44 L238 52 L250 60 "
        "L252 72 L252 78 L190 78 L110 78 L34 78 Z",
        [(60, 72, 17, 8), (208, 72, 18, 8)],
        ["M94 38 Q126 26 162 30 L180 36",          # cockpit bubble
         "M2 72 L2 79 L38 79",
         "M214 22 L256 22 M218 22 L218 44 M252 22 L252 30",
         "M180 36 L206 30 L226 32",
         "M52 46 L60 40"],                          # fender crease
    ),
}

# Presented in the order a picker should offer them: single-seaters, then
# closed cars, then the odd ones out.
SHOWCAR_ORDER = ["f1", "f2", "mono", "kart", "499p", "valkyrie", "rsr",
                 "yaris", "trophy", "blade", "bike"]


def showcar_choices():
    """[(key, label)] for a select box."""
    return [(k, SHOWCARS[k][0]) for k in SHOWCAR_ORDER if k in SHOWCARS]


def showcar_svg(key, color="#8b5cf6", width=260):
    """Blueprint of one showcar, as inline SVG markup."""
    from markupsafe import Markup, escape

    car = SHOWCARS.get(key or "")
    if car is None:
        return Markup("")
    label, body, wheels, details = car
    h = round(width * 100.0 / 260.0)

    parts = [
        '<svg class="showcar" style="width:%dpx;height:%dpx" viewBox="0 0 260 100" '
        'role="img" aria-label="%s blueprint" fill="none" stroke="%s" '
        'stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round">'
        % (width, h, escape(label), escape(color)),
        # ground line and axle centreline, the two marks that say "blueprint"
        '<path d="M0 %d L260 %d" stroke-opacity=".28" stroke-dasharray="1 5"/>'
        % (GROUND_Y + 8, GROUND_Y + 8),
        '<path d="M%s" stroke-opacity=".95"/>' % body.lstrip("M"),
    ]
    for cx, cy, r, rim in wheels:
        parts.append('<circle cx="%d" cy="%d" r="%d" stroke-opacity=".9"/>'
                     % (cx, cy, r))
        parts.append('<circle cx="%d" cy="%d" r="%d" stroke-opacity=".45"/>'
                     % (cx, cy, rim))
    for d in details:
        parts.append('<path d="%s" stroke-opacity=".7"/>' % d)
    parts.append("</svg>")
    return Markup("".join(parts))
