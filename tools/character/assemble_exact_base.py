"""Assemble the exact Blender Realistic Male and supplied FBHead as separate objects."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]
SOURCE = "GEO-body_male_realistic"


def load(path, name):
    with bpy.data.libraries.load(str(path), link=False) as (source, target):
        if name not in source.objects:
            raise ValueError(f"Missing {name} in {path}")
        target.objects = [name]
    return target.objects[0]


def exact_geometry(mesh):
    digest = hashlib.sha256()
    for vertex in mesh.vertices:
        digest.update(struct.pack("<3f", *vertex.co))
    for edge in mesh.edges:
        digest.update(struct.pack("<2i", *edge.vertices))
    for face in mesh.polygons:
        digest.update(struct.pack("<i", len(face.vertices)))
        digest.update(struct.pack(f"<{len(face.vertices)}i", *face.vertices))
    return digest.hexdigest()


def group(name):
    result=bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(result)
    return result


def move(obj, collection):
    for parent in list(obj.users_collection):
        parent.objects.unlink(obj)
    collection.objects.link(obj)


def attach(obj, parent, matrix):
    obj.parent = parent
    obj.parent_type = "OBJECT"
    obj.matrix_parent_inverse = Matrix.Identity(4)
    bpy.context.view_layer.update()
    obj.matrix_world = matrix


def mask(obj, name, indices):
    group = obj.vertex_groups.new(name=name)
    group.add(indices, 1, "REPLACE")
    layer = obj.modifiers.new(name, "MASK")
    layer.vertex_group = group.name
    layer.invert_vertex_group = True


def material(name, color, roughness):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    shader=mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value=(*color,1)
    shader.inputs["Roughness"].default_value=roughness
    return mat


def jersey(body, collection, name, lower, upper, radius, mat, trousers):
    # The garment uses an independent shell. The body datablock only supplies
    # dimensions and vertex normals and is never modified by this operation.
    shell=bmesh.new()
    shell.from_mesh(body.data)
    unwanted=[]
    for face in shell.faces:
        center=face.calc_center_median()
        if center.z<lower-.04 or center.z>upper+.045 or (trousers and abs(center.x)>.275):
            unwanted.append(face)
    bmesh.ops.delete(shell,geom=unwanted,context="FACES")
    bmesh.ops.delete(shell,geom=[v for v in shell.verts if not v.link_faces],context="VERTS")
    for height, above in ((lower,False),(upper,True)):
        bmesh.ops.bisect_plane(shell,geom=[*shell.verts,*shell.edges,*shell.faces],dist=1e-5,
                             plane_co=(0,0,height),plane_no=(0,0,1),
                             clear_outer=above,clear_inner=not above)
    if not trousers:
        # Cut both cuffs through the shell so the seam follows a plane
        # between the shoulder and elbow, independent of body topology.
        for side in (-1,1):
            bmesh.ops.bisect_plane(shell,geom=[*shell.verts,*shell.edges,*shell.faces],dist=1e-5,
                                 plane_co=(side*.267,0,1.187),plane_no=(side,0,-.44),
                                 clear_outer=True)
    bmesh.ops.recalc_face_normals(shell,faces=list(shell.faces))
    shell.normal_update()
    for v in shell.verts:
        ease = .021*max(0,1-(v.co.z-lower)/.16) if not trousers else 0
        v.co+=v.normal*(radius+ease)
        if trousers and abs(v.co.x)<.075 and .72<v.co.z<.92 and v.co.y<-.04:
            # A modest front ease gives shorts a cloth surface near the inseam.
            v.co.y=min(v.co.y,-.103-.017*(1-abs(v.co.x)/.075))
    bmesh.ops.recalc_face_normals(shell,faces=list(shell.faces))
    mesh=bpy.data.meshes.new(name)
    shell.to_mesh(mesh)
    shell.free()
    mesh.materials.append(mat)
    for polygon in mesh.polygons:
        polygon.use_smooth=True
    piece=bpy.data.objects.new(name,mesh)
    collection.objects.link(piece)
    piece.parent=body
    solid=piece.modifiers.new("Cloth thickness","SOLIDIFY")
    solid.thickness=.002
    return piece


def waistband(body,collection):
    points=[v.co for v in body.data.vertices if .966<v.co.z<.984 and abs(v.co.x)<.199]
    rx=max(abs(v.x) for v in points)
    lo=min(v.y for v in points)
    hi=max(v.y for v in points)
    cy=(lo+hi)/2
    ry=(hi-lo)/2
    verts=[]
    sides=64
    for z,inset in ((.952,.016),(.956,.020),(.978,.019),(.981,.015)):
        verts.extend(((rx+inset)*math.cos(i*math.tau/sides),
                      cy+(ry+inset)*math.sin(i*math.tau/sides),z)
                     for i in range(sides))
    faces=[]
    for ring in range(3):
        for i in range(sides):
            j=(i+1)%sides
            faces.append((sides*ring+i,sides*ring+j,sides*(ring+1)+j,sides*(ring+1)+i))
    mesh=bpy.data.meshes.new("Separate elastic waistband")
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    mesh.materials.append(material("Ribbed charcoal waistband",(.024,.031,.034),.77))
    for face in mesh.polygons:
        face.use_smooth=True
    obj=bpy.data.objects.new("Separate elastic waistband",mesh)
    collection.objects.link(obj)
    obj.parent=body
    mod=obj.modifiers.new("Elastic thickness","SOLIDIFY")
    mod.thickness=.002


def neck_bridge(body, head, collection, skin):
    """Cover the display cuts with a removable surface fitted to both contours."""
    def tree(obj):
        return BVHTree.FromPolygons([obj.matrix_world@v.co for v in obj.data.vertices],
                                    [tuple(f.vertices) for f in obj.data.polygons])
    lower,upper=tree(body),tree(head)
    count=96
    points=[]
    rows=(1.413,1.418,1.423,1.428,1.434,1.440,1.446,1.452,1.456)
    for row,z in enumerate(rows):
        middle=Vector((0,-.041,z))
        t=max(0,min(1,(z-1.419)/.035))
        t=t*t*(3-2*t)
        # Tuck the bottom ring inside the body and the top ring into the head.
        clearance=.0021 if row not in (0,len(rows)-1) else -.0008
        for step in range(count):
            a=step*math.tau/count
            ray=Vector((math.cos(a),math.sin(a),0))
            def radius(surface):
                hit,_,_,_=surface.ray_cast(middle+ray*.147,-ray,.161)
                if hit is None:
                    raise ValueError(f"Neck cross section misses source at {z:.4f} m")
                return (hit-middle).dot(ray)
            points.append(middle+ray*(radius(lower)*(1-t)+radius(upper)*t+clearance))
    faces=[]
    for row in range(len(rows)-1):
        for i in range(count):
            j=(i+1)%count
            faces.append((row*count+i,row*count+j,(row+1)*count+j,(row+1)*count+i))
    mesh=bpy.data.meshes.new("Fitted neck transition surface")
    mesh.from_pydata(points,[],faces)
    mesh.update()
    mesh.materials.append(skin)
    for face in mesh.polygons:
        face.use_smooth=True
    obj=bpy.data.objects.new("Neck transition | detachable",mesh)
    collection.objects.link(obj)
    attach(obj,body,Matrix.Identity(4))
    return obj


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle",type=Path,required=True)
    parser.add_argument("--head",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    scene=bpy.context.scene
    scene.frame_set(0)
    bpy.context.view_layer.update()
    retained=[]
    for obj in list(scene.objects):
        if obj.type=="MESH" and obj.name.startswith(("HairBase","HairLock_","Eyebrow_","Stud_")):
            retained.append((obj,obj.matrix_world.copy()))
            attach(obj,None,obj.matrix_world.copy())
    keep={obj for obj,_ in retained}
    for obj in list(scene.objects):
        if obj.type in {"MESH","ARMATURE"} and obj not in keep:
            bpy.data.objects.remove(obj,do_unlink=True)

    original=load(args.bundle,SOURCE)
    body_hash=exact_geometry(original.data)
    character=group("01  Exact Blender human base")
    head_group=group("02  Supplied head")
    groom=group("03  Hair, brows and studs")
    wardrobe=group("04  Wearables")
    character.objects.link(original)
    original.name="Tyler Body | GEO-body_male_realistic"
    original.data.name="Human Base Meshes 1.4.1 | exact Realistic Male geometry"
    original.location=(0,0,0)
    original["source_asset"]=SOURCE
    original["base_mesh_fingerprint"]=body_hash
    body_skin=material("Warm neutral skin",(.47,.256,.165),.57)
    original.data.materials.clear()
    original.data.materials.append(body_skin)
    assert exact_geometry(original.data)==body_hash

    asset=load(args.head,"FBHead")
    head_hash=exact_geometry(asset.data)
    head_group.objects.link(asset)
    bpy.context.view_layer.update()
    head_basis=asset.matrix_world.copy()
    # Fit the supplied object in world space using the original body's eye line.
    # The archive eyeball centers are at z=1.57370; the portrait landmarks are
    # projected on the front surface of each eye rather than at its center.
    points=json.loads((ROOT/"sources/head/projection.json").read_text())["front_points"]
    left,right=map(Vector,points[:2])
    midpoint=(left+right)*.5
    eye_center=Vector((-.000015,-.144,1.57370))
    scale=.06585/(right-left).length
    descent=Matrix.Translation(eye_center-midpoint*scale)@Matrix.Scale(scale,4)
    attach(asset,original,descent@head_basis)
    asset.name="Tyler Head | supplied FBHead"
    asset["source_mesh_fingerprint"]=head_hash
    mat=material("Supplied FBHead | existing portrait atlas",(.47,.256,.165),.58)
    atlas=mat.node_tree.nodes.new("ShaderNodeTexImage")
    atlas.image=bpy.data.images.load(str(ROOT/"sources/head/head-albedo.png"),check_existing=True)
    mat.node_tree.links.new(atlas.outputs["Color"],mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    asset.data.materials.clear()
    asset.data.materials.append(mat)
    assert exact_geometry(asset.data)==head_hash
    # The source head and the custom head retain their full topology. Display
    # masks remove their overlap at the neck, and can be disabled for inspection.
    indices=[]
    for v in original.data.vertices:
        x,_,z=v.co
        inside_shorts=.597<z<.961 and abs(x)<.246
        if z>1.437 or inside_shorts:
            indices.append(v.index)
    mask(original,"Display mask | head and shorts coverage",indices)
    clipped=[]
    for vertex in asset.data.vertices:
        x,y,z=asset.matrix_world@vertex.co
        if z<1.445:
            clipped.append(vertex.index)
    if clipped:
        mask(asset,"Display mask | collar overlap",clipped)
    neck_bridge(original,asset,head_group,body_skin)
    previous=Vector((0,-.145,1.700))
    ratio=.06585/.064
    accessory=Matrix.Translation(eye_center)@Matrix.Scale(ratio,4)@Matrix.Translation(-previous)
    for obj,matrix in retained:
        move(obj,groom)
        attach(obj,asset,accessory@matrix)

    shorts=jersey(original,wardrobe,"Teal athletic shorts",.588,.973,.016,
                   material("Teal performance knit",(.011,.135,.168),.58),True)
    shorts["separate_wearable"]=True
    waistband(original,wardrobe)
    shirt=jersey(original,wardrobe,"Navy jersey T-shirt",.916,1.392,.023,
                 material("Navy cotton jersey",(.020,.039,.086),.72),False)
    shirt["separate_wearable"]=True
    assert exact_geometry(original.data)==body_hash
    assert exact_geometry(asset.data)==head_hash
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve()),compress=True)
    print("EXACT_BODY",len(original.data.vertices),len(original.data.edges),len(original.data.polygons),body_hash)
    print("EXACT_HEAD",len(asset.data.vertices),len(asset.data.edges),len(asset.data.polygons),head_hash)


if __name__ == "__main__":
    main()
