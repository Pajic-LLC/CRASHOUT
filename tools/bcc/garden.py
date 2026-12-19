"""Garden deck at Zara, reconstructed at podium scale from the GMCVB atrium photograph."""

import random
from kit import Batch, V, cos, sin, pi, math
from concourse import DECK, ISLANDS


def build():
    rng = random.Random(1082)
    R = rng.uniform
    a = Batch("East garden | recessed walk, deck and board ends")
    box = a.box
    x0, x1, y0, y1 = DECK
    box("shell", ((x0 + x1) / 2, (y0 + y1) / 2, 5.00), (x1 - x0, y1 - y0, 0.80))
    # Keep boards near-flush with the two gallery walks and independently jointed.
    box("gallery", ((x0 + x1) / 2, (y0 + y1) / 2, 5.405), (x1 - x0, y1 - y0, 0.043))
    box("iron", (153.5, 38.27, 5.428), (39.1, 11.54, 0.008))
    for j in range(250):
        x = 134 + j * 0.156
        y = 32.54
        while y < 43.99:
            end = min(44.0, y + (R(0.9, 4.1) if y == 32.54 else 4.16))
            if 0 < 44 - end < 0.67:
                end = 44.0
            if end - y > 0.02:
                box(
                    rng.choice(["deck", "ipe", "ipe", "merbau"]),
                    (x, (end + y) / 2, 5.439),
                    (0.151, end - y - 0.005, 0.019),
                )
            y = end
    for y in (32.5, 44.04):
        box("silver", (153.5, y, 5.44), (39.1, 0.034, 0.024))
    for j in range(9):
        x = 129.12 + 7.5 * j
        for y in (31.61, 44.96):
            a.tube("cement", (x, y, -0.09), (x, y, 4.61), 0.32, 18)
            a.tube("basalt", (x, y, -0.09), (x, y, 0.31), 0.351, 18)
            box("silver", (x, y, 4.52), (0.89, 0.89, 0.16))
        for y in (33.4, 38.2, 43.0):
            box("carbon", (x, y, 4.599), (0.36, 0.36, 0.032))
            box("backlit", (x, y, 4.574), (0.27, 0.27, 0.025))
    # Framed returns, upper landing around the cafe and the end shop's ceiling.
    box("gallery", (181.13, 38.28, 10.412), (17.98, 14.05, 0.596))
    for j in range(4):
        box("pearl", (172.14, 38.28, 10.02 + j * 0.21), (0.16, 13.9, 0.199))
    for sign in [-1, 1]:
        for j in range(4):
            box(
                "glass",
                (172.19, 38.28 + sign * (3.165 + j * 1.075), 11.261),
                (0.022, 1.064, 1.10),
            )
        box("nickel", (172.19, 38.28 + sign * 4.80, 11.82), (0.045, 4.32, 0.033))
    for y in (31.34, 45.19):
        box("iron", (129.61, y, 5.446), (1.82, 0.14, 0.066))
    for x in (128.77, 190.02):
        for i in range(10):
            box("glass", (x, 31.97 + 1.396 * i, 5.981), (0.02, 1.38, 1.109))
        box("nickel", (x, 38.27, 6.54), (0.056, 13.96, 0.04))
    a.finish()
    a = Batch("Garden | pinnae, rachises and ringed stems")
    up = V((0, 0, 1))

    def palm(p, h):
        off = V((R(-0.48, 0.48), R(-0.48, 0.48), 0))

        def stem(t):
            return p + up * (h * t) + off * t * (1.6 - 0.6 * t)

        for i in range(12):
            t = i / 12
            r = 0.098 - 0.047 * t + 0.015 * cos(7 * t)
            a.tube(
                "bark" if i < 10 else "olive",
                stem(t),
                stem((i + 1) / 12),
                r,
                9,
                r * 0.91,
            )
            a.tube("manganese", stem(t), stem(t + 0.0047), r * 1.03, 9)
        for j in range(11):
            yaw = 2.39996 * j + off.x * 4
            d = V((cos(yaw), sin(yaw), 0))
            side = up.cross(d)
            reach = R(1.42, 2.02) * (1 - j * 0.036)
            rise = 0.61 + j * 0.144
            droop = R(1.23, 1.62) - 0.064 * j

            def spine(t):
                return (
                    stem(1)
                    + reach * d * t
                    + up * (rise * t - droop * t * t + 0.014 * j)
                )

            for k in range(5):
                a.tube(
                    "olive",
                    spine(k / 5),
                    spine((k + 1) / 5),
                    0.023 - k * 0.004,
                    5,
                    0.019 - k * 0.004,
                )
            tone = rng.choice(["canopy", "moss", "jade", "grass", "olive"])
            for k in range(19):
                for s in [-1, 1]:
                    t = 0.12 + (k + R(0, 0.58)) * 0.045
                    origin = spine(t)
                    size = (0.24 + 0.38 * sin(t * pi)) * (1 - 0.33 * t) * R(0.88, 1.09)
                    v = (s * side * (1 - 0.49 * t) + d * (0.22 + 0.58 * t)) * size
                    width = d * 0.027
                    mid = origin + v * 0.47 + up * (size * 0.049)
                    tip = origin + v - up * (R(0.33, 0.64) * size)
                    a.add(
                        tone,
                        [origin, mid - width, mid + up * 0.014, mid + width, tip],
                        [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3)],
                    )

    for idx, (x, y, length, deg) in enumerate(ISLANDS):
        angle = math.radians(deg)
        d = V((cos(angle), sin(angle), 0))
        side = up.cross(d)

        def pt(u, v, h):
            return V((x, y, 5.45 + h)) + d * u + side * v

        a.box("basalt", pt(0, 0, 0.17), (length - 0.19, 1.29, 0.34), angle)
        a.box("soil", pt(0, 0, 0.354), (length - 0.16, 0.784, 0.058), angle)
        for sign in (-1, 1):
            a.box("deck", pt(0, sign * 0.55, 0.316), (length, 0.43, 0.20), angle)
            count = round(length / 0.106)
            for j in range(count):
                a.box(
                    rng.choice(["ipe", "merbau", "deck"]),
                    pt(((j + 0.5) / count - 0.5) * length, sign * 0.565, 0.43),
                    (length / count - 0.004, 0.455, 0.055),
                    angle,
                )
        for j in range(int(length * 16)):
            base = pt(R(-0.48, 0.48) * length, R(-0.37, 0.37), 0.38)
            for k in range(4):
                t = R(0, 2 * pi)
                v = V((cos(t), sin(t), 0))
                e = base + v * R(0.16, 0.41) + up * R(0.064, 0.34)
                m = base.lerp(e, 0.52) + up * 0.105
                w = up.cross(v) * 0.059
                a.add(
                    rng.choice(["moss", "grass", "jade", "olive"]),
                    [base, m - w, m + up * 0.033, m + w, e],
                    [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3)],
                )
        for j in range(3 if idx in (0, 3, 6) else 2):
            palm(
                pt((-0.32, 0.31, 0.02)[j] * length, R(-0.13, 0.13), 0.35), R(2.35, 4.17)
            )
    a.finish()
