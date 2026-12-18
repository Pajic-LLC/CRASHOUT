"""Build Tyler's skin geometry from measured sections, bound to the existing motion rig.

Run in Blender with sources/protagonist.blend open. The old skin supplies only
bind weights and an atlas lookup. The lofts, face relief and skin topology below
are newly authored. All visible wardrobe and groom objects keep separate meshes.
"""
import argparse
import math
from pathlib import Path
import shlex
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform


ROOT = Path(__file__).resolve().parents[2]


def smooth_sections(rows, subdivisions):
    for index, (start, end) in enumerate(zip(rows, rows[1:])):
        before, after = rows[max(0, index - 1)], rows[min(len(rows) - 1, index + 2)]
        for i in range(subdivisions):
            t = i / subdivisions
            yield tuple(
                ((2*a - 2*b + (b-p)/2 + (q-a)/2)*t + 3*b - 3*a - (b-p) - (q-a)/2)*t*t
                + (b-p)*t/2 + a
                for p, a, b, q in zip(before, start, end, after, strict=True)
            )
    yield rows[-1]


class Surface:
    def __init__(self):
        self.vertices = []
        self.faces = []

    def loft(self, rows, profile, sides=32, steps=4):
        start = len(self.vertices)
        for section in smooth_sections(rows, steps):
            self.vertices.extend(profile(section, i*math.tau/sides) for i in range(sides))
        last = len(self.vertices) - sides
        for ring in range(start, last, sides):
            for i in range(sides):
                j = (i + 1) % sides
                self.faces.append((ring+i, ring+j, ring+sides+j, ring+sides+i))
        self.faces.append(tuple(range(start+sides-1, start-1, -1)))
        self.faces.append(tuple(range(last, last+sides)))

    def rings(self, rows, side=1, sides=32, steps=4):
        self.loft(rows, lambda row, a: (
            side*(row[0] + max(.001, row[3])*math.cos(a)),
            row[1] + max(.001, row[4])*math.sin(a),
            row[2],
        ), sides, steps)

    def mesh(self, name, merge=False):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.vertices, [], self.faces)
        mesh.update()
        if merge:
            working = bpy.data.objects.new(name, mesh)
            bpy.context.collection.objects.link(working)
            bpy.context.view_layer.objects.active = working
            mesh.remesh_voxel_size = .006
            bpy.ops.object.voxel_remesh()
            mesh = working.data.copy()
            bpy.data.objects.remove(working, do_unlink=True)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        if merge:
            for _ in range(4):
                bmesh.ops.smooth_vert(bm, verts=list(bm.verts), factor=.34,
                                      use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        for face in mesh.polygons:
            face.use_smooth = True
        return mesh


def relief(value, center, width):
    return math.exp(-((value-center)/width)**2)


def body_surface(rig):
    art = Surface()

    def torso(section, angle):
        z, width, front, back = section
        x = width*math.cos(angle)
        side = math.sin(angle)
        y = (back + front)/2 + (back-front)*side/2
        if side < 0:
            y -= .016*relief(abs(x), .100, .064)*relief(z, 1.375, .063)*-side
            y -= .009*relief(abs(x), .047, .031)*relief(z, 1.190, .138)*-side
            y += .006*relief(x, 0, .014)*relief(z, 1.35, .15)*-side
        else:
            y += .008*relief(abs(x), .106, .060)*relief(z, 1.393, .089)*side
            y -= .008*relief(x, 0, .021)*relief(z, 1.315, .162)*side
            y += .014*relief(abs(x), .090, .054)*relief(z, .952, .088)*side
        return (x, y, z)

    art.loft((
        (.830,.067,-.051,.070), (.873,.114,-.083,.103), (.934,.159,-.100,.113),
        (.997,.156,-.093,.100), (1.060,.142,-.083,.075), (1.130,.142,-.081,.077),
        (1.205,.156,-.092,.086), (1.292,.172,-.100,.099), (1.368,.195,-.113,.102),
        (1.418,.206,-.103,.090), (1.455,.196,-.093,.073), (1.480,.164,-.081,.070),
        (1.514,.096,-.075,.048), (1.546,.062,-.068,.029), (1.580,.048,-.071,.011),
        (1.604,.042,-.079,.001), (1.615,.024,-.064,-.011),
    ), torso, 80, 5)

    for side, mark in ((1, "l"), (-1, "r")):
        art.rings((
            (.128,-.151,.016,.032,.069), (.129,-.096,.023,.044,.135),
            (.130,-.071,.045,.049,.118), (.130,-.044,.068,.043,.085),
            (.130,-.024,.102,.034,.050), (.128,-.018,.154,.030,.038),
            (.126,-.020,.222,.035,.043), (.124,-.021,.313,.054,.057),
            (.123,-.026,.395,.060,.060), (.121,-.047,.476,.047,.051),
            (.120,-.055,.540,.045,.049), (.118,-.038,.600,.058,.054),
            (.112,-.023,.693,.075,.071), (.104,-.011,.793,.088,.085),
            (.091,.001,.899,.088,.096), (.078,.004,.969,.069,.081),
        ), side, 42, 5)
        art.rings((
            (.260,-.071,.830,.019,.043), (.260,-.072,.861,.023,.047),
            (.261,-.063,.907,.025,.034), (.260,-.054,.938,.026,.032),
            (.251,-.034,1.004,.030,.037), (.241,-.013,1.087,.038,.045),
            (.227,.012,1.172,.037,.046), (.225,.014,1.205,.039,.046),
            (.216,.002,1.271,.045,.052), (.208,-.008,1.340,.049,.052),
            (.196,-.017,1.414,.058,.062), (.180,-.018,1.463,.061,.059),
            (.166,-.016,1.487,.035,.042),
        ), side, 36, 5)
        for finger, radius in (("thumb", .014), ("index", .011), ("middle", .012),
                               ("ring", .011), ("pinky", .009)):
            bones = [rig.pose.bones[f"{finger}_{joint:02d}_{mark}"] for joint in (1,2,3)]
            points = [rig.matrix_world @ bone.head for bone in bones]
            points.append(rig.matrix_world @ bones[-1].tail)
            points.insert(0, points[0].lerp(points[1], -.47))
            # Last bone is a long terminal marker. Leave a rounded pad short of its tip.
            points[-1] = points[-2].lerp(points[-1], .62)
            sections = [(*p, radius*k) for p,k in zip(points,(1.14,1,.91,.77,.19),strict=True)]

            # Rotate the rings into each finger's longitudinal frame.
            direction = (points[-1]-points[0]).normalized()
            across = direction.cross(Vector((0,1,0))).normalized()
            other = direction.cross(across)
            art.loft(sections, lambda row,a: Vector(row[:3]) + max(.001,row[3])*(
                across*math.cos(a)+other*math.sin(a)), 14, 4)
    return art.mesh("Tyler body sculpt", merge=True)


def head_surface():
    art = Surface()

    def face(section, angle):
        z, width, front, back = section
        x = width*math.cos(angle)
        arc = math.sin(angle)
        y = (front+back)/2 + (back-front)*arc/2
        if arc < 0:
            edge = min(1, -arc*1.5)
            brow = .014*relief(abs(x), .035, .035)*relief(z, 1.725, .009)
            socket = .007*relief(abs(x), .032, .016)*relief(z, 1.700, .009)
            cheek = .015*relief(abs(x), .044, .023)*relief(z, 1.675, .017)
            nose = .036*relief(x, 0, .010)*relief(z, 1.675, .023)
            tip = .014*relief(x, 0, .015)*relief(z, 1.669, .007)
            nostril = .005*relief(abs(x), .012, .008)*relief(z, 1.659, .0045)
            lip = .016*relief(x, 0, .024)*relief(z, 1.642, .0085)
            seam = .003*relief(x, 0, .025)*relief(z-0.035*abs(x), 1.641, .0009)
            y -= edge*(brow - socket + cheek + nose + tip + nostril + lip - seam)
        return (x, y, z)

    art.loft((
        (1.505,.045,-.068,.009), (1.541,.060,-.089,.015), (1.571,.049,-.097,.012),
        (1.592,.047,-.118,.008), (1.606,.050,-.145,.009), (1.622,.057,-.154,.012),
        (1.642,.062,-.147,.022), (1.661,.066,-.141,.029), (1.683,.071,-.140,.037),
        (1.701,.071,-.146,.041), (1.724,.073,-.154,.043), (1.750,.072,-.158,.039),
        (1.776,.063,-.148,.030), (1.797,.043,-.119,.014), (1.807,.003,-.082,-.074),
    ), face, 168, 16)

    for side in (-1,1):
        art.rings((
            (.071,-.060,1.642,.005,.008), (.076,-.055,1.652,.010,.016),
            (.077,-.051,1.677,.014,.019), (.076,-.048,1.699,.012,.017),
            (.070,-.046,1.709,.004,.011),
        ), side, 32, 6)
    return art.mesh("Tyler head sculpt")


class BindReference:
    def __init__(self, obj, rig):
        self.obj = obj
        obj.hide_set(False)
        bpy.context.view_layer.update()
        visible = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        self.mesh = visible.data
        self.mesh.calc_loop_triangles()
        self.triangles = list(self.mesh.loop_triangles)
        self.coordinates = [visible.matrix_world @ v.co for v in self.mesh.vertices]
        self.tree = BVHTree.FromPolygons(self.coordinates,
                                         [t.vertices for t in self.triangles],
                                         all_triangles=True)
        self.bones = rig.pose.bones

    def projection(self, point):
        hit, _, index, _ = self.tree.find_nearest(point)
        tri = self.triangles[index]
        vertices = tri.vertices
        factors = barycentric_transform(hit, *(self.coordinates[i] for i in vertices),
                                        Vector((1,0,0)), Vector((0,1,0)), Vector((0,0,1)))
        return tri, factors

    def skin(self, point):
        tri, factors = self.projection(point)
        weights = {}
        for index, factor in zip(tri.vertices, factors, strict=True):
            for group in self.obj.data.vertices[index].groups:
                name = self.obj.vertex_groups[group.group].name
                if name in self.bones:
                    weights[name] = weights.get(name, 0) + factor*group.weight
        strongest = sorted(((k,v) for k,v in weights.items() if v > .0001),
                           key=lambda item: -item[1])[:4] or [("head", 1)]
        scale = sum(w for _,w in strongest)
        return [(name,w/scale) for name,w in strongest]

    def uv(self, point):
        tri, factors = self.projection(point)
        atlas = self.mesh.uv_layers.active.data
        return sum((atlas[loop].uv*weight for loop,weight in zip(tri.loops,factors,strict=True)),
                   Vector((0,0)))


def smoothstep(low, high, value):
    t = min(1, max(0, (value-low)/(high-low)))
    return t*t*(3-2*t)


def dress_clearance(point):
    x, y, z = point
    # This fitting key applies to the standard outfit. The original proportions
    # remain available in Basis for clothing swaps and fit work.
    neck = 1-smoothstep(1.42, 1.54, z)
    waist = smoothstep(1.01, 1.08, z)
    sleeve = 1-smoothstep(.177, .254, abs(x))*(1-smoothstep(1.27, 1.40, z))
    factor = neck*waist*sleeve
    x *= 1-.105*factor
    y = -.005 + (y+.005)*(1-.27*factor)
    return Vector((x,y,z))


def outfit_coverage(point):
    x, _, z = point
    side = abs(x)
    legs = .585 < z < .995 and side < .230
    waist = .97 < z < 1.255 and side < .185
    chest = 1.245 < z < 1.495 and (side < .181 or z > 1.337)
    shoulders = 1.484 < z < 1.545 and side > .079
    return legs or waist or chest or shoulders


def sample_portrait(path):
    portrait = bpy.data.images.load(str(path), check_existing=False)
    width, height = portrait.size
    pixels = list(portrait.pixels)
    # Corresponding visible landmarks on the front reference and sculpt.
    heights = [(1.50,390),(1.57,377),(1.604,351),(1.622,329),(1.642,303),
               (1.669,263),(1.700,222),(1.725,193),(1.752,154),(1.805,92)]
    bare = Vector((.44,.245,.157))

    def linear(channel):
        return channel/12.92 if channel <= .04045 else ((channel+.055)/1.055)**2.4

    def sample(point):
        x, y, z = point
        out = (1-smoothstep(.047,.072,abs(x))) * (1-smoothstep(-.112,-.076,y))
        out *= smoothstep(1.581,1.608,z)*(1-smoothstep(1.755,1.780,z))
        if out <= 0:
            return (*bare, 1)
        for (a,u),(b,v) in zip(heights, heights[1:]):
            if a <= z <= b:
                row = u+(v-u)*(z-a)/(b-a)
                break
        else:
            return (*bare,1)
        col = 169 + 1250*x
        xx, yy = col/351*width, (1-row/391)*height
        i,j = int(xx),int(yy)
        sx,sy = xx-i,yy-j
        colors = [pixels[4*(py*width+px):4*(py*width+px)+3]
                  for py in (j,j+1) for px in (i,i+1)]
        mix = [(1-sx)*(1-sy),sx*(1-sy),(1-sx)*sy,sx*sy]
        sample = Vector(tuple(linear(sum(c[k]*w for c,w in zip(colors,mix,strict=True)))
                              for k in range(3)))
        return (*bare.lerp(sample, out),1)
    return sample


def head_material():
    material = bpy.data.materials.new("Tyler | portrait skin")
    material.use_nodes = True
    nodes = material.node_tree.nodes
    shader = nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = .52
    attr = nodes.new("ShaderNodeVertexColor")
    attr.layer_name = "Portrait"
    material.node_tree.links.new(attr.outputs["Color"], shader.inputs["Base Color"])
    return material


def bind(mesh, ref, rig, name, *, portrait=None, fit=False):
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = rig
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.matrix_basis = Matrix.Identity(4)
    armature = obj.modifiers.new("Tyler shared skeleton", "ARMATURE")
    armature.object = rig
    mesh.materials.append(head_material() if portrait else ref.obj.data.materials[0])
    groups = {bone.name: obj.vertex_groups.new(name=bone.name) for bone in rig.pose.bones}
    pose_delta = {bone.name: bone.matrix @ bone.bone.matrix_local.inverted()
                  for bone in rig.pose.bones}
    inverse_world = rig.matrix_world.inverted()
    atlas = mesh.uv_layers.new(name="Skin")
    posed = [v.co.copy() for v in mesh.vertices]
    if portrait:
        vertex_color = mesh.color_attributes.new(name="Portrait", type="FLOAT_COLOR", domain="POINT")
        for color, point in zip(vertex_color.data, posed, strict=True):
            color.color = portrait(point)
    uv = [ref.uv(point) for point in posed]
    deltas = []
    coverage = obj.vertex_groups.new(name="Standard outfit coverage") if fit else None
    for loop in mesh.loops:
        atlas.data[loop.index].uv = uv[loop.vertex_index]
    for vertex, point in zip(mesh.vertices, posed, strict=True):
        weights = ref.skin(point)
        deformation = Matrix(((0,0,0,0),)*4)
        for bone,weight in weights:
            groups[bone].add([vertex.index], weight, "REPLACE")
            deformation += pose_delta[bone]*weight
        to_rest = deformation.inverted_safe() @ inverse_world
        vertex.co = to_rest @ point
        if fit:
            deltas.append(to_rest @ dress_clearance(point))
            if outfit_coverage(point):
                coverage.add([vertex.index], 1.0, "REPLACE")
    if fit:
        obj.shape_key_add(name="Basis")
        clearance = obj.shape_key_add(name="Default outfit clearance")
        for vertex, location in zip(clearance.data, deltas, strict=True):
            vertex.co = location
        clearance.value = 1
        mask = obj.modifiers.new("Standard outfit coverage", "MASK")
        mask.vertex_group = coverage.name
        mask.invert_vertex_group = True
    mesh.update()
    return obj


def engine_point(point):
    return (point.x, point.z, -point.y)


def bake_runtime(obj, node, rig_path, target):
    mesh = obj.data.copy()
    if obj.data.shape_keys:
        key = obj.data.shape_keys.key_blocks["Default outfit clearance"]
        for vertex, coordinate in zip(mesh.vertices, key.data, strict=True):
            vertex.co = coordinate.co
    mesh.update()
    mesh.calc_loop_triangles()
    skin_line = next(line for line in rig_path if line.startswith(f"skin {node} "))
    head = skin_line.split(maxsplit=4)[:4]
    raw = skin_line.split()
    count = int(raw[2])
    bind_end = 4 + count*17
    nodes = [shlex.split(line)[1] for line in rig_path if line.startswith("node ")]
    joints = {nodes[int(raw[4+i*17])]:i for i in range(count)}
    atlas = mesh.uv_layers.active.data
    matrix = obj.matrix_world
    normal_matrix = matrix.to_3x3().inverted().transposed()
    vertices = []
    weights = []
    triangles = []
    exact = {}
    coverage = obj.vertex_groups.get("Standard outfit coverage")
    for tri in mesh.loop_triangles:
        if coverage and any(any(weight.group == coverage.index for weight in mesh.vertices[i].groups)
                            for i in tri.vertices):
            continue
        indices = []
        for loop in tri.loops:
            v = mesh.vertices[mesh.loops[loop].vertex_index]
            uv = atlas[loop].uv
            key = (v.index, round(uv.x, 7), round(uv.y, 7))
            if key not in exact:
                exact[key] = len(vertices)
                position = engine_point(matrix @ v.co)
                normal = engine_point((normal_matrix @ v.normal).normalized())
                color = mesh.color_attributes.get("Portrait")
                rgb = tuple(color.data[v.index].color)[:3] if color else (1,1,1)
                data = (*position, *rgb, *normal, uv.x, 1-uv.y)
                vertices.append("vertex " + " ".join(f"{x:.9g}" for x in data))
                influence = [(joints[name], g.weight) for g in v.groups
                             if (name := obj.vertex_groups[g.group].name) in joints]
                if not influence:
                    raise ValueError(f"Vertex {v.index} has no bind weight")
                influence += [(0,0)]*(8-len(influence))
                weights.extend(f"{index} {weight:.9g}" for index,weight in influence)
            indices.append(exact[key])
        triangles.append("triangle " + " ".join(map(str,indices)))
    original = (ROOT/f"assets/character/protagonist/node_{node}.vmesh").read_text().splitlines()
    target.write_text("\n".join([*original[:4], *vertices, *triangles])+"\n")
    head[3] = str(len(vertices))
    bpy.data.meshes.remove(mesh)
    return " ".join([*head, *raw[4:bind_end], *weights])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blend", required=True, type=Path)
    parser.add_argument("--runtime", required=True, type=Path)
    parser.add_argument("--portrait", required=True, type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    rig = bpy.data.objects["ProtagonistRig"]
    bpy.context.scene.frame_set(0)
    body = bind(body_surface(rig), BindReference(bpy.data.objects["AnatomicalBase"], rig),
                rig, "Tyler Body", fit=True)
    head = bind(head_surface(), BindReference(bpy.data.objects["FaceBuilderHead"], rig),
                rig, "Tyler Head", portrait=sample_portrait(args.portrait))
    for name in ("Body", "AnatomicalBase", "FaceBuilderHead"):
        ob = bpy.data.objects[name]
        ob.hide_render = True
        ob.hide_set(True)
    bpy.context.view_layer.update()
    args.runtime.mkdir(parents=True, exist_ok=True)
    rig_path = (ROOT/"assets/character/protagonist/character.vrig").read_text().splitlines()
    for obj, node in ((body,1), (head,3)):
        baked = bake_runtime(obj, node, rig_path, args.runtime/f"node_{node}.vmesh")
        rig_path = [baked if line.startswith(f"skin {node} ") else line for line in rig_path]
    (args.runtime/"character.vrig").write_text("\n".join(rig_path)+"\n")
    for name in ("Body", "AnatomicalBase", "FaceBuilderHead"):
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    for item in list(bpy.data.objects):
        if item.name == "FaceBuilderEyes" or item.name.startswith("Eyebrow_"):
            bpy.data.objects.remove(item, do_unlink=True)
        elif item.name.startswith("Socks_"):
            item.hide_render = True
            item.hide_set(True)
    groups = {
        "Body": ("Tyler Body","Tyler Head"),
        "Hair": ("Hair","HairBase","HairLock_"),
        "Top": ("Tee",),
        "Shorts": ("Shorts","Waistband"),
        "Footwear": ("Socks_","Slide"),
        "Jewelry": ("Stud_","Necklace"),
    }
    for name, prefixes in groups.items():
        collection = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(collection)
        for item in bpy.data.objects:
            if item.type == "MESH" and any(item.name.startswith(prefix) for prefix in prefixes):
                for old in list(item.users_collection):
                    old.objects.unlink(item)
                collection.objects.link(item)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.blend), compress=True)


if __name__ == "__main__":
    main()
