"""Add the public concourses, street planting and infrastructure to the v34 source."""

import sys, random, math
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from kit import *

out = Path(sys.argv[-1])
import inside, json

db = json.loads((out.parent / "survey.json").read_text())
sc = bpy.context.scene
original = list(sc.objects)
assert len(original) == 225 and "Mapped shell" in original[0].name
rng = random.Random(781)
R = rng.uniform
# Discard massing studies, the review plane and the disconnected strip behind the original truss.
for i, o in enumerate(original):
    if (
        60 <= i < 133
        or i in (137, 138, 24, 25, 26, 31, 35, 160, 205, 206, 207, 208, 209, 189)
        or i in (179, 214, 218, 219)
        or o.hide_render
    ):
        bpy.data.objects.remove(o, do_unlink=True)
    else:
        o["checkpoint"] = i
inside.open_north(original)
inside.setbacks(original)
for i, name in {
    133: "EAST Miami",
    134: "Solitair",
    135: "Solitair podium",
    136: "830 Brickell",
    27: "West offices",
    28: "North podium",
    29: "Reach",
}.items():
    original[i].name = "BCC | " + name
for k, c in dict(
    chalk=(0.71, 0.704, 0.65),
    shell=(0.54, 0.52, 0.46),
    soil=(0.063, 0.044, 0.026),
    iron=(0.022, 0.026, 0.028),
    teak=(0.28, 0.121, 0.047),
    carbon=(0.042, 0.05, 0.059),
    jade=(0.012, 0.118, 0.056),
    grass=(0.085, 0.235, 0.037),
    lime=(0.217, 0.353, 0.063),
    olive=(0.103, 0.175, 0.044),
    ochre=(0.81, 0.46, 0.04),
    sign=(0.011, 0.163, 0.098),
    paint=(0.75, 0.745, 0.67),
    grout=(0.18, 0.173, 0.16),
    street=(0.10, 0.10, 0.11),
    sand=(0.397, 0.37, 0.322),
    paving=(0.346, 0.34, 0.324),
    pearl=(0.453, 0.429, 0.39),
).items():
    material(k, c, 0.73)
material("nickel", (0.45, 0.48, 0.5), 0.27, 0.78)
material("silver", (0.608, 0.634, 0.64), 0.32, 0.56)
material("bronze", (0.52, 0.303, 0.134), 0.25, 0.71)
material("glass", (0.65, 0.845, 0.891), 0.085, 0, 0, 0.94)
material("backlit", (1, 0.81, 0.52), 0.31, 0, 3.1)
material("LED", (1, 0.96, 0.86), 0.35, 0, 2.2)
material("green", (0.04, 1, 0.43), emit=4)
material("red", (1, 0.01, 0.003), emit=4)
material("room", (0.089, 0.181, 0.228), 0.115, 0.68)
material("awning", (0.91, 0.88, 0.76), 0.48)
material("ipe", (0.21, 0.11, 0.065))
material("merbau", (0.29, 0.15, 0.083))
import finish

for k in finish.SURFACES:
    if k not in palette:
        material(k, (0.79, 0.78, 0.77))

for name in (
    "asphalt_02-Diffuse.jpg",
    "asphalt_02-nor_gl.jpg",
    "asphalt_02-Rough.jpg",
    "white_plaster_02-Diffuse.jpg",
    "white_plaster_02-nor_gl.jpg",
    "white_plaster_02-Rough.jpg",
):
    im = bpy.data.images[name]
    (out.parent / "maps" / name).write_bytes(im.packed_file.data)


def label(string, p, h, angle=0, mat="LED", width=None):
    f = bpy.data.curves.new("Lettering", "FONT")
    f.body = string
    f.align_x = "CENTER"
    f.align_y = "CENTER"
    f.size = h
    f.space_character = 1.13
    f.extrude = 0.009
    f.resolution_u = 4
    f.materials.append(palette[mat])
    o = bpy.data.objects.new(string, f)
    sc.collection.objects.link(o)
    o.location = p
    o.rotation_euler = (pi / 2, 0, angle)
    if width:
        bpy.context.view_layer.update()
        o.scale.x = width / max(o.dimensions.x, 0.001)
    return o


# The Miami Avenue approach. Keep the west podium gap at the avenue to the west.
a = Batch("Street | slab joints, curb cuts and striping")
b = a.box
b("paving", (51, 39, -0.264), (427, 393, 0.38))
for x, y, w, d in [
    (76, 19.5, 11, 58),
    (76, 67, 11, 38),
    (76, -67.9, 11, 96.2),
    (76, 90, 231, 10.6),
    (76, 105, 11, 20.4),
    (76, -14.6, 237, 11),
]:
    b("street", (x, y, -0.0885 + (0 if y == 105 else R(0, 0.00045))), (w, d, 0.081))
