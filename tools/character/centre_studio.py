"""Bind the editable, full-density meshes to the same skeleton as the preview."""

from pathlib import Path
import bpy, sys
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree

sys.path.insert(0, str(Path(__file__).parent))
import rig_exact_base as actor

s = bpy.context.scene
output = Path(sys.argv[-1])
objects = list(s.objects)
rig = actor.skeleton()
body = next(o for o in objects if o.name.startswith("Tyler Body"))
actor.bind_body(body, rig)
rest = {b.name: b.matrix_local.copy() for b in rig.data.bones}
tree = KDTree(len(body.data.vertices))
for v in body.data.vertices:
    tree.insert(body.matrix_world @ v.co, v.index)
tree.balance()


def nearest(p):
    weights = {}
    for _, i, d in tree.find_n(p, 4):
        for g in body.data.vertices[i].groups:
            key = body.vertex_groups[g.group].name
            if key in rest:
                weights[key] = weights.get(key, 0) + g.weight / max(0.005, d) ** 2
    return weights


for part, prefix, _, _ in actor.PARTS:
    for o in objects:
        if not o.name.startswith(prefix):
            continue
        if o != body:
            world = o.matrix_world.copy()
            o.parent = rig
            o.matrix_world = world
            if part in ("hair", "brows", "studs"):
                o.parent_type = "BONE"
                o.parent_bone = "head"
                bpy.context.view_layer.update()
                o.matrix_world = world
                continue
            o.modifiers.new("Tyler pose", "ARMATURE").object = rig
        for mod in o.modifiers:
            if mod.type == "ARMATURE":
                mod.show_viewport = True
                mod.show_render = True
        groups = {
            n: o.vertex_groups.get(n) or o.vertex_groups.new(name=n) for n in rest
        }
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            if part == "body" and (p.z < 1.385 or abs(p.x) >= 0.094):
                continue
            data = actor.weights(
                p, part, nearest(p) if part in ("shirt", "shorts") else {}
            )
            for g in list(v.groups):
                name = o.vertex_groups[g.group].name
                if name in rest:
                    groups[name].remove([v.index])
            total = sum(data.values())
            for n, w in data.items():
                if w > 0:
                    groups[n].add([v.index], w / total, "REPLACE")
# Transfer the boundary normals after masking, before posing. This preserves
# the split head/body objects while shading the thin collar as one surface.
bpy.context.view_layer.update()
graph = bpy.context.evaluated_depsgraph_get()
collar = next(o for o in objects if o.name.startswith("Neck transition"))
seams = []
for prefix, height in (("Tyler Body", 1.432), ("Tyler Head", 1.448)):
    source = next(o for o in objects if o.name.startswith(prefix)).evaluated_get(graph)
    transform = source.matrix_world.to_3x3().inverted().transposed()
    for v in source.data.vertices:
        p = source.matrix_world @ v.co
        if abs(p.z - height) < 0.0001:
            seams.append((p, (transform @ v.normal).normalized()))
if not seams:
    raise ValueError("Could not find the two collar boundaries")
normals = []
for v in collar.data.vertices:
    p, n = min(seams, key=lambda pair: (pair[0] - v.co).length_squared)
    normals.append(n if (p - v.co).length < 0.001 else v.normal.copy())
collar.data.normals_split_custom_set_from_vertices(normals)

# A common microrelief and reflectance response across the three skin meshes.
# The high frequency detail is procedural and is restricted to the studio source.
for o in objects:
    if not o.name.startswith(("Tyler Body", "Tyler Head", "Neck transition")):
        continue
    mat = o.data.materials[0]
    tree = mat.node_tree
    bsdf = tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.51
    bsdf.inputs["Specular IOR Level"].default_value = 0.24
    bsdf.inputs["Subsurface Weight"].default_value = 0.06
    bsdf.inputs["Subsurface Scale"].default_value = 0.003
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = (
        235 if o.name.startswith("Tyler Head") else 780
    )
    noise.inputs["Detail"].default_value = 3.2
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.32
    bump.inputs["Distance"].default_value = 0.00024
    tree.links.new(noise.outputs[0], bump.inputs["Height"])
    tree.links.new(bump.outputs[0], bsdf.inputs["Normal"])
    coord = tree.nodes.new("ShaderNodeTexCoord")
    tree.links.new(coord.outputs["Generated"], noise.inputs["Vector"])
rig.show_in_front = False
actor.relax(rig, rest, {name: Matrix.Identity(4) for name in rest}, 0.15, False)


def aim(o, t):
    o.rotation_euler = (Vector(t) - o.location).to_track_quat("-Z", "Y").to_euler()


bpy.ops.object.mode_set(mode="OBJECT")
for p, size, w, col in [
    ((-1, -1.4, 2.55), 1.2, 47, (1, 0.84, 0.71)),
    ((0.85, 0.68, 2.24), 0.7, 70, (1, 0.88, 0.7)),
    ((1.5, -1, 1.85), 1.6, 14, (0.68, 0.83, 1)),
]:
    bpy.ops.object.light_add(type="AREA", location=p)
    o = bpy.context.object
    o.data.energy = w
    o.data.shape = "DISK"
    o.data.size = size
    o.data.color = col
    aim(o, (0, 0, 1.43))
s.world = bpy.data.worlds.new("Studio")
s.world.color = (0.081, 0.092, 0.118)
s.render.engine = "CYCLES"
s.cycles.samples = 32
s.cycles.use_denoising = True
s.cycles.max_bounces = 5
s.view_settings.look = "AgX - Medium High Contrast"
s.view_settings.exposure = -1.16
bpy.ops.object.camera_add(location=(0.297, -1.08, 1.61))
s.camera = bpy.context.object
s.camera.data.lens = 74
aim(s.camera, (0, -0.07, 1.54))
s.render.resolution_x = 960
s.render.resolution_y = 1040
s.render.resolution_percentage = 100
s.render.filepath = "//Tyler-portrait.png"
bpy.ops.wm.save_as_mainfile(filepath=str(output / "Tyler.blend"), compress=True)
bpy.ops.render.render(write_still=True)
s.camera.location = (0.36, -4.45, 1.08)
s.camera.data.lens = 85
aim(s.camera, (0, 0, 0.88))
s.render.resolution_x = 740
s.render.resolution_y = 1370
s.render.filepath = "//Tyler-fit.png"
bpy.ops.render.render(write_still=True)
