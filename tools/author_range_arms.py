"""Generate Tyler's posed range arm mesh from sources/protagonist.blend."""

from math import radians
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

ROOT = Path(__file__).resolve().parent.parent


def isolate_arms():
    body = bpy.data.objects['Body']
    rig = bpy.data.objects['ProtagonistRig']
    scene = bpy.context.scene
    scene.animation_data_clear()
    rig.animation_data_clear()
    rig.data.pose_position = 'REST'

    # Keep the continuous wrist blend. Each arm is cut well outside the
    # first-person camera plane. Keep the original UVs and normalize the
    # remaining forearm weights at the cut.
    allowed_bones = ('lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky')
    groups = {group.index: group.name for group in body.vertex_groups}
    hands = []
    for side in ('l', 'r'):
        object_name = f'Tyler viewmodel arm {side.upper()}'
        arm = body.copy()
        arm.data = body.data.copy()
        arm.name = object_name
        scene.collection.objects.link(arm)
        deform_groups = {index for index, name in groups.items()
                         if name.startswith(allowed_bones) and name.endswith(f'_{side}')}
        keep = set()
        for vertex in arm.data.vertices:
            relevant_weight = sum(
                influence.weight for influence in vertex.groups
                if influence.group in deform_groups
            )
            if relevant_weight >= .5:
                keep.add(vertex.index)

        mesh = bmesh.new()
        mesh.from_mesh(arm.data)
        bmesh.ops.delete(mesh, geom=[v for v in mesh.verts if v.index not in keep], context='VERTS')
        perimeter = [e for e in mesh.edges if e.is_boundary]
        # One uncapped edge at the camera-side end of the mesh. Find every
        # connected boundary so a future topology edit cannot remove a finger.
        neighbors = {}
        for edge in perimeter:
            a, b = edge.verts
            neighbors.setdefault(a, []).append(b)
            neighbors.setdefault(b, []).append(a)
        remaining = set(neighbors)
        lengths = []
        while remaining:
            frontier = [remaining.pop()]
            size = 0
            while frontier:
                vertex = frontier.pop()
                size += 1
                for neighbor in neighbors[vertex]:
                    if neighbor in remaining:
                        remaining.remove(neighbor)
                        frontier.append(neighbor)
            lengths.append(size)
        if len(lengths) != 1 or len(mesh.faces) < 1200:
            raise ValueError(
                f'{object_name} has unexpected topology: {len(mesh.faces)} faces, boundaries {lengths}'
            )
        mesh.to_mesh(arm.data)
        mesh.free()
        for vertex in arm.data.vertices:
            weights = [(weight.group, weight.weight) for weight in vertex.groups]
            total = sum(weight for group, weight in weights if group in deform_groups)
            for group, weight in weights:
                if group in deform_groups:
                    arm.vertex_groups[group].add([vertex.index], weight / total, 'REPLACE')
                else:
                    arm.vertex_groups[group].remove([vertex.index])
        arm.hide_set(False)
        arm.hide_render = False
        hands.append(arm)
        print(object_name, len(arm.data.vertices), len(arm.data.polygons),
              'boundary vertices', lengths[0])

    for obj in list(scene.objects):
        if obj != rig and obj not in hands:
            bpy.data.objects.remove(obj, do_unlink=True)