for x0, x1 in [(63.9, 70.48), (81.52, 88.35)]:
    for j in range(59):
        y = -7.3 + 1.54 * j
        for i in range(6):
            d = (x1 - x0) / 6
            b(
                rng.choice(["sand", "sand", "paving", "pearl"]),
                (x0 + (i + 0.5) * d, y, -0.035),
                (d - 0.011, 1.528, 0.072),
            )
        b("shell", ((70.42 if x0 < 70 else 81.58), y, -0.043), (0.21, 1.533, 0.108))
for x in (69.75, 82.28):
    for y in range(-5, 82, 8):
        b("iron", (x, y, 0.003), (0.365, 0.653, 0.015))
        for k in range(11):
            b("nickel", (x, y - 0.29 + k * 0.058, 0.014), (0.338, 0.026, 0.012))
for y in (-6.35, -22, 82, 97):
    for j in range(11):
        b("paint", (71 + j, y, -0.047), (0.45, 2.65, 0.003))
for x in (67.5, 84.6):
    for j in range(11):
        b("paint", (x, -9.5 - j, -0.047), (2.48, 0.42, 0.003))
for x in (74.22, 77.83):
    for j in range(10):
        b("paint", (x, -0.5 + 8.57 * j, -0.047), (0.105, 2.93, 0.003))
        for k in (-1, 1):
            b("chalk", (x + k * 0.14, 1.4 + 8.57 * j, -0.038), (0.09, 0.11, 0.022))
for y in (-12.7, -16.4):
    for j in range(-5, 21):
        if 63 < j * 9 < 88:
            continue
        b("paint", (j * 9, y, -0.047), (3.12, 0.115, 0.003))
for x in (70.74, 81.26):
    b("paint", (x, 38, -0.047), (0.111, 84, 0.003))
a.finish()
# Twin return fronts, upper decks and re-entrant shop bays
a = Batch("Galleries | retail, railings, luminous slots and columns")
b = a.box


def gallery(x, y, ang, length, levels=3):
    def p(u, v, h):
        return (x + cos(ang) * u - sin(ang) * v, y + sin(ang) * u + cos(ang) * v, h)

    def slab(k, u, v, z, w, d, h):
        b(k, p(u, v, z), (w, d, h), ang)

    count = round(length / 3.12)
    w = length / count
    for j in range(levels):
        z = [0, 5.42, 10.71, 15.97][j]
        slab("carbon", length / 2, 0.63, z + 2.42, length, 0.29, 4.84)
        if j:
            slab("shell", length / 2, -1.7, z - 0.34, length, 4.85, 0.68)
            for v, h, k in [
                (-4.15, -0.17, "silver"),
                (-4.15, -0.43, "chalk"),
                (-4.15, -0.62, "nickel"),
                (-3.7, -0.69, "backlit"),
            ]:
                slab(
                    k,
                    length / 2,
                    v,
                    z + h,
                    length,
                    0.08,
                    0.137 if h < 0 and h > -0.65 else 0.035,
                )
        for i in range(count):
            u = w * (i + 0.5)
            if j:
                xx, yy, _ = p(u, -4.04, z)
                landings = {
                    1: [45, 36.55, 101.46, 110.55, 59.87],
                    2: [50.34, 56.45, 124.34],
                    3: [42.66],
                }
                gap = 27 < yy < 50 and any(
                    abs(xx - v) < 1.65 + w * 0.5 for v in landings[j]
                )
                gap |= (j == 1 and abs(yy - 115) < 1.8 + w * 0.5) or (
                    j == 2 and abs(yy - 150) < 1.8 + w * 0.5
                )
                if (
                    not gap
                    and not (j == 1 and 128.69 < xx < 190.21)
                    and not (j == 2 and 172.12 < xx < 190.21)
                ):
                    for side in (-1, 1):
                        center = u + side * w * 0.25
                        slab(
                            "glass",
                            center,
                            -4.04,
                            z + 0.58,
                            w * 0.5 - 0.011,
                            0.019,
                            1.09,
                        )
                        slab(
                            "iron",
                            center - w * 0.25,
                            -4.04,
                            z + 0.58,
                            0.009,
                            0.021,
                            1.09,
                        )
                    slab("nickel", u, -4.04, z + 1.135, w, 0.053, 0.033)
                    slab("silver", u, -4.04, z + 0.053, w, 0.108, 0.081)
                    slab("iron", u, -3.989, z + 0.046, w, 0.009, 0.024)
                slab("iron", u, -2.7, z - 0.691, 0.23, 0.23, 0.045)
                slab("backlit", u, -2.7, z - 0.72, 0.137, 0.137, 0.021)
            if i % 4 == 0 and j < 2 and not (x < 0 and 53 < p(u - w / 2, 0, 0)[0] < 62):
                slab("basalt", u - w / 2, -2.99, z + 2.354, 0.34, 0.395, 4.69)
                slab("nickel", u - w / 2, -2.99, z + 0.079, 0.35, 0.415, 0.158)
            if j:
                slab("nickel", u, -3.62, z + 0.012, w, 0.129, 0.013)
                for t in [-0.042, -0.021, 0, 0.021, 0.042]:
                    slab("iron", u, -3.62 + t, z + 0.019, w, 0.009, 0.003)
        if j:
            slab("gallery", length / 2, -1.76, z - 0.008, length, 4.58, 0.039)
            for s in range(4):
                slab(
                    "silver",
                    length / 2,
                    -4.165,
                    z - 0.111 - s * 0.239,
                    length,
                    0.119,
                    0.224,
                )
            for s in range(round(length / 3.26)):
                slab("iron", (s + 0.5) * 3.26, -4.231, z - 0.469, 0.014, 0.012, 0.908)
        if j + 1 < levels:
            for s in range(24):
                slab(
                    "teak",
                    length / 2,
                    -0.13 - s * 0.161,
                    z + 4.464,
                    length,
                    0.154,
                    0.051,
                )
            for s in range(round(length / 1.71)):
                for t in [-1.42, -3.48]:
                    slab("iron", s * 1.71 + 0.74, t, z + 4.43, 0.184, 0.178, 0.025)
                    slab("backlit", s * 1.71 + 0.74, t, z + 4.407, 0.114, 0.11, 0.026)
    slab("silver", length / 2, -0.58, 15.2, length, 2.42, 0.41)


