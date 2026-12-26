"""South Miami Avenue west facade. Principal references are October 2026 road panoramas."""

from math import sin, cos, pi
from kit import Batch, material, V

X = 63.716
CORNER = -1.267
BREAK = 11.94
GATE = 5.85


def palette_init():
    material("satin porcelain", (0.80, 0.789, 0.731), 0.43, 0.065)
    material("oxide", (0.325, 0.147, 0.121), 0.67)
    material("oxide light", (0.359, 0.173, 0.146), 0.71)
    material("oxide shade", (0.28, 0.117, 0.103), 0.68)
    material("anodized", (0.419, 0.461, 0.5), 0.38, 0.56)
    material("anodized light", (0.543, 0.566, 0.591), 0.38, 0.56)
    material("anodized shade", (0.337, 0.37, 0.41), 0.41, 0.54)
    material("shadow gap", (0.018, 0.028, 0.034), 0.28, 0.21)
    material("smoke", (0.056, 0.084, 0.084), 0.15, 0.25)


def envelope(label):
    a = Batch("Eighth | continuous rainscreen, corner reveal and pin letters")
    b = a.box
    # Deep corner window behind independently cantilevered silver courses.
    b("smoke", (62.69, -2.177, 15.98), (3.8, 0.09, 11.98))
    b("smoke", (64.18, 11.76, 15.98), (0.104, 27.63, 11.98))
    for z in (10.16, 14.83, 15.45, 20.73, 21.41):
        b("shadow gap", (64.255, 12.65, z), (0.16, 29.29, 0.082))
        b("shadow gap", (41.26, -2.406, z), (46, 0.14, 0.088))
    for j in range(8):
        b("anodized", (64.302, -1.88 + j * 0.742, 12.43), (0.08, 0.034, 4.59))
    for y in (-1.94, 2.96):
        b("anodized", (64.28, y, 15.95), (0.165, 0.125, 11.84))
    # The eaves project beyond the return, leaving the top of the Apple wall in shadow.
    b("iron", (61.85, 12.15, 10.078), (5.32, 28.7, 0.303))
    b("shell", (61.82, 12, 9.932), (5.29, 28.46, 0.1))
    b("iron", (42.19, -1.49, 10.104), (44.65, 1.97, 0.29))
    for side in (0, 1):

        def pos(u, d, z):
            return (64.475 + d, u, z) if side else (u, -2.703 - d, z)

        def strip(k, u, d, z, w, t, h):
            b(k, pos(u, d, z), (t, w, h) if side else (w, t, h))

        for row, (z0, z1, count) in enumerate(
            [
                (10.11, 14.64, 11),
                (15.57, 21.54, 14),
                (22.12, 26.51, 10),
                (27.18, 31.27, 10),
            ]
        ):
            first, last = (
                (3.08 if row == 0 else -1.38, 26.74)
                if side
                else (18.52, 64.63 if row == 0 else 62.54)
            )
            columns = round((last - first) / 4.32)
            w = (last - first) / columns
            strip(
                "shadow gap",
                (first + last) / 2,
                -0.136,
                (z0 + z1) / 2,
                last - first,
                0.121,
                z1 - z0,
            )
            for j in range(columns):
                u = first + (j + 0.5) * w
                for i in range(count):
                    step = (z1 - z0) / count
                    k = (
                        "anodized",
                        "anodized",
                        "anodized light",
                        "anodized",
                        "anodized shade",
                        "anodized",
                        "anodized light",
                    )[(i + 3 * j + 2 * row) % 7]
                    strip(
                        k,
                        u,
                        0.023 * (j % 3),
                        z0 + step * (i + 0.5),
                        w - 0.018,
                        0.17,
                        step - 0.016,
                    )
                strip("anodized shade", u, -0.301, z0 + 0.032, w - 0.012, 0.79, 0.073)
            for u in (first, last):
                strip("anodized", u, -0.325, (z0 + z1) / 2, 0.083, 0.849, z1 - z0)
        # The letters read as rows of separate cylinders, including from below.
        rows = {
            "B": "11110 10001 10001 11110 10001 10001 11110",
            "R": "11110 10001 10001 11110 10100 10010 10001",
            "I": "1 1 1 1 1 1 1",
            "C": "01111 10000 10000 10000 10000 10000 01111",
            "K": "10001 10010 10100 11000 10100 10010 10001",
            "E": "1111 1000 1000 1111 1000 1000 1111",
            "L": "1000 1000 1000 1000 1000 1000 1111",
            "T": "11111 00100 00100 00100 00100 00100 00100",
            "Y": "10001 10001 01010 00100 00100 00100 00100",
            "N": "10001 11001 11001 10101 10011 10011 10001",
        }
        words = "BRICKELL" if side else "BRICKELL CITY CENTRE"
        pitch = 0.385 if not side else 0.486
        cursor = 2.8 if side else 19.48
        for ch in words:
            if ch == " ":
                cursor += pitch * 2
                continue
            for i, line in enumerate(rows[ch].split()):
                for j, bit in enumerate(line):
                    if bit == "0":
                        continue
                    u = cursor + j * pitch
                    z = 20.084 - i * 0.49
                    a.tube("iron", pos(u, 0.07, z), pos(u, 0.7, z), 0.151, 12)
                    a.tube("silver", pos(u, 0.699, z), pos(u, 0.725, z), 0.153, 12)
            cursor += (len(line) + 1.73) * pitch
    a.finish()
    a = Batch("Eighth | flag plinth and three finial poles")
    b = a.box
    b("cement", (66.86, -2.069, 0.388), (0.945, 4.976, 0.704), -0.29)
    for j in range(3):
        y = -3.89 + j * 1.83
        x = 66.3 + 0.54 * j
        for z, Z, r, k in (
            (0.71, 8.94, 0.048, "silver"),
            (0.735, 0.849, 0.166, "nickel"),
            (0.856, 1.031, 0.081, "silver"),
            (8.92, 9.082, 0.08, "nickel"),
        ):
            a.tube(k, (x, y, z), (x, y, Z), r, 16)
        for col in range(12):
            for row in range(26):

                def cloth(c, r):
                    u, v = c / 12, r / 26
                    return (
                        x
                        + 0.079
                        + u * (0.49 + 0.33 * v)
                        + 0.142 * sin(9 * u + 2 * v + j) * v,
                        y + 0.029 + u * 0.397 + 0.117 * sin(5 * v + 8 * u + j) * u,
                        8.81 - 2.29 * v - 0.274 * u + 0.075 * sin(8 * u + 2 * v),
                    )

                k = "chalk" if row % 4 < 2 else "lacquer"
                if j == 0 and col < 6 and row < 12:
                    k = "marine"
                if j == 1:
                    k = (
                        "lacquer"
                        if min(abs(col - row * 0.46), abs(11 - col - row * 0.46)) < 1.2
                        else "chalk"
                    )
                if j == 2:
                    k = "iron" if row not in (13, 14) else "chalk"
                v = [
                    cloth(col, row),
                    cloth(col + 1, row),
                    cloth(col + 1, row + 1),
                    cloth(col, row + 1),
                ]
                a.add(k, v, [(0, 1, 2, 3), (3, 2, 1, 0)])
    a.finish()


