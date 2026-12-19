"""Build full-sphere room projections. The shader intersects the ray with each bay."""

import sys, random
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from kit import *

out = Path(sys.argv[-1])
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.world = bpy.data.worlds.new("Indirect fill")
sc.world.color = (0.25, 0.3, 0.375)
for name, c in dict(
    opal=(0.69, 0.6, 0.44),
    linen=(0.78, 0.77, 0.73),
    white=(0.91, 0.9, 0.88),
    ink=(0.014, 0.016, 0.019),
    nut=(0.136, 0.058, 0.021),
    wood=(0.54, 0.27, 0.106),
    rug=(0.27, 0.235, 0.205),
    sage=(0.137, 0.286, 0.19),
    ocean=(0.024, 0.104, 0.159),
    wine=(0.218, 0.037, 0.016),
    gold=(0.47, 0.315, 0.144),
    pink=(0.72, 0.42, 0.42),
    sky=(0.31, 0.52, 0.63),
).items():
    material(name, c, 0.63 if name != "gold" else 0.24, 0.7 if name == "gold" else 0)
material("lamp", (1, 0.77, 0.51), emit=5)
material("panel", (0.63, 0.82, 1), emit=2)
material("mirror", (0.69, 0.72, 0.77), 0.135, 0.94)
# A different room and daylight exposure behind each glazing type.
rooms = "king apartment dining study suite kitchen library twin conference studio office lounge couture bags fragrance footwear restaurant watches showroom technology tailoring active atelier anchor barista cosmetics optical cinema".split()
for k, style in enumerate(rooms):
    if "--gallery" in sys.argv and k not in (13, 17, 19, 23, 24, 25, 26, 27):
        continue
    if "--apparel" in sys.argv and k not in (12, 20, 21, 22):
        continue
    if "--retail" in sys.argv and k < 12:
        continue
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    r = random.Random(k + 421)
    a = Batch(style)
    b = a.box
    t = a.tube
    accent = ["ocean", "wine", "sage", "ink", "pink", "sky"][k % 6]
    timber = "wood" if k % 3 == 1 else "nut"
    wall = "opal" if k in (0, 1, 2, 4, 6, 15, 16) else "linen"
    for x in (-1.52, 1.52):
        b(wall, (x, 0, 1.5), (0.05, 4.8, 3))
        if k < 8:
            for j in range(19):
                b(
                    "white" if k % 2 else "rug",
                    (x * 0.952, -2.27 + j * 0.072, 1.5),
                    (0.087, 0.068, 3),
                    0.51,
                )
        for y in (-0.6, 0.4, 1.48):
            if k in (12, 20, 21, 22):
                palette = {
                    12: ["white", "linen", "opal", "wine", "pink", "gold"],
                    20: ["ink", "rug", "nut", "ink", "ocean", "linen"],
                    21: ["ink", "wine", "sky", "sage", "white", "pink"],
                    22: ["nut", "white", "sage", "opal", "linen", "rug"],
                }[k]
                if k == 20:
                    b("nut", (x * 0.965, y, 1.51), (0.084, 1.06, 3))
                    for j in range(13):
                        b(
                            "ink",
                            (x * 0.929, y - 0.485 + j * 0.084, 1.51),
                            (0.018, 0.01, 3),
                        )
                    b("lamp", (x * 0.921, y, 2.43), (0.028, 0.969, 0.022))
                if (x > 0 and y > 0 and k != 12) or (x < 0 and y < 1 and k != 20):
                    b(
                        "ink" if k == 20 else "wood",
                        (x * 0.939, y, 1.39),
                        (0.122, 1.01, 2.31),
                    )
                    for n in range(4):
                        height = 0.507 + n * 0.443
                        b("nut", (x * 0.85, y, height), (0.432, 0.975, 0.043))
                        b("lamp", (x * 0.743, y, height - 0.031), (0.021, 0.926, 0.022))
                        for offset in (-0.216, 0.216):
                            for j in range(r.randint(2, 5)):
                                c = r.choice(palette)
                                b(
                                    c,
                                    (x * 0.838, y + offset, height + 0.064 + j * 0.056),
                                    (0.279, 0.319, 0.059),
                                    r.uniform(-0.051, 0.051),
                                )
                    continue
                if k == 22 and x < 0:
                    b("mirror", (x * 0.934, y, 1.37), (0.09, 0.871, 2.25))
                    continue
                # Rails with individual hanger hooks, shoulders, folded lapels and hems.
                side = 1 if x > 0 else -1
                t(
                    "gold",
                    (side * 1.182, y - 0.54, 2.17),
                    (side * 1.182, y + 0.54, 2.17),
                    0.021,
                )
                for j in range(6):
                    u = y - 0.408 + j * 0.16
                    z = r.uniform(0.48, 1.06)
                    c = r.choice(palette)
                    t("gold", (side * 1.182, u, 2.04), (side * 1.182, u, 2.17), 0.007)
                    for d in (-1, 1):
                        t(
                            c,
                            (side * 1.182, u, 2.04),
                            (side * 1.182 + d * 0.238, u, 1.917),
                            0.054,
                            8,
                            0.061,
                        )
                        t(
                            c,
                            (side * 1.182 + d * 0.238, u, 1.917),
                            (side * 1.182 + d * 0.268, u, 1.214),
                            0.071,
                            8,
                            0.041,
                        )
                    b(
                        c,
                        (side * 1.182, u, (1.952 + z) / 2),
                        (0.439, 0.081, 1.952 - z),
                        r.uniform(-0.062, 0.062),
                    )
                b("nut", (side * 1.223, y, 0.171), (0.557, 1.01, 0.312))
                b("lamp", (side * 1.196, y, 2.31), (0.096, 1.03, 0.025))
            elif k == 19:
                b("white", (x * 0.969, y, 1.514), (0.043, 1.04, 3))
                b("panel", (x * 0.921, y, 1.872), (0.059, 0.953, 1.32))
                b("wood", (x * 0.857, y, 0.842), (0.446, 1.03, 0.057))
                for n in [-1, 0, 1]:
                    b("ink", (x * 0.827, y + n * 0.238, 0.975), (0.087, 0.157, 0.222))
                    b("sky", (x * 0.791, y + n * 0.238, 0.985), (0.023, 0.128, 0.183))
            elif k in (14, 17):
                b("ink" if k == 14 else "nut", (x * 0.982, y, 1.49), (0.08, 1.05, 2.98))
                b("gold", (x * 0.948, y, 1.52), (0.081, 0.864, 1.462))
                b(
                    "opal" if k == 17 else "pink",
                    (x * 0.935, y, 1.518),
                    (0.086, 0.804, 1.416),
                )
                for j in range(3):
                    z = 1.03 + j * 0.414
                    b("mirror", (x * 0.864, y, z), (0.358, 0.922, 0.024))
                    b("lamp", (x * 0.841, y, z - 0.027), (0.063, 0.914, 0.019))
                    for n in range(6 if k == 14 else 3):
                        off = y - 0.322 + n * (0.124 if k == 14 else 0.314)
                        t(
                            "wine" if k == 14 else "ink",
                            (x * 0.865, off, z),
                            (x * 0.865, off, z + 0.154),
                            0.05,
                        )
                        t(
                            "gold",
                            (x * 0.865, off, z + 0.154),
                            (x * 0.865, off, z + 0.189),
                            0.027,
                        )
                b("white", (x * 0.861, y, 0.487), (0.409, 1.031, 0.954))
            elif k == 15:
                for j in range(6):
                    z = 0.49 + j * 0.31
                    for off in [y - 0.24, y + 0.24]:
                        b("ink", (x * 0.889, off, z), (0.244, 0.401, 0.017))
                        b("white", (x * 0.889, off, z + 0.032), (0.117, 0.331, 0.043))
                        t(
                            r.choice(["sky", "wine", "ink", "linen"]),
                            (x * 0.889, off - 0.115, z + 0.11),
                            (x * 0.889, off + 0.114, z + 0.081),
                            0.079,
                            12,
                            0.043,
                        )
            elif k in (5, 6, 10, 11, 13):
                for j in range(4):
                    z = 0.6 + j * 0.47
                    b(timber, (x * 0.91, y, z), (0.22, 1, 0.036))
                    b("lamp", (x * 0.915, y, z - 0.026), (0.025, 0.97, 0.017))
                    for m in range(4):
                        b(
                            r.choice([accent, "opal", "ink", "gold", "pink"]),
                            (x * 0.9, y - 0.35 + 0.23 * m, z + 0.14),
                            (0.118, 0.143, 0.26),
                        )
            else:
                b("gold", (x * 0.978, y, 1.67), (0.041, 0.814, 1.2))
                b(
                    accent if y > 0 else "rug",
                    (x * 0.959, y, 1.67),
                    (0.032, 0.748, 1.13),
                )
    b("linen", (0, 0, 3.025), (3, 4.8, 0.05))
    b("rug" if k < 9 else "opal", (0, 0, -0.026), (3, 4.8, 0.05))
    for y in (-2.41, 2.41):
        b(wall, (0, y, 1.5), (3, 0.04, 3))
    b("panel", (0, -2.36, 1.67), (2.32, 0.05, 2.4))
    for x in (-0.86, 0.86):
        for y in (-1, 0.51, 1.85):
            b(
                "panel" if k in (8, 9, 10, 19) else "lamp",
                (x, y, 2.987),
                (
                    0.46 if k in (8, 9, 10, 19) else 0.107,
                    0.33 if k in (8, 9, 10, 19) else 0.107,
                    0.018,
                ),
            )

    def art(x, z, w, h):
        b("ink", (x, 2.343, z), (w + 0.034, 0.05, h + 0.03))
        b("white", (x, 2.31, z), (w, 0.026, h))
        for j in range(22):
            dx = r.uniform(-0.3, 0.3)
            dz = r.uniform(-0.28, 0.28)
            b(
                r.choice([accent, "wood", "rug", "sage"]),
                (x + dx * w, 2.288 - 0.002 * j, z + h * dz),
                (w * r.uniform(0.019, 0.29), 0.01, h * r.uniform(0.078, 0.32)),
            )

    def seat(x, y, z=0.47):
        b(accent, (x, y, z), (0.53, 0.49, 0.099))
        b(accent, (x, y + 0.206, z + 0.25), (0.525, 0.075, 0.45))
        for i in [-1, 1]:
            for j in [-1, 1]:
                t(
                    "ink",
                    (x + 0.21 * i, y + 0.2 * j, 0),
                    (x + 0.18 * i, y + 0.18 * j, z),
                    0.023,
                )

    def pendant(x, y, h):
        t("ink", (x, y, h), (x, y, 3), 0.014)
        t("lamp", (x, y, h - 0.15), (x, y, h + 0.15), 0.211, 24, 0.09)

    def plant(x, y):
        t("opal", (x, y, 0.01), (x, y, 0.52), 0.194, 18, 0.25)
        for j in range(39):
            p = V((x, y, 0.5))
            v = V((cos(j), sin(j), 0))
            m = p + v * 0.19 + V((0, 0, r.uniform(0.61, 1.17)))
            u = V((-sin(j), cos(j), 0)) * 0.079
            a.quad("sage", p, m + u, m + v * 0.22 + V((0, 0, 0.27)), m - u)

    if k in (13, 17, 19, 23, 24, 25, 26, 27):
        from displays import furnish

        furnish(k, a, r, pendant, plant, seat)
    elif k in (0, 4, 7):
        b(timber, (0, 2.32, 0.72), (3, 0.14, 1.44))
        for j in range(23):
            b("gold", (-1.49 + j * 0.132, 2.23, 0.76), (0.015, 0.04, 1.34))
        for x in ([-0.71, 0.71] if k == 7 else [0]):
            w = 1.03 if k == 7 else 1.84
            for z, h, c in [
                (0.22, 0.44, "ink"),
                (0.53, 0.19, "white"),
                (0.63, 0.045, "linen"),
            ]:
                b(c, (x, 1.252, z), (w, 2, h))
            b(accent, (x, 0.52, 0.665), (w + 0.03, 0.52, 0.048))
            b("white", (x, 1.89, 0.78), (w * 0.87, 0.56, 0.277), 0.064)
        for x in [-1.22, 1.22]:
            b(timber, (x, 1.941, 0.33), (0.422, 0.534, 0.66))
            pendant(x, 1.92, 1.26)
        art(0, 2.091, 1.19 if k == 0 else 1.91, 0.858)
    elif k in (1, 11, 18):
        art(-0.27, 1.93, 1.27, 1.14)
        plant(1.05, 1.99)
        b(accent, (-0.22, 1.86, 0.31), (1.93, 0.81, 0.58))
        b(accent, (-0.22, 2.151, 0.793), (1.95, 0.251, 0.56))
        for x in (-0.83, -0.23, 0.36):
            b("linen", (x, 1.79, 0.65), (0.59, 0.61, 0.181))
        t("gold", (-0.14, 0.862, 0.012), (-0.14, 0.862, 0.41), 0.056)
        t(timber, (-0.14, 0.862, 0.41), (-0.14, 0.862, 0.478), 0.487, 32)
        pendant(0.4, 0.9, 2.13)
    elif k in (2, 5, 8, 16):
        art(-0.7, 1.84, 1, 1.28)
        art(0.7, 1.84, 1, 1.28)
        if k == 5:
            b(timber, (0, 2.086, 0.507), (3, 0.52, 1.014))
            b("white", (0, 2.05, 1.046), (3, 0.646, 0.064))
            for j in range(6):
                b("opal", (-1.25 + j * 0.5, 2.13, 2.11), (0.486, 0.52, 0.79))
        for x in [-0.73, 0.02, 0.77]:
            seat(x, 1.69)
            pendant(x, 0.813, 2.34)
            b("ink", (x, 0.815, 0.39), (0.059, 0.48, 0.78))
            t("white", (x, 0.9, 0.85), (x, 0.9, 0.872), 0.151, 14)
        b(timber, (0, 0.82, 0.797), (2.426, 0.87, 0.071))
    elif k in (3, 9, 10, 19):
        for x in ([-0.61, 0.61] if k != 3 else [-0.59]):
            seat(x, 1.69)
            b(timber, (x, 1.03, 0.781), (1.192, 0.553, 0.041))
            for d in (-0.51, 0.51):
                b("ink", (x + d, 1.03, 0.38), (0.053, 0.495, 0.76))
            b("ink", (x, 0.99, 1.12), (0.072, 0.057, 0.61))
            b("ink", (x, 0.99, 1.241), (0.861, 0.088, 0.51))
            b("panel", (x, 0.941, 1.245), (0.8, 0.017, 0.45))
        art(0, 1.97, 2.15, 0.724)
        plant(1.09, 1.87)
    elif k in (12, 20, 21, 22):
        # Perimeter joinery and a central island. Keep some negative space
        # around the focal display as well as in front of the side racks.
        if k == 20:
            b("ink", (0, 2.286, 1.5), (3, 0.103, 3))
            for j in range(32):
                b("nut", (-1.44 + 0.092 * j, 2.19, 1.5), (0.075, 0.154, 3))
            for j in [-1, 1]:
                b("lamp", (j * 0.81, 2.034, 1.55), (0.024, 0.023, 2.87))
                pendant(0.82 * j, 1.07, 2.21)
            art(0, 1.546, 1.16, 1.274)
            b("ink", (0, 1.317, 0.483), (2.035, 0.76, 0.966))
            b("gold", (0, 1.31, 0.938), (2.061, 0.772, 0.032))
            b("white", (0, 1.303, 0.993), (2.081, 0.779, 0.065))
            for j in range(2):
                b("ink", (0.64 - j * 1.28, 1.313, 1.173), (0.238, 0.044, 0.28))
            plant(-1.19, 1.74)
        elif k == 21:
            b("white", (0, 2.286, 1.5), (3, 0.103, 3))
            for j in range(6):
                t(
                    "ink",
                    (-1.48, 1.984, 0.31 + j * 0.398),
                    (1.48, 1.984, 0.31 + j * 0.398),
                    0.013,
                )
            for n in range(5):
                x = -1.067 + n * 0.534
                z = 2.145
                c = palette[n]
                b(c, (x, 1.936, z - 0.316), (0.348, 0.114, 0.599))
                for d in [-1, 1]:
                    t(
                        c,
                        (x + 0.124 * d, 1.937, z - 0.056),
                        (x + 0.206 * d, 1.942, z - 0.242),
                        0.074,
                        8,
                        0.062,
                    )
                t("gold", (x, 1.938, z - 0.052), (x, 1.937, z + 0.166), 0.011)
            b("wood", (-0.28, 1.212, 0.49), (1.644, 0.634, 0.901))
            for j in range(5):
                for n in range(3):
                    b(
                        palette[j],
                        (-0.906 + 0.315 * j, 1.2, 0.98 + n * 0.073),
                        (0.281, 0.341, 0.071),
                    )
        elif k == 22:
            art(0, 1.636, 1.31, 1.84)
            plant(-0.94, 1.7)
            seat(0.673, 1.468)
            t("gold", (-0.22, 1.17, 0.04), (-0.22, 1.17, 0.653), 0.083)
            t("opal", (-0.22, 1.17, 0.653), (-0.22, 1.17, 0.699), 0.372, 32)
            for j in [-1, 0, 1]:
                pendant(j * 0.34, 1.24, 2.191 + j * 0.157)
        else:
            b("nut", (0, 2.26, 1.5), (3, 0.084, 3))
            art(0.328, 1.78, 1.139, 1.33)
            plant(-0.84, 1.701)
            b("linen", (0.24, 1.658, 0.311), (1.41, 0.598, 0.576))
            b("wood", (0.24, 1.653, 0.619), (1.439, 0.63, 0.045))
            pendant(0, 1, 2.311)
    else:
        b("mirror" if k == 17 else timber, (0, 2.33, 1.5), (3, 0.12, 3))
        for j in range(5):
            z = 0.31 + j * 0.485
            b("opal", (0, 2.14, z), (2.94, 0.379, 0.04))
            b("lamp", (0, 1.98, z - 0.025), (2.79, 0.031, 0.016))
            count = {6: 26, 13: 6, 14: 13, 15: 7, 17: 9}.get(k, 5)
            for i in range(count):
                x = 2.72 * ((i + 0.5) / count - 0.5)
                c = r.choice([accent, "opal", "gold", "wine", "sage", "sky"])
                if k in (14, 17):
                    t(c, (x, 2.12, z + 0.02), (x, 2.12, z + 0.223), 0.068, 12)
                    t("gold", (x, 2.12, z + 0.223), (x, 2.12, z + 0.28), 0.036)
                else:
                    b(
                        c,
                        (x, 2.09, z + 0.145),
                        (2.32 / count, 0.207, r.uniform(0.182, 0.328)),
                        r.uniform(-0.15, 0.15),
                    )
        if k != 6:
            b("nut", (-0.41, 0.854, 0.42), (1.42, 0.545, 0.846))
            b("white", (-0.41, 0.854, 0.886), (1.48, 0.576, 0.08))
        for x in (-0.82, 0.82):
            pendant(x, 1.23, 2.28)
    ob = a.finish()
    bevel = ob.modifiers.new("Edge roll", "BEVEL")
    bevel.width = 0.013
    bevel.segments = 3
    for p, e in [
        ((0.61, 0.734, 2.63), r.uniform(54, 112)),
        ((-0.65, -1.86, 2.27), r.uniform(37, 115)),
    ]:
        bpy.ops.object.light_add(type="POINT", location=p)
        l = bpy.context.object.data
        l.energy = e
        l.shadow_soft_size = 0.53
        l.color = (1, 0.746, 0.5) if k % 3 else (0.827, 0.936, 1)
    pano(
        sc,
        (0, 0, 1.5),
        pi / 2,
        2048 if k >= 12 else 1536,
        8 if k in (12, 20, 21, 22) else 10 if k >= 12 else 12,
        out / f"room{k}.png",
    )
