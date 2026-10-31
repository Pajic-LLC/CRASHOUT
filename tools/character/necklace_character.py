"""Fit a closed physical necklace rest loop to the current garment/head surfaces."""
import bpy, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from groom_character import parent_bone


def build_necklace(rig,scale,tee):
    for i in range(12):
        ob=bpy.data.objects.get('Necklace_'+str(i))
        if ob:bpy.data.objects.remove(ob,do_unlink=True)
    surfaces=[]
    for ob in [tee,bpy.data.objects['FaceBuilderHead']]:
        surfaces.append(BVHTree.FromPolygons([v.co for v in ob.data.vertices],[tuple(p.vertices) for p in ob.data.polygons]))
    path=[]
    for j in range(72):
        t=math.tau*j/72
        p=Vector((.084*math.cos(t),-.018-.115*math.sin(t),1.515-.080*max(0,math.sin(t))))/scale
        candidates=[surface.find_nearest(p) for surface in surfaces]
        candidates=[hit for hit in candidates if hit[0] is not None]
        hit,normal,_,distance=min(candidates,key=lambda hit:hit[3])
        if distance<.10/scale:p=hit+normal*.007/scale
        path.append(p)
    gold=bpy.data.materials.new('Gold curb links');gold.diffuse_color=(.56,.35,.10,1);gold.use_nodes=True
    bsdf=gold.node_tree.nodes['Principled BSDF'];bsdf.inputs['Base Color'].default_value=gold.diffuse_color;bsdf.inputs['Metallic'].default_value=1;bsdf.inputs['Roughness'].default_value=.24
    bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
    for i in range(12):
        bone=rig.data.edit_bones.get('chain_'+str(i)) or rig.data.edit_bones.new('chain_'+str(i));bone.parent=rig.data.edit_bones['spine_03'];bone.head=path[i*6];bone.tail=bone.head+Vector((0,0,.02/scale))
    bpy.ops.object.mode_set(mode='OBJECT')
    for i in range(12):
        parts=[]
        for j in range(i*6,(i+1)*6):
            p=path[j];tangent=(path[(j+1)%72]-path[(j-1)%72]).normalized()
            bpy.ops.mesh.primitive_torus_add(major_segments=16,minor_segments=6,major_radius=.0043/scale,minor_radius=.00075/scale,location=p)
            ob=bpy.context.object
            # Ring's long axis follows the path; alternating links interlock.
            normal=tangent.cross(Vector((0,0,1))).normalized()
            if j%2:normal=normal.lerp(Vector((0,0,1)),.7).normalized()
            ob.rotation_euler=normal.to_track_quat('Z','Y').to_euler();parts.append(ob)
        bpy.ops.object.select_all(action='DESELECT')
        for ob in parts:ob.select_set(True)
        bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();ob=bpy.context.object;ob.name='Necklace_'+str(i)
        bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);ob.data.materials.clear();ob.data.materials.append(gold);parent_bone(ob,rig,'chain_'+str(i))
