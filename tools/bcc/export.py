"""Export scene batches by optical model. Preserve each original pane's local tangent frame."""

import bpy, sys, collections, math, json
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
from mathutils import Vector

out = Path(sys.argv[-1])
out.mkdir(exist_ok=True)


def uid(k):
    return str(uuid5(NAMESPACE_URL, "crashout/bcc/v34/" + k))


batches = {}
records = []
counts = collections.Counter()


def flush(key):
    verts, tris = batches.pop(key)
    mid = uid("mesh/" + key + "/" + str(len(records)))
    with (out / (mid + ".vmesh")).open("w") as f:
        f.write(
            "vice-mesh-source 2\nname bcc-"
            + key
            + "\nid "
            + mid
            + "\nvirtual_geometry dense\n"
        )
        for v in verts:
            f.write(
                "vertex %.8g %.8g %.8g %.5g %.5g %.5g %.6g %.6g %.6g %.7g %.7g\n" % v
            )
        for tri in tris:
            f.write("triangle %d %d %d\n" % tri)
    records.append([mid, key.split("-")[0], len(tris)])


def classify(m):
    name = m.name.lower()
    bs = (
        next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if m.use_nodes
        else None
    )
    col = tuple(bs.inputs[0].default_value[:3] if bs else m.diffuse_color[:3])
    metal = bs.inputs["Metallic"].default_value if bs else m.metallic
    trans = bs.inputs["Transmission Weight"].default_value if bs else 0
    rough = bs.inputs["Roughness"].default_value if bs else m.roughness
    if name.endswith("• street") or "asphalt" in name:
        return "road", (1, 1, 1)
    if name.endswith(("• paving", "• pearl", "• sand")) or "limestone edge" in name:
        return "stone", tuple(x * 1.54 for x in col)
    if name.endswith("• red"):
        return "signal", col
    if name.endswith(("• backlit", "• led", "• green", "• red")) or "pinlight" in name:
        return "lit", col
    if trans > 0.45 or "clear blue gray glazing" in name or "rail-blue" in name:
        return "glass", (0.77, 0.9, 0.96)
    if any(
        x in name
        for x in [
            "ocean glass",
            "smoke glass",
            "silver glass",
            "source daytime",
            "reflective pane",
            "cool reflect",
            "opaque alter",
            "sealed decor",
            "• room",
            "return curtain",
            "bright return",
            "reflective curtain",
            "window lit",
            "sealed blue shade",
        ]
    ):
        return "pane", (0.8, 0.93, 0.98)
    if any(
        x in name
        for x in [
            "leaf",
            "foliage",
            "solitaire",
            "broadleaf",
            "• grass",
            "• olive",
            "• moss",
            "• canopy",
            "• lemon",
            "• lime",
            "• jade",
            "frond",
        ]
    ):
        return "leaf", col
    if rough < 0.24 or "glaz" in name:
        return "polish", col
    if metal > 0.32:
        return "metal", col
    return "matte", col


deps = bpy.context.evaluated_depsgraph_get()
for o in bpy.context.scene.objects:
    if o.type not in ["MESH", "FONT"] or o.hide_render:
        continue
    obj = o.evaluated_get(deps)
    m = obj.to_mesh()
    m.calc_loop_triangles()
    M = obj.matrix_world
    N = M.to_3x3().inverted().transposed()
    co = [M @ v.co for v in m.vertices]
    slots = [classify(mat) if mat else ("matte", (0.38,) * 3) for mat in m.materials]
    prev = -1
    for t in m.loop_triangles:
        if t.area < 1e-9:
            continue
        if prev != t.polygon_index:
            prev = t.polygon_index
            p = m.polygons[prev]
            key, col = slots[p.material_index] if slots else ("matte", (0.41,) * 3)
            n = (N @ p.normal).normalized()
            if n.length < 0.5:
                continue
            nx, ny, nz = n
            if key == "pane":
                key = "polish"
                col = (0.091, 0.174, 0.198)
                if abs(nz) < 0.06:
                    coords = [co[i] for i in p.vertices]
                    u = [-ny * x + nx * y for x, y, z in coords]
                    z = [pt.z for pt in coords]
                    u0 = min(u)
                    top = max(z)
                    w = max(u) - u0
                    h = top - min(z)
                    if 0.59 < w < 9 and 1.08 < h < 6.4:
                        seed = round(u0 * 11) + round(top * 19) + round(coords[0].x * 5)
                        key = "room" + str((seed % 2 if top > 32 else 2 + seed % 2))
                        v = 0.42 + 0.5 * ((seed * 349) % 13) / 12
                        col = (v * 0.78, v * 0.916, v)
                        counts["pane_faces"] += 1
            zone = "district"
            if key.startswith("room") or key in (
                "glass",
                "metal",
                "polish",
                "leaf",
                "matte",
            ):
                x, y, z = M @ p.center
                if z < 18 and 40 < x < 94 and -10 < y < 33:
                    zone = "avenue"
                elif z < 18 and 22 < x < 95 and 33 <= y < 62:
                    zone = "west"
                elif z < 18 and 85 < x < 145 and 62 <= y < 116:
                    zone = "seventh"
                elif z < 18 and 95 < x < 185 and 25 < y < 60:
                    zone = "east"
                elif z < 18 and 90 < x < 143 and 116 <= y < 171:
                    zone = "north"
                elif -79 < x < 194 and -102 < y < 185:
                    zone = "core"
                elif x > 195:
                    zone = "waterfront"
                elif y > 180:
                    zone = "river"
            if key == "glass" and o.name.startswith("Galleries") and p.area < 0.12:
                key = "metal"
        if n.length < 0.5:
            continue
        group = key + "-" + zone
        verts, tris = batches.setdefault(group, ({}, []))
        tri = []
        for idx in t.vertices:
            x, y, z = co[idx]
            if key.startswith("room"):
                uv = ((-ny * x + nx * y - u0) / w, (top - z) / h)
            else:
                scale = 1 / (4.1 if key == "road" else 2.31)
                uv = (
                    (x * scale, -y * scale)
                    if abs(nz) > 0.55
                    else ((x if abs(ny) > 0.5 else y) * scale, -z * scale)
                )
            vertex = (x, z, -y, *col, nx, nz, -ny, *uv)
            tri.append(verts.setdefault(vertex, len(verts)))
        if len(set(tri)) == 3:
            tris.append(tuple(tri))
        if len(verts) >= 58000:
            flush(group)
    obj.to_mesh_clear()
for key in list(batches):
    flush(key)
counts.update({"triangles": sum(v[2] for v in records), "batches": len(records)})
print(counts)
(out / "scene.json").write_text(json.dumps(dict(meshes=records, counts=counts)))
