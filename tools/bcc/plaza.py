"""10–30 SW Eighth. Mapped clockwise shells and local shop elevations in metres."""

from kit import Batch, V, material, pi, cos, sin, math
from mathutils.geometry import tessellate_polygon


def palette_init():
    material("oxblood", (0.19, 0.013, 0.008), 0.41)
    material("celadon", (0.019, 0.094, 0.06), 0.48)
    material("flame", (0.68, 0.066, 0.016), 0.35)
    material("malt", (0.95, 0.47, 0.105), 0.52)
    material("pinlight scarlet", (0.82, 0.036, 0.005), emit=1.7)
    material("pinlight panel", (0.57, 0.32, 0.159), emit=1.25)
    material("tile", (0.061, 0.051, 0.048), 0.32)
    material("mocha", (0.084, 0.034, 0.019), 0.53)
    material("pinlight amber", (1, 0.451, 0.126), emit=1.8)


def build(label, db):
    for way, side, height in [
        (255188232, 0, 5.54),
        (300462441, 0, 5.75),
        (300449063, 2, 6.34),
    ]:
        ring = db["landmarks"][str(way)]
        a = Batch("Eighth plaza | " + str(way))
        b = a.box

        def plane(z, mat):
            pts = [V((x, y, z)) for x, y in ring[:-1]]
            a.add(mat, pts, [tuple(reversed(t)) for t in tessellate_polygon([pts])])

        plane(0.48 if side else 0.167, "gallery")
        plane(height - 0.38, "shell")
        plane(4.07 if side else 3.69, "deck" if side else "chalk")
        for j, ((x, y), (X, Y)) in enumerate(zip(ring, ring[1:])):
            dx, dy = X - x, Y - y
            w = math.hypot(dx, dy)
            r = math.atan2(dy, dx) + pi

            # Clockwise outline, u runs left-to-right when facing building.
            def p(u, d, z):
                return X + u * cos(r) + d * sin(r), Y + u * sin(r) - d * cos(r), z

            def bar(k, u, d, z, l, t, h):
                b(k, p(u, d, z), (l, t, h), r)

            def span(k, d, z, t, h):
                bar(k, w / 2, d, z, w, t, h)

            def word(s, u, d, z, h, k="LED", size=None):
                label(s, p(u, d, z), h, r, k, size)

            def arc(u, l, z, rise, top, k, d=0):
                for i in range(18):

                    def pt(i, h=None):
                        s = i / 9 - 1
                        return V(
                            p(u + s * l / 2, d, h if h else z + rise * (1 - s * s))
                        )

                    a.quad(k, pt(i), pt(i + 1), pt(i + 1, top), pt(i, top))
                    a.quad(
                        "grout",
                        pt(i),
                        pt(i + 1),
                        pt(i + 1) + V((0, 0, 0.088)),
                        pt(i) + V((0, 0, 0.088)),
                    )
                    a.quad(
                        "grout",
                        pt(i),
                        pt(i) + V((-sin(r) * 0.29, cos(r) * 0.29, 0)),
                        pt(i + 1) + V((-sin(r) * 0.29, cos(r) * 0.29, 0)),
                        pt(i + 1),
                    )

            def window(u, l, d, low, high, n):
                for i in range(n):
                    lo = u - l * 0.5 + i * l / n
                    a.quad(
                        "vitrine",
                        p(lo, d, low),
                        p(lo + l / n, d, low),
                        p(lo + l / n, d, high),
                        p(lo, d, high),
                    )
                    bar("iron", lo, d, (low + high) / 2, 0.064, 0.108, high - low)
                bar("iron", u + l / 2, d, (low + high) / 2, 0.064, 0.108, high - low)
                for z in (low, high, high - 0.55):
                    bar("iron", u, d, z, l, 0.108, 0.069)

            def crest(u, d, z, s):
                a.tube("chalk", p(u, d, z), p(u, d + 0.12, z), s, 48)
                for flip, name in [(1, "BURGER"), (-1, "KING")]:
                    word(
                        name,
                        u,
                        d + 0.153,
                        z + flip * s * 0.173,
                        s * 0.45,
                        "lacquer",
                        s * (1.51 if flip > 0 else 1.14),
                    )
                    for i in range(22):

                        def bun(m, outer):
                            t = m / 11 - 1
                            return p(
                                u + t * s * 0.7,
                                d + 0.145,
                                z
                                + flip
                                * s
                                * (
                                    0.363
                                    + (
                                        0.40 * math.sqrt(max(0, 1 - t * t))
                                        if outer
                                        else 0
                                    )
                                ),
                            )

                        a.quad(
                            "malt",
                            bun(i, False),
                            bun(i + 1, False),
                            bun(i + 1, True),
                            bun(i, True),
                        )

            span("basalt", -0.087, 0.16, 0.18, 0.405)
            span("iron", -0.064, height, 0.29, 0.144)
            if j != side and not (side and j == 3):
                span("stucco", -0.096, height / 2, 0.19, height)
                if side:
                    span("mocha", -0.206, 2.18, 0.044, 3.66)
                span("grout", 0, 1.06, 0.06, 0.105)
                if side and j == 0:
                    bar("iron", w * 0.41, 0.04, 1.96, 3, 0.1, 2)
                    window(w * 0.41, 2.7, 0.14, 1.13, 2.8, 3)
                    bar("silver", w * 0.41, 0.22, 1.14, 3, 0.38, 0.12)
                continue
            if not side:
                span("stucco", -0.16, (height + 3.63) / 2, 0.314, height - 3.63)
                span("stone", 0.3, 0.065, 3.38, 0.21)
                span("carbon", -1.24, 3.56, 2.43, 0.093)
                names = (
                    ["PIZZA", "", "SAND WHICH", "Boca Tanning"]
                    if way == 255188232
                    else [
                        "BRICKELL",
                        "MIAMI LIQUORS",
                        "CAELI",
                        "MIDTOWN BOBA",
                        "CIGARS",
                        "DCG",
                    ]
                )
                sizes = (
                    [0.27, 0.23, 0.25, 0.25]
                    if way == 255188232
                    else [0.104, 0.145, 0.108, 0.153, 0.264, 0.226]
                )
                pos = 0
                for i, (name, frac) in enumerate(zip(names, sizes)):
                    l = w * frac
                    u = pos + l / 2
                    if i in (0, len(names) - 1, len(names) - 2):
                        hh = 1.14 if i in (0, len(names) - 1) else 0.38
                        bar("stucco", u, 0, height + hh / 2, l, 0.39, hh)
                        bar("grout", u, 0, height + hh, l + 0.12, 0.48, 0.17)
                    bar("grout", pos + 0.05, 0, 1.63, 0.48, 0.52, 3.02)
                    bar("basalt", pos + 0.05, 0, 0.366, 0.518, 0.546, 0.492)
                    bar("iron", pos + 0.05, 0.286, 3.02, 0.073, 0.082, 0.48)
                    arc(u, l, 2.88, 0.66, 3.73, "stucco")
                    window(u, l, -1.54, 0.18, 3.61, max(3, round(l / 1.34)))
                    bar("iron", u, -1.51, 0.29, l, 0.19, 0.24)
                    for sidepost in [-1, 1]:
                        bar(
                            "iron",
                            u + sidepost * 0.528,
                            -1.43,
                            1.35,
                            0.069,
                            0.072,
                            2.37,
                        )
                        bar(
                            "silver",
                            u + sidepost * 0.396,
                            -1.319,
                            1.31,
                            0.032,
                            0.023,
                            0.57,
                        )
                    bar("iron", u, -1.43, 2.55, 1.11, 0.086, 0.067)
                    if name in ("PIZZA", "SAND WHICH", "DCG", "MIDTOWN BOBA"):
                        for sidepost in (-1, 1):
                            v = u + l * 0.307 * sidepost
                            a.tube(
                                "iron", p(v, -2.93, 0.163), p(v, -2.93, 0.997), 0.065
                            )
                            a.tube(
                                "deck",
                                p(v, -2.93, 0.977),
                                p(v, -2.93, 1.035),
                                0.411,
                                20,
                            )
                            for d in (-2.268, -3.55):
                                bar("iron", v, d, 0.41, 0.081, 0.081, 0.52)
                                bar(
                                    "oxblood" if name == "PIZZA" else "camel",
                                    v,
                                    d,
                                    0.675,
                                    0.48,
                                    0.418,
                                    0.129,
                                )
                                bar(
                                    "walnut",
                                    v,
                                    d + (0.199 if d > -3 else -0.199),
                                    0.887,
                                    0.45,
                                    0.044,
                                    0.478,
                                )
                        if name == "MIDTOWN BOBA":
                            for j in range(7):
                                v = u + (j - 3) * 0.25
                                a.tube(
                                    ["camel", "malt", "celadon"][j % 3],
                                    p(v, -4.86, 1.248),
                                    p(v, -4.86, 1.469),
                                    0.061,
                                    10,
                                    0.082,
                                )
                                a.tube(
                                    "oxblood",
                                    p(v, -4.86, 1.467),
                                    p(v + 0.03, -4.86, 1.59),
                                    0.011,
                                )
                        if name == "PIZZA":
                            for j in (-1, 1):
                                v = u + j * 0.52
                                a.tube(
                                    "silver", p(v, -5, 1.26), p(v, -5, 1.28), 0.372, 26
                                )
                                a.tube(
                                    "ochre", p(v, -5, 1.28), p(v, -5, 1.326), 0.344, 26
                                )
                                for q in range(9):
                                    x = v + 0.239 * cos(q * 0.698)
                                    y = -5 + 0.239 * sin(q * 0.698)
                                    a.tube(
                                        "oxblood", p(x, y, 1.327), p(x, y, 1.335), 0.048
                                    )
                    elif name == "CIGARS":
                        for j in (-1, 1):
                            v = u + j * l * 0.293
                            bar("walnut", v, -2.98, 0.64, 1.768, 0.811, 0.928)
                            bar("vitrine", v, -2.98, 1.265, 1.77, 0.808, 0.346)
                            for k in range(14):
                                x = v + (k - 6.5) * 0.113
                                a.tube(
                                    "mocha", p(x, -3.23, 1.16), p(x, -2.71, 1.16), 0.041
                                )
                                bar("ochre", x, -2.841, 1.191, 0.083, 0.067, 0.022)
                    elif name in ("MIAMI LIQUORS", "CAELI"):
                        for j in (-1, 1):
                            v = u + j * l * 0.304
                            for shelf in range(4):
                                z = 0.39 + 0.437 * shelf
                                bar("walnut", v, -3.048, z, 0.895, 0.54, 0.072)
                                for k in range(5):
                                    x = v + (k - 2) * 0.164
                                    a.tube(
                                        ["olive", "mocha", "burgundy"][shelf % 3],
                                        p(x, -2.88, z + 0.04),
                                        p(x, -2.88, z + 0.262),
                                        0.069,
                                    )
                                    a.tube(
                                        "bronze",
                                        p(x, -2.88, z + 0.258),
                                        p(x, -2.88, z + 0.353),
                                        0.033,
                                    )
                                    bar(
                                        "cotton",
                                        x,
                                        -2.81,
                                        z + 0.15,
                                        0.111,
                                        0.014,
                                        0.113,
                                    )
                    else:
                        bar("vein", u, -3.17, 0.73, l * 0.577, 0.78, 1.12)
                        bar("iron", u, -3.31, 1.48, 0.56, 0.126, 0.353)
                    for j in range(3):
                        bar(
                            "backlit", u, -3.5 - j * 2.42, 3.501, l * 0.83, 0.111, 0.044
                        )
                    if name in ("CIGARS", "PIZZA", "DCG", "MIDTOWN BOBA"):
                        word(
                            "OPEN",
                            u + 0.31 * l,
                            -1.369,
                            2.211,
                            0.219,
                            "pinlight scarlet",
                        )
                    if name == "PIZZA":
                        word("PIZZA", u, -1.358, 1.59, 0.268, "pinlight amber")
                    bar("LED", u, -0.87, 3.61, 0.158, 0.158, 0.028)
                    bar(
                        (
                            "mocha"
                            if name in ("CIGARS", "DCG", "PIZZA", "SAND WHICH")
                            else "carbon"
                        ),
                        pos,
                        -6.4,
                        1.9,
                        0.15,
                        9.6,
                        3.8,
                    )
                    bar(
                        ["denim", "walnut", "burgundy", "marine", "mocha", "chalk"][i],
                        u,
                        -10.9,
                        1.9,
                        l,
                        0.11,
                        3.8,
                    )
                    if name:
                        word(
                            name,
                            u,
                            0.254,
                            4.48,
                            min(0.87, l * 0.91 / len(name)),
                            (
                                "lacquer"
                                if name
                                in ("PIZZA", "CIGARS", "SAND WHICH", "Boca Tanning")
                                else "iron"
                            ),
                            l * 0.71,
                        )
                    if name == "DCG":
                        bar("flame", u, 0.22, 4.03, l * 0.74, 0.11, 0.26)
                        word("DISTRICT CHICKEN & GYRO", u, 0.313, 4.03, 0.189, "LED")
                    if name == "SAND WHICH":
                        word("MIAMI", u, 0.27, 4.09, 0.22, "lacquer")
                    # Counter, pastry/leaf cases, back bar shelving, menu and hung globes.
                    bar("walnut", u, -5, 0.68, l * 0.71, 0.71, 1)
                    bar("vein", u, -5, 1.21, l * 0.73, 0.85, 0.065)
                    for f in (-0.31, 0, 0.31):
                        v = u + f * l
                        a.tube("iron", p(v, -3.12, 2.72), p(v, -3.12, 3.7), 0.012)
                        a.tube(
                            "pinlight amber",
                            p(v, -3.12, 2.67),
                            p(v, -3.12, 2.84),
                            0.128,
                            12,
                            0.06,
                        )
                    if name in ("CIGARS", "MIAMI LIQUORS", "CAELI", "Boca Tanning"):
                        for t in range(5):
                            bar("bronze", u, -7, 0.66 + t * 0.395, l * 0.9, 0.42, 0.042)
                            for k in range(int(l * 4.5)):
                                bar(
                                    ["camel", "burgundy", "olive", "ochre"][
                                        (k * k + t) % 4
                                    ],
                                    u - l * 0.42 + 0.18 * k,
                                    -7,
                                    0.82 + t * 0.395,
                                    0.14,
                                    0.13,
                                    0.28 if name != "CIGARS" else 0.097,
                                )
                    else:
                        for t in range(3):
                            bar(
                                ["flame", "iron", "oyster"][(i + t) % 3],
                                u + l * 0.285 * (t - 1),
                                -6,
                                2.37,
                                l * 0.272,
                                0.16,
                                1.23,
                            )
                            for m in range(6):
                                bar(
                                    "backlit",
                                    u + l * 0.285 * (t - 1),
                                    -5.91,
                                    2.09 + 0.093 * m,
                                    l * (0.11 + 0.08 * cos(m)),
                                    0.02,
                                    0.014,
                                )
                    pos += l
                bar("grout", w - 0.18, 0, 1.64, 0.43, 0.5, 3)
                continue
            north = j == 2
            span("mocha", -0.12, 0.38, 0.235, 0.82)
            span("stucco", -0.41, 5.15, 0.81, 2.34)
            start = 0 if north else 8.03
            if not north:
                bar("shell", 4, -0.12, 3.18, 8, 0.22, 6.27)
                for u, l, col in [
                    (1.32, 1.78, "oyster"),
                    (3.97, 2.76, "camel"),
                    (6.62, 1.78, "mocha"),
                ]:
                    bar("iron", u, 0.033, 3.58, l + 0.16, 0.144, 5.36)
                    window(u, l, 0.132, 1.04, 3.36, 1)
                    arc(u, l, 2.85, 0.37, 6.22, col, 0.206)
                for u, txt in [(1.32, "FLAME"), (6.62, "KING")]:
                    word(txt, u, 0.257, 1.857, 0.232, "pinlight scarlet", 1.07)
                    for t in (-1, 1):
                        for k in range(18):

                            def stripe(i):
                                dx = (i / 9 - 1) * 0.54
                                return p(
                                    u + dx,
                                    0.26,
                                    1.86
                                    + t
                                    * (
                                        0.183
                                        + 0.29 * math.sqrt(max(0, 1 - (dx / 0.54) ** 2))
                                    ),
                                )

                            a.tube("pinlight amber", stripe(k), stripe(k + 1), 0.015, 6)
                        bar(
                            "pinlight scarlet",
                            u,
                            0.256,
                            1.856 + t * 0.17,
                            1.1,
                            0.02,
                            0.026,
                        )
                for k in range(4):
                    bar(
                        "basalt",
                        12.9 - k * 0.34,
                        0.77,
                        0.05 + 0.125 * k,
                        0.35,
                        1.59,
                        0.138,
                    )
                bar("gallery", 9.7, 0.77, 0.31, 3.99, 1.61, 0.36)
                for i in range(30):
                    u = 8 + i * 0.163
                    z = 1.49 - max(0, u - 11.6) * 0.366
                    bar("iron", u, 1.536, z - 0.491, 0.027, 0.033, 0.99)
                a.tube("iron", p(8, 1.536, 1.5), p(11.6, 1.536, 1.5), 0.035)
                a.tube("iron", p(11.6, 1.536, 1.5), p(13, 1.536, 0.98), 0.035)
            else:
                bar("grout", w - 1.61, -1.5, 5.98, 3.22, 3.24, 3.53)
                for h in range(11):
                    l = 3.55 - 0.305 * h
                    bar("tile", w - 1.61, -1.5, 7.81 + 0.112 * h, l, l, 0.131)
                crest(w - 1.61, 0.182, 6.49, 1.09)
                start = 0
                end = w - 3.21
                bar("mocha", w - 1.61, -1.33, 2, 3.2, 0.59, 4)
                for u in (w - 0.16, w - 3.05):
                    bar("grout", u, -0.17, 2, 0.32, 0.37, 4)
                arc(w - 1.61, 2.93, 2.48, 1.33, 4.25, "grout")
            if not north:
                end = w
            spanw = end - start
            window((end + start) / 2, spanw, -0.182, 0.8, 4.05, round(spanw / 1.55))
            for i in range(6):
                bar("tile", (end + start) / 2, 0, 0.08 + 0.13 * i, spanw, 0.047, 0.118)
            bar("deck", (end + start) / 2, 0.58, 4.09, spanw + 1.37, 1.69, 0.158)
            bar("iron", (end + start) / 2, 1.28, 4.21, spanw + 1.4, 0.192, 0.26)
            bar("flame", (end + start) / 2, 0.09, 6.11, spanw, 0.24, 0.34)
            # Overlapping courses of corrugated clay pantiles. Hip extends around the NE corner.
            for row in range(10):
                d = 1.38 - row * 0.138
                z = 4.32 + row * 0.165
                lo = start - (d if north else 0)
                hi = end + (0 if north else d)
                count = round((hi - lo) / 0.117)
                for k in range(count):
                    u = lo + (hi - lo) * k / count
                    v = lo + (hi - lo) * (k + 1) / count
                    bump = 0.039 * (k % 2)

                    def tilept(x, h, up):
                        return p(
                            x
                            + up
                            * (
                                0.147 * (1 - (x - lo) / (hi - lo))
                                if north
                                else -0.147 * (x - lo) / (hi - lo)
                            ),
                            d - 0.147 * up,
                            z + 0.19 * up + h,
                        )

                    a.quad(
                        "tile",
                        tilept(u, bump, 0),
                        tilept(v, 0.039 - bump, 0),
                        tilept(v, 0.039 - bump, 1),
                        tilept(u, bump, 1),
                    )
            if north:
                word("BURGER KING", (end + start) / 2, 1.07, 5.19, 0.804, "LED", 6.7)
            for i in range(8):
                u = start + 0.8 + i * (spanw - 1.51) / 7
                bar("backlit", u, 0.75, 3.998, 0.117, 0.118, 0.029)
                if i % 2:
                    bar("iron", u, 0.45, 5.81, 0.169, 0.24, 0.141)
        # Flat roofs, compressors and individually slatted condenser guards.
        for x in range(0, len(ring) - 2, 2):
            cx, cy = map(lambda c: sum(c) / len(c), zip(*ring[:-1]))
            xx, yy = (cx + ring[x][0]) / 2, (cy + ring[x][1]) / 2
            b("silver", (xx, yy, height + 0.06), (2.61, 1.51, 0.91))
            for dx in [-0.57, 0.57]:
                a.tube(
                    "iron",
                    (xx + dx, yy, height + 0.5),
                    (xx + dx, yy, height + 0.58),
                    0.511,
                    24,
                )
                for i in range(-5, 6):
                    b(
                        "nickel",
                        (xx + dx, yy + i * 0.081, height + 0.59),
                        (0.956, 0.023, 0.023),
                    )
        a.finish()["way"] = way
    dining(label)
    lot(label)


