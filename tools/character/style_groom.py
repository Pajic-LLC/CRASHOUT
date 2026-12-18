"""Author Tyler's detachable layered chestnut waves on the fitted FaceBuilder scalp."""
import argparse
import math
from pathlib import Path
import random
import sys

import bpy
from mathutils import Quaternion, Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from groom_character import tube
from sculpt_tyler import engine_point

ROOT=Path(__file__).resolve().parents[2]
UP=Vector((0,0,1))


def scalp(head):
    evaluated=head.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=evaluated.to_mesh()
    points=[evaluated.matrix_world@v.co for v in mesh.vertices]
    vectors=[(evaluated.matrix_world.to_3x3()@v.normal).normalized() for v in mesh.vertices]
    mesh.calc_loop_triangles()
    triangles=[]
    for face in mesh.loop_triangles:
        coords=tuple(points[i] for i in face.vertices)
        center=sum(coords,Vector())/3
        # Asymmetric front hairline, a short taper over the temples and a
        # sloped nape. All roots are taken from the fitted supplied scalp.
        front=max(0,min(1,(-center.y-.046)/.083))
        back=max(0,min(1,(center.y+.023)/.059))
        hairline=1.707+.047*front-.066*back
        hairline += .0038*math.sin(center.x*106)+.0025*math.sin(center.x*229)
        if center.z>hairline and (center.z>1.738 or abs(center.x)<.080 or front<.15):
            triangles.append((coords,tuple(vectors[i] for i in face.vertices),
                              (coords[1]-coords[0]).cross(coords[2]-coords[0]).length))
    evaluated.to_mesh_clear()
    return triangles


