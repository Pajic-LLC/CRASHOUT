"""Private native sound audition with the user's exact Charger GLB. No remote asset dependencies."""

import hashlib
import io
import json
from pathlib import Path

from brickell import FIRST_BLOCK, ident

SHA = "84056f1511468333593cd9107e8066c127c993c25a74be075d68dba3d6262c49"
SLUG = "dodge-charger-srt-2018"


def install(inputs, library):
    import numpy as np
    from PIL import Image

    directory = Path(library) / "Incoming" / SLUG / SHA
    glb = (directory / "dodge_charger_srt_2018.glb").read_bytes()
    if hashlib.sha256(glb).hexdigest() != SHA:
        raise ValueError("Charger GLB revision mismatch")
    intake = json.loads((directory / "intake.json").read_text())
    bank = Path(library) / "Audio" / SLUG / SHA / "Hellcat"
    profile = json.loads((bank / "vehicle.json").read_text())
    if (
        profile["asset_id"] != intake["asset_id"]
        or profile["source_revision_sha256"] != SHA
        or intake["source_revision_sha256"] != SHA
    ):
        raise ValueError("Vehicle / motor bank mismatch")
    n = int.from_bytes(glb[12:16], "little")
    doc = json.loads(glb[20 : 20 + n])

    def view(i):
        v = doc["bufferViews"][i]
        start = n + 28 + v.get("byteOffset", 0)
        return memoryview(glb)[start : start + v["byteLength"]]

    def acc(i):
        a = doc["accessors"][i]
        dtype = {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]]
        return np.frombuffer(
            view(a["bufferView"]),
            dtype,
            count=a["count"] * {"VEC3": 3, "VEC2": 2, "SCALAR": 1}[a["type"]],
            offset=a.get("byteOffset", 0),
        ).reshape(a["count"], -1)

    # Preserve the imported texture UVs in a dense single-material preview atlas.
    atlas = Image.new("RGB", (2304, 2048))
    normal = Image.new("RGB", atlas.size, (128, 128, 255))
    coat = Image.new("RGB", atlas.size, (0, 255, 0))
    orm = Image.new("RGB", atlas.size)
    for i, material in enumerate(doc["materials"]):
        p = material["pbrMetallicRoughness"]
        rgb = tuple(
            round(max(0.002, f) ** (1 / 2.2) * 255) for f in p.get("baseColorFactor", [0.025] * 3)[:3]
        )
        if "baseColorTexture" in p:
            tex = doc["textures"][p["baseColorTexture"]["index"]]
            img = (
                Image.open(io.BytesIO(view(doc["images"][tex["source"]]["bufferView"])))
                .convert("RGBA")
                .convert("RGB")
            )
        else:
            img = Image.new("RGB", (1, 1), rgb)
        rough = max(0.17, p.get("roughnessFactor", 1))
        metal = p.get("metallicFactor", 1)
        if i in (0, 16):
            img = Image.new("RGB", (1, 1), (43, 46, 51))
            rough, metal = 0.21, 0.56
        # Absolute zero in the source suppresses even the alloy reflections.
        if i in (7, 67, 39):
            img = Image.new("RGB", (1, 1), (77, 80, 84) if i != 39 else (105, 111, 118))
            rough, metal = 0.25, 0.78
        if i == 60:
            img = Image.new("RGB", (1, 1), (32, 32, 33))
            rough, metal = 0.73, 0
        if i in (27, 42, 49):
            img = Image.new("RGB", (1, 1), (40, 51, 60))
            rough, metal = 0.12, 0.63
        at = (256 * (i % 9), 256 * (i // 9))

        def image_at(key):
            index = doc["textures"][key["index"]]["source"]
            pic = Image.open(io.BytesIO(view(doc["images"][index]["bufferView"])))
            return pic.convert("RGBA").convert("RGB").resize((256, 256))

        if "normalTexture" in material:
            normal.paste(image_at(material["normalTexture"]), at)
        if i in (0, 16):
            coat.paste((255, 21, 0), (*at, at[0] + 256, at[1] + 256))
            rough = 0.335
        atlas.paste(img.resize((256, 256)), at)
        packed = np.ones((256, 256, 3))
        if "metallicRoughnessTexture" in p:
            packed[:, :, 1:] = np.asarray(image_at(p["metallicRoughnessTexture"]))[:, :, 1:] / 255
        if "occlusionTexture" in material:
            packed[:, :, 0] = np.asarray(image_at(material["occlusionTexture"]))[:, :, 0] / 255
        packed[:, :, 1] = np.clip(packed[:, :, 1] * rough, 0.09, 1)
        packed[:, :, 2] *= metal
        orm.paste(Image.fromarray(np.uint8(255 * packed)), at)
    mat = (
        inputs["assets/materials/paint.vmat"]
        .decode()
        .replace("metallic 0.35", "metallic 1")
        .replace("roughness 0.22", "roughness 1")
    )
    mat = mat.replace("fragment vice_surface_fs", "fragment vice_automotive_fs")
    for image, key, name, color in [
        (normal, 45002, "detail", "linear"),
        (coat, 45001, "coat", "linear"),
        (atlas, 45000, "paint", "srgb"),
        (orm, 45003, "orm", "linear"),
    ]:
        buf = io.BytesIO()
        image.save(buf, "PPM")
        inputs[f"assets/images/charger-{name}.ppm"] = buf.getvalue()
        inputs[f"assets/textures/charger-{name}.vtex"] = (
            f'vice-texture-source 1\nid {ident(key + 930)}\nimage "images/charger-{name}.ppm"\ncolor_space {color}\n'.encode()
        )
        mat = mat.replace(ident(key), ident(key + 930))
    inputs["assets/materials/paint.vmat"] = mat.encode()
    import charger_optics

    optics = [[] for _ in range(15)]
    parts = [[] for _ in range(10)]
    # The measured tyre centres are in the supplied scene's transformed coordinates.
    scale = 5.1 / 10.206857
    origin = np.array([0, 2.17174325, -1.245817])
    pivots = [(0, 0.72, 0), (0, 0.72, 1.88)]
    for j in range(4):
        pivots += [((1 if j % 2 else -1) * 0.84, 0.379, 1.614 if j < 2 else -1.424)] * 2

    def visit(index, parent):
        node = doc["nodes"][index]
        m = parent @ np.array(node.get("matrix", np.eye(4))).reshape(4, 4).T
        for child in node.get("children", []):
            visit(child, m)
        if "mesh" not in node:
            return
        for p in doc["meshes"][node["mesh"]]["primitives"]:
            i = p["material"]
            attr = p["attributes"]
            pos = (acc(attr["POSITION"]) @ m[:3, :3].T + m[:3, 3] - origin) * scale
            normals = acc(attr["NORMAL"]) @ np.linalg.inv(m[:3, :3])
            normals /= np.maximum(1e-9, np.linalg.norm(normals, axis=1, keepdims=True))
            st = acc(attr["TEXCOORD_0"]) if "TEXCOORD_0" in attr else np.zeros((len(pos), 2))
            uv = (np.clip(st, 0, 1) * 252 + [256 * (i % 9) + 2, 256 * (i // 9) + 2]) / atlas.size
            tri = acc(p["indices"]).astype("int64").reshape(-1, 3)
            if np.linalg.det(m[:3, :3]) < 0:
                tri = tri[:, ::-1]
            role = charger_optics.classify(index, i)
            if role is not None:
                optics[role].append(
                    (np.column_stack((pos - [0, 0.72, 0], normals, uv if role == 14 else st)), tri)
                )
                continue
            part = int(index in (307, 387, 388, 265, 110, 329, 476))
            if i in (4, 7, 17, 38, 39, 50, 60, 67):
                x, _, z = pos.mean(0)
                corner = int(x > 0) + 2 * int(z < 0)
                fixed = i in (4, 38) or (i == 17 and len(pos) < 500)
                part = 2 + corner * 2 + int(fixed)
            parts[part].append((np.column_stack((pos - pivots[part], normals, uv)), tri))

    for index in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        visit(index, np.eye(4))
    rows = inputs[FIRST_BLOCK].decode().splitlines()
    car = next(r.split() for r in rows if r.startswith("entity " + ident(2) + " "))
    placement = tuple(map(float, car[3:6]))
    for part, sections in enumerate(parts):
        name = ["compact", "front-assembly"][part] if part < 2 else f"charger-wheel-{part - 2}"
        resource = [1100, 51001][part] if part < 2 else 18800 + part
        buf = io.StringIO()
        buf.write(f"vice-mesh-source 2\nvirtual_geometry dense\nname charger-{name}\nid {ident(resource)}\n")
        triangles, start = [], 0
        for vertices, tri in sections:
            np.savetxt(buf, vertices, fmt="vertex %.7g %.7g %.7g 1 1 1 %.7g %.7g %.7g %.8g %.8g")
            triangles.append(tri + start)
            start += len(vertices)
        np.savetxt(buf, np.vstack(triangles), fmt="triangle %d %d %d")
        inputs[f"assets/meshes/{name}.vmesh"] = buf.getvalue().encode()
        if part >= 2:
            x, y, z = pivots[part]
            rows.insert(1, "resource " + ident(resource))
            rows.append(
                f"entity {ident(8798 + part)} spatial {x} {y + 0.08} {z} 1 resource render_mesh {ident(resource)} resource render_material {ident(40004)}"
            )
    charger_optics.install(inputs, rows, optics, placement)
    inputs[FIRST_BLOCK] = ("\n".join(rows) + "\n").encode()
    from motor_bank import install as install_motor

    install_motor(inputs, bank)
