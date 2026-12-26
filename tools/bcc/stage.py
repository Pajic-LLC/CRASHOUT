"""Compose a fresh game World from the v34-derived scene. No district bundle."""

import sys, json, io, math, shutil, hashlib, os
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
import numpy as np
from PIL import Image
import pavement

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "tools"))
sys.path.insert(0, str(Path(__file__).parent))
from finish import SURFACES
from brickell import ident, lighting_bindings, FIRST_BLOCK
from arcade_population import world_rows
import centre, m3_preview

w, vice, m3 = map(Path, sys.argv[-3:])
dest = w / "stage"
if (dest / "assets").exists():
    raise FileExistsError("Stage into a new directory to avoid packaging obsolete meshes")
maps = w / "maps"


def uid(key):
    return str(uuid5(NAMESPACE_URL, "crashout/bcc/v34/" + key))


def put(name, data):
    p = dest / name
    p.parent.mkdir(exist_ok=True, parents=True)
    if isinstance(data, str):
        data = data.encode()
    if not p.exists() or p.read_bytes() != data:
        p.write_bytes(data)


inputs = {
    k: (root / k).read_bytes()
    for k in json.loads((root / "build-inputs.json").read_text())["files"]
}
from check_gait import verify as verify_gait

verify_gait(w / "tyler" / "tyler.vrig")
centre.install(inputs, w / "tyler", ("hair", "studs"))
# Only opt into separate panes with the matching runtime pose follower.
split_glass = b"follow_glass" in inputs.get("game/gameplay_controls.hpp", b"")
wheel_groups = []
m3_preview.install(
    inputs, m3, layered=True, split_cabin_glass=split_glass, body_groups=wheel_groups
)
import tailoring

tailoring.install(inputs, ident)
proj = inputs["crashout.viceproj"].decode().splitlines()
proj[1:4] = [
    "id " + ident(9334),
    'name "CRASHOUT Brickell City Centre"',
    'game_name "CRASHOUT | Brickell City Centre | WASD | RMB orbit | 1 Day  2 Night"',
]
inputs["crashout.viceproj"] = "\n".join(proj) + "\n"
for shader in ["vice_surface_v3.hlsl", "vice_gpu_pbr_surface.hlsl"]:
    inputs["assets/shaders/" + shader] = (vice / "assets/shaders" / shader).read_bytes()
rows = []
resources = set()
lights = []
day = uid("day")
night = uid("night")
# Only retain game actors, vehicle constraints, audio, and session state.
for line in inputs.pop(FIRST_BLOCK).decode().splitlines():
    t = line.split()
    if not t:
        continue
    if t[0] == "resource":
        if t[1] not in {ident(i) for i in range(50000, 50005)}:
            resources.add(t[1])
        continue
    if t[0] == "entity":
        num = int(t[1][-12:], 16)
        if num in (6, 7, 10, 11, 12, 13, 14) or num >= 20000:
            continue
        if num == 1:
            t[3:6] = ["74.22", ".025", "13.42"]
            t[7:7] = "transform 0 1 0 0 1 1 1".split()
            t.extend(f"audio_emitter {ident(8400)} 0 .40 1 2.1 16 0 0".split())
        if num == 4:
            t[3:6] = "74.22 1.56 17.54".split()
            t[8:12] = "0 0 0 1".split()
            t[17:20] = ["65", ".05", "850"]
            t.extend(["resource", "sky_environment", day])
        if num in [2, 620]:
            t[3:6] = ["78.3" if num == 2 else "80.18", ".69", "14.68"]
            t[7:7] = "transform 0 .707106781 0 .707106781 1 1 1".split()
            if num == 2:
                t.extend(f"audio_emitter {ident(8405)} 0 .08 1 2 38 1 1".split())
            else:
                # The inherited bumper has an omnidirectional bulb below
                # the grille. Preserve the breakaway part and constraint.
                idx = t.index("light")
                assert t[idx + 1] == "point" and t[idx + 7] == "enabled"
                del t[idx : idx + 8]
        if num in [3, 203]:
            t[3:6] = "66.3 .012 -24.9".split()
        line = " ".join(t)
    rows.append(line)
for i in (8400, 8401, 8402, 8403, 8404, 8405, 8408, 8409):
    resources.add(ident(i))
for n, s in enumerate([8403, 8404, 8408, 8409]):
    rows.append(
        f"entity {ident(8420+n)} spatial 78.3 .93 14.68 1 audio_emitter {ident(s)} 0 0 1 4 22 0 1"
    )
