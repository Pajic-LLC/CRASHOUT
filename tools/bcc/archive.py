"""Embed the actual game room maps and both probe sets for the Blender handoff."""

import bpy, sys, hashlib, json
from pathlib import Path

root = Path(sys.argv[-1])
checks = json.loads((root / "checks.json").read_text())
maps = root / "maps"
files = [maps / n for n in checks["rooms"]] + sorted(maps.glob("*.hdr"))
assert len(files) == 46
for path in files:
    im = bpy.data.images.load(str(path))
    im.use_fake_user = True
    im.pack()
    im.filepath = "//maps/" + path.name
    if path.name in checks["rooms"]:
        assert (
            hashlib.sha256(im.packed_file.data).hexdigest()
            == checks["rooms"][path.name]
        )
for name in (
    "tenants.json",
    "checks.json",
    "survey.json",
    "Footprints.csv",
    "Context.csv",
    "Avenue.csv",
):
    text = bpy.data.texts.new(name)
    text.write((root / name).read_text())
    text.use_fake_user = True
for name in ("credits.md", "README.md"):
    text = bpy.data.texts.new(name)
    text.write((Path(__file__).parent / name).read_text())
    text.use_fake_user = True
for im in bpy.data.images:
    if im.packed_file:
        im.filepath = "//maps/" + Path(im.filepath).name
bpy.context.scene["runtime_maps"] = (
    "28 interior panoramas and 18 local probe images in Image Editor. See README.md in Text Editor for VICE export."
)
bpy.ops.wm.save_as_mainfile(filepath=str(root / "Brickell.blend"), compress=True)
