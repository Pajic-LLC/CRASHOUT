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
# Clear thin panes transmit straight shadow paths. The short probe bake
# cannot resolve refractive caustics through stacks of canopy and balcony glass.
for mat in bpy.data.materials:
    if not mat.use_nodes:
        continue
    nt = mat.node_tree
    bs = nt.nodes.get("Principled BSDF")
    if not bs:
        continue
    if bs.inputs["Transmission Weight"].default_value < 0.45 and not mat.name.endswith(
        "• awning"
    ):
        continue
    out_socket = next(
        (
            x.inputs[0]
            for x in nt.nodes
            if x.type == "OUTPUT_MATERIAL" and x.is_active_output
        ),
        None,
    )
    if out_socket is None or not out_socket.is_linked:
        continue
    original = out_socket.links[0].from_socket
    mix = nt.nodes.new("ShaderNodeMixShader")
    clear = nt.nodes.new("ShaderNodeBsdfTransparent")
    lightpath = nt.nodes.new("ShaderNodeLightPath")
    clear.inputs[0].default_value = (
        (0.23, 0.219, 0.197, 1)
        if mat.name.endswith("• awning")
        else (0.86, 0.91, 0.93, 1)
    )
    nt.links.new(lightpath.outputs["Is Shadow Ray"], mix.inputs[0])
    nt.links.new(original, mix.inputs[1])
    nt.links.new(clear.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out_socket)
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
    for xyz in [
        (63, -52, 3.18),
        (59, -43, 3.33),
        (29, -47, 3.12),
        (15, -49.1, 3.07),
        (160, 50.54, 13.55),
        (168, 50, 13.51),
        (99, 25, 8.13),
    ]:
        bpy.ops.object.light_add(type="POINT", location=xyz)
        lamp = bpy.context.object.data
        lamp.energy = 203
        lamp.color = (1, 0.66, 0.39)
        lamp.shadow_soft_size = 0.72
    for x in (139, 152, 165):
        bpy.ops.object.light_add(type="POINT", location=(x, 38.3, 9.5))
        lamp = bpy.context.object.data
        lamp.energy = 180
        lamp.color = (1, 0.74, 0.49)
        lamp.shadow_soft_size = 0.72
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