def dining(label):
    a = Batch("Burger King | booths, high tops and kitchen")
    b = a.box
    b("walnut", (57.31, -47.61, 2.19), (11.53, 0.193, 3.72))
    for j in range(24):
        b("merbau", (57.44 + j * 0.24, -47.49, 2.16), (0.178, 0.098, 3.69))
    label("FLAME GRILLED", (60.51, -47.393, 2.66), 0.479, pi, "pinlight amber")
    b("mocha", (56, -56.5, 2.24), (9.1, 17.8, 3.68))
    b("walnut", (60.3, -54, 1.02), (1, 9.8, 1.1))
    b("basalt", (60.4, -54, 1.61), (1.11, 10, 0.1))
    for j, name in enumerate(
        ["FLAME GRILLED", "WHOPPER", "CHICKEN", "SIDES", "DRINKS"]
    ):
        y = -57.5 + 1.73 * j
        b("iron", (60.67, y, 3.17), (0.16, 1.72, 1.14))
        b("pinlight panel" if j != 1 else "blush", (60.76, y, 3.17), (0.03, 1.63, 1.04))
        label(name, (60.79, y, 3.55), 0.131, pi / 2, "mocha")
        for k in range(5):
            b(
                "mocha",
                (60.79, y + 0.34, 3.05 + k * 0.06),
                (0.021, 0.58 - 0.06 * (k % 3), 0.024),
            )
        for i, c in enumerate(["malt", "mocha", "olive", "malt"]):
            a.tube(
                c,
                (60.82, y - 0.39, 3.04 + i * 0.073),
                (60.82, y - 0.39, 3.11 + i * 0.073),
                0.216,
                14,
                0.16 if i == 3 else 0.224,
            )
    for y in (-57, -53.4, -51):
        b("iron", (60.67, y, 1.86), (0.16, 0.48, 0.37))
        b("LED", (60.77, y, 1.88), (0.04, 0.42, 0.26))
    for i in range(7):
        x, y = (65.72, -56.1 + 2.63 * i) if i < 5 else (61.8 - (i - 5) * 3.51, -42.91)
        t = 0 if i < 5 else pi / 2

        def bench(k, u, d, z, w, l, h):
            b(
                k,
                (x + u * cos(t) - d * sin(t), y + u * sin(t) + d * cos(t), z),
                (w, l, h),
                t,
            )

        bench("deck", 0, 0, 1.24, 1.44, 0.723, 0.068)
        for s in (-1, 1):
            bench("iron", s * 0.49, 0, 0.841, 0.091, 0.096, 0.73)
            bench("mocha", 0, s * 0.83, 0.698, 1.53, 0.574, 0.422)
            bench("oxblood", 0, s * 0.83, 0.948, 1.56, 0.61, 0.113)
            bench("camel", 0, s * 1.064, 1.23, 1.56, 0.126, 0.71)
            for j in range(8):
                bench("mocha", (j - 3.5) * 0.179, s * 0.998, 1.29, 0.012, 0.012, 0.51)
        a.tube("iron", (x, y, 2.63), (x, y, 4.06), 0.013)
        a.tube("flame", (x, y, 2.46), (x, y, 2.74), 0.241, 24, 0.092)
        a.tube("pinlight amber", (x, y, 2.44), (x, y, 2.47), 0.218, 24)
    for i in range(7):
        b("backlit", (63, -44 - i * 2.91, 4.02), (0.14, 1.92, 0.033))
    for j in range(36):
        b("merbau", (62.81 + j * 0.085, -59.74, 2.23), (0.056, 0.18, 3.48))
    label("HOME OF THE WHOPPER", (64.3, -59.61, 2.74), 0.238, pi, "backlit")
    a.finish()


