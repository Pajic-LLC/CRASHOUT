"""Charger-specific primitive assignments, VICE thin glass and rigid vehicle lamps."""

import io

import numpy as np
from brickell import ident
from PIL import Image

SIGNAL = "1db2ef12-eebf-42c9-b6b5-235e671b6cfb"
MOUNT = "ccf4f149-ba8b-4ea9-83fc-bd75fe219781"
# GLB node indices. The stock material uses alpha coverage only, so supply optical
# transmission and film roughness here. Source geometry stays in chassis space.
PANES = {311: 0, 198: 1, 279: 2, 398: 3, 424: 4, 283: 5, 345: 6}


def classify(node, material):
    if node in PANES:
        return PANES[node]
    if node in (132, 313):
        return 13
    if material in (27, 20, 40, 61, 31, 49):
        return 7
    if material in (62, 56):
        return 8 if node in (363, 305) else 9
    if node == 168:
        return 10
    if node == 299:
        return 11
    if node == 418:
        return 12
    if material in (22, 26, 37, 52):
        return 14
    return None


def install(inputs, rows, sections, start):
    def tex(key, img, color):
        buf = io.BytesIO()
        img.save(buf, "PNG")
        inputs[f"assets/images/srt-{key}.png"] = buf.getvalue()
        inputs[f"assets/textures/srt-{key}.vtex"] = (
            f'vice-texture-source 1\nid {ident(key)}\nimage "images/srt-{key}.png"\ncolor_space {color}\n'.encode()
        )

    tex(18950, Image.new("RGBA", (2, 2), "white"), "srgb")
    tex(18951, Image.new("RGB", (2, 2), (128, 128, 255)), "linear")
    tex(18952, Image.new("RGB", (2, 2), "white"), "linear")

    def register(key):
        rows.insert(1, "resource " + ident(key))

    def mat(key, body, emit, power, rough=0.25, glass=None, texture=18950):
        register(key)
        two = "thin_glass_two_sided 1\n" if glass else ""
        shader = "vice_imported_thin_glass_fs" if glass else "vice_surface_fs"
        src = (
            f'vice-render-material {5 if glass else 3}\nid {ident(key)}\nshader "shaders/vice_surface_v3.hlsl"\n'
            f"vertex vice_surface_vs\nfragment {shader}\nbase_color {body} 1\nmetallic 0\n{two}roughness {rough}\n"
            f"base_color_texture {ident(texture)}\nnormal_texture {ident(18951)}\n"
            f"orm_texture {ident(glass or 18952)}\nemissive_texture {ident(texture)}\n"
            f"normal_scale 0\nemissive_color {emit}\nemissive_intensity {power}\n"
            "sampler linear linear linear repeat repeat repeat 4\n"
        )
        inputs[f"assets/materials/srt-{key}.vmat"] = src.encode()

    for j, (amount, tint, rough) in enumerate(
        [(235, ".89 .96 .96", 0.055), (207, ".83 .91 .94", 0.068), (247, ".98 .99 1", 0.044)]
    ):
        tex(18953 + j, Image.new("RGB", (2, 2), (amount, 255, 0)), "linear")
        mat(18900 + j, tint, "0 0 0", 0, rough, 18953 + j)
    for key, brightness in [(18903, 0), (18904, 15)]:
        mat(key, ".6 .62 .67", "1 .94 .86", brightness)
    for key, brightness in [(18905, 0), (18906, 0.85), (18907, 12)]:
        mat(key, ".32 .003 .001", "1 .027 .007" if key == 18907 else "1 .005 .002", brightness)
    for key, brightness in [(18908, 0), (18909, 6)]:
        mat(key, ".38 .41 .46", "1 .95 .86", brightness)
    # The high centre stop light stays dark on running lights alone.
    mat(18911, ".32 .003 .001", "0 0 0", 0)
    mat(18910, "1 1 1", "1 1 1", 0.58, texture=45930)
    rows[1:1] = [
        f'component {MOUNT} 1 "Vehicle lamp mount" fields 8 1 id "carrier" 2 integer "role" 3 real "x" 4 real "y" 5 real "z" 6 id "lit_material" 7 id "brake_material" 8 real "tail_fraction"',
        f'component {SIGNAL} 1 "Vehicle lamp state" fields 3 1 bool "headlamps" 2 bool "reverse_gear" 3 bool "service_brake"',
    ]
    car = next(i for i, r in enumerate(rows) if r.startswith("entity " + ident(2) + " "))
    rows[car] += f" state {SIGNAL} 1 3 1 bool 1 2 bool 0 3 bool 0"
    # Each optical origin is outside the exterior shell. Emitters remain in
    # their original position inside the lens by subtracting the mount below.
    lamps = {
        8: (1, (-0.667, 0.021, 2.56), "spot 1 .95 .86 23 38 19 -.035 -.076 1 .04", 18903, 18904, 18904),
        9: (1, (0.667, 0.021, 2.56), "spot 1 .95 .86 23 38 19 .035 -.076 1 .04", 18903, 18904, 18904),
        10: (2, (0, 0.181, -2.56), "spot 1 .016 .006 1.9 4.2 68 0 -.28 -1 .02", 18905, 18906, 18907),
        11: (2, (0, 0.193, -2.56), "spot 1 .014 .004 1.3 3.4 65 0 -.32 -1 .03", 18905, 18906, 18907),
        12: (2, (0, 0.657, -2.56), "spot 1 .015 .004 .15 1.5 32 0 -.1 -1 .02", 18905, 18911, 18907),
        13: (3, (0, 0.21, -2.56), "spot 1 .96 .89 5 8 41 0 -.14 -1 .06", 18908, 18909, 18909),
    }
    for j, group in enumerate(sections):
        if not group:
            raise ValueError(f"Missing source role {j}")
        mesh = 18920 + j
        register(mesh)
        entity = 18970 + j
        mount = np.zeros(3)
        mat_id = 18910 if j == 14 else 18902 if j == 7 else 18900 if j in (0, 2, 3) else 18901
        prefix = suffix = ""
        if j in lamps:
            role, xyz, light, mat_id, lit, brake = lamps[j]
            mount = np.array(xyz)
            x, y, z = xyz
            prefix = f"light {light} enabled "
            suffix = (
                f" state {MOUNT} 1 8 1 id {ident(2)} 2 integer {role} 3 real {x} 4 real {y} 5 real {z} "
                f"6 id {ident(lit)} 7 id {ident(brake)} 8 real {0.0001 if j == 12 else 0.16}"
            )
        stream = io.StringIO()
        stream.write(
            f"vice-mesh-source 2\nvirtual_geometry dense\nname charger-optic-{j}\nid {ident(mesh)}\n"
        )
        faces = []
        at = 0
        for v, f in group:
            v = v.copy()
            v[:, :3] -= mount
            np.savetxt(stream, v, fmt="vertex %.7g %.7g %.7g 1 1 1 %.7g %.7g %.7g %.8g %.8g")
            faces.append(f + at)
            if j in lamps:
                faces.append(f[:, ::-1] + at)
            at += len(v)
        np.savetxt(stream, np.vstack(faces), fmt="triangle %d %d %d")
        inputs[f"assets/meshes/charger-optic-{j}.vmesh"] = stream.getvalue().encode()
        x, y, z = start
        rotation = "0 0 0 1" if j in lamps or x == 0 else "0 .707106781 0 .707106781"
        rows.append(
            f"entity {ident(entity)} spatial {x} {y} {z} 1 transform {rotation} 1 1 1 {prefix}resource render_mesh {ident(mesh)} resource render_material {ident(mat_id)}{suffix}"
        )
