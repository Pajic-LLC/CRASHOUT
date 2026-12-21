"""Run in Blender. Check display models independently of materials and the scene."""

import sys
from pathlib import Path
from math import isfinite
from collections import Counter
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from kit import Batch
from merchandise import Display


def inspect(kind, args, limits):
    a = Batch(kind)

    def p(x, y, z):
        return x, -y, z

    def b(k, x, y, z, w, d, h, r=0):
        a.box(k, p(x, y, z), (w, d, h), r)

    def tube(k, s, e, r, rr=None, n=9):
        a.tube(k, p(*s), p(*e), r, n, rr)

    getattr(Display(a, p, b, tube), kind)(0, 0, 0, *args)
    points = list(map(Vector, a.v))
    assert points and len(a.f) == len(a.mat) and (kind == "flacon" or a.smooth)
    assert all(
        isfinite(v) and abs(v) < limit for q in points for v, limit in zip(q, limits)
    ), (kind, args, [max(abs(v) for v in axis) for axis in zip(*points)])
    edges = Counter()
    volume = 0
    for face in a.f:
        edges.update(zip(face, face[1:] + face[:1]))
        origin = points[face[0]]
        for i in range(1, len(face) - 1):
            volume += origin.dot(points[face[i]].cross(points[face[i + 1]])) / 6
    assert all(count == 1 and edges[j, i] == 1 for (i, j), count in edges.items())
    assert volume > 0, (kind, args, volume)
    return tuple(tuple(v) for v in points)


for sport in (True, False):
    lasts = {
        inspect("shoe", ("carbon", sport, 0, True, i), (0.16, 0.08, 0.24))
        for i in range(5)
    }
    assert len(lasts) >= 4
bags = {inspect("handbag", ("camel", i), (0.2, 0.09, 0.415)) for i in range(3)}
assert len(bags) == 3
inspect("folded", ("denim", 2), (0.2, 0.23, 0.04))
inspect("garment", ("blush", 0.9, 3), (0.1005, 0.565 / 2, 1))
for brand in ("JO MALONE", "CHANEL", "ACQUA DI PARMA"):
    inspect("flacon", ("carbon", brand, 0.173), (0.06, 0.06, 0.235))
print("Checked closed, consistently oriented display components and shelf envelopes")