def lot(label):
    a = Batch("Eighth plaza | lot, stops, service crossing and curb islands")
    b = a.box
    b("street", (32, -45.3, -0.058), (73.08, 47.6, 0.126))
    for y, x, n in [(-27.72, 5, 13), (-42.18, 24.48, 10), (-44.075, -3.96, 9)]:
        for j in range(n + 1):
            xx = x + 2.62 * j
            b("paint", (xx, y, 0.012), (0.092, 4.98, 0.007))
            if j < n:
                b(
                    "cement",
                    (xx + 1.31, y + (-1.63 if y < -35 else 1.63), 0.083),
                    (1.69, 0.192, 0.15),
                )
    for j in range(6):
        b("paint", (20.02 + j * 0.639, -45.91, 0.012), (0.34, 1.54, 0.008))
    for x, y in [
        (3, -27),
        (43, -27),
        (51, -27),
        (61.97, -25.6),
        (18.98, -44.1),
        (24, -42.11),
    ]:
        b("ochre", (x, y, 0.086), (2.021, 4.39, 0.163))
        b("soil", (x, y, 0.149), (1.79, 4.13, 0.11))
        for j in range(42):
            xx = x + 0.669 * sin(7 * j)
            yy = y + 1.73 * cos(j)
            for k in range(7):
                t = k * 2.399 + j
                v = V((xx, yy, 0.18))
                u = V((cos(t), sin(t), 0))
                n = V((-sin(t), cos(t), 0))
                c = v + 0.23 * u + V((0, 0, 0.31 + 0.144 * cos(t)))
                a.add(
                    ["olive", "jade", "grass"][k % 3],
                    [
                        v,
                        c + 0.088 * n,
                        c + 0.37 * u - V((0, 0, 0.153)),
                        c - 0.088 * n,
                        c + V((0, 0, 0.06)),
                    ],
                    [(k, (k + 1) % 4, 4) for k in range(4)],
                )
    for x, y, angle in [(18.84, -42.81, pi), (62.07, -27.08, pi / 2)]:
        a.tube("iron", (x, y, 0.15), (x, y, 1.95), 0.063)
        b("denim", (x, y, 2), (1.46, 0.15, 1.28), angle)
        for text, z, s in [
            ("BURGER", 2.33, 0.174),
            ("KING", 2.15, 0.196),
            ("DRIVE THRU", 1.74, 0.153),
        ]:
            label(
                text,
                (x + 0.092 * sin(angle), y - 0.092 * cos(angle), z),
                s,
                angle,
                "LED",
            )
    a.finish()
