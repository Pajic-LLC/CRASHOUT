"""Private noncommercial M3 import. Ddiaz Design, CC BY-NC-SA 4.0. See docs/CENTRE.md."""

import hashlib, io, json
import numpy as np
from PIL import Image
from brickell import ident

SHA = "21e329cb71cd9d57b90000950464dce403893146796e18f5b405f7089b0943cb"


def install(inputs, path, *, layered=False, split_cabin_glass=False, body_groups=None):
    inputs["game/m3_preview.hpp"] = b"// M3 preview seating and carrier orientation.\n"
    blob = path.read_bytes()
    if hashlib.sha256(blob).hexdigest() != SHA:
        raise ValueError("Expected the supplied Ddiaz Design GLB")
    n = int.from_bytes(blob[12:16], "little")
    g = json.loads(blob[20 : 20 + n])

    def view(i):
        v = g["bufferViews"][i]
        offset = n + 28 + v.get("byteOffset", 0)
        return memoryview(blob)[offset : offset + v["byteLength"]]

    def accessor(i):
        a = g["accessors"][i]
        count = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
        dt = {5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
        return np.frombuffer(
            view(a["bufferView"]), dt, count * a["count"], a.get("byteOffset", 0)
        ).reshape(-1, count)

    def bitmap(t):
        image = g["images"][g["textures"][t["index"]]["source"]]
        return Image.open(io.BytesIO(view(image["bufferView"]))).convert("RGB")

    # One indexed surface per rigid part. Keep the livery at its native resolution.
    atlas = Image.new("RGB", (2048, 2048))
    orm = Image.new("RGB", atlas.size)
    if layered:
        detail = Image.new("RGB", atlas.size, (128, 128, 255))
        coat = Image.new("RGB", atlas.size, (0, 255, 0))
    tiles = []
    slot = 0
    for i, mat in enumerate(g["materials"]):
        if i == 2:
            x, y, w = 0, 0, 1024
        else:
            x, y, w = (1024 + (slot % 3) * 340, (slot // 3) * 340, 340)
            slot += 1
        tiles.append((x, y, w))
        p = mat["pbrMetallicRoughness"]
        base = (
            bitmap(p["baseColorTexture"])
            if "baseColorTexture" in p
            else Image.new("RGB", (1, 1), (185, 6, 8) if i == 12 else (37, 37, 38))
        )
        if i == 3:
            base = Image.new("RGB", (1, 1), (39, 55, 69))
        atlas.paste(base.resize((w, w)), (x, y))
        mr = np.ones((w, w, 3))
        if "metallicRoughnessTexture" in p:
            mr[:, :, 1:] = (
                np.asarray(bitmap(p["metallicRoughnessTexture"]).resize((w, w)))[
                    :, :, 1:
                ]
                / 255
            )
        mr[:, :, 1] = np.clip(mr[:, :, 1] * p.get("roughnessFactor", 1), 0.19, 0.91)
        mr[:, :, 2] *= p.get("metallicFactor", 1)
        if layered:
            if "normalTexture" in mat:
                detail.paste(bitmap(mat["normalTexture"]).resize((w, w)), (x, y))
            if "occlusionTexture" in mat:
                ao = bitmap(mat["occlusionTexture"]).resize((w, w))
                mr[:, :, 0] = np.asarray(ao)[:, :, 0] / 255
            if i == 2:
                # Pigmented base with a separately sampled dielectric topcoat.
                mr[:, :, 1] = 0.265 + 0.082 * (1 - mr[:, :, 2])
                mr[:, :, 2] *= 0.8
                coat.paste((255, 21, 0), (x, y, x + w, y + w))
            elif i in (3, 9, 12):
                mr[:, :, 1] = 0.078 if i == 3 else 0.111
                mr[:, :, 2] = 0
            elif i == 13:
                mr[:, :, 1] = 0.76
                mr[:, :, 2] = 0
            elif i == 10:
                coat.paste((173, 39, 0), (x, y, x + w, y + w))
        orm.paste(Image.fromarray((mr * 255).astype("uint8")), (x, y))
    meshes = [[], []]
    glass_groups = []
    if split_cabin_glass and not layered:
        raise ValueError("Separate M3 glazing requires the layered preview")

    names = []

    def visit(i, parent):
        node = g["nodes"][i]
        m = parent @ np.array(node.get("matrix", np.eye(4))).reshape(4, 4).T
        for child in node.get("children", []):
            visit(child, m)
        if "mesh" not in node:
            return
        for prim in g["meshes"][node["mesh"]]["primitives"]:
            attr = prim["attributes"]
            pos = accessor(attr["POSITION"]) @ m[:3, :3].T + m[:3, 3]
            normals = accessor(attr["NORMAL"]) @ np.linalg.inv(m[:3, :3])
            normals /= np.maximum(1e-10, np.linalg.norm(normals, axis=1, keepdims=True))
            uv = (
                accessor(attr["TEXCOORD_0"]).astype(float)
                if "TEXCOORD_0" in attr
                else np.zeros((len(pos), 2))
            )
            x, y, w = tiles[prim["material"]]
            original_uv = uv
            uv = (np.clip(uv, 0, 1) * (w - 3) + [x + 1.5, y + 1.5]) / 2048
            idx = accessor(prim["indices"]).astype("int64").reshape(-1, 3)
            if np.linalg.det(m[:3, :3]) < 0:
                idx = idx[:, ::-1]
            is_front = "FrontKit" in node["name"]
            if split_cabin_glass and prim["material"] == 3:
                glass_groups.append((is_front, len(meshes[is_front]), node["name"], original_uv))
            if not is_front:
                names.append(node["name"])
            meshes[is_front].append((pos, normals, uv, idx))

    for node in g["scenes"][g.get("scene", 0)]["nodes"]:
        visit(node, np.eye(4))
    allpos = np.vstack([p for group in meshes for p, *_ in group])
    origin = (allpos.max(0) + allpos.min(0)) * 0.5
    origin[1] = allpos[:, 1].min()
    scale = 4.62 / np.ptp(allpos[:, 2])
    if split_cabin_glass:
        from m3_windows import extract
        extract(inputs, g, glass_groups, meshes, origin, scale, bitmap, ident)
    if body_groups is not None:
        first = 0
        for owner, (_, _, _, faces) in zip(names, meshes[0], strict=True):
            body_groups.append((owner, first, len(faces)))
            first += len(faces)
    for group, name, idnum, offset in zip(
        meshes, ["compact", "front-assembly"], [1100, 51001], [0, 1.88]
    ):
        stream = io.StringIO()
        stream.write(
            f"vice-mesh-source 2\nvirtual_geometry dense\nname m3-{name}\nid {ident(idnum)}\n"
        )
        triangles = []
        start = 0
        for pos, normals, uv, idx in group:
            vertices = np.column_stack(
                ((pos - origin) * scale - [0, 0.72, offset], normals, uv)
            )
            np.savetxt(
                stream,
                vertices,
                fmt="vertex %.7g %.7g %.7g 1 1 1 %.7g %.7g %.7g %.8g %.8g",
            )
            triangles.append(idx + start)
            start += len(pos)
        np.savetxt(stream, np.vstack(triangles), fmt="triangle %d %d %d")
        inputs[f"assets/meshes/{name}.vmesh"] = stream.getvalue().encode()
    mat = "assets/materials/paint.vmat"
    source = (
        inputs[mat]
        .decode()
        .replace("metallic 0.35", "metallic 1")
        .replace("roughness 0.22", "roughness 1")
    )
    textures = [
        (atlas, "white", "srgb", 45000),
        (orm, "orm", "linear", 45003),
    ]
    if layered:
        source = source.replace(
            "fragment vice_surface_fs", "fragment vice_automotive_fs"
        )
        textures.extend(
            [(detail, "detail", "linear", 45002), (coat, "coat", "linear", 45001)]
        )
    for img, slot, color, key in textures:
        buf = io.BytesIO()
        img.save(buf, "PPM")
        inputs[f"assets/images/m3-{slot}.ppm"] = buf.getvalue()
        inputs[f"assets/textures/m3-{slot}.vtex"] = (
            f'vice-texture-source 1\nid {ident(key+930)}\nimage "images/m3-{slot}.ppm"\ncolor_space {color}\n'.encode()
        )
        source = source.replace(ident(key), ident(key + 930))
    inputs[mat] = source.encode()
