"""Window-stage set dressing for the Cycles panorama bake, dimensions in metres."""

from math import cos, sin, pi


def furnish(k, a, r, pendant, plant, seat):
    b, t = a.box, a.tube

    def panel(m, x, y, z, w, h):
        b(m, (x, y, z), (w, 0.027, h))

    def counter(m, x, y, w, h=0.91):
        b("ink", (x, y, 0.07), (w - 0.13, 0.43, 0.14))
        b(m, (x, y, h / 2 + 0.03), (w, 0.51, h - 0.09))
        b("white", (x, y, h), (w + 0.022, 0.53, 0.055))
        b("lamp", (x, y - 0.261, h - 0.052), (w, 0.018, 0.016))

    if k == 19:
        # Light maple trestles, screen easels, phone stands and an accessory grid.
        for x in [-0.97, 0, 0.97]:
            panel("wood", x, 2.35, 1.47, 0.958, 2.92)
            for j in range(5):
                for i in range(5):
                    u, z = x + (i - 2) * 0.16, 0.83 + j * 0.314
                    panel("white", u, 2.298, z, 0.134, 0.229)
                    panel(
                        r.choice(["ink", "sage", "wine", "pink", "sky"]),
                        u,
                        2.274,
                        z,
                        0.078,
                        0.142,
                    )
                    panel("ink", u - 0.027, 2.251, z + 0.05, 0.018, 0.025)
        for y in (1.13, -1.35):
            b("wood", (0, y, 0.77), (2.39, 0.714, 0.083))
            for s in [-1, 1]:
                b("wood", (s * 1.12, y, 0.38), (0.088, 0.69, 0.76))
            for i in range(-2, 3):
                x = 0.45 * i
                t("mirror", (x, y, 0.8), (x, y, 1.02), 0.036)
                panel("ink", x, y, 1.095, 0.366, 0.246)
                panel(
                    ["sky", "ocean", "sage", "wine", "pink"][i],
                    x,
                    y - 0.02,
                    1.10,
                    0.346,
                    0.216,
                )
                b("white", (x, y - 0.19, 0.824), (0.258, 0.13, 0.012))
        b("panel", (0, 0, 2.975), (2.38, 3.93, 0.024))
    elif k == 23:
        for s in (-1, 1):
            panel("mirror", s * 1.15, 2.23, 1.47, 0.555, 2.72)
            t("ink", (s * 0.874, 1.75, 0), (s * 0.874, 1.75, 2.42), 0.022)
        t("ink", (-0.89, 1.75, 2.41), (0.89, 1.75, 2.41), 0.023)
        for j in range(18):
            x = -0.76 + j * 0.09
            color = ["linen", "ink", "opal", "nut", "white", "rug"][j // 3]
            t("gold", (x, 1.75, 2.42), (x, 1.75, 2.24), 0.009)
            for s in [-1, 1]:
                t(
                    color,
                    (x, 1.75, 2.24),
                    (x + 0.02, 1.75 + s * 0.246, 2.135),
                    0.058,
                    10,
                    0.043,
                )
                t(
                    color,
                    (x, 1.75 + s * 0.217, 2.122),
                    (x + 0.037, 1.75 + s * 0.27, 1.61),
                    0.056,
                    10,
                    0.041,
                )
            b(color, (x, 1.75, 1.816), (0.084, 0.403, 0.714), 0.022 * j)
        counter("opal", -0.38, 0.89, 1.41, 0.52)
        for j in range(3):
            for i in range(4):
                b(
                    ["linen", "white", "ink"][j],
                    (-0.83 + 0.433 * j, 0.88, 0.58 + 0.053 * i),
                    (0.383, 0.31, 0.055),
                    r.uniform(-0.02, 0.02),
                )
        plant(1, 1.05)
    elif k == 24:
        for j in range(47):
            panel("nut", j * 0.064 - 1.47, 2.32, 1.5, 0.056, 3.0)
        for x in [-0.91, 0, 0.91]:
            panel("ink", x, 2.23, 2.17, 0.855, 0.751)
            for j in range(8):
                panel(
                    "linen", x, 2.208, 1.929 + 0.07 * j, r.uniform(0.342, 0.68), 0.019
                )
            pendant(x, 1.03, 2.26)
        counter("nut", 0, 1.34, 2.94)
        for i in range(35):
            panel("wood", i * 0.084 - 1.427, 1.069, 0.494, 0.044, 0.721)
        b("mirror", (-0.38, 1.29, 1.17), (0.883, 0.354, 0.464))
        panel("ink", -0.38, 1.105, 1.146, 0.817, 0.256)
        for i in range(5):
            x = -0.71 + i * 0.155
            t("white", (x, 1.21, 1.401), (x, 1.21, 1.514), 0.041, 16, 0.056)
        for x in (0.36, 0.59, 0.82, 1.05):
            t("gold", (x, 1.34, 0.936), (x, 1.34, 1.29), 0.092, 12)
            t("ink", (x, 1.34, 1.29), (x, 1.34, 1.42), 0.096, 12, 0.039)
    elif k == 27:
        for j in range(37):
            panel("wine", j * 0.082 - 1.47, 2.33, 1.5, 0.073, 3)
        for x, m in [(-0.94, "ocean"), (0, "wine"), (0.94, "sage")]:
            panel("ink", x, 2.21, 1.71, 0.872, 1.416)
            panel("lamp", x, 2.18, 1.71, 0.78, 1.321)
            panel(m, x, 2.162, 1.71, 0.736, 1.268)
            for i in range(7):
                panel("gold", x, 2.144, 1.23 + i * 0.137, 0.68 - 0.074 * i, 0.051)
        counter("ink", 0, 1.02, 2.63)
        for x in (-0.72, 0.72):
            panel("ink", x, 1.01, 1.145, 0.352, 0.439)
            panel("sky", x, 0.989, 1.145, 0.315, 0.376)
    else:
        for i in range(3):
            x = (i - 1) * 0.988
            panel("ink" if k == 25 else "nut", x, 2.29, 1.5, 0.978, 3)
            for j in range(5):
                z = 0.438 + j * 0.456
                b("opal", (x, 2.11, z), (0.944, 0.351, 0.03))
                b("lamp", (x, 1.946, z - 0.023), (0.94, 0.023, 0.022))
                count = {13: 2, 17: 4, 25: 9, 26: 4}[k]
                for n in range(count):
                    u = x + (0.88 / count) * (n + 0.5 - count / 2)
                    m = r.choice(["wine", "ink", "sage", "pink", "gold", "wood"])
                    if k == 26:
                        for d in [-1, 1]:
                            xx = u + 0.036 * d
                            t(
                                "ink",
                                (xx, 2.04, z + 0.083),
                                (xx, 2.056, z + 0.083),
                                0.033,
                                16,
                            )
                            t(m, (xx, 2.043, z + 0.089), (xx, 2.197, z + 0.072), 0.005)
                        panel(m, u, 2.04, z + 0.087, 0.092, 0.007)
                    elif k == 25:
                        h = 0.115 + 0.055 * (j % 3)
                        t(m, (u, 2.075, z), (u, 2.075, z + h), 0.035, 12)
                        t("mirror", (u, 2.075, z + h), (u, 2.075, z + h + 0.049), 0.031)
                    elif k == 13:
                        b(m, (u, 2.097, z + 0.128), (0.311, 0.162, 0.222))
                        panel("gold", u, 2.006, z + 0.146, 0.042, 0.04)
                        for q in range(10):

                            def handle(i):
                                return (
                                    u + 0.096 * cos(i * pi / 10),
                                    2.064,
                                    z + 0.221 + 0.123 * sin(i * pi / 10),
                                )

                            t(m, handle(q), handle(q + 1), 0.012)
                    else:
                        b("linen", (u, 2.087, z + 0.108), (0.163, 0.148, 0.192))
                        panel(m, u, 2.002, z + 0.108, 0.036, 0.194)
                        t(
                            "gold",
                            (u, 1.976, z + 0.125),
                            (u, 2.015, z + 0.125),
                            0.041,
                            20,
                        )
                        t("ink", (u, 1.972, z + 0.125), (u, 1.98, z + 0.125), 0.035, 20)
        counter("ink" if k == 25 else "opal", -0.27, 1, 1.84)
        if k == 17:
            seat(0.945, 1.28)
        for x in [-0.86, 0.86]:
            pendant(x, 1.11, 2.51)
