"""Fit the supplied FaceBuilder head in rig space, retaining its UVs and actual shape."""
import bpy,bmesh,json,math,random
from pathlib import Path
from mathutils import Vector,Matrix

def integrate(rig,body,scale,repo):
    source=repo/'sources/head'
    metadata=json.loads((source/'projection.json').read_text())
    eye_points=[Vector(p) for p in metadata['front_points'][:2]]
    oldeyes=bpy.data.objects['Eyes']
    center=sum((v.co for v in oldeyes.data.vertices),Vector())/len(oldeyes.data.vertices)
    center.y=min(v.co.y for v in oldeyes.data.vertices)+.006/scale
    for name in ['Eyes','Hair','HairBase','Stud_-1','Stud_1']:
        ob=bpy.data.objects.get(name)
        if ob:bpy.data.objects.remove(ob,do_unlink=True)
    bpy.ops.wm.obj_import(filepath=str(source/'head.obj'),forward_axis='NEGATIVE_Z',up_axis='Y')
    head=bpy.context.selected_objects[0];head.name='FaceBuilderHead'
    bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    midpoint=(eye_points[0]+eye_points[1])*.5
    factor=.064/(eye_points[1]-eye_points[0]).length/scale
    offset=center-midpoint*factor
    raw=[v.co.copy() for v in head.data.vertices]
    # The supplied head includes neck/upper-chest geometry; hide the old head under it.
    bottom=min(v.z for v in raw)*factor+offset.z
    cut=bottom+.010/scale
    bm=bmesh.new();bm.from_mesh(body.data)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,plane_co=(0,0,cut),plane_no=(0,0,1),clear_inner=False,clear_outer=True)
    bm.to_mesh(body.data);bm.free()
    # Keep separate wet eye surfaces, with the same source UVs and photographic iris detail.
    eye_faces=set()
    for p in head.data.polygons:
        c=p.center
        for eye in eye_points:
            vertical=.033 if c.z>eye.z else .027
            if ((c.x-eye.x)/.135)**2+((c.z-eye.z)/vertical)**2<1 and c.y<eye.y+.05:
                eye_faces.add(p.index)
    eyes=head.copy();eyes.data=head.data.copy();bpy.context.collection.objects.link(eyes);eyes.name='FaceBuilderEyes'
    for ob,keep in [(eyes,True),(head,False)]:
        bm=bmesh.new();bm.from_mesh(ob.data);bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if (f.index in eye_faces)!=keep],context='FACES')
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(ob.data);bm.free()
    albedo=bpy.data.images.load(str(source/'head-albedo.png'),check_existing=True)
    for ob,roughness in [(head,.52),(eyes,.12)]:
        for v in ob.data.vertices:v.co=v.co*factor+offset
        mat=bpy.data.materials.new(ob.name+' surface');mat.use_nodes=True;nodes=mat.node_tree.nodes;links=mat.node_tree.links
        tex=nodes.new('ShaderNodeTexImage');tex.image=albedo;bsdf=nodes.get('Principled BSDF');links.new(tex.outputs['Color'],bsdf.inputs['Base Color']);bsdf.inputs['Roughness'].default_value=roughness
        if ob==head:bsdf.inputs['Subsurface Weight'].default_value=.055
        ob.data.materials.clear();ob.data.materials.append(mat);ob.parent=rig
        h=ob.vertex_groups.new(name='head');neck=ob.vertex_groups.new(name='neck_01')
        for v in ob.data.vertices:
            weight=max(0,min(1,(v.co.z-(cut+.015/scale))/(.11/scale))) if ob==head else 1
            if weight:h.add([v.index],weight,'REPLACE')
            if weight<1:neck.add([v.index],1-weight,'REPLACE')
        mod=ob.modifiers.new('Skin','ARMATURE');mod.object=rig
    from ocular_character import build_eyes
    build_eyes(eyes,rig,eye_points,factor,offset,scale,repo)
    # Tuck only the low neck/chest transition under the shirt. The raw supplied
    # head file remains unchanged; this removes isolated skin triangles on cloth.
    for v in head.data.vertices:
        z=v.co.z*scale
        if z<1.525:
            blend=max(0,min(1,(1.525-z)/.045))
            v.co.y=(-.025/scale)+(v.co.y+.025/scale)*(1-.35*blend)
    head.data.update()
    from groom_character import groom
    groom(rig,head,factor,offset,scale,metadata)
    print('FACEBUILDER_FIT',{'factor':factor,'offset':list(offset),'eye_distance_m':.064,'old_head_cut_m':cut*scale,'eye_faces':len(eye_faces)},flush=True)
