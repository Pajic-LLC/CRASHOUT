"""Place the editable Tyler rig and supplied GLB in the district for Cycles review."""

import bpy, sys, math
from pathlib import Path
from mathutils import Matrix, Vector

scene = bpy.context.scene
# Separate the top faces of the original coplanar curb and pavement in Cycles.
curb = bpy.data.objects["Arrival, roadway and curbs"].data
for vertex in curb.vertices:
    x, y, z = vertex.co
    if abs(z) < 0.0001 and abs(abs(y + 11.15) - 0.155) < 0.0001:
        vertex.co.z += 0.004
curb.update()
source, output = map(Path, sys.argv[-2:])
with bpy.data.libraries.load(str(output / "Tyler.blend"), link=True) as (src, dst):
    dst.scenes = [src.scenes[0]]
studio = dst.scenes[0]
cast = bpy.data.collections.new("Tyler | linked studio character")
for obj in studio.objects:
    if obj.type in ("MESH", "ARMATURE"):
        cast.objects.link(obj)
bpy.ops.object.collection_instance_add(
    collection=cast.name, location=(6.4, -10.55, 0.003)
)
actor = bpy.context.object
actor.rotation_euler.z = math.radians(-84)
before = set(scene.objects)
bpy.ops.import_scene.gltf(filepath=str(source))
parts = set(scene.objects) - before
lo = Vector((100,) * 3)
hi = -lo
for obj in parts:
    if obj.type == "MESH":
        for bound in obj.bound_box:
            p = obj.matrix_world @ Vector(bound)
            for i in range(3):
                lo[i] = min(lo[i], p[i])
                hi[i] = max(hi[i], p[i])
origin = (lo + hi) * 0.5
origin.z = lo.z
frame = (
    Matrix.Translation((6.22, -13.42, -0.117))
    @ Matrix.Rotation(-math.pi / 2, 4, "Z")
    @ Matrix.Scale(4.62 / (hi.y - lo.y), 4)
    @ Matrix.Translation(-origin)
)
for obj in parts:
    if obj.parent is None:
        obj.matrix_world = frame @ obj.matrix_world
bpy.ops.object.camera_add(location=(1.32, -10.22, 1.31))
cam = bpy.context.object
cam.name = "SW 8th | street review"
scene.camera = cam
cam.rotation_euler = (
    (Vector((6.25, -12.59, 0.95)) - cam.location).to_track_quat("-Z", "Y").to_euler()
)
cam.data.lens = 29
cam.data.clip_end = 700
scene.render.engine = "CYCLES"
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = 0.55
# Broad reflected daylight from the opposite facade in the street portrait.
bpy.ops.object.light_add(type="AREA", location=(3.6, -15.5, 5))
fill = bpy.context.object
fill.name = "Street portrait | bounce"
fill.data.energy = 540
fill.data.size = 5.2
fill.data.color = (1, 0.90, 0.78)
fill.rotation_euler = (
    (Vector((6, -11, 1)) - fill.location).to_track_quat("-Z", "Y").to_euler()
)
scene.render.filepath = "//Street-Cycles.png"
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        area.spaces.active.region_3d.view_perspective = "CAMERA"
        area.spaces.active.overlay.show_overlays = False
bpy.ops.wm.save_as_mainfile(filepath=str(output / "Brickell.blend"), compress=True)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=str(output / "Brickell.blend"), compress=True)
bpy.ops.render.render(write_still=True)
