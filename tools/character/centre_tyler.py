"""Sculpt the separate Review 3 meshes and bake the seven orthographic views."""

import sys, math
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
import rig_exact_base as rig


def clamp(x):
    return np.clip(x, 0, 1)


def interp(z, *pairs):
    return np.interp(z, *zip(*pairs))


def mix(a, b, f):
    return a + (b - a) * clamp(f)[..., None]


def read(path):
    im = bpy.data.images.load(str(path))
    w, h = im.size
    pixels = np.empty((h, w, 4), np.float32)
    im.pixels.foreach_get(pixels.ravel())
    # Blender 4.5 exposes byte PNG buffers as straight sRGB values. Keep
    # alpha separate and filter in linear space to avoid double encoding.
    if im.is_float or im.colorspace_settings.name != "sRGB":
        raise ValueError(f"Expected an sRGB byte PNG for {path.name}")
    rgb = pixels[:, :, :3]
    rgb[:] = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    return pixels[::-1].copy()


skin = np.array([0.375, 0.179, 0.109])


def sample(key, x, y, base=skin):
    data = views[key]
    h, w = data.shape[:2]
    x = np.clip(x, 0, w - 1.01)
    y = np.clip(y, 0, h - 1.01)
    i = x.astype(int)
    j = y.astype(int)
    col = mix(
        mix(data[j, i], data[j, i + 1], x - i),
        mix(data[j + 1, i], data[j + 1, i + 1], x - i),
        y - j,
    )
    return mix(base, col[:, :3], col[:, 3])


