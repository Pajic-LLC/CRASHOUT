"""Extract only the verified cabin glazing of the owner-supplied local M3."""

import io
import json
from pathlib import Path

from PIL import Image
import numpy as np

ORDER = (
    ("windshield", 130),
    ("rear", 104),
    ("left-front", 42),
    ("right-front", 68),
    ("left-rear", 44),
    ("right-rear", 66),
)
ASSET_BEGIN = 52180
TEXTURE_BEGIN = 52190
ENTITY_BEGIN = 8790
GLASS_ID = 52179
ROUGHNESS = 0.078
TINT = (0.74, 0.83, 0.78)


def _face_components(p, faces):
    welded = np.unique(np.rint(p * 100000).astype("i8"), axis=0, return_inverse=True)[1]
    by_vertex = {}
    for face, ids in enumerate(faces):
        for v in welded[ids]:
            by_vertex.setdefault(int(v), set()).add(face)
    unused = set(range(len(faces)))
    while unused:
        root = min(unused)
        unused.remove(root)
        stack, part = [root], []
        while stack:
            face = stack.pop()
            part.append(face)
            neighbors = (
                set().union(*(by_vertex[int(v)] for v in welded[faces[face]])) & unused
            )
            unused.difference_update(neighbors)
            stack.extend(neighbors)
        yield np.asarray(sorted(part), dtype=np.int64)


def _role(name, pts):
    lo = pts.min(axis=0)
    hi = pts.max(axis=0)
    mid = (lo + hi) / 2
    if lo[1] < 0.10 or hi[1] < 0.45:
        return None  # Printed dark strips, headlamp and tail lamp outer lenses remain untouched.
    if hi[0] > 0.45 and lo[0] < -0.45:
        if "RearKit" not in name:
            raise ValueError("Cabin-wide glazing source owner changed")
        if mid[2] > 0.2:
            return "windshield"
        if mid[2] < -0.8:
            return "rear"
        raise ValueError("Unexpected cabin-wide glazing depth")
    if abs(mid[0]) < 0.52:
        raise ValueError("Unexpected side-window glazing width")
    if "SM_Base" in name and hi[2] > 0.2:
        return ("left" if mid[0] < 0 else "right") + "-front"
    if "RearKit" in name and hi[2] < -0.42:
        return ("left" if mid[0] < 0 else "right") + "-rear"
    raise ValueError("Cabin side-window owner changed")