def fit_arms():
    rig = bpy.data.objects['ProtagonistRig']
    rig.data.pose_position = 'POSE'
    for bone in rig.pose.bones:
        bone.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    rig_scale = rig.matrix_world.to_scale().x
    vice_to_blender = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
    rig_inverse = rig.matrix_world.inverted()

    # Both hand placements are in the carbine mesh's local coordinates.
    pairs = {
        'r': ((-.071, -.104, -.028), (.51, .56, .64), (-1., .2, 0.),
              (-.49, -.73, -.47)),
        'l': ((.063, -.103, .174), (-.46, .54, .71), (1., .35, 0.),
              (.64, -.65, -.42)),
    }
    bend_degrees = {
        'index': (28, 37, 23), 'middle': (51, 44, 26),
        'ring': (57, 47, 27), 'pinky': (61, 48, 28), 'thumb': (21, 16, 12),
    }

    def basis(forward, across):
        f = forward.normalized()
        a = (across - across.project(f)).normalized()
        return Matrix((a, f, a.cross(f))).transposed()

    def draw_axis(direction):
        return (vice_to_blender @ Vector(direction)).normalized()

    def to_rig_orientation(bone, orientation, center):
        transform = orientation.to_matrix().to_4x4()
        transform.translation = center
        bone.matrix_basis = bone.bone.convert_local_to_pose(
            transform, bone.bone.matrix_local, parent_matrix=bone.parent.matrix,
            parent_matrix_local=bone.parent.bone.matrix_local, invert=True)
        bpy.context.view_layer.update()

    for side, (location, forward, across, forearm) in pairs.items():
        def live(name):
            return rig.pose.bones[f'{name}_{side}']

        def rest(name):
            return live(name).bone

        wrist = rig_inverse @ (vice_to_blender @ Vector(location))
        palm = rest('hand')
        width = rest('index_01').head_local - rest('pinky_01').head_local
        length = rest('middle_01').head_local - palm.head_local
        source = basis(length, width)
        target = basis(draw_axis(forward), draw_axis(across))
        hand_rotation = (target @ source.transposed() @ palm.matrix_local.to_3x3()).to_quaternion()

        lower = rest('lowerarm')
        elbow_direction = draw_axis(forearm)
        hand_delta = hand_rotation @ palm.matrix_local.to_quaternion().inverted()
        rest_forearm = lower.head_local - palm.head_local
        swing = (hand_delta @ rest_forearm).rotation_difference(elbow_direction)
        lower_rotation = swing @ hand_delta
        elbow = wrist + elbow_direction * (lower.head_local - palm.head_local).length
        to_rig_orientation(live('lowerarm'), lower_rotation @ lower.matrix_local.to_quaternion(), elbow)
        to_rig_orientation(live('hand'), hand_rotation, wrist)
        for digit, strengths in bend_degrees.items():
            for phalanx, bend in enumerate(strengths, 1):
                finger = live(f'{digit}_{phalanx:02}')
                finger.rotation_mode = 'QUATERNION'
                finger.rotation_quaternion = Quaternion((1, 0, 0), radians(bend))

        deviation = (live('hand').head - wrist).length * rig_scale
        assert deviation < .003, (side, deviation)
        joint_gap = (live('lowerarm').tail - live('hand').head).length * rig_scale
        assert joint_gap < .004, (side, joint_gap)
        print(side, 'wrist position error', deviation)


def write_mesh():
    mesh_id = 'c9000000-0000-4000-8000-00000004d487'
    # The first-person mesh stays in the near field throughout gameplay.
    output = ['vice-mesh-source 2', 'name range-carbine-arms', f'id {mesh_id}',
              'virtual_geometry dense']
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    output_vertices = {}
    for side in ('L', 'R'):
        arm = bpy.data.objects[f'Tyler viewmodel arm {side}'].evaluated_get(depsgraph)
        mesh = arm.to_mesh()
        mesh.calc_loop_triangles()
        uv_layer = mesh.uv_layers.active.data
        normals = arm.matrix_world.to_3x3().inverted().transposed()
        for triangle in mesh.loop_triangles:
            indices = []
            for loop in triangle.loops:
                vertex = mesh.vertices[mesh.loops[loop].vertex_index]
                p = arm.matrix_world @ vertex.co
                n = (normals @ mesh.corner_normals[loop].vector).normalized()
                uv = uv_layer[loop].uv
                values = (p.x, p.z, -p.y, 1., 1., 1., n.x, n.z, -n.y, uv.x, 1. - uv.y)
                record = ' '.join(f'{value:.7f}' for value in values)
                if record not in output_vertices:
                    output_vertices[record] = len(output_vertices)
                    output.append('vertex ' + record)
                indices.append(output_vertices[record])
            output.append('triangle ' + ' '.join(map(str, indices)))
        arm.to_mesh_clear()
    (ROOT / 'assets/meshes/range-carbine-arms.vmesh').write_text('\n'.join(output) + '\n')


if __name__ == '__main__':
    isolate_arms()
    fit_arms()
    write_mesh()
