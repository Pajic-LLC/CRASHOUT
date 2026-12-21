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
                    if xx == 114.39 and z == 5.42:
                        # MAC level-two portal faces the west walkway.
                        for lo, hi in [(82.21, 88.1), (91.49, 97.19)]:
                            b(
                                "glass",
                                (xx, (lo + hi) / 2, z + 0.555),
                                (0.045, hi - lo, 1.11),
                            )
                            b(
                                "nickel",
                                (xx, (lo + hi) / 2, z + 1.13),
                                (0.076, hi - lo, 0.051),
                            )
                        continue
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
        (113.8, 38.1, 0, 5.42, -1),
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
        b("gallery", (x + sign * 12.34, y, top - 0.276), (3.22, 15.28, 0.56))
        if base:
            b("gallery", (x - 1.45 * sign, y, base - 0.276), (3.19, 15.28, 0.56))
    for y in (29.45, 47.15):
        b("sand", (31.5, y, 15.65), (71, 5.31, 0.64))
    b("pearl", (1.7, 38.3, 15.65), (10.44, 14, 0.64))
    for z in (0, 5.42, 10.71, 15.97):
        for x1, x2 in [(4, 56.5), (90, 120 if not z else 187)]:
            if z > 11 and x1 > 80:
                continue
            for x in range(x1, int(x2), 15):
                if x > 120 and z == 5.42:
                    continue
                for y in ((30.33,) if x % 2 else (46.32,)):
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
    for x, y in [(91.42, 41.7), (117, 51.4)]:
        b("iron", (x, y, 1.33), (0.31, 1.11, 2.66))
        b("bronze", (x + 0.177, y, 1.46), (0.065, 0.95, 1.98))
        for n in range(11):
            b("carbon", (x + 0.215, y, 2.21 - 0.138 * n), (0.035, 0.69, 0.064))
    # Northern palm court.
    rng = random.Random(405)
    for x, side in [(108.18, 1), (133.83, -1)]:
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
            # A curved, folded leaf with a raised central rib. Vary the growth
            # directions and tip heights instead of repeating a planar radial fan.
            for n in range(362):
                ang = rng.uniform(0, 2 * pi)
                d = V((cos(ang), sin(ang), 0))
                p = V((xx, y, 0.593)) + d * rng.uniform(0.21, 1.04)
                ang += rng.uniform(-1.27, 1.27)
                d = V((cos(ang), sin(ang), 0))
                tangent = V((-d.y, d.x, 0)) * rng.uniform(0.021, 0.061)
                h = rng.uniform(0.24, 0.77)
                length = rng.uniform(0.148, 0.46)

                def blade(t):
                    return (
                        p
                        + d * length * t
                        + V((0, 0, h * (1.58 * t - 0.87 * t * t * t)))
                    )

                u, v = blade(0.38), blade(0.71)
                rib = V((0, 0, 0.015))
                a.add(
                    rng.choice(["grass", "canopy", "olive", "moss", "lemon", "jade"]),
                    [
                        p,
                        u - tangent,
                        u + rib,
                        u + tangent,
                        v - tangent * 0.88,
                        v + rib,
                        v + tangent * 0.88,
                        blade(1),
                    ],
                    [
                        (0, 1, 2),
                        (0, 2, 3),
                        (1, 4, 5, 2),
                        (2, 5, 6, 3),
                        (4, 7, 5),
                        (5, 7, 6),
                    ],
                )
            for yy in (y - 3.7, y + 3.7):
                # Trumpet base, edge band, profiled timber slats and tubular chair backs.
                for h, r, top, r2 in [
                    (0, 0.287, 0.035, 0.275),
                    (0.035, 0.24, 0.12, 0.049),
                    (0.12, 0.049, 0.72, 0.049),
                    (0.72, 0.049, 0.752, 0.247),
                ]:
                    a.tube("iron", (xx, yy, h), (xx, yy, top), r, 18, r2)
                a.tube("bronze", (xx, yy, 0.754), (xx, yy, 0.804), 0.487, 32)
                for i in range(-5, 6):
                    b(
                        "deck",
                        (xx + i * 0.086, yy, 0.818),
                        (
                            0.082,
                            2 * math.sqrt(0.486**2 - (abs(i) * 0.086 + 0.028) ** 2),
                            0.031,
                        ),
                    )
                for s in [-1, 1]:

                    def c(u, v, h):
                        return (xx + s * (0.889 + u), yy + v, h)

                    for i in [-1, 1]:
                        for j in [-1, 1]:
                            a.tube(
                                "nickel",
                                c(i * 0.223, j * 0.208, 0.01),
                                c(i * 0.155, j * 0.158, 0.419),
                                0.013,
                                7,
                                0.021,
                            )
                    a.tube("deck", c(0, 0, 0.399), c(0, 0, 0.438), 0.234, 20)
                    a.tube("oyster", c(0, 0, 0.439), c(0, 0, 0.478), 0.226, 20, 0.211)
                    for j in range(11):
                        t = (j / 10 - 0.5) * 2.65

                        def back(t, h):
                            return c(
                                (0.218 + 0.09 * (h - 0.415)) * cos(t), 0.233 * sin(t), h
                            )

                        a.tube("teak", back(t, 0.416), back(t, 0.815), 0.014, 6)
                        if j:
                            a.tube(
                                "deck", back(t - 0.265, 0.815), back(t, 0.815), 0.025, 8
                            )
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
    a.finish()


def setbacks(original):
    """Recess legacy backing to leave room for the new avenue shop windows.
    The original shell and deep silver fascia return above the transition."""
    for i in (6, 7, 165, 166, 167, 177, 178):
        o = original[i]
        mesh = bmesh.new()
        mesh.from_mesh(o.data)
        mesh.transform(o.matrix_world)
        high = 4.57 if i == 167 else 10.03
        for z in (high, high + 0.61):
            bmesh.ops.bisect_plane(
                mesh,
                geom=list(mesh.verts) + list(mesh.edges) + list(mesh.faces),
                dist=0.0001,
                plane_co=(0, 0, z),
                plane_no=(0, 0, 1),
            )
        east = i in (7, 165, 178)
        for v in mesh.verts:
            x, y, z = v.co
            blend = max(0, min(1, (high + 0.61 - z) / 0.61))
            lateral = max(0, min(1, (95 - x) / 5.62 if east else (x - 58) / 5.61))
            v.co.x += blend * lateral * (2.17 if east else -2.031)
        mesh.transform(o.matrix_world.inverted())
        mesh.to_mesh(o.data)
        mesh.free()
