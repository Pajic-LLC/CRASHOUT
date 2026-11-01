"""Opaque ocular surfaces with a geometric corneal bulge and independent UVs.

No portrait lighting, lashes or brows are baked into these maps. Transmission,
refraction, gaze and eyelid animation remain separate runtime work.
"""
import math
import bpy
from mathutils import Vector


def build_eyes(eyes, rig, eye_points, factor, offset, scale, repo):
    verts, faces, uv = [], [], []
    radius=.0122/scale
    for point in eye_points:
        # The supplied landmark is the visible iris center, not globe center.
        center=point*factor+offset+Vector((0,.0148/scale,0))
        start=len(verts)
        for row in range(49):
            polar=math.pi*row/48
            for column in range(97):
                angle=math.tau*column/96
                x=radius*math.sin(polar)*math.cos(angle)
                z=radius*math.cos(polar)
                y=radius*math.sin(polar)*math.sin(angle)
                distance=math.hypot(x,z)*scale
                if y<0 and distance<.0058:
                    y-=.0011/scale*(1-(distance/.0058)**2)**2
                verts.append(center+Vector((x,y,z)))
                uv.append((.5+x*scale/.026,.5+z*scale/.026))
                if row and column:
                    n=start+row*97+column
                    faces.append((n-98,n-1,n,n-97))
    mesh=bpy.data.meshes.new('Independent ocular surfaces')
    mesh.from_pydata(verts,[],faces);mesh.update()
    layer=mesh.uv_layers.new(name='Ocular UV')
    for polygon in mesh.polygons:
        polygon.use_smooth=True
        for loop in polygon.loop_indices:layer.data[loop].uv=uv[mesh.loops[loop].vertex_index]
    eyes.data=mesh;eyes.vertex_groups.clear()
    group=eyes.vertex_groups.new(name='head');group.add(list(range(len(verts))),1,'REPLACE')
    material=bpy.data.materials.new('Ocular sclera and iris');material.use_nodes=True
    nodes,links=material.node_tree.nodes,material.node_tree.links
    tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(repo/'sources/eyes/ocular-albedo.png'),check_existing=True)
    links.new(tex.outputs['Color'],nodes['Principled BSDF'].inputs['Base Color'])
    nodes['Principled BSDF'].inputs['Roughness'].default_value=.10
    mesh.materials.append(material)
