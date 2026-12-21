"""Check staged shader bindings, density inputs, packed ORM and lighting presets."""

import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from finish import SURFACES

build = Path(sys.argv[1])
assets = build / "stage/assets"


def fields(path):
    return dict(
        row.split(maxsplit=1)
        for row in path.read_text().splitlines()
        if len(row.split()) > 1
    )


def texture(mat, slot, name, space):
    ref = fields(assets / "textures" / (name + ".vtex"))
    assert ref["id"] == mat[slot + "_texture"] and ref["color_space"] == space, (
        slot,
        name,
    )
    with Image.open(assets / ref["image"].strip('"')) as im:
        return np.asarray(im.convert("RGB"))


def surface(name, shader):
    mat = fields(assets / "materials" / (name + ".vmat"))
    assert mat["fragment"] == shader, (name, mat["fragment"])
    assert float(mat["normal_scale"]) > 0
    return mat


stats = {}
for key in [*SURFACES, "road", "marking"]:
    mat = surface("bcc-" + key, "vice_gpu_pbr_fs")
    color = texture(mat, "base_color", key, "srgb")
    normal = texture(mat, "normal", key + "n", "linear")
    orm = texture(mat, "orm", key + "orm", "linear")
    # The verified Poly Haven rough_linen source is 2048 wide and 2052 high.
    expected = (
        {"fabric": 2052, "jersey": 2050, "suiting": 2091}.get(key, 2048),
        2048,
        3,
    )
    assert color.shape == normal.shape == orm.shape == expected, key
    assert np.ptp(orm[..., 1]) > 8 and np.ptp(normal[..., 0]) > 8
    if key in ("road", "marking"):
        assert np.ptp(orm[..., 0]) > 16
        if key == "road":
            asphalt = normal, orm
        else:
            assert np.array_equal(asphalt[0], normal)
            assert np.array_equal(asphalt[1][..., 0], orm[..., 0])
            assert not np.array_equal(asphalt[1][..., 1], orm[..., 1])
    stats[key] = dict(
        texels=list(orm.shape[:2]),
        roughness_p05_median_p95=(
            np.percentile(orm[..., 1], [5, 50, 95]) * float(mat["roughness"]) / 255
        )
        .round(3)
        .tolist(),
    )
paint = surface("paint", "vice_automotive_fs")
assert float(paint["emissive_intensity"]) == 0
coat = texture(paint, "emissive", "m3-coat", "linear")
assert np.all(coat[:1024, :1024, :2] == [255, 21]) and np.any(coat[..., 0] == 0)
assert np.ptp(texture(paint, "normal", "m3-detail", "linear")[..., 0]) > 32
orm = texture(paint, "orm", "m3-orm", "linear")
assert np.percentile(orm[:1024, :1024, 1], 50) > 60
assert np.any(orm[..., 1] > 180) and np.any(orm[..., 1] < 25)
for key in (
    "centre-body",
    "face-skin",
    "centre-shorts",
    "centre-waistband",
    "centre-indigo",
):
    skin = key in ("centre-body", "face-skin")
    mat = surface(key, "vice_skin_fs" if skin else "vice_surface_fs")
    tex = "epidermis" if skin else "weave"
    assert np.ptp(texture(mat, "orm", tex + "-orm", "linear")[..., 1]) > 20
    if key != "face-skin":
        assert np.ptp(texture(mat, "normal", tex + "-normal", "linear")[..., 0]) > 20
world = (assets / "worlds/first_block.vworld").read_text().splitlines()
assert sum(" reflection_probe " in line for line in world) == 18
assert not any(
    " light point " in line and " rigid_box dynamic " in line for line in world
)
(build / "materials.json").write_text(json.dumps(stats, indent=2) + "\n")
print(
    f"Verified {len(stats)} scanned and derived surfaces, automotive coat, actor materials and 18 probes"
)