gallery(-3.4, 49.38, 0, 67.4, 4)
gallery(64, 27.2, pi, 67.4, 4)
gallery(88.6, 49.38, 0, 19.2)
gallery(123.3, 49.38, 0, 66.91)
gallery(190.22, 27.2, pi, 101.56)
gallery(108.15, 100.78, pi / 2, 71.2, 4)
gallery(133.84, 172, -pi / 2, 71.2, 4)
gallery(108, 171.94, 0, 26, 4)
gallery(-3.4, 27.2, pi / 2, 22.18, 4)
for y, length in [(49.62, 29.4), (100.2, 65)]:
    gallery(90.33 if y < 80 else 88.1, y + length, -pi / 2, length)
gallery(62.17, 49.5, pi / 2, 29.1)
gallery(62.17, -1.35, pi / 2, 10.27)
gallery(18.4, -1.4, 0, 45.29)
gallery(123.1, 78.78, -pi / 2, 29.54)
gallery(108.73, 49.5, pi / 2, 29.26)
# Deck carries the truss while keeping views between the upper railings open.
for z in (5.42, 10.71):
    b("gallery", (76, 29.56, z - 0.29), (25.2, 5.12, 0.58))
    b("nickel", (76, 26.96, z - 0.39), (25.2, 0.126, 0.115))
    b("silver", (76, 32.16, z - 0.25), (25.2, 0.074, 0.33))
    for y in ((26.93,) if z == 5.42 else (26.93, 32.11)):
        b("nickel", (76, y, z + 1.093), (25.2, 0.072, 0.065))
        for i in range(18):
            b("glass", (64.1 + i * 1.4, y, z + 0.51), (1.382, 0.034, 1.02))
    for i in range(13):
        for y in (27.43, 31.63):
            b("LED", (64.64 + i * 1.88, y, z - 0.6), (0.116, 0.116, 0.047))
    for i in range(14):
        b("grout", (64.21 + i * 1.82, 29.56, z - 0.585), (0.018, 5.08, 0.016))
