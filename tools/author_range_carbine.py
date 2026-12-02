"""Build the original compact carbine exterior for the CRASHOUT range."""

from pathlib import Path

import bpy


ROOT = Path(__file__).resolve().parent.parent
PARTS = {'polymer': [], 'metal': []}


def finish(obj, group, color, bevel):
    if bevel:
        cut = obj.modifiers.new('Edge radius', 'BEVEL')
        cut.width = bevel
        cut.segments = 3
        cut.affect = 'EDGES'
    weighted = obj.modifiers.new('Face weights', 'WEIGHTED_NORMAL')
    weighted.keep_sharp = True
    PARTS[group].append((obj, color))


def box(name, center, size, group, color, bevel=.002, angle=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler.x = angle
    finish(obj, group, color, bevel)


def receiver(name, sections, color, bevel):
    vertices = []
    for z, width, lower, upper, shoulder in sections:
        x = width * .5
        s = shoulder
        vertices.extend((a, b, z) for a, b in (
            (-x+s, lower), (x-s, lower), (x, lower+s), (x, upper-s),
            (x-s, upper), (-x+s, upper), (-x, upper-s), (-x, lower+s),
        ))
    faces = [tuple(reversed(range(8)))]
    for section in range(len(sections)-1):
        a, b = section*8, (section+1)*8
        for i in range(8):
            j = (i+1)%8
            faces.append((a+i, a+j, b+j, b+i))
    faces.append(tuple(range(len(vertices)-8, len(vertices))))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    finish(obj, 'polymer', color, bevel)


def cylinder(name, point, radius, length, color):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=radius, depth=length, location=point)
    obj = bpy.context.object
    obj.name = name
    for face in obj.data.polygons:
        face.use_smooth = len(face.vertices) == 4
    finish(obj, 'metal', color, .001)


def write_group(group, resource):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    name = 'range-carbine-' + group
    output = ['vice-mesh-source 2', f'name {name}',
              f'id c9000000-0000-4000-8000-{resource:012x}']
    index = 0
    for count, (part, color) in enumerate(PARTS[group]):
        obj = part.evaluated_get(depsgraph)
        mesh = obj.to_mesh()
        mesh.calc_loop_triangles()
        normal_matrix = obj.matrix_world.to_3x3()
        tint = 1 + ((count * 7) % 9 - 4) * .012
        for tri in mesh.loop_triangles:
            for loop in tri.loops:
                vertex = mesh.vertices[mesh.loops[loop].vertex_index]
                p = obj.matrix_world @ vertex.co
                n = (normal_matrix @ mesh.corner_normals[loop].vector).normalized()
                uv = (p.z * 8 + .5, p.y * 8 + .5)
                record = (*p, *(channel*tint for channel in color), *n, *uv)
                output.append('vertex ' + ' '.join(f'{x:.7f}' for x in record))
            output.append(f'triangle {index} {index+1} {index+2}')
            index += 3
        obj.to_mesh_clear()
    (ROOT / 'assets/meshes' / f'{name}.vmesh').write_text('\n'.join(output)+'\n')


def build():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    graphite = (.069, .077, .085)
    dark = (.027, .031, .036)
    steel = (.121, .139, .151)
    trim = (.055, .065, .073)
    receiver('Moulded upper shell', [
        (-.10,.066,.005,.064,.010), (-.079,.078,-.008,.071,.011),
        (.145,.077,-.009,.073,.009), (.287,.065,.003,.068,.011),
        (.319,.055,.014,.061,.008)], graphite, .0016)
    box('Lower shell', (0,-.013,.083), (.066,.040,.281), 'polymer', dark, .007)
    box('Rear cap', (0,.023,-.102), (.066,.062,.031), 'polymer', dark, .006)
    box('Sight deck', (0,.073,.104), (.043,.013,.405), 'metal', trim)
    for i in range(17):
        box('Deck rib', (0,.080,-.079+i*.022), (.046,.007,.013), 'metal', steel, .0013)
    for z in (-.036,.273):
        box('Sight base', (0,.086,z), (.044,.015,.029), 'polymer', dark)
        for x in (-.014,.014):
            box('Sight wing', (x,.101,z), (.007,.021,.018), 'metal', trim)
    box('Rear shoulder pad', (0,.012,-.190), (.064,.102,.021), 'polymer', dark, .008)
    for x in (-.027,.027):
        box('Stock outline', (x,.029,-.148), (.009,.012,.083), 'metal', steel, .003)
    box('Grip silhouette', (0,-.075,.020), (.044,.113,.059), 'polymer', dark, .009, -.20)
    box('Magazine exterior', (0,-.141,.016), (.041,.085,.047), 'metal', trim, .005, -.20)
    box('Magazine pad', (0,-.185,.006), (.050,.018,.054), 'polymer', graphite, .004, -.20)
    box('Forward grip silhouette', (0,-.055,.242), (.038,.095,.032), 'polymer', dark, .006, .14)
    box('Stock latch cover', (0,.005,-.077), (.073,.025,.036), 'polymer', graphite)
    for side in (-1,1):
        box('Recessed side panel', (side*.038,.034,.095), (.004,.036,.175), 'metal', trim)
        box('Inset nose shield', (side*.032,.028,.238), (.007,.033,.110), 'polymer', dark, .003)
        for i in range(6):
            box('Nose panel rib', (side*.037,.03,.195+i*.016), (.006,.025,.006), 'polymer', graphite, .0015)
        for y in (-.059,-.074,-.089,-.104):
            box('Grip texture strip', (side*.022,y,.022+(y+.07)*.2), (.004,.006,.036),
                'polymer', graphite, .001)
        for z in (-.048,.150,.274):
            box('Exterior fastener', (side*.040,.040,z), (.006,.008,.010), 'metal', steel, .002)
        box('Selector cap', (side*.041,-.001,.040), (.006,.019,.024), 'metal', steel)
        box('Rim of guard', (side*.023,-.053,.087), (.007,.010,.065), 'polymer', dark, .003)
    box('Guard front', (0,-.036,.118), (.044,.038,.009), 'polymer', dark, .003)
    cylinder('Nose cap', (0,.038,.321), .018, .034, steel)
    cylinder('Nose collar', (0,.038,.344), .014, .024, trim)
    cylinder('Decorative dark face', (0,.038,.357), .009, .004, dark)
    write_group('polymer', 0x4d481)
    write_group('metal', 0x4d482)


if __name__ == '__main__':
    build()
