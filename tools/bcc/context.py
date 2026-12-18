"""Mapped surrounding elevations and guideway, then street furniture at the two crossings."""

import json, math, random
from kit import *
from mathutils import geometry


def build(db):
    rng = random.Random(402)
    R = rng.uniform
    material("flint", (0.19, 0.22, 0.25), 0.49, 0.24)
    material("moss", (0.052, 0.102, 0.025))
    material("canopy", (0.035, 0.129, 0.014))
    material("lemon", (0.142, 0.289, 0.035))
    material("canopy shadow", (0.016, 0.051, 0.009))
    material("sea", (0.035, 0.175, 0.204), 0.18, 0.4)
    material("tarmac", (0.064, 0.064, 0.065), 0.85)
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
        count = max(2, round(h / (3.28 if h > 90 else 3.98)))
        step = h / count
        bal = any(
            k in name
            for k in (
                "River",
                "Tower",
                "Plaza",
                "Residences",
                "Mint",
                "Wind",
                "Ivy",
                "Camden",
                "1050",
            )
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
            n = max(1, round(w / (4.85 if h > 30 else 2.9)))
            pane = w / n
            for j in range(count):
                bottom = j * step
                sep = step * (0.13 if bal else 0.21)
                plane("shell" if bal else "flint", 0, 0.018, bottom, w, sep)
                for k in range(n):
                    plane("room", pane * k, 0, bottom + sep, pane, step - sep)
                if bal:
                    a.quad(
                        "shell",
                        at(0, 0, bottom),
                        at(0, 1.06, bottom),
                        at(w, 1.06, bottom),
                        at(w, 0, bottom),
                    )
                    plane("chalk", 0, 1.06, bottom, w, 0.183)
                    plane("sea", 0, 1.05, bottom + 0.183, w, 0.81)
                    plane("nickel", 0, 1.05, bottom + 0.994, w, 0.057)
            for k in range(n):
                plane(
                    "shell" if k % 4 == 0 else "iron",
                    pane * k,
                    0.051,
                    0,
                    0.184 if k % 4 == 0 else 0.075,
                    h,
                )
            a.box("shell", at(0.5 * w, 0, h + 0.19), (w, 0.32, 0.42), ang)
            if h < 20:
                a.box("iron", at(0.5 * w, 0.47, 3.47), (w, 1.15, 0.25), ang)
                for k in range(n):
                    a.box("bronze", at(pane * k, 0.21, 1.73), (0.17, 0.46, 3.45), ang)
        obj = a.finish()
        obj["osm_way"] = i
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
                    loc(length / 2, 0, -0.127),
                    (length + 0.2, 3.47 * r["lanes"] + 0.58, 0.166),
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
            for n in range(5):
                pt = core + V((R(-0.13, 0.13), R(-0.13, 0.13), R(-0.094, 0.094))) * h
                a.tube("bark", core, pt, 0.016, 4, 0.009)
                for k in range((48 if 79 < y < 100 else 25) if h > 6 else 15):
                    q = pt + V((R(-0.55, 0.55), R(-0.55, 0.55), R(-0.42, 0.42)))
                    c = R(0, 2 * pi)
                    size = R(0.095, 0.251)
                    e = V((cos(c), sin(c), R(-0.82, 0.82))) * size
                    u = V((-sin(c), cos(c), R(-0.35, 0.38))) * size * 0.61
                    col = rng.choice(
                        ["lemon", "canopy", "canopy", "moss"]
                        if q.z > core.z
                        else ["canopy", "moss", "canopy shadow"]
                    )
                    a.quad(col, q - e, q + u, q + e, q - u)

    for x in [68.7, 83.4]:
        for y in [27.4, 46.95, 61.7, 76.4, 103, 119, 131, 145]:
            tree(x + R(-0.4, 0.4), y, R(6.31, 9.08))
    for y in (82.9, 97.1):
        for x in (89.42, 104.27, 117, 135, 154, 171, 183):
            tree(x, y, R(6.1, 9.8))
    for x in (62, 98, 118, 133, 156, 173):
        for y in (-5.8, -25.5):
            tree(x, y, R(6.6, 9.2))
    for y in (31.31, 43.86):
        for x in (62.4, 46.5, 35, 22, 11, -6, 93.3, 110, 127, 140):
            tree(x, y, R(4.3, 6.13))
    for x in (67, 84):
        for y in (92, 137, 155, 176, 192):
            tree(x, y, R(6, 8))
    a.finish()
    a = Batch("Approach | planters, travelling trunks and street hardware")
    for x, y in [
        (64, 38),
        (91.3, 38.1),
        (44, 37.6),
        (33, 38),
        (114, 38.2),
        (128, 38.74),
    ]:
        a.box("shell", (x, y, 0.29), (5.43, 2.17, 0.54), 0.28)
        a.box("soil", (x, y, 0.56), (5.17, 1.99, 0.023), 0.28)
        for j in range(32):
            q = V((x + R(-2, 2), y + R(-0.49, 0.49), 0.58))
            for k in range(15):
                t = R(0, 6.28)
                l = R(0.26, 0.98)
                end = q + V((l * cos(t), l * sin(t), R(0.15, 1.18)))
                u = V((-sin(t), cos(t), 0)) * 0.089
                m = q.lerp(end, 0.57) + V((0, 0, 0.26))
                a.quad(
                    rng.choice(["grass", "lime", "jade", "olive"]), q, m - u, end, m + u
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
