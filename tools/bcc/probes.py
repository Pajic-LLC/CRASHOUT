"""Local reflection radiance from the finished model, in VICE longitude convention."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from kit import *

out = Path(sys.argv[-1])
night = "--night" in sys.argv
s = bpy.context.scene
s.cycles.max_bounces = 3
s.render.image_settings.color_mode = "RGB"
if night:
    s.world = bpy.data.worlds.new("Blue hour")
    s.world.color = (0.043, 0.071, 0.137)
    for o in s.objects:
        if o.type == "LIGHT":
            o.hide_render = True
    for x in (66, 86):
        for y in range(0, 86, 13):
            bpy.ops.object.light_add(type="POINT", location=(x, y, 3.85))
            light = bpy.context.object.data
            light.energy = 295
            light.color = (1, 0.7, 0.46)
            light.shadow_soft_size = 0.54
# Looking along Blender +X at longitude zero, the right vector is -Y (engine +Z).
for name, eye in [
    ("crossing", (76, 12, 5)),
    ("west", (65.8, 38.2, 2.4)),
    ("seventh", (117.1, 89.6, 4.8)),
    ("atrium", (121, 38, 7)),
    ("north", (121, 132, 7)),
    ("skyline", (78, -17, 46)),
]:
    pano(s, eye, -pi / 2, 1024, 6, out / (name + ("-night" if night else "") + ".hdr"))
