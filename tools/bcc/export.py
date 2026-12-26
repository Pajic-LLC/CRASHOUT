"""Export scene batches by optical model. Preserve each original pane's local tangent frame."""

import bpy, sys, collections, math, json
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from finish import SURFACES

out = Path(sys.argv[-1])
out.mkdir(exist_ok=True)


def uid(k):
    return str(uuid5(NAMESPACE_URL, "crashout/bcc/v34/" + k))


batches = {}
records = []
motion = {}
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
    if key.startswith("metal-flight"):
        motion[mid] = int(key.split("flight")[-1])
    records.append([mid, key.split("-")[0], len(tris)])


def classify(m):
    name = m.name.lower()
    if "surface" in m:
        return m["surface"], tuple(m["tint"])
    if name.endswith("• underlight"):
        return "lit", (0.55, 0.42, 0.26)
    if name.endswith("• signwhite"):
        return "lit", (0.86, 0.87, 0.86)
    if name.endswith("• vitrine"):
        return "showglass", (0.91, 0.943, 0.99)
    bs = (
        next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if m.use_nodes
        else None
    )
    col = tuple(bs.inputs[0].default_value[:3] if bs else m.diffuse_color[:3])
    metal = bs.inputs["Metallic"].default_value if bs else m.metallic
    trans = bs.inputs["Transmission Weight"].default_value if bs else 0
    rough = bs.inputs["Roughness"].default_value if bs else m.roughness
    if name.endswith("• paint"):
        return "marking", (1, 1, 1)
    if name.endswith(("• street", "• tarmac")) or "asphalt" in name:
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
    smooth_blades = o.name.startswith(
        ("Avenue | gumbo", "Paseo | strelitzia", "Garden |", "Paseo | east")
    )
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
                        # Both triangles of a split quad must see the same room.
                        seed = (
                            round(u0 * 7) * 73856093
                            ^ round(top * 9) * 19349663
                            ^ round((nx * coords[0].x + ny * coords[0].y) * 6)
                            * 83492791
                        ) & 0xFFFFFFFF
                        seed = ((seed ^ (seed >> 16)) * 0x45D9F3B) & 0xFFFFFFFF
                        seed = ((seed ^ (seed >> 16)) * 0x45D9F3B) & 0xFFFFFFFF
                        seed ^= seed >> 16
                        choice = o.get("interior_id")
                        if choice == 12:
                            # The display program is clothing. Separate the backgrounds
                            # by collection rather than reusing a single garment wall.
                            shop = o.name.split(" | ")[-1].split(".00")[0]
                            if shop in (
                                "BOSS",
                                "KITON",
                                "SUITSUPPLY",
                                "INDOCHINO",
                                "JOHN VARVATOS",
                                "REISS",
                                "BOGGI MILANO",
                                "LUCA FALONI",
                            ):
                                choice = 20
                            elif shop in (
                                "lululemon",
                                "Vuori",
                                "alo",
                                "FP Movement",
                                "melin",
                                "R H O N E",
                                "LACOSTE",
                                "ORLEBAR BROWN",
                                "H&M",
                            ):
                                choice = 21
                            elif shop in (
                                "ZARA",
                                "Aritzia",
                                "Saks Fifth Avenue",
                                "maje",
                                "SANDRO",
                                "120% LINO",
                                "MANGO",
                                "VICTORIA’S SECRET",
                                "intimissimi",
                            ):
                                choice = 22
                        special = {
                            "ZARA": 23,
                            "PASIÓN DEL CIELO": 24,
                            "STARBUCKS": 24,
                            "NESPRESSO": 24,
                            "JOE & THE JUICE": 24,
                            "SEPHORA": 25,
                            "M·A·C": 25,
                            "WARBY PARKER": 26,
                            "DESIGNER EYES": 26,
                            "sunglass hut": 26,
                            "CMX CINEMAS": 27,
                            "CMX STONE": 27,
                        }
                        if o.get("store") in special:
                            choice = special[o["store"]]
                        if choice is None:
                            if (
                                top < 4.4
                                and o.get("checkpoint") not in [136, 199, 27]
                                and not o.get("use_office")
                            ):
                                pool = (12, 13, 14, 15, 16, 17, 18, 19)
                            elif o.get("checkpoint") in [136, 199, 27] or o.get(
                                "use_office"
                            ):
                                pool = (8, 9, 10, 11, 3)
                            elif o.get("checkpoint") == 133:
                                pool = (0, 4, 7, 1, 11)
                            elif top < 20:
                                pool = (3, 5, 6, 8, 9, 10, 11, 16, 18)
                            else:
                                pool = (0, 1, 2, 3, 4, 5, 6, 7, 11)
                            choice = pool[seed % len(pool)]
                        key = "room" + str(choice)
                        v = 0.34 + 0.62 * ((seed >> 8) % 127) / 126
                        col = (
                            (0.876, 0.952, 254 / 255)
                            if choice >= 12
                            else (v * 0.82, v * 0.917, v)
                        )
                        counts["pane_faces"] += 1
            zone = "district"
            if key.startswith("room") or key in (
                "showglass",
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
                elif z < 18 and 95 < x < 191 and 25 < y < 60:
                    zone = "east"
                elif z < 18 and 90 < x < 143 and 116 <= y < 171:
                    zone = "north"
                elif -79 < x < 194 and -102 < y < 185:
                    zone = "core"
                elif x > 195:
                    zone = "waterfront"
                elif y > 180:
                    zone = "river"
            if key.startswith("room") and zone in ("river", "waterfront", "district"):
                zone = "outer"
            if key == "showglass":
                zone = "show" + zone
            if key == "glass" and o.name.startswith("Galleries") and p.area < 0.12:
                key = "metal"
        if n.length < 0.5:
            continue
        # Retain traced garden foliage and the palms at the crossing. The outer
        # street tree crowns are thousands of tiny, overlapping leaves per tree.
        batch_key = (
            "distantleaf"
            if key == "leaf"
            and o.name.startswith("Avenue | gumbo")
            and zone not in ("avenue", "east", "west", "north")
            else key
        )
        # Keep each opaque batch local to one side of the two main roads.
        # This lets view culling and the ray instance bounds reject the plaza,
        # mall wings and distant towers separately. Leave blend order alone.
        if batch_key in (
            "matte",
            "lit",
            "fabric",
            "metal",
            "stucco",
            "cement",
            "bark",
            "leaf",
            "distantleaf",
            "basalt",
            "walnut",
            "deck",
        ):
            cx, cy, cz = M @ p.center
            if cy < -20:
                zone = "southwest" if cx < 76 else "southeast"
            elif cy > 91:
                zone = "northwest" if cx < 76 else "northeast"
            elif cx < 0:
                zone = "westbank"
            elif cx < 70:
                zone = "west"
            elif cx < 91:
                zone = "avenue"
            elif cx < 191:
                zone = "east"
            else:
                zone = "waterfront"
        group = batch_key + "-" + zone
        if o.name.startswith("Moving flight | "):
            group = "metal-flight" + o.name.split()[-1]
        verts, tris = batches.setdefault(group, ({}, []))
        tri = []
        for idx in t.vertices:
            x, y, z = co[idx]
            if key.startswith("room"):
                uv = ((-ny * x + nx * y - u0) / w, (top - z) / h)
            else:
                _, uw, vh, _, _ = SURFACES.get(key, ("", 4.1, 4.1, 0, 0))
                uv = (
                    (x / uw, -y / vh)
                    if abs(nz) > 0.55
                    else ((x if abs(ny) > 0.5 else y) / uw, -z / vh)
                )
            if key in ("deck", "oak") and abs(nz) > 0.55:
                uv = (y / uw, x / vh)
            if (p.use_smooth and o.name.startswith("Retail |")) or (
                smooth_blades and key == "leaf"
            ):
                # Curved retail shells and folded leaves opt into vertex normals.
                a, b, c = (N @ m.vertices[idx].normal).normalized()
                vertex = (x, z, -y, *col, a, c, -b, *uv)
            else:
                vertex = (x, z, -y, *col, nx, nz, -ny, *uv)
            tri.append(verts.setdefault(vertex, len(verts)))
        if len(set(tri)) == 3:
            tris.append(tuple(tri))
        if len(verts) >= 58000:
            flush(group)
    obj.to_mesh_clear()
for key in list(batches):
    flush(key)
assert sorted(motion.values()) == list(range(10)), motion
counts.update({"triangles": sum(v[2] for v in records), "batches": len(records)})
print(counts)
(out / "scene.json").write_text(
    json.dumps(dict(meshes=records, counts=counts, flights=motion))
)