def paint(part, p):
    x, y, z = p.T
    if part == "face":
        # The supplied FBHead has a 65.85 mm interocular distance. Anchor the lip,
        # nasal base, eyes and chin separately to avoid stretching the forehead.
        v = interp(
            z,
            (1.456, 367),
            (1.504, 302),
            (1.532, 266),
            (1.574, 222),
            (1.6, 194),
            (1.689, 83),
        )
        front = sample("h1", 171 + x * 1170, v)
        side_y = interp(
            z, (1.455, 284), (1.504, 223), (1.533, 195), (1.574, 149), (1.64, 73)
        )
        side_x = interp(
            y, (-0.181, 48), (-0.161, 72), (-0.144, 102), (-0.061, 201), (0.03, 310)
        )
        side = np.where(
            (x > 0)[:, None],
            sample("h2b", 351 - side_x, side_y),
            sample("h2a", side_x, side_y),
        )
        side = mix(side, skin, ((y + 0.055) / 0.078))
        c = mix(front, side, (y + 0.139) / 0.046)
        c = mix(c, skin, (1.476 - z) * 40)
        c = mix(c, skin, (z - 1.615) * 55)
        # Iris pigment and limbal ring follow the eye surfaces on the fitted head.
        dx = abs(x) - 0.0326
        dz = z - 1.5734
        r = np.hypot(dx, dz)
        grain = np.sin(46 * np.arctan2(dz, dx) + np.sin(r * 2321)) + np.sin(
            83 * np.arctan2(dz, dx)
        )
        iris = np.array([0.061, 0.093, 0.108]) * (0.94 + 0.16 * grain[:, None])
        iris = mix(iris, np.array([0.012, 0.018, 0.021]), (r - 0.0045) * 1300)
        iris = mix(iris, np.array([0.004, 0.003, 0.004]), (0.0021 - r) * 2400)
        iris = mix(
            iris,
            np.array([0.72, 0.79, 0.84]),
            (0.00084 - np.hypot(dx * np.sign(x) + 0.0017, dz - 0.0014)) * 1730,
        )
        c = mix(
            c,
            iris,
            clamp((0.0052 - r) * 2100)
            * clamp((0.0036 - dz) * 2200)
            * clamp((0.004 + dz) * 2000)
            * clamp((-y - 0.119) * 200),
        )
        return c
    if part in ("shorts", "waistband"):
        h = interp(z, (0.58, 637), (0.61, 629), (0.89, 500), (0.952, 481), (0.98, 449))
        half = interp(z, (0.58, 0.20), (0.72, 0.207), (0.9, 0.18), (0.98, 0.17))
        u = x / half * interp(h, (449, 65), (503, 87), (630, 99))
        u = np.clip(u, -80, 80)
        c = mix(sample("1", 160 + u, h), sample("3", 158 - u, h), (y + 0.043) / 0.046)
        c = np.where(
            ((h > 484) & (c[:, 0] > c[:, 1] * 0.94))[:, None],
            np.array([0.004, 0.082, 0.14]),
            c,
        )
        side = np.where(
            (x > 0)[:, None],
            sample("2", np.clip(157 - 470 * y, 108, 193), h),
            sample("2b", np.clip(160 + 470 * y, 116, 208), h),
        )
        side = np.where(
            ((h > 484) & (side[:, 0] > side[:, 1] * 0.96))[:, None],
            np.array([0.006, 0.02, 0.069]),
            side,
        )
        side = np.where(
            ((h > 498) & (h < 626) & (abs(y + 0.02) < 0.045))[:, None],
            np.array([0.009, 0.016, 0.048]),
            side,
        )
        side = np.where(
            ((h > 498) & (h < 626) & (abs(abs(y + 0.02) - 0.045) < 0.005))[:, None],
            np.array([0.02, 0.29, 0.36]),
            side,
        )
        return mix(c, side, (abs(x) / half - 0.82) / 0.14)
    # Untwist the relaxed arm reference into the rig's A-pose.
    arm = (
        (abs(x) > 0.188 + (0.99 - z) * 0.29)
        & (z > 0.73)
        & (abs(x) > 0.23 + (1.2 - z) * 0.37)
    )
    leg = z < 0.74
    h = interp(
        z,
        (0, 974),
        (0.10, 906),
        (0.47, 700),
        (0.60, 650),
        (0.96, 438),
        (1.12, 374),
        (1.26, 309),
        (1.39, 227),
        (1.46, 188),
    )
    axis = interp(z, (0.74, 0.426), (0.93, 0.377), (1.13, 0.295), (1.32, 0.191))
    u = np.where(
        arm,
        126 + np.clip((abs(x) - axis) * 361, -13, 13),
        np.where(leg, 70 + (abs(x) - 0.16) * 340, abs(x) * 440),
    )
    u = np.copysign(u, x)
    h = np.where(arm, interp(z, (0.74, 587), (0.93, 498), (1.13, 394), (1.32, 276)), h)
    c = mix(sample("1", 160 + u, h), sample("3", 158 - u, h), (y + 0.038) / 0.069)
    return mix(
        skin,
        np.clip(c, [0.24, 0.105, 0.06], [0.67, 0.41, 0.28]),
        np.where(
            leg, 0.42, 0.22 + 0.62 * clamp((0.195 + (1.20 - z) * 0.37 - abs(x)) / 0.07)
        )
        * clamp((1.415 - z) / 0.06)
        * clamp((z - 0.97) / 0.046 + leg)
        * clamp((c[:, 0] - c[:, 1]) * 9),
    )


