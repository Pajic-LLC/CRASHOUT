"""Isolate individual renderer contributions on the packaged scene. Run after check.py."""

from pathlib import Path
import csv, json, os, sys, subprocess
import numpy as np
from PIL import Image

build, exe, folder = map(Path, sys.argv[1:4])
view = "reflect"
results = {}


def values(directory):
    with Image.open(directory / (view + ".png")) as im:
        assert im.size == (1920, 1080)
        rgb = np.asarray(im.convert("RGB"), dtype=np.float32)
    with (directory / (view + ".csv")).open() as src:
        data = list(csv.DictReader(src))
        assert len(data) == 6 and all(
            r["presentation_profile"] == "standard" for r in data
        )
    return rgb, [
        [
            row[k]
            for k in (
                "camera_x",
                "camera_y",
                "camera_z",
                "camera_qx",
                "camera_qy",
                "camera_qz",
                "camera_qw",
                "world_ticks",
                "camera_sky",
            )
        ]
        for row in data
    ]


ref, route = values(folder)
for feature in ("local-probes", "ao", "reflections", "gi", "control"):
    out = folder / ("without-" + feature)
    subprocess.run(
        [sys.executable, Path(__file__).with_name("check.py"), build, exe, out, view],
        env=dict(
            os.environ, VICE_REFERENCE_DISABLE="" if feature == "control" else feature
        ),
        check=True,
    )
    im, poses = values(out)
    assert poses == route
    # Rounded display-referred absolute differences, not scene radiance.
    results[feature] = {}
    for name, box in [
        ("full", (0, 0, 1920, 1080)),
        ("bonnet", (1040, 572, 1390, 645)),
        ("wheel", (1120, 888, 1350, 1010)),
        ("pavement", (95, 895, 712, 1060)),
    ]:
        x, y, x1, y1 = box
        d = np.abs(im[y:y1, x:x1] - ref[y:y1, x:x1])
        results[feature][name] = dict(
            bounds=box,
            mean_channel_delta=round(float(d.mean()), 3),
            p95_channel_delta=float(np.percentile(d, 95)),
            pixels_over_4_pct=round(float((d.max(axis=-1) > 4).mean() * 100), 2),
        )
    print(feature, results[feature]["full"], flush=True)
(folder / "isolation.json").write_text(json.dumps(results, indent=2) + "\n")
