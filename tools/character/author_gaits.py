"""Author loopable Tyler gaits with stance, swing and contralateral arm motion."""
import argparse
from dataclasses import dataclass
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector


@dataclass(frozen=True)
class Gait:
    duration: float
    stance: float
    reference_speed: float
    lift: float
    arm: float
    lean: float
    bob: float
    support_drop_limit: float

    @property
    def stride(self):
        return self.reference_speed*self.duration*self.stance


GAITS = {
    # Nominal planted travel stays speed × stance time; faster gaits get
    # more cadence and a shorter stance, not one unreachable metre-long step.
    "walk": Gait(.94, .53, 1.28, .045, .057, .022, .008, .045),
    "jog": Gait(.70, .42, 2.43, .108, .124, .088, .016, .063),
    "sprint": Gait(.60, .31, 4.10, .171, .185, .166, .022, .080),
}
UPS = Vector((0,0,1))


def set_orientation(bone, rotation):
    matrix = rotation.to_matrix().to_4x4() @ bone.matrix
    matrix.translation = bone.head
    bone.matrix = matrix


def hip_target(side, width, cycle, gait, rest):
    ankle = rest[f"foot_{side}"].translation.copy()
    ankle.x = width
    reach = gait.stride
    if cycle <= gait.stance:
        t = cycle/gait.stance
        ankle.y += reach*(t-.5)-.04
        heel = max(0,1-t/.21)
        toe = max(0,(t-.72)/.28)
        ankle.z += .014*heel*heel + .046*toe*toe
        roll = -.10*heel*heel + .34*toe*toe
    else:
        t = (cycle-gait.stance)/(1-gait.stance)
        ankle.y += reach*(.5-t*t*(3-2*t))-.04
        blend=t*t*(3-2*t)
        ankle.z += .046*(1-blend)+.014*blend+gait.lift*math.sin(math.pi*t)**1.35
        roll = .34*(1-blend)-.10*blend-.09*math.sin(math.pi*t)
    return ankle, roll


def solve_chain(rig, rest, root_name, child_name, goal, pole):
    first, second = (rig.pose.bones[name] for name in (root_name,child_name))
    anchor = first.head.copy()
    delta = goal-anchor
    upper, lower = first.bone.length, second.bone.length
    distance = min(delta.length,(upper+lower)*.997)
    direction = delta.normalized()
    span = (distance*distance+upper*upper-lower*lower)/(2*distance)
    outward = pole-anchor
    bend = (outward-direction*outward.dot(direction)).normalized()
    pivot = anchor + direction*span + bend*math.sqrt(max(0,upper*upper-span*span))
    tip = anchor + direction*distance
    for bone, start, end in ((first,anchor,pivot),(second,pivot,tip)):
        bone_rest = rest[bone.name]
        delta_parent = (bone.parent.matrix @ rest[bone.parent.name].inverted()
                        if bone.parent else Matrix.Identity(4))
        basis = delta_parent @ bone_rest
        original = basis.to_3x3() @ Vector((0,1,0))
        matrix = original.rotation_difference(end-start).to_matrix().to_4x4() @ basis
        matrix.translation = start
        bone.matrix = matrix
        bpy.context.view_layer.update()


def bounded_gait_fore_aft(dx, dy, dz, reach, drop_limit):
    # Keep lateral placement and the planted ankle height. Apply the same
    # bound in stance and swing, so there is no one-frame transition jump.
    min_vertical = max(0., dz-drop_limit)
    available = math.sqrt(max(0.,reach*reach-dx*dx-min_vertical*min_vertical))
    return max(-available,min(available,dy))


