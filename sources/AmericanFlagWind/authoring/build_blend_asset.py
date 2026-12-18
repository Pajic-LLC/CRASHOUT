"""Author an isolated Blender collection from the portable rigged flag only."""
import bpy,sys
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(out/'flag.gltf'))
col=bpy.data.collections.new('Pajic | US flag cloth, animated')
bpy.context.scene.collection.children.link(col)
for obj in list(bpy.context.scene.objects):
 if obj.type == "MESH" and not any(m.type == "ARMATURE" for m in obj.modifiers):
  bpy.data.objects.remove(obj,do_unlink=True);continue
 for c in list(obj.users_collection):c.objects.unlink(obj)
 col.objects.link(obj)
for sub in list(bpy.data.collections):
 if sub!=col and len(sub.objects)==0:bpy.data.collections.remove(sub)
bpy.context.scene.render.fps=24;bpy.context.scene.frame_start=1;bpy.context.scene.frame_end=576
# Repeat beyond the end of the 24-second source action (including an interactive scene
# whose own frame range differs). No drivers, text blocks or external dependencies.
for obj in col.objects:
 ad=obj.animation_data
 if ad and ad.action:
  act=ad.action
  for layer in act.layers:
   for strip in layer.strips:
    for cb in strip.channelbags:
     for fc in cb.fcurves:
      if not any(m.type=='CYCLES' for m in fc.modifiers):fc.modifiers.new('CYCLES')
bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'flag-cloth.blend'),compress=True)
print('Isolated collection',col.name,'objects',[(o.type,o.name) for o in col.objects])