def extract(inputs, gltf, glass_groups, groups, origin, scale, bitmap, ident):
    """Adjust only verified indices; keep original body vertices/materials byte-identical."""
    material = gltf["materials"][3]
    ts = material.get("extensions", {}).get("KHR_materials_transmission", {})
    if (
        material.get("name"),
        material.get("alphaMode"),
        material.get("doubleSided"),
        ts.get("transmissionFactor"),
    ) != ("mMAT_Glass_013", "BLEND", True, 1.0):
        raise ValueError("Expected the named two-sided M3 transmission slot")
    found = {}
    for is_front, index, owner, original_uv in glass_groups:
        body_group = groups[is_front]
        verts, normals, atlas_uv, faces = body_group[index]
        xyz = (verts - origin) * scale - [0, 0.72, 0]
        retained = np.ones(len(faces), dtype=bool)
        for component in _face_components(xyz, faces):
            tri = faces[component]
            vertices = np.unique(tri)
            p = xyz[vertices]
            role = _role(owner, p)
            if role is None:
                continue
            if is_front or role in found:
                raise ValueError("Unexpected cabin glass owner or duplicate pane")
            retained[component] = False
            # Preserve original winding, back a thin pane with one reversed face.
            # VICE discards its backfaces, so exactly one side transmits at each hit.
            index_map = np.zeros(len(verts), dtype=np.int64)
            index_map[vertices] = np.arange(len(vertices))
            pivot = (p.min(axis=0) + p.max(axis=0)) / 2
            found[role] = (
                p - pivot,
                normals[vertices],
                original_uv[vertices],
                index_map[tri],
                pivot,
            )
        if not np.all(retained):
            body_group[index] = (verts, normals, atlas_uv, faces[retained])

    if {name: len(data[3]) for name, data in found.items()} != dict(ORDER):
        raise ValueError("Exact six-pane M3 topology review no longer matches")

    source_texture = ts["transmissionTexture"]
    original = np.asarray(bitmap(source_texture).getchannel("R"), dtype=np.float64)
    alpha = np.rint(255 - 0.96 * original).astype(np.uint8)
    rgba = Image.new("RGBA", (alpha.shape[1], alpha.shape[0]), "white")
    rgba.putalpha(Image.fromarray(alpha))
    outputs = (
        ("cabin-transmission", rgba, "srgb"),
        ("cabin-flat-normal", Image.new("RGB", (1, 1), (128, 128, 255)), "linear"),
        ("cabin-white", Image.new("RGB", (1, 1), "white"), "linear"),
    )
    for index, (name, image, color) in enumerate(outputs, TEXTURE_BEGIN):
        buf = io.BytesIO()
        image.save(buf, "PNG")
        inputs[f"assets/images/m3-{name}.png"] = buf.getvalue()
        inputs[f"assets/textures/m3-{name}.vtex"] = (
            f'vice-texture-source 1\nid {ident(index)}\nimage "images/m3-{name}.png"\ncolor_space {color}\n'
        ).encode()

    sampler_info = gltf["textures"][source_texture["index"]].get("sampler")
    sampler = gltf["samplers"][sampler_info] if sampler_info is not None else {}
    address = {10497: "repeat", 33071: "clamp", 33648: "mirror"}
    u, v = (address[sampler.get(key, 10497)] for key in ("wrapS", "wrapT"))
    inputs["assets/materials/m3-cabin-glass.vmat"] = (
        f'vice-render-material 5\nid {ident(GLASS_ID)}\nshader "shaders/vice_surface_v3.hlsl"\n'
        "vertex vice_surface_vs\nfragment vice_colored_architectural_glass_fs\n"
        f"base_color {TINT[0]} {TINT[1]} {TINT[2]} 1\nmetallic 0\nroughness {ROUGHNESS}\n"
        f"base_color_texture {ident(TEXTURE_BEGIN)}\nnormal_texture {ident(TEXTURE_BEGIN+1)}\n"
        f"orm_texture {ident(TEXTURE_BEGIN+2)}\nemissive_texture {ident(TEXTURE_BEGIN+2)}\n"
        f"normal_scale 0\nemissive_color 0 0 0\nemissive_intensity 0\n"
        f"sampler linear linear linear {u} {v} repeat 4\n"
    ).encode()
    receipt = []
    for index, (role, count) in enumerate(ORDER):
        p, n, uv, faces, pivot = found[role]
        verts = np.vstack((np.column_stack((p, n, uv)), np.column_stack((p, -n, uv))))
        # Pair of opposite faces; no coincident faces share winding.
        loops = np.vstack((faces, faces[:, ::-1] + len(p)))
        stream = io.StringIO()
        name = f"m3-glass-{role}"
        iid = ident(ASSET_BEGIN + index)
        stream.write(
            f"vice-mesh-source 2\nvirtual_geometry dense\nname {name}\nid {iid}\n"
        )
        np.savetxt(
            stream, verts, fmt="vertex %.7g %.7g %.7g 1 1 1 %.7g %.7g %.7g %.8g %.8g"
        )
        np.savetxt(stream, loops, fmt="triangle %d %d %d")
        inputs[f"assets/meshes/{name}.vmesh"] = stream.getvalue().encode()
        receipt.append(
            {
                "role": role,
                "entity": ENTITY_BEGIN + index,
                "mesh": iid,
                "material": ident(GLASS_ID),
                "body_local_pivot": pivot.tolist(),
                "face_count_per_side": count,
            }
        )
    # Do not ship unrelated preview content or external asset geometry in the recipe.
    inputs["game/m3-glass-local-placements.json"] = (
        json.dumps(receipt, indent=2) + "\n"
    ).encode()
    return receipt