def bake(o, part, size, out):
    mesh = o.data
    uv = mesh.uv_layers.active or mesh.uv_layers.new()
    # Pack body islands separately from the paired garment panels. Keep the FB
    # chart. Bake at rest so motion cannot slide the reference over the surface.
    points = np.array([o.matrix_world @ v.co for v in mesh.vertices])
    if part == "body":
        # Preserve the artist's original multi-tile UV coordinates in a second layer.
        uv = mesh.uv_layers.new(name="Packed skin")
        mesh.uv_layers.active = uv
        uv.active_render = True
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=1.2, island_margin=0.003)
        bpy.ops.object.mode_set(mode="OBJECT")
        uv = mesh.uv_layers.active
    elif part != "face":
        for f in mesh.polygons:
            x, y, z = f.center
            front = f.normal.y < 0
            for i in f.loop_indices:
                v = mesh.vertices[mesh.loops[i].vertex_index].co
                uv.data[i].uv = (
                    0.5 + v.x * 2.08,
                    (0.02 if front else 0.52) + (v.z - 0.57) * 1.10,
                )
    mesh.calc_loop_triangles()
    tex = np.zeros((size, size, 3), np.float32)
    covered = np.zeros((size, size), bool)
    for tri in mesh.loop_triangles:
        q = np.array([tuple(uv.data[i].uv) for i in tri.loops]) * size - 0.5
        a, b, c = q
        det = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(det) < 1e-6:
            continue
        lo = np.maximum(0, np.ceil(q.min(0)).astype(int))
        hi = np.minimum(size - 1, np.floor(q.max(0)).astype(int))
        if np.any(hi < lo):
            continue
        j, i = np.mgrid[lo[1] : hi[1] + 1, lo[0] : hi[0] + 1]
        s = ((i - a[0]) * (c[1] - a[1]) - (j - a[1]) * (c[0] - a[0])) / det
        t = ((b[0] - a[0]) * (j - a[1]) - (b[1] - a[1]) * (i - a[0])) / det
        valid = (s >= 0) & (t >= 0) & (s + t <= 1)
        p0, p1, p2 = points[list(tri.vertices)]
        tex[j[valid], i[valid]] = (
            p0 + (p1 - p0) * s[valid, None] + (p2 - p0) * t[valid, None]
        )
        covered[j[valid], i[valid]] = True
    tex[covered] = paint(part, tex[covered].astype(float))
    for _ in range(6):
        for axis in (0, 1):
            for sign in (-1, 1):
                m = np.roll(covered, sign, axis) & ~covered
                tex[m] = np.roll(tex, sign, axis)[m]
                covered |= m
    if part in ("body", "face"):
        grain = np.random.default_rng(3529).normal(1, 0.029, (size, size, 1))
        tex *= grain
    tex[~covered] = skin if part in ("body", "face") else [0.01, 0.115, 0.151]
    rgb = (
        np.where(tex < 0.0031308, tex * 12.92, 1.055 * clamp(tex) ** (1 / 2.4) - 0.055)
        * 255
        + 0.5
    ).astype("uint8")
    (out / f"{part}.ppm").write_bytes(
        f"P6\n{size} {size}\n255\n".encode() + rgb[::-1].tobytes()
    )
    image = bpy.data.images.new(
        "Tyler | " + part, size, size, alpha=False, float_buffer=True
    )
    image.pixels.foreach_set(
        np.dstack((tex, np.ones((size, size), np.float32))).ravel()
    )
    image.pack()
    mat = o.data.materials[0].copy()
    o.data.materials[0] = mat
    nodes = mat.node_tree.nodes
    node = nodes.new("ShaderNodeTexImage")
    node.image = image
    mat.node_tree.links.new(
        node.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"]
    )


