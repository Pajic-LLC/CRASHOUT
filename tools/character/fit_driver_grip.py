"""Fit the imported ride clip to the compact's steering wheel with Blender mathutils."""
import argparse
import json
import math
from pathlib import Path
import shlex
import sys

from mathutils import Matrix, Quaternion, Vector


steering_geometry = json.loads((Path(__file__).resolve().parents[1] / 'compact-import/steering.json').read_text())
RIM_WIDTH = .164507
RIM_HEIGHT = .21599
RIM_RADIUS = .016


def rotation(values):
    x, y, z, w = values
    return Quaternion((w, x, y, z)).normalized()


def grip_frame(side, steering):
    # Rim center and axes from steering_wheel_mesh after compact-import's
    # scale, offset and cabin fit. Angles are measured from each side of the rim.
    center = Vector(steering_geometry["pivot"])
    up = Vector(steering_geometry["up"]).normalized()
    toward_driver = Vector((0, up.z, -up.y))
    angle = math.radians(26)
    radial = Vector((side * RIM_WIDTH, 0, 0)) * math.cos(angle) + up * (RIM_HEIGHT * math.sin(angle))
    rim = center + radial
    outward = radial.normalized()
    tangent = (up - outward * up.dot(outward)).normalized()
    along = (-outward * .51 + tangent * .41 - toward_driver * .75).normalized()
    palm = (-toward_driver + along * toward_driver.dot(along)).normalized()
    across = along.cross(-palm * side).normalized()
    wrist = rim - along * .084 - palm * .024 + outward * .032 + toward_driver * .025
    # The pad rests against the driver's face of the rim, close to the index
    # finger. Keep the distal joint from hooking up into the wheel opening.
    thumb_pad = rim + tangent * .018 + toward_driver * .020 - outward * .004
    turn = Quaternion(toward_driver, steering)
    return (center + turn @ (wrist - center), turn @ across, turn @ along, turn @ palm,
            center + turn @ (thumb_pad - center), turn @ (-outward * .44 + tangent * .48 - toward_driver * .17))


def rim_section(knuckle, seat, steering):
    """Center and radial normal of the rim cross-section under a knuckle."""
    center = Vector(steering_geometry['pivot']) - seat
    up = Vector(steering_geometry['up']).normalized()
    side = Vector((1, 0, 0))
    toward_driver = side.cross(up) * -1
    turn = Quaternion(toward_driver, steering)
    local = turn.inverted() @ (knuckle - center)
    angle = math.atan2(local.dot(up) / RIM_HEIGHT, local.x / RIM_WIDTH)
    x, y = math.cos(angle), math.sin(angle)
    rim = center + turn @ (side * (x * RIM_WIDTH) + up * (y * RIM_HEIGHT))
    radial = turn @ (side * (x / RIM_WIDTH) + up * (y / RIM_HEIGHT)).normalized()
    return rim, radial, toward_driver


def curl_target(position, rim, radial, driver, length, radius):
    """Intersect the phalanx reach with the padded rim cross-section."""
    delta = position - rim
    x, y = delta.dot(radial), delta.dot(driver)
    start = math.atan2(y, x)
    distance = max(math.hypot(x, y), .001)
    cosine = (distance**2 + radius**2 - length**2) / (2 * distance * radius)
    step = math.acos(max(-1, min(1, cosine)))
    angle = start + min(step, math.radians(85))
    section = radial * (radius * math.cos(angle)) + driver * (radius * math.sin(angle))
    return section - radial * x - driver * y


def hinge_position(origin, target, upper_length, lower_length, pole):
    reach = target - origin
    distance = reach.length
    direction = reach.normalized()
    bend = (pole - direction * pole.dot(direction)).normalized()
    projection = (upper_length**2 - lower_length**2 + distance**2) / (2 * distance)
    return origin + direction * projection + bend * math.sqrt(max(0, upper_length**2 - projection**2))


