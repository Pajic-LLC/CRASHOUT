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
s.world = bpy.data.worlds.new("Brickell sky")
s.world.use_nodes = True
world = s.world.node_tree
env = world.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(
    str(out.parent / ("night.hdr" if night else "day.hdr"))
)
env.image.colorspace_settings.name = "Linear Rec.709"
bg = world.nodes.get("Background")
world.links.new(env.outputs[0], bg.inputs[0])
bg.inputs[1].default_value = 2.21 if night else 0.85
for o in s.objects:
    if o.type == "LIGHT" and o.data.type == "SUN":
        o.rotation_euler = (
            V((0.43131755, 0.43131757, -0.79242054)).to_track_quat("-Z", "Y").to_euler()
        )
        o.data.energy = 4.7
        o.data.color = (1, 0.97, 0.918)
        o.data.angle = 0.0093
if night:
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
    ("dining", (113, -33.14, 1.58)),
    ("eighth", (78.3, -14.68, 1.16)),
    ("crossing", (76, 12, 5)),
    ("west", (65.8, 38.2, 2.4)),
    ("seventh", (117.1, 89.6, 4.8)),
    ("garden", (152, 37.21, 7.044)),
    ("atrium", (121, 38, 7)),
    ("north", (121, 132, 7)),
    ("skyline", (78, -17, 64)),
]:
    pano(
        s,
        eye,
        -pi / 2,
        2048 if name == "eighth" else 1024,
        8 if name == "eighth" else 6,
        out / (name + ("-night" if night else "") + ".hdr"),
    )
