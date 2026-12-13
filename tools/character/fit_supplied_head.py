"""Fit the user's temporary FaceBuilder head to Tyler without sculpting over it."""
import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sculpt_tyler import ROOT, bake_runtime, smoothstep


def load_head(path):
    with bpy.data.libraries.load(str(path), link=False) as (source, target):
        if "FBHead" not in source.objects:
            raise ValueError("Expected the supplied FBHead mesh")
        target.objects = ["FBHead"]
    return target.objects[0]


def install_head(path, portrait, export):
    old = bpy.data.objects["Tyler Head"]
    collection = old.users_collection[0]
    rig = bpy.data.objects["ProtagonistRig"]
    bpy.context.scene.frame_set(0)
    head = load_head(path)
    bpy.data.objects.remove(old, do_unlink=True)
    collection.objects.link(head)
    bpy.context.view_layer.update()
    source_matrix = head.matrix_world.copy()
    head.name = "Tyler Head"
    head.parent = rig
    head.matrix_parent_inverse = Matrix.Identity(4)
    head.matrix_basis = Matrix.Identity(4)
    metadata = json.loads((ROOT/"sources/head/projection.json").read_text())
    left, right = (Vector(point) for point in metadata["front_points"][:2])
    midpoint = (left+right)*.5
    scale = .064/(right-left).length
    eye_center = Vector((0, -.145, 1.700))

    weights = [head.vertex_groups.new(name=name) for name in ("neck_01", "head")]
    deltas = [rig.pose.bones[group.name].matrix @ rig.data.bones[group.name].matrix_local.inverted()
              for group in weights]
    inverse = rig.matrix_world.inverted()
    for vertex in head.data.vertices:
        point = eye_center + (source_matrix @ vertex.co - midpoint)*scale
        collar = 1-smoothstep(1.505,1.553,point.z)
        point.y = -.023 + (point.y+.023)*(1-.45*collar)
        point.x *= 1-.15*collar
        head_weight = smoothstep(1.525, 1.616, point.z)
        blend = deltas[0]*(1-head_weight) + deltas[1]*head_weight
        vertex.co = blend.inverted_safe() @ (inverse @ point)
        for group, weight in zip(weights,(1-head_weight,head_weight),strict=True):
            if weight > 1e-5:
                group.add([vertex.index], weight, "REPLACE")
    for polygon in head.data.polygons:
        polygon.use_smooth = True
    head.modifiers.new("Tyler shared skeleton","ARMATURE").object = rig

    material = bpy.data.materials.new("Tyler | supplied head skin")
    material.use_nodes = True
    chart = material.node_tree.nodes.new("ShaderNodeTexImage")
    chart.image = bpy.data.images.load(str(portrait), check_existing=True)
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = .58
    shader.inputs["Subsurface Weight"].default_value = .035
    material.node_tree.links.new(chart.outputs["Color"],shader.inputs["Base Color"])
    head.data.materials.clear()
    head.data.materials.append(material)
    with bpy.data.libraries.load(str(ROOT/"sources/protagonist.blend"), link=False) as (source,target):
        target.objects = [name for name in source.objects if name.startswith("Eyebrow_")]
    for brow in target.objects:
        matrix = brow.matrix_basis.copy()
        brow.parent = rig
        brow.matrix_basis = matrix
        collection.objects.link(brow)
    for hair in bpy.data.objects:
        if hair.type=="MESH" and hair.name.startswith("HairLock_"):
            for vertex in hair.data.vertices:
                vertex.co *= .88
    bpy.context.view_layer.update()

    export.mkdir(parents=True, exist_ok=True)
    old_rig = (ROOT/"assets/character/protagonist/character.vrig").read_text().splitlines()
    skin = bake_runtime(head,3,old_rig,export/"node_3.vmesh")
    (export/"character.vrig").write_text("\n".join(
        skin if line.startswith("skin 3 ") else line for line in old_rig)+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--head", type=Path, required=True)
    parser.add_argument("--blend", type=Path, required=True)
    parser.add_argument("--runtime", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    install_head(args.head, ROOT/"sources/head/head-albedo.png", args.runtime)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.blend), compress=True)


if __name__ == "__main__":
    main()
