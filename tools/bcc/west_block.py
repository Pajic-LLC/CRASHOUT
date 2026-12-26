"""West Block 221. Both fenestration runs share one floor and one interior."""

from math import sin, cos, pi
from kit import V
from mathutils.geometry import tessellate_polygon

# The rear stockroom is inferred. The avenue face is the existing surveyed glazed line.
FLOOR = 5.42


def flagship(a, record, run, sign):
    def b(m, x, y, h, w, d, t, r=0):
        a.box(m, (x, y, FLOOR + h), (w, d, t), r)

    def pipe(m, p, q, r, n=10):
        a.tube(m, V(p) + V((0, 0, FLOOR)), V(q) + V((0, 0, FLOOR)), r, n)

    def fixture(x, y, w, d):
        record["solid_xy"].append([x - w / 2, x + w / 2, y - d / 2, y + d / 2])

    record.update(solid_xy=[], modeled_depth_m=18.5 if run == "West S" else 20.43)

    def symbol(x, y, z, angle, size):
        def pt(u, v, n):
            return (
                x + size * (u * cos(angle) + n * sin(angle)),
                y + size * (u * sin(angle) - n * cos(angle)),
                FLOOR + z + v * size,
            )

        # Curved backlit channel sign. Faceted return along the outline.
        def contour(points):
            loop = []
            for j, p in enumerate(points):
                pre, q, r = (
                    points[j - 1],
                    points[(j + 1) % len(points)],
                    points[(j + 2) % len(points)],
                )
                for i in range(5):
                    t = i / 5
                    loop.append(
                        tuple(
                            0.5
                            * (
                                2 * B
                                + (C - A) * t
                                + (2 * A - 5 * B + 4 * C - D) * t * t
                                + (-A + 3 * B - 3 * C + D) * t**3
                            )
                            for A, B, C, D in zip(pre, p, q, r)
                        )
                    )
            if (
                sum(
                    u * v2 - v * u2
                    for (u, v), (u2, v2) in zip(loop, loop[1:] + loop[:1])
                )
                < 0
            ):
                loop.reverse()
            cap = tessellate_polygon([[V((u, v, 0)) for u, v in loop]])
            for face in cap:
                a.add("backlit", [pt(*loop[i], 0.045) for i in face], [(0, 1, 2)])
            for p, q in zip(loop, loop[1:] + loop[:1]):
                a.quad("porcelain", pt(*p, 0), pt(*q, 0), pt(*q, 0.045), pt(*p, 0.045))

        contour(
            [
                (-0.01, 0.231),
                (-0.183, 0.278),
                (-0.34, 0.229),
                (-0.412, 0.083),
                (-0.406, -0.089),
                (-0.329, -0.262),
                (-0.21, -0.399),
                (-0.116, -0.401),
                (0.005, -0.367),
                (0.164, -0.406),
                (0.253, -0.376),
                (0.342, -0.267),
                (0.397, -0.162),
                (0.324, -0.11),
                (0.281, -0.027),
                (0.294, 0.078),
                (0.365, 0.169),
                (0.27, 0.256),
                (0.158, 0.28),
            ]
        )
        contour(
            [
                (-0.007, 0.287),
                (0.008, 0.398),
                (0.096, 0.495),
                (0.209, 0.537),
                (0.188, 0.423),
                (0.091, 0.317),
            ]
        )

    def elevation(start, end, front):
        x, y, z = start
        X, Y, _ = end
        L = abs(X - x) + abs(Y - y)
        dx, dy = (X - x) / L, (Y - y) / L

        def point(u, h):
            return (x + u * dx, y + u * dy, FLOOR + h)

        def bar(m, u, h, w, d, t):
            b(m, x + u * dx, y + u * dy, h, w if front else d, d if front else w, t)

        for lo, hi in ([(0, L / 2 - 1.68), (L / 2 + 1.68, L)] if front else [(0, L)]):
            n = round((hi - lo) / 2.34)
            for j in range(n):
                s = lo + (hi - lo) * j / n
                e = lo + (hi - lo) * (j + 1) / n
                a.quad(
                    "vitrine",
                    point(s, 0.099),
                    point(e, 0.099),
                    point(e, 3.29),
                    point(s, 3.29),
                )
                bar("nickel", s, 1.69, 0.018, 0.041, 3.21)
                for h in (0.119, 3.265):
                    bar("silver", (s + e) / 2, h, e - s, 0.072, 0.045)
        # Flush satin panel fascia with hairline vertical reveals and a negative joint.
        count = round(L / 2.48)
        for j in range(count):
            bar(
                "silver" if front else "shell",
                (j + 0.5) * L / count,
                3.904,
                L / count - 0.008,
                0.199,
                1.205,
            )
        bar("iron", L / 2, 3.298, L, 0.121, 0.014)
        if front:
            for s in (-1, 1):
                bar("silver", L / 2 + s * 1.68, 1.67, 0.064, 0.098, 3.17)
                for offset in (0.24, 0.63):
                    x1 = x + dx * (L / 2 + s * (1.68 + offset))
                    pipe("nickel", (x1, y + 0.078, 0.744), (x1, y + 0.078, 1.74), 0.017)
                    for h in (0.78, 1.704):
                        pipe("nickel", (x1, y, h), (x1, y + 0.078, h), 0.013)
            symbol(45, 28.879, 3.858, pi, 1.076)

    if run == "West S":
        elevation(record["start"], record["end"], True)
    else:
        import miami_corner

        miami_corner.apple(a, symbol)
    if run == "Miami W":
        record.update(
            portal=[59.57, 21.927, FLOOR],
            approach=[0, -1],
            access="internal",
            entry=[0, 1.03],
        )
        # Avenue gallery returns round the corner, terminating at the Forum.
        b("stone", 53.45, 4.27, 0.038, 20.46, 11.08, 0.118)
        b("shell", 53.45, 4.27, 4.23, 20.46, 11.08, 0.57)
        b("stone", 53.45, -1.183, 2.03, 20.46, 0.15, 4.07)
        b("stone", 43.30, 4.27, 2.03, 0.16, 11.08, 4.07)
        fixture(43.3, 4.27, 0.16, 11.08)
        fixture(53.45, -1.183, 20.46, 0.15)
        for i in range(8):
            b("LED", 53.56, 0.11 + 1.228 * i, 3.831, 19.58, 1.207, 0.042)
        b("iron", 53.67, -1.04, 2.08, 8.1, 0.12, 3.14)
        # A continuous study of overlapping dunes, cut to the dimensions of the video wall.
        for j in range(96):

            def edge(t, i):
                u = t / 96
                wave = sin(5 * u + 0.41 * i) * 0.28 + sin(11 * u + 0.2 * i) * 0.174
                z = 0.56 + i * 0.377 + (wave if i not in (0, 8) else 0)
                return (49.68 + u * 7.98, -0.943, z)

            for i, m in enumerate(
                (
                    "marine",
                    "denim",
                    "sea",
                    "celadon",
                    "chalk",
                    "saffron",
                    "oxblood",
                    "blush",
                )
            ):
                a.quad(
                    m, edge(j, i), edge(j, i + 1), edge(j + 1, i + 1), edge(j + 1, i)
                )
        for j in range(7):
            for i in range(3):
                x, y = 50.3 + 1.12 * j, 1.8 + 1.269 * i
                b("oak", x, y, 0.342, 0.71, 0.68, 0.49)
                b("hide_camel", x, y, 0.596, 0.712, 0.685, 0.051)
                fixture(x, y, 0.71, 0.68)
        for x in (46.15, 60.93):
            for y in (2.13, 6.81):
                pipe("stone", (x, y, 0.1), (x, y, 0.54), 0.607, 24)
                # Slim trunks with secondary leaders and individual folded leaves.
                import random

                rng = random.Random(int(937 * x + 303 * y))
                R = rng.uniform
                top = V((x + R(-0.08, 0.08), y + R(-0.08, 0.08), 1.727))
                a.tube(
                    "bark",
                    (x, y, FLOOR + 0.54),
                    top + V((0, 0, FLOOR)),
                    0.055,
                    12,
                    0.031,
                )
                for i in range(23):
                    t = 2.4 * i
                    r = R(0.52, 0.86) * (1 - 0.022 * i)
                    core = V(
                        (
                            x + r * cos(t),
                            y + r * sin(t),
                            2.01 + i * 0.045 + R(-0.12, 0.12),
                        )
                    )
                    start = top + V((0, 0, R(-0.28, 0.04)))
                    joint = start.lerp(core, 0.53) + V((0.03, -0.026, -0.087))
                    pipe("bark", start, joint, 0.017, 7)
                    pipe("bark", joint, core, 0.011, 6)
                    for k in range(5):
                        tip = core + V((R(-0.33, 0.33), R(-0.33, 0.33), R(-0.13, 0.31)))
                        pipe("bark", core, tip, 0.005, 5)
                        for z in range(19):
                            u = tip + V(
                                (
                                    R(-0.193, 0.193),
                                    R(-0.193, 0.193),
                                    R(-0.176, 0.174) + FLOOR,
                                )
                            )
                            angle = R(0, 2 * pi)
                            e = V((cos(angle), sin(angle), R(-0.97, 0.86))) * R(
                                0.062, 0.12
                            )
                            v = V((-sin(angle), cos(angle), R(-0.22, 0.36))) * 0.039
                            m = rng.choice(
                                ("canopy", "olive", "moss", "canopy shadow", "canopy")
                            )
                            a.add(
                                m,
                                [u - e, u - v, u + e, u + v, u + V((0, 0, 0.016))],
                                [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)],
                            )
                fixture(x, y, 1.22, 1.22)
        return
    # Main hall. Primary aisle and the connection at x=59.57 stay continuous.
    record.update(entry=[0, 1.68])
    b("stone", 44.89, 19.24, 0.038, 37.76, 19.06, 0.118)
    b("shell", 44.89, 19.24, 4.22, 37.76, 19.06, 0.57)
    for j in range(15):
        b("LED", 44.851, 10.429 + 1.223 * j, 3.832, 37.39, 1.204, 0.04)
        b("silver", 44.851, 9.82 + 1.223 * j, 3.805, 37.39, 0.014, 0.032)
    for i in range(25):
        b("grout", 26.06 + 1.51 * i, 19.235, 0.0975, 0.004, 18.98, 0.002)
    for j in range(13):
        b("grout", 44.89, 10.516 + j * 1.51, 0.0975, 37.76, 0.004, 0.002)
    b("stone", 26.1, 19.24, 2, 0.152, 19.056, 4)
    b("stone", 34.7, 9.821, 2, 17.37, 0.187, 4)
    fixture(26.1, 19.24, 0.152, 19.056)
    fixture(34.7, 9.821, 17.37, 0.187)
    for i, title in enumerate(("iPhone", "Watch", "AirPods", "iPad", "Mac")):
        x = 28.17 + 3.225 * i
        b("oak", x, 10.041, 1.779, 3.196, 0.259, 3.36)
        b("shell", x, 10.192, 1.519, 2.862, 0.071, 2.25)
        sign(title, (x, 10.236, 2.949 + FLOOR), 0.193, pi, "iron")
        fixture(x, 10.25, 3.20, 0.58)
        for j in range(4):
            b("oak", x, 10.405, 0.687 + 0.452 * j, 2.912, 0.398, 0.039)
            b("backlit", x, 10.593, 0.671 + 0.452 * j, 2.865, 0.018, 0.011)
            for h in range(12):
                u = x + (h - 5.5) * 0.216
                b(
                    ("blush", "marine", "chalk", "denim", "oyster", "olive")[
                        (h // 2 + i + j) % 6
                    ],
                    u,
                    10.468,
                    0.842 + 0.452 * j,
                    0.143,
                    0.068,
                    0.254,
                )
                b("cotton", u, 10.503, 0.937 + 0.452 * j, 0.116, 0.004, 0.032)
    for i, x in enumerate((29.52, 34.51, 39.503, 50.391, 55.37, 61.52)):
        for j, y in enumerate((13.125, 18.373, 23.73)):
            size = 2.81 if i == 5 else 3.58
            fixture(x, y, size, 1.29)
            b("oak", x, y, 0.962, size, 1.29, 0.082)
            for s in (-1, 1):
                b("oak", x + s * (size / 2 - 0.084), y, 0.51, 0.069, 1.193, 0.84)
                b("iron", x + s * (size / 2 - 0.084), y, 0.145, 0.072, 1.16, 0.061)
            b("nickel", x, y, 1.006, size - 0.162, 0.033, 0.008)
            for k in range(5):
                u = x + (k - 2) * (size - 0.58) / 4
                for s in (-1, 1):
                    v = y + s * 0.367
                    if (i + j) % 3 == 0:
                        b("silver", u, v, 1.022, 0.308, 0.22, 0.013)
                        b("carbon", u, v, 1.031, 0.273, 0.143, 0.005)
                        b("silver", u, v + s * 0.101, 1.128, 0.305, 0.013, 0.204)
                        b(
                            "denim" if k % 2 else "marine",
                            u,
                            v + s * 0.093,
                            1.129,
                            0.29,
                            0.004,
                            0.18,
                        )
                    else:
                        w, h = (0.139, 0.188) if i % 3 == 0 else (0.074, 0.148)
                        b("silver", u, v, 1.052, 0.033, 0.064, 0.09)
                        b("iron", u, v, 1.091, w + 0.009, 0.014, h + 0.01)
                        b(
                            ["marine", "blush", "denim", "celadon", "olive"][k],
                            u,
                            v - s * 0.009,
                            1.093,
                            w,
                            0.004,
                            h,
                        )
                    pipe("oyster", (u, y, 1.014), (u, v, 1.017), 0.0035, 5)
