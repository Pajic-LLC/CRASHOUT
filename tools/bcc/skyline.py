"""South of 8th. Use the v34 roof perimeter, including the inflected street corners."""

from kit import *
import random
from collections import Counter


def screen(tower):
    # The surveyed roof is already tessellated. Cancel interior edges before
    # projecting the outline to the garage. Avoid the shared wall against SLS.
    edges = Counter()
    for f in tower.data.polygons:
        if "survey roof" not in tower.data.materials[f.material_index].name:
            continue
        points = [
            tuple(
                round(c, 4) for c in (tower.matrix_world @ tower.data.vertices[i].co).xy
            )
            for i in f.vertices
        ]
        for p, q in zip(points, points[1:] + points[:1]):
            edges[tuple(sorted((p, q)))] += 1
    a = Batch("830 Brickell | pivot rails and aluminium flaps")
    up = V((0, 0, 1))
    rng = random.Random(830)
    ntiles = 0
    for (p, q), count in edges.items():
        if count != 1:
            continue
        start = V((*p, 0))
        end = V((*q, 0))
        d = (end - start).normalized()
        outward = d.cross(up)
        if outward.dot((start + end) * 0.5 - V((163, -63, 0))) < 0:
            start, end = end, start
            d = -d
            outward = -outward
        if outward.x < -0.85 and start.x < 153:
            continue
        length = (end - start).length
        angle = math.atan2(d.y, d.x)

        def at(u, v, z):
            return start + d * u + outward * v + up * z

        cols = round(length / 0.392)
        w = length / cols
        a.box("carbon", at(length / 2, 0.236, 18.59), (length, 0.068, 24.75), angle)
        for k in range(9):
            a.box(
                "iron",
                at(length / 2, 0.326, 6.2 + k * 3.09),
                (length, 0.18, 0.078),
                angle,
            )
        for i in range(cols):
            u = (i + 0.5) * w
            if not i % 6:
                a.box("nickel", at(i * w, 0.308, 18.59), (0.047, 0.044, 24.75), angle)
            for j in range(64):
                z = 30.92 - 0.386 * j
                # Still pose of the wind veil. Vary the angle of the normal,
                # keeping the top edge of each flap fixed on the rail.
                theta = (
                    0.19
                    + 0.115 * sin(0.84 * u + 0.67 * z + sin(0.71 * z))
                    + 0.08 * cos(0.43 * u - 0.59 * z)
                    + rng.uniform(-0.051, 0.051)
                )
                front = 0.361 + 0.374 * sin(theta)
                below = z - 0.374 * cos(theta)
                left = u - w * 0.476
                right = u + w * 0.476
                a.quad(
                    "silver",
                    at(left, front, below),
                    at(right, front, below),
                    at(right, 0.361, z),
                    at(left, 0.361, z),
                )
                ntiles += 1
        a.box("nickel", at(length / 2, 0.29, 6.16), (length, 0.38, 0.14), angle)
        a.box("backlit", at(length / 2, 0.305, 6.08), (length, 0.04, 0.03), angle)
        for j in range(1, round(length / 2.45)):
            a.box(
                "iron",
                at(j * length / round(length / 2.45), 0.22, 2.8),
                (0.1, 0.16, 5.7),
                angle,
            )
    assert 15000 < ntiles < 46000, ntiles
    a.finish()["articulated_panels_static"] = ntiles