for n, x in enumerate([60, 93]):
    rows.append(
        f"entity {ident(8410+n)} spatial {x} 1.6 -38 1 audio_emitter {ident(8401+n)} 0 .29 1 5 22 1 1"
    )
walks = [
    (65.73, 5, 20),
    (86, 12, 25),
    (66.1, 55, 67),
    (85.6, 52, 60),
    (65.95, 34, 42),
    (86.1, 35, 42),
    (66.62, 9, 18),
    (85.68, 2, 12),
]
for line in world_rows(True):
    t = line.split()
    if t[0] == "resource":
        resources.add(t[1])
        continue
    i = (int(t[1][-12:], 16) - 8540) // 2
    x, lo, hi = walks[i]
    t[3:6] = [str(x), ".04", str(-lo)]
    rows.append(" ".join(t))
crowd = inputs["game/arcade_crowd.hpp"].decode()
a = crowd.index("  static constexpr Destination destinations_")
b = crowd.index("  static constexpr Destination west_transit_")
paths = [
    "{"
    + ",".join(
        "{%.3fF,%.3fF,%.2fF,%.2fF}" % (x + dx, -y, t, az)
        for dx, y, t, az in [
            (0, lo, 1, 0),
            (0.21, hi, 1.5, 3.14),
            (-0.3, hi - 2, 2, -1.57),
            (-0.14, lo + 1, 1, 0),
        ]
    )
    + "}"
    for x, lo, hi in walks
]
inputs["game/arcade_crowd.hpp"] = (
    crowd[:a]
    + "  static constexpr Destination destinations_[agent_count][4]={\n"
    + ",\n".join(paths)
    + "};\n"
    + crowd[b:]
)


def env(key, identifier, local, bright):
    resources.add(identifier)
    put(
        "assets/environments/" + key + ".venv",
        f"""vice-environment 1
id {identifier}
image "images/{key}.hdr"
color_space linear
scope {"local" if local else "global"}
intensity {bright}
rotation_degrees 0
irradiance_size 32 16
specular_size {"1024 512" if key.startswith("eighth") else "512 256"}
specular_mips 8
brdf_lut_size 64
samples 24
""",
    )
    put(
        "assets/images/" + key + ".hdr",
        (
            (maps / (key + ".hdr")).read_bytes()
            if local
            else (w / (key + ".hdr")).read_bytes()
        ),
    )


for time, sk in [("day", day), ("night", night)]:
    env(time, sk, False, 0.85 if time == "day" else 2.21)
    for name, x, y, z, ext in [
        ("dining", 113, -33.14, 1.58, "19 3.1 6.8"),
        ("eighth", 78.3, -14.68, 1.16, "16 12 15"),
        ("crossing", 76, 12, 5, "23 17 29"),
        ("seventh", 117.1, 89.6, 4.8, "34 18 32"),
        ("west", 65.8, 38.2, 2.4, "32 17 25"),
        ("garden", 152, 37.21, 7.044, "31 11 17"),
        ("atrium", 121, 38, 7, "34 18 23"),
        ("north", 121, 132, 7, "24 18 34"),
        ("skyline", 78, -17, 64, "120 46 125"),
    ]:
        k = name + ("-night" if sk == night else "")
        env(k, uid(k), True, 1.0)
        rows.append(
            f'entity {uid("probe"+k)} spatial {x} {z} {-y} 1 transform 0 0 0 1 1 1 1 reflection_probe {ext} 3 0 enabled resource reflection_environment {uid(k)} resource sky_environment {sk}'
        )


def tex(k, img, srgb):
    buff = io.BytesIO()
    img.convert("RGB").save(buff, "PPM")
    put("assets/images/" + k + ".ppm", buff.getvalue())
    put(
        "assets/textures/" + k + ".vtex",
        f'vice-texture-source 1\nid {uid("tex"+k)}\nimage "images/{k}.ppm"\ncolor_space {"srgb" if srgb else "linear"}\n',
    )
    return uid("tex" + k)


scene = json.loads((w / "mesh/scene.json").read_text())


def shop_seed(index):
    # Same uint32 hash as vice_window_room_radiance for pane code 1.
    # VICE applies the pane filter to non-white charts. Select a lit, open
    # display instead of the occasional apartment shade or unlit room.
    seed = 71 + index * 347
    while True:
        h = ((seed ^ 0x27D4EB2D ^ 0x9E3779B9) * 0x85EBCA6B) & 0xFFFFFFFF
        h ^= h >> 13
        if ((h >> 8) & 3) != 0 and ((h >> 6) & 3) == 0:
            return seed
        seed += 1


