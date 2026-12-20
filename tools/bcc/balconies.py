"""Use each v34 facade's edge endpoints and slab elevations to set the window bays."""

from kit import *


def fit(original):
    for checkpoint, name in [
        (17, "Brickell Heights east"),
        (18, "Brickell Heights west"),
        (19, "SLS Lux"),
    ]:
        o = original[checkpoint]
        co = [o.matrix_world @ v.co for v in o.data.vertices]
        edges = []
        slabs = set()
        for face in o.data.polygons:
            material = o.data.materials[face.material_index].name
            verts = [co[j] for j in face.vertices]
            z = min(v.z for v in verts)
            if "smoked-blue" in material and abs(face.normal.z) < 0.1:
                p, q = sorted(verts, key=lambda v: v.z)[:2]
                edges.append((p, q, max(v.z for v in verts)))
            if ("ivory" in material or "porcelain" in material) and abs(
                face.normal.z
            ) < 0.2:
                slabs.add(round(z, 2))
        levels = []
        for z in sorted(slabs):
            if not levels or z - levels[-1] > 2:
                levels.append(z)
        if levels[-1] > edges[0][2]:
            levels.pop()
        levels.append(edges[0][2])
        assert 40 <= len(levels) <= 53
        a = Batch("Curtain wall | " + name)
        for p, q, top in edges:
            d = (q - p).normalized()
            normal = V((d.y, -d.x, 0))
            w = (q - p).length
            n = max(1, round(w / 2.73))
            module = w / n

            def at(u, z, v):
                xy = p + d * u + normal * v
                return (xy.x, xy.y, z)

            def strip(m, u1, u2, z1, z2, v):
                a.quad(m, at(u1, z1, v), at(u2, z1, v), at(u2, z2, v), at(u1, z2, v))

            for j in range(n):
                u = j * module
                strip("iron", u - 0.023, u + 0.023, p.z, top, 0.104)
                strip("nickel", u - 0.024, u - 0.011, p.z, top, 0.111)
                for floor, (lo, hi) in enumerate(zip(levels, levels[1:])):
                    strip(
                        "room",
                        u + 0.018,
                        u + module - 0.018,
                        lo + 0.19,
                        hi - 0.22,
                        0.069,
                    )
                    strip("flint", u, u + module, hi - 0.22, hi + 0.034, 0.091)
                    if module > 2.15:
                        pos = u + module * 0.51
                        strip(
                            "nickel",
                            pos - 0.018,
                            pos + 0.018,
                            lo + 0.17,
                            hi - 0.2,
                            0.095,
                        )
                    if floor % 4 == 1 and j % 2 == 0:
                        strip(
                            "iron",
                            u + 0.08,
                            u + module - 0.08,
                            hi - 0.195,
                            hi - 0.123,
                            0.096,
                        )
        a.finish()
