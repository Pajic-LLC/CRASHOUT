"""Paired gallery escalators, in the v34 metre coordinate frame."""

from math import sin, cos, pi, hypot

# Lower nose, pair centre, two landing heights, x direction, half separation
BANKS = [
    (58.32, 37.35, 0, 5.42, -1, 1.05),
    (38, 38.2, 5.42, 10.71, 1, 0.94),
    (55, 38.2, 10.71, 15.97, -1, 0.94),
    (113.8, 38.1, 0, 5.42, -1, 0.94),
    (112, 38.1, 5.42, 10.71, 1, 0.94),
]
N = 38
PITCH = 0.287
BASE = 28600


def build(a, index):
    from kit import Batch

    x, y, low, high, direction, gap = BANKS[index]
    rise = high - low
    step = rise / N
    length = PITCH * N
    for j, side in enumerate((-1, 1)):
        lane = y + side * gap

        def p(u, v, z):
            return (x + direction * (u - PITCH / 2), lane + v, z + low)

        def box(m, u, v, z, w, d, h):
            a.box(m, p(u, v, z), (w, d, h))

        def rod(m, u, v, z, U, V, Z, r):
            a.tube(m, p(u, v, z), p(U, V, Z), r, 10)

        def slope(m, v, z, w, h):
            verts = [
                p(u, v + d, base + z + t)
                for u, base in ((0, 0), (length, rise))
                for d, t in (
                    (-w / 2, -h / 2),
                    (w / 2, -h / 2),
                    (w / 2, h / 2),
                    (-w / 2, h / 2),
                )
            ]
            faces = [
                (0, 3, 2, 1),
                (4, 5, 6, 7),
                (0, 1, 5, 4),
                (1, 2, 6, 5),
                (2, 3, 7, 6),
                (3, 0, 4, 7),
            ]
            a.add(m, verts, [tuple(reversed(f)) if direction < 0 else f for f in faces])

        # Separate truss, brushed underside and perimeter skirting.
        slope("silver", 0, -0.399, 1.66, 0.51)
        slope("iron", 0, -0.138, 1.29, 0.062)
        for i in range(1, 13):
            f = i / 13
            box("iron", length * f, 0, rise * f - 0.655, 0.021, 1.656, 0.033)
        for end, base in ((0, 0), (length, rise)):
            s = -1 if end == 0 else 1
            box("nickel", end + s * 0.67, 0, base + 0.008, 1.34, 1.62, 0.023)
            for i in range(6):
                box(
                    "iron",
                    end + s * (0.225 * i + 0.15),
                    0,
                    base + 0.021,
                    0.009,
                    1.59,
                    0.005,
                )
            for i in range(44):
                box(
                    "iron",
                    end + s * 0.7,
                    (i - 21.5) * 0.027,
                    base + 0.023,
                    1.22,
                    0.006,
                    0.004,
                )
                box(
                    "ochre",
                    end + s * 0.047,
                    (i - 21.5) * 0.027,
                    base + 0.029,
                    0.114,
                    0.016,
                    0.009,
                )
        for s in (-1, 1):
            slope("nickel", s * 0.671, 0.092, 0.136, 0.492)
            slope("iron", s * 0.604, 0.265, 0.017, 0.047)
            slope("backlit", s * 0.665, 0.348, 0.023, 0.016)
            slope("silver", s * 0.785, -0.225, 0.059, 0.791)
            # Glass balustrades divided by narrow seams and clamped into the skirt.
            v = 0.728 * s
            for i in range(8):
                f = i / 8
                g = (i + 1) / 8 - 0.0007
                a.quad(
                    "glass",
                    p(f * length, v, 0.25 + f * rise),
                    p(g * length, v, 0.25 + g * rise),
                    p(g * length, v, 1.065 + g * rise),
                    p(f * length, v, 1.065 + f * rise),
                )
                rod(
                    "nickel",
                    f * length,
                    v,
                    0.268 + f * rise,
                    f * length,
                    v,
                    1.045 + f * rise,
                    0.006,
                )
            for h, r, m in ((1.052, 0.042, "nickel"), (1.103, 0.053, "iron")):
                rod(m, 0, v, h, length, v, h + rise, r)
            for end, base in ((0, 0), (length, rise)):
                sign = -1 if end == 0 else 1
                box("silver", end + sign * 0.466, v, base + 0.144, 1.069, 0.166, 0.251)
                box("iron", end + sign * 0.98, v, base + 0.226, 0.14, 0.138, 0.149)
                box(
                    "ochre" if (j == 0) == (end == length) else "backlit",
                    end + sign * 1.057,
                    v,
                    base + 0.213,
                    0.012,
                    0.077,
                    0.043,
                )
                a.quad(
                    "glass",
                    p(end, v, base + 0.191),
                    p(end + sign * 0.64, v, base + 0.191),
                    p(end + sign * 0.64, v, base + 1.056),
                    p(end, v, base + 1.056),
                )

                def tip(t):
                    return p(
                        end + sign * (0.64 + 0.356 * sin(t)),
                        v,
                        base + 0.746 + 0.357 * cos(t),
                    )

                a.tube("iron", p(end, v, base + 1.103), tip(0), 0.053, 10)
                for k in range(16):
                    t0 = pi * k / 16
                    t1 = pi * (k + 1) / 16
                    a.tube("iron", tip(t0), tip(t1), 0.053, 10)
                    a.add(
                        "glass",
                        [p(end + sign * 0.64, v, base + 0.746), tip(t0), tip(t1)],
                        [(0, 1, 2)],
                    )
                a.tube(
                    "iron", tip(pi), p(end + sign * 0.31, v, base + 0.237), 0.053, 10
                )
        # All cleats of a lane share one periodic pose. Use the fixed landing at either end.
        moving = Batch("Moving flight | " + str(2 * index + j))
        for i in range(N):
            u = (i + 0.5) * PITCH
            z = (i + 1) * step
            moving.box("iron", p(u, 0, z - 0.094), (PITCH - 0.001, 1.196, 0.185))
            moving.box("nickel", p(u, 0, z - 0.016), (PITCH - 0.005, 1.184, 0.028))
            for k in range(30):
                moving.box(
                    "iron", p(u, (k - 14.5) * 0.038, z - 0.001), (0.269, 0.012, 0.006)
                )
            for s in (-1, 1):
                moving.box("ochre", p(u, s * 0.576, z + 0.001), (0.282, 0.021, 0.008))
            moving.box("ochre", p(u - 0.132, 0, z + 0.002), (0.012, 1.168, 0.006))
        moving.finish()


def bindings():
    rows = []
    for x, y, low, high, direction, gap in BANKS:
        rows.append(
            "{"
            + ",".join(str(float(v)) + "f" for v in (x, y, low, high, direction, gap))
            + "}"
        )
    return (
        "#define CRASHOUT_BCC_FLIGHTS 1\n#define BCC_BANKS "
        + ",".join(rows)
        + "\n#define BCC_ID "
        + str(BASE)
        + "\n#define BCC_COUNT "
        + str(N)
        + "\n#define BCC_PITCH "
        + str(PITCH)
        + "f\n"
    )