def sculpt(o, part):
    inverse = o.matrix_world.inverted()
    for v in o.data.vertices:
        p = o.matrix_world @ v.co
        x, y, z = p
        if part == "face":
            # Narrow the lower cheek, give the jaw a squarer corner, soften nasal projection.
            p.x *= (
                1
                + 0.063 * math.exp(-(((z - 1.484) / 0.024) ** 2))
                - 0.045 * math.exp(-(((z - 1.54) / 0.028) ** 2))
            )
            p.y += (
                0.005
                * math.exp(-(((z - 1.543) / 0.018) ** 2) - (x / 0.018) ** 2)
                * max(0, min(1, (-y - 0.14) / 0.025))
            )
        elif part in ("body", "shirt", "waistband", "shorts"):
            t = max(0, min(1, (0.275 - abs(x)) / 0.11))
            p.x *= 1 + t * (
                0.045 * math.exp(-(((z - 1.31) / 0.083) ** 2))
                - 0.078 * math.exp(-(((z - 1.035) / 0.113) ** 2))
            )
            if part == "body" and 0.56 < z < 0.984 and abs(x) < 0.26:
                shrink = min(1, (0.984 - z) * 30, (z - 0.56) * 27)
                p.x *= 1 - 0.06 * shrink
                p.y *= 1 - 0.14 * shrink
            if part == "body" and z > 1.38 and z < 1.44:
                t = (z - 1.38) / 0.06
                p.y -= 0.013 * t
                p.x *= 1 - 0.064 * t
            if part == "body" and y < -0.06 and z > 1:
                p.y -= 0.009 * math.exp(
                    -(((abs(x) - 0.09) / 0.069) ** 2) - ((z - 1.257) / 0.045) ** 2
                )
                p.y += 0.004 * math.exp(-((x / 0.012) ** 2) - ((z - 1.178) / 0.12) ** 2)
            if part == "shorts":
                p.x *= 1.046
                p.y += 0.003 * math.sin(x * 166 + z * 6) * math.sin(8 * (z - 0.58))
        elif o.name.startswith("HairLock_"):
            t = max(0, min(1, (z - 1.545) / 0.152))
            p.x *= 1 + 0.205 * t
            p.z += 0.003 * t + 0.009 * math.sin(134 * x + 50 * y) * t
            p.y += 0.008 * math.sin(69 * x + 53 * z) * t
        v.co = inverse @ p
    if part == "body":
        mask = next(m for m in o.modifiers if m.type == "MASK")
        group = o.vertex_groups[mask.vertex_group]
        group.remove([v.index for v in o.data.vertices if v.co.z < 1.35])
        for m in o.modifiers:
            if m.type == "MULTIRES":
                m.show_viewport = False
                m.show_render = False
    if part in ("body", "face"):
        # Relax the jagged mask edges without modifying the source asset. Match the
        # true boundary indices before stitching so the same skin weights meet.
        mask = next(m for m in o.modifiers if m.type == "MASK")
        idx = o.vertex_groups[mask.vertex_group].index
        hidden = {
            v.index
            for v in o.data.vertices
            if any(g.group == idx and g.weight > 0.5 for g in v.groups)
        }
        counts = {}
        for f in o.data.polygons:
            if not hidden.intersection(f.vertices):
                for e in f.edge_keys:
                    counts[e] = counts.get(e, 0) + 1
        neighbors = {}
        for (i, j), n in counts.items():
            if n == 1:
                neighbors.setdefault(i, []).append(j)
                neighbors.setdefault(j, []).append(i)
        verts = o.data.vertices
        for _ in range(5):
            smoothed = {
                i: verts[i].co * 0.5
                + sum((verts[j].co for j in adj), Vector()) * (0.5 / len(adj))
                for i, adj in neighbors.items()
            }
            for i, q in smoothed.items():
                verts[i].co = q
        for i in neighbors:
            p = o.matrix_world @ verts[i].co
            if part == "body":
                p.x *= 0.91
                p.y = 0.91 * p.y - 0.009
                p.z = 1.432
            else:
                p.z = 1.448
            verts[i].co = inverse @ p
    o.data.update()
    if o.name.startswith("HairLock_"):
        for v, c in zip(o.data.vertices, o.data.color_attributes["Color"].data):
            z = (o.matrix_world @ v.co).z
            k = 0.56 + 1.27 * max(0, min(1, (z - 1.624) / 0.103))
            c.color = (*[a * k for a in c.color[:3]], 1)