def terraces(label):
    a = Batch("Brickell Heights and SLS Lux | roof terraces")
    b = a.box
    for x, y, z, width, depth, yaw in [
        (41, -95, 166.6, 30, 23, -0.052),
        (-25, -94, 161, 28, 23, 0.012),
        (113, -48, 189, 33, 21, 0.049),
    ]:

        def pt(u, v, h):
            return (
                x + u * cos(yaw) - v * sin(yaw),
                y + u * sin(yaw) + v * cos(yaw),
                z + h,
            )

        def block(k, u, v, h, w, d, t):
            b(k, pt(u, v, h), (w, d, t), yaw)

        for j in [-1, 1]:
            block("glass", 0, j * depth * 0.5, 0.66, width, 0.022, 1.18)
            block("nickel", 0, j * depth * 0.5, 1.25, width, 0.054, 0.039)
            block("glass", j * width * 0.5, 0, 0.66, 0.022, depth, 1.18)
            block("nickel", j * width * 0.5, 0, 1.25, 0.054, depth, 0.039)
        block("gallery", 0, 0, 0.059, width, depth, 0.115)
        # Mechanical core with vented service door and rooftop screen.
        block("chalk", 0, 4.15, 2.36, width * 0.73, 10.65, 4.68)
        block("iron", 0, -1.19, 1.51, width * 0.64, 0.11, 2.51)
        for j in range(17):
            block("nickel", 0, -1.26, 0.36 + j * 0.138, width * 0.64, 0.12, 0.068)
        for j in range(4):
            block("silver", 5.06 * (j - 1.5), 4.15, 5.16, 4.14, 5.29, 0.9)
            for side in (-1, 1):
                a.tube(
                    "carbon",
                    pt(5.06 * (j - 1.5), 4.15 + side * 1.26, 5.61),
                    pt(5.06 * (j - 1.5), 4.15 + side * 1.26, 5.71),
                    0.996,
                    24,
                )
        block("stone", 0, -6.83, 0.243, 17.81, 4.93, 0.32)
        block("pool", 0, -6.83, 0.409, 17.11, 4.22, 0.033)
        for s in [-1, 1]:
            block("chalk", 0, -6.83 + 2.23 * s, 0.44, 17.54, 0.22, 0.08)
            for i in range(5):
                u = (9.86 + i * 0.93) * s
                block("teak", u, -6.86, 0.29, 0.735, 1.97, 0.19)
                block("awning", u, -6.86, 0.435, 0.71, 1.94, 0.154)
            for v in (-3, 1, 6.2):
                a.tube(
                    "stone",
                    pt(s * (width / 2 - 1.21), v, 0.11),
                    pt(s * (width / 2 - 1.21), v, 0.85),
                    0.61,
                    12,
                    0.78,
                )
                for j in range(13):
                    o = V(pt(s * (width / 2 - 1.21), v, 0.85))
                    d = V((sin(j * 2.4), cos(j * 2.4), 0))
                    a.quad(
                        "olive",
                        o,
                        o + 0.66 * d + V((0.2, 0.02, 0.53)),
                        o + 1.22 * d + V((0, 0, 0.85 + 0.34 * cos(j))),
                        o + 0.66 * d + V((-0.21, -0.05, 0.62)),
                    )
        if z == 189:
            label("SLS LUX", pt(0, -1.24, 3.72), 1.46, yaw, mat="iron")
    a.finish()