for key in sorted(set(item[1] for item in scene["meshes"])):
    color, normal, orm, emit = [ident(i) for i in [45000, 45002, 45003, 45001]]
    alpha = 1
    strength = 0
    extra = ""
    metal = 0
    rough = 0.57
    normalScale = 0
    version = 4
    vs = "vice_gpu_pbr_vs"
    fs = "vice_gpu_pbr_fs"
    shader = "vice_gpu_pbr_surface.hlsl"
    if key == "leaf":
        rough = 0.68
    if key in ("glass", "showglass", "distantleaf") or key.startswith("room"):
        version = 5
        vs = "vice_surface_vs"
        shader = "vice_surface_v3.hlsl"
        if key == "distantleaf":
            fs = "vice_thin_foliage_fs"
            rough = 0.64
        elif key in ("glass", "showglass"):
            fs = "vice_architectural_glass_fs"
            rough = 0.09
            alpha = 0.105 if key == "glass" else 0.202
        else:
            fs = "vice_window_room_fs"
            rough = 0.092
            alpha = 0.161
            i = int(key[4:])
            emit = tex(key, Image.open(maps / (key + ".png")), True)
            strength = 0.67 if i >= 12 else 0.36 if i < 8 else 0.29
            extra = f"window_room_depth_ratio {1.47 if i<12 else 1.08}\nwindow_room_seed {shop_seed(i) if i>=12 else 71+i*347}\n"
    if key == "polish":
        metal = 0.5
        rough = 0.174
    if key == "metal":
        metal = 0.75
        rough = 0.291
    if key == "lit":
        strength = 1.28
        emit = ident(45000)
    if key == "signal":
        strength = 2.4
        emit = ident(45000)
    if key in SURFACES or key in ("road", "marking"):
        prefix = "asphalt_02" if key in ("road", "marking") else SURFACES[key][0]

        def img(k):
            return Image.open(maps / (prefix + "-" + k + ".jpg")).convert("RGB")

        diff = img("Diffuse")
        tangent = img("nor_gl")
        normal = tex(key + "n", tangent, False)
        g = img("Rough").getchannel("R")
        white = Image.new("L", g.size, 255)
        ao = white
        if key in ("road", "marking"):
            diff, ao, g = pavement.maps(diff, tangent, g, key == "marking")
            rough, normalScale = (0.96, 0.61) if key == "road" else (0.95, 0.45)
        else:
            rough, normalScale = SURFACES[key][3:]
        color = tex(key, diff, True)
        orm = tex(key + "orm", Image.merge("RGB", (ao, g, white)), False)
    mat = uid("mat" + key)
    resources.add(mat)
    put(
        "assets/materials/bcc-" + key + ".vmat",
        f"""vice-render-material {version}
id {mat}
shader "shaders/{shader}"
vertex {vs}
fragment {fs}
base_color 1 1 1 {alpha}
metallic {metal}
roughness {rough}
normal_scale {normalScale}
emissive_color {"1 0.005 0.001" if key=="signal" else "1 0.93 0.84"}
emissive_intensity {strength}
sampler linear linear linear repeat repeat repeat 6
base_color_texture {color}
normal_texture {normal}
orm_texture {orm}
emissive_texture {emit}
{extra}""",
    )
import escalators

inputs["game/gameplay_controls.hpp"] = (
    escalators.bindings().encode() + inputs["game/gameplay_controls.hpp"]
)
for mesh, k, n in scene["meshes"]:
    actor = (
        ident(escalators.BASE + scene["flights"][mesh])
        if mesh in scene["flights"]
        else uid("entity" + mesh)
    )
    resources.add(mesh)
    put(
        "assets/meshes/" + mesh + ".vmesh",
        (w / "mesh" / (mesh + ".vmesh")).read_bytes(),
    )
    rows.append(
        f'entity {actor} spatial 0 0 0 1 transform 0 0 0 1 1 1 1 resource render_mesh {mesh} resource render_material {uid("mat"+k)}'
    )


site_shell = []


def box(x1, x2, y1, y2, base=-0.25, top=4):
    # Retain the street plane and the datum slabs as solids. Group fixed
    # obstructions and flights into spatially compact collision meshes.
    if top > 0.10:
        site_shell.append((x1, x2, y1, y2, base, top))
        return
    rows.append(
        f'entity {uid("solid"+str(len(rows)))} spatial {(x1+x2)/2} {(base+top)/2} {-(y1+y2)/2} 1 transform 0 0 0 1 {x2-x1} {top-base} {y2-y1} rigid_box static .5 .5 .5 0 0 0 0 0 0 1 0 discrete solid'
    )