def fit_pose(lines, seat, steering):
    lines = list(lines)
    nodes = [shlex.split(line) for line in lines if line.startswith("node ")]
    by_name = {fields[1]: i for i, fields in enumerate(nodes)}
    parents = [int(fields[2]) for fields in nodes]
    transforms = [
        [Vector(map(float, fields[3:6])), rotation(map(float, fields[6:10])), Vector([float(fields[10])] * 3)]
        for fields in nodes
    ]
    first = next(i for i, line in enumerate(lines) if line.startswith('clip "ride" '))
    last = next((i for i in range(first + 1, len(lines)) if lines[i].startswith("clip ")), len(lines))
    duration = shlex.split(lines[first])[2]
    rotation_tracks = {}
    for i in range(first + 1, last):
        if not lines[i].startswith("track "):
            continue
        fields = lines[i].split()
        node, kind = map(int, fields[1:3])
        if fields[4] != "2" or fields[6:10] != fields[11:15]:
            raise ValueError("Wheel fitting expects a held ride pose")
        value = [float(value) for value in fields[6:10]]
        transforms[node][kind] = rotation(value) if kind == 1 else Vector(value[:3])
        if kind == 1:
            rotation_tracks[node] = i

    changed = {}

    def world(node):
        local = Matrix.LocRotScale(*transforms[node])
        return world(parents[node]) @ local if parents[node] >= 0 else local

    def orient(node, global_rotation):
        local = world(parents[node]).to_quaternion().inverted() @ global_rotation
        local.normalize()
        if local.w < 0:
            local.negate()
        transforms[node][1] = local
        changed[node] = local

    def aim(node, child, direction):
        current = world(node)
        previous = world(child).translation - current.translation
        orient(node, previous.rotation_difference(direction) @ current.to_quaternion())

    for suffix, side in (("l", 1), ("r", -1)):
        def named(name):
            return by_name[f"{name}_{suffix}"]

        upper, lower, hand = named("upperarm"), named("lowerarm"), named("hand")
        for node in (upper, lower):
            transforms[node][1] = rotation(map(float, nodes[node][6:10]))
        wrist, across, along, palm, thumb_pad, thumb_along = grip_frame(side, steering)
        wrist -= seat
        shoulder = world(upper).translation
        upper_length = (world(lower).translation - shoulder).length
        lower_length = (world(hand).translation - world(lower).translation).length
        reach = wrist - shoulder
        distance = reach.length
        if not abs(upper_length - lower_length) < distance < upper_length + lower_length:
            raise ValueError(f"{suffix} steering grip is out of reach")
        direction = reach.normalized()
        pole = Vector((side * .52, -.28, -.53))
        bend = (pole - direction * pole.dot(direction)).normalized()
        # Turn the elbow toward the wrist's natural extension in every pose.
        relaxed = (direction * along.dot(direction) - along).normalized()
        turn = bend.rotation_difference(relaxed)
        bend = Quaternion(turn.axis, turn.angle * .76) @ bend
        elbow = hinge_position(shoulder, wrist, upper_length, lower_length, bend)
        aim(upper, lower, elbow - shoulder)
        aim(lower, hand, wrist - elbow)

        middle = transforms[named("middle_01")][0].normalized()
        width = transforms[named("pinky_01")][0] - transforms[named("index_01")][0]
        width = (width - middle * width.dot(middle)).normalized()
        hand_basis = Matrix((width, middle, width.cross(middle))).transposed()
        target_basis = Matrix((across, along, across.cross(along))).transposed()
        orient(hand, (target_basis @ hand_basis.transposed()).to_quaternion())
        if (world(hand).translation - wrist).length > .0005:
            raise ValueError(f"{suffix} wrist missed its steering grip")
        if (wrist - elbow).angle(along) > math.radians(35):
            raise ValueError(f"{suffix} forearm bends too sharply at the wrist")

        for finger, padding in (("index", .014), ("middle", .014), ("ring", .013), ("pinky", .011)):
            joints = [named(f"{finger}_{joint:02}") for joint in (1, 2, 3)]
            for node in joints:
                transforms[node][1] = rotation(map(float, nodes[node][6:10]))
            rim, radial, driver = rim_section(world(joints[0]).translation, seat, steering)
            for node, child in zip(joints, joints[1:]):
                position = world(node).translation
                length = (world(child).translation - position).length
                aim(node, child, curl_target(position, rim, radial, driver, length, RIM_RADIUS + padding))
            terminal = world(joints[-1])
            direction = curl_target(terminal.translation, rim, radial, driver, .013, RIM_RADIUS + padding)
            current = terminal.to_quaternion()
            orient(joints[-1], (current @ Vector((0, 1, 0))).rotation_difference(direction) @ current)

        thumb = [named(f"thumb_{joint:02}") for joint in (1, 2, 3)]
        for node in thumb:
            transforms[node][1] = rotation(map(float, nodes[node][6:10]))
        base, knuckle, pad = [world(node).translation for node in thumb]
        first_length, second_length = (knuckle - base).length, (pad - knuckle).length
        reach = thumb_pad - seat - base
        limit = first_length + second_length - .002
        pad = base + reach.normalized() * min(reach.length, limit)
        knuckle = hinge_position(base, pad, first_length, second_length, -palm + thumb_along * .45)
        aim(thumb[0], thumb[1], knuckle - base)
        aim(thumb[1], thumb[2], pad - knuckle)
        tip = world(thumb[2]).to_quaternion()
        orient(thumb[2], (tip @ Vector((0, 1, 0))).rotation_difference(thumb_along + palm * .10) @ tip)

    for node, quaternion in changed.items():
        values = " ".join(format(value, ".9g") for value in (quaternion.x, quaternion.y, quaternion.z, quaternion.w))
        lines[rotation_tracks[node]] = f"track {node} 1 1 2 0 {values} {duration} {values}"
    return lines[first:last]


def fit(path, seat):
    lines = path.read_text().splitlines()
    first = next(i for i, line in enumerate(lines) if line.startswith('clip "ride" '))
    last = next((i for i in range(first + 1, len(lines)) if lines[i].startswith("clip ")), len(lines))
    poses = []
    travel = steering_geometry["travel_degrees"]
    # Keep the original clip indices stable for saved animation states.
    samples = (("ride", 0), ("ride_left", travel), ("ride_right", -travel),
               ("ride_left_half", travel * .5), ("ride_right_half", -travel * .5))
    for name, angle in samples:
        pose = fit_pose(lines, seat, math.radians(angle))
        pose[0] = pose[0].replace('"ride"', f'"{name}"', 1)
        poses.extend(pose)
    fitted_clips = {name for name, _ in samples[1:]}
    if any(shlex.split(line)[1] not in fitted_clips for line in lines[last:] if line.startswith('clip ')):
        raise ValueError("Steering clips must follow idle and walk")
    path.write_text("\n".join(lines[:first] + poses) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rig", type=Path)
    parser.add_argument("--seat", nargs=3, type=float, default=(.35, -.64, -.15))
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    fit(args.rig, Vector(args.seat))
