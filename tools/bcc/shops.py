"""Retail plan. u runs along the sign, positive d points into the arcade."""

from math import sin, cos, hypot


def crossing(run, name):
    return (
        run
        in (
            "Miami W",
            "Miami NW",
            "Miami E",
            "Miami NE",
            "Henry turn",
            "Garden anchor",
            "Garden cafe",
            "Miami bridge",
            "Seventh bridge",
        )
        or (run == "East W" and name in ("Vuori", "SANDRO", "HARMONT & BLAINE"))
        or (run == "East E" and name in ("DIOR", "CAFE AMERICANO"))
    )


def available(run, level, name):
    return crossing(run, name) or run in (
        "West N",
        "West S",
        "Saks",
        "East NW",
        "East S",
        "East NE",
        "North W",
        "North E",
        "North cap",
        "East W",
        "East E",
    )


def returns(run, level, name):
    # Measured from the frontage ends in sign order. The shallow leg stays a
    # merchandise window. The passage and fixtures occupy the full-depth leg.
    if run == "East W" and crossing(run, name):
        return (5.36, 0.0)
    if run == "East E" and crossing(run, name):
        return (0.0, 5.36)
    if run == "Miami W" and (name == "lululemon" or level == 1):
        return (0.0, 4.96)
    if run == "Miami E" and name == "THE HENRY":
        return (4.96, 0.0)
    if run == "Miami NE":
        return (0.0, 5.19)
    if run == "Miami NW":
        return (5.19, 0.0)
    return (0.0, 0.0)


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
        if "portal" in f:
            yield rect(0, w, -0.07, 0.16)
        else:
            yield rect(0, g - r + 0.073, -0.07, 0.79)
            yield rect(g + r - 0.073, w, -0.07, 0.79)
        if "solid_xy" in f:
            # The Apple double frontage is a single L-shaped room.
            if f["run"] == "West S":
                yield (26.01, 63.72, 9.74, 28.84, z - 0.24, z + 0.097)
                yield (43.21, 63.72, -1.26, 9.74, z - 0.24, z + 0.097)
            for x0, x1, y0, y1 in f["solid_xy"]:
                yield x0, x1, y0, y1, z + 0.078, z + 1.12
            continue
        left, right = f.get("returns_m", (0.0, 0.0))
        if left:
            yield rect(0, left, 1.25, 1.43)
        if right:
            yield rect(w - right, w, 1.25, 1.43)
        yield rect(left, w - right, -0.09, 6.79, -0.24, 0.097)
        if f.get("run") == "West S" and f["name"] == "Apple":
            yield rect(left, w / 2 - 15.72, 6.52, 6.79)
            yield rect(w / 2 - 13.42, w - right, 6.52, 6.79)
        else:
            yield rect(left, w - right, 6.52, 6.79)
        if f.get("access") == "internal" and f["name"] == "EAST":
            yield rect(-0.02, 0.18, 2.24, 6.63)
            yield (88.74, 91.13, 10.81, 28.79, 5.18, 5.517)
            yield (88.74, 88.86, 10.81, 28.79, 5.42, 8.89)
            yield (91.04, 91.13, 10.81, 28.79, 5.42, 8.89)
        else:
            if f.get("access") != "shared":
                yield rect(left - 0.02, left + 0.18, 0.38, 6.63)
        if f.get("access") == "internal" and f["name"] == "Apple":
            yield rect(w - right - 0.18, w - right + 0.02, 0.38, 3.09)
            yield rect(w - right - 0.18, w - right + 0.02, 5.19, 6.63)
        else:
            if not (
                f.get("run") == "Miami W" and f["name"] == "lululemon" and f["start"][1] < 0
            ):
                yield rect(w - right - 0.18, w - right + 0.02, 0.38, 6.63)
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
