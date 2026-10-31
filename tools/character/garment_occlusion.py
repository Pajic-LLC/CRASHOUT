"""Remove covered skin from this outfit variant using the fitted garment volume."""
import bmesh
from mathutils.bvhtree import BVHTree


def mask_covered_body(body,garment,scale):
    shell=bmesh.new();shell.from_mesh(garment.data)
    for face in shell.faces:face.material_index=0
    caps=bmesh.ops.holes_fill(shell,edges=[e for e in shell.edges if e.is_boundary],sides=0)
    for face in caps['faces']:face.material_index=1
    bmesh.ops.recalc_face_normals(shell,faces=list(shell.faces))
    if shell.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(shell,faces=list(shell.faces))
    shell.faces.ensure_lookup_table();shell.faces.index_update()
    sleeve_caps=[(f.calc_center_median(),f.normal.copy()) for f in caps['faces'] if abs(f.normal.x)>.5]
    surface=BVHTree.FromBMesh(shell)
    mesh=bmesh.new();mesh.from_mesh(body.data)
    covered=[]
    for face in mesh.faces:
        # Include modest overlap under the real fabric; never expand an opening
        # cap outward along the bare arm or beyond the shirt hem.
        if any(any((v.co-center).dot(normal)*scale>-.002 for v in face.verts)
               for center,normal in sleeve_caps):continue
        hit,normal,index,distance=surface.find_nearest(face.calc_center_median())
        if hit is None:continue
        signed=(face.calc_center_median()-hit).dot(normal)*scale
        if signed<-.0005 or (shell.faces[index].material_index==0 and
                distance*scale<.009 and signed>distance*scale*.6):
            covered.append(face)
    count=len(covered)
    bmesh.ops.delete(mesh,geom=covered,context='FACES')
    bmesh.ops.delete(mesh,geom=[v for v in mesh.verts if not v.link_faces],context='VERTS')
    mesh.to_mesh(body.data);mesh.free();shell.free();body.data.update()
    return count
