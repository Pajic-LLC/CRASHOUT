"""Mapped surrounding elevations and guideway, then street furniture at the two crossings."""

import json, math, random
from kit import *
from mathutils import geometry


def build(db, label):
    rng = random.Random(402)
    R = rng.uniform
    material("flint", (0.19, 0.22, 0.25), 0.49, 0.24)
    material("moss", (0.052, 0.102, 0.025))
    material("canopy", (0.035, 0.129, 0.014))
    material("lemon", (0.142, 0.289, 0.035))
    material("canopy shadow", (0.016, 0.051, 0.009))
    material("sea", (0.035, 0.175, 0.204), 0.18, 0.4)
    material("tarmac", (0.064, 0.064, 0.065), 0.85)
    material("azure", (0.063, 0.143, 0.205), 0.19, 0.38)
    material("manganese", (0.13, 0.113, 0.081), 0.32, 0.54)
    material("ceramic", (0.597, 0.62, 0.63), 0.39)
    material("screen", (0.634, 0.054, 0.033), 0.42, 0.25)
    for rec in db["buildings"]:
        h = rec["height"]
        i = rec["way"]
        name = rec["name"] or "Miami"
        a = Batch(f"{name} | OSM {i}")
        pts = [V((x, y, h)) for x, y in rec["pts"][:-1]]
        for face in geometry.tessellate_polygon([pts]):
            (
                a.add("flint", pts, [face])
                if len(pts) < 5
                else a.add("flint", [pts[j] for j in face], [(0, 1, 2)])
            )
        office = rec["use"] == "commercial" or i in (919062007, 483321588)
        bal = rec["use"] in ("apartments", "residential") or i in (300204846, 296968437)
        count = rec["levels"] or max(2, round(h / (3.21 if bal else 3.83)))
        if i == 436110281:
            count = 3
        if i == 435378384:
            count = 2
        step = h / count
        parapet = "silver" if office else "chalk"
        band = {
            300486578: "azure",
            919062007: "carbon",
            300193839: "stone",
            300463901: "nickel",
            299469143: "manganese",
            475530378: "chalk",
            296968437: "sea",
            995059089: "azure",
        }.get(i, "shell" if bal else "flint")
        if i == 300221115:
            # 500 Brickell. Fit an annular canopy to the shared podium perimeter.
            center = sum(pts, V((0, 0, 0))) / len(pts)

            def rim(p, z):
                v = p - center
                return (p.x, p.y, z), (
                    center.x + v.x * 11.76 / v.length,
                    center.y + v.y * 11.76 / v.length,
                    z,
                )

            for p, q in zip(pts, pts[1:] + pts[:1]):
                for j in range(24):
                    x, y = p.lerp(q, j / 24), p.lerp(q, (j + 1) / 24)
                    p0, r0 = rim(x, 127.74)
                    p1, r1 = rim(y, 127.74)
                    p2, r2 = rim(y, 130.13)
                    p3, r3 = rim(x, 130.13)
                    a.quad("ceramic", p0, p1, p2, p3)
                    a.quad("chalk", p3, p2, r2, r3)
                    a.quad("shell", p1, p0, r0, r1)
                    a.quad("chalk", r1, r0, r3, r2)
            a.tube("chalk", center, center + V((0, 0, 0.21)), 11.87, 72)
            a.tube(
                "pool", center + V((0, 0, 0.21)), center + V((0, 0, 0.223)), 10.89, 72
            )
        for p, q in zip(pts, pts[1:] + pts[:1]):
            delta = q - p
            w = delta.length
            if w < 0.03:
                continue
            ang = math.atan2(delta.y, delta.x)
            d = delta.normalized()
            normal = V((d.y, -d.x, 0))

            def at(u, v, z):
                pt = p + d * u + normal * v
                return (pt.x, pt.y, z)

            def plane(k, u, v, z, w, h):
                a.quad(
                    k,
                    at(u, v, z),
                    at(u + w, v, z),
                    at(u + w, v, z + h),
                    at(u, v, z + h),
                )

            if w < 1.2:
                plane("shell", 0, 0, -0.18, w, h + 0.18)
                continue
            n = max(1, round(w / (2.01 if office else 3.21 if bal else 3.05)))
            if i == 300221115 and w > 24:
                # Grated podium screens. Keep the discs flush with each edge.
                plane("chalk", 0, 0, 0, w, h)
                for row in range(7):
                    for col in range(7):
                        u, z = (col + 0.5) * w / 7, (row + 0.5) * h / 7
                        r = min(w, h) / 17
                        a.tube("iron", at(u, 0.01, z), at(u, 0.046, z), r, 20)
                        for slit in range(-5, 6):
                            half = r * math.sqrt(1 - (slit / 6) ** 2)
                            plane(
                                ["screen", "azure", "silver"][(row + col * 2) % 3],
                                u - half,
                                0.056,
                                z + slit * r / 6,
                                2 * half,
                                0.139,
                            )
                continue
            pane = w / n
            if i in (435378384, 436110281):
                village = i == 436110281
                # Recessed arcade behind piers, projecting shade, perforated timber screens.
                band = "chalk" if village else "basalt"
                a.box("paving", at(w / 2, 1.91, -0.036), (w, 4, 0.164), ang)
                a.box("stone", at(w / 2, 0.781, 4.024), (w, 1.93, 0.384), ang)
                a.box("iron", at(w / 2, 1.76, 4.17), (w, 0.083, 0.114), ang)
                if w > 6:
                    for k in range(n):
                        u = (k + 0.5) * pane
                        a.box(
                            "shell",
                            at(k * pane + 0.117, 0.95, 1.943),
                            (0.338, 0.453, 3.89),
                            ang,
                        )
                        a.box(
                            "basalt",
                            at(k * pane + 0.117, 0.95, 0.35),
                            (0.426, 0.54, 0.71),
                            ang,
                        )
                        a.box(
                            "backlit", at(u, 1.396, 3.805), (0.188, 0.186, 0.023), ang
                        )
                        if village:
                            for t in range(13):
                                a.box(
                                    "teak",
                                    at(k * pane + (t + 0.5) * pane / 13, 0.237, 5.108),
                                    (0.103, 0.401, 2.05),
                                    ang + 0.21,
                                )
                            a.box(
                                "stone", at(u, 0.06, h - 1.19), (pane, 0.31, 2.39), ang
                            )
                            a.box(
                                "iron", at(u, 0.48, h - 0.29), (pane, 0.98, 0.14), ang
                            )
                        else:
                            a.box("chalk", at(u, 0.16, 9.41), (pane, 0.35, 8.13), ang)
                            if k % 2 == 0:
                                a.box(
                                    "basalt",
                                    at(u, 0.35, 8.13),
                                    (pane * 0.83, 0.09, 1.83),
                                    ang,
                                )
                                for t in range(5):
                                    a.box(
                                        "silver",
                                        at(u, 0.417, 7.45 + 0.307 * t),
                                        (pane * 0.825, 0.13, 0.051),
                                        ang,
                                    )
                    if (village and normal.y > 0.98 and w > 25) or (
                        not village and normal.y < -0.98 and w > 9
                    ):
                        a.box(
                            "iron",
                            at(w / 2, 0.49, 4.903),
                            (17 if village else 8, 0.385, 1.481),
                            ang,
                        )
                        label(
                            "MARY BRICKELL VILLAGE" if village else "FRAME ART",
                            at(w / 2, 0.703, 4.879),
                            0.89,
                            ang,
                            "LED",
                        )
            for j in range(count):
                bottom = j * step
                sep = step * (0.13 if bal else 0.21)
                plane(band, 0, 0.018, bottom, w, sep)
                if office:
                    plane("silver", 0, 0.023, bottom + sep - 0.061, w, 0.079)
                    if i == 300486578 or i == 300463901:
                        plane("nickel", 0, 0.025, bottom + 0.112, w, 0.083)
                if bal and j % 5 == 2 and w > 7:
                    for pos in range(1, n, 3):
                        a.quad(
                            "basalt",
                            at(pane * pos, 0, bottom),
                            at(pane * pos, 0.95, bottom),
                            at(pane * pos, 0.95, bottom + step),
                            at(pane * pos, 0, bottom + step),
                        )
                for k in range(n):
                    plane(
                        "room" if step - sep < 6.4 else "azure",
                        pane * k,
                        0,
                        bottom + sep,
                        pane,
                        step - sep,
                    )
                if bal:
                    a.quad(
                        "shell",
                        at(0, 0, bottom),
                        at(0, 1.06, bottom),
                        at(w, 1.06, bottom),
                        at(w, 0, bottom),
                    )
                    plane("chalk", 0, 1.06, bottom, w, 0.183)
                    plane(
                        (
                            "glass"
                            if j < 7
                            or i in (300211766, 300211767, 995059089, 465518927)
                            else "sea"
                        ),
                        0,
                        1.05,
                        bottom + 0.183,
                        w,
                        0.81,
                    )
                    if w > 6:
                        for pos in range(1, n):
                            plane(
                                "nickel", pane * pos, 1.062, bottom + 0.184, 0.048, 0.81
                            )
                    plane("nickel", 0, 1.05, bottom + 0.994, w, 0.057)
            # Separate reveal, structural sill, entry framing and cover caps at street scale.
            if w > 2.5:
                for k in range(n):
                    u = pane * (k + 0.5)
                    a.box(
                        "basalt", at(u, 0.089, 0.137), (pane - 0.012, 0.176, 0.29), ang
                    )
                    a.box(
                        "silver",
                        at(u, 0.108, step * 0.772),
                        (pane - 0.015, 0.135, 0.067),
                        ang,
                    )
                    a.box(
                        "nickel",
                        at(u, 0.067, step * 0.453),
                        (0.052, 0.124, step * 0.63),
                        ang,
                    )
                    a.box(
                        "iron",
                        at(u, 0.127, step - 0.082),
                        (pane - 0.018, 0.237, 0.141),
                        ang,
                    )
                    if k % 4 == 0:
                        a.box(
                            "cement",
                            at(k * pane + 0.084, 0.153, step * 0.49),
                            (0.203, 0.306, step * 0.98),
                            ang,
                        )
                        a.box(
                            "basalt",
                            at(k * pane + 0.084, 0.168, 0.233),
                            (0.221, 0.34, 0.474),
                            ang,
                        )
            for k in range(n):
                plane(
                    "shell" if k % 4 == 0 else "iron",
                    pane * k,
                    0.051,
                    0,
                    0.184 if k % 4 == 0 else 0.075,
                    h,
                )
            if office and w > 10:
                for j in range(0, n, 5):
                    a.box("nickel", at(pane * j, 0.112, h / 2), (0.109, 0.397, h), ang)
            a.box(parapet, at(0.5 * w, 0, h + 0.19), (w, 0.32, 0.42), ang)
            if h < 20:
                a.box("iron", at(0.5 * w, 0.47, 3.47), (w, 1.15, 0.25), ang)
                for k in range(n):
                    a.box("bronze", at(pane * k, 0.21, 1.73), (0.17, 0.46, 3.45), ang)
        obj = a.finish()
        obj["osm_way"] = i
        obj["use_office"] = office
        obj["storeys"] = count
    a = Batch("Downtown | mapped streets and elevated guideways")
    a.box("grout", (30, 85, -0.39), (1320, 1450, 0.47))
    for r in db["links"]:
        rail = r["rail"]
        for p, q in zip(r["pts"], r["pts"][1:]):
            x, y = p
            if abs(x) > 540 or y > 600 or y < -359:
                continue
            length = math.dist(p, q)
            if length < 0.16:
                continue
            t = math.atan2(q[1] - y, q[0] - x)

            def loc(u, v, h):
                return (x + u * cos(t) - v * sin(t), y + u * sin(t) + v * cos(t), h)

            if rail:
                z = 8.15 if r["name"] == "Metromover" else 11.6
                a.box("shell", loc(length / 2, 0, z), (length + 0.08, 3.5, 1.13), t)
                for side in (-1, 1):
                    a.box(
                        "iron",
                        loc(length / 2, side * 0.91, z + 0.62),
                        (length, 0.16, 0.18),
                        t,
                    )
                    a.box(
                        "silver",
                        loc(length / 2, side * 1.71, z + 0.78),
                        (length, 0.16, 0.49),
                        t,
                    )
                if length > 8:
                    for j in range(math.ceil(length / 27)):
                        u = (j + 0.5) * length / math.ceil(length / 27)
                        a.tube("shell", loc(u, 0, -0.21), loc(u, 0, z - 0.44), 0.62, 12)
                        a.box("shell", loc(u, 0, z - 0.91), (2.72, 3.32, 0.78), t)
            else:
                a.box(
                    "tarmac",
                    loc(length / 2, 0, -0.064),
                    (length + 0.2, 3.47 * r["lanes"] + 0.58, 0.166),
                    t,
                )
                # Centre the markings on the road's own mapped tangent. Leave intersections clear.
                if length > 10:
                    for lane in range(1, r["lanes"]):
                        for j in range(int((length - 4) / 8)):
                            a.box(
                                "paint",
                                loc(
                                    4.2 + 8 * j,
                                    (lane - r["lanes"] * 0.5) * 3.47,
                                    0.021,
                                ),
                                (2.92, 0.105, 0.003),
                                t,
                            )
                for side in (-1, 1):
                    a.box(
                        "shell",
                        loc(length / 2, side * (1.73 * r["lanes"] + 0.4), -0.036),
                        (length, 0.242, 0.18),
                        t,
                    )
    a.finish()
    # Dense, irregular tree crowns. Branching tapers, leaf tips turn away from each cluster.
    material("bark", (0.088, 0.057, 0.038))
    a = Batch("Avenue | gumbo limbo street planting and low bromeliads")

    def tree(x, y, h, z=0):
        trunk = V((x, y, z))
        top = trunk + V((R(-0.23, 0.23), R(-0.23, 0.23), h * 0.47))
        a.tube("bark", trunk, top, h * 0.021, 10, h * 0.013)
        for j in range(12):
            ang = j * 2.4
            r = R(0.09, 0.284) * h
            core = top + V((r * cos(ang), r * sin(ang), h * R(0.09, 0.38)))
            knee = top.lerp(core, 0.55) - V((0, 0, R(0.18, 0.6)))
            a.tube("bark", top, knee, 0.067, 5, 0.04)
            a.tube("bark", knee, core, 0.047, 5, 0.018)
            for n in range(7):
                pt = core + V((R(-0.13, 0.13), R(-0.13, 0.13), R(-0.094, 0.094))) * h
                a.tube("bark", core, pt, 0.016, 4, 0.009)
                for k in range((48 if 79 < y < 100 else 25) if h > 6 else 15):
                    q = pt + V((R(-0.55, 0.55), R(-0.55, 0.55), R(-0.42, 0.42)))
                    c = R(0, 2 * pi)
                    size = R(0.08, 0.181)
                    e = V((cos(c), sin(c), R(-0.82, 0.82))) * size
                    u = V((-sin(c), cos(c), R(-0.35, 0.38))) * size * 0.61
                    col = rng.choice(
                        ["lemon", "canopy", "canopy", "moss"]
                        if q.z > core.z
                        else ["canopy", "moss", "canopy shadow"]
                    )
                    a.add(
                        col,
                        [
                            q - e,
                            q + u * 0.73,
                            q + e,
                            q - u * 0.73,
                            q + V((0, 0, size * 0.196)),
                        ],
                        [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)],
                    )

    for x in (4, 12, 21, 31, 41):
        tree(x, -155.64, R(4.8, 6))
    for y in (43, 54, 65, 76):
        tree(-80.32, y, R(4.8, 6))
    for x in [68.7, 83.4]:
        for y in [27.4, 46.95, 61.7, 76.4, 103, 119, 131, 145]:
            tree(x + R(-0.4, 0.4), y, R(6.31, 9.08))
    for y in (82.9, 97.1):
        for x in (89.42, 104.27, 117, 135, 154, 171, 183):
            tree(x, y, R(6.1, 9.8))
    for x in (62, 98, 118, 133, 156, 173):
        for y in (-5.8, -25.5):
            if x == 62 and y == -5.8:
                continue
            tree(x, y, R(6.6, 9.2))
    for y in (32.24, 44.62):
        for x in (32.81, 14.37, 98.7):
            tree(x, y, R(4.3, 6.13))
    for x in (67, 84):
        for y in (92, 137, 155, 176, 192):
            tree(x, y, R(6, 8))
    for x, h in [(3, 7.42), (43, 8.32), (51, 6.63)]:
        tree(x, -27, h)
    a.finish()
    a = Batch("Approach | planters, travelling trunks and street hardware")
    for x, y in [
        (63.14, 37.64),
        (91.3, 38.1),
        (44, 37.6),
        (33, 38),
    ]:
        # Angled stone return on the west entry bed.
        corners = [(-2.77, -0.76), (1.71, -1.02), (2.71, 0.23), (-1.72, 1.01)]

        def at(u, v, z):
            return V((x + u * 0.94 - v * 0.34, y + u * 0.34 + v * 0.94, z))

        def lip(u, v):
            return 0.49 + 0.05 * u + 0.104 * v

        soil = [at(u, v, 0.37) for u, v in corners]
        a.quad("soil", *soil)
        for (u, v), (m, n) in zip(corners, corners[1:] + corners[:1]):
            a.quad(
                "stone",
                at(u, v, 0.019),
                at(m, n, 0.019),
                at(m, n, lip(m, n)),
                at(u, v, lip(u, v)),
            )
            a.quad(
                "vein",
                at(u, v, lip(u, v)),
                at(m, n, lip(m, n)),
                at(m * 0.93, n * 0.88, lip(m, n)),
                at(u * 0.93, v * 0.88, lip(u, v)),
            )
        for j in range(165):
            q = at(R(-1.87, 1.89), R(-0.53, 0.53), 0.365)
            h = R(0.24, 0.48) if j > 9 else R(0.74, 1.26)
            for k in range(10):
                t = R(0, 2 * pi)
                f = R(0.71, 1.18)
                side = V((-sin(t), cos(t), 0)) * R(0.031, 0.083)
                out = V((cos(t), sin(t), 0)) * R(0.16, 0.55)
                nodes = [q]
                for step in [0.32, 0.66]:
                    pt = q + out * step + V((0, 0, h * f * math.sin(step * 2.13)))
                    nodes.extend([pt - side, pt + V((0, 0, 0.021)), pt + side])
                nodes.append(q + out + V((0, 0, h * f * 0.76)))
                a.add(
                    rng.choice(["grass", "olive", "jade", "lemon", "canopy"]),
                    nodes,
                    [
                        (0, 1, 2),
                        (0, 2, 3),
                        (1, 4, 5, 2),
                        (2, 5, 6, 3),
                        (4, 7, 5),
                        (5, 7, 6),
                    ],
                )
    for x, y in [(66, 28), (86, 28), (65, 45), (86, 45), (55, 42), (59, 33)]:
        a.box("iron", (x, y, 0.26), (0.61, 2.68, 0.41))
        for j in range(7):
            a.box("teak", (x - 0.28 + 0.093 * j, y, 0.49), (0.078, 2.76, 0.068))
    for x in (68.62, 83.4):
        for y in (72.48, 121.2, 153):
            a.tube("iron", (x, y, 0), (x, y, 6.71), 0.14, 9)
            a.box("iron", (x + (2 if x < 76 else -2), y, 6.6), (4.2, 0.26, 0.34))
            a.box(
                "backlit", (x + (3.2 if x < 76 else -3.2), y, 6.41), (1.65, 0.24, 0.073)
            )
    # The second signal is visible through the first crossing.
    for x in (69.14, 83.6):
        a.tube("carbon", (x, 80.21, 0), (x, 80.21, 7.04), 0.19, 12)
    for h in (5.44, 6.56):
        a.box("carbon", (76.36, 80.21, h), (14.7, 0.26, 0.2))
    for x in (72.4, 76.12, 79.82):
        a.box("iron", (x, 80.12, 5.98), (1.53, 0.31, 0.81))
        a.tube("red", (x - 0.4, 79.9, 5.98), (x - 0.4, 79.86, 5.98), 0.164, 13)
    a.finish()
