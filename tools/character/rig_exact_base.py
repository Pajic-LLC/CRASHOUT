"""Cook the exact interim Tyler source on a body-specific skeleton for Brickell."""
import argparse
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector
from mathutils.kdtree import KDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from author_gaits import GAITS, set_orientation, solve_chain, solve_pose

BASIS = Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
INVERSE_BASIS = BASIS.inverted()
PARTS = (
    ("body", ("Tyler Body |",), (.47,.256,.165), 8680),
    ("face", ("Tyler Head |",), (1,1,1), 40016),
    ("neck", ("Neck transition |",), (.47,.256,.165), 8680),
    ("shorts", ("Teal athletic shorts",), (.011,.135,.168), 8681),
    ("waistband", ("Separate elastic waistband",), (.024,.031,.034), 8681),
    ("hair", ("HairBase", "HairLock_"), (.092,.046,.023), 8682),
    ("brows", ("Eyebrow_",), (.065,.034,.018), 8682),
    ("studs", ("Stud_",), (.53,.51,.46), 8683),
    ("shirt", ("Navy jersey T-shirt",), (.020,.039,.086), 8681),
)
RIG_ID = 8600


def ident(number):
    return f"c9000000-0000-4000-8000-{number:012x}"


def values(numbers):
    return " ".join(f"{number:.9g}" for number in numbers)


