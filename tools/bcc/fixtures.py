"""Window and fitting-room joinery. Dimensions in metres, local origin at the door."""

from math import pi, sin, cos


def dress(name, prog, span, h, mid, b, tube, p, a, text, table, light, bar, rng):
    def arch(x, y, z, r, finish):
        for k in range(16):
            t = k * pi / 16
            t1 = (k + 1) * pi / 16

            def pt(t, R):
                return p(x + R * cos(t), y, z + R * sin(t))

            a.quad(finish, pt(t, r), pt(t, r + 0.113), pt(t1, r + 0.113), pt(t1, r))
            a.quad(
                finish,
                pt(t, r),
                pt(t1, r),
                p(x + r * cos(t1), y - 0.18, z + r * sin(t1)),
                p(x + r * cos(t), y - 0.18, z + r * sin(t)),
            )
        for s in (-1, 1):
            b(
                finish,
                x + s * (r + 0.056),
                y - 0.09,
                (z + 0.1) / 2,
                0.112,
                0.18,
                z - 0.1,
            )

    def garment(x, y, z, color, l):
        # Closed, fluted hem, a tapering shoulder and a folded collar.
        folds = []
        for i, (w, d, drop) in enumerate(
            [
                (0.055, 0.07, 0),
                (0.092, 0.236, 0.117),
                (0.064, 0.18, l * 0.51),
                (0.105, 0.214, l),
            ]
        ):
            for j in range(12):
                t = j * pi / 6
                folds.append(
                    p(
                        x + w * cos(t) * (1 + 0.22 * cos(4 * t)),
                        y + d * sin(t),
                        z - drop + 0.009 * sin(t * 3 + i),
                    )
                )
        a.add(
            (
                "cloth_" + color
                if color
                in (
                    "denim",
                    "iron",
                    "carbon",
                    "camel",
                    "blush",
                    "marine",
                    "mocha",
                    "oyster",
                    "chalk",
                    "olive",
                    "saffron",
                    "cotton",
                    "oxblood",
                    "lacquer",
                    "burgundy",
                    "celadon",
                )
                else color
            ),
            folds,
            [
                (i + j, i + 12 + j, i + 12 + (j + 1) % 12, i + (j + 1) % 12)
                for i in (0, 12, 24)
                for j in range(12)
            ]
            + [tuple(range(12)), tuple(reversed(range(36, 48)))],
        )
        tube("bronze", (x, y, z), (x, y, z + 0.129), 0.009, n=5)

    def rack(x, y, w, palette):
        b("basalt", x, y, 0.167, w, 0.565, 0.126)
        for t in [-1, 1]:
            tube(metal, (x + t * w * 0.48, y, 0.21), (x + t * w * 0.48, y, 2.09), 0.019)
        tube(metal, (x - w / 2, y, 2.09), (x + w / 2, y, 2.09), 0.022)
        n = max(3, int(w / 0.205))
        for j in range(n):
            garment(
                x + (j - (n - 1) / 2) * 0.201,
                y,
                1.962,
                palette[(j // 3) % len(palette)],
                rng.uniform(0.83, 1.13),
            )

    def lounge(x, d):
        b("walnut", x, d, 0.24, 2.38, 0.93, 0.242)
        b("mocha", x, d - 0.39, 0.646, 2.41, 0.217, 0.715)
        for s in [-1, 1]:
            b("mocha", x + s * 1.154, d, 0.491, 0.174, 0.89, 0.461)
            b("camel", x + s * 0.529, d + 0.033, 0.431, 1.044, 0.677, 0.164)
            b("oxblood", x + s * 0.524, d - 0.204, 0.691, 1.022, 0.242, 0.512)
        tube("stone", (x, d + 0.99, 0.107), (x, d + 0.99, 0.45), 0.343, n=20)
        tube("vein", (x, d + 0.99, 0.441), (x, d + 0.99, 0.518), 0.492, n=24)

    def machine(x, y, z):
        b("iron", x, y, z + 0.028, 0.48, 0.206, 0.055)
        b("carbon", x + 0.121, y, z + 0.15, 0.085, 0.101, 0.235)
        b("carbon", x - 0.031, y, z + 0.26, 0.387, 0.104, 0.075)
        tube("silver", (x - 0.19, y, z + 0.05), (x - 0.19, y, z + 0.249), 0.009, n=5)
        for i in range(12):
            t = i * pi / 6
            tube(
                "iron",
                (x + 0.21, y + 0.088 * cos(t), z + 0.258 + 0.088 * sin(t)),
                (
                    x + 0.21,
                    y + 0.088 * cos(t + pi / 6),
                    z + 0.258 + 0.088 * sin(t + pi / 6),
                ),
                0.011,
                n=4,
            )

    house = {
        "JOHN VARVATOS": ("carbon", "iron", "oxblood", "mocha"),
        "ZADIG & VOLTAIRE": ("chalk", "cotton", "denim", "blush"),
        "KITON": ("walnut", "denim", "camel", "oyster"),
        "BOSS": ("carbon", "iron", "nickel", "camel"),
        "120% LINO": ("deck", "oyster", "cotton", "celadon"),
        "lululemon": ("deck", "oxblood", "iron", "blush"),
        "ALLSAINTS": ("cement", "carbon", "denim", "mocha"),
        "Aritzia": ("stone", "oyster", "olive", "iron"),
        "LEVI’S": ("walnut", "denim", "marine", "iron"),
        "alo": ("vein", "oyster", "chalk", "iron"),
        "REISS": ("walnut", "oyster", "camel", "carbon"),
        "INDOCHINO": ("marine", "denim", "cotton", "carbon"),
        "LACOSTE": ("chalk", "olive", "cotton", "marine"),
        "Saks Fifth Avenue": ("vein", "oyster", "denim", "cotton"),
        "7 For All Mankind": ("cement", "marine", "denim", "iron"),
    }
    wood, one, two, three = house.get(
        name,
        (
            rng.choice(["stone", "walnut", "deck", "cement", "vein"]),
            rng.choice(["denim", "iron", "marine", "olive"]),
            rng.choice(["camel", "oyster", "blush"]),
            rng.choice(["cotton", "burgundy", "saffron"]),
        ),
    )
    metal = "bronze" if wood in ("walnut", "vein", "stone") else "nickel"
    colors = [one, two, three]
    cinema = name in ("CMX CINEMAS", "CMX STONE", "THE ESCAPE GAME", "PUTTSHACK")
    food = prog == 16 or name in (
        "Casa Tua Cucina",
        "CAFE AMERICANO",
        "NESPRESSO",
        "MOTEK",
        "RODILLA",
    )
    wear = prog == 12 or name in house or name in ("ZARA", "H&M")
    # Alternate solid reveals and inset openings rather than a panorama behind glass.
    n = max(2, round(span / rng.uniform(2.04, 3.25)))
    pitch = (span - 0.45) / n
    for i in range(n):
        x = mid + (i - (n - 1) * 0.5) * pitch
        w = pitch - 0.088
        b(wood, x, -5.491, h * 0.5, w, 0.133, h - 0.245)
        b(metal, x - w * 0.5, -5.37, h * 0.5, 0.025, 0.127, h - 0.24)
        b("backlit", x, -5.323, h - 0.247, w, 0.184, 0.023)
        if name == "Aritzia":
            b("camel", x, -5.39, 1.134, 1.32, 0.075, 2.065)
            arch(x, -5.17, 2.038, 0.679, "stone")
        elif cinema:
            # Backlit attraction boards and brass ticket slots.
            b("iron", x, -5.293, 1.571, 1.34, 0.204, 2.28)
            b(colors[i % 3], x, -5.174, 1.617, 1.204, 0.025, 2.01)
            for j in range(5):
                b(
                    "bronze",
                    x - 0.429 + j * 0.223,
                    -5.15,
                    1.731,
                    0.09,
                    0.015,
                    0.41 + 0.338 * sin(i + j),
                )
            text(str(i + 1).zfill(2), x, -5.14, 1.023, 0.229, "backlit")
        elif food:
            b("iron", x, -5.294, 2.135, w * 0.855, 0.183, 1.145)
            for j in range(6):
                b(
                    "oyster",
                    x - 0.09,
                    -5.182,
                    2.36 - 0.116 * j,
                    w * rng.uniform(0.38, 0.6),
                    0.02,
                    0.018,
                )
                b("oyster", x + w * 0.34, -5.182, 2.36 - 0.116 * j, 0.083, 0.02, 0.019)
            light(x, -3.37, 2.41, 0.217)
        elif wear and name not in ("LEVI’S", "ALLSAINTS") and i % 3 != 2:
            rack(x, -4.767, min(2.5, w * 0.87), colors[i % 3 :] + colors[: i % 3])
        else:
            for j in range(3):
                z = 0.568 + 0.615 * j
                b(wood, x, -5.073, z, w, 0.68, 0.067)
                b("backlit", x, -4.738, z - 0.032, w, 0.018, 0.014)
                for q in [-1, 0, 1]:
                    u = x + q * min(0.568, w * 0.307)
                    k = colors[(i + j + q) % 3]
                    if name == "ALLSAINTS":
                        machine(u, -4.944, z + 0.05)
                    elif wear:
                        for layer in range(3 + j % 2):
                            b(
                                k,
                                u,
                                -4.974,
                                z + 0.073 + layer * 0.073,
                                0.365,
                                0.427,
                                0.067,
                                rng.uniform(-0.048, 0.048),
                            )
                    elif prog == 17:
                        b("oyster", u, -4.955, z + 0.15, 0.227, 0.203, 0.22)
                        tube(
                            metal,
                            (u, -4.865, z + 0.19),
                            (u, -4.813, z + 0.19),
                            0.09,
                            n=16,
                        )
                        tube(
                            "iron",
                            (u, -4.81, z + 0.19),
                            (u, -4.801, z + 0.19),
                            0.072,
                            n=16,
                        )
                    elif prog == 13:
                        b(k, u, -4.954, z + 0.182, 0.334, 0.212, 0.28)
                        for s in (-1, 1):
                            tube(
                                metal,
                                (u + s * 0.089, -4.922, z + 0.278),
                                (u + s * 0.089, -4.922, z + 0.44),
                                0.012,
                                n=5,
                            )
                        b(k, u, -4.922, z + 0.44, 0.195, 0.024, 0.032)
                    else:
                        tube(
                            k,
                            (u, -4.925, z + 0.034),
                            (u, -4.925, z + 0.274),
                            0.11,
                            0.082,
                            n=8,
                        )
                        tube(
                            metal,
                            (u, -4.925, z + 0.275),
                            (u, -4.925, z + 0.323),
                            0.055,
                            n=8,
                        )
    if name == "LEVI’S":
        b("lacquer", 0, 1.153, 3.83, 2.95, 0.091, 0.951)
        text(name, 0, 1.222, 3.82, 0.609, "LED", "Arial Bold")
    if name == "BOSS":
        for side in [-1, 1]:
            u = mid + side * span * 0.3
            b("backlit", u, -0.42, 1.48, 2.89, 0.055, 2.72)
            for j in range(6):
                x = u - 1.289 + j * 0.403
                tube("iron", (x, -0.37, 0.137), (x + 0.72, -0.37, 2.81), 0.036)
    if food or cinema:
        bar(mid, -3.39, span * 0.77, wood)
        for i in range(round(span / 0.28)):
            b(
                "ipe",
                mid + (i - (round(span / 0.28) - 1) * 0.5) * 0.213,
                -2.94,
                0.66,
                0.077,
                0.064,
                0.788,
            )
        for s in (-1, 1):
            u = mid + s * span * 0.29
            b("iron", u, -3.37, 1.393, 0.469, 0.183, 0.414)
            b("marine", u, -3.269, 1.417, 0.41, 0.021, 0.272)
    slots = max(2, round(span / 3.5))
    for i in range(slots):
        x = mid + span * ((i + 0.5) / slots - 0.5)
        if abs(x) < 1.85 or abs(x - mid) > span * 0.5 - 1.32:
            continue
        if name == "Aritzia" and i in (1, slots - 2):
            lounge(x, -2.18)
        elif food or cinema:
            if i % 2:
                continue
            b("walnut", x, -1.025, 0.78, 1.367, 0.765, 0.102)
            for s in (-1, 1):
                tube(
                    "iron",
                    (x + s * 0.53, -1.025, 0.102),
                    (x + s * 0.53, -1.025, 0.745),
                    0.033,
                )
                b("camel", x + s * 0.925, -1.025, 0.533, 0.527, 0.51, 0.151)
                b("walnut", x + s * 1.165, -1.025, 0.721, 0.082, 0.51, 0.74)
        elif wear and (i % 2 == 0 or name in ["JOHN VARVATOS", "ALLSAINTS"]):
            rack(x, -1.51 - 0.75 * (i % 3), 2.039, colors[::-1])
        elif wear:
            table(x, -1.33, 2.256)
            for j in range(4):
                for k in range(2 + (i + j) % 4):
                    b(
                        colors[j % 3],
                        x + 0.467 * (j - 1.5),
                        -1.315,
                        1.032 + k * 0.075,
                        0.412,
                        0.554,
                        0.072,
                    )
        else:
            bar(x, -1.773, 1.92, wood)
            b("vitrine", x, -1.77, 1.373, 2.03, 0.965, 0.336)
            for j in range(4):
                b(
                    colors[j % 3],
                    x + (j - 1.5) * 0.431,
                    -1.786,
                    1.293,
                    0.297,
                    0.387,
                    0.136,
                )
    if name in ("JOHN VARVATOS", "KITON", "ZADIG & VOLTAIRE", "REISS", "Aritzia"):
        for s in (-1, 1):
            x = s * (span * 0.5 - 0.2)
            for j in range(8):
                b(wood, x, -0.55 - 0.602 * j, h / 2, 0.104, 0.592, h - 0.25)
                b(
                    "backlit",
                    x - s * 0.057,
                    -0.55 - 0.602 * j,
                    h - 0.26,
                    0.017,
                    0.572,
                    0.021,
                )