a.finish()
# Climate Ribbon. Keep the existing faceted section over the S Miami Ave bridge.
for ix, (start, end, mid, width, vert) in enumerate(
    [
        (-4, 63.5, 38.4, 22.6, False),
        (87.3, 190, 38.4, 22.6, False),
        (49.7, 78.5, 115.68, 15.2, True),
        (78.5, 172, 120.98, 25.82, True),
        (63.5, 87.3, 38.4, 22.6, False),
    ]
):
    a = Batch("Climate Ribbon | sweep " + str(ix + 1))

    def p(u, v, z):
        return (mid - v, u, z) if vert else (u, mid + v, z)

    def roof(t, v):
        return 20.13 + 1.45 * (1 - v * v) + 0.49 * sin(t * 0.123 + v * 2)

    n = math.ceil((end - start) / 1.32)
    for j in range(n):
        t = start + (end - start) * j / n
        u = start + (end - start) * (j + 1) / n
        for k in range(12):
            l = k / 6 - 1
            r = l + 1 / 6

            def q(t, v):
                return p(t, width * 0.5 * v, roof(t, v))

            if ix != 4:
                a.quad("glass", q(t, l), q(u, l), q(u, r), q(t, r))
                a.tube("silver", q(t, l), q(u, l), 0.046, 5)
                a.tube("chalk", q(t, l), q(t, r), 0.091 if j % 4 == 0 else 0.044, 6)

            # Closed, swept three-chord membrane with a rounded leading edge.
            # Keep the underside visible from both concourses through the twist.
            def section(v):
                u0 = t + 0.42 * sin(2.7 * v + t * 0.077)
                h = (
                    18.47
                    + (0.83 if ix in (0, 3) else 0)
                    + 0.53 * cos(2.4 * v + t * 0.128)
                    - 0.34 * v * v
                )
                theta = 0.61 + 0.31 * sin(t * 0.079 + 2.1 * v) + 0.24 * v
                run = 0.68 + 0.16 * cos(1.7 * v - 0.083 * t)

                def pt(x, z):
                    return p(
                        u0 + run * x * cos(theta) - z * sin(theta),
                        width * 0.493 * v,
                        h + run * x * sin(theta) + z * cos(theta),
                    )

                return [
                    pt(-0.46, -0.063),
                    pt(0.49, -0.029),
                    pt(0.51, 0.003),
                    pt(0.476, 0.037),
                    pt(-0.42, 0.12),
                    pt(-0.505, 0.081),
                    pt(-0.525, -0.018),
                ]

            left, right = section(l), section(r)
            for i in range(len(left)):
                prev = i - 1
                a.quad(
                    "awning" if i != 3 else "silver",
                    left[i],
                    left[prev],
                    right[prev],
                    right[i],
                )
            if k == 0:
                a.add("chalk", left, [tuple(range(7))])
            if k == 11:
                a.add("chalk", right, [tuple(reversed(range(7)))])
            if k % 3 == 0 or k == 11:
                v, edge = (l, left) if k != 11 else (r, right)
                for i in (4, 3):
                    a.tube("silver", edge[i], q(t, v), 0.019, 5)
                a.tube("nickel", edge[4], edge[3], 0.035, 6)
        if j % 7 == 0 and ix != 4 and not (vert and 78 < t < 101):
            for v in (-1, 1):
                a.tube(
                    "silver",
                    p(t, v * width * 0.49, 15),
                    p(t, v * width * 0.49, 20.6),
                    0.136,
                    10,
                )
    a.finish()
# Roof terraces and building-specific returns from the supplied overhead view.
material("pool", (0.024, 0.233, 0.34), 0.085, 0.28)
a = Batch("Roof gardens | lap pools, limestone borders and louvred screens")
b = a.box
for x, y, z, w, d in [
    (-26, 14, 34.35, 28, 19),
    (44, 14, 34.46, 33, 11),
    (144, 22, 31.56, 36, 5),
    (135, 123, 37.55, 17, 39),
    (98, 143, 37.51, 17, 68),
    (22, 66, 66.56, 22, 21),
    (171, 65, 65.2, 28, 21),
]:
    b("shell", (x, y, z), (w, d, 0.31))
    b("olive", (x, y, z + 0.161), (w - 1, d - 1, 0.062))
    for side in (-1, 1):
        b("chalk", (x + side * w / 2, y, z + 0.41), (0.24, d, 0.73))
        b("chalk", (x, y + side * d / 2, z + 0.41), (w, 0.24, 0.73))
    if z < 40:
        b("sand", (x, y, z + 0.216), (w * 0.21, d * 0.97, 0.055), 0.24)
        for j in range(3):
            b(
                "pearl",
                (x, y - d * 0.28 + j * d * 0.28, z + 0.25),
                (w * 0.97, 1.75, 0.064),
                R(-0.23, 0.23),
            )
    else:
        for j in range(17):
            b("chalk", (x - w * 0.5 - 1 - j * 0.98, y, z + 0.39), (0.372, d, 0.45))
