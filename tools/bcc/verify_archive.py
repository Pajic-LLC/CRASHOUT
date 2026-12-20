"""Reload the handoff in a clean Blender process and compare the packed inputs."""

import bpy, sys, json, hashlib
from pathlib import Path

root = Path(sys.argv[-1])
d = bpy.data
checks = json.loads((root / "checks.json").read_text())
assert len(d.libraries) == 0
for n in ("README.md", "credits.md", "checks.json", "tenants.json", "survey.json"):
    assert d.texts.get(n)
for path in (root / "maps").iterdir():
    if path.suffix.lower() not in (".png", ".jpg", ".hdr"):
        continue
    im = d.images.get(path.name)
    assert im and im.packed_file, path
    assert (
        hashlib.sha256(im.packed_file.data).digest()
        == hashlib.sha256(path.read_bytes()).digest()
    ), path
    assert min(im.size) > 0, path
for im in d.images:
    if im.source == "FILE":
        assert im.packed_file, im.name
assert sum(o.name.startswith("Retail |") for o in d.objects) == checks["fronts"]
print(
    "Packed images",
    sum(im.packed_file is not None for im in d.images),
    "Retail assemblies",
    checks["fronts"],
    "Room panoramas",
    len(checks["rooms"]),
)

# Trace each pane at eye height from the terrace. Check the saved geometry,
# including any separately batched returns that can reseal the new opening.
from mathutils import Vector

scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()
for bay in range(24):
    u = (bay + 0.5) * 1.5
    eye = Vector((94.97 + u * 0.99947 - 0.03255, -29.63 + u * 0.03255 + 0.99947, 1.53))
    hit, pt, n, idx, ob, _ = scene.ray_cast(
        deps, eye, Vector((0.03255, -0.99947, 0)), distance=1.6
    )
    if bay in (19, 20):
        assert not hit, (bay, ob)
    else:
        assert hit and ob.name.startswith("Gekkō |"), (bay, ob)
        assert ob.data.materials[ob.data.polygons[idx].material_index].name.endswith(
            "• vitrine"
        ), bay
print("SLS Lux north facade verified at 22 panes and two clear entry bays")
