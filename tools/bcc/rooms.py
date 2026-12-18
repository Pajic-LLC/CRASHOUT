"""Original hotel, residential, office and shop panoramas for the slab shader."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from kit import *

out = Path(sys.argv[-1])
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.world = bpy.data.worlds.new("Room")
material("opal", (0.76, 0.71, 0.61))
material("rug", (0.14, 0.10, 0.07))
material("wood", (0.22, 0.103, 0.045))
material("ink", (0.016, 0.018, 0.022))
material("lamp", (1, 0.72, 0.43), emit=6)
material("art", (0.031, 0.26, 0.29))
material("white", (0.93, 0.91, 0.88))
for k in range(4):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    a = Batch("Suite")
    b = a.box
    for x in (-1.52, 1.52):
        b("opal", (x, 0, 1.5), (0.05, 4.8, 3))
        for j in range(8):
            b(
                "wood" if j % 3 else "opal",
                (x * 0.963, -2.32 + j * 0.09, 1.5),
                (0.12, 0.057, 3),
            )
    b("white", (0, 0, 3.025), (3, 4.8, 0.05))
    b("rug", (0, 0, -0.025), (3, 4.8, 0.05))
    b("opal", (0, 2.41, 1.5), (3, 0.04, 3))
    b("opal", (0, -2.41, 1.5), (3, 0.04, 3))
    for x in [-0.83, 0.83]:
        for y in (-1, 1.3):
            b(
                "lamp",
                (x, y, 2.987),
                (0.1 if k != 2 else 0.43, 0.1 if k != 2 else 0.68, 0.018),
            )
    if k < 2:
        b("wood", (0, 2.32, 0.8), (3, 0.14, 1.6))
        b("ink", (0, 2.30, 2.12), (1.34, 0.09, 0.87))
        b("art", (0, 2.24, 2.12), (1.22, 0.05, 0.74))
        for i in range(15):
            b("wood", (-1.48 + 0.036 * i, 2.20, 1.5), (0.022, 0.19, 3))
        if not k:
            b("wood", (0, 1.22, 0.23), (1.81, 2, 0.46))
            b("white", (0, 1.22, 0.53), (1.89, 2.04, 0.24))
            b("art", (0, 0.45, 0.66), (1.92, 0.41, 0.04))
        else:
            b("art", (0, 1.67, 0.38), (2.09, 0.94, 0.62))
            b("art", (0, 2.04, 0.87), (2.1, 0.22, 0.58))
            a.tube("wood", (0, 0.48, 0.41), (0, 0.48, 0.48), 0.52, 28)
        for s in (-1, 1):
            b("opal", (0.48 * s, 1.89, 0.77), (0.73, 0.41, 0.29))
            b("wood", (1.24 * s, 1.92, 0.31), (0.43, 0.62, 0.62))
            a.tube("ink", (1.24 * s, 1.92, 0.63), (1.24 * s, 1.92, 1.13), 0.025)
            a.tube(
                "lamp", (1.24 * s, 1.92, 1.03), (1.24 * s, 1.92, 1.33), 0.21, 18, 0.14
            )
    else:
        for j in range(6):
            b("wood", (0, 2.2, 0.19 + j * 0.42), (3, 0.4, 0.044))
            for i in range(12):
                b(
                    ["art", "ink", "wood", "opal"][(i + j) % 4],
                    (-1.37 + 0.247 * i, 2.18, 0.32 + j * 0.42),
                    (0.18, 0.29, 0.22 + 0.06 * cos(i)),
                )
        b("ink", (0, 1, 0.51), (2.3, 0.57, 1))
        b("opal", (0, 1, 1.03), (2.45, 0.68, 0.065))
        for x in (-0.7, 0.7):
            b("ink", (x, 1, 1.44), (0.84, 0.09, 0.54))
            b("art", (x, 0.94, 1.44), (0.78, 0.02, 0.48))
            if k == 3:
                a.tube("lamp", (x, 0.69, 2.1), (x, 0.69, 2.41), 0.24, 20, 0.09)
                a.tube("ink", (x, 0.69, 2.41), (x, 0.69, 3), 0.012)
    a.finish()
    for p, e in [((0, 0.75, 2.73), 95), ((0, -1.98, 2.15), 46 if k != 2 else 155)]:
        bpy.ops.object.light_add(type="POINT", location=p)
        l = bpy.context.object.data
        l.energy = e
        l.shadow_soft_size = 0.69
        l.color = (1, 0.8, 0.62) if k != 2 else (0.79, 0.91, 1)
    pano(sc, (0, 0, 1.5), pi / 2, 1024, 12, out / f"room{k}.png")
