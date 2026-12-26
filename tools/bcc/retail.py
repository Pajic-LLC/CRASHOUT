"""Directory order transcribed from Simon floor maps. Frontage breaks in local metres
are estimates, not survey control. See shops.py for entrance geometry and circulation.
"""

from kit import *
import boutiques, shops
from merchandise import Display
import json, random
from pathlib import Path

# Line identifiers correspond to the public side of each run, ordered by
# increasing world coordinate (independent of facade normal).
LINES = {
    "West N": (49.02, 0, -2.2),
    "West S": (27.72, pi, -2.2),
    "Saks": (-3.21, pi / 2, 28),
    "East S": (27.75, pi, 88.63),
    "East NW": (49.01, 0, 88.63),
    "Garden anchor": (177.96, -pi / 2, 31.5),
    "Garden cafe": (173.51, -pi / 2, 35.65),
    "East NE": (49.03, 0, 123.7),
    "East W": (108.86, pi / 2, 49.46),
    "East E": (122.94, -pi / 2, 49.46),
    "Henry turn": (122.94, -pi / 2, 29.02),
    "North W": (108.32, pi / 2, 101),
    "North E": (133.64, -pi / 2, 101),
    "North cap": (171.74, 0, 109.7),
    "Miami W": (62.666, pi / 2, -1.28),
    "Miami NW": (62.64, pi / 2, 49.63),
    "Miami E": (89.805, -pi / 2, -0.659),
    "Miami NE": (89.842, -pi / 2, 49.63),
    "Miami bridge": (33.48, 0, 67.32),
    "Seventh bridge": (115.84, -pi / 2, 82.3),
}
# right boundary, lettering, interior program, surround material
ROWS = {
    "West N": [
        [
            (12, "JOHN VARVATOS", 12, "iron"),
            (22, "ZADIG & VOLTAIRE", 12, "carbon"),
            (36, "MARC JACOBS", 13, "vein"),
            (45, "TUMI", 13, "carbon"),
            (63.94, "BOSS", 12, "iron"),
        ],
        [
            (25, "alo", 12, "stone"),
            (38, "maje", 12, "vein"),
            (51, "COLE HAAN", 15, "walnut"),
            (64, "REISS", 12, "chalk"),
        ],
        [
            (18, "SOLEA", 14, "vein"),
            (36, "ADDICT", 15, "iron"),
            (49, "REBAG", 13, "chalk"),
            (64, "drybar", 14, "stone"),
        ],
        [(46, "CMX CINEMAS", 18, "carbon"), (64, "MOTEK", 16, "walnut")],
    ],
    "West S": [
        [
            (13, "NIKE", 15, "carbon"),
            (26, "LEVI’S", 12, "denim"),
            (40, "KITON", 12, "walnut"),
            (50, "120% LINO", 12, "chalk"),
            (64, "lululemon", 12, "iron"),
        ],
        [
            (13, "ALLSAINTS", 12, "iron"),
            (26, "7 For All Mankind", 12, "carbon"),
            (64, "Apple", 19, "silver"),
        ],
        [
            (19, "KIRK JEWELERS", 17, "stone"),
            (43, "Abercrombie", 12, "denim"),
            (64, "INDOCHINO", 12, "carbon"),
        ],
        [
            (23, "Pubbelly Sushi", 16, "iron"),
            (43, "MARABÚ", 16, "walnut"),
            (64, "TACOLOGY", 16, "basalt"),
        ],
    ],
    "Saks": [
        [
            (35.7, "Casa Tua Cucina", 16, "walnut"),
            (48.7, "Saks Fifth Avenue", 12, "vein"),
        ],
        [(48.7, "Saks Fifth Avenue", 12, "vein")],
        [(48.7, "Saks Fifth Avenue", 13, "iron")],
        [(48.7, "CMX STONE", 16, "carbon")],
    ],
    "East NW": [
        [(108.05, "Vuori", 12, "walnut")],
        [(108.05, "SANDRO", 12, "chalk")],
        [(108.05, "HARMONT & BLAINE", 12, "denim")],
    ],
    "East S": [
        [
            (107, "THE HENRY", 16, "denim"),
            (115, "BLUE NILE", 17, "vein"),
            (122.2, "JO MALONE", 14, "iron"),
        ],
        [
            (108, "SEPHORA", 14, "iron"),
            (116, "diptyque", 14, "stone"),
            (126, "PSYCHO BUNNY", 12, "denim"),
            (134, "MEJURI", 17, "vein"),
            (145, "PORSCHE DESIGN", 18, "iron"),
            (156, "VILEBREQUIN", 12, "marine"),
            (170, "Bath & Body Works", 14, "chalk"),
            (176.95, "ZARA", 12, "iron"),
        ],
        [
            (115, "VICTORIA’S SECRET", 12, "blush"),
            (127, "CALZEDONIA", 12, "iron"),
            (151, "Sur La Table", 18, "walnut"),
            (160, "JOE & THE JUICE", 16, "blush"),
            (171, "STARBUCKS", 16, "carbon"),
            (190, "ZARA", 12, "iron"),
        ],
    ],
    "Garden anchor": [[], [(45.04, "ZARA", 12, "pearl")]],
    "Garden cafe": [[], [], [(40.91, "PASIÓN DEL CIELO", 16, "carbon")]],
    "East NE": [
        [],
        [
            (136, "DIOR", 14, "vein"),
            (145, "SWAROVSKI", 17, "blush"),
            (156, "intimissimi", 12, "iron"),
            (176.95, "ZARA", 12, "vein"),
        ],
        [
            (133, "SUNDEK", 12, "chalk"),
            (141, "PANDORA", 17, "vein"),
            (148, "OAKBERRY", 16, "denim"),
            (157, "sunglass hut", 17, "iron"),
            (164, "LUKE’S LOBSTER", 16, "walnut"),
            (171, "Häagen-Dazs", 16, "burgundy"),
            (190, "ZARA", 12, "chalk"),
        ],
    ],
    "Henry turn": [
        [
            (34.5, "gorjana", 17, "vein"),
            (43, "ACQUA DI PARMA", 14, "saffron"),
            (49.46, "Agent Provocateur", 12, "iron"),
        ]
    ],
    "East W": [
        [
            (64, "Vuori", 12, "walnut"),
            (71, "LUCA FALONI", 12, "stone"),
            (78.75, "NESPRESSO", 18, "iron"),
        ],
        [
            (59, "SANDRO", 12, "chalk"),
            (70, "BOGGI MILANO", 12, "denim"),
            (78.75, "WARBY PARKER", 17, "marine"),
        ],
        [(78.75, "HARMONT & BLAINE", 12, "denim")],
    ],
    "East E": [
        [
            (60, "ORLEBAR BROWN", 12, "chalk"),
            (69, "melin", 12, "carbon"),
            (78.75, "R H O N E", 12, "iron"),
        ],
        [
            (62, "DIOR", 14, "vein"),
            (70, "APM Monaco", 17, "carbon"),
            (78.75, "rag & bone", 12, "walnut"),
        ],
        [(78.75, "CAFE AMERICANO", 16, "marine")],
    ],
    "North W": [
        [
            (137, "SUITSUPPLY", 12, "denim"),
            (150, "RICHARD MILLE", 17, "iron"),
            (160, "WESTIME", 17, "basalt"),
        ],
        [(133, "MANGO", 12, "vein"), (170.34, "ANTHROPOLOGIE", 18, "walnut")],
        [
            (113, "RODILLA", 16, "stone"),
            (130, "SISU CLINIC", 14, "chalk"),
            (170.34, "THE ESCAPE GAME", 18, "carbon"),
        ],
        [(170.34, "PUTTSHACK", 18, "iron")],
    ],
    "North E": [
        [
            (118, "COACH", 13, "walnut"),
            (137, "LACOSTE", 12, "chalk"),
            (155, "EXPRESS", 12, "iron"),
        ],
        [
            (110, "DESIGNER EYES", 17, "iron"),
            (121, "BRITTO", 18, "saffron"),
            (138, "TOMMY BAHAMA", 12, "marine"),
            (151, "FP Movement", 12, "blush"),
            (162, "JASON HYDE", 17, "stone"),
        ],
        [(124, "NINI & LOLI", 18, "blush")],
    ],
    "North cap": [
        [(132.3, "Aritzia", 12, "stone")],
        [(132.3, "H&M", 12, "vein")],
        [(132.3, "H&M", 12, "vein")],
    ],
    "Miami W": [
        [(12.98, "lululemon", 12, "iron"), (26.9, "lululemon", 12, "iron")],
        [(26.9, "Apple", 19, "silver")],
    ],
    "Miami NW": [[(66, "BOSS", 12, "iron")]],
    "Miami E": [
        [(11, "VALENTINO", 13, "stone"), (26.9, "THE HENRY", 16, "denim")],
        [(11, "EAST", 16, "carbon")],
    ],
    "Miami NE": [[(64, "Vuori", 12, "walnut")]],
    "Miami bridge": [[], [(85.41, "CHANEL", 14, "iron")]],
    "Seventh bridge": [[], [(97.29, "M·A·C", 14, "iron")]],
}


