"""Original, metre-scale shop props. Coordinates are relative to the storefront.
The basis p(u, d, z) reverses handedness. Reverse the loft sides once here.
"""

import math
from math import cos, sin, pi
from kit import palette


def hide(k):
    return "hide_" + k if "hide_" + k in palette else "hide_carbon"


def cloth(k):
    return "cloth_" + k if "cloth_" + k in palette else "cloth_oyster"


class Display:
    def __init__(self, a, p, b, tube):
        self.a, self.p, self.b, self.tube = a, p, b, tube

    def rings(self, k, rings, smooth=True, seal=True):
        n = len(rings[0])
        verts = [self.p(*v) for section in rings for v in section]
        faces = [
            (i + j, i + n + j, i + n + (j + 1) % n, i + (j + 1) % n)
            for i in range(0, len(verts) - n, n)
            for j in range(n)
        ]
        if smooth:
            self.a.smooth.append((len(self.a.f), len(faces)))
        if seal:
            faces.extend(
                (tuple(range(n)), tuple(reversed(range(len(verts) - n, len(verts)))))
            )
        self.a.add(k, verts, faces)

    def profile(self, k, x, y, z, sections, n=14, wave=0, phase=0):
        # height, half-width, half-depth, horizontal and depth offset
        rings = []
        for h, w, d, u, v in sections:
            row = []
            for j in range(n):
                t = 2 * pi * j / n
                f = 1 + wave * (
                    sin(5 * t + h * 1.83 + phase) + 0.42 * sin(3 * t - h * 2.3)
                )
                row.append((x + u + w * cos(t) * f, y + v + d * sin(t) * f, z + h))
            rings.append(row)
        self.rings(k, rings)

    def shoe(self, x, y, z, k, sport=False, angle=0, detail=True, model=0):
        """A lasted upper with a shaped heel, welt, toe box, opening and vamp."""
        c, s = cos(angle), sin(angle)

        def q(u, d, h):
            return (x + c * u - s * d, y + s * u + c * d, z + h)

        # Distinct arch narrowing, ball of foot and toe spring.
        outline = [
            (-0.149, 0.023, 0.103),
            (-0.134, 0.045, 0.109),
            (-0.097, 0.049, 0.096),
            (-0.058, 0.042, 0.087),
            (-0.019, 0.041, 0.113),
            (0.026, 0.05, 0.086),
            (0.071, 0.059, 0.062),
            (0.117, 0.051, 0.051),
            (0.147, 0.029, 0.045),
            (0.153, 0.009, 0.04),
        ]
        # Vary the last itself, including collar and heel, before raising the upper.
        tall = model in (1, 4)
        slip = model in (2, 3) and not sport
        sole = "iron" if not sport or model == 4 else "chalk"
        edge = "cotton" if sport else hide("mocha")
        trim = (
            cloth("carbon")
            if sport and k in ("chalk", "cotton", "oyster", "camel")
            else "cotton" if sport else hide("oxblood" if k == "camel" else "camel")
        )
        if tall:
            outline = [
                (
                    u,
                    d * (1.08 if u < 0 else 1),
                    h
                    + (0.098 if model == 1 else 0.062)
                    * min(1, max(0, (0.015 - u) * 19)),
                )
                for u, d, h in outline
            ]
        elif slip:
            outline = [
                (u, d * (1.085 if u > 0.06 else 1), h * 0.76) for u, d, h in outline
            ]
        elif sport and model == 3:
            outline = [
                (u, d * 1.06, h * (1.14 if u > 0 else 0.87)) for u, d, h in outline
            ]

        def shell(mat, sections):
            loops = []
            for deflate, lift, up in sections:
                row = []
                for sign in (-1, 1):
                    for u, d, h in (outline if sign < 0 else reversed(outline)):
                        rise = max(0, u - 0.084) * 0.169
                        arch = max(0, 1 - abs(u + 0.038) * 15) * 0.012
                        row.append(
                            q(
                                u * (1 - deflate * 0.13),
                                sign * d * (1 - deflate),
                                lift + rise + arch + up * h,
                            )
                        )
                loops.append(row)
            self.rings(mat, loops)

        shell(
            sole, [(0.054, 0, 0), (0, 0.005, 0), (0.018, 0.023 if sport else 0.014, 0)]
        )
        shell(edge, [(0, 0.014, 0), (0.013, 0.022 if not sport else 0.029, 0)])
        shell(
            cloth(k) if sport else hide(k),
            [
                (0.038, 0.024 if sport else 0.018, 0),
                (0.092, 0.021, 0.36),
                (0.234, 0.015, 0.77),
                (0.443, 0.009, 0.95),
            ],
        )

        def bar(m, u, d, h, U, D, H, r):
            self.tube(m, q(u, d, h), q(U, D, H), r, n=6)

        collar = 0.096 + (
            0.092
            if model == 1
            else 0.058 if tall else -0.021 if slip else -0.012 if model == 3 else 0
        )
        bar("iron", -0.114, 0, collar + 0.008, -0.067, 0, collar, 0.023)
        if not detail:
            return
        if slip:
            bar(trim, 0.016, -0.038, 0.076, 0.016, 0.038, 0.076, 0.008)
            bar("bronze", 0.018, -0.02, 0.083, 0.018, 0.02, 0.083, 0.004)
            if model == 3:
                for d in (-0.011, 0.011):
                    bar(hide("mocha"), 0.021, d, 0.083, 0.061, d, 0.065, 0.006)
        else:
            for j in range(5):
                u = -0.019 + 0.014 * j
                h = 0.128 - 0.007 * j + (0.054 * max(0, 1 - j * 0.37) if tall else 0)
                bar(
                    "cotton" if sport else "iron",
                    u,
                    -0.024,
                    h,
                    u + 0.011,
                    0.024,
                    h - 0.005,
                    0.0029,
                )
        for side in (-1, 1):
            if sport:
                # Contrasting eye stay and heel counter with a separate toe guard.
                bar(
                    trim,
                    -0.126,
                    side * 0.047,
                    0.048,
                    -0.073,
                    side * 0.048,
                    0.066,
                    0.009,
                )
                bar(
                    trim,
                    -0.073,
                    side * 0.048,
                    0.066,
                    -0.024,
                    side * 0.042,
                    0.042,
                    0.009,
                )
                bar(
                    trim, -0.024, side * 0.042, 0.042, 0.048, side * 0.051, 0.071, 0.008
                )
                bar(trim, 0.062, side * 0.056, 0.041, 0.119, side * 0.046, 0.043, 0.006)
                if tall:
                    bar(
                        trim,
                        -0.123,
                        side * 0.044,
                        collar,
                        -0.054,
                        side * 0.041,
                        collar - 0.008,
                        0.01,
                    )
            else:
                bar(
                    hide(k),
                    -0.076,
                    side * 0.038,
                    0.034,
                    -0.01,
                    side * 0.038,
                    0.071,
                    0.003,
                )
                if tall:
                    bar(
                        "iron",
                        -0.109,
                        side * 0.05,
                        0.072,
                        -0.103,
                        side * 0.044,
                        collar - 0.006,
                        0.011,
                    )
                if slip:
                    bar(
                        trim,
                        0.033,
                        side * 0.039,
                        0.056,
                        0.105,
                        side * 0.035,
                        0.051,
                        0.002,
                    )
        if model == 0:
            bar(trim, 0.077, -0.042, 0.063, 0.077, 0.042, 0.063, 0.002)

    def folded(self, x, y, z, k, layer):
        # Rounded corners and a second, tucked return on the customer side.
        m = cloth(k)

        def loop(w, d, h):
            return [
                (
                    x + w * math.copysign(abs(cos(t)) ** 0.32, cos(t)),
                    y + d * math.copysign(abs(sin(t)) ** 0.32, sin(t)),
                    z + h,
                )
                for t in (pi * i / 8 for i in range(16))
            ]

        self.rings(
            m,
            [
                loop(0.168, 0.199, -0.035),
                loop(0.184, 0.215, -0.012),
                loop(0.179, 0.213, 0.018),
                loop(0.16, 0.199, 0.035),
            ],
        )
        self.tube(
            m,
            (x - 0.126, y + 0.21, z + 0.003),
            (x + 0.118, y + 0.21, z + 0.003),
            0.009,
            n=6,
        )
        if layer == 2:
            self.b("oyster", x + 0.085, y + 0.214, z, 0.034, 0.008, 0.037)

    def handbag(self, x, y, z, k, style):
        """Gusseted shoulder bag with rolled handle, flap seam and clasp."""
        m = hide(k)
        w = [0.141, 0.168, 0.127][style % 3]
        if style % 3 == 1:
            # Open trapezoidal tote with two long straps and reinforced base.
            self.profile(
                m,
                x,
                y,
                z,
                [
                    (0, 0.129, 0.058, 0, 0),
                    (0.02, 0.145, 0.069, 0, 0),
                    (0.196, 0.18, 0.065, 0, 0),
                    (0.218, 0.186, 0.064, 0, 0),
                ],
                20,
            )
            self.profile(
                "iron",
                x,
                y,
                z,
                [(0.217, 0.169, 0.052, 0, 0), (0.22, 0.174, 0.053, 0, 0)],
                16,
            )
            for d in (-0.041, 0.041):
                for side in (-1, 1):
                    self.tube(
                        m,
                        (x + side * 0.091, y + d, z + 0.202),
                        (x + side * 0.068, y + d, z + 0.324),
                        0.007,
                        n=6,
                    )
                    self.tube(
                        "bronze",
                        (x + side * 0.089, y + d, z + 0.215),
                        (x + side * 0.086, y + d, z + 0.236),
                        0.01,
                        n=8,
                    )
                for j in range(8):

                    def arc(i):
                        return (
                            x + 0.068 * cos(i * pi / 8),
                            y + d,
                            z + 0.324 + 0.047 * sin(i * pi / 8),
                        )

                    self.tube(m, arc(j), arc(j + 1), 0.007, n=6)
            self.b("bronze", x, y + 0.069, z + 0.155, 0.054, 0.006, 0.012)
            return
        if style % 3 == 2:
            # Crescent purse, piped edge and short shoulder strap.
            self.profile(
                m,
                x,
                y,
                z,
                [
                    (0, 0.067, 0.031, 0, 0),
                    (0.015, 0.106, 0.05, 0, 0),
                    (0.055, 0.136, 0.055, 0, 0),
                    (0.122, 0.148, 0.045, 0, 0),
                    (0.144, 0.135, 0.032, 0, 0),
                ],
                18,
            )
            for i in range(12):

                def handle(j):
                    return (
                        x + 0.135 * cos(j * pi / 12),
                        y,
                        z + 0.132 + 0.125 * sin(j * pi / 12),
                    )

                self.tube(
                    "bronze" if style % 2 else m, handle(i), handle(i + 1), 0.005, n=6
                )
            for side in (-1, 1):
                self.tube(
                    m,
                    (x, y + 0.057, z + 0.049),
                    (x + side * 0.119, y + 0.029, z + 0.112),
                    0.005,
                    n=6,
                )
            self.tube(
                "bronze",
                (x, y + 0.053, z + 0.069),
                (x, y + 0.064, z + 0.069),
                0.017,
                n=12,
            )
            return
        self.profile(
            m,
            x,
            y,
            z,
            [
                (0, w * 0.85, 0.05, 0, 0),
                (0.017, w, 0.068, 0, 0),
                (0.141, w * 0.98, 0.058, 0, 0),
                (0.187, w * 0.91, 0.043, 0, 0),
                (0.203, w * 0.82, 0.028, 0, 0),
            ],
            16,
        )
        self.profile(
            m,
            x,
            y + 0.012,
            z,
            [
                (0.102, w * 0.92, 0.053, 0, 0),
                (0.146, w, 0.056, 0, 0),
                (0.194, w * 0.93, 0.04, 0, 0),
            ],
            16,
        )
        for i in range(10):

            def pt(j):
                t = j * pi / 10
                return (x + w * 0.575 * cos(t), y + 0.02, z + 0.186 + 0.109 * sin(t))

            self.tube(m, pt(i), pt(i + 1), 0.009, n=6)
        for s in (-1, 1):
            self.tube(
                "bronze",
                (x + s * w * 0.575, y + 0.026, z + 0.162),
                (x + s * w * 0.575, y + 0.026, z + 0.2),
                0.011,
                n=8,
            )
        self.b("bronze", x, y + 0.072, z + 0.113, 0.041, 0.009, 0.028)
        self.b("iron", x, y + 0.078, z + 0.113, 0.018, 0.005, 0.007)

    def garment(self, x, y, z, k, l, style):
        """Hanging knit or tailored coat seen edge-on along a rail."""
        m = cloth(k)
        self.profile(
            m,
            x,
            y,
            z - l,
            [
                (0, 0.073, 0.184, 0, 0),
                (0.027, 0.078, 0.191, 0, 0),
                (0.39 * l, 0.059, 0.164, 0.003, 0.006),
                (0.72 * l, 0.071, 0.184, 0, 0),
                (l - 0.14, 0.079, 0.227, 0, 0),
                (l - 0.058, 0.063, 0.146, 0, 0.003),
                (l, 0.042, 0.074, 0, 0),
            ],
            14,
            0.092,
            style,
        )
        for s in (-1, 1):
            d = 0.191 * s
            self.profile(
                m,
                x,
                y + d,
                z - l,
                [
                    (l * 0.167, 0.046, 0.049, 0.029, 0.035 * s),
                    (0.53 * l, 0.053, 0.067, 0.01, 0.022 * s),
                    (l - 0.14, 0.061, 0.056, 0, 0),
                    (l - 0.094, 0.03, 0.024, 0, -0.031 * s),
                ],
                8,
                0.043,
            )
            self.tube("oak", (x, y, z + 0.048), (x, y + d, z - 0.121), 0.009, n=5)
        self.profile(
            m,
            x,
            y,
            z,
            [
                (-0.037, 0.059, 0.077, 0, 0),
                (0.009, 0.063, 0.076, 0, 0),
                (0.022, 0.052, 0.071, 0, 0),
            ],
            10,
        )
        self.tube("nickel", (x, y, z), (x, y, z + 0.153), 0.006, n=5)
        if style % 3 == 0:
            self.b("oyster", x + 0.01, y + 0.245, z - 0.249, 0.033, 0.004, 0.071, 0.17)
            self.b("iron", x + 0.01, y + 0.248, z - 0.25, 0.021, 0.004, 0.005)

    def figure(self, x, y, z, brand, idx, coat, k):
        """Dressed window form. Stagger the stance and vary sleeve and hem lengths."""
        skin = "porcelain"
        jacket = cloth(coat)
        pants = cloth(k)
        pose = -1 if idx % 2 else 1
        skirt = (
            brand in ("REISS", "maje", "SANDRO", "ZARA", "Aritzia", "VALENTINO")
            and idx % 3 == 2
        )
        shift = pose * 0.034
        for s in (-1, 1):
            ankle = s * 0.137 + shift
            self.profile(
                pants if not skirt else skin,
                x,
                y,
                z,
                [
                    (0.063, 0.049, 0.065, ankle, 0.025 * s),
                    (0.118, 0.054, 0.068, ankle, 0.025 * s),
                    (0.297, 0.058, 0.072, ankle * 0.9, 0),
                    (0.478, 0.059, 0.068, 0.095 * s, 0.029),
                    (0.535, 0.062, 0.071, 0.093 * s, 0.024),
                    (0.693, 0.075, 0.089, 0.089 * s, 0),
                    (0.844, 0.093, 0.108, 0.085 * s, 0),
                    (0.941, 0.086, 0.101, 0.077 * s, 0),
                ],
                12,
                0 if skirt else 0.045,
            )
            self.shoe(
                x + ankle,
                y + 0.044,
                z,
                "iron" if idx % 2 else "mocha",
                brand in ("Vuori", "NIKE", "lululemon"),
                pi / 2 - 0.18 * s,
                False,
            )
        if skirt:
            self.profile(
                jacket,
                x,
                y,
                z,
                [
                    (0.487, 0.257, 0.181, 0.01, 0),
                    (0.518, 0.251, 0.17, 0.011, 0),
                    (0.855, 0.184, 0.126, 0, 0),
                    (1.081, 0.142, 0.111, 0, 0),
                ],
                26,
                0.092,
                idx,
            )
        base = 0.831 if idx % 2 else 0.934
        self.profile(
            jacket,
            x,
            y,
            z,
            [
                (base, 0.191, 0.136, 0, 0),
                (base + 0.032, 0.194, 0.137, 0, 0),
                (1.074, 0.148, 0.106, 0, 0),
                (1.182, 0.166, 0.121, -0.005, 0.014),
                (1.302, 0.181, 0.135, -0.01, 0.021),
                (1.418, 0.205, 0.112, -0.008, 0),
                (1.467, 0.185, 0.087, 0, 0),
                (1.511, 0.072, 0.072, 0, 0),
            ],
            22,
            0.039,
            idx,
        )
        self.profile(
            skin,
            x,
            y,
            z,
            [(1.463, 0.061, 0.071, 0, 0), (1.575, 0.049, 0.054, 0, 0.011)],
            14,
        )
        self.profile(
            skin,
            x,
            y,
            z,
            [
                (1.541, 0.03, 0.044, 0, 0.053),
                (1.568, 0.061, 0.079, 0, 0.043),
                (1.64, 0.087, 0.105, 0, 0.015),
                (1.737, 0.089, 0.098, 0, 0),
                (1.787, 0.068, 0.073, 0, 0),
                (1.812, 0.034, 0.043, 0, 0),
                (1.817, 0.009, 0.011, 0, 0),
            ],
            18,
        )
        for s in (-1, 1):
            reach = 0.118 if pose == s else 0.027
            self.profile(
                jacket,
                x,
                y,
                z,
                [
                    (0.934, 0.046, 0.053, s * 0.236, reach),
                    (0.96, 0.051, 0.057, s * 0.236, reach),
                    (1.147, 0.055, 0.059, s * 0.252, -0.018),
                    (1.318, 0.067, 0.071, s * 0.223, 0),
                    (1.411, 0.058, 0.077, s * 0.193, 0),
                    (1.456, 0.029, 0.041, s * 0.176, 0),
                ],
                12,
                0.038,
            )
            self.profile(
                skin,
                x,
                y,
                z,
                [
                    (0.785, 0.013, 0.023, s * 0.221, reach + 0.024),
                    (0.866, 0.026, 0.047, s * 0.229, reach + 0.014),
                    (0.948, 0.031, 0.034, s * 0.237, reach),
                ],
                10,
            )
            self.tube(
                "bronze" if brand == "BOSS" else jacket,
                (x + s * 0.093, y + 0.059, z + 1.479),
                (x, y + 0.146, z + 1.231),
                0.016,
                n=7,
            )
        for j in range(4):
            self.tube(
                "bronze",
                (x, y + 0.114, z + 0.986 + 0.067 * j),
                (x, y + 0.134, z + 0.986 + 0.067 * j),
                0.007,
                n=6,
            )

    def window(self, name, program, start, end, gate, h, idx):
        width = end - start
        x = (start + end) / 2
        if width < 1.07:
            return
        if name == "COLE HAAN":
            for j in range(3):
                u = x + width * (j - 1) * 0.29
                ht = 0.417 + 0.284 * ((j + idx) % 3)
                self.b("oak", u, 0.474, 0.106 + ht / 2, 0.378, 0.413, ht)
                self.b("bronze", u, 0.474, ht + 0.112, 0.39, 0.418, 0.016)
                self.shoe(
                    u,
                    0.473,
                    ht + 0.123,
                    ["mocha", "iron", "camel"][j],
                    False,
                    (-0.37, 0.22, 0.58)[j],
                    True,
                    [1, 3, 0][j],
                )
            return
        if (
            name
            in ("MARC JACOBS", "COACH", "FURLA", "MICHAEL KORS", "VALENTINO", "SANDRO")
            and x < gate
        ):
            for j in range(2):
                u = x + width * (j - 0.5) * 0.382
                ht = 0.851 - 0.253 * j
                self.b("vein", u, 0.372, ht * 0.5 + 0.098, 0.392, 0.33, ht)
                self.handbag(
                    u,
                    0.363,
                    ht + 0.102,
                    ["burgundy", "camel", "blush"][idx % 3 - j],
                    idx + j,
                )
            return
        if program != 12 or name in ("LEVI’S", "HARMONT & BLAINE") and idx % 2:
            return
        if (
            name
            not in (
                "REISS",
                "ZARA",
                "BOSS",
                "SANDRO",
                "Vuori",
                "VALENTINO",
                "lululemon",
                "Aritzia",
                "KITON",
                "H&M",
            )
            and x < gate
        ):
            return
        count = min(
            int((width - 0.22) / 0.698),
            (
                3
                if name == "REISS"
                else 2 if name in ("ZARA", "H&M", "BOSS", "Aritzia", "Vuori") else 1
            ),
        )
        if count < 1:
            return
        colors = {
            "REISS": ["oyster", "blush", "cotton", "camel"],
            "ZARA": ["iron", "oyster", "cotton", "camel"],
            "BOSS": ["denim", "iron", "mocha", "cotton"],
            "lululemon": ["celadon", "olive", "iron", "oyster"],
            "Vuori": ["denim", "olive", "oyster", "cotton"],
            "VALENTINO": ["lacquer", "blush", "iron", "burgundy"],
        }.get(name, ["camel", "denim", "iron", "cotton"])
        self.b(
            "stone" if idx % 2 else "oak", x, 0.395, 0.182, 0.699 * count, 0.652, 0.139
        )
        self.b("iron", x, 0.395, 0.113, 0.672 * count, 0.56, 0.044)
        for j in range(count):
            i = (j + idx + sum(map(ord, name))) % 4
            self.figure(
                x + (j - (count - 1) * 0.5) * 0.672,
                0.329 + 0.068 * (i % 3),
                0.253,
                name,
                i,
                colors[i],
                colors[(i + 2) % 4],
            )

    def frames(self, x, y, z, k):
        for s in (-1, 1):
            X = x + s * 0.035
            # Slightly flattened optical lenses and temples folded behind the rim.
            self.tube("polarlens", (X, y, z), (X, y + 0.004, z), 0.029, n=14)
            self.tube(k, (X, y - 0.005, z), (X, y, z), 0.032, n=14)
            self.tube(
                k,
                (X + s * 0.03, y, z + 0.006),
                (X - s * 0.065, y - 0.06, z - 0.007),
                0.0024,
                n=5,
            )
        self.tube(
            "bronze", (x - 0.009, y, z + 0.009), (x + 0.009, y, z + 0.009), 0.0024, n=6
        )

    def flacon(self, x, y, z, k, brand, h):
        # Height is the shoulder height. Cap, collar and applied paper are separate.
        if brand in ("CHANEL", "JO MALONE", "DIOR"):
            w = 0.094 if brand == "CHANEL" else 0.072
            self.b("silver", x, y, z + 0.009, w + 0.004, 0.057, 0.016)
            self.b(k, x, y, z + h * 0.5, w, 0.053, h - 0.014)
            self.b("bronze", x, y, z + h - 0.01, w, 0.055, 0.006)
            self.b("chalk", x, y + 0.029, z + h * 0.556, w * 0.73, 0.005, h * 0.49)
            self.b("iron", x, y + 0.032, z + h * 0.59, w * 0.47, 0.002, 0.006)
            self.tube(
                "bronze", (x, y, z + h - 0.009), (x, y, z + h + 0.014), 0.017, n=9
            )
            if brand == "CHANEL":
                self.b("polarlens", x, y, z + h + 0.029, 0.052, 0.039, 0.033)
            else:
                self.tube(
                    "silver", (x, y, z + h + 0.013), (x, y, z + h + 0.056), 0.028, n=10
                )
            return
        self.profile(
            k,
            x,
            y,
            z,
            [
                (0, 0.036, 0.036, 0, 0),
                (0.014, 0.044, 0.044, 0, 0),
                (0.79 * h, 0.044, 0.044, 0, 0),
                (0.896 * h, 0.037, 0.037, 0, 0),
                (h, 0.018, 0.018, 0, 0),
            ],
            10,
        )
        self.tube("bronze", (x, y, z + h - 0.01), (x, y, z + h + 0.004), 0.021, n=10)
        self.tube(
            "carbon" if brand == "ACQUA DI PARMA" else "silver",
            (x, y, z + h + 0.004),
            (x, y, z + h + 0.038),
            0.026,
            n=10,
        )
        self.b("cotton", x, y + 0.043, z + h * 0.494, 0.039, 0.006, 0.049)
        self.b("iron", x, y + 0.047, z + h * 0.548, 0.029, 0.002, 0.004)

    def shoe_wall(self, name, mid, span, h):
        warm = name == "COLE HAAN"
        groups = max(2, int((span - 0.52) / 1.69))
        pitch = (span - 0.48) / groups
        for j in range(groups):
            x = mid + (j - (groups - 1) / 2) * pitch
            self.b(
                "oak" if warm else "cement",
                x,
                -5.441,
                h * 0.5,
                pitch - 0.02,
                0.175,
                h - 0.29,
            )
            self.b("iron", x, -5.19, 0.307, pitch - 0.042, 0.571, 0.422)
            for i in range(5):
                z = 0.653 + i * 0.382
                self.b(
                    "bronze" if warm else "iron",
                    x,
                    -5.162,
                    z,
                    pitch - 0.083,
                    0.381,
                    0.036,
                )
                self.b("backlit", x, -4.966, z - 0.018, pitch - 0.098, 0.013, 0.012)
                for q in (-1, 0, 1):
                    k = (
                        ("mocha", "camel", "carbon", "iron", "denim")
                        if warm
                        else ("flame", "marine", "olive", "chalk", "iron")
                    )[(i + j + q) % 5]
                    self.shoe(
                        x + q * pitch * 0.296,
                        -5.164,
                        z + 0.023,
                        k,
                        not warm,
                        (-0.33, 0.27, 0.09, 0.63, -0.52)[(j * 2 + i + q) % 5],
                        True,
                        (j + 2 * i + q) % 5,
                    )
        for side in (-1, 1):
            for j in range(2):
                x = mid + side * (span * 0.268 + j * 0.604)
                y = -1.61 - j * 0.469
                hgt = 0.635 + j * 0.223
                self.b(
                    "walnut" if warm else "iron",
                    x,
                    y,
                    0.112 + hgt * 0.5,
                    0.498,
                    0.506,
                    hgt,
                )
                self.b("vein", x, y, 0.122 + hgt, 0.526, 0.538, 0.026)
                self.shoe(
                    x,
                    y,
                    0.139 + hgt,
                    "camel" if j else "carbon",
                    not warm,
                    side * 0.46,
                    True,
                    (2 * j + side) % 5,
                )