box(-125, 220, -142, 198, -1, -0.048)
for x1, x2 in [(64, 70.5), (81.5, 88)]:
    box(x1, x2, -8, 84, -0.2, 0)
for rect in [
    (-84, 56.87, -2, 21.78),
    (-84, 56.84, 54.98, 79),
    (95.6, 191, -0.67, 21.79),
    (95.63, 102.95, 54.98, 79),
    (128.91, 191, 49.44, 79),
    (86.5, 102.42, 100.9, 186),
    (140, 191, 100.9, 186),
    (102.42, 140, 177.62, 186),
    (-54, 64, -113, -70),
    (89, 152, -113, -40),
    (89, 95, -40, -30),
    (131, 152, -40, -28),
    (-68, -6, -68, -29),
    (51, 67, -67, -41),
    (-4.68, 20.08, -68.52, -48.2),
    (23.16, 51.31, -61.73, -46.02),
    (27.56, 51.31, -65.47, -61.73),
    (67, 68.6, -56.12, -51.9, -0.1, 1.48),
    (-55, -54, -115, 117),
    (150, 151, -115, 117),
    (-55, 151, -116, -115),
    (-55, 86, 115, 116),
]:
    box(*rect)


# Gekkō north glazing follows the local 1.87 degree podium skew.
def restaurant(u, v):
    return 94.97 + u * 0.99947 - v * 0.03255, -29.63 + u * 0.03255 + v * 0.99947


def booth(u, v, w, d, height=1.3):
    x, y = restaurant(u, v)
    box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, -0.16, height)


for i in range(24):
    if i not in (19, 20):
        booth((i + 0.5) * 1.5, 0, 1.51, 0.15, 2.46)
for u in (0, 36):
    booth(u, -5.29, 0.43, 10.6, 3.5)
booth(18, -10.51, 36, 1.23, 3.4)
for j in range(12):
    booth(1.5 + j * 2.26, 1.54, 1.47, 1.38)
for u in (3, 6, 10, 13, 16, 19, 22, 25, 33.8):
    for v in (-2.3, -5.42):
        if u >= 8 or v > -3:
            booth(u, v, 1.52, 1.51)
for u, span, v in [(4.1, 7.3, -6.94), (18, 14, -8.38), (33, 4.7, -8.36)]:
    booth(u, v + 0.39, span, 1.76)
from shops import collider_bounds, shell_mesh

fronts = json.loads((w / "tenants.json").read_text())["fronts"]
for level in sorted({f["level"] for f in fronts}):
    identifier = uid(f"shop-shell-{level}")
    bounds = collider_bounds([f for f in fronts if f["level"] == level])
    put(f"assets/meshes/retail-collision-{level}.vmesh", shell_mesh(identifier, bounds))
    resources.add(identifier)
    rows.append(
        f'entity {uid("shop-block"+str(level))} spatial 0 0 0 1 transform 0 0 0 1 1 1 1 resource static_collision_mesh {identifier}'
    )
box(128.78, 191, 27, 50)
box(57.84, 58.75, 39.35, 40.92)
box(58.39, 61.38, 31.28, 45.37, 4.69, 5.42)
box(67.315, 85.415, 32.11, 44.97, 4.46, 5.42)
box(67.315, 85.415, 39.23, 44.97, 5.42, 10.71)
box(114.43, 127.44, 82, 97.42, 4.46, 5.42)
box(121.61, 127.44, 82, 97.42, 5.42, 10.71)
for x in (68.63, 83.45):
    for y in (3, 11.43, 17.5, 26, 44.63, 54.74, 66.3, 73.53):
        box(x - 0.82, x + 0.82, y - 1.71, y + 1.71, -0.1, 1.15)
for x in (69.43, 82.96):
    box(x - 0.21, x + 0.21, -4.14, -3.71)
for j in range(38):
    box(58.18 - j * 0.287, 58.47 - j * 0.287, 35.52, 39.18, -0.1, (j + 1) * 0.1425)