def lobby(tower, label):
    """Replace both rows of randomized shops with the 830 office foyer."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(tower.data)
    bm.transform(tower.matrix_world)
    # Each floor contains ten perimeter strips. The slab projection is 22 cm.
    runs = []
    for f in bm.faces:
        if abs(f.calc_center_median().z - 3.02) < 0.012:
            p, q = [v.co.copy() for v in f.verts[:2]]
            p.z = q.z = 0
            runs.append((p, q, f.normal.copy()))
    assert len(runs) == 10
    bmesh.ops.delete(
        bm,
        geom=[f for f in bm.faces if f.calc_center_median().z < 6.7],
        context="FACES",
    )
    bm.transform(tower.matrix_world.inverted())
    bm.to_mesh(tower.data)
    bm.free()
    a = Batch("830 foyer | structural glazing and entrance")
    b = a.box
    # Keep the original section points, with a folded corner post at each seam.
    for p, q, n in runs:
        length = (q - p).length
        d = (q - p).normalized()
        angle = math.atan2(d.y, d.x)

        def at(u, v, z):
            return p + d * u + n * v + V((0, 0, z))

        def block(k, u, v, z, w, t, h):
            b(k, at(u, v, z), (w, t, h), angle)

        count = round(length / 2.25)
        w = length / count
        for j in range(count):
            u = (j + 0.5) * w
            glazed = (n.y > 0.94 and p.y > -40) or n.x > 0.25 and at(u, 0, 0).y > -49
            block("iron", u - w / 2, -0.067, 3.02, 0.082, 0.167, 6.15)
            if glazed:
                a.quad(
                    "vitrine",
                    at(u - w / 2, 0, 0.035),
                    at(u + w / 2, 0, 0.035),
                    at(u + w / 2, 0, 6.12),
                    at(u - w / 2, 0, 6.12),
                )
                block("nickel", u - w / 2, 0.021, 3.05, 0.025, 0.013, 6.1)
            else:
                block("carbon", u, -0.095, 3.025, w - 0.006, 0.17, 6.15)
                for k in range(10):
                    block("iron", u, -0.002, 1.34 + 0.358 * k, w - 0.07, 0.134, 0.214)
        for z in (0.019, 6.12):
            block("nickel", length * 0.5, 0, z, length, 0.11, 0.104)
        block("iron", length / 2, 0, 6.411, length, 0.33, 0.56)
        a.tube("carbon", at(0, -0.1, -0.098), at(0, -0.1, 6.7), 0.261, 10)
        if p.y > -31 and length > 25:
            # Recessed pair of doors, header, threshold and pull handles.
            for side in (-1, 1):
                for offset in (0, 1.18):
                    block(
                        "bronze",
                        length * 0.5 + side * offset,
                        0.064,
                        1.62,
                        0.054,
                        0.094,
                        3.22,
                    )
                pos = length * 0.5 + side * 0.143
                block("nickel", pos, 0.173, 1.36, 0.036, 0.036, 1.53)
                for h in (0.66, 2.06):
                    block("nickel", pos, 0.09, h, 0.036, 0.18, 0.035)
            block("bronze", length * 0.5, 0.048, 3.21, 2.47, 0.12, 0.096)
            block("carbon", length * 0.5, 0.64, 3.52, 7.49, 1.48, 0.14)
            block("underlight", length * 0.5, 1.296, 3.438, 7.12, 0.046, 0.024)
            label(
                "830",
                at(length * 0.5 - 2.56, 0.135, 2.67),
                0.73,
                angle,
                mat="signwhite",
            )
    a.finish()
    a = Batch("830 lobby | Carrara, black slats and reception")
    b = a.box
    b("vein", (166.52, -40.54, -0.066), (29.37, 19.56, 0.123))
    b("carbon", (166.52, -40.54, 6.195), (29.37, 19.56, 0.17))
    for i in range(30):
        b("iron", (152.5 + i * 0.962, -40.55, 6.08), (0.929, 19, 0.056))
        b("LED", (152.975 + i * 0.962, -40.55, 6.056), (0.032, 18.9, 0.053))
    b("iron", (166.52, -49.32, 3.07), (29.3, 0.38, 6.21))
    for i in range(185):
        u = 152.21 + i * 0.155
        b("carbon", (u, -49.06, 3.051), (0.079, 0.224, 6.1))
    for x in [153.37, 159.54, 174.15, 179.42]:
        a.tube("vein", (x, -35.46, -0.02), (x, -35.46, 6.1), 0.426, 24)
        for z in (0.063, 5.984):
            a.tube("bronze", (x, -35.46, z), (x, -35.46, z + 0.093), 0.442, 24)
    b("iron", (166.88, -41.2, 0.106), (7.22, 1.16, 0.21))
    b("underlight", (166.88, -41.2, 0.207), (7.33, 1.17, 0.033))
    b("vein", (166.88, -41.2, 0.642), (7.47, 1.36, 0.836))
    b("nickel", (166.88, -41.2, 1.069), (7.51, 1.41, 0.031))
    for x in (165.22, 168.48):
        b("iron", (x, -41.62, 1.27), (0.061, 0.061, 0.346))
        b("carbon", (x, -41.64, 1.439), (0.627, 0.058, 0.37))
    for x in (157.45, 176.55):
        for side in (-1, 1):
            b("iron", (x + 1.37 * side, -40.54, 0.22), (0.91, 3.76, 0.33))
            for j in range(3):
                b(
                    "oyster",
                    (x + 1.37 * side, -41.76 + j * 1.22, 0.48),
                    (0.96, 1.2, 0.22),
                )
                b(
                    "oyster",
                    (x + 1.79 * side, -41.76 + j * 1.22, 0.75),
                    (0.215, 1.2, 0.58),
                )
        a.tube("bronze", (x, -40.54, 0), (x, -40.54, 0.32), 0.385, 18)
        a.tube("vein", (x, -40.54, 0.32), (x, -40.54, 0.39), 0.688, 32)
    # East wall tapers on the Brickell Plaza frontage.
    for z, k in [(-0.008, "vein"), (6.1, "iron")]:
        a.quad(
            k,
            (180.91, -49.35, z),
            (184.92, -49.35, z),
            (188.38, -33.72, z),
            (180.91, -30.67, z),
        )
    b("iron", (182.96, -49.43, 3.04), (4.24, 0.32, 6.16))
    a.finish()