def join_neck():
    import bmesh

    def boundary(prefix):
        obj = next(o for o in bpy.context.scene.objects if o.name.startswith(prefix))
        bm = bmesh.new()
        bm.from_object(obj, bpy.context.evaluated_depsgraph_get())
        bm.transform(obj.matrix_world)
        edges = [e for e in bm.edges if e.is_boundary and e.verts[0].co.z > 1.4]
        pts = [v.co.copy() for v in set(v for e in edges for v in e.verts)]
        centre = sum(pts, Vector()) / len(pts)

        def angle(p):
            return math.atan2(p.y - centre.y, p.x - centre.x)

        pts.sort(key=angle)
        return pts, [angle(p) for p in pts] + [angle(pts[0]) + math.tau]

    a, aa = boundary("Tyler Body")
    b, bb = boundary("Tyler Head")
    i = j = 0
    faces = []
    n = len(a)
    m = len(b)
    while i < n or j < m:
        x = i % n
        y = n + j % m
        if j == m or (i < n and aa[i + 1] < bb[j + 1]):
            faces.append((x, (i + 1) % n, y))
            i += 1
        else:
            faces.append((x, n + (j + 1) % m, y))
            j += 1
    o = next(
        o for o in bpy.context.scene.objects if o.name.startswith("Neck transition")
    )
    mesh = bpy.data.meshes.new("Matched collar boundaries")
    mesh.from_pydata(a + b, [], faces)
    mesh.update()
    for f in mesh.polygons:
        f.use_smooth = True
    mat = o.data.materials[0].copy()
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
        *skin,
        1,
    )
    mesh.materials.append(mat)
    o.data = mesh


def flyaways():
    from groom_character import tube, mesh_object
    from random import Random

    rng = Random(327)
    verts, faces, colors = [], [], []
    # Short radial clusters over the existing wave guides, with loose flyaway tips.
    centre = Vector((0, -0.049, 1.615))
    for group in range(280):
        az = rng.random() * math.tau
        t = rng.uniform(-0.46, 1.0)
        pole = math.sqrt(1 - t * t)
        n = Vector((math.cos(az) * pole, math.sin(az) * pole, t))
        if t < -0.17 and n.y < 0.54:
            continue
        if n.y < -0.55 and t < 0.2:
            continue
        root = centre + Vector((n.x * 0.075, n.y * 0.097, n.z * 0.074))
        side = Vector((-math.sin(az), math.cos(az), 0))
        lift = side.cross(n)
        length = rng.uniform(0.039, 0.076)
        lean = rng.uniform(-0.66, 0.66)
        for strand in range(5):
            spread = rng.uniform(-0.009, 0.009)
            wave = rng.uniform(0.004, 0.012)
            path = []
            for j in range(9):
                u = j / 8
                path.append(
                    root
                    + n * (length * u)
                    + side * (lean * length * u + spread + wave * math.sin(5 * u))
                    + lift * (0.015 * u * u + spread * math.sin(8 * u))
                )
            tint = rng.uniform(0.65, 1.45)
            tube(
                verts,
                faces,
                colors,
                path,
                0.0014 if strand == 0 else 0.00043,
                (0.105 * tint, 0.054 * tint, 0.024 * tint),
                3,
            )
    o = mesh_object(
        "HairLock_flyaways",
        verts,
        faces,
        bpy.data.objects["HairLock_0"].data.materials[0],
        colors,
    )
    for f in o.data.polygons:
        f.use_smooth = True
    source = bpy.data.objects["HairLock_0"].users_collection[0]
    if source not in o.users_collection:
        for col in list(o.users_collection):
            col.objects.unlink(o)
        source.objects.link(o)


if __name__ == "__main__":
    refs, out = map(Path, sys.argv[-2:])
    out.mkdir(exist_ok=True, parents=True)
    views = {
        n: read(refs / (n + ".png")) for n in ["1", "2", "2b", "3", "h1", "h2a", "h2b"]
    }
    parts = []
    for part, prefix, color, mat in rig.PARTS:
        for o in bpy.context.scene.objects:
            if o.type != "MESH" or not o.name.startswith(prefix):
                continue
            sculpt(o, part)
            if part in ("face", "body", "shorts", "waistband"):
                bake(
                    o,
                    part,
                    {"face": 1024, "body": 1024, "shorts": 512, "waistband": 256}[part],
                    out,
                )
                color = (1, 1, 1)
            if part == "shirt":
                o.hide_render = True
                o.hide_set(True)
        if part == "neck":
            color = tuple(skin)
        parts.append((part, prefix, color, mat))
    bpy.context.view_layer.update()
    join_neck()
    flyaways()
    rig.PARTS = parts
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "Tyler.blend"), compress=True)
    rig.cook(out, coupe=True)
