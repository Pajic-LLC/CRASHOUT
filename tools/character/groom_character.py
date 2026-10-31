"""Separate layered hair, strand brows and detachable stud geometry.

Hair guides are authoring geometry. Their bone groups are driven by persistent
World swing/twist bodies at runtime; no sine-wave motion is baked into the groom.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree


def mesh_object(name, verts, faces, material, colors=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(material)
    if colors:
        attr = me.color_attributes.new(name='Color', type='FLOAT_COLOR', domain='POINT')
        for item, color in zip(attr.data, colors):
            item.color = color
    return ob


def tube(verts, faces, colors, points, radius, color, sides=3):
    start = len(verts)
    for row, point in enumerate(points):
        t = row / (len(points)-1)
        tangent = (points[min(row+1, len(points)-1)]-points[max(0, row-1)]).normalized()
        side = tangent.cross(Vector((0, 1, 0)))
        if side.length < .01:
            side = tangent.cross(Vector((1, 0, 0)))
        side.normalize()
        other = tangent.cross(side).normalized()
        # Taper the tip, retain cylindrical highlights instead of crossed cards.
        r = radius * max(.035, (1-t)**.65)
        for j in range(sides):
            a = math.tau*j/sides
            verts.append(point+(side*math.cos(a)+other*math.sin(a))*r)
            colors.append((*color, 1))
        if row:
            for j in range(sides):
                a = start+(row-1)*sides+j
                b = start+(row-1)*sides+(j+1)%sides
                faces.append((a,b,b+sides,a+sides))


def parent_bone(ob, rig, bone):
    # Give rigid accessories a local pivot near their attachment, rather than
    # relying on two metre-scale translations cancelling during interpolation.
    pivot=rig.data.bones[bone].head_local.copy()
    old=ob.matrix_world.copy()
    for v in ob.data.vertices:v.co-=pivot
    ob.matrix_world=old@Matrix.Translation(pivot)
    world = ob.matrix_world.copy()
    ob.parent = rig
    ob.parent_type = 'BONE'
    ob.parent_bone = bone
    bpy.context.view_layer.update()
    ob.matrix_world = world
    bpy.context.view_layer.update()


def groom(rig, head, factor, offset, scale, metadata):
    head.data.calc_loop_triangles()
    triangles, weights = [], []
    for tri in head.data.loop_triangles:
        points = [(head.data.vertices[i].co-offset)/factor for i in tri.vertices]
        c = sum(points,Vector())/3
        # Front fringe starts above forehead. Sideburn/nape are shorter layers.
        threshold = .87+.10*(abs(c.x)/.7)**1.3 if c.y < -.62 else .32 if c.y < .16 else -.38
        if min(p.z for p in points) > threshold:
            triangles.append((points,[head.data.vertices[i].normal.copy() for i in tri.vertices]))
            weights.append((points[1]-points[0]).cross(points[2]-points[0]).length)
    mat = bpy.data.materials.new('Individual brown hair fibers')
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    col = nodes.new('ShaderNodeVertexColor');col.layer_name='Color'
    links.new(col.outputs['Color'],nodes['Principled BSDF'].inputs['Base Color'])
    nodes['Principled BSDF'].inputs['Roughness'].default_value=.78
    nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.16
    # A scalp cap is a separate surface and cannot contaminate the skin atlas.
    verts, faces = [], []
    for points, normals in triangles:
        n=len(verts);verts.extend(p*factor+offset+normal*.0005/scale for p,normal in zip(points,normals));faces.append((n,n+1,n+2))
    capmat=bpy.data.materials.new('Scalp undercoat');capmat.diffuse_color=(.025,.014,.008,1)
    cap=mesh_object('HairBase',verts,faces,capmat);parent_bone(cap,rig,'head')
    rng=random.Random(20261030)
    groups=[([],[],[],[]) for _ in range(8)]
    # Overlapping swept locks form a continuous, irregular curly volume. The
    # previous tiny root bundles all followed the scalp normal and read as spikes.
    for lock in range(900):
        (a,b,c),normals=rng.choices(triangles,weights=weights,k=1)[0]
        u,v=rng.random(),rng.random()
        if u+v>1:u,v=1-u,1-v
        raw=a+(b-a)*u+(c-a)*v
        normal=(normals[0]*(1-u-v)+normals[1]*u+normals[2]*v).normalized()
        root=raw*factor+offset
        angle=math.atan2(raw.y+.05,raw.x)
        group=int((angle+math.pi)/math.tau*8)%8
        verts,faces,colors,roots=groups[group];roots.append(root)
        crown=max(0,min(1,(raw.z-.2)/.9))
        # Crown locks sweep diagonally; temples and fringe fall along the scalp.
        sweep_angle=rng.uniform(-math.pi,math.pi)
        flow=Vector((math.cos(sweep_angle),math.sin(sweep_angle),-.15)) if crown>.65 else Vector((math.cos(angle)*.25, -.35, -.85))
        if raw.y<-.60:flow=Vector((.38 if raw.x<.1 else -.32,-.35,-.80))
        tangent=flow-normal*flow.dot(normal)
        if tangent.length<.1:tangent=Vector((1,0,0))-normal*normal.x
        tangent.normalize();lateral=normal.cross(tangent).normalized()
        length=rng.uniform(.045,.065)+crown*rng.uniform(.025,.045)
        lift=rng.uniform(.014,.030)+crown*rng.uniform(.025,.044)
        radius=rng.uniform(.006,.012)
        turns=rng.uniform(.45,.95);phase=rng.uniform(0,math.tau)
        handed=-1 if rng.random()<.5 else 1
        bundle=rng.uniform(.0022,.0040)
        for fiber in range(16):
            spread=lateral*rng.gauss(0,bundle)+tangent*rng.gauss(0,bundle*.5)
            variation=rng.uniform(.86,1.12)
            points=[]
            for row in range(15):
                t=row/14
                wave=handed*math.tau*turns*t+phase
                # Both transverse axes curl, with a smooth rooted ramp. Endpoints
                # never share one common radial direction as in the former groom.
                ramp=math.sin(min(1,t*3)*math.pi/2)
                coil=(lateral*(math.sin(wave)-math.sin(phase))+normal*(math.cos(wave)-math.cos(phase))*.65)*radius*ramp
                sweep=tangent*(length*.66*t*variation)+normal*(lift*math.sin(t*math.pi*.72))
                p=root+(spread*(1-.60*t)+sweep+coil)/scale
                points.append(p)
            # Dark roots and varied warm tips, authored in linear color.
            highlight=rng.random()<.28
            tone=rng.uniform(.045,.085) if not highlight else rng.uniform(.13,.22)
            tube(verts,faces,colors,points,rng.uniform(.00016,.00023)/scale,(tone,tone*.65,tone*.38))
    bpy.context.view_layer.objects.active=rig
    bpy.ops.object.mode_set(mode='EDIT')
    for i,(_,_,_,roots) in enumerate(groups):
        bone=rig.data.edit_bones.new('groom_'+str(i));bone.parent=rig.data.edit_bones['head']
        bone.head=sum(roots,Vector())/len(roots);bone.tail=bone.head+Vector((0,0,.035/scale))
    bpy.ops.object.mode_set(mode='OBJECT')
    for i,(verts,faces,colors,roots) in enumerate(groups):
        ob=mesh_object('HairLock_'+str(i),verts,faces,mat,colors);parent_bone(ob,rig,'groom_'+str(i))
    # Eyebrows are short individual hairs rooted on the actual brow ridge.
    bvh=BVHTree.FromPolygons([v.co for v in head.data.vertices],[tuple(p.vertices) for p in head.data.polygons])
    for sign in [-1,1]:
        verts,faces,colors=[],[],[]
        for j in range(1050):
            t=rng.random();x=sign*(.12+.46*t)
            z=.515+.055*math.sin(t*math.pi)-.035*t+rng.gauss(0,.019)*(1-.55*t)
            hit,normal,_,_=bvh.ray_cast(Vector((x*factor+offset.x,-5,z*factor+offset.z)),Vector((0,1,0)))
            if hit is None:continue
            root=hit+normal*.0004/scale
            direction=Vector((sign*(.35+.45*t),-.1,.8-.65*t)).normalized()
            length=rng.uniform(.003,.0055)/scale*(1-.45*t)
            points=[root+direction*length*(row/3)+normal*.0004/scale*math.sin(math.pi*row/3) for row in range(4)]
            tone=rng.uniform(.016,.038);tube(verts,faces,colors,points,.00010/scale,(tone,tone*.60,tone*.36))
        ob=mesh_object('Eyebrow_'+str(sign),verts,faces,mat,colors);parent_bone(ob,rig,'head')
    # Each stud is an independent accessory with post, setting and faceted stone.
    metal=bpy.data.materials.new('Stud setting');metal.diffuse_color=(.55,.59,.62,1)
    for sign,point in zip([-1,1],metadata['front_points'][6:8]):
        p=Vector(point)*factor+offset
        parts=[]
        for radius,depth,shift in [(.0025,.004,0),(.0033,.0016,-.003)]:
            bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=radius/scale,depth=depth/scale,location=p+Vector((0,shift/scale,0)),rotation=(math.pi/2,0,0));parts.append(bpy.context.object)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.0028/scale,location=p+Vector((0,-.0045/scale,0)));parts.append(bpy.context.object)
        bpy.ops.object.select_all(action='DESELECT')
        for ob in parts:ob.select_set(True)
        bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();ob=bpy.context.object;ob.name='Stud_'+str(sign)
        bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);ob.data.materials.clear();ob.data.materials.append(metal);parent_bone(ob,rig,'head')