def solve_pose(rig, rest, initial, gait, phase):
    for bone in rig.pose.bones:
        bone.rotation_mode = "QUATERNION"
        bone.matrix_basis = initial[bone.name]
    # Read evaluated rest/initial pose, not the previous baked sample.
    bpy.context.view_layer.update()
    theta = math.tau*phase
    pelvis = rig.pose.bones["pelvis"]
    matrix = pelvis.matrix.copy()
    matrix.translation.x += .014*math.sin(theta)
    matrix.translation.z += -.012 + gait.bob*math.cos(2*theta)
    pelvis.matrix = matrix
    set_orientation(pelvis, Quaternion(UPS,.063*math.cos(theta)))
    bpy.context.view_layer.update()
    spine = rig.pose.bones["spine_01"]
    set_orientation(spine, Quaternion((1,0,0),gait.lean))
    bpy.context.view_layer.update()
    chest = rig.pose.bones["spine_03"]
    set_orientation(chest, Quaternion(UPS,-.092*math.cos(theta)) @
                              Quaternion((0,1,0),.032*math.sin(theta)))
    bpy.context.view_layer.update()

    # Enforce a reachable stance for both hips before solving the knee angles.
    targets = {}
    support_drop = 0.
    for side, sign in (("l",1),("r",-1)):
        cycle = (phase+(0 if side=="l" else .5))%1
        goal, roll = hip_target(side,sign*.108,cycle,gait,rest)
        hip = rig.pose.bones[f"thigh_{side}"]
        calf = rig.pose.bones[f"calf_{side}"]
        reach = (hip.bone.length+calf.bone.length)*.995
        dx = goal.x-hip.head.x
        goal.y = hip.head.y + bounded_gait_fore_aft(
            dx,goal.y-hip.head.y,hip.head.z-goal.z,reach,gait.support_drop_limit)
        horizontal = dx*dx+(goal.y-hip.head.y)**2
        vertical = math.sqrt(max(0,reach*reach-horizontal))
        if cycle <= gait.stance:
            support_drop = min(support_drop,goal.z+vertical-hip.head.z)
        targets[side] = (goal,roll)
    matrix = pelvis.matrix.copy()
    matrix.translation.z += max(-gait.support_drop_limit,support_drop)
    pelvis.matrix = matrix
    bpy.context.view_layer.update()
    pelvis_delta = pelvis.matrix.translation-rest["pelvis"].translation

    for side, sign in (("l",1),("r",-1)):
        goal, roll = targets[side]
        solve_chain(rig,rest,f"thigh_{side}",f"calf_{side}",goal,
                    Vector((sign*.145,-.58,.46)))
        foot = rig.pose.bones[f"foot_{side}"]
        foot_pose = (Quaternion((1,0,0),roll) @
                     rest[foot.name].to_quaternion()).to_matrix().to_4x4()
        foot_pose.translation = foot.head
        foot.matrix = foot_pose
        bpy.context.view_layer.update()

        swing = math.cos(theta)*sign
        # Faster gaits flex the elbow forwards. Keep the elbow pole behind
        # the rib cage so increased swing never abducts both shoulders.
        wrist_z = .835 + (gait.arm-.06)*.43 + (.036+gait.arm*.24)*swing
        wrist = Vector((sign*(.233+.026*abs(swing)),
                        -.08-gait.lean*.80+gait.arm*swing,wrist_z)) + pelvis_delta
        shoulder = rig.pose.bones[f"upperarm_{side}"]
        wrist.z = min(wrist.z,shoulder.head.z-.55*shoulder.bone.length)
        pole = Vector((sign*.185,.61,1.020)) + pelvis_delta
        solve_chain(rig,rest,f"upperarm_{side}",f"lowerarm_{side}",wrist,pole)
    return {bone.name:bone.matrix_basis.copy() for bone in rig.pose.bones}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blend",type=Path,required=True)
    parser.add_argument("--glb",type=Path,required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    rig = bpy.data.objects["ProtagonistRig"]
    scene = bpy.context.scene
    scene.render.fps = 30
    animation = rig.animation_data
    idle = bpy.data.actions["idle"]
    animation.action = idle
    scene.frame_set(0)
    initial = {bone.name:bone.matrix_basis.copy() for bone in rig.pose.bones}
    rest = {bone.name:bone.matrix_local.copy() for bone in rig.data.bones}
    animation.action = None
    for name in GAITS:
        previous = bpy.data.actions.get(name)
        if previous:
            bpy.data.actions.remove(previous)
    for name, gait in GAITS.items():
        count = round(30*gait.duration)
        frames = [solve_pose(rig,rest,initial,gait,i/count) for i in range(count)]
        action = bpy.data.actions.new(name)
        action.use_fake_user = True
        animation.action = action
        for frame, pose in enumerate([*frames,frames[0]]):
            for bone in rig.pose.bones:
                bone.matrix_basis = pose[bone.name]
                for key in ("location","rotation_quaternion","scale"):
                    bone.keyframe_insert(data_path=key,frame=frame,group=bone.name)
        animation.action = None
    animation.action = idle
    scene.frame_set(0)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.blend),compress=True)
    bpy.ops.object.select_all(action="DESELECT")
    rig.select_set(True)
    bpy.data.objects["Tyler Body"].select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.gltf(filepath=str(args.glb),export_format="GLB",use_selection=True,
        export_materials="NONE", export_animation_mode="ACTIONS",export_force_sampling=True,
        export_frame_range=False,export_anim_single_armature=True,export_skins=True,
        export_morph=False,export_cameras=False,export_lights=False)


if __name__ == "__main__":
    main()