for x, y, z, w, d in [
    (97, 9, 31.51, 12, 14),
    (137, 104, 37.5, 15, 6),
    (-36, 2, 34.48, 35, 4),
]:
    b("pearl", (x, y, z), (w + 2, d + 2, 0.62))
    b("pool", (x, y, z + 0.336), (w, d, 0.081))
    for j in range(int(w)):
        b("glass", (x - w * 0.5 + j, y, z + 0.39), (0.034, d, 0.023))
for x, y, z, angle in [(162.8, 146.8, 159.5, 0), (-57, 38.5, 158.5, 0)]:
    for side in (-1, 1):
        b("chalk", (x + side * 11, y, z), (5.41, 74, 1.13))
        b("chalk", (x, y + side * 34, z), (19, 7, 1.13))
    for i in range(4):
        b("shell", (x, y - 23 + i * 15, z - 0.23), (15, 10, 2.15))
        for xx in (-3.12, 3.12):
            a.tube(
                "nickel",
                (xx + x, y - 23 + i * 15, z + 0.85),
                (xx + x, y - 23 + i * 15, z + 1.33),
                2.15,
                24,
            )
            a.tube(
                "carbon",
                (xx + x, y - 23 + i * 15, z + 1.33),
                (xx + x, y - 23 + i * 15, z + 1.36),
                1.92,
                24,
            )
            for k in range(9):
                b(
                    "nickel",
                    (xx + x, y - 23 + i * 15, z + 1.38),
                    (0.06, 3.85, 0.07),
                    k * pi / 9,
                )
# Projecting fins, corner terraces, and rooftop logotype at EAST.
for x in range(105, 161, 5):
    b("chalk", (x, -1.34, 93.6), (0.46, 1.66, 118.1))
    for j in range(30):
        b("glass", (x + 2.5, -1.93, 35.78 + 4 * j), (4.58, 0.04, 1.09))
        b("shell", (x + 2.5, -1.46, 35.12 + 4 * j), (4.63, 1.4, 0.18))
for x in [101.5, 163.92]:
    for j in range(30):
        b("chalk", (x, 7.91, 35.16 + 4 * j), (5.27, 20, 0.195))
        b(
            "glass",
            (x - 2.58 if x < 120 else x + 2.58, 7.91, 35.77 + 4 * j),
            (0.05, 19.8, 1.06),
        )
label("east", (115, -1.94, 163.9), 5.91, mat="carbon")
a.finish()
# Stripe screens wrap the multi-level podiums. Use several different module widths.
a = Batch(
    "Street elevations | folded metal, recessed spandrels and perforated silver courses"
)
b = a.box
for x1, x2, y, zmax in [
    (-83, -19, -2.42, 34),
    (18.42, 63.72, -1.92, 31.4),
    (89.6, 190, -1.31, 30.25),
    (88.8, 108, 78.94, 30.2),
    (134.4, 189.2, 100.03, 36.6),
]:
    angle = pi if y == 78.94 else 0
    normal = 1 if angle == pi else -1
    for h in range(4, int(zmax), 5):
        b("carbon", ((x1 + x2) / 2, y, h + 2.35), (x2 - x1, 0.26, 4.96))
        cursor = x1
        while cursor < x2 - 0.01:
            w = min(x2 - cursor, R(3, 9))
            off = R(0.16, 0.34)
            for j in range(8):
                k = rng.choice(
                    ["shell", "silver", "silver", "nickel", "carbon", "chalk"]
                )
                b(
                    k,
                    (cursor + w / 2, y + normal * off, h + 0.29 + j * 0.61),
                    (w - 0.024, 0.204, 0.565),
                )
                if k == "nickel":
                    for n in range(4):
                        b(
                            "iron",
                            (
                                cursor + w / 2,
                                y + normal * (off + 0.11),
                                h + 0.069 + j * 0.61 + 0.134 * n,
                            ),
                            (w - 0.04, 0.03, 0.029),
                        )
            cursor += w
    modules = round((x2 - x1) / 6)
    module = (x2 - x1) / modules
    for index in range(modules):
        x = x1 + (index + 0.5) * module
        b("carbon", (x, y, 1.95), (module - 0.018, 0.23, 3.97))
        for i in [-1, 1]:
            xx = x + module * 0.25 * i
            half = module * 0.25 - 0.069
            v = y + normal * 0.147
            a.quad(
                "room",
                (xx + normal * half, v, 0.1),
                (xx - normal * half, v, 0.1),
                (xx - normal * half, v, 3.6),
                (xx + normal * half, v, 3.6),
            )
            b("backlit", (xx, v, 3.73), (2 * half, 0.049, 0.034))
