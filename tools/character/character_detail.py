"""High resolution authoring surfaces and separately articulated necklace links."""
import bpy, bmesh, math, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from groom_character import parent_bone
from groom_character import mesh_object


def finish_character(rig, body, base, scale, root):
    # Preserve UVs/weights while adding actual silhouette/deformation resolution.
    for ob,levels in [(body,1),(base,1),(bpy.data.objects['Tee'],2),(bpy.data.objects['Shorts'],2)]:
        bpy.context.view_layer.objects.active=ob
        bpy.ops.object.select_all(action='DESELECT');ob.select_set(True)
        armatures=[m for m in ob.modifiers if m.type=='ARMATURE']
        for m in armatures:m.show_viewport=False
        sub=ob.modifiers.new('Surface resolution','SUBSURF');sub.levels=levels
        bpy.ops.object.modifier_move_up(modifier=sub.name)
        # Apply before skinning, retain editable authoring topology/UVs.
        bpy.ops.object.modifier_apply(modifier=sub.name)
        for m in armatures:m.show_viewport=True
    # Restrained cloth compression folds, with matching surface UVs retained.
    for name in ['Tee','Shorts']:
        ob=bpy.data.objects[name]
        ob.data.update()
        for v in ob.data.vertices:
            z=v.co.z*scale
            if name=='Tee':
                waist=max(0,1-abs(z-1.04)/.14)
                side=max(0,1-abs(abs(v.co.x*scale)-.15)/.06)
                displacement=.0018*waist*math.sin(z*155+v.co.x*18)+.0012*side*math.sin(z*210+v.co.y*35)
            else:
                displacement=.0015*math.sin(v.co.x*155+v.co.y*40)*max(0,1-abs(z-.88)/.18)
            v.co+=v.normal*displacement/scale
    shorts=bpy.data.objects['Shorts']
    clothmat=shorts.data.materials[0];clothmat.use_nodes=True
    color_node=clothmat.node_tree.nodes.new('ShaderNodeVertexColor');color_node.layer_name='Color'
    clothmat.node_tree.links.new(color_node.outputs['Color'],clothmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    attr=shorts.data.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='POINT')
    for v,d in zip(shorts.data.vertices,attr.data):
        x,z=abs(v.co.x*scale),v.co.z*scale
        color=(.015,.23,.27)
        if x>.17:color=(.016,.020,.065)
        if .165<x<.171 or .192<x<.197:color=(.48,.62,.65)
        if z<.559 or z>.956:color=(.032,.018,.080)
        if .556<z<.562:color=(.25,.48,.55)
        d.color=(*color,1)
    # Separate patterned underwear band, visible between tee and shorts.
    verts,faces,colors=[],[],[]
    palette=[(.48,.15,.025),(.025,.19,.31),(.48,.35,.035),(.18,.025,.09),(.04,.24,.13)]
    for row in range(5):
        z=(.978+.035*row/4)/scale
        for j in range(128):
            a=math.tau*j/128
            verts.append(Vector((.160*math.cos(a),-.025+.102*math.sin(a),z*scale))/scale)
            tone=palette[(j//5+row*2)%len(palette)] if row in [1,2,3] else (.38,.40,.34)
            colors.append((*tone,1))
            if row:
                n=row*128+j;p=(row-1)*128+j;k=(j+1)%128
                faces.append((p,(row-1)*128+k,row*128+k,n))
    bandmat=bpy.data.materials.new('Patterned waistband');bandmat.diffuse_color=(1,1,1,1);bandmat.use_nodes=True
    color_node=bandmat.node_tree.nodes.new('ShaderNodeVertexColor');color_node.layer_name='Color'
    bandmat.node_tree.links.new(color_node.outputs['Color'],bandmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    band=mesh_object('Waistband',verts,faces,bandmat,colors);band.parent=rig
    group=band.vertex_groups.new(name='pelvis');group.add(list(range(len(verts))),1,'REPLACE')
    mod=band.modifiers.new('Skin','ARMATURE');mod.object=rig
    # A closed necklace assembled from 12 short articulated sections. Each
    # section has independent geometry/bone and the World owns its rigid pose.
    tee=bpy.data.objects['Tee'];surfaces=[]
    for ob in [tee,bpy.data.objects['FaceBuilderHead']]:
        surfaces.append(BVHTree.FromPolygons([v.co for v in ob.data.vertices],[tuple(p.vertices) for p in ob.data.polygons]))
    path=[]
    for j in range(72):
        t=math.tau*j/72
        p=Vector((.084*math.cos(t),-.018-.115*math.sin(t),1.515-.080*max(0,math.sin(t))))/scale
        for surface in surfaces:
            hit,normal,_,distance=surface.find_nearest(p)
            if hit is not None and distance<.010/scale:
                signed=(p-hit).dot(normal)
                if signed<.006/scale:p=hit+normal*.006/scale
        path.append(p)
    gold=bpy.data.materials.new('Gold curb links');gold.diffuse_color=(.56,.35,.10,1);gold.use_nodes=True
    bsdf=gold.node_tree.nodes['Principled BSDF'];bsdf.inputs['Base Color'].default_value=gold.diffuse_color;bsdf.inputs['Metallic'].default_value=1;bsdf.inputs['Roughness'].default_value=.24
    bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
    for i in range(12):
        bone=rig.data.edit_bones.new('chain_'+str(i));bone.parent=rig.data.edit_bones['spine_03'];bone.head=path[i*6];bone.tail=bone.head+Vector((0,0,.02/scale))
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
    # Keep a complete anatomical base before outfit occlusion. Replace its old
    # head below the same neck transition, rather than exporting two faces.
    minimum=min(v.co.z for v in bpy.data.objects['FaceBuilderHead'].data.vertices)
    bm=bmesh.new();bm.from_mesh(base.data)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,plane_co=(0,0,minimum+.01/scale),plane_no=(0,0,1),clear_inner=False,clear_outer=True)
    bm.to_mesh(base.data);bm.free();base.parent=rig
    modifier=base.modifiers.new('Skin','ARMATURE');modifier.object=rig
    # Actual topology counts are recorded; subdivision is not a claim of sculpt detail.
    report={ob.name:{'vertices':len(ob.data.vertices),'polygons':len(ob.data.polygons)} for ob in bpy.data.objects if ob.type=='MESH'}
    (root/'work/character-authoring/topology.json').write_text(json.dumps(report,indent=2))
