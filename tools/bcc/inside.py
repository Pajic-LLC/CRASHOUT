"""Public galleries, based on the floor directory and the September 2019 atrium views."""

from kit import *
import bmesh, random


def open_north(original):
    # Carry the north leg through the inherited solid frontage and through the roof.
    ob = original[28]
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform(ob.matrix_world)
    for p, n in [
        ((108, 0, 0), (1, 0, 0)),
        ((134, 0, 0), (1, 0, 0)),
        ((0, 172, 0), (0, 1, 0)),
    ]:
        bmesh.ops.bisect_plane(
            bm,
            geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
            dist=0.0001,
            plane_co=p,
            plane_no=n,
        )

    def cut(p):
        return 108 < p.x < 134 and p.y < 172

    bmesh.ops.delete(
        bm, geom=[f for f in bm.faces if cut(f.calc_center_median())], context="FACES"
    )
    bm.transform(ob.matrix_world.inverted())
    bm.to_mesh(ob.data)
    bm.free()
    for i in (191, 192, 193, 200, 201, 202, 203, 204, 215, 216, 217):
        original[i].location.x += 10.1
        original[i].location.z -= 1.15
    original[190].location.x += 24.9


def build(label, db):
    a = Batch("Paseo | east and north atria, return bridges and bench seating")
    b = a.box
    # Footprint-following fascia. The survey layer is the dimensional control for the upper walkways.
    points = db["landmarks"]["813418715"]
    for p, q in zip(points, points[1:]):
        x, y = p
        u, v = q
        if math.dist(p, q) < 0.035:
            continue
        b(
            "silver",
            ((x + u) / 2, (y + v) / 2, 19.93),
            (math.dist(p, q), 0.17, 0.34),
            math.atan2(v - y, u - x),
        )
    for x, y, width, length in [
        (120.97, 89.73, 26.7, 22.7),
        (76.23, 38.52, 25.4, 23.11),
    ]:
        for z in (5.42, 10.71):
            if y > 80:
                for xx in (111, 130.81):
                    b("shell", (xx, y, z - 0.41), (6.89, length, 0.82))
                    for side in [-1, 1]:
                        if (xx < 120) == (side > 0):
                            continue
                        b(
                            "glass",
                            (xx + side * 3.31, y, z + 0.55),
                            (0.053, length, 1.14),
                        )
                        b(
                            "nickel",
                            (xx + side * 3.31, y, z + 1.124),
                            (0.081, length, 0.054),
                        )
                for yy in [80.5, 98.88]:
                    b("pearl", (121, yy, z - 0.43), (13.48, 3.4, 0.86))
                for xx in (114.39, 127.4):
                    b("glass", (xx, 89.7, z + 0.555), (0.045, 14.98, 1.11))
                    b("nickel", (xx, 89.7, z + 1.13), (0.076, 14.98, 0.051))
            else:
                b("shell", (x, 47.7, z - 0.32), (width, 5.53, 0.64))
                for yy in [45.01, 50.35]:
                    b("glass", (x, yy, z + 0.56), (width, 0.036, 1.12))
                    b("nickel", (x, yy, z + 1.123), (width, 0.054, 0.058))
                for xx in [65.53, 86.92]:
                    b("pearl", (xx, y, z - 0.32), (3.33, 13.7, 0.64))
    # Separate landings, illuminated treads, clear sides and rubber returns.
    for x, y, base, top, sign in [
        (38, 38.2, 5.42, 10.71, 1),
        (55, 38.2, 10.71, 15.97, -1),
        (134, 38.1, 0, 5.42, -1),
        (112, 38.1, 5.42, 10.71, 1),
    ]:
        for lane in (-0.94, 0.94):
            for j in range(38):
                b(
                    "nickel",
                    (
                        x + sign * j * 0.287,
                        y + lane,
                        base + (j + 1) * (top - base) / 38 - 0.093,
                    ),
                    (0.288, 1.62, 0.192),
                )
                b(
                    "ochre",
                    (
                        x + sign * (j * 0.287 - 0.124),
                        y + lane,
                        base + (j + 1) * (top - base) / 38 + 0.008,
                    ),
                    (0.033, 1.57, 0.015),
                )
            for v in (-0.83, 0.83):
                r = y + v + lane
                q = (x, r, base)
                p = (x + sign * 10.88, r, top)
                for h, m, w in [
                    (0.96, "iron", 0.061),
                    (0.14, "backlit", 0.027),
                    (-0.13, "silver", 0.152),
                ]:
                    a.tube(m, V(q) + V((0, 0, h)), V(p) + V((0, 0, h)), w, 9)
                a.quad("glass", q, p, V(p) + V((0, 0, 0.98)), V(q) + V((0, 0, 0.98)))
        b("pearl", (x + sign * 12.34, y, top - 0.276), (3.22, 15.28, 0.56))
        if base:
            b("pearl", (x - 1.45 * sign, y, base - 0.276), (3.19, 15.28, 0.56))
    for y in (29.45, 47.15):
        b("sand", (31.5, y, 15.65), (71, 5.31, 0.64))
    b("pearl", (1.7, 38.3, 15.65), (10.44, 14, 0.64))
    for z in (0, 5.42, 10.71, 15.97):
        for x1, x2 in [(4, 61.5), (90, 187)]:
            if z > 11 and x1 > 80:
                continue
            for y in (28.3, 48.15):
                for j in range(7):
                    b(
                        "teak",
                        ((x1 + x2) * 0.5, y + j * 0.158, z + 4.565),
                        (x2 - x1, 0.152, 0.075),
                    )
                b(
                    "iron",
                    ((x1 + x2) * 0.5, y + 0.564, z + 4.53),
                    (x2 - x1, 0.106, 0.083),
                )
            for x in range(x1, int(x2), 15):
                for y in (30.33, 46.32):
                    b("chalk", (x, y, z + 0.24), (2.81, 0.604, 0.47))
                    for j in range(7):
                        b(
                            "teak",
                            (x, y - 0.275 + j * 0.09, z + 0.49),
                            (2.87, 0.078, 0.063),
                        )
    for y in (31.11, 45.45):
        for x in (17.5, 39, 53, 96, 140, 162, 181):
            b("nickel", (x, y, 5.431), (20.5, 0.105, 0.021))
    for x, y in [(64.3, 35.6), (91.42, 41.7), (117, 51.4)]:
        b("iron", (x, y, 1.33), (0.31, 1.11, 2.66))
        b("bronze", (x + 0.177, y, 1.46), (0.065, 0.95, 1.98))
        for n in range(11):
            b("carbon", (x + 0.215, y, 2.21 - 0.138 * n), (0.035, 0.69, 0.064))
    # Display glazing faces the mall. Model the fixtures and goods on the public side
    # of the sealed shell so the view changes correctly through shop glass.
    material("suede", (0.264, 0.066, 0.033))
    material("porcelain", (0.825, 0.826, 0.818), 0.26)
    material("indigo", (0.014, 0.029, 0.062))
    material("rosé", (0.607, 0.288, 0.216))
    material("taupe", (0.346, 0.219, 0.123))
    rng = random.Random(405)
    for x, y, z, d, title in [
        (59, 49.38, 0, -1, "BOSS"),
        (48, 49.38, 0, -1, "MARC JACOBS"),
        (36, 49.38, 0, -1, "120% LINO"),
        (57, 27.2, 0, 1, "LACOSTE"),
        (40, 27.2, 0, 1, "CASA TUA"),
        (53, 27.2, 5.42, 1, "Apple"),
        (38, 27.2, 5.42, 1, "ALLSAINTS"),
        (45, 49.38, 5.42, -1, "alo"),
        (55.4, 49.38, 10.71, -1, "ADDICT"),
        (37, 27.2, 10.71, 1, "Abercrombie & Fitch"),
        (24, 27.2, 15.97, 1, "CMX CINEMAS"),
        (49, 49.38, 15.97, -1, "MOTEK"),
        (96, 49.38, 0, -1, "BLUE NILE"),
        (101, 27.2, 0, 1, "ACQUA DI PARMA"),
        (143, 27.2, 0, 1, "AGENT PROVOCATEUR"),
        (140, 49.38, 5.42, -1, "PANDORA"),
        (161, 49.38, 5.42, -1, "ZARA"),
        (172, 27.2, 10.71, 1, "ZARA"),
    ]:
        angle = pi if d > 0 else 0
        color = rng.choice(["indigo", "teak", "carbon"])
        b(color, (x, y + d * 0.676, z + 3.88), (8.9, 1.17, 0.88))
        label(title, (x, y + d * 1.28, z + 3.89), 0.56, angle)
        for side in (-1, 1):
            x0 = x + side * 2.85
            b("pearl", (x0, y + d * 0.69, z + 0.119), (3.17, 1.27, 0.24))
            b("glass", (x0, y + d * 1.315, z + 1.847), (3.11, 0.036, 3.285))
            for edge in (-1, 1):
                b(
                    "nickel",
                    (x0 + edge * 1.56, y + d * 1.34, z + 1.84),
                    (0.046, 0.079, 3.3),
                )
            for j in range(3):
                h = 0.42 + j * 0.76
                b("bronze", (x0, y + d * 0.88, z + h), (2.82, 0.54, 0.046))
                b("backlit", (x0, y + d * 0.96, z + h - 0.029), (2.64, 0.056, 0.014))
                for k in range(4):
                    xx = x0 - 0.965 + k * 0.647
                    yy = y + d * 0.862
                    c = rng.choice(["suede", "porcelain", "indigo", "rosé", "taupe"])
                    wh = rng.uniform(0.235, 0.392)
                    if title == "Apple":
                        b("iron", (xx, yy, z + h + 0.17), (0.243, 0.063, 0.317))
                        b(
                            "sea",
                            (xx, yy + d * 0.038, z + h + 0.17),
                            (0.21, 0.012, 0.28),
                        )
                    elif title in ("BLUE NILE", "ACQUA DI PARMA", "PANDORA"):
                        a.tube(
                            c,
                            (xx, yy, z + h + 0.03),
                            (xx, yy, z + h + 0.24),
                            0.091,
                            10,
                            0.077,
                        )
                        a.tube(
                            "bronze",
                            (xx, yy, z + h + 0.24),
                            (xx, yy, z + h + 0.31),
                            0.048,
                        )
                    else:
                        b(
                            c,
                            (xx, yy, z + h + 0.174),
                            (wh, 0.185, 0.281),
                            rng.uniform(-0.18, 0.18),
                        )
                        for n in range(7):

                            def point(j):
                                return (
                                    xx + 0.096 * cos(j * pi / 7),
                                    yy,
                                    z + h + 0.297 + 0.122 * sin(j * pi / 7),
                                )

                            a.tube("bronze", point(n), point(n + 1), 0.011, 4)
    # Northern palm court. Side seating leaves a continuous clear path in the middle.
    for x, side in [(108.18, 1), (133.83, -1)]:
        for z in (0, 5.42, 10.71):
            for j in range(5):
                y = 108.2 + 13.16 * j
                b("teak", (x + side * 0.33, y, z + 3.94), (0.67, 9.8, 0.93))
                for h in range(7):
                    b(
                        "bronze",
                        (x + side * 0.675, y, z + 3.56 + h * 0.124),
                        (0.045, 9.8, 0.016),
                    )
                b("backlit", (x + side * 0.54, y, z + 3.46), (0.12, 9.77, 0.034))
                if z == 0:
                    for k in (-1, 1):
                        b(
                            "bronze",
                            (x + side * 0.47, y + 3.22 * k, 1.64),
                            (0.79, 0.13, 3.45),
                        )
                        b(
                            "glass",
                            (x + side * 0.85, y + 2.24 * k, 1.7),
                            (0.041, 1.85, 3.28),
                        )
                        for m in range(4):
                            b(
                                "teak",
                                (x + side * 0.5, y + 2.24 * k, 0.36 + m * 0.61),
                                (0.61, 1.79, 0.062),
                            )
                            for l in range(3):
                                a.tube(
                                    rng.choice(
                                        ["suede", "taupe", "porcelain", "indigo"]
                                    ),
                                    (
                                        x + side * 0.51,
                                        y + 2.24 * k + 0.51 * (l - 1),
                                        0.39 + m * 0.61,
                                    ),
                                    (
                                        x + side * 0.51,
                                        y + 2.24 * k + 0.51 * (l - 1),
                                        0.72 + m * 0.61,
                                    ),
                                    0.153,
                                    10,
                                    0.077,
                                )
        for j, y in enumerate([110, 125, 140, 155, 165]):
            xx = x + side * 8
            for h, r, k in [
                (0, 1.76, "iron"),
                (0.11, 1.69, "shell"),
                (0.43, 1.73, "teak"),
                (0.49, 1.13, "soil"),
            ]:
                a.tube(
                    k, (xx, y, h), (xx, y, h + (0.34 if k == "shell" else 0.115)), r, 28
                )
            for n in range(34):
                ang = n * 2 * pi / 34
                d = V((cos(ang), sin(ang), 0))
                p = V((xx, y, 0.59)) + d * 0.91
                a.quad(
                    "grass",
                    p,
                    p + d * 0.33 + V((0, 0, 0.42)),
                    p + d * 0.53 + V((0, 0, 0.54)),
                    p + d * 0.31 + V((0.13, 0.053, 0.32)),
                )
            for yy in (y - 3.7, y + 3.7):
                a.tube("iron", (xx, yy, 0), (xx, yy, 0.81), 0.066)
                a.tube("teak", (xx, yy, 0.79), (xx, yy, 0.86), 0.54, 20)
                for s in [-1, 1]:
                    a.tube(
                        "bronze",
                        (xx + s * 0.88, yy, 0),
                        (xx + s * 0.88, yy, 0.45),
                        0.082,
                    )
                    a.tube(
                        "sand",
                        (xx + s * 0.88, yy, 0.445),
                        (xx + s * 0.88, yy, 0.52),
                        0.269,
                        14,
                    )
                    b("teak", (xx + s * 1.12, yy, 0.66), (0.058, 0.443, 0.36))
        for z in (5.42, 10.71):
            for yy in (116, 133, 151, 165):
                b("carbon", (x + 3.85 * side, yy, z + 0.19), (0.61, 6, 0.39))
                for n in range(54):
                    p = V((x + 3.85 * side, yy + rng.uniform(-2.9, 2.9), z + 0.38))
                    tip = p + V(
                        (side * rng.uniform(0.43, 0.7), 0, -rng.uniform(0.29, 1.32))
                    )
                    mid = p + V((side * 0.42, 0, 0.21))
                    a.quad(
                        rng.choice(["jade", "olive", "grass"]),
                        p,
                        mid + V((0, 0.12, 0)),
                        tip,
                        mid - V((0, 0.12, 0)),
                    )
    for y, z in [(115, 5.42), (150, 10.71)]:
        b("sand", (121, y, z - 0.28), (18.1, 3.51, 0.56))
        for s in [-1, 1]:
            b("glass", (121, y + s * 1.71, z + 0.57), (17.8, 0.043, 1.14))
            b("nickel", (121, y + s * 1.71, z + 1.14), (17.8, 0.074, 0.063))
            b("backlit", (121, y + s * 1.75, z - 0.4), (17.8, 0.048, 0.045))
    # Anchor stores at the two gallery ends.
    for x, y, z, angle, title in [
        (0, 38, 8, pi / 2, "Saks Fifth Avenue"),
        (121, 171.7, 9, 0, "H&M"),
        (121, 171.7, 17, 0, "PUTTSHACK"),
    ]:
        b("carbon", (x, y, z), (17, 0.37, 3.28), angle)
        label(title, (x + 0.22 * sin(angle), y - 0.22 * cos(angle), z), 1.42, angle)
    for x, y, z in [(103, 47, 7.9), (139, 31, 7.9), (24, 46, 7.9)]:
        b("iron", (x, y, z), (4.7, 0.14, 0.631))
        label("SHOPS     /     DINING", (x, y - 0.089, z), 0.229)
    a.finish()