# Complete the glazed SW return with a set-back entrance and a folded aluminium head.
for j in range(7):
    y = -1.91 + (j + 0.5) * 1.485
    b("iron", (62.23, y, 2.08), (0.23, 1.48, 4.17))
    a.quad(
        "room",
        (62.4, y - 0.71, 0.093),
        (62.4, y + 0.71, 0.093),
        (62.4, y + 0.71, 3.58),
        (62.4, y - 0.71, 3.58),
    )
    # Leave the two-storey avenue entry clear below the upper apron.
    for k in range(1, 5):
        b("silver", (63.63, y, 6.84 + k * 5.45), (0.43, 1.48, 5.41))
        for f in range(7):
            b("nickel", (63.91, y, 4.51 + k * 5.45 + 0.768 * f), (0.137, 1.48, 0.085))
b("shell", (41.02, 3.42, 31.33), (45.16, 10.73, 0.419))
label(
    "B R I C K E L L   C I T Y   C E N T R E",
    (41, -2.544, 17.95),
    1.87,
    mat="iron",
    width=38,
)
# Slatted facade backing of west wing / middle of east wing
for x, y, w, d, h in [
    (0, 13, 36.72, 28.36, 33.9),
    (0, 64.21, 36.72, 29.6, 33.9),
    (98.43, 64.3, 20.17, 29.3, 30.22),
]:
    b("shell", (x, y, h - 0.23), (w, d, 0.45))
    for top in (-1, 1):
        face = y + top * d * 0.5
        for i in range(8):
            z = (i + 0.5) * h / 8
            for j in range(12):
                xx = x - w / 2 + (j + 0.5) * w / 12
                a.quad(
                    "room",
                    (xx + top * w / 24, face, z - h / 16),
                    (xx - top * w / 24, face, z - h / 16),
                    (xx - top * w / 24, face, z + h / 16),
                    (xx + top * w / 24, face, z + h / 16),
                )
                b("nickel", (xx - w / 24, face, z), (0.12, 0.49, h / 8))
            b("silver", (x, face, z + h / 16 - 0.43), (w, 0.72, 0.81))
    for side in (-1, 1):
        for i in range(8):
            if x > 90 and side == -1 and i == 0:
                b("nickel", (x - w / 2, 71.57, 1.88), (0.14, 14.55, 3.75))
                continue
            b(
                "nickel",
                (x + side * w / 2, y, (i + 0.5) * h / 8),
                (0.14, d, h / 8 - 0.15),
            )
a.finish()
# Miami Avenue traffic signal, recessed heads and cast hardware.
a = Batch("S 8 St | traffic signal, bollards, bus signs and lighting")
b = a.box
for x in (69.43, 82.96):
    a.tube("carbon", (x, -3.92, 0), (x, -3.92, 7.48), 0.229, 18, 0.155)
    for z in (0.2, 0.37, 1.4, 5.52, 6.72):
        a.tube(
            "nickel", (x, -3.92, z), (x, -3.92, z + 0.091), 0.24 if z < 2 else 0.201, 16
        )
for h in (5.47, 6.68):
    b("carbon", (76.2, -3.92, h), (13.64, 0.29, 0.23))
for x in (72.57, 76.1, 79.75):
    b("iron", (x, -4, 6.04), (1.48, 0.31, 0.74))
    for j in range(3):
        xx = x + (j - 1) * 0.43
        a.tube("carbon", (xx, -4.13, 6.04), (xx, -4.32, 6.04), 0.196, 16)
        a.tube(
            "red" if j == 0 else "iron", (xx, -4.33, 6.04), (xx, -4.35, 6.04), 0.146, 16
        )
        b("iron", (xx, -4.41, 6.23), (0.407, 0.31, 0.046))
for x in [70.89, 81.53]:
    b("silver", (x, -4.098, 6.06), (1.84, 0.119, 0.81))
    b("sign", (x, -4.172, 6.06), (1.783, 0.045, 0.752))
    label("S  8  ST", (x, -4.216, 6.182), 0.354)
    label("Carlos Arboleya Blvd", (x, -4.22, 5.917), 0.114)
b("chalk", (74.31, -4.05, 6.06), (0.91, 0.12, 0.93))
for j in range(26):

    def pt(k):
        return (
            74.31 + 0.366 * cos(k * pi / 13),
            -4.13,
            6.06 + 0.366 * sin(k * pi / 13),
        )

    a.tube("red", pt(j), pt(j + 1), 0.036, 6)
a.tube("red", pt(10), pt(23), 0.038)
b("iron", (74.39, -4.154, 6), (0.047, 0.025, 0.34))
b("iron", (74.29, -4.154, 6.15), (0.24, 0.025, 0.053))
for z in (1, -1):
    b("iron", (74.189, -4.15, 6.15 + z * 0.06), (0.17, 0.036, 0.048), 0)
