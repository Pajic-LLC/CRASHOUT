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
            if ((c.x-eye.x)/.135)**2+((c.z-eye.z)/.047)**2<1 and c.y<eye.y+.05:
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
    # Groom roots on the supplied cranium, not on the old generic hair cap.
    triangles=[];weights=[];head.data.calc_loop_triangles()
    for tri in head.data.loop_triangles:
        indices=tri.vertices;points=[(head.data.vertices[i].co-offset)/factor for i in indices]
        c=sum(points,Vector())/3
        threshold=.83+.08*(abs(c.x)/.7)**1.5+.025*math.sin(c.x*15) if c.y<-.65 else .30 if c.y<.2 else -.4
        if min(p.z for p in points)>threshold:
            ns=[head.data.vertices[i].normal.copy() for i in indices]
            triangles.append((points,ns));weights.append((points[1]-points[0]).cross(points[2]-points[0]).length)
    # A fitted cap closes scalp gaps without changing the head shape.
    verts=[];faces=[]
    for points,normals in triangles:
        start=len(verts);verts.extend(p*factor+offset+n*.001/scale for p,n in zip(points,normals));faces.append((start,start+1,start+2))
    def mesh_object(name,vertices,polys,material):
        me=bpy.data.meshes.new(name);me.from_pydata(vertices,[],polys);me.update();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);ob.data.materials.append(material);return ob
    capmat=bpy.data.materials.new('Brown fitted cap');capmat.diffuse_color=(.035,.022,.014,1)
    cap=mesh_object('HairBase',verts,faces,capmat)
    rng=random.Random(9301);verts=[];faces=[];colors=[]
    for strand in range(3200):
        (a,b,c),normals=rng.choices(triangles,weights=weights,k=1)[0];u=rng.random();v=rng.random()
        if u+v>1:u=1-u;v=1-v
        root=a+(b-a)*u+(c-a)*v;normal=(normals[0]*(1-u-v)+normals[1]*u+normals[2]*v).normalized()
        top=max(0,min(1,(root.z-.4)/.65));length=rng.uniform(.006,.014)+(rng.uniform(.025,.055)*top)
        direction=(normal*.40+Vector((rng.uniform(-.65,.65),rng.uniform(-.55,.45),.08))).normalized()
        side=direction.cross(Vector((0,0,1)))
        if side.length<.01:side=Vector((1,0,0))
        side.normalize();other=direction.cross(side).normalized();width=rng.uniform(.0007,.0018)/scale
        root=root*factor+offset;length/=scale;tone=rng.uniform(.022,.075);highlight=rng.random()<.25
        for lateral in [side,other]:
            base=len(verts)
            for row in range(5):
                t=row/4;point=root+direction*(length*t)+side*(math.sin(t*3+strand)*length*.25*t)
                for sign in [-1,1]:
                    verts.append(point+lateral*width*(1-t)**.7*sign)
                    x=tone+t*(.07 if highlight else .018);colors.append((x,x*.68,x*.42,1))
            for row in range(4):
                x=base+row*2;faces.append((x,x+1,x+3,x+2))
    mat=bpy.data.materials.new('Groom strands');mat.diffuse_color=(1,1,1,1);mat.use_nodes=True
    vertex_color=mat.node_tree.nodes.new('ShaderNodeVertexColor');vertex_color.layer_name='Color';mat.node_tree.links.new(vertex_color.outputs['Color'],mat.node_tree.nodes['Principled BSDF'].inputs['Base Color']);mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.75
    hair=mesh_object('Hair',verts,faces,mat);attribute=hair.data.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='POINT')
    for dst,color in zip(attribute.data,colors):dst.color=color
    def rigid_head_parent(ob):
        world=ob.matrix_world.copy();ob.parent=rig;ob.parent_type='BONE';ob.parent_bone='head';bpy.context.view_layer.update();ob.matrix_world=world;bpy.context.view_layer.update()
    for ob in [cap,hair]:rigid_head_parent(ob)
    for sign,point in zip([-1,1],metadata['front_points'][6:8]):
        p=Vector(point)*factor+offset;p.y-=.001/scale
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.0032/scale,location=p)
        ob=bpy.context.object;ob.name='Stud_'+str(sign);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        mat=bpy.data.materials.new(ob.name+' metal');mat.diffuse_color=(.7,.73,.76,1);ob.data.materials.append(mat);rigid_head_parent(ob)
    print('FACEBUILDER_FIT',{'factor':factor,'offset':list(offset),'eye_distance_m':.064,'old_head_cut_m':cut*scale,'eye_faces':len(eye_faces),'groom_roots':len(triangles)},flush=True)