def apple(a, symbol):
    # Nine full-height porcelain panels. Continuous return facing Eighth.
    b = a.box
    b(
        "shadow gap",
        (63.565, (CORNER + BREAK) / 2, 7.674),
        (0.11, BREAK - CORNER, 4.594),
    )
    for j in range(9):
        d = (BREAK - CORNER) / 9
        b(
            "satin porcelain",
            (63.675, CORNER + (j + 0.5) * d, 7.669),
            (0.104, d - 0.009, 4.406),
        )
    for j in range(4):
        b(
            "satin porcelain",
            (63.001 - 1.43 * j, CORNER - 0.014, 7.669),
            (1.421, 0.118, 4.406),
        )
    b("smoke", (57.364, CORNER - 0.027, 7.669), (1.27, 0.101, 4.5))
    symbol(63.743, 5.816, 2.344, pi / 2, 1.686)
    # The single picture window exposes the pale truss and a ceiling reveal.
    for j in range(7):
        l = BREAK + (26.887 - BREAK) * j / 7
        r = BREAK + (26.887 - BREAK) * (j + 1) / 7
        a.quad("vitrine", (X, l, 5.646), (X, r, 5.646), (X, r, 9.682), (X, l, 9.682))
        b("iron", (X, l, 7.65), (0.051, 0.014, 4.068))
    for z in (5.55, 9.781):
        b("satin porcelain", (X - 0.141, 19.414, z), (0.336, 14.96, 0.195))

    def diagonal(u, z, U, Z):
        n = V((0, -(Z - z), U - u)).normalized() * 0.259
        verts = [
            V((x, y, h)) + s * n
            for y, h in ((u, z), (U, Z))
            for x, s in ((62.948, 1), (63.399, 1), (63.399, -1), (62.948, -1))
        ]
        faces = [
            (0, 1, 2, 3),
            (7, 6, 5, 4),
            (0, 4, 5, 1),
            (1, 5, 6, 2),
            (2, 6, 7, 3),
            (3, 7, 4, 0),
        ]
        a.add("chalk", verts, faces)

    diagonal(12.6, 9.65, 16.36, 5.68)
    diagonal(22.48, 9.67, 18.12, 5.68)
    b("chalk", (63.175, 17.26, 7.63), (0.476, 0.49, 4.14))
    b("chalk", (63.08, 19.42, 9.532), (1.24, 14.958, 0.22))


