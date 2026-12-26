"""Check shop placement consistency independently of Blender's generation code."""

from pathlib import Path
from collections import Counter
from shapely.geometry import LineString, Point
from PIL import Image
import json, sys, hashlib

w = Path(sys.argv[1])
data = json.loads((w / "tenants.json").read_text())["fronts"]


def line(front):
    return LineString([front[k][:2] for k in ["start", "end"]])


def verify(front):
    seg = line(front)
    assert (
        front["start"][2]
        == front["end"][2]
        == [0, 5.42, 10.71, 15.97][front["level"] - 1]
    )
    assert seg.length > 3 and seg.is_valid
    assert front["name"] and 12 <= front["interior"] <= 19
    # Door and display lines can meet a perpendicular return within its jamb.
    for other in data:
        if front is other or front["level"] != other["level"]:
            continue
        segment = line(other)
        p = seg.intersection(segment)
        if p.is_empty:
            continue
        assert (
            p.geom_type == "Point"
            and min(p.distance(Point(q)) for q in [*seg.coords, *segment.coords]) < 0.12
        )


for front in data:
    verify(front)
anchors = [
    ("BOSS", "West N", 1),
    ("lululemon", "West S", 1),
    ("LACOSTE", "North E", 1),
    ("CHANEL", "Miami bridge", 2),
    ("M·A·C", "Seventh bridge", 2),
    ("ZARA", "East NE", 3),
]
for name, run, level in anchors:
    assert any(
        (r["name"], r["run"], r["level"]) == (name, run, level) for r in data
    ), name
hashes = {}
for i in range(28):
    path = w / "maps" / f"room{i}.png"
    with Image.open(path) as im:
        assert im.size == ((1536, 768) if i < 12 else (2048, 1024))
        im.verify()
    hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
assert len(set(hashes.values())) == 28
scene = json.loads((w / "mesh/scene.json").read_text())
keys = {row[1] for row in scene["meshes"]}
assert {
    "gallery",
    "paving",
    "basalt",
    "stone",
    "vein",
    "cement",
    "walnut",
    "showglass",
} <= keys
# Street and tower charts stay available. Deep bays use no backplates.
assert all("room" + str(i) in keys for i in range(12))
from shops import available, collider_bounds

expected = [r for r in data if available(r["run"], r["level"] - 1, r["name"])]
assert all(("entry" in r) == (r in expected) for r in data)
assert len(expected) == len(data) == 115
assert sum(r.get("detail") == "crossings" for r in expected) == 20
assert sum("portal" in r for r in expected) == 3
all_bounds = list(collider_bounds(expected))
for r in expected:
    s, e = line(r).coords
    dx, dy = (e[0] - s[0]) / line(r).length, (e[1] - s[1]) / line(r).length
    g, radius = r["entry"]
    for a in [-0.35, 0, 0.35]:
        for t in [-0.2, 0.2, 0.6, 1, 1.35, 1.65]:
            x = (s[0] + e[0]) / 2 + dx * (g + a) - dy * t
            y = (s[1] + e[1]) / 2 + dy * (g + a) + dx * t
            if "portal" in r:
                nx, ny = r["approach"]
                x, y = (
                    r["portal"][0] + nx * t - ny * a,
                    r["portal"][1] + ny * t + nx * a,
                )
            for x0, x1, y0, y1, z0, z1 in all_bounds:
                assert not (
                    x0 < x < x1
                    and y0 < y < y1
                    and z1 > r["start"][2] + 0.21
                    and z0 < r["start"][2] + 1.88
                ), (r["name"], a, t, x, y)
print("Door collision strips checked", len(expected))
summary = dict(
    fronts=len(data),
    names=len({r["name"] for r in data}),
    by_level=Counter(r["level"] for r in data),
    runtime_geometry=scene["counts"],
    rooms=hashes,
)
(w / "checks.json").write_text(json.dumps(summary, indent=2))
print("Frontage, anchor and texture checks passed", len(data), summary["by_level"])