for x in (69.73, 82.27):
    for y in (1.7, 14.25, 47, 61, 76.2):
        a.tube("iron", (x, y, 0), (x, y, 6.38), 0.109, 12, 0.07)
        b("carbon", (x, y, 6.4), (0.49, 1.43, 0.13))
        b("backlit", (x, y, 6.32), (0.376, 1.32, 0.043))
        if y in (14.25, 61):
            b("bronze", (x + 0.44, y, 4.47), (0.83, 0.045, 2.38))
            label("BCC", (x + 0.44, y - 0.038, 4.73), 0.248)
    for y in (
        -7.55,
        -6.12,
        -0.2,
        4,
        6,
        8,
        10,
        12,
        26,
        28,
        30,
        32,
        34,
        36,
        38,
        40,
        42,
        44,
        48,
        50,
        52,
        54,
        56,
        58,
        77,
        79,
        81,
    ):
        a.tube("nickel", (x, y, 0), (x, y, 0.834), 0.087, 12)
        a.tube("iron", (x, y, 0.702), (x, y, 0.762), 0.089, 12)
a.finish()
# Ground and bridge planting, including the square planters at the gallery entrances.
a = Batch("Paseo | strelitzia, trailing beds and circular tree wells")
b = a.box


def bed(x, y, z, w, d, h):
    b("carbon", (x, y, z + h * 0.5), (w, d, h))
    b("soil", (x, y, z + h), (w - 0.07, d - 0.07, 0.043))
    for i in range(int(58 * w * d)):
        q = V((x + R(-0.47, 0.47) * w, y + R(-0.47, 0.47) * d, z + h))
        t = R(0, 2 * pi)
        e = V((cos(t), sin(t), 0)) * R(0.126, 0.46)
        side = V((-sin(t), cos(t), 0)) * R(0.027, 0.081)
        m = q + e * 0.47 + V((0, 0, R(0.146, 0.36)))
        tip = q + e + V((0, 0, R(0.02, 0.41)))
        k = rng.choice(["lime", "grass", "olive", "jade", "grass"])
        # Keep the bed footprint. Sweep a rolled blade along the midrib.
        if z < 1 or (z > 4 and i % 3 == 0):
            vtx = [q]
            for t in (0.2, 0.42, 0.67, 0.86):
                center = (
                    q * (1 - t) ** 2
                    + (m * 2 - (q + tip) * 0.5) * (2 * t * (1 - t))
                    + tip * t * t
                )
                width = sin(t * pi) ** 0.71
                lip = V((0, 0, 0.025 * width))
                twist = V((0, 0, 0.028 * sin(i * 3.715) * t))
                vtx.extend(
                    [
                        center + side * width + twist,
                        center + lip,
                        center - side * width - twist,
                    ]
                )
            vtx.append(tip)
            faces = [(0, 1, 2), (0, 2, 3), (10, 13, 11), (11, 13, 12)]
            for j in (1, 4, 7):
                faces.extend([(j, j + 3, j + 4, j + 1), (j + 1, j + 4, j + 5, j + 2)])
            a.add(k, vtx, faces)
        else:
            a.add(
                k,
                [q, m + side, m + V((0, 0, 0.026)), m - side, tip],
                [(0, 1, 2), (2, 1, 4), (0, 2, 3), (3, 2, 4)],
            )


for x in (68.63, 83.45):
    for y in (3, 11.43, 17.5, 26, 44.63, 54.74, 66.3, 73.53):
        bed(x, y, 0, 1.64, 3.42, 0.28)
    for y in (32.8, 34.05, 35.3, 39.72, 40.97, 42.22):
        bed(x, y, 0, 0.92, 0.9, 0.46)
for y in (83.35, 88.39, 94.22):
    bed(111.15, y, 10.71, 1.98, 4.95, 0.51)
for x in (67, 71, 80, 84):
    bed(x, 27.62, 10.71, 3.4, 1.15, 0.5)
for x in range(-8, 180, 13):
    if 60 < x < 90 or min(abs(x - a) for a in (45, 36.55, 121.66, 110.55)) < 4.2:
        continue
    bed(x, 45.97, 5.42, 4.81, 0.71, 0.46)
