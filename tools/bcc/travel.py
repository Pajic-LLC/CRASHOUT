"""Shop-local patterns for leather goods and luggage, in metres."""

from math import cos, sin, pi


def furnish(name, w, h, a, b, tube, p, text, till):
    # Rings in the X/Z plane. The shop's local depth axis points towards the viewer.
    def shell(k, x, y, z, l, d, t, r, flare=0):
        verts = []
        faces = []
        bevel = min(d * 0.25, 0.025)
        for depth, trim in [
            (-d / 2, bevel),
            (-d / 2 + bevel, 0),
            (d / 2 - bevel, 0),
            (d / 2, bevel),
        ]:
            for i in range(4):
                sx, sz = ((1, 1), (-1, 1), (-1, -1), (1, -1))[i]
                for j in range(4):
                    angle = (i + j / 3) * pi / 2
                    u = sx * (l / 2 - r) + cos(angle) * (r - trim)
                    v = sz * (t / 2 - r) + sin(angle) * (r - trim)
                    verts.append(
                        p(x + u * (1 + flare * v / t), y + depth, z + t / 2 + v)
                    )
        for base in (0, 16, 32):
            for i in range(16):
                u, v = base + i, base + (i + 1) % 16
                faces.append((u, v, v + 16, u + 16))
        a.add(k, verts, faces + [tuple(reversed(range(16))), tuple(range(48, 64))])

    def arch(k, x, y, z, r):
        for j in range(10):

            def at(i):
                return x + r * cos(i * pi / 10), y, z + 1.38 * r * sin(i * pi / 10)

            tube(k, at(j), at(j + 1), 0.012, n=6)

    def bag(x, y, z, k, style):
        from merchandise import hide

        k = hide(k)
        pack = style == 0
        l, t, d = [(0.354, 0.465, 0.205), (0.481, 0.315, 0.165), (0.316, 0.214, 0.135)][
            style
        ]
        shell(k, x, y, z, l, d, t, 0.091 if pack else 0.044, -0.17 if pack else 0.18)
        f = y + d / 2
        if pack:
            shell(k, x, f + 0.022, z + 0.054, l * 0.83, 0.065, 0.201, 0.043)
            b("iron", x, f + 0.056, z + 0.207, l * 0.69, 0.009, 0.013)
            b("nickel", x + 0.088, f + 0.066, z + 0.191, 0.012, 0.018, 0.036)
            for s in (-1, 1):
                tube(
                    "iron",
                    (x + s * 0.06, y - 0.07, z + t - 0.021),
                    (x + s * 0.119, y - 0.124, z + 0.067),
                    0.026,
                )
        else:
            for s in (-1, 1):
                arch(k, x, y + s * (d * 0.5 - 0.008), z + t - 0.01, l * 0.244)
                for side in (-1, 1):
                    b(
                        k,
                        x + side * l * 0.244,
                        y + s * d * 0.5,
                        z + t - 0.036,
                        0.024,
                        0.022,
                        0.072,
                    )
            b("bronze", x, f + 0.006, z + t * 0.51, 0.085, 0.012, 0.019)
        b("nickel", x, f + 0.007, z + t * 0.822, 0.063, 0.013, 0.018)

    def roller(x, y, z, k, s, style):
        l, t, d = 0.48 * s, 0.695 * s, 0.29 * s
        for side in (-1, 1):
            for v in (-1, 1):
                X = x + side * l * 0.384
                Y = y + v * d * 0.344
                tube(
                    "iron",
                    (X - 0.026, Y, z + 0.033),
                    (X + 0.026, Y, z + 0.033),
                    0.033,
                    n=9,
                )
                tube(
                    "nickel",
                    (X - 0.028, Y, z + 0.033),
                    (X + 0.028, Y, z + 0.033),
                    0.014,
                    n=8,
                )
            b("iron", x + side * l * 0.39, y, z + 0.067, 0.062, d * 0.84, 0.025)
        z += 0.074
        from merchandise import hide

        if style % 2 == 0:
            k = hide(k)
        shell(k, x, y, z, l, d, t, 0.065)
        shell("iron", x, y, z - 0.003, l + 0.008, 0.034, t + 0.006, 0.068)
        face = y + d / 2
        if style % 3 == 0:
            shell(k, x, face + 0.021, z + 0.061, l * 0.84, 0.086, t * 0.61, 0.046)
            b("carbon", x, face + 0.066, z + t * 0.54, l * 0.69, 0.009, 0.014)
            b(
                "nickel",
                x - 0.093,
                face + 0.072,
                z + t * 0.54 - 0.018,
                0.011,
                0.015,
                0.041,
            )
        else:
            for j in range(-4, 5):
                if j == 0:
                    continue
                X = x + j * l * 0.092
                tube(
                    k,
                    (X, face - 0.004, z + 0.045),
                    (X, face - 0.004, z + t - 0.045),
                    0.015,
                    n=6,
                )
        b("nickel", x, face + 0.015, z + t * 0.84, 0.093, 0.013, 0.032)
        rise = (0.065, 0.158, 0.31)[style % 3]
        for side in (-1, 1):
            X = x + side * 0.083
            tube(
                "silver",
                (X, y - 0.041, z + t),
                (X, y - 0.041, z + t + rise),
                0.012,
                n=6,
            )
        shell("iron", x, y - 0.041, z + t + rise - 0.019, 0.228, 0.049, 0.045, 0.021)
        if style % 2:
            tube(
                "mocha",
                (x + 0.083, y - 0.041, z + t + rise - 0.015),
                (x + l * 0.297, face + 0.019, z + t * 0.84),
                0.006,
                n=5,
            )
            b(
                "lacquer",
                x + l * 0.297,
                face + 0.021,
                z + t * 0.774,
                0.044,
                0.014,
                0.091,
            )

    travel = name == "TUMI"
    metal = "nickel" if travel else "bronze"
    base = "walnut" if travel else "vein"
    colors = (
        ("carbon", "oyster", "marine", "iron", "olive", "nickel", "mocha")
        if travel
        else ("camel", "burgundy", "blush", "chalk", "denim", "olive")
    )
    # Vary cabinet height and shelf spacing by product family.
    pitch = (w - 0.54) / 5
    for j in range(5):
        u = (j - 2) * pitch
        b(base, u, -5.55, 1.69, pitch - 0.026, 0.094, 3.15)
        b("iron" if travel else "chalk", u, -5.49, 1.59, pitch - 0.104, 0.061, 2.793)
        if j == 2:
            b(
                "walnut" if travel else "blush",
                u,
                -5.434,
                1.74,
                pitch - 0.12,
                0.07,
                2.11,
            )
            text(
                "TUMI" if travel else "MARC JACOBS",
                u,
                -5.381,
                2.15,
                0.268 if travel else 0.135,
            )
            b(
                "lacquer" if travel else "bronze",
                u,
                -5.381,
                1.943,
                pitch * 0.31,
                0.023,
                0.019,
            )
            levels = [0.244, 1.075]
        elif travel and j in (0, 3):
            levels = [0.237, 1.443]
        else:
            levels = [0.24, 0.949, 1.654, 2.365]
        for side in (-1, 1):
            b(metal, u + side * (pitch * 0.5 - 0.05), -5.304, 1.591, 0.028, 0.46, 2.86)
            b("LED", u + side * (pitch * 0.5 - 0.079), -5.13, 1.59, 0.016, 0.026, 2.81)
        for row, z in enumerate(levels):
            b(base, u, -5.098, z, pitch - 0.125, 0.642, 0.055)
            b("backlit", u, -4.772, z - 0.017, pitch - 0.162, 0.021, 0.013)
            b("nickel", u, -4.758, z + 0.011, pitch - 0.17, 0.028, 0.021)
            qty = (
                1
                if row == 1 and j == 2
                else 2 if (j + row) % 3 or travel and j in (0, 3) else 3
            )
            for i in range(qty):
                X = u + (i - (qty - 1) / 2) * (pitch - 0.175) / qty
                key = j * 5 + row * 2 + i
                k = colors[(key + row) % len(colors)]
                if travel and j in (0, 3):
                    roller(X, -5.095, z + 0.03, k, (0.814, 1.032, 0.92)[key % 3], key)
                else:
                    bag(
                        X,
                        -5.112,
                        z + 0.03,
                        k,
                        (
                            (row + j + i) % (2 if travel else 3)
                            if travel
                            else 1 + (key % 2)
                        ),
                    )
    for side in (-1, 1):
        u = w * 0.317 * side
        # Place the service counter and display island outside the door corridor.
        b(base, u, -2.66, 0.563, 1.52, 0.824, 0.885 if side < 0 else 0.62)
        b("iron", u, -2.66, 0.194, 1.46, 0.762, 0.18)
        surface = 1.045 if side < 0 else 0.915
        b("vein" if travel else "chalk", u, -2.66, surface, 1.611, 0.914, 0.084)
        b("backlit", u, -2.232, surface - 0.058, 1.53, 0.014, 0.018)
        if side < 0:
            till(u - 0.392, -2.686, surface + 0.043)
            if travel:
                text("PERSONALIZATION", u, -2.229, 0.694, 0.086, "cotton")
                b("iron", u + 0.34, -2.77, 1.29, 0.067, 0.065, 0.4)
                b("nickel", u + 0.34, -2.667, 1.482, 0.18, 0.276, 0.068)
                tube("bronze", (u + 0.34, -2.59, 1.35), (u + 0.34, -2.59, 1.46), 0.045)
                for i in range(6):
                    b(
                        colors[i],
                        u + 0.108 + i * 0.083,
                        -2.51,
                        1.097,
                        0.072,
                        0.124,
                        0.015,
                    )
        else:
            for j in range(3):
                bag(
                    u + (j - 1) * 0.46,
                    -2.64,
                    surface + 0.044,
                    colors[4 - j],
                    j if travel else 2 - j % 2,
                )
        for j in range(2):
            x = u + side * (j - 0.5) * 1.04
            top = 0.68 - j * 0.186
            b(base, x, 0.16, (top + 0.1) / 2, 1.01, 0.91, top - 0.1)
            if travel:
                roller(
                    x, 0.16, top, ("nickel" if j else "iron"), 1.19 - 0.283 * j, 2 + j
                )
            else:
                bag(x, 0.16, top, ("denim" if j else "blush"), 1 + j)
        for j in range(4):
            b("backlit", u + 0.31 * (j - 1.5), -0.59, 1.55, 0.028, 0.048, 2.88)
