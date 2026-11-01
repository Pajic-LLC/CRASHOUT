"""Bake garment color in UV space so piping is not quantized to vertex rows."""
import bpy, math, os
from pathlib import Path


def bake_shorts(ob,scale,output):
    mat=bpy.data.materials.new('Baked teal shorts');mat.use_nodes=True
    n=mat.node_tree.nodes;l=mat.node_tree.links;n.clear()
    tex=n.new('ShaderNodeTexCoord');separate=n.new('ShaderNodeSeparateXYZ');l.new(tex.outputs['Object'],separate.inputs[0])
    def mathnode(op,a,b=None):
        node=n.new('ShaderNodeMath');node.operation=op
        for i,v in enumerate([a,b]):
            if v is None:continue
            if hasattr(v,'is_output'):l.new(v,node.inputs[i])
            else:node.inputs[i].default_value=v
        return node.outputs[0]
    x=mathnode('ABSOLUTE',mathnode('MULTIPLY',separate.outputs['X'],scale))
    z=mathnode('MULTIPLY',separate.outputs['Z'],scale)
    panel=mathnode('GREATER_THAN',x,.171)
    color=n.new('ShaderNodeMixRGB');l.new(panel,color.inputs[0]);color.inputs[1].default_value=(.015,.23,.27,1);color.inputs[2].default_value=(.016,.020,.065,1)
    stripe=mathnode('LESS_THAN',mathnode('ABSOLUTE',mathnode('SUBTRACT',x,.168)),.0014)
    stripe2=mathnode('LESS_THAN',mathnode('ABSOLUTE',mathnode('SUBTRACT',x,.194)),.0012)
    minimum=min(v.co.z for v in ob.data.vertices)*scale;maximum=max(v.co.z for v in ob.data.vertices)*scale
    hem=mathnode('LESS_THAN',mathnode('ABSOLUTE',mathnode('SUBTRACT',z,minimum+.018)),.0018)
    trim=mathnode('MAXIMUM',hem,mathnode('MAXIMUM',stripe,stripe2))
    line=n.new('ShaderNodeMixRGB');l.new(trim,line.inputs[0]);l.new(color.outputs[0],line.inputs[1]);line.inputs[2].default_value=(.48,.62,.65,1)
    band=mathnode('MAXIMUM',mathnode('LESS_THAN',z,minimum+.014),mathnode('GREATER_THAN',z,maximum-.035))
    edge=n.new('ShaderNodeMixRGB');l.new(band,edge.inputs[0]);l.new(line.outputs[0],edge.inputs[1]);edge.inputs[2].default_value=(.032,.018,.080,1)
    emission=n.new('ShaderNodeEmission');l.new(edge.outputs[0],emission.inputs['Color']);out=n.new('ShaderNodeOutputMaterial');l.new(emission.outputs[0],out.inputs['Surface'])
    ob.data.materials.clear();ob.data.materials.append(mat)
    image=bpy.data.images.new('Shorts UV color',width=2048,height=2048,alpha=False);image.colorspace_settings.name='sRGB'
    target=n.new('ShaderNodeTexImage');target.image=image;n.active=target
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=4;scene.render.bake.margin=16
    bpy.ops.object.bake(type='EMIT');output.parent.mkdir(parents=True,exist_ok=True);image.filepath_raw=str(output);image.file_format='PNG';image.save()
    n.clear();texture=n.new('ShaderNodeTexImage');texture.image=image;bsdf=n.new('ShaderNodeBsdfPrincipled');l.new(texture.outputs['Color'],bsdf.inputs['Base Color']);bsdf.inputs['Roughness'].default_value=.82;out=n.new('ShaderNodeOutputMaterial');l.new(bsdf.outputs[0],out.inputs['Surface'])
    for attribute in ob.data.color_attributes:
        for value in attribute.data:value.color=(1,1,1,1)
    return mat


if __name__=='__main__':
    root=Path(os.environ['CRASHOUT_AUTHORING_ROOT'])/'work/character-authoring';repo=Path(__file__).resolve().parents[2]
    bpy.ops.wm.open_mainfile(filepath=str(root/'protagonist-source.blend'));mat=bake_shorts(bpy.data.objects['Shorts'],bpy.data.objects['ProtagonistRig'].scale.x,repo/'sources/outfit/shorts-albedo.png');bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'protagonist-source.blend'),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(root/'protagonist-animated.blend'));ob=bpy.data.objects['Shorts'];mat=bpy.data.materials.new('Baked teal shorts');mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(repo/'sources/outfit/shorts-albedo.png'));l.new(tex.outputs[0],n['Principled BSDF'].inputs['Base Color']);ob.data.materials.clear();ob.data.materials.append(mat)
    for attribute in ob.data.color_attributes:
        for value in attribute.data:value.color=(1,1,1,1)
    bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'protagonist-animated.blend'),compress=True)
    rig=bpy.data.objects['ProtagonistRig'];bpy.ops.object.select_all(action='DESELECT');rig.select_set(True)
    for part in bpy.data.objects:
        if part.type=='MESH' and part.get('runtime_export',True):part.select_set(True)
    bpy.context.view_layer.objects.active=rig
    bpy.ops.export_scene.gltf(filepath=str(root/'protagonist.glb'),export_format='GLB',use_selection=True,export_materials='NONE',export_animations=True,export_animation_mode='ACTIONS',export_skins=True,export_texcoords=True,export_normals=True,export_force_sampling=True,export_frame_range=False,export_anim_single_armature=True,export_morph=False,export_cameras=False,export_lights=False)
