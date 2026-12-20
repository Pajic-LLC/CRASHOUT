"""Cut the old blanking walls only at shop windows. Keep structure above each bay."""

from kit import V, pi, cos, sin, material, math
import bpy, bmesh

# x0,x1, y0,y1, floor. Close each volume inside the party walls before crossing
# any perpendicular shop. Y includes the original walls behind the gallery.
cuts = [
    (-2.18, 63.92, 48.74, 55.85, 0),
    (-2.18, 63.96, 20.9, 27.87, 0),
    (26.02, 63.96, 20.9, 27.87, 5.42),
    (88.65, 107.98, 20.91, 27.87, 5.42),
    (156.02, 169.98, 20.91, 27.87, 5.42),
    (133.02, 170.98, 48.74, 55.85, 10.71),
    (123.72, 144.98, 48.74, 55.85, 5.42),
    (88.65, 122.18, 20.91, 27.87, 0),
]


def cut():
    for o in list(bpy.context.scene.objects):
        if o.get("checkpoint") not in (165, 166, 167, 197) and not o.name.startswith(
            ("Galleries |", "Street elevations |")
        ):
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        for x, X, y, Y, z in cuts:
            lo = (x, y, z + 0.071)
            hi = (X, Y, z + 3.91)

            def overlaps(f):
                return all(
                    max(v.co[i] for v in f.verts) > lo[i]
                    and min(v.co[i] for v in f.verts) < hi[i]
                    for i in (2, 1, 0)
                )

            candidates = [f for f in bm.faces if overlaps(f)]
            for i in (2, 0, 1):
                for s, plane in [(1, lo), (-1, hi)]:
                    split = [
                        f
                        for f in candidates
                        if any(s * (v.co[i] - plane[i]) < -1e-5 for v in f.verts)
                    ]
                    if not split:
                        continue
                    geom = set(split)
                    for f in split:
                        geom.update(f.edges)
                        geom.update(f.verts)
                    result = bmesh.ops.bisect_plane(
                        bm,
                        geom=list(geom),
                        plane_co=plane,
                        plane_no=V(
                            (1, 0, 0) if i == 0 else (0, 1, 0) if i == 1 else (0, 0, 1)
                        ),
                        dist=0.00001,
                    )
                    candidates = [
                        f
                        for f in set(candidates).union(
                            e
                            for e in result["geom"]
                            if isinstance(e, bmesh.types.BMFace)
                        )
                        if f.is_valid
                        and overlaps(f)
                        and s * (f.calc_center_median()[i] - plane[i]) > 0
                    ]
            bmesh.ops.delete(
                bm,
                geom=[
                    f
                    for f in candidates
                    if all(lo[i] < f.calc_center_median()[i] < hi[i] for i in range(3))
                ],
                context="FACES",
            )
        bm.transform(o.matrix_world.inverted())
        bm.to_mesh(o.data)
        bm.free()


def depth(x, y, z):
    return any(
        x0 < x < x1 and y0 < y < y1 and z == floor for x0, x1, y0, y1, floor in cuts
    )