def construct(label, dest):
    material("vitrine", (0.883, 0.937, 0.974), 0.06, 0, 0, 0.973)
    for k, rgb in dict(
        denim=(0.017, 0.028, 0.058),
        marine=(0.035, 0.158, 0.214),
        blush=(0.779, 0.493, 0.435),
        burgundy=(0.244, 0.025, 0.038),
        saffron=(0.923, 0.471, 0.027),
        cotton=(0.837, 0.799, 0.711),
        camel=(0.399, 0.186, 0.073),
        oyster=(0.627, 0.617, 0.536),
        lacquer=(0.65, 0.007, 0.016),
    ).items():
        material(k, rgb, 0.52)
    material("oak", (0.72, 0.46, 0.241), 0.56)
    # Keep coat yarn, velour and canvas off the painted wall material.
    from kit import palette

    for shade in (
        "denim",
        "iron",
        "carbon",
        "camel",
        "blush",
        "marine",
        "mocha",
        "oyster",
        "chalk",
        "olive",
        "saffron",
        "cotton",
        "oxblood",
        "lacquer",
        "burgundy",
        "celadon",
    ):
        material("cloth_" + shade, tuple(palette[shade].diffuse_color[:3]), 0.85)
        material("hide_" + shade, tuple(palette[shade].diffuse_color[:3]), 0.49)
    material("porcelain", (0.742, 0.71, 0.665), 0.403)
    material("polarlens", (0.027, 0.034, 0.048), 0.159, 0.26)
    material("indigoTile", (0.018, 0.024, 0.052), 0.201, 0.18)
    fontdir = Path("/System/Library/Fonts/Supplemental")
    fonts = {}

    def sign(text, pt, size, ang, mat, font="Arial", spacing=1.12):
        obj = label(text, pt, size, ang, mat)
        if (fontdir / (font + ".ttf")).is_file():
            if font not in fonts:
                fonts[font] = bpy.data.fonts.load(str(fontdir / (font + ".ttf")))
            obj.data.font = fonts[font]
        obj.data.space_character = spacing
        obj.data.resolution_u = 6
        signage.append(obj)

    signage = []
    a = Batch(
        "Concourse | limestone, slot drains, expansion channels and crossing soffits"
    )
    import concourse

    for x0, x1, y0, y1 in concourse.SLABS:
        a.box(
            "gallery",
            ((x0 + x1) / 2, (y0 + y1) / 2, concourse.CENTRE),
            (x1 - x0, y1 - y0, concourse.THICKNESS),
        )
        for t in (3.67, -3.67):
            across = y1 - y0 < 25
            for r, k, w in [
                (0, "nickel", 0.113),
                (-0.019, "iron", 0.017),
                (0.019, "iron", 0.017),
            ]:
                d = (y0 if t > 0 else y1) if across else (x0 if t > 0 else x1)
                xy = (
                    ((x0 + x1) / 2, d + t + r) if across else (d + t + r, (y0 + y1) / 2)
                )
                a.box(
                    k,
                    (*xy, 0.01 + (0.004 if r else 0)),
                    (x1 - x0 if across else w, w if across else y1 - y0, 0.006),
                )
    for x, y, w, d in [(76.365, 38.51, 18.1, 12.94), (120.94, 89.78, 13.01, 15.76)]:
        a.box("silver", (x, y, 4.94), (w, d, 0.96))
        # Preserve the far bridge envelope behind each shop.
        if x < 100:
            a.box("carbon", (x, 41.6, 7.69), (w, 5.0, 4.54))
        else:
            a.box("carbon", (124.49, y, 7.69), (6.04, d - 2.9, 4.54))
        a.box("gallery", (x, y, 10.37), (w, d, 0.68))
        for j in range(1, round(w / 1.48)):
            xx = x - w / 2 + j * w / round(w / 1.48)
            a.box("iron", (xx, y, 4.453), (0.015, d, 0.015))
            for dy in [-0.32, 0, 0.32]:
                a.box("iron", (xx + 0.58, y + dy * d, 4.444), (0.195, 0.195, 0.04))
                a.box("LED", (xx + 0.58, y + dy * d, 4.42), (0.127, 0.127, 0.011))

    a.box("cement", (58.27, 40.13, 2.26), (0.85, 1.57, 4.54))
    for j in range(4):
        a.box("silver", (61.36, 38.32, 4.569 - j * 0.246), (0.115, 14.16, 0.229))
    for y in (33.04, 36.55, 40.08, 43.61):
        a.box("iron", (61.425, y, 4.2), (0.011, 0.019, 0.963))
    a.box("gallery", (59.88, 38.32, 5.061), (3.01, 14.12, 0.718))
    for x in (58.65, 59.82, 61.02):
        for j in range(8):
            a.box("silver", (x, 32.21 + j * 1.744, 4.691), (1.166, 1.719, 0.062))
            if x == 59.82:
                a.box("LED", (x, 32.21 + j * 1.744, 4.648), (0.111, 0.111, 0.028))
    sign("West", (58.75, 40.13, 3.02), 0.68, pi / 2, "iron", "Georgia", 1.01)
    for j in range(6):
        a.box("nickel", (58.71, 40.13, 1.1 + j * 0.136), (0.05, 1.45, 0.028))
    a.finish()
    ledger = []

    def unit(line, level, left, right, name, program, surround):
        if line == "East S" and level == 1 and name == "SEPHORA":
            left = 91.14
        edge, ang, _ = LINES[line]
        center = (left + right) / 2
        x, y = (center, edge) if abs(sin(ang)) < 0.5 else (edge, center)
        z = (0, 5.42, 10.71, 15.97)[level]
        width = right - left - 0.026
        rng = random.Random(f"{line}@{name}:{level}")
        a = Batch(f"Retail | {line} L{level+1} | {name or 'unconfirmed'}")

        def p(u, d, h):
            return (
                x + cos(ang) * u + sin(ang) * d,
                y + sin(ang) * u - cos(ang) * d,
                z + h,
            )

        def b(k, u, d, h, w, l, t, r=0):
            a.box(k, p(u, d, h), (w, l, t), ang + r)

        def tube(k, s, e, r, rr=None, n=9):
            a.tube(k, p(*s), p(*e), r, n, rr)

        def pane(k, s, e, d, z0, z1):
            a.quad(k, p(s, d, z0), p(e, d, z0), p(e, d, z1), p(s, d, z1))

        ledger.append(
            dict(
                run=line,
                level=level + 1,
                name=name,
                start=p(-width / 2, 1.05, 0),
                end=p(width / 2, 1.05, 0),
                interior=program,
            )
        )
        ledger[-1]["segment"] = len(ledger)
        if not name:
            b(surround, 0, 0.54, 2.28, width, 1.02, 4.56)
            for j in range(9):
                b("nickel", (j - 4) * 1.07, 1.06, 2.28, 0.023, 0.034, 4.56)
            a.finish()
            return
        extra = shops.crossing(line, name)
        deep = shops.available(line, level, name)
        if deep:
            ledger[-1]["modeled_depth_m"] = 6.65
            surround = {
                "LUKE’S LOBSTER": "chalk",
                "Häagen-Dazs": "iron",
                "PANDORA": "chalk",
                "sunglass hut": "marine",
            }.get(name, surround)
        if name == "COLE HAAN":
            surround = "indigoTile"
        if name == "REISS":
            surround = "iron"
        light = surround in (
            "stone",
            "chalk",
            "vein",
            "pearl",
            "silver",
            "blush",
            "saffron",
        )
        ink = "iron" if light else "LED"
        trim = "bronze" if program in (13, 14, 16, 17) else "nickel"
        if name in ("CHANEL", "lululemon", "NIKE", "BOSS", "ZARA"):
            trim = "iron"
        side = (
            rng.choice([-0.21, 0, 0.21])
            if width > 12 and name not in ("BOSS", "CHANEL", "Apple", "ZARA")
            else 0
        )
        gate = width * side
        radius = min(1.78, width * 0.119 + 0.26)
        if deep:
            left_cut, right_cut = shops.returns(line, level, name)
            if name == "lululemon" and line == "Miami W" and left < 0:
                left_cut = right_cut = 0.0
            gate = (left_cut - right_cut) * 0.5
            radius = min(1.68, (width - left_cut - right_cut) * 0.24)
            if extra:
                ledger[-1]["returns_m"] = [left_cut, right_cut]
                ledger[-1]["detail"] = "crossings"
            if name == "Aritzia":
                surround, trim, ink = "stone", "walnut", "bronze"
            ledger[-1].update(entry=[gate, radius], fixtures=[])
            if level == 1 and line in ("Miami W", "Miami E"):
                # A secondary frontage is a window onto the street. Enter from
                # the perpendicular interior passage, never through the air.
                xlink, ylink = (59.57, 21.927) if name == "Apple" else (89.955, 10.987)
                ledger[-1].update(
                    portal=[xlink, ylink, z],
                    approach=[0, -1],
                    entry=[0, 1.03],
                    access="internal",
                )
        if name == "Apple":
            from west_block import flagship

            flagship(a, ledger[-1], line, sign)
            ob = a.finish()
            ob["interior_id"] = program
            ob["retail_run"] = line
            ob["store"] = name
            ob["level"] = level + 1
            ob["segment"] = len(ledger)
            return
        south_corner = name == "lululemon" and line == "Miami W"
        h = (
            3.21
            if name in ("BOSS", "CHANEL", "Apple", "ZARA")
            else rng.choice([3.08, 3.32, 3.51, 3.62])
        )
        if south_corner:
            h = 3.23
        if "portal" in ledger[-1]:
            pane("vitrine", gate - radius, gate + radius, 1.05, 0.09, h)
            for i in (-1, 0, 1):
                b(trim, gate + i * radius * 0.5, 1.052, h * 0.5, 0.039, 0.041, h)

        b(surround, 0, 0.34, (4.52 + h) / 2, width, 1.56, 4.52 - h)
        b("iron", 0, 0.56, h - 0.029, width, 1.15, 0.061)
        b(trim, 0, 1.14, h + 0.035, width, 0.035, 0.025)
        b("backlit", 0, 0.83, h - 0.072, width, 0.056, 0.029)
        b("basalt", 0, 0.44, 0.047, width, 1.24, 0.092)
        b(trim, 0, 1.083, 0.087, width, 0.026, 0.059)
        if name in ("COLE HAAN", "REISS"):
            # Black mullions, high transom and a tile grid below the wood soffit.
            trim = "iron"
            if name == "COLE HAAN":
                for j in range(1, round(width / 0.52)):
                    b(
                        "grout",
                        -width / 2 + j * width / round(width / 0.52),
                        1.124,
                        (h + 4.51) * 0.5,
                        0.007,
                        0.009,
                        4.51 - h,
                    )
                for j in range(1, 5):
                    b("grout", 0, 1.124, h + (4.51 - h) * j / 5, width, 0.009, 0.008)
            for j in range(4):
                b("iron", 0, 1.157, 4.317 + j * 0.039, width, 0.064, 0.018)
        if line == "Garden anchor":
            for j in range(-4, 5):
                b("grout", j * 1.52, 1.123, (4.52 + h) / 2, 0.008, 0.004, 4.52 - h)
            b("grout", 0, 1.123, 4.26, width, 0.004, 0.008)
            ink = "LED"
        # Splayed door reveals and a pair of glass leaves set behind the display line.
        for s in (-1, 1):
            d = gate + s * radius
            b(surround, d, 0.68, h / 2, 0.134, 0.92, h)
            b(trim, d, 1.143, h / 2, 0.051, 0.023, h)
            if deep:
                # Park the sliding leaves behind the fixed lights. No pane across the path.
                edge = gate + s * (radius + 0.126)
                stop = gate + s * min(width * 0.5 - 0.235, 2 * radius + 0.083)
                if s < 0:
                    pane("vitrine", stop, edge, 0.494, 0.102, 2.73)
                else:
                    pane("vitrine", edge, stop, 0.494, 0.102, 2.73)
                b(trim, edge, 0.491, 1.422, 0.036, 0.043, 2.65)
                tube(trim, (edge, 0.564, 0.83), (edge, 0.564, 1.74), 0.016)
                for ht in (0.83, 1.74):
                    tube(trim, (edge, 0.564, ht), (edge, 0.48, ht), 0.014)
            else:
                b(trim, gate + 0.021 * s, 0.49, 1.41, 0.03, 0.045, 2.68)
                u = gate + 0.165 * s
                tube(trim, (u, 0.613, 0.68), (u, 0.613, 1.78), 0.021)
                for ht in [0.744, 1.71]:
                    tube(trim, (u, 0.613, ht), (u, 0.477, ht), 0.018)
            if name == "EAST" and s < 0:
                b(surround, s * (width / 2 - 0.117), 1.023, h / 2, 0.234, 0.274, h)
            else:
                b(surround, s * (width / 2 - 0.117), 0.43, h / 2, 0.234, 1.46, h)
        pane("vitrine", gate - radius, gate + radius, 0.495, 2.78 if deep else 0.09, h)
        b(trim, gate, 0.5, 2.75, 2 * radius, 0.107, 0.061)
        if deep:
            if south_corner:
                a = Batch(a.name)

            def interior(k, u, d, zc, w, l, t, r=0):
                # Keep islands, service counters and rails in sync with the actor collision.
                if (
                    0.21 < zc < 1.23
                    and -0.76 > d > -4.86
                    and w > 0.69
                    and l > 0.48
                    and zc + t / 2 > 0.65
                    and not r
                ):
                    fixture = [round(n, 3) for n in (u, d, w, l)]
                    if not any(
                        abs(u - i[0]) < 0.12 and abs(d - i[1]) < 0.18
                        for i in ledger[-1]["fixtures"]
                    ):
                        ledger[-1]["fixtures"].append(fixture)
                b(k, u, d, zc, w, l, t, r)

            if extra:
                import crossings

                crossings.fit(
                    line,
                    name,
                    level,
                    width,
                    h,
                    gate,
                    left_cut,
                    right_cut,
                    a,
                    interior,
                    tube,
                    pane,
                    p,
                    sign,
                    ang,
                    rng,
                )
            else:
                boutiques.fit(
                    name,
                    program,
                    width,
                    h,
                    gate,
                    a,
                    interior,
                    tube,
                    pane,
                    p,
                    sign,
                    ang,
                    rng,
                )
        else:
            pane("room", gate - radius, gate + radius, 0.04, 0.09, h)
        if south_corner:
            from miami_corner import street

            street(a, ledger[-1], sign, left < 0)
            ob = a.finish()
            ob["segment"] = len(ledger)
            ob["interior_id"] = program
            ob["retail_run"] = line
            ob["store"] = name
            ob["level"] = level + 1
            return
        textile = [
            "denim",
            "oyster",
            "camel",
            "cotton",
            "marine",
            "burgundy",
            "iron",
            "blush",
        ]

        def display(u, idx):
            color = rng.choice(textile)
            if name == "ZARA":
                color = rng.choice(["camel", "cotton", "oyster", "iron", "blush"])
                if idx % 3 == 1:
                    b("vein", u, 0.56, 0.38, 1.22, 0.7, 0.56)
                    for j in range(3):
                        for layer in range(2 + (idx + j) % 4):
                            b(
                                ["iron", "camel", "cotton"][j],
                                u + (j - 1) * 0.366,
                                0.52,
                                0.694 + layer * 0.064,
                                0.316,
                                0.457,
                                0.06,
                                rng.uniform(-0.035, 0.035),
                            )
                    return
            if program == 12:
                if idx == 0 and rng.random() < 0.41 and name != "BOSS":
                    # A rail of garments in place of another figure.
                    for side in [-0.49, 0.49]:
                        tube(trim, (u + side, 0.5, 0.1), (u + side, 0.5, 1.92), 0.018)
                    tube(trim, (u - 0.49, 0.5, 1.91), (u + 0.49, 0.5, 1.91), 0.019)
                    for j in range(9):
                        xx = u - 0.39 + j * 0.095
                        c = ["iron" if name == "ZARA" else "denim", "cotton", color][
                            j // 3
                        ]
                        tube("bronze", (xx, 0.5, 1.79), (xx, 0.5, 1.92), 0.009)
                        for side in [-0.21, 0.21]:
                            tube(c, (xx, 0.5, 1.79), (xx, 0.5 + side, 1.67), 0.041)
                            tube(
                                c,
                                (xx, 0.5 + side, 1.67),
                                (xx, 0.5 + side * 1.09, 1.06),
                                0.049,
                                0.038,
                            )
                        b(c, xx, 0.5, 1.19, 0.076, 0.394, 1.001)
                    return
                angle = rng.uniform(-0.45, 0.45)
                scale = rng.uniform(0.93, 1.036)
                skin = "oyster" if light else "cotton"

                def point(xx, yy, zz):
                    return p(
                        u + scale * (xx * cos(angle) - yy * sin(angle)),
                        0.563 + scale * (yy * cos(angle) + xx * sin(angle)),
                        0.103 + scale * zz,
                    )

                def form(col, rings, n=10):
                    verts = [
                        point(
                            xx + w * cos(k * 2 * pi / n),
                            yy + d * sin(k * 2 * pi / n),
                            z,
                        )
                        for z, xx, yy, w, d in rings
                        for k in range(n)
                    ]
                    faces = [
                        (
                            k * n + j,
                            k * n + (j + 1) % n,
                            (k + 1) * n + (j + 1) % n,
                            (k + 1) * n + j,
                        )
                        for k in range(len(rings) - 1)
                        for j in range(n)
                    ]
                    faces.extend(
                        [
                            tuple(reversed(range(n))),
                            tuple(range(len(verts) - n, len(verts))),
                        ]
                    )
                    a.add(col, verts, faces)

                jacket = name in (
                    "BOSS",
                    "KITON",
                    "SUITSUPPLY",
                    "INDOCHINO",
                    "JOHN VARVATOS",
                    "REISS",
                )
                dress = (
                    not jacket
                    and name not in ("lululemon", "Vuori", "alo")
                    and rng.random() < 0.45
                )
                if jacket:
                    color = rng.choice(["denim", "iron", "camel", "oyster"])
                pants = color if jacket else rng.choice(["denim", "iron", "oyster"])
                form(
                    skin,
                    [
                        (1.409, 0, 0, 0.091, 0.081),
                        (1.563, 0, 0.012, 0.053, 0.054),
                        (1.604, 0, 0.015, 0.061, 0.058),
                    ],
                    10,
                )
                form(
                    skin,
                    [
                        (1.538, 0, 0.046, 0.032, 0.042),
                        (1.583, 0, 0.021, 0.07, 0.082),
                        (1.662, 0, 0.014, 0.087, 0.097),
                        (1.724, 0, 0.006, 0.082, 0.083),
                        (1.765, 0, 0, 0.054, 0.063),
                        (1.776, 0, 0, 0.017, 0.023),
                    ],
                    12,
                )
                form(
                    color,
                    [
                        (
                            0.59 if dress else 0.814,
                            0,
                            0,
                            0.259 if dress else 0.182,
                            0.148 if dress else 0.117,
                        ),
                        (0.964, 0, 0, 0.178, 0.119),
                        (1.096, 0, 0, 0.141, 0.099),
                        (1.257, 0, 0.009, 0.176, 0.119),
                        (1.374, 0, 0.004, 0.201, 0.11),
                        (1.428, 0, 0, 0.192, 0.086),
                        (1.485, 0, 0, 0.076, 0.079),
                    ],
                    14,
                )
                if jacket:
                    a.quad(
                        "cotton",
                        point(-0.082, 0.087, 1.471),
                        point(0.082, 0.087, 1.471),
                        point(0.017, 0.135, 1.276),
                        point(-0.017, 0.135, 1.276),
                    )
                    for zz in (1.03, 1.14, 1.232):
                        a.tube(trim, point(0, 0.119, zz), point(0, 0.135, zz), 0.008, 6)
                for side in [-1, 1]:
                    x1 = side * 0.111
                    stride = side * 0.098
                    form(
                        skin if dress else pants,
                        [
                            (0.069, x1, stride, 0.046, 0.052),
                            (0.276, x1, stride * 0.79, 0.061, 0.072),
                            (0.49, x1, 0.035 + stride * 0.54, 0.061, 0.069),
                            (0.712, x1 * 0.804, 0.017, 0.081, 0.091),
                            (0.932, x1 * 0.716, 0, 0.085, 0.102),
                        ],
                        8,
                    )
                    form(
                        "iron",
                        [
                            (0, x1, stride + 0.051, 0.052, 0.119),
                            (0.041, x1, stride + 0.051, 0.056, 0.121),
                            (0.105, x1, stride, 0.042, 0.063),
                        ],
                        9,
                    )
                    dx = side * rng.uniform(0.228, 0.31)
                    form(
                        color if jacket else skin,
                        [
                            (0.846, dx, 0.102, 0.032, 0.034),
                            (0.932, dx, 0.086, 0.039, 0.049),
                            (1.105, side * 0.262, -0.014, 0.05, 0.055),
                            (1.267, side * 0.228, 0.01, 0.057, 0.061),
                            (1.393, side * 0.186, 0.006, 0.061, 0.068),
                            (1.436, side * 0.174, 0, 0.039, 0.05),
                        ],
                        8,
                    )
                    form(
                        skin,
                        [
                            (0.727, dx, 0.138, 0.013, 0.021),
                            (0.792, dx, 0.124, 0.029, 0.058),
                            (0.858, dx, 0.101, 0.027, 0.034),
                        ],
                        8,
                    )
                    if jacket:
                        a.quad(
                            pants,
                            point(side * 0.068, 0.099, 1.472),
                            point(side * 0.145, 0.091, 1.37),
                            point(0.0, 0.137, 1.143),
                            point(side * 0.019, 0.14, 1.27),
                        )
                    else:
                        a.tube(
                            color,
                            point(side * 0.19, 0, 1.399),
                            point(side * 0.239, 0, 1.244),
                            0.079,
                            9,
                            0.073,
                        )
                if not dress:
                    form(
                        "iron",
                        [(0.959, 0, 0, 0.18, 0.121), (0.985, 0, 0, 0.177, 0.122)],
                        14,
                    )
            elif program == 16:
                tube("iron", (u, 0.551, 0.09), (u, 0.551, 0.79), 0.052)
                tube("vein", (u, 0.551, 0.79), (u, 0.551, 0.84), 0.416, n=20)
                for s in (-1, 1):
                    tube(
                        "cotton",
                        (u + 0.24 * s, 0.551, 0.841),
                        (u + 0.24 * s, 0.551, 0.859),
                        0.108,
                    )
                    tube(
                        "walnut",
                        (u + s * 0.61, 0.54, 0.11),
                        (u + s * 0.61, 0.54, 0.48),
                        0.068,
                    )
                    tube(
                        "walnut",
                        (u + s * 0.61, 0.54, 0.48),
                        (u + s * 0.61, 0.54, 0.524),
                        0.179,
                    )
                    b("walnut", u + s * 0.766, 0.54, 0.71, 0.036, 0.286, 0.423)
                tube("iron", (u, 0.55, 2.13), (u, 0.55, h), 0.012)
                tube("bronze", (u, 0.55, 2.12), (u, 0.55, 2.32), 0.21, 0.041)
                tube("backlit", (u, 0.55, 2.103), (u, 0.55, 2.12), 0.14)
            else:
                height = 0.812 if program in (17, 19) else rng.uniform(0.44, 0.92)
                b(
                    "walnut" if program == 19 else "vein",
                    u,
                    0.551,
                    height / 2 + 0.046,
                    1.12,
                    0.675,
                    height - 0.08,
                )
                b("backlit", u, 0.551, height, 1.09, 0.661, 0.029)
                for s in [-1, 1]:
                    b(trim, u + s * 0.51, 0.553, height + 0.24, 0.012, 0.44, 0.48)
                b("vitrine", u, 0.55, height + 0.48, 1.06, 0.61, 0.016)
                if program == 13:
                    for s in [-1, 1]:
                        xx = u + s * 0.205
                        b(
                            rng.choice(textile),
                            xx,
                            0.55,
                            height + 0.14,
                            0.338,
                            0.175,
                            0.257,
                        )
                        for t in (-1, 1):
                            tube(
                                "camel",
                                (xx + t * 0.117, 0.55, height + 0.266),
                                (xx + t * 0.064, 0.55, height + 0.369),
                                0.014,
                            )
                        b("camel", xx, 0.55, height + 0.369, 0.13, 0.023, 0.022)
                        b("bronze", xx, 0.65, height + 0.176, 0.054, 0.012, 0.035)
                elif program == 14:
                    for j in range(7):
                        xx = u + (j - 3) * 0.126
                        size = rng.uniform(0.083, 0.182)
                        b(
                            rng.choice(["blush", "saffron", "marine", "cotton"]),
                            xx,
                            0.61,
                            height + size / 2,
                            0.084,
                            0.091,
                            size,
                        )
                        b(
                            "bronze",
                            xx,
                            0.61,
                            height + size + 0.026,
                            0.046,
                            0.049,
                            0.052,
                        )
                elif program == 15:
                    for s in [-1, 1]:
                        xx = u + s * 0.236
                        b("cotton", xx, 0.59, height + 0.035, 0.341, 0.134, 0.04)
                        tube(
                            color,
                            (xx - 0.115, 0.59, height + 0.109),
                            (xx + 0.131, 0.59, height + 0.091),
                            0.081,
                            0.044,
                        )
                        b(
                            "cotton",
                            xx - 0.091,
                            0.59,
                            height + 0.155,
                            0.061,
                            0.146,
                            0.029,
                        )
                elif program == 17:
                    for j in [-1, 0, 1]:
                        xx = u + j * 0.287
                        b("iron", xx, 0.54, height + 0.123, 0.14, 0.123, 0.246)
                        tube(
                            trim,
                            (xx, 0.6, height + 0.167),
                            (xx, 0.622, height + 0.167),
                            0.057,
                            n=14,
                        )
                        tube(
                            "cotton",
                            (xx, 0.622, height + 0.167),
                            (xx, 0.63, height + 0.167),
                            0.047,
                            n=14,
                        )
                else:
                    for j in [-1, 0, 1]:
                        xx = u + j * 0.27
                        b("nickel", xx, 0.52, height + 0.142, 0.18, 0.026, 0.26)
                        b("denim", xx, 0.539, height + 0.142, 0.157, 0.012, 0.237)

        for lo, hi in [
            (-width / 2 + 0.22, gate - radius - 0.06),
            (gate + radius + 0.06, width / 2 - 0.22),
        ]:
            span = hi - lo
            count = max(1, math.ceil(span / 6.94))
            for j in range(count):
                start = lo + j * span / count
                end = start + span / count
                if deep:
                    Display(a, p, b, tube).window(
                        name, program, start, end, gate, h, j + int(lo > gate)
                    )
                    if name in ("COLE HAAN", "REISS"):
                        b(
                            "iron",
                            (start + end) * 0.5,
                            1.089,
                            2.49,
                            end - start,
                            0.092,
                            0.067,
                        )
                        b(
                            "iron",
                            (start + end) * 0.5,
                            1.067,
                            0.157,
                            end - start,
                            0.085,
                            0.146,
                        )
                    continue
                pane("room", start, end, 0.072, 0.103, h)
                b(trim, start, 0.143, h / 2, 0.053, 0.083, h)
                if name == "SEPHORA":
                    for m in range(4):
                        b("cotton", start + m * 0.21, 0.153, 1.49, 0.101, 0.132, 2.81)
                num = max(
                    1, min(3, int((end - start) / (2.2 if program == 16 else 1.58)))
                )
                if program == 16 and end - start < 1.78:
                    continue
                for idx in range(num):
                    mid = start + (idx + 0.5) * (end - start) / num
                    display(mid, idx)
                    tube("iron", (mid, 0.574, h - 0.21), (mid, 0.574, h - 0.034), 0.065)
                    tube("LED", (mid, 0.574, h - 0.219), (mid, 0.574, h - 0.208), 0.055)
            lights = max(1, round(span / rng.uniform(1.44, 2.18)))
            for j in range(lights):
                u = lo + j * span / lights
                pane("vitrine", u, u + span / lights - 0.012, 1.05, 0.091, h)
                b(
                    "iron" if j % 3 == 0 else "nickel",
                    u,
                    1.053,
                    h / 2,
                    0.046 if j % 3 == 0 else 0.014,
                    0.041,
                    h,
                )
        if name == "lululemon":
            tube(
                "lacquer",
                (gate - 1.997, 1.12, (4.52 + h) / 2),
                (gate - 1.997, 1.17, (4.52 + h) / 2),
                0.302,
                n=28,
            )
            sign(
                "Ω",
                p(gate - 1.997, 1.186, (4.52 + h) / 2),
                0.487,
                ang,
                "LED",
                "Georgia",
            )
        if deep and name in ("Häagen-Dazs", "LEVI’S"):
            pass
        elif name == "ZARA" and line != "Garden anchor":
            # The end elevation carries the main sign. Continue the flank glazing.
            for j in range(1, round(width / 1.5)):
                b(
                    "grout",
                    -width / 2 + j * width / round(width / 1.5),
                    1.123,
                    (4.52 + h) / 2,
                    0.008,
                    0.006,
                    4.52 - h,
                )
        else:
            serif = name in (
                "DIOR",
                "KITON",
                "Quinto",
                "ZARA",
                "COACH",
                "JO MALONE",
                "PANDORA",
                "VALENTINO",
                "Aritzia",
                "TOMMY BAHAMA",
                "THE HENRY",
            )
            font = (
                "Georgia"
                if serif
                else (
                    "Georgia Italic"
                    if name
                    in ("Casa Tua Cucina", "Saks Fifth Avenue", "maje", "drybar")
                    else (
                        "Arial Bold"
                        if name
                        in ("BOSS", "CHANEL", "H&M", "NIKE", "TUMI", "lululemon")
                        else "Arial"
                    )
                )
            )
            size = min(
                (4.45 - h) * 0.74,
                width * (0.78 - abs(side) * 1.5) / (max(5, len(name)) * 0.76),
                1.03 if name == "BOSS" else 0.793,
            )
            sign(
                name,
                p(gate, 1.192, (4.51 + h) / 2),
                size,
                ang,
                (
                    "lacquer"
                    if name == "H&M"
                    else "LED" if name == "Bath & Body Works" else ink
                ),
                font,
                1.018 if name == "lululemon" else 1.144,
            )
        ob = a.finish()
        ob["segment"] = len(ledger)
        ob["interior_id"] = program
        ob["retail_run"] = line
        ob["store"] = name
        ob["level"] = level + 1

    for run, levels in ROWS.items():
        for level, schedule in enumerate(levels):
            start = LINES[run][2]
            for end, name, panel, trim in schedule:
                unit(run, level, start, end, name, panel, trim)
                start = end
    bpy.context.view_layer.update()
    # Retain outlines without redistributing system fonts.
    for obj in signage:
        mesh = bpy.data.meshes.new_from_object(
            obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        )
        out = bpy.data.objects.new("Fascia | " + obj.name, mesh)
        out.matrix_world = obj.matrix_world.copy()
        bpy.context.scene.collection.objects.link(out)
        bpy.data.objects.remove(obj, do_unlink=True)
    (dest / "tenants.json").write_text(
        json.dumps(
            dict(
                placement="Estimated from Simon level maps. Coordinates in source metres, public face only. Multiple returns per anchor.",
                fronts=ledger,
            ),
            indent=2,
        )
    )
