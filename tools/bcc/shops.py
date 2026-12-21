"""Retail plan. u runs along the sign, positive d points into the arcade."""

from math import sin, cos, hypot


# Returns at a shared corner cannot each own the neighboring shop's floor.
# Bridges and the narrow eastern cafe don't have a usable depth of 6.65 m.
def available(run, level, name):
    if run in (
        "West N",
        "West S",
        "Saks",
        "East NW",
        "East S",
        "East NE",
        "North W",
        "North E",
        "North cap",
    ):
        return True
    if run == "East W":
        return name in ("LUCA FALONI", "NESPRESSO", "BOGGI MILANO", "WARBY PARKER")
    if run == "East E":
        return name not in ("DIOR", "CAFE AMERICANO")
    return False


def volumes(lines, rows):
    for run, levels in rows.items():
        edge, ang, start = lines[run]
        for level, schedule in enumerate(levels):
            x = start
            # Consolidate adjacent wall cuts to avoid internal strips.
            spans = []
            for end, name, _, _ in schedule:
                if available(run, level, name):
                    if spans and x == spans[-1][1]:
                        spans[-1][1] = end
                    else:
                        spans.append([x, end])
                x = end
            for left, right in spans:
                if abs(sin(ang)) < 0.5:
                    y, Y = sorted([edge - cos(ang) * 1.041, edge + cos(ang) * 5.723])
                    yield left + 0.009, right - 0.009, y, Y, (0, 5.42, 10.71, 15.97)[
                        level
                    ]
                else:
                    x, X = sorted([edge + sin(ang) * 1.041, edge - sin(ang) * 5.723])
                    yield x, X, left + 0.009, right - 0.009, (0, 5.42, 10.71, 15.97)[
                        level
                    ]


def collider_bounds(fronts):
    """Metres in model space. Every entrance and the visible threshold share a basis."""
    for f in fronts:
        x, y, z = f["start"]
        X, Y, _ = f["end"]
        w = hypot(X - x, Y - y)
        dx, dy = (X - x) / w, (Y - y) / w

        def rect(a, b, c, d, bottom=-0.04, top=3.85):
            def point(u, v):
                return (x + u * dx - v * dy, y + u * dy + v * dx)

            p, q = point(a, c), point(b, d)
            return (
                min(p[0], q[0]),
                max(p[0], q[0]),
                min(p[1], q[1]),
                max(p[1], q[1]),
                z + bottom,
                z + top,
            )

        if "entry" not in f:
            yield rect(-0.033, w + 0.033, -0.07, 0.07)
            continue
        g, r = f["entry"]
        g += w / 2
        yield rect(0, g - r + 0.073, -0.07, 0.79)
        yield rect(g + r - 0.073, w, -0.07, 0.79)
        yield rect(0, w, -0.09, 6.79, -0.24, 0.097)
        yield rect(0, w, 6.52, 6.79)
        yield rect(-0.02, 0.18, 0.38, 6.63)
        yield rect(w - 0.18, w + 0.02, 0.38, 6.63)
        for u, d, l, t in f["fixtures"]:
            yield rect(
                w / 2 + u - l / 2,
                w / 2 + u + l / 2,
                1.05 - d - t / 2,
                1.05 - d + t / 2,
                0.06,
                1.31,
            )


def shell_mesh(identifier, bounds):
    """One non-rendering static triangle mesh. Keep all box faces and original elevations."""
    lines = ["vice-mesh-source 2", "name retail-collision", f"id {identifier}"]
    # World uses Y up, model north points down -Z. Counter-clockwise winding
    # viewed from the outside matters for the character's terrain queries.
    faces = (
        (0, 3, 2, 1),
        (4, 5, 6, 7),
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
    )
    tris = []
    for i, (x, X, y, Y, z, Z) in enumerate(bounds):
        if not (X > x and Y > y and Z > z):
            raise ValueError("Invalid shop bounds")
        for h in [z, Z]:
            for u, v in [(x, y), (X, y), (X, Y), (x, Y)]:
                lines.append(f"vertex {u:.7f} {h:.7f} {-v:.7f} 1 1 1 0 1 0 0 0")
        for a, b, c, d in faces:
            start = i * 8
            tris.extend(
                [
                    f"triangle {start+a} {start+b} {start+c}",
                    f"triangle {start+a} {start+c} {start+d}",
                ]
            )
    if not tris:
        raise ValueError("Empty collision mesh")
    return "\n".join(lines + tris) + "\n"
