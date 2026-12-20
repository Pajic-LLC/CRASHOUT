"""SLS Lux north edge. Interpret the leasing plan on the actual v34 panel."""

from kit import *
import bmesh


# Local u is east along the front, v points out to SE 8th.
def build(shell, facing, label):
    # This separate return covers the ground floor of the old exterior.
    # Clip it at the existing lintel and keep the upper storeys and corner.
    assert facing.get("checkpoint") == 164
    cap = bmesh.new()
    cap.from_mesh(facing.data)
    cap.transform(facing.matrix_world)
    for pt, axis in [((94.97, 0, 0), (1, 0, 0)), ((0, 0, 2.45), (0, 0, 1))]:
        bmesh.ops.bisect_plane(
            cap,
            geom=list(cap.verts) + list(cap.edges) + list(cap.faces),
            plane_co=pt,
            plane_no=axis,
            dist=0.00001,
        )
    bmesh.ops.delete(
        cap,
        geom=[
            face
            for face in cap.faces
            if face.calc_center_median().z < 2.45
            and face.calc_center_median().x > 94.97
        ],
        context="FACES",
    )
    cap.transform(facing.matrix_world.inverted())
    cap.to_mesh(facing.data)
    cap.free()
    mesh = bmesh.new()
    mesh.from_mesh(shell.data)
    mesh.transform(shell.matrix_world)
    (wall,) = [
        f
        for f in mesh.faces
        if f.normal.y > 0.99
        and f.calc_center_median().z < 1
        and f.calc_center_median().y > -31
        and f.calc_area() > 100
    ]
    ends = sorted((v.co.copy() for v in wall.verts if v.co.z < 0), key=lambda p: p.x)
    origin, end = ends
    axis = (end - origin).normalized()
    normal = wall.normal.copy()
    length = (end - origin).length
    assert 49 < length < 51 and abs(normal.z) < 0.001
    bmesh.ops.delete(mesh, geom=[wall], context="FACES")
    mesh.transform(shell.matrix_world.inverted())
    mesh.to_mesh(shell.data)
    mesh.free()
    angle = math.atan2(axis.y, axis.x)

    def point(u, v, z):
        x, y, _ = origin + axis * u + normal * v
        return (x, y, z)

    material("signwhite", (0.92, 0.93, 0.9), 0.39, 0, 2.2)
    material("underlight", (0.82, 0.49, 0.22), 0.44, 0, 2.8)
    material("oxblood", (0.19, 0.013, 0.008), 0.41)
    material("champagne", (0.53, 0.287, 0.09), 0.26, 0.86)
    material("celadon", (0.019, 0.094, 0.06), 0.48)
    a = Batch("Gekkō | lounge, sushi counter and north terrace")

    def b(k, x, y, z, w, d, h, r=0):
        a.box(k, point(x, y, z), (w, d, h), angle + r)

    def pole(k, u, v, lo, hi, r, n=12, r2=None):
        a.tube(k, point(u, v, lo), point(u, v, hi), r, n, r2)

    # Preserve the east service end. The old continuous face was 2.45 m high.
    b("basalt", (length + 36) / 2, -0.035, 0.725, length - 36, 0.07, 3.45)
    b("basalt", 18, -5.3, -0.122, 36, 10.6, 0.15)
    b("stone", 17.9, 1.63, -0.12, 35.8, 3.26, 0.146)
    b("walnut", 18, -5.3, 3.58, 36, 10.6, 0.21)
    b("iron", 18, -10.56, 1.76, 36, 0.13, 3.6)
    for u in (0, 36):
        b("walnut", u, -5.3, 1.75, 0.14, 10.6, 3.6)
    for j in range(24):
        u = j * 1.5
        if j not in (19, 20):
            a.quad(
                "vitrine",
                point(u, 0, -0.04),
                point(u, 0, 2.37),
                point(u + 1.5, 0, 2.37),
                point(u + 1.5, 0, -0.04),
            )
            b("bronze", u + 0.75, 0.018, 0.031, 1.5, 0.058, 0.14)
        if j != 20:
            b("iron", u, 0.013, 1.17, 0.062, 0.108, 2.46)
        b("walnut", u + 0.75, -5.3, 3.36, 0.12, 10.6, 0.21)
        b("champagne", u + 0.75, -10.43, 1.6, 0.024, 0.1, 3.25)
    b("iron", 18, 0.01, 2.46, 36, 0.12, 0.23)
    b("iron", 18, 1.6, 2.66, 36, 3.38, 0.19)
    b("champagne", 18, 3.305, 2.711, 36, 0.042, 0.038)
    b("underlight", 18, 3.19, 2.556, 35.8, 0.037, 0.024)
    for u in [0, 6, 12, 18, 24, 28.5, 31.5, 36]:
        pole("bronze", u, 3.14, -0.05, 2.59, 0.055)
        pole("champagne", u, 3.14, -0.05, 0.22, 0.078)
    for u in (4, 30):
        b("iron", u, 3.31, 2.68, 3.67, 0.06, 0.68)
        label("G E K K Ō", point(u, 3.36, 2.68), 0.39, angle + pi, "signwhite", 2.79)
    for j in range(86):
        u = j * 0.32 + 0.23
        b("walnut", u, 1.6, 2.535, 0.071, 3.07, 0.055)

    # Tall curved backs, brass foot rails, tapering legs and place settings.
    def chair(x, y, r, fabric):
        c, s = cos(r), sin(r)
        pole(fabric, x, y, 0.36, 0.46, 0.226, 14)
        for side in (-1, 1):
            for f in (-1, 1):
                dx = c * side * 0.131 - s * f * 0.13
                dy = s * side * 0.131 + c * f * 0.13
                a.tube(
                    "bronze",
                    point(x + dx * 1.23, y + dy * 1.23, -0.046),
                    point(x + dx, y + dy, 0.39),
                    0.018,
                    6,
                )
        for j in range(6):
            t = r + pi / 2 + (j - 2.5) * 0.334
            b(
                fabric,
                x + 0.218 * cos(t),
                y + 0.218 * sin(t),
                0.636,
                0.048,
                0.081,
                0.427,
                t,
            )
        pole("vein", x - 0.359 * (-s), y - 0.359 * c, 0.742, 0.759, 0.108)
        pole(
            "champagne",
            x + 0.14 * c + 0.42 * s,
            y + 0.14 * s - 0.42 * c,
            0.75,
            0.87,
            0.038,
            8,
            0.046,
        )

    def table(x, y, seats, fabric):
        pole("iron", x, y, -0.047, -0.012, 0.26)
        pole("champagne", x, y, -0.012, 0.71, 0.061)
        pole("walnut", x, y, 0.7, 0.741, 0.46, 24)
        pole("underlight", x, y, 0.742, 0.862, 0.04)
        for j in range(seats):
            t = 2 * pi * j / seats + pi / 4
            chair(x - 0.69 * sin(t), y + 0.69 * cos(t), t, fabric)

    for j in range(12):
        table(1.5 + j * 2.26, 1.54, 3 if j in [1, 6, 10] else 4, "celadon")
    for u in [3, 6, 10, 13, 16, 19, 22, 25, 33.8]:
        for v in (-2.3, -5.42):
            if u < 8 and v < -3:
                continue
            table(u, v, 4, "oxblood" if u < 27 else "celadon")
            pole("iron", u, v, 2.57, 3.35, 0.016)
            pole("backlit", u, v, 2.36, 2.57, 0.204, 16, 0.088)
    # Draped central installation follows a catenary between ceiling ribs.
    for i in range(38):
        u = 9 + 0.466 * i
        for j in range(10):

            def ribbon(t):
                return point(
                    u,
                    -0.7 - t * 0.82,
                    2.38 + 0.031 * (t - 5) ** 2 + 0.14 * sin(u * 1.6),
                )

            a.tube(
                "oxblood" if i % 4 else "champagne", ribbon(j), ribbon(j + 1), 0.046, 6
            )
    for u, w, v in [(4.1, 7.3, -6.94), (18, 14, -8.38), (33, 4.7, -8.36)]:
        b("walnut", u, v, 0.485, w, 0.66, 1.05)
        b("vein", u, v, 1.04, w + 0.18, 0.91, 0.062)
        b("underlight", u, v + 0.346, 0.965, w, 0.02, 0.038)
        for j in range(round(w / 0.74)):
            x = u - w / 2 + 0.4 + j * 0.74
            pole("bronze", x, v + 0.89, -0.046, 0.68, 0.046)
            pole("iron", x, v + 0.89, -0.046, -0.015, 0.18)
            pole("oxblood", x, v + 0.89, 0.68, 0.76, 0.215)
        for z in (1.29, 1.87, 2.45):
            b("champagne", u, -10.19, z, w, 0.37, 0.035)
            b("underlight", u, -10.27, z + 0.045, w, 0.04, 0.035)
            for k in range(int(w * 3)):
                x = u - w / 2 + 0.17 + k * 0.33
                pole(
                    ["celadon", "oxblood", "bronze"][k % 3],
                    x,
                    -10.15,
                    z + 0.02,
                    z + 0.28,
                    0.06,
                    7,
                )
                pole("champagne", x, -10.15, z + 0.28, z + 0.371, 0.024, 7)
    # Brass rails, fluted bar backs, relief panels and staggered glassware.
    for x, d, v in [(4.1, 7.3, -6.94), (18, 14, -8.38), (33, 4.7, -8.36)]:
        a.tube(
            "champagne",
            point(x - d / 2, v + 0.51, 0.19),
            point(x + d / 2, v + 0.51, 0.19),
            0.021,
            10,
        )
        for j in range(round(d / 0.103)):
            b(
                "bronze",
                x - d / 2 + 0.05 + j * 0.103,
                v + 0.339,
                0.47,
                0.028,
                0.018,
                0.91,
            )
        for j in range(round(d / 0.63)):
            x0 = x - d / 2 + 0.28 + j * 0.63
            pole("iron", x0, v + 0.035, 1.067, 1.089, 0.125)
            pole("champagne", x0 + 0.19, v + 0.064, 1.068, 1.147, 0.008)
            pole("vitrine", x0 + 0.19, v + 0.064, 1.147, 1.233, 0.027, 9, 0.047)
    for u in (0.18, 35.82):
        for j in range(39):
            v = -0.15 - j * 0.266
            b("oxblood" if u < 2 else "celadon", u, v, 1.64, 0.038, 0.257, 3.27)
            b("champagne", u, v, 1.67, 0.051, 0.017, 3.27)
    for u in [8.3, 27.1]:
        for j in range(22):
            pole("bronze", u, -6.5 - 0.133 * j, -0.045, 3.46, 0.024)
    for j in range(31):
        x = 0.34 + j * 1.142
        b("underlight", x, -0.13, 2.305, 0.358, 0.024, 0.026)
    a.finish()
