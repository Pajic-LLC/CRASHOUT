"""Fitted interiors in the retail gallery's metre coordinates."""

from math import sin, cos, pi


def fit(run, name, level, w, h, g, L, R, a, b, tube, pane, p, sign, ang, rng):
    half = (w - L - R) * 0.5
    wall, floor = {
        "ZARA": ("pearl", "stone"),
        "PASIÓN DEL CIELO": ("deck", "basalt"),
        "gorjana": ("vein", "oak"),
        "ACQUA DI PARMA": ("saffron", "vein"),
        "Agent Provocateur": ("burgundy", "basalt"),
        "SANDRO": ("cement", "oak"),
        "HARMONT & BLAINE": ("denim", "oak"),
        "Vuori": ("cement", "oak") if run == "East W" else ("walnut", "stone"),
        "CAFE AMERICANO": ("walnut", "gallery"),
        "DIOR": ("vein", "pearl"),
        "Apple": ("cement", "stone"),
        "lululemon": ("cement", "oak"),
        "BOSS": ("walnut", "basalt"),
        "VALENTINO": ("blush", "vein"),
        "THE HENRY": ("walnut", "gallery"),
        "EAST": ("ipe", "deck"),
        "CHANEL": ("chalk", "vein"),
        "M·A·C": ("carbon", "basalt"),
    }[name]
    b(floor, g, -2.72, 0.035, 2 * half, 6.12, 0.126)
    b(
        "chalk" if name not in ("M·A·C", "EAST", "Agent Provocateur") else "carbon",
        g,
        -2.84,
        h + 0.09,
        2 * half,
        5.85,
        0.166,
    )
    b(wall, g, -5.67, h * 0.5, 2 * half, 0.134, h)
    for s, gap in ((-1, L), (1, R)):
        if level == 1 and (
            (name == "Apple" and s == 1) or (name == "EAST" and s == -1)
        ):
            # Side entrance is in the u wall. Increasing d points out along the street.
            centre = -3.096 if name == "Apple" else -0.15
            for lo, hi in ((-5.7, centre - 1.04), (centre + 1.04, 0.37)):
                if hi > lo:
                    b(
                        wall,
                        g + s * (half - 0.079),
                        (hi + lo) / 2,
                        h / 2,
                        0.148,
                        hi - lo,
                        h,
                    )
            if name == "EAST":
                # North link, sharing the level-two slab with the public gallery.
                b("stone", -14.689, -0.15, 0.035, 17.84, 2.38, 0.126)
                b("deck", -14.689, -0.15, h + 0.02, 17.84, 2.38, 0.147)
                for side in (-1, 1):
                    b("cement", -14.689, -0.15 + 1.145 * side, h / 2, 17.84, 0.09, h)
                    b(
                        "backlit",
                        -14.689,
                        -0.15 + 1.088 * side,
                        h - 0.17,
                        17.84,
                        0.021,
                        0.032,
                    )
                sign("EAST", p(-22.9, -0.15, 2.84), 0.32, 0, "LED", "Arial", 1.12)
        elif name != "PASIÓN DEL CIELO":
            b(wall, g + s * (half - 0.079), -2.73, h / 2, 0.148, 6.04, h)
        if gap:
            u = s * (w - gap) / 2
            b(wall, u, -0.243, h / 2, gap, 0.105, h)
            b(floor, u, 0.38, 0.086, gap, 1.28, 0.15)
            for j in range(3):
                b(
                    "backlit",
                    u + gap * (j - 1) * 0.268,
                    -0.172,
                    h / 2,
                    0.019,
                    0.033,
                    h * 0.86,
                )
    # Reveal, extract grille and mullion shadow line under the fascia.
    for j in range(5):
        b("iron", 0, 1.126, 4.319 + j * 0.033, w - 0.052, 0.065, 0.019)

    def title(t, x, d, z, size, k="LED", font="Arial"):
        sign(t, p(x, d, z), size, ang, k, font, 1.075)

    def rod(k, x, y, z, r, l, n=10, r2=None):
        tube(k, (x, y, z), (x, y, z + l), r, r2, n=n)

    def disc(k, x, y, z, r):
        tube(k, (x, y, z), (x, y + 0.036, z), r, n=32)

    def pendant(x, y, z, r):
        rod("iron", x, y, z, 0.008, h - z, 5)
        rod("bronze", x, y, z, r, 0.24, 16, 0.07)
        rod("backlit", x, y, z - 0.013, r * 0.91, 0.018, 16)

    def cabinet(x, y, z, l, d, k):
        b("iron", x, y, 0.165, l - 0.10, d - 0.08, 0.129)
        b(k, x, y, (z + 0.2) * 0.5, l, d, z - 0.2)
        b("bronze", x, y, z + 0.009, l + 0.02, d + 0.02, 0.018)
        b(
            "vein" if k != "iron" else "basalt",
            x,
            y,
            z + 0.042,
            l + 0.06,
            d + 0.06,
            0.051,
        )

    def bottle(x, y, z, k, hgt=0.166):
        rod(k, x, y, z, 0.04, hgt, 9)
        rod("bronze", x, y, z + hgt, 0.025, 0.04, 7)
        b("oyster", x, y + 0.04, z + hgt * 0.55, 0.039, 0.008, 0.047)

    def arch(x, y, r, z, k):
        for i in range(24):

            def pt(j, R):
                return p(x + cos(pi * j / 24) * R, y, z + sin(pi * j / 24) * R)

            a.quad(k, pt(i, r), pt(i, r + 0.066), pt(i + 1, r + 0.066), pt(i + 1, r))
        for s in [-1, 1]:
            b(k, x + s * (r + 0.033), y, z * 0.5, 0.066, 0.04, z)

    def slats(x, d, l, k):
        n = max(3, int(l / 0.073))
        for i in range(n):
            b(k, x + l * ((i + 0.5) / n - 0.5), d, h * 0.47, 0.039, 0.052, h * 0.85)

    def plinth(x, y, z, r, k):
        rod("iron", x, y, 0.103, r * 0.93, 0.069, 18)
        rod(k, x, y, 0.17, r, z - 0.17, 24)
        rod("bronze", x, y, z, r + 0.005, 0.012, 24)

    # Recessed ventilation, floating soffits and kick plates. Split the
    # perimeter at the two side portals so the reveals do not seal them.
    if name not in ("PASIÓN DEL CIELO", "Apple"):
        rim = (
            "bronze"
            if name
            in (
                "VALENTINO",
                "gorjana",
                "Agent Provocateur",
                "THE HENRY",
                "ACQUA DI PARMA",
            )
            else "iron"
        )
        for side in (-1, 1):
            x = g + side * (half - 0.26)
            if name != "EAST":
                b(rim, g + side * (half - 0.165), -2.73, 0.157, 0.049, 5.782, 0.116)
            b(rim, x, -2.72, h - 0.056, 0.242, 5.737, 0.104)
            b("backlit", x - side * 0.113, -2.716, h - 0.109, 0.027, 5.617, 0.023)
            for j in range(4):
                b(
                    "nickel",
                    x + side * (j * 0.035 - 0.054),
                    -2.72,
                    h - 0.114,
                    0.012,
                    5.58,
                    0.022,
                )
        b(rim, g, -5.458, 0.172, 2 * half - 0.36, 0.277, 0.145)
        b(rim, g, -5.42, h - 0.097, 2 * half - 0.31, 0.362, 0.19)
        b("backlit", g, -5.227, h - 0.102, 2 * half - 0.49, 0.019, 0.026)

    def ribs(x, d, z, width, height, k, n):
        for j in range(n):
            b(
                k,
                x + width * ((j + 0.5) / n - 0.5),
                d,
                z,
                width * 0.54 / n,
                0.038,
                height,
            )

    def border(x, d, z, width, height, k, t=0.034):
        for s in (-1, 1):
            b(k, x + s * (width - t) / 2, d, z, t, 0.048, height)
            b(k, x, d, z + s * (height - t) / 2, width - 2 * t, 0.048, t)

    def coast(x, d, z, width, height, tones):
        # Original layered relief with a curved horizon and overlapping dunes.
        b(tones[0], x, d, z, width, 0.037, height)
        for k, col in enumerate(tones[1:]):
            for i in range(44):

                def vertex(u, horizon):
                    f = (
                        (
                            0.63
                            - 0.116 * k
                            + 0.103 * sin(u * 4.3 + k * 0.54)
                            + 0.057 * sin(6.66 * u - k)
                        )
                        if horizon
                        else 0
                    )
                    return p(
                        x + width * (u - 0.5),
                        d + 0.026 + 0.009 * k,
                        z + height * (f - 0.5),
                    )

                a.quad(
                    col,
                    vertex(i / 44, False),
                    vertex((i + 1) / 44, False),
                    vertex((i + 1) / 44, True),
                    vertex(i / 44, True),
                )
        border(x, d + 0.059, z, width, height, "nickel")

    def cove(side, k, edge, rows):
        # Sidewall joinery. Recessed merchandise rows with individual brackets.
        x = g + side * (half - 0.29)
        b(k, x, -2.89, 1.617, 0.251, 4.64, 2.87)
        for i in range(5):
            b(edge, x - side * 0.142, -5.13 + i * 1.12, 1.627, 0.209, 0.031, 2.804)
        for j in range(rows):
            z = 0.482 + j * (2.27 / rows)
            b(k, x - side * 0.164, -2.89, z, 0.364, 4.49, 0.045)
            b("backlit", x - side * 0.343, -2.89, z - 0.022, 0.017, 4.459, 0.017)
            for i in range(4):
                y = -4.578 + i * 1.12
                for u in range(3):
                    c = (
                        "cloth_olive",
                        "cloth_oyster",
                        "cloth_iron",
                        "cloth_camel",
                        "cloth_denim",
                        "cloth_blush",
                    )[(i * 3 + 2 * j + u // 2) % 6]
                    b(
                        c,
                        x - side * 0.206,
                        y + (u - 1) * 0.318,
                        z + 0.126,
                        0.174,
                        0.256,
                        0.206,
                    )
                    b(
                        edge,
                        x - side * 0.289,
                        y + (u - 1) * 0.318,
                        z + 0.15,
                        0.027,
                        0.048,
                        0.033,
                    )

    if name == "Apple":
        for side in (-1, 1):
            if not level or side < 0:
                cove(side, "oak", "nickel", 5)
        if not level:
            coast(
                g,
                -5.469,
                1.859,
                4.271,
                2.403,
                ("denim", "marine", "celadon", "chalk", "blush", "bronze"),
            )
        else:
            # White oak seating blocks in groups either side of the clear lane.
            for side in (-1, 1):
                for j in range(3):
                    for row in range(2):
                        x = g + side * (1.12 + 0.507 * j)
                        d = -3.961 + row * 0.791
                        b("iron", x, d, 0.134, 0.377, 0.377, 0.067)
                        b("oak", x, d, 0.355, 0.449, 0.449, 0.391)
        for i in range(1, int(half * 1.25)):
            x = g - half + i * 2 * half / int(half * 1.25)
            b("silver", x, -5.589, 1.978, 0.011, 0.025, 3.71)
    elif name == "THE HENRY":
        for j in range(5):
            b("ipe", g, -0.71 - j * 1.104, h - 0.143, 2 * half - 0.49, 0.151, 0.254)
            b("bronze", g, -0.71 - j * 1.104, h - 0.27, 2 * half - 0.46, 0.17, 0.026)
        for j, (z, wid, ht) in enumerate(
            ((2.519, 0.692, 0.929), (1.618, 0.841, 0.64), (0.977, 0.53, 0.469))
        ):
            coast(g + 0.061, -5.46, z, wid, ht, ("oyster", "olive", "walnut", "bronze"))
        for side in (-1, 1):
            for j in range(5):
                b(
                    "ipe",
                    g + side * (half - 0.175),
                    -4.74 + 0.944 * j,
                    1.651,
                    0.084,
                    0.071,
                    2.97,
                )
            b("ipe", g + side * (half - 0.176), -2.731, 0.622, 0.063, 5.64, 0.923)
    elif name == "CAFE AMERICANO":
        for j in range(9):
            x = g + half * ((j + 0.5) / 4.5 - 1)
            b("deck", x, -2.71, h - 0.124, 0.105, 5.671, 0.224)
        for j in range(3):
            coast(
                g + 2.03 * (j - 1),
                -5.37,
                2.268,
                1.864,
                1.039,
                ("denim", "marine", "olive", "saffron", "celadon"),
            )
    elif name == "ZARA":
        for s in (-1, 1):
            cove(s, "stone", "iron", 4)
            b("cement", g + s * (half - 1.31), -1.241, h - 0.21, 1.357, 3.271, 0.403)
    elif name == "SANDRO":
        for s in (-1, 1):
            x = g + s * (half - 0.21)
            for j in range(3):
                y = -4.128 + j * 1.467
                b("bronze", x, y, 1.581, 0.071, 1.399, 2.841)
                b("silver", x - 0.042 * s, y, 1.602, 0.028, 1.316, 2.686)
                b("LED", x - 0.057 * s, y - 0.646, 1.59, 0.027, 0.023, 2.653)
            x = g + s * 1.186
            plinth(x, -1.131, 0.693, 0.352, "vein")
            b(
                "cloth_camel" if s > 0 else "cloth_iron",
                x,
                -1.131,
                0.809,
                0.308,
                0.177,
                0.217,
            )
            tube(
                "bronze", (x - 0.111, -1.131, 0.916), (x + 0.111, -1.131, 0.916), 0.011
            )
    elif name == "gorjana":
        for s in (-1, 1):
            for i in range(17):
                b(
                    "oak",
                    g + s * (half - 0.189),
                    -4.986 + i * 0.253,
                    1.51,
                    0.083,
                    0.182,
                    2.827,
                )
            for i in range(7):
                rod("bronze", g + s * 0.944, -1.41 - 0.24 * i, h - 0.09, 0.095, 0.07)
        for i in range(5):
            pendant(g + (i - 2) * 0.347, -3.67, 2.296 + abs(i - 2) * 0.15, 0.139)
    elif name == "ACQUA DI PARMA":
        for s in (-1, 1):
            x = g + s * (half - 0.161)
            b("walnut", x, -2.745, 0.632, 0.056, 5.592, 1.024)
            b("bronze", x - s * 0.036, -2.745, 1.159, 0.088, 5.656, 0.042)
            for j in range(9):
                b(
                    "bronze",
                    x - s * 0.034,
                    -5.366 + j * 0.684,
                    2.076,
                    0.035,
                    0.024,
                    1.798,
                )
            for i in range(3):
                pendant(g + s * 1.773, -1.197 - i * 0.823, 2.51, 0.186)
    elif name == "Agent Provocateur":
        for s in (-1, 1):
            x = g + s * (half - 0.247)
            for i in range(47):
                d = -5.287 + i * 0.107
                rod(
                    "cloth_burgundy" if i % 3 else "cloth_oxblood",
                    x + 0.037 * cos(i * 2.09),
                    d,
                    0.147,
                    0.086,
                    h - 0.313,
                    9,
                    0.064,
                )
        for i in range(12):
            t = i * pi / 6
            pendant(
                g + 0.69 * cos(t),
                -2.771 + 0.69 * sin(t),
                2.583 + 0.137 * cos(t * 3),
                0.077,
            )
    elif name == "HARMONT & BLAINE":
        b("walnut", g, -5.546, 0.617, 2 * half - 0.32, 0.092, 1.006)
        for j in range(9):
            x = g + half * ((j + 0.5) / 4.5 - 1)
            b("oak", x, -2.734, h - 0.125, 0.149, 5.66, 0.226)
            pendant(x, -3.133, 2.68, 0.18)
    elif name == "BOSS":
        for s in (-1, 1):
            cove(s, "iron", "bronze", 3)
            for j in range(4):
                b(
                    "iron",
                    g + s * (0.319 + 0.19 * j),
                    -2.714,
                    h - 0.118,
                    0.078,
                    5.618,
                    0.229,
                )
    elif name == "Vuori":
        if run == "East W":
            cove(-1, "oak", "bronze", 4)
            coast(
                g,
                -5.41,
                2.986,
                4.28,
                0.693,
                ("oyster", "bronze", "olive", "celadon", "denim"),
            )
        else:
            cove(1, "walnut", "iron", 3)
            for i in range(5):
                pendant(g + (i - 2) * 0.61, -3.22, 2.52 + 0.068 * i, 0.119)
    elif name == "lululemon":
        cove(1, "oak", "iron", 5)
        for j in range(4):
            x = g + (j - 1.5) * 2.463
            b("iron", x, -3.127, h - 0.12, 2.24, 0.113, 0.201)
            b("LED", x, -3.127, h - 0.222, 2.18, 0.083, 0.016)
    elif name == "VALENTINO":
        for s in (-1, 1):
            for j in range(15):
                x = g + s * (half - 0.735)
                b("lacquer", x, -4.827 + 0.289 * j, h - 0.125, 1.019, 0.124, 0.224)
            b("vein", x, -2.721, 0.286, 1.102, 4.471, 0.338)
    elif name == "CHANEL":
        for s in (-1, 1):
            cove(s, "iron", "nickel", 3)
            x = g + s * 3.819
            b("iron", x, -2.731, h - 0.268, 3.291, 2.619, 0.511)
            b("LED", x, -2.731, h - 0.526, 3.163, 2.538, 0.02)
    elif name == "DIOR":
        for s in (-1, 1):
            for i in range(30):
                b(
                    "oyster" if i % 2 else "vein",
                    g + s * (half - 0.184),
                    -5.296 + i * 0.169,
                    1.691,
                    0.061,
                    0.145,
                    3.032,
                )
            ribs(
                g + s * half * 0.61,
                -1.975,
                0.577,
                min(half * 0.58, 2.59) - 0.1,
                0.693,
                "bronze",
                29,
            )
    elif name == "M·A·C":
        for s in (-1, 1):
            cove(s, "iron", "nickel", 5)
            for j in range(3):
                x = g + s * (2 + j * 1.911)
                rod("iron", x, -3.437, 0.15, 0.054, 0.707)
                rod("nickel", x, -3.437, 0.11, 0.291, 0.052)
                rod("cloth_iron", x, -3.437, 0.813, 0.302, 0.127, 19)
                b("cloth_iron", x, -3.741, 1.113, 0.577, 0.077, 0.496)
    elif name == "EAST":
        for j in range(3):
            u = g - 3.184 + j * 0.61
            b("iron", u, -3.775, 1.308, 0.443, 0.066, 0.277)
            b("silver", u, -3.775, 1.149, 0.064, 0.146, 0.229)
            b("silver", u, -3.741, 1.079, 0.269, 0.182, 0.017)
        for i in range(7):
            x = -7.31 - i * 2.24
            b("bronze", x, -0.15, h - 0.106, 0.073, 2.219, 0.171)
            b("backlit", x, -0.15, h - 0.195, 0.031, 1.992, 0.015)
    if name == "Apple":
        for i in range(5):
            b("LED", g, -0.174 - 1.12 * i, h - 0.066, 2 * half - 0.52, 1.08, 0.046)
        # Avenues of hardwood display tables, with stands facing both sides.
        count = max(1, int(half / 4))
        for side in (-1, 1):
            for bay in range(count):
                x = g + side * (half - 0.67 - (bay + 0.5) * (half - 1.94) / count)
                for y in (-1.03, -3.47):
                    if level and side == 1 and bay == 0 and y < -2:
                        continue
                    b("oak", x, y, 0.928, 2.37, 1.018, 0.084)
                    for s in (-1, 1):
                        b("oak", x + s * 1.12, y, 0.5, 0.105, 0.998, 0.78)
                        b("nickel", x + s * 1.12, y, 0.155, 0.115, 0.989, 0.064)
                    for j in range(5):
                        X = x + (j - 2) * 0.404
                        if (y < -2) == bool(level):
                            b("silver", X, y, 0.984, 0.312, 0.221, 0.019)
                            b("carbon", X, y - 0.11, 1.094, 0.308, 0.015, 0.209)
                            b(
                                ("marine", "denim", "saffron", "blush", "olive")[j],
                                X,
                                y - 0.1,
                                1.094,
                                0.292,
                                0.009,
                                0.184,
                            )
                        else:
                            for s in (-1, 1):
                                b("chalk", X, y + s * 0.22, 0.991, 0.083, 0.09, 0.035)
                                b("iron", X, y + s * 0.22, 1.078, 0.087, 0.017, 0.161)
                                b(
                                    ("denim", "olive", "blush")[j % 3],
                                    X,
                                    y + s * 0.22 + s * 0.011,
                                    1.08,
                                    0.076,
                                    0.008,
                                    0.14,
                                )
        if level:
            b("carbon", g, -5.39, 1.783, 5.17, 0.14, 2.61)
            title("Today at Apple", g, -5.309, 1.765, 0.448)
        for s in (-1, 1):
            x = g + s * (half - 1.477)
            b("oak", x, -5.493, 1.55, 2.466, 0.18, 2.568)
            for j in range(5):
                b("backlit", x, -5.34, 0.65 + j * 0.411, 2.18, 0.183, 0.02)
                for i in range(10):
                    X = x + (i - 4.5) * 0.203
                    b(
                        ("chalk", "olive", "marine", "blush", "iron")[(i // 2 + j) % 5],
                        X,
                        -5.323,
                        0.795 + j * 0.411,
                        0.143,
                        0.089,
                        0.255,
                    )
                    b("silver", X, -5.285, 0.948 + j * 0.411, 0.045, 0.022, 0.051)
        return
    if name == "EAST":
        slats(g - 2.65, -5.442, 4.5, "ipe")
        title("EAST", g - 2.65, -5.38, 2.157, 0.525)
        title("M I A M I", g - 2.65, -5.38, 1.75, 0.121)
        cabinet(g - 2.53, -3.72, 0.995, 3.25, 0.871, "walnut")
        for i in range(2):
            x = g + 1.52 + i * 2.15
            b("bronze", x, -5.424, 1.437, 1.908, 0.183, 2.787)
            for s in (-1, 1):
                b("nickel", x + s * 0.405, -5.318, 1.396, 0.798, 0.042, 2.56)
            title("5   QUINTO", x, -5.31, 2.781, 0.092)
        for j in range(9):
            pendant(g - 3.97 + j * 0.36, -3.89, 2.34 + 0.27 * cos(j), 0.11)
        return
    if name == "PASIÓN DEL CIELO":
        # The corner glazing, ledge stools, existing bar and shelves belong to garden.py.
        for i in range(3):
            x = g + (i - 1) * 1.04
            b("carbon", x, -5.227, 2.636, 0.998, 0.052, 0.74)
            title(("ESPRESSO", "ORIGINS", "ICED")[i], x, -5.188, 2.847, 0.105)
            for j in range(5):
                b(
                    "oyster",
                    x,
                    -5.184,
                    2.693 - j * 0.078,
                    0.46 + 0.26 * rng.random(),
                    0.012,
                    0.014,
                )
            pendant(x, -4.13, 2.19, 0.14)
        b("nickel", g, -4.92, 1.289, 1.11, 0.48, 0.41)
        for j in range(3):
            rod("iron", g + (j - 1) * 0.3, -4.723, 1.145, 0.066, 0.135)
            tube(
                "iron",
                (g + (j - 1) * 0.3, -4.734, 1.325),
                (g + (j - 1) * 0.3, -4.476, 1.325),
                0.024,
                n=6,
            )
        return
    if name in ("THE HENRY", "CAFE AMERICANO"):
        henry = name == "THE HENRY"
        x = g - half * 0.537
        l = half * 0.787
        cabinet(x, -3.44, 1.067, l, 0.944, "walnut" if henry else "marine")
        for j in range(int(l / 0.10)):
            b(
                "ipe" if henry else "bronze",
                x - l * 0.48 + j * 0.098,
                -2.953,
                0.641,
                0.056,
                0.035,
                0.743,
            )
        title("COFFEE" if henry else "CAFE AMERICANO", x, -5.42, 2.76, 0.289)
        for i in range(3):
            z = 0.967 + i * 0.535
            b("deck", x, -5.25, z, l, 0.46, 0.057)
            b("backlit", x, -5.007, z - 0.036, l, 0.024, 0.018)
            for j in range(round(l / 0.168)):
                bottle(
                    x - l * 0.46 + j * 0.156,
                    -5.12,
                    z + 0.034,
                    ("olive", "bronze", "burgundy", "iron", "oyster")[(j + i * 2) % 5],
                    rng.uniform(0.18, 0.319),
                )
        for j in range(4):
            pendant(x + l * (j - 1.5) / 4, -3.26, 2.246, 0.216)
        for j in range(3 if henry else 6):
            u = x + l * ((j + 0.5) / (3 if henry else 6) - 0.5)
            rod("iron", u, -2.26, 0.107, 0.234, 0.047)
            rod("bronze", u, -2.26, 0.151, 0.041, 0.624)
            rod("mocha", u, -2.26, 0.756, 0.216, 0.122, 14)
        if henry:
            b("nickel", x, -3.439, 1.387, 1.208, 0.591, 0.484)
            for i in range(8):
                rod(
                    "ceramic",
                    x - 0.49 + i * 0.14,
                    -3.422,
                    1.642,
                    0.048,
                    0.103,
                    9,
                    0.062,
                )
        else:
            for j in range(3):
                b("iron", g + (j - 1) * 2.03, -5.46, 2.268, 1.955, 0.084, 1.146)
                b("denim", g + (j - 1) * 2.03, -5.411, 2.268, 1.891, 0.019, 1.067)
        n = max(2, int((half - 1) / 1.894))
        for i in range(n):
            X = g + 1.23 + (half - 1.51) * (i + 0.5) / n
            b("walnut", X, -4.788, 0.314, 1.674, 0.79, 0.392)
            b("oxblood" if henry else "celadon", X, -4.79, 0.558, 1.692, 0.778, 0.165)
            for j in range(9):
                b(
                    "oxblood" if henry else "celadon",
                    X + (j - 4) * 0.188,
                    -5.174,
                    0.996,
                    0.18,
                    0.169,
                    1.09,
                )
            rod("bronze", X, -3.811, 0.106, 0.094, 0.689)
            rod("vein", X, -3.811, 0.793, 0.497, 0.052, 24)
            for s in (-1, 1):
                rod("ceramic", X + 0.176 * s, -3.81, 0.846, 0.145, 0.019, 16)
                rod("glass", X + 0.225 * s, -3.61, 0.848, 0.046, 0.131)
            pendant(X, -3.962, 2.108, 0.195)
            arch(X, -5.42, 0.674, 2.012, "bronze")
        return
    if name in ("M·A·C", "CHANEL", "ACQUA DI PARMA", "DIOR", "gorjana"):
        dark = name == "M·A·C"
        gold = name in ("gorjana", "ACQUA DI PARMA", "DIOR")
        edge = "bronze" if gold else "nickel"
        body = (
            "iron"
            if dark or name == "CHANEL"
            else "oak" if name == "gorjana" else "vein" if name == "DIOR" else "walnut"
        )
        count = max(3, round(half * 1.17))
        pitch = (half * 2 - 0.53) / count
        for j in range(count):
            x = g + (j - (count - 1) / 2) * pitch
            if j == count // 2 and name != "DIOR":
                if gold:
                    arch(x, -5.374, pitch * 0.405, 1.86, edge)
                    disc("bronze", x, -5.362, 1.842, pitch * 0.263)
                    disc("oyster", x, -5.316, 1.842, pitch * 0.237)
                else:
                    b("iron", x, -5.434, 1.603, pitch - 0.073, 0.043, 2.647)
                title(
                    name,
                    x,
                    -5.252,
                    1.842,
                    min(pitch / len(name) * 1.42, 0.23),
                    "iron" if gold else "LED",
                )
                continue
            b(body, x, -5.434, 1.628, pitch - 0.07, 0.212, 2.985)
            b("carbon" if dark else "vein", x, -5.3, 1.717, pitch - 0.198, 0.062, 2.229)
            for side in (-1, 1):
                b(
                    edge,
                    x + side * (pitch * 0.5 - 0.096),
                    -5.163,
                    1.667,
                    0.047,
                    0.343,
                    2.68,
                )
                b(
                    "backlit",
                    x + side * (pitch * 0.5 - 0.14),
                    -5.021,
                    1.667,
                    0.021,
                    0.026,
                    2.332,
                )
            for r in range(4 if dark else 3):
                z = 0.712 + r * (0.486 if dark else 0.619)
                b(edge, x, -5.132, z, pitch - 0.223, 0.384, 0.033)
                b("backlit", x, -4.932, z - 0.021, pitch - 0.227, 0.019, 0.015)
                for k in range(6):
                    u = x + (k - 2.5) * (pitch - 0.36) / 6
                    if name == "gorjana":
                        rod("oyster", u, -5.096, z + 0.019, 0.064, 0.155, 10, 0.091)
                        rod("bronze", u, -5.096, z + 0.126, 0.093, 0.011, 14)
                    elif dark:
                        rod("iron", u, -5.128, z + 0.021, 0.033, 0.122, 8)
                        rod(
                            (
                                "oxblood",
                                "blush",
                                "lacquer",
                                "burgundy",
                                "camel",
                                "mocha",
                            )[(r + j + k) % 6],
                            u,
                            -5.128,
                            z + 0.143,
                            0.029,
                            0.055,
                            8,
                            0.021,
                        )
                    else:
                        bottle(
                            u,
                            -5.118,
                            z + 0.022,
                            ("chalk", "saffron", "iron", "blush", "bronze")[
                                (j * 3 + r + k // 3) % 5
                            ],
                            0.165 + (k % 2) * 0.066,
                        )
        for side in (-1, 1):
            x = g + side * half * 0.612
            l = min(half * 0.58, 2.59)
            cabinet(x, -2.367, 0.956, l, 0.762, body)
            if name == "gorjana" or name == "DIOR":
                for i in range(3):
                    rod("oyster", x + (i - 1) * l * 0.25, -2.35, 1.023, 0.114, 0.093)
                    rod("bronze", x + (i - 1) * l * 0.25, -2.35, 1.117, 0.069, 0.016)
                pane("vitrine", x - l / 2, x + l / 2, -1.989, 1.023, 1.357)
                b("vitrine", x, -2.36, 1.356, l, 0.76, 0.015)
                for s in (-1, 1):
                    b(
                        edge,
                        x + s * (l * 0.5 - 0.01),
                        -1.983,
                        1.193,
                        0.019,
                        0.022,
                        0.351,
                    )
            else:
                for j in range(3):
                    b(
                        "iron",
                        x,
                        -2.145 - j * 0.216,
                        1.054 + j * 0.056,
                        l - 0.091,
                        0.185,
                        0.066 + j * 0.111,
                    )
                    for i in range(9):
                        bottle(
                            x + (i - 4) * (l - 0.237) / 9,
                            -2.145 - j * 0.216,
                            1.087 + j * 0.111,
                            ("oxblood", "blush", "saffron", "iron", "chalk")[
                                (i // 3 + j) % 5
                            ],
                            0.091,
                        )
            if dark:
                for i in range(2):
                    u = x + (i - 0.5) * 0.817
                    b("carbon", u, -2.693, 1.788, 0.652, 0.063, 1.411)
                    b("silver", u, -2.654, 1.788, 0.568, 0.019, 1.291)
                    for s in (-1, 1):
                        b("LED", u + s * 0.303, -2.628, 1.788, 0.024, 0.016, 1.33)
            elif name == "ACQUA DI PARMA":
                for i in range(4):
                    rod(
                        "saffron",
                        x + (i - 1.5) * 0.25,
                        -0.129,
                        0.104,
                        0.108,
                        0.57 + 0.213 * i,
                        18,
                    )
            else:
                pendant(x, -2.35, 2.456, 0.24)
        if name == "CHANEL":
            for side in (-1, 1):
                for i in range(10):
                    u = g + side * (half - 0.31 - i * 0.122)
                    b("iron", u, 0.953, 1.63, 0.043, 0.177, 3.018)
            title("PARIS", g, -5.271, 1.551, 0.146)
        return
    # Tailoring and athletic stores. A sculpted shoulder, open collar and hem
    # follow a lofted silhouette with alternating pleat depth.
    palette = {
        "Agent Provocateur": ("oxblood", "blush", "iron", "burgundy"),
        "Vuori": (
            ("olive", "oyster", "celadon", "denim")
            if run == "East W"
            else ("denim", "marine", "cotton", "olive")
        ),
        "SANDRO": ("oyster", "mocha", "iron", "cotton"),
        "HARMONT & BLAINE": ("marine", "oxblood", "cotton", "saffron"),
        "ZARA": ("iron", "camel", "oyster", "mocha"),
        "BOSS": ("carbon", "denim", "mocha", "chalk"),
        "VALENTINO": ("lacquer", "blush", "burgundy", "iron"),
        "lululemon": ("olive", "celadon", "iron", "denim"),
    }[name]

    def hang(x, y, z, k, l):
        points = []
        for i, (r, t, q) in enumerate(
            (
                (0.046, 0.076, 0),
                (0.093, 0.231, 0.132),
                (0.064, 0.143, l * 0.54),
                (0.087, 0.204, l),
            )
        ):
            for j in range(14):
                v = 2 * pi * j / 14
                points.append(
                    p(
                        x + r * cos(v) * (1 + 0.24 * sin(4 * v + i)),
                        y + t * sin(v),
                        z - q + 0.017 * sin(v * 3),
                    )
                )
        a.add(
            "cloth_" + k,
            points,
            [
                (i + j, i + 14 + j, i + 14 + (j + 1) % 14, i + (j + 1) % 14)
                for i in (0, 14, 28)
                for j in range(14)
            ],
        )
        rod("nickel", x, y, z, 0.007, 0.151, 5)
        for s in (-1, 1):
            tube("deck", (x, y, z + 0.052), (x, y + s * 0.208, z - 0.098), 0.011, n=5)

    n = max(2, round(half * 0.855))
    pitch = (half * 2 - 0.54) / n
    rail = "bronze" if name in ("VALENTINO", "Agent Provocateur", "SANDRO") else "iron"
    for j in range(n):
        x = g + (j - (n - 1) * 0.5) * pitch
        if name == "Agent Provocateur" or (
            j == n // 2 and name in ("SANDRO", "VALENTINO")
        ):
            arch(x, -5.392, pitch * 0.382, 1.965, "bronze")
        if name == "BOSS" or name == "Vuori" and run == "East W" and j % 2 == 0:
            slats(x, -5.476, pitch - 0.061, "walnut" if name == "BOSS" else "deck")
        if j % 3 == (0 if name == "Vuori" and run == "Miami NE" else 1) and n > 2:
            for i in range(5):
                z = 0.447 + i * 0.422
                b("deck", x, -5.143, z, pitch - 0.153, 0.576, 0.056)
                for k in range(3):
                    for r in range(3 + (k + i) % 2):
                        b(
                            "cloth_" + palette[(i + j + k) % 4],
                            x + (k - 1) * pitch * 0.287,
                            -5.121 + rng.uniform(-0.031, 0.031),
                            z + 0.075 + r * 0.077,
                            pitch * 0.23,
                            0.382,
                            0.074,
                        )
            continue
        for side in (-1, 1):
            rod(rail, x + side * (pitch * 0.5 - 0.147), -4.895, 0.129, 0.018, 2.115, 7)
        tube(
            rail,
            (x - pitch * 0.5 + 0.108, -4.895, 2.191),
            (x + pitch * 0.5 - 0.108, -4.895, 2.191),
            0.021,
            n=7,
        )
        b("backlit", x, -5.071, 2.526, pitch - 0.241, 0.123, 0.019)
        num = max(3, int((pitch - 0.46) / 0.221))
        for k in range(num):
            hang(
                x + (k - (num - 1) * 0.5) * 0.217,
                -4.895,
                2.041,
                palette[(j + k // 3) % 4],
                (
                    rng.uniform(0.615, 0.926)
                    if name in ("lululemon", "Vuori", "Agent Provocateur")
                    else rng.uniform(0.94, 1.38)
                ),
            )
    if name == "VALENTINO":
        for j in range(3):
            x = g + (j - 1) * 1.041
            if j != 1:
                plinth(x, -1.746 if j else -2.133, 0.715 + j * 0.131, 0.31, "vein")
                b(
                    "lacquer",
                    x,
                    -1.746 if j else -2.133,
                    0.871 + j * 0.131,
                    0.382,
                    0.247,
                    0.264,
                )
                for i in range(10):

                    def pt(t):
                        return (
                            x + 0.11 * cos(t * pi / 10),
                            -1.746 if j else -2.133,
                            0.998 + j * 0.131 + 0.163 * sin(t * pi / 10),
                        )

                    tube("bronze", pt(i), pt(i + 1), 0.014, n=6)
    for s in (-1, 1):
        if half < 3:
            continue
        x = g + s * half * 0.615
        if (name in ("ZARA", "HARMONT & BLAINE") and s == 1) or (
            name == "Vuori" and s == (1 if run == "East W" else -1)
        ):
            b("stone", x, -2.247, 0.178, 2.053, 0.692, 0.136)
            for side in (-1, 1):
                rod(rail, x + side * 0.894, -2.247, 0.213, 0.02, 1.937)
            tube(rail, (x - 0.929, -2.247, 2.135), (x + 0.929, -2.247, 2.135), 0.023)
            for j in range(7):
                hang(
                    x + (j - 3) * 0.23,
                    -2.247,
                    1.985,
                    palette[j // 2],
                    0.891 + 0.085 * sin(j),
                )
        else:
            cabinet(
                x,
                -1.776,
                0.83,
                min(2.38, half * 0.64),
                0.934,
                "deck" if name != "BOSS" else "iron",
            )
            for i in range(4):
                for r in range(3 + i % 2):
                    b(
                        "cloth_" + palette[i],
                        x + (i - 1.5) * 0.378,
                        -1.756 + rng.uniform(-0.045, 0.045),
                        0.939 + r * 0.073,
                        0.324,
                        0.46,
                        0.071,
                    )
        if name == "lululemon":
            for j in range(4):
                rod(
                    palette[j],
                    x + (j - 1.5) * 0.239,
                    -0.297,
                    0.11,
                    0.097,
                    1.19 + j * 0.09,
                    12,
                )
        if name == "BOSS":
            title("BOSS", x, -1.289, 0.576, 0.18)
    for x in (g - half + 0.48, g + half - 0.48):
        b("nickel", x, -2.67, h - 0.034, 0.046, 4.981, 0.058)
        for i in range(4):
            rod("backlit", x, -0.63 - i * 1.249, h - 0.149, 0.063, 0.093)