box(42.54, 47.54, 29.68, 44.96, 4.85, 5.42)
for z in (5.42, 10.71, 15.97):
    for y1, y2 in [(27.2, 31.36), (45.18, 49.44)]:
        box(-3.43, 190 if z < 15 else 64, y1, y2, z - 0.68, z)
    if z < 15:
        for x in (65.53, 86.92):
            box(x - 1.67, x + 1.67, 31.2, 45.23, z - 0.64, z)
        for x in (110.5, 121.1):
            box(x - 2.1, x + 2.1, 49.37, 79, z - 0.68, z)
        for x in (111, 130.81):
            box(x - 3.45, x + 3.45, 78.4, 101.1, z - 0.82, z)
        for y in (80.5, 98.88):
            box(114.15, 127.84, y - 1.7, y + 1.7, z - 0.86, z)
    for x in (110.12, 131.78):
        box(x - 2.04, x + 2.04, 100.86, 172, z - 0.68, z)
for x, y, base, top, sign, gap in escalators.BANKS[1:]:
    for j in range(escalators.N):
        cx = x + sign * j * escalators.PITCH
        z = base + (top - base) * (j + 1) / escalators.N
        box(cx - 0.144, cx + 0.144, y - 1.75, y + 1.75, z - 0.18, z)
    cx = x + sign * 12.34
    box(cx - 1.61, cx + 1.61, y - 7.64, y + 7.64, top - 0.56, top)
    if base:
        cx = x - 1.45 * sign
        box(cx - 1.595, cx + 1.595, y - 7.64, y + 7.64, base - 0.56, base)
for x in (116.18, 125.83):
    for y in (110, 125, 140, 155, 165):
        box(x - 1.44, x + 1.44, y - 1.44, y + 1.44, -0.1, 0.55)
for y, z in [(115, 5.42), (150, 10.71)]:
    box(111.95, 130.05, y - 1.75, y + 1.75, z - 0.56, z)
box(-9.3, -8.98, 27, 50, -0.1, 20)
for x, y in [(63.14, 37.64), (91.3, 38.1), (44, 37.6), (33, 38)]:
    box(x - 2.5, x + 2.5, y - 0.98, y + 0.98, -0.1, 0.6)


# The generic street collider is 55.5 mm lower than the retail slabs.
# Append these shapes to preserve the IDs of all existing collision bodies.
import concourse

for limits in concourse.SLABS:
    box(*limits, base=-0.2, top=concourse.FINISH)


box(*concourse.DECK, base=4.6, top=5.442)
box(172.14, 190.12, 31.29, 45.24, 10.11, 10.71)
box(183.75, 190.12, 31.4, 45.11, 5.42, 10.11)

for x, y, length, deg in concourse.ISLANDS:
    theta = -math.radians(deg) / 2
    rows.append(
        f'entity {uid("garden"+str(x))} spatial {x} 5.677 {-y} 1 transform 0 {math.sin(theta)} 0 {math.cos(theta)} {length} .47 1.57 rigid_box static .5 .5 .5 0 0 0 0 0 0 1 0 discrete solid'
    )

# Office frontage and enclosed coffee bar.
box(179.29, 180.09, 35.6, 40.96, 10.71, 15.1)
box(178.09, 178.89, 36.71, 39.85, 10.71, 11.77)
box(189.99, 190.16, 31.29, 45.21, 10.71, 11.87)
for cy in (33.02, 43.58):
    box(180.4, 188, cy - 0.69, cy + 0.69, 10.71, 11.37)
for cy in (32.62, 34.39, 42.15, 43.94):
    box(172.5, 173.2, cy - 0.71, cy + 0.71, 10.71, 11.51)
for j in range(12):
    x = 151.7 + j * 2.5
    y = -31.077 + (x - 151.7) * 0.0192
    box(x, x + 2.5, y - 0.16, y + 0.095, -0.15, 6.12)
box(181.7, 184.42, -31.29, -30.71, -0.15, 6.12)
box(184.42, 188.43, -33.84, -31.29, -0.15, 6.12)
for j in range(27):
    y = -33.85 - 2.48 * j
    x = 188.51 - 0.227 * (2.48 * j + 0.94)
    box(x - 0.48, x + 0.25, y - 2.49, y, -0.15, 6.12)