def skeleton():
    data = bpy.data.armatures.new("Tyler human-base skeleton")
    rig = bpy.data.objects.new(data.name, data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")

    def bone(name, point, tail, parent=None):
        node = data.edit_bones.new(name)
        node.head, node.tail = point, tail
        if parent:
            node.parent = data.edit_bones[parent]
        node.use_deform = name != "root"

    def spine(name, start, end, parent):
        bone(name, (0,start[0],start[1]),(0,end[0],end[1]),parent)

    spine("root",(0,0),(0,.18),None)
    spine("pelvis",(.001,.881),(.011,1.025),"root")
    spine("spine_01",(.011,1.025),(.028,1.132),"pelvis")
    spine("spine_02",(.028,1.132),(.032,1.246),"spine_01")
    spine("spine_03",(.032,1.246),(.022,1.365),"spine_02")
    spine("neck_01",(.002,1.368),(-.036,1.448),"spine_03")
    spine("head",(-.036,1.448),(-.052,1.650),"neck_01")
    for side, sign in (("l",1),("r",-1)):
        def limb(name, start, end, parent):
            bone(f"{name}_{side}",(sign*start[0],*start[1:]),
                 (sign*end[0],*end[1:]),parent)

        shoulder=(.178,.025,1.321)
        elbow=(.295,.035,1.129)
        wrist=(.377,-.016,.931)
        hip=(.102,.009,.895)
        knee=(.135,-.013,.484)
        ankle=(.169,.015,.085)
        toe=(.183,-.122,.035)
        limb("clavicle",(.031,.016,1.335),shoulder,"spine_03")
        limb("upperarm",shoulder,elbow,f"clavicle_{side}")
        limb("lowerarm",elbow,wrist,f"upperarm_{side}")
        limb("hand",wrist,(.416,-.037,.819),f"lowerarm_{side}")
        limb("thigh",hip,knee,"pelvis")
        limb("calf",knee,ankle,f"thigh_{side}")
        limb("foot",ankle,toe,f"calf_{side}")

    bpy.ops.object.mode_set(mode="OBJECT")
    return rig


def smooth(lo, hi, value):
    t = min(1, max(0, (value-lo)/(hi-lo)))
    return t*t*(3-2*t)


def weights(p, part, automatic):
    x, y, z = p
    side = "l" if x>=0 else "r"
    width = abs(x)
    if part in {"hair","brows","studs"}:
        return {"head":1}
    if part in {"neck","face"} or (part=="body" and z>1.385 and width<.094):
        neck = max(smooth(1.36,1.411,z), 1 if part in {"neck","face"} else 0)
        head = smooth(1.433,1.496,z)
        return {"spine_03":1-neck,"neck_01":neck*(1-head),"head":head}
    if automatic and part in {"body","shorts","shirt"}:
        return automatic
    if part == "waistband":
        return {"pelvis":1}
    arm = smooth(.150,.241,width)*smooth(.720,.825,z) if part=="body" else 0
    upper = smooth(1.052,1.186,z)
    hand = 1-smooth(.898,.970,z)
    leg = 1-smooth(.800,.986,z)
    shin = 1-smooth(.446,.535,z)
    foot = 1-smooth(.089,.150,z)
    waist = smooth(.990,1.100,z)
    chest = smooth(1.139,1.275,z)
    return {
        f"upperarm_{side}":arm*upper,
        f"lowerarm_{side}":arm*(1-upper)*(1-hand),
        f"hand_{side}":arm*(1-upper)*hand,
        f"thigh_{side}":(1-arm)*leg*(1-shin),
        f"calf_{side}":(1-arm)*leg*shin*(1-foot),
        f"foot_{side}":(1-arm)*leg*shin*foot,
        "pelvis":(1-arm)*(1-leg)*(1-waist),
        "spine_01":(1-arm)*(1-leg)*waist*(1-chest),
        "spine_03":(1-arm)*(1-leg)*waist*chest,
    }


def relax(rig, rest, initial, phase, seated, coupe=False):
    for bone in rig.pose.bones:
        bone.matrix_basis = initial[bone.name]
    pulse = math.sin(math.tau*phase)
    bpy.context.view_layer.update()
    pelvis = rig.pose.bones["pelvis"]
    pose = pelvis.matrix.copy()
    pose.translation += Vector((.005*pulse,.045 if seated else 0,(-.54 if coupe else -.33) if seated else -.014))
    pelvis.matrix = pose
    scroll = .013*pulse
    bpy.context.view_layer.update()
    set_orientation(rig.pose.bones["spine_03"],Quaternion((0,0,1),scroll))
    bpy.context.view_layer.update()
    for side, sign in (("l",1),("r",-1)):
        target = Vector((sign*(.126 if seated else .129),(-.61 if coupe else -.44) if seated else .007,.073))
        solve_chain(rig,rest,f"thigh_{side}",f"calf_{side}",target,Vector((sign*.15,-.64,.5)))
        foot=rig.pose.bones[f"foot_{side}"]
        matrix=rest[foot.name].copy()
        matrix.translation=foot.head
        foot.matrix=matrix
        bpy.context.view_layer.update()
        wrist=Vector((sign*((.172 if coupe else .234) if seated else .234 + .004*pulse),
                       -.39 if seated else -.041,(.729 if coupe else .932) if seated else .873 + .005*pulse))
        solve_chain(rig,rest,f"upperarm_{side}",f"lowerarm_{side}",wrist,
                    Vector((sign*.19,.61,1.02)))


def trs(matrix):
    position, rotation, _ = (BASIS @ matrix @ INVERSE_BASIS).decompose()
    return tuple(position), (rotation.x,rotation.y,rotation.z,rotation.w)


def write_mesh(path, name, number, objects, color, rest, index, nearest):
    vertices, triangles, influence = [], [], []
    sampled_color = name in {"hair","brows","studs"}
    local = rest["head"].inverted() if sampled_color else Matrix.Identity(4)
    depsgraph=bpy.context.evaluated_depsgraph_get()
    for obj in objects:
        if name in {"hair","brows"}:
            simplify=obj.modifiers.new("Runtime strand density","DECIMATE")
            simplify.ratio=.22 if name=="hair" and obj.name.startswith("HairLock_") else .4
            bpy.context.view_layer.update()
        evaluated=obj.evaluated_get(depsgraph)
        mesh=evaluated.to_mesh()
        mesh.calc_loop_triangles()
        uv = mesh.uv_layers.active
        variant = mesh.color_attributes.get("Color") if sampled_color else None
        instances = {}
        for tri in mesh.loop_triangles:
            corners=[]
            for loop_id in tri.loops:
                loop = mesh.loops[loop_id]
                v = mesh.vertices[loop.vertex_index]
                u, t = uv.data[loop_id].uv if uv else (0,1)
                n=mesh.corner_normals[loop_id].vector
                key=(v.index,round(u,7),round(t,7),*map(lambda x: round(x,5),n))
                if key not in instances:
                    instances[key]=len(vertices)
                    p=obj.matrix_world@v.co
                    normal=((local@obj.matrix_world).to_3x3().inverted().transposed()@n).normalized()
                    rgb=color
                    if variant:
                        sample=variant.data[v.index if variant.domain=="POINT" else loop_id].color
                        rgb=tuple(sample[:3])
                    vertices.append(values((*(BASIS@local@p),*rgb,*(BASIS.to_3x3()@normal),u,1-t)))
                    if sampled_color:
                        corners.append(instances[key])
                        continue
                    existing={obj.vertex_groups[g.group].name:g.weight for g in v.groups
                              if g.group < len(obj.vertex_groups) and obj.vertex_groups[g.group].name in rest}
                    if name in {"shorts","shirt"}:
                        existing=nearest(p)
                    raw=weights(p,name,existing)
                    joints=sorted(((amount,index[bone]) for bone,amount in raw.items() if amount>.0001),
                                  reverse=True)[:4]
                    total=sum(amount for amount,_ in joints)
                    influence.extend(f"{bone} {amount/total:.8g}" for amount,bone in joints)
                    influence.extend(["0 0"]*(8-len(joints)))
                corners.append(instances[key])
            triangles.append(" ".join(map(str,corners)))
        evaluated.to_mesh_clear()
    print(name,len(vertices),len(triangles),flush=True)
    with path.open("w") as stream:
        stream.write(f"vice-mesh-source 2\nvirtual_geometry dense\nname tyler-{name}\nid {ident(number)}\n")
        stream.writelines(f"vertex {row}\n" for row in vertices)
        stream.writelines(f"triangle {row}\n" for row in triangles)
    return len(vertices),influence


def bind_body(body, rig):
    # Blender calculates weights from the intact rest shape. The cook evaluates
    # the visibility mask with the armature disabled, then stores its weights.
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active=rig
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    for mod in body.modifiers:
        if mod.type in {"ARMATURE","MULTIRES"}:
            mod.show_viewport=False


def cook(stage, *, coupe=False):
    objects=[obj for obj in bpy.context.scene.objects if obj.type=="MESH"]
    body=next(obj for obj in objects if obj.name.startswith(PARTS[0][1]))
    rig=skeleton()
    bind_body(body, rig)
    rest={bone.name:bone.matrix_local.copy() for bone in rig.data.bones}
    pose_bones=list(rig.pose.bones)
    indices={bone.name:i for i,bone in enumerate(pose_bones)}
    initial={bone.name:Matrix.Identity(4) for bone in pose_bones}
    tree=KDTree(len(body.data.vertices))
    surface=[]
    for v in body.data.vertices:
        tree.insert(body.matrix_world@v.co,v.index)
        surface.append({body.vertex_groups[g.group].name:g.weight for g in v.groups
                        if body.vertex_groups[g.group].name in rest and g.weight>.001})
    tree.balance()

    def nearest(point):
        result={}
        for _,vertex,distance in tree.find_n(point,4):
            for bone,weight in surface[vertex].items():
                result[bone]=result.get(bone,0)+weight/max(.005,distance)**2
        return result
    nodes, bindings = [], []
    world = [f"resource {ident(RIG_ID)}"]
    for bone in pose_bones:
        parent = bone.parent
        local = rest[parent.name].inverted() @ rest[bone.name] if parent else rest[bone.name]
        p,q=trs(local)
        nodes.append(f'node "{bone.name}" {indices[parent.name] if parent else -1} {values((*p,*q,1))} none')
    palette=[]
    for bone in pose_bones:
        inverse=BASIS@rest[bone.name].inverted()@INVERSE_BASIS
        palette.append(f"{indices[bone.name]} "+values(inverse[row][col] for col in range(4) for row in range(4)))
    for part,(name,prefixes,color,material) in enumerate(PARTS):
        group=[obj for obj in objects if obj.name.startswith(prefixes)]
        if not group:
            raise ValueError(f"Missing body part {name}")
        number=8610+part
        node=len(nodes)
        rigid=name in {"hair","brows","studs"}
        parent=indices["head"] if rigid else 0
        nodes.append(f'node "{name}-mesh" {parent} 0 0 0 0 0 0 1 1 {ident(number)}')
        size, influence=write_mesh(stage/f"tyler-{name}.vmesh",name,number,group,color,rest,indices,nearest)
        if not rigid:
            bindings.append(" ".join((f"skin {node} {len(palette)} {size}",*palette,*influence)))
        world.extend((f"resource {ident(number)}",
            f"entity {ident(8650+part)} spatial 0 0 0 1 rig_part {ident(1)} {node} "
            f"resource render_mesh {ident(number)} resource render_material {ident(material)}"))

    clips=[]
    # Keep the existing runtime indices and seated clip. One source owns
    # the updated cadence and reach for both direct authoring and this cook.
    for name in ("idle","walk","ride","jog","sprint"):
        duration=GAITS[name].duration if name in GAITS else 2.5
        intervals=round(duration*24)
        poses=[]
        for frame in range(intervals):
            phase=frame/intervals
            if name in GAITS:
                solve_pose(rig,rest,initial,GAITS[name],phase)
            else:
                relax(rig,rest,initial,phase,name=="ride",coupe)
            poses.append([trs(bone.parent.matrix.inverted()@bone.matrix if bone.parent else bone.matrix)
                          for bone in pose_bones])
        poses.append(poses[0])
        clips.append(f'clip "{name}" {duration}')
        for node,_ in enumerate(pose_bones):
            for channel in (0,1):
                ticks=[]
                previous=None
                for frame,pose in enumerate(poses):
                    data=pose[node][channel]
                    if channel and previous and sum(a*b for a,b in zip(data,previous))<0:
                        data=tuple(-a for a in data)
                    previous=data
                    if not channel:
                        data=(*data,0)
                    ticks.append(values((duration*frame/intervals,*data)))
                clips.append(f"track {node} {channel} 1 {len(poses)} "+" ".join(ticks))
    (stage/"tyler.vrig").write_text("\n".join(("vice-rig 2",f"id {ident(RIG_ID)}",*nodes,*bindings,*clips))+"\n")
    for offset,name,roughness,metallic in (
        (0,"skin",.57,0),(1,"knit",.69,0),(2,"hair",.60,0),(3,"studs",.28,.74)
    ):
        template = (Path(__file__).resolve().parents[2]/"assets/materials/hair-strands.vmat").read_text()
        material = template.replace(ident(40013),ident(8680+offset))
        material = material.replace("roughness 0.61",f"roughness {roughness}").replace("metallic 0",f"metallic {metallic}")
        (stage/f"tyler-{name}.vmat").write_text(material)
        world.append(f"resource {ident(8680+offset)}")
    (stage/"bindings.txt").write_text("\n".join(world)+"\n")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime",type=Path,required=True)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    args.runtime.mkdir(parents=True,exist_ok=True)
    cook(args.runtime)
