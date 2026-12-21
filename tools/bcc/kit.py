"""Batched metre-scale Blender mesh primitives. Z is up."""

import bpy, math
from mathutils import Vector as V
from math import sin, cos, pi

palette = {}


def material(key, rgb, rough=0.48, metal=0, emit=0, trans=0):
    m = bpy.data.materials.new("BCC • " + key)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    for name, val in [
        ("Base Color", (*rgb, 1)),
        ("Roughness", rough),
        ("Metallic", metal),
        ("Emission Color", (*rgb, 1)),
        ("Emission Strength", emit),
        ("Transmission Weight", trans),
    ]:
        b.inputs[name].default_value = val
    palette[key] = m
    return m


class Batch:
    def __init__(self, name):
        self.name = name
        self.v = []
        self.f = []
        self.mat = []
        self.smooth = []

    def add(self, m, verts, faces):
        n = len(self.v)
        self.v.extend(verts)
        self.f.extend(tuple(i + n for i in face) for face in faces)
        self.mat.extend([m] * len(faces))

    def quad(self, m, *p):
        self.add(m, p, [(0, 1, 2, 3)])

    def box(self, m, p, size, angle=0):
        x, y, z = p
        dx, dy, dz = [a * 0.5 for a in size]
        c, s = cos(angle), sin(angle)
        self.add(
            m,
            [
                (x + c * a - s * b, y + s * a + c * b, z + h)
                for h in (-dz, dz)
                for a, b in [(-dx, -dy), (dx, -dy), (dx, dy), (-dx, dy)]
            ],
            [
                (3, 2, 1, 0),
                (4, 5, 6, 7),
                (0, 1, 5, 4),
                (1, 2, 6, 5),
                (2, 3, 7, 6),
                (3, 0, 4, 7),
            ],
        )

    def tube(self, m, start, end, r, n=8, r2=None):
        a, b = V(start), V(end)
        d = (b - a).normalized()
        u = d.orthogonal().normalized()
        v = d.cross(u)
        self.add(
            m,
            [
                p + rad * (cos(i * 2 * pi / n) * u + sin(i * 2 * pi / n) * v)
                for p, rad in [(a, r), (b, r if r2 is None else r2)]
                for i in range(n)
            ],
            [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
            + [tuple(reversed(range(n))), tuple(range(n, n * 2))],
        )

    def finish(self):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.v, [], self.f)
        keys = list(dict.fromkeys(self.mat))
        for key in keys:
            mesh.materials.append(palette[key])
        mesh.polygons.foreach_set("material_index", [keys.index(k) for k in self.mat])
        if self.smooth:
            smooth = bytearray(len(self.f))
            for start, count in self.smooth:
                smooth[start : start + count] = bytes([1]) * count
            mesh.polygons.foreach_set("use_smooth", list(map(bool, smooth)))
        mesh.update()
        ob = bpy.data.objects.new(self.name, mesh)
        bpy.context.scene.collection.objects.link(ob)
        return ob


def pano(scene, loc, yaw, width, samples, path):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.max_bounces = 4
    scene.cycles.use_denoising = True
    scene.render.resolution_x = width
    scene.render.resolution_y = width // 2
    scene.render.resolution_percentage = 100
    cam = bpy.data.cameras.new("Probe")
    cam.type = "PANO"
    cam.panorama_type = "EQUIRECTANGULAR"
    cam.clip_end = 900
    ob = bpy.data.objects.new("Probe", cam)
    ob.location = loc
    ob.rotation_euler = (pi / 2, 0, yaw)
    scene.collection.objects.link(ob)
    scene.camera = ob
    scene.render.image_settings.file_format = "HDR" if path.suffix == ".hdr" else "PNG"
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