groups = {}
for limits in site_shell:
    x, X, y, Y, z, Z = limits
    group = (int((x + X) // 128), int((y + Y) // 128))
    groups.setdefault(group, []).append(limits)
for j, limits in enumerate(groups.values()):
    identifier = uid(f"site-shell-{j}")
    put(f"assets/meshes/site-collision-{j}.vmesh", shell_mesh(identifier, limits))
    resources.add(identifier)
    rows.append(
        f'entity {uid("site-block"+str(j))} spatial 0 0 0 1 transform 0 0 0 1 1 1 1 resource static_collision_mesh {identifier}'
    )
print("Site collision", len(site_shell), "solids in", len(groups), "meshes")


def light(x, y, z, sun=False, watts=41):
    rot = (
        [-0.407987148, -0.343347788, -0.168993831, 0.828914881] if sun else [0, 0, 0, 1]
    )
    color = [1, 0.97, 0.918] if sun else [1, 0.765, 0.513]
    intensity = 4.7 if sun else watts
    entity = uid("light" + str(len(lights)))
    lights.append(
        dict(
            id=entity,
            kind="SUN" if sun else "POINT",
            profile="day" if sun else "after_dark",
            pose=dict(rotation=rot, color=color, intensity=intensity),
        )
    )
    row = (
        f"entity {entity} spatial {x} {z} {-y} 1 transform "
        + " ".join(map(str, rot))
        + " 1 1 1 light "
        + ("directional" if sun else "point")
        + " "
        + " ".join(map(str, color))
    )
    rows.append(row + (" 4.7" if sun else f" {watts*.18:.4f} 9") + " enabled")


light(0, 0, 32, True)
# Diffusers in the West Block stay on during the day. Keep out of dusk lamp scaling.
for x in (31.6, 42.1, 52.6):
    for y in (14.1, 23.5):
        rows.append(
            f'entity {uid(f"ceiling/{x}/{y}")} spatial {x} 8.92 {-y} 1 transform 0 0 0 1 1 1 1 light point 1 .935 .84 64 10.3 enabled'
        )
for x, y, z in [
    (63, -52, 3.18),
    (59, -43, 3.33),
    (29, -47, 3.12),
    (15, -49.1, 3.07),
    (160, 50.54, 13.55),
    (168, 50, 13.51),
    (99, 25, 8.13),
]:
    light(x, y, z, watts=24)
for u in (4, 11, 18, 24, 32):
    light(*restaurant(u, -4.21), 2.68, watts=18)
for x in [66, 86]:
    for y in (2, 16, 29, 43, 57, 73):
        light(x, y, 3.86)
for x in (25, 42, 54, 60, 92, 99, 123, 141, 166):
    light(x, 39, 4.2)
for y in (66, 87, 109, 123, 141, 160):
    light(117, y, 5.1)
for x in (71, 81):
    light(x, -8, 5.05)
for x in (139, 152, 165):
    light(x, 38.3, 9.5, watts=25)
if split_glass:
    import m3_glass_stage as glazing

    actors = {t[1]: t for t in map(str.split, rows) if t and t[0] == "entity"}
    car = actors[ident(2)]
    pose = glazing.Pose(
        tuple(map(float, car[3:6])),
        tuple(map(float, car[8:12])),
        int(car[6]),
        tuple(map(float, car[12:15])),
    )
    shader = "assets/shaders/vice_surface_v3.hlsl"
    bindings = glazing.plan(
        opt_in=True,
        body=pose,
        body_entity=car[1],
        body_resource=car[car.index("render_mesh") + 1],
        body_sha256=hashlib.sha256(inputs["assets/meshes/compact.vmesh"]).hexdigest(),
        expected={
            **glazing.ASSET_HASHES,
            shader: hashlib.sha256((vice / shader).read_bytes()).hexdigest(),
        },
        staged=inputs,
        occupied_ids=actors,
        loaded_resources=resources,
    )
    resources.update(bindings.resources)
    rows.extend(bindings.entities)
    import wheels

    wheels.install(inputs, rows, resources, car, pose, wheel_groups)
    inputs["game/gameplay_controls.hpp"] = (
        b"#define CRASHOUT_M3_WHEELS 1\n" + inputs["game/gameplay_controls.hpp"]
    )
inputs["game/game.cpp"] = inputs["game/game.cpp"].replace(
    b"CRASHOUT First Block:", b"CRASHOUT Brickell City Centre:"
)
inputs["game/brickell_lighting_bindings.hpp"] = lighting_bindings(
    dict(entities=lights, sky_profiles=dict(clear=day, night=night), colliders={})
).encode()
rows[1:1] = ["resource " + r for r in sorted(resources)]
inputs[FIRST_BLOCK] = "\n".join(rows) + "\n"
for k, v in inputs.items():
    if not k.startswith("assets/meshes/brickell-"):
        put(k, v)
print(scene["counts"])