def material(name):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    tree=mat.node_tree
    attr=tree.nodes.new("ShaderNodeVertexColor")
    attr.layer_name="Color"
    shader=tree.nodes["Principled BSDF"]
    tree.links.new(attr.outputs["Color"],shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value=.58
    shader.inputs["Specular IOR Level"].default_value=.23
    return mat


def trim(asset, name, geometry, mat, stage, number):
    points,faces,colors=geometry
    if not points:
        raise ValueError(f"Empty groom geometry {name}")
    inverse=asset.matrix_world.inverted()
    mesh=bpy.data.meshes.new(f"Tyler | {name}")
    mesh.from_pydata([inverse@point for point in points],[],faces)
    mesh.materials.append(mat)
    palette=mesh.color_attributes.new(name="Color",type="FLOAT_COLOR",domain="POINT")
    for cell,color in zip(palette.data,colors,strict=True):
        cell.color=color
    for polygon in mesh.polygons:
        polygon.use_smooth=True
    asset.data=mesh
    mesh.update()
    mesh.calc_loop_triangles()
    template=(ROOT/f"assets/character/protagonist/node_{number}.vmesh").read_text().splitlines()[:4]
    with (stage/f"node_{number}.vmesh").open("w") as out:
        out.write("\n".join(template)+"\n")
        for vertex,color in zip(mesh.vertices,colors,strict=True):
            fields=(*engine_point(vertex.co),*color[:3],*engine_point(vertex.normal),0,0)
            out.write("vertex "+" ".join(f"{value:.8g}" for value in fields)+"\n")
        for face in mesh.loop_triangles:
            out.write("triangle "+" ".join(map(str,face.vertices))+"\n")


def author(stage):
    stage.mkdir(parents=True,exist_ok=True)
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()
    triangles=scalp(bpy.data.objects["Tyler Head"])
    groups=[([],[],[]) for _ in range(8)]
    rng=random.Random(37728)
    cap=([],[],[])
    for points,normals,_ in triangles:
        start=len(cap[0])
        cap[0].extend(p+n*.0006 for p,n in zip(points,normals,strict=True))
        cap[1].append((start,start+1,start+2))
        tint=rng.uniform(.83,1.13)
        cap[2].extend([(.036*tint,.023*tint,.014*tint,1)]*3)
    mat=material("Tyler | chestnut and warm tips")
    trim(bpy.data.objects["HairBase"],"tapered root bed",cap,mat,stage,76)

    weights=[area*(1.7 if sum(p.z for p in points)/3>1.76 else .92)
             for points,_,area in triangles]
    for points,normals,_ in rng.choices(triangles,weights=weights,k=380):
        a,b=rng.random(),rng.random()
        if a+b>1:
            a,b=1-a,1-b
        root=points[0]*(1-a-b)+points[1]*a+points[2]*b
        normal=(normals[0]*(1-a-b)+normals[1]*a+normals[2]*b).normalized()
        block=int((math.atan2(root.y+.05,root.x)+math.pi)/math.tau*8)%8
        verts,faces,colors=groups[block]
        crown=max(0,min(1,(root.z-1.70)/.097))
        fringe=max(0,min(1,(-root.y-.068)/.066))*crown
        part=-.024
        sweep=Vector((math.tanh((root.x-part)*19)*.94+.17,-.84,-.08))
        if root.y>-.026:
            sweep=Vector((math.copysign(.52,root.x),.74,-.31))
        sweep.rotate(Quaternion(UP,rng.uniform(-.53,.53)))
        along=(sweep-normal*sweep.dot(normal)).normalized()
        across=along.cross(normal).normalized()
        length=(.021+.069*crown+.019*fringe)*rng.uniform(.73,1.22)
        height=length*(.44+.23*crown)
        bend=rng.uniform(-1,1)
        roll=rng.uniform(.64,1.12)
        hooked=rng.uniform(.11,.43)
        sections=13

        def wave(t):
            lift=math.sin(math.pi*t*(.89+.13*roll))
            tip=max(0,(t-.56)/.44)
            return (root + normal*(height*lift + length*.07*t)
                    + along*length*(t-hooked*tip*tip)
                    + across*length*(bend*.30*math.sin(math.pi*t)+.094*math.sin(math.tau*t))
                    - UP*length*tip*tip*(.11+.30*fringe))

        tint=rng.uniform(.71,1.38)
        first=len(colors)
        tube(verts,faces,colors,[wave(i/sections) for i in range(sections+1)],
             .0015+.0021*crown,(.034*tint,.020*tint,.012*tint),5)
        # Guide bundles overlap. Individual outer fibers break the surface,
        # preserve the wave direction, and soften the profile under hard light.
        for strand in range(8 if crown>.45 else 5):
            angle=(strand*.618+rng.uniform(-.15,.15))*math.tau
            spread=rng.uniform(.0018,.0080)*(1+.37*crown)
            stretch=rng.uniform(.75,1.14)
            points=[]
            for j in range(sections+1):
                t=j/sections
                width=spread*(.27+.73*math.sin(math.pi*t*.83))
                turn=angle+(t*.85 if strand%2==0 else -t*.6)
                points.append(wave(min(1,t*stretch))+normal*(math.sin(turn)*width)
                              +across*(math.cos(turn)*width)+along*max(0,t*stretch-1)*length*.51)
            tone=rng.uniform(.7,1.55)*(1.52 if rng.random()<.16 else 1)
            tube(verts,faces,colors,points,rng.uniform(.00026,.00062),
                 (.068*tone,.041*tone,.023*tone),3)
        core=(sections+1)*5
        for index in range(first,len(colors)):
            offset=index-first
            ring=offset//5 if offset<core else ((offset-core)//3)%(sections+1)
            strength=.48+.60*ring/sections
            r,g,b,_=colors[index]
            colors[index]=(r*strength,g*strength,b*strength,1)
    nodes=(59,61,63,65,67,69,71,73)
    for i,number in enumerate(nodes):
        trim(bpy.data.objects[f"HairLock_{i}"],f"layered chestnut waves {i+1}",groups[i],mat,stage,number)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blend",type=Path,required=True)
    parser.add_argument("--runtime",type=Path,required=True)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    author(args.runtime)
    bpy.ops.wm.save_as_mainfile(filepath=str(args.blend),compress=True)