def street(a, record, sign, first):
    b = a.box
    start, end = record["start"][1], record["end"][1]

    # Retain apparel, walls and light coves of the two fitted bays. The threshold is shared.
    def plane(y, Y, z, Z):
        a.quad("vitrine", (X, y, z), (X, Y, z), (X, Y, Z), (X, y, Z))

    def band(m, y, Y, z, Z, x=X + 0.003, d=0.125):
        b(m, (x, (y + Y) / 2, (z + Z) / 2), (d, Y - y, Z - z))

    def tile(y, Y, z, Z, n):
        for j in range(n):
            pitch = (Y - y) / n
            band(
                ("oxide", "oxide light", "oxide", "oxide shade", "oxide")[(j + 1) % 5],
                y + j * pitch + 0.005,
                y + (j + 1) * pitch - 0.005,
                z,
                Z,
            )

    def fixed(y, Y, n):
        band("iron", y, Y, 0.026, 0.38)
        for i in range(n):
            lo = y + (Y - y) * i / n
            hi = y + (Y - y) * (i + 1) / n
            plane(lo, hi, 0.38, 3.181)
            band("iron", lo, lo + 0.029, 0.38, 3.181, X, 0.071)
            band("iron", lo, hi, 3.152, 3.234)

    band("smoke", start, end, 5.114, 5.47)
    band("iron", start, end, 5.32, 5.411)
    # Rose concrete band, panel joints and recessed glazed entrance.
    if first:
        record["entry"] = [0, 1.363]
        tile(start, end, 3.227, 5.134, 9)
        band("oxide", start, -0.23, 0.313, 3.23)
        fixed(-0.23, GATE - 1.363, 3)
        fixed(GATE + 1.363, end, 3)
        for s in (-1, 1):
            y = GATE + 1.363 * s
            b("oxide", (63.28, y, 1.661), (1.09, 0.117, 3.14))
            b("iron", (62.759, y, 1.571), (0.094, 0.079, 2.951))
            b("nickel", (62.828, y - s * 0.111, 1.281), (0.048, 0.046, 1.167))
        b("oak", (63.24, GATE, 3.153), (1.102, 2.706, 0.121))
        b("stone", (63.335, GATE, 0.058), (1.098, 2.709, 0.082))
        sign(
            "lululemon",
            (63.81, GATE + 0.274, 3.801),
            0.644,
            pi / 2,
            "LED",
            "Arial Bold",
            1.01,
        )
        a.tube(
            "lacquer",
            (63.78, GATE - 1.678, 3.806),
            (63.854, GATE - 1.678, 3.806),
            0.304,
            36,
        )
        sign("Ω", (63.862, GATE - 1.678, 3.78), 0.472, pi / 2, "LED", "Georgia")
        for k in range(4):
            x = 63.736 - 1.454 * (k + 0.5)
            for l in range(2):
                b(
                    "oxide light" if k == 1 else "oxide",
                    (x, CORNER - 0.022, 1.528 + l * 2.41),
                    (1.447, 0.154, 2.397),
                )
        b("basalt", (60.826, CORNER - 0.03, 0.158), (5.816, 0.13, 0.316))
        b("smoke", (60.826, CORNER - 0.051, 5.269), (5.816, 0.116, 0.321))
        b("smoke", (56.9, CORNER - 0.082, 4.988), (2.002, 0.12, 9.94))
        a.tube(
            "lacquer",
            (61.19, CORNER - 0.105, 2.351),
            (61.19, CORNER - 0.219, 2.351),
            0.573,
            36,
        )
        sign("Ω", (61.19, CORNER - 0.225, 2.294), 0.889, 0, "LED", "Georgia")
    else:
        record.update(
            portal=[X, GATE, 0], approach=[-1, 0], access="shared", entry=[0, 1.363]
        )
        tile(start, 20.37, 3.227, 5.134, 5)
        fixed(start, 19.19, 4)
        band("oxide", 19.19, 20.37, 0.285, 3.24)
        fixed(20.37, end - 0.862, 3)
        band("smoke", 20.37, end - 0.862, 3.201, 5.13)
        band("oxide light", end - 0.862, end, 0.292, 5.125)
        for k in range(28):
            b("oak", (62.783, 16.32 + 0.096 * k, 1.791), (0.161, 0.037, 2.954))
        for k in range(13):
            b(
                "oak",
                (61.08, 13.41 + 0.246 * k, 0.409 + 0.184 * k),
                (1.81, 0.249, 0.185),
            )
            b(
                "nickel",
                (61.98, 13.41 + 0.246 * k, 1.024 + 0.184 * k),
                (0.026, 0.036, 1.141),
            )
    b("stone", (63.184, (start + end) / 2, 0.047), (1.134, end - start, 0.095))
    b("carbon", (63.17, (start + end) / 2, 3.309), (1.13, end - start, 0.159))