def fit(name, prog, w, h, gate, a, b, tube, pane, p, sign, ang, rng):
    def text(t, u, d, z, s, k="LED", font="Arial"):
        sign(t, p(u, d, z), s, ang, k, font, 1.045)

    # Each unit is one continuous volume including the entrance. No per-pane horizon.
    wall = {
        "LUKE’S LOBSTER": "ipe",
        "Häagen-Dazs": "ceramic",
        "SEPHORA": "iron",
        "TUMI": "carbon",
        "NIKE": "cement",
        "THE HENRY": "denim",
        "PANDORA": "blush",
        "BOSS": "iron",
        "LEVI’S": "walnut",
        "JO MALONE": "chalk",
        "OAKBERRY": "burgundy",
    }.get(name, "shell")
    floor = (
        "deck"
        if name in ("LUKE’S LOBSTER", "LEVI’S", "THE HENRY", "KITON", "lululemon")
        else "basalt" if name in ("BOSS", "TUMI", "SEPHORA") else "gallery"
    )
    # The corner return carries its own avenue display. Keep the room
    # behind that glass even where the concourse extends past the turn.
    inset = {
        "BOSS": (0, 1.74),
        "lululemon": (1.74, 0),
        "Apple": (1.74, 0),
        "THE HENRY": (0, 1.74),
        "SEPHORA": (0, 1.74),
    }.get(name, (0, 0))
    mid = (inset[0] - inset[1]) / 2
    span = w - sum(inset)
    b(floor, mid, -2.72, 0.035, span, 6.12, 0.126)
    b(
        "iron" if wall in ("iron", "carbon", "ipe") else "chalk",
        mid,
        -2.84,
        h + 0.07,
        span,
        5.84,
        0.149,
    )
    for s in (-1, 1):
        b(wall, mid + s * (span / 2 - 0.083), -2.74, h / 2, 0.154, 6.03, h)
    b(wall, mid, -5.67, h / 2, span, 0.13, h)
    for s, gap in zip((-1, 1), inset):
        if gap:
            b(wall, s * (w - gap) / 2, 0.023, h / 2, gap, 0.091, h)
    for i in range(round(w / 2.1)):
        u = (i + 0.5) * w / round(w / 2.1) - w / 2
        if abs(u - mid) > span / 2 - 0.1:
            continue
        b("iron", u, -2.58, h - 0.03, 0.065, 4.91, 0.083)
        for d in (-4.4, -2.2, -0.55):
            tube("iron", (u, d, h - 0.183), (u, d, h), 0.081)
            tube("LED", (u, d, h - 0.194), (u, d, h - 0.179), 0.067)

    def till(u, d, z):
        b("iron", u, d, z + 0.118, 0.06, 0.12, 0.243)
        b("carbon", u, d, z + 0.27, 0.49, 0.054, 0.323)
        b("marine", u, d + 0.031, z + 0.27, 0.438, 0.01, 0.28)

    def menu(t, u, d, z, l):
        b("iron", u, d, z, l, 0.107, 1.22)
        text(t, u, d + 0.064, z + 0.41, 0.144, "backlit", "Georgia")
        for j in range(7):
            b(
                "cotton",
                u - 0.084,
                d + 0.061,
                z + 0.19 - j * 0.096,
                l * rng.uniform(0.4, 0.68),
                0.012,
                0.015,
            )
            b(
                "cotton",
                u + l * 0.38,
                d + 0.061,
                z + 0.19 - j * 0.096,
                0.091,
                0.012,
                0.015,
            )

    def bottle(u, d, z, k):
        tube(k, (u, d, z), (u, d, z + 0.174), 0.046, n=8)
        tube("bronze", (u, d, z + 0.172), (u, d, z + 0.215), 0.026, n=8)
        b("cotton", u, d + 0.047, z + 0.105, 0.053, 0.009, 0.066)

    def light(u, d, z, s):
        tube("iron", (u, d, z), (u, d, h), 0.013)
        tube("bronze", (u, d, z), (u, d, z + 0.226), s, 0.06, n=18)
        tube("backlit", (u, d, z - 0.017), (u, d, z), s * 0.95, n=18)

    def table(u, d, l):
        b("deck", u, d, 0.947, l, 0.91, 0.093)
        for i in [-1, 1]:
            b("ipe", u + i * (l / 2 - 0.091), d, 0.498, 0.092, 0.82, 0.893)

    def bar(u, d, l, k):
        b(k, u, d, 0.63, l, 0.89, 1.04)
        b("basalt", u, d, 0.18, l + 0.014, 0.91, 0.13)
        b("vein", u, d, 1.165, l + 0.17, 1.02, 0.08)
        b("backlit", u, d + 0.462, 1.097, l, 0.026, 0.029)

    if name == "LUKE’S LOBSTER":
        for i in range(25):
            b(("deck", "ipe", "merbau")[i % 3], 0, -5.56, 0.144 * i, w, 0.08, 0.136)
        for i, t in enumerate(["LOBSTER", "CRAB", "SHRIMP", "CHOWDER"]):
            menu(t, (i - 1.5) * 1.53, -5.43, 2.14, 1.43)
        bar(0.48, -2.45, 4.97, "walnut")
        for j in range(38):
            b("deck", 0.49 + (j - 18.5) * 0.128, -1.989, 0.656, 0.111, 0.026, 0.808)
        text("MAINE", 0.49, -1.953, 0.71, 0.384, "cotton", "Georgia")
        till(2, -2.41, 1.218)
        for j in range(4):
            light(-1.64 + 1.36 * j, -2, 2.37, 0.212)
            for i in range(4):
                tube(
                    ("flame", "chalk", "marine", "backlit")[i],
                    (-2.97, -0.51, 1.48 + i * 0.14 + j * 0.31),
                    (-2.97, -0.51, 1.6 + i * 0.14 + j * 0.31),
                    0.092,
                    0.123,
                    n=12,
                )
        for j in range(3):
            u = (j - 1) * 1.07
            tube("iron", (u, -0.99, 0.1), (u, -0.99, 0.76), 0.048)
            tube("camel", (u, -0.99, 0.74), (u, -0.99, 0.821), 0.244, n=18)
            tube("nickel", (u, -0.99, 0.11), (u, -0.99, 0.14), 0.228, n=16)
        for u in [-2.43, -1.76, 1.59, 2.26]:
            b("chalk", u, 1.067, h * 0.5, 0.067, 0.087, h)
        for u in [-1.76, 1.59]:
            b("chalk", u, 1.069, 2.51, 1.51, 0.098, 0.068)
        for k in range(5):
            b("merbau", 0, -0.881, 2.849 - k * 0.027, 5.54, 0.029, 0.018)
    elif name == "Häagen-Dazs":
        # Scalloped plaque, angled refrigerated case and two rows of tubs.
        for s in (-1, 0, 1):
            tube("bronze", (0.79 * s, 1.134, 3.69), (0.79 * s, 1.197, 3.69), 0.52, n=32)
            tube("chalk", (0.79 * s, 1.194, 3.69), (0.79 * s, 1.22, 3.69), 0.484, n=32)
        b("chalk", 0, 1.211, 3.69, 1.65, 0.047, 0.894)
        text(name, 0, 1.258, 3.69, 0.397, "burgundy", "Georgia")
        bar(-0.33, -1.33, 4.94, "burgundy")
        for j in range(12):
            u = -2.49 + j * 0.331
            for i in (0, 1):
                d = -1.38 + i * 0.335
                tube("silver", (u, d, 1.204), (u, d, 1.282), 0.155, n=14)
                tube(
                    [
                        "camel",
                        "cotton",
                        "blush",
                        "mocha",
                        "malt",
                        "celadon",
                        "burgundy",
                    ][(i + j) % 7],
                    (u, d, 1.28),
                    (u, d, 1.343),
                    0.142,
                    0.122,
                    n=14,
                )
            b("chalk", u, -0.793, 1.211, 0.221, 0.03, 0.1)
        for i in range(8):

            def point(u, t):
                return p(
                    u, -1.58 + 0.857 * cos(t * 0.174), 1.248 + 0.494 * sin(t * 0.174)
                )

            a.quad(
                "vitrine",
                point(-2.77, i),
                point(1.55, i),
                point(1.55, i + 1),
                point(-2.77, i + 1),
            )
            for u in (-2.77, -0.61, 1.55):
                a.tube("silver", point(u, i), point(u, i + 1), 0.016)
        till(1.85, -1.29, 1.214)
        for i in range(3):
            menu(
                ["SCOOPS", "SUNDAES", "SHAKES"][i], (i - 1) * 1.91, -5.437, 2.064, 1.79
            )
            light((i - 1) * 1.69, -1.44, 2.42, 0.163)
        for side in (-1, 1):
            u = side * (w / 2 - 0.219)
            for j in range(4):
                b("walnut", u, -2, 1.017 + 0.398 * j, 0.314, 3.61, 0.042)
                for k in range(13):
                    tube(
                        ["blush", "burgundy", "oyster"][(k + j) % 3],
                        (u, -3.51 + k * 0.246, 1.04 + 0.398 * j),
                        (u, -3.51 + k * 0.246, 1.227 + 0.398 * j),
                        0.082,
                        0.093,
                        n=8,
                    )
        for j in range(7):
            tube(
                "camel",
                (-1.67 + 0.164 * j, -3.18, 1.44),
                (-1.67 + 0.164 * j, -3.18, 1.83),
                0.012,
                0.078,
                n=12,
            )
        bar(0, -3.48, 5.7, "walnut")
        b("silver", -1.19, -3.18, 1.34, 1.35, 0.22, 0.27)
    elif name in ("sunglass hut", "PANDORA", "BLUE NILE", "SWAROVSKI"):
        eyewear = name == "sunglass hut"
        if eyewear:
            for u in [-w / 2 + 0.31, w / 2 - 0.31]:
                b("celadon", u, 1.121, 2.19, 0.597, 0.131, 4.31)
        if name == "PANDORA":
            for u in [-w / 2 + 0.368, w / 2 - 0.368]:
                b("LED", u, 1.147, 2.21, 0.691, 0.06, 4.264)
            b("LED", 0, 1.136, 4.33, w, 0.061, 0.179)
        n = round(w / 1.28)
        for i in range(n):
            u = (i - (n - 1) / 2) * (w - 0.71) / n
            b(
                "bronze" if not eyewear else "iron",
                u,
                -5.451,
                1.67,
                (w - 0.8) / n,
                0.113,
                2.61,
            )
            b(
                "backlit" if not i % 3 else "cotton",
                u,
                -5.385,
                1.67,
                (w - 0.8) / n - 0.062,
                0.03,
                2.51,
            )
            for j in range(6 if eyewear else 3):
                z = 0.71 + (0.35 if eyewear else 0.61) * j
                b("silver", u, -5.22, z, (w - 0.8) / n, 0.33, 0.024)
                for k in (-1, 0, 1):
                    x = u + k * 0.292
                    if eyewear:
                        for s in [-1, 1]:
                            tube(
                                ["iron", "mocha", "marine"][(j + i) % 3],
                                (x + s * 0.051, -5.121, z + 0.077),
                                (x + s * 0.051, -5.086, z + 0.077),
                                0.045,
                                n=10,
                            )
                        b("bronze", x, -5.1, z + 0.094, 0.19, 0.023, 0.014)
                    else:
                        tube(
                            "blush" if name == "PANDORA" else "denim",
                            (x, -5.14, z),
                            (x, -5.14, z + 0.24),
                            0.063,
                            0.128,
                        )
                        tube(
                            "bronze",
                            (x, -5.023, z + 0.132),
                            (x, -5.021, z + 0.148),
                            0.029,
                        )
        for i in [-1, 1]:
            u = i * w * 0.262
            bar(u, -1.55, w * 0.309, "chalk" if not eyewear else "iron")
            pane("vitrine", u - w * 0.153, u + w * 0.153, -1.062, 1.206, 1.54)
            b("glass", u, -1.55, 1.54, w * 0.308, 0.972, 0.019)
            for j in range(6):
                x = u + (j - 2.5) * w * 0.044
                b(
                    "denim" if name == "BLUE NILE" else "oyster",
                    x,
                    -1.35,
                    1.269,
                    0.242,
                    0.241,
                    0.102,
                )
                tube("bronze", (x, -1.32, 1.357), (x, -1.31, 1.357), 0.039, n=10)
        text(name, 0, -5.054, 2.872, 0.26)
    elif name in ("SEPHORA", "Bath & Body Works", "DIOR", "JO MALONE"):
        dark = name == "SEPHORA"
        if dark:
            for s in [-1, 1]:
                for j in range(12):
                    b(
                        "chalk" if j % 2 else "iron",
                        s * (w / 2 - 0.651),
                        1.135,
                        (j + 0.5) * 0.365,
                        1.3,
                        0.113,
                        0.364,
                    )
        elif name == "Bath & Body Works":
            for i in range(48):
                for j in range(4):
                    b(
                        [["marine", "denim"], ["chalk", "marine"]][j % 2][i % 2],
                        (i - 23.5) * w / 48,
                        1.127,
                        3.39 + 0.29 * j,
                        w / 48,
                        0.009,
                        0.29,
                    )
            b("denim", gate, 1.15, 3.83, 6.2, 0.043, 0.713)
        n = round(span / 1.43)
        colors = {
            "SEPHORA": ["lacquer", "mocha", "blush", "burgundy", "oyster"],
            "Bath & Body Works": ["celadon", "blush", "marine", "saffron"],
            "DIOR": ["cotton", "blush", "oyster"],
            "JO MALONE": ["oyster", "iron", "camel"],
        }[name]
        for i in range(n):
            u = mid + (i - (n - 1) / 2) * (span - 0.73) / n
            b("iron" if dark else "chalk", u, -5.311, 1.53, 1.29, 0.43, 2.72)
            text(
                ["SKIN", "FRAGRANCE", "MAKEUP", "HAIR"][i % 4] if dark else name,
                u,
                -5.072,
                2.67,
                0.119,
                "LED" if dark else "iron",
            )
            for j in range(5):
                z = 0.573 + j * 0.384
                b("nickel", u, -4.91, z, 1.28, 0.43, 0.056)
                b("backlit", u, -4.71, z, 1.24, 0.05, 0.021)
                for k in range(8):
                    b(
                        colors[(i + j + k // 3) % len(colors)],
                        u + (k - 3.5) * 0.145,
                        -4.88,
                        z + 0.144,
                        0.113,
                        0.102,
                        0.206 - 0.061 * (k % 2),
                    )
        for i in range(round(span / 3.61)):
            u = mid + (i + 0.5) * span / round(span / 3.61) - span / 2
            d = -1.3 - 0.643 * (i % 2)
            bar(u, d, 1.962, "iron" if dark else "vein")
            for j in range(3):
                b(
                    "bronze",
                    u,
                    d + 0.23 - j * 0.236,
                    1.209 + 0.079 * j,
                    1.85,
                    0.21,
                    0.051,
                )
                for k in range(12):
                    bottle(
                        u + (k - 5.5) * 0.147,
                        d + 0.231 - j * 0.236,
                        1.24 + 0.08 * j,
                        colors[(i + j + k // 4) % len(colors)],
                    )
            if dark:
                b("lacquer", u, d + 0.482, 0.75, 1.621, 0.03, 0.306)
                text(
                    ["LIPS", "THE NEW EDIT", "GLOW", "BEST SELLERS", "CLEAN"][i % 5],
                    u,
                    d + 0.51,
                    0.75,
                    0.143,
                )
    elif name == "TUMI" or name == "MARC JACOBS":
        luggage = name == "TUMI"

        def case(u, d, z, k, scale):
            l = 0.503 * scale
            h = 0.703 * scale if luggage else 0.31
            b(k, u, d, z + h / 2, l, 0.282, h)
            for j in range(7 if luggage else 1):
                b(
                    "nickel" if luggage else "bronze",
                    u + (j - 3) * l * 0.126 if luggage else u,
                    d + 0.146,
                    z + h * 0.51,
                    0.013 if luggage else 0.18,
                    0.018,
                    h * 0.78 if luggage else 0.03,
                )
            for s in [-1, 1]:
                tube(
                    "silver" if luggage else k,
                    (u + s * 0.103, d, z + h),
                    (u + s * 0.103, d, z + h + (0.343 if luggage else 0.157)),
                    0.019,
                )
                if luggage:
                    tube(
                        "iron",
                        (u + s * l * 0.389, d - 0.038, z - 0.031),
                        (u + s * l * 0.389, d + 0.038, z - 0.031),
                        0.046,
                    )
            b(
                "iron" if luggage else k,
                u,
                d,
                z + h + (0.343 if luggage else 0.157),
                0.229,
                0.05,
                0.045,
            )
            if luggage:
                b("lacquer", u + 0.116, d + 0.171, z + h * 0.75, 0.059, 0.019, 0.122)

        for j in range(3):
            z = 0.21 + (0.994 if luggage else 0.699) * j
            b("iron" if luggage else "chalk", 0, -5, z, w, 0.71, 0.082)
            b("LED", 0, -4.642, z, w, 0.02, 0.024)
            n = int(w / 1.02)
            for i in range(n):
                case(
                    (i - (n - 1) / 2) * 0.98,
                    -4.95,
                    z + 0.119,
                    (
                        ["iron", "carbon", "marine", "nickel"][i % 4]
                        if luggage
                        else ["camel", "burgundy", "blush", "chalk"][i % 4]
                    ),
                    0.697,
                )
        for s in [-1, 1]:
            u = w * 0.316 * s
            for j in range(2):
                x = u + s * (j - 0.5) * 1.04
                b(
                    "basalt" if luggage else "vein",
                    x,
                    0.16,
                    0.364 - j * 0.092,
                    1.01,
                    0.91,
                    0.516 - j * 0.184,
                )
                case(
                    x,
                    0.16,
                    0.71 - j * 0.184,
                    (
                        ("nickel" if j else "iron")
                        if luggage
                        else ("denim" if j else "blush")
                    ),
                    1.31 - 0.37 * j,
                )
            for i in range(4):
                b("backlit", u + 0.31 * (i - 1.5), -0.59, 1.55, 0.028, 0.048, 2.88)
    elif name == "Apple":
        for k in range(6):
            b("LED", mid, -0.39 - 0.841 * k, h - 0.21, span - 0.41, 0.792, 0.035)
        for i in range(8):
            u = mid + (i - 3.5) * 4.41
            for d in [-0.81, -3.43]:
                table(u, d, 3.61)
                for j in range(6):
                    x = u + 0.49 * (j - 2.5)
                    b("silver", x, d, 1.013, 0.315, 0.231, 0.021)
                    b("iron", x, d - 0.076, 1.14, 0.305, 0.023, 0.226)
                    b(
                        ["marine", "saffron", "blush", "denim"][(i + j) % 4],
                        x,
                        d - 0.058,
                        1.14,
                        0.291,
                        0.017,
                        0.201,
                    )
    elif name in ("THE HENRY", "OAKBERRY"):
        henry = name == "THE HENRY"
        bar(mid, -3.461, span * 0.81, "walnut" if henry else "burgundy")
        for i in range(round(span / 2)):
            u = mid + (i + 0.5) * span / round(span / 2) - span / 2
            light(u, -2.863, 2.41, 0.183)
            if henry:
                tube("iron", (u, -0.82, 0.1), (u, -0.82, 0.89), 0.064)
                tube("deck", (u, -0.82, 0.88), (u, -0.82, 0.964), 0.481, n=19)
                for s in [-1, 1]:
                    b("celadon", u + 0.672 * s, -0.82, 0.521, 0.454, 0.512, 0.175)
                    b("walnut", u + 0.868 * s, -0.82, 0.724, 0.061, 0.517, 0.852)
                    for m in [-1, 1]:
                        b(
                            "bronze",
                            u + 0.672 * s,
                            -0.82 + m * 0.197,
                            0.3,
                            0.058,
                            0.042,
                            0.403,
                        )
                    tube(
                        "chalk",
                        (u + 0.217 * s, -0.82, 0.967),
                        (u + 0.217 * s, -0.82, 0.988),
                        0.151,
                        n=14,
                    )
                for j in range(10):
                    bottle(
                        u + (j - 4.5) * 0.156,
                        -3.521,
                        1.212,
                        ["olive", "mocha", "camel"][j % 3],
                    )
            else:
                menu(
                    ["AÇAÍ", "SMOOTHIES", "TOPPINGS", "BOWLS"][i % 4],
                    u,
                    -5.43,
                    2.24,
                    1.61,
                )
                for j in range(4):
                    tube(
                        "cotton",
                        (u - 0.36 + 0.26 * j, -3.31, 1.209),
                        (u - 0.36 + 0.26 * j, -3.31, 1.41),
                        0.072,
                        0.102,
                    )
    elif name == "NIKE":
        for i in range(19):
            u = (i - 9) * 0.682
            for j in range(6):
                z = 0.43 + j * 0.406
                b("iron", u, -5.16, z, 0.51, 0.331, 0.044)
                b("cotton", u, -5.1, z + 0.063, 0.344, 0.144, 0.057)
                tube(
                    ["flame", "chalk", "denim", "lacquer"][(i + j // 2) % 4],
                    (u - 0.111, -5.1, z + 0.166),
                    (u + 0.156, -5.1, z + 0.104),
                    0.093,
                    0.044,
                )
        for s in [-1, 1]:
            for j in range(4):
                u = s * (2.67 + j * 1.01)
                b("cement", u, -0.281, 0.263 + 0.12 * j, 0.931, 1.201, 0.33 + j * 0.24)
                tube("flame", (u, -0.38, 1.11 + 0.24 * j), (u, -0.38, h), 0.026)
                b("iron", u, -0.38, 1.11 + 0.24 * j, 0.51, 0.331, 0.035)
                tube(
                    "cotton",
                    (u - 0.119, -0.38, 1.24 + 0.24 * j),
                    (u + 0.149, -0.38, 1.19 + 0.24 * j),
                    0.099,
                    0.048,
                )
    else:
        # Apparel collections. Use tailored clothes on rails, folded denim
        # stacks, and a single room chart at the far end of the room.
        pane("room", -min(4, w * 0.35), min(4, w * 0.35), -5.49, 0.103, h - 0.184)
        jeans = name == "LEVI’S"
        if jeans:
            b("lacquer", gate, 1.153, 3.83, 2.95, 0.091, 0.951)
            text("LEVI’S", gate, 1.222, 3.82, 0.609, "LED", "Arial Bold")
        colors = (
            ["denim", "marine", "iron", "denim"]
            if jeans
            else (
                ["camel", "carbon", "iron", "oyster"]
                if name in ("KITON", "BOSS")
                else ["blush", "cotton", "marine", "camel"]
            )
        )
        for s in [-1, 1]:
            u = mid + span * s * 0.298
            table(u, -1.67, 2.74)
            for j in range(5):
                for i in range(3 + (j * 7) % 5):
                    x = u + (j - 2) * 0.484
                    b(
                        colors[j % 4],
                        x,
                        -1.66,
                        1.022 + i * 0.067,
                        0.411,
                        0.61,
                        0.062,
                        rng.uniform(-0.035, 0.035),
                    )
                    if jeans:
                        b(
                            "camel",
                            x + 0.096,
                            -1.349,
                            1.028 + i * 0.067,
                            0.109,
                            0.01,
                            0.04,
                        )
            for j in range(16):
                x = u + (j - 7.5) * 0.15
                k = colors[(j // 4) % 4]
                tube("bronze", (x, -3.58, 1.78), (x, -3.58, 2.01), 0.012)
                b(k, x, -3.58, 1.301, 0.117, 0.47, 1.052 if jeans else 0.933)
                for t in [-1, 1]:
                    tube(
                        k, (x, -3.58, 1.81), (x, -3.58 + t * 0.239, 1.62), 0.057, 0.073
                    )
            tube("bronze", (u - 1.32, -3.58, 2.01), (u + 1.32, -3.58, 2.01), 0.026)
            for t in [-1, 1]:
                tube(
                    "bronze",
                    (u + t * 1.31, -3.58, 0.1),
                    (u + t * 1.31, -3.58, 2.01),
                    0.026,
                )
            if name == "BOSS":
                b("backlit", u, -0.42, 1.48, 2.89, 0.055, 2.72)
                for i in range(7):
                    x = u - 1.29 + i * 0.412
                    tube("iron", (x, -0.37, 0.137), (x + 0.72, -0.37, 2.81), 0.036)
