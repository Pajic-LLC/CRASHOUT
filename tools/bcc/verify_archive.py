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