for x, y, z, h in [
    (a, b, 0.45, R(6.83, 10.43))
    for a in (116.18, 125.83)
    for b in (110, 125, 140, 155, 165)
] + [
    (68.6, 3, 0, 9.23),
    (83.45, 3, 0, 8.05),
    (68.6, 11.43, 0, 7.45),
    (83.45, 11.4, 0, 10.15),
    (68.6, 17.4, 0, 10.54),
    (68.7, 21.6, 0, 8.41),
    (83.1, 22.1, 0, 9.62),
    (68.1, 24.5, 0, 6.62),
    (83.6, 24.3, 0, 7.74),
    (83.44, 17.52, 0, 8.72),
    (68.62, 44.6, 0, 9.52),
    (83.44, 44.6, 0, 8.21),
    (68.62, 54.7, 0, 7.33),
    (83.43, 54.7, 0, 8.14),
    (68.6, 66.2, 0, 9.65),
    (83.45, 66.2, 0, 9.94),
    (68.6, 73.53, 0, 8.2),
    (83.45, 73.5, 0, 7.6),
    (71, 27.62, 10.71, 5.36),
    (111.54, 83.35, 10.71, 5.52),
    (110.68, 88.39, 10.71, 4.38),
    (111.45, 94.22, 10.71, 4.97),
    (80, 27.62, 10.71, 4.18),
    (60, 94.6, 0, 8.5),
    (84.8, 96, 0, 7.88),
    (106, 81, 0, 8.91),
    (115, 82, 0, 7.92),
]:
    donor = original[140]
    o = donor.copy()
    o.name = "Royal palm | Miami Avenue"
    sc.collection.objects.link(o)
    from mathutils import Matrix

    f = h / 13.4
    o.matrix_world = (
        Matrix.Translation((x, y, z + 0.18))
        @ Matrix.Rotation(R(0, 6.28), 4, "Z")
        @ Matrix.Diagonal((max(f, 0.65), max(f, 0.65), f, 1))
        @ Matrix.Translation((-87.84, 32.1, -0.08))
        @ donor.matrix_world
    )
a.finish()
# West entrance stairs and balustrades rise to the gallery instead of terminating at a blank return.
a = Batch("West entrance | paired escalators and lit handrails")
for y in (36.3, 38.4):
    for i in range(38):
        x = 58.32 - i * 0.287
        a.box("nickel", (x, y, (i + 1) * 0.1425 - 0.108), (0.29, 1.47, 0.218))
        a.box("ochre", (x + 0.122, y, (i + 1) * 0.1425 + 0.002), (0.029, 1.46, 0.015))
    for side in (-0.81, 0.81):

        def line(h):
            return ((58.48, y + side, 0.12 + h), (47.42, y + side, 5.46 + h))

        a.tube("iron", *line(1), 0.069)
        a.tube("backlit", *line(0.186), 0.035)
        a.quad("glass", line(-0.16)[0], line(-0.16)[1], line(1)[1], line(1)[0])
a.box("gallery", (45.04, 37.32, 5.14), (5, 15.28, 0.57))
a.finish()
import context, json

context.build(db)
import balconies

balconies.fit(original)
import skyline

skyline.screen(original[136])
skyline.terraces(label)
# Build the seats after retail creates its upholstery palette.
import garden

garden.build()
garden.terrace()
import retail, finish

import plaza, boutiques

plaza.palette_init()
boutiques.cut()
retail.construct(label, out.parent)
inside.build(label, db)
import eighth

eighth.build(original[22], original[164], label)
skyline.lobby(original[136], label)
garden.coffeehouse()

plaza.build(label, db)
finish.install(out.parent / "maps", palette, material)
label("SW 7 ST", (81.68, 79.815, 6), 0.49)
controls = bpy.data.collections.new(
    "Plan controls | OSM contributors • ODbL • reference only"
)
sc.collection.children.link(controls)
for i, points in db["landmarks"].items():
    m = bpy.data.meshes.new("Way " + i)
    pts = points[:-1]
    m.from_pydata(
        [(x, y, 0.02) for x, y in pts],
        [(j, (j + 1) % len(pts)) for j in range(len(pts))],
        [],
    )
    ob = bpy.data.objects.new("Control | " + i, m)
    ob.hide_render = True
    ob.show_in_front = True
    ob.display_type = "WIRE"
    controls.objects.link(ob)
    ob["source"] = "https://www.openstreetmap.org/way/" + i
controls.hide_viewport = True
sc.camera = original[59]
sc.render.resolution_percentage = 100
sc.render.resolution_x = 1920
sc.render.resolution_y = 1080
sc.render.engine = "CYCLES"
sc.cycles.samples = 24
sc.cycles.use_denoising = True
sc.render.filepath = "//Avenue.png"
sc["source"] = "CRASHOUT e4f4cd3 • verified v34 + original geometry"
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
