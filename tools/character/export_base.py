"""Export the complete anatomical character without hair, outfit or accessories."""
import bpy,os
from pathlib import Path
root=Path(os.environ['CRASHOUT_AUTHORING_ROOT'])/'work/character-authoring'
bpy.ops.wm.open_mainfile(filepath=str(root/'protagonist-animated.blend'))
rig=bpy.data.objects['ProtagonistRig'];base=bpy.data.objects['AnatomicalBase']
bpy.ops.object.select_all(action='DESELECT')
for ob in [rig,base,bpy.data.objects['FaceBuilderHead'],bpy.data.objects['FaceBuilderEyes']]:
    ob.hide_set(False);ob.hide_render=False;ob.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=str(root/'base-character.glb'),export_format='GLB',use_selection=True,export_materials='EXPORT',export_animations=False,export_skins=True,export_texcoords=True,export_normals=True,export_morph=False,export_cameras=False,export_lights=False)
# An independent editable scene contains only the rig, body and face surfaces.
scene=bpy.data.scenes.new('Anatomical character only')
for name in ['ProtagonistRig','AnatomicalBase','FaceBuilderHead','FaceBuilderEyes']:scene.collection.objects.link(bpy.data.objects[name])
bpy.ops.file.pack_all()
bpy.data.libraries.write(str(root/'base-character.blend'),{scene},path_remap='RELATIVE',fake_user=True,compress=True)
print('BASE_CHARACTER_EXPORTED')
