"""Read back the twenty crossing spaces with VICE reference capture. Pass build JSON, executable, output directory, tenants JSON and optional shot indices."""

import os, sys, json, subprocess, math, tempfile, shutil, csv
from pathlib import Path
from PIL import Image
from scipy.spatial.transform import Rotation
import numpy as np

build, exe, dest = map(Path, sys.argv[1:4])
dest.mkdir(exist_ok=True)
build = json.loads(build.read_text())
build = build.get("data", build)


def camera(eye, at, fov):
    forward = np.subtract(at, eye)
    forward = forward / np.linalg.norm(forward)
    side = np.cross(forward, (0, 1, 0))
    side /= np.linalg.norm(side)
    rot = Rotation.from_matrix(
        np.array([side, np.cross(side, forward), -forward]).T
    ).as_quat()
    return " ".join(map(str, [*eye, *rot, fov, 0.05, 850]))


tenants = json.loads(Path(sys.argv[4]).read_text())["fronts"]
rooms = [r for r in tenants if r.get("detail") == "crossings"]
assert len(rooms) == 20
shots = {}


def world(a, h):
    return [float(a[0]), float(a[2]) + h, float(-a[1])]


for i, r in enumerate(rooms):
    a, b = np.array(r["start"]), np.array(r["end"])
    width = np.linalg.norm(b - a)
    t = (b - a) / width
    n = np.array([-t[1], t[0], 0])
    door = (a + b) / 2 + t * r["entry"][0]
    view = (
        world(door + n * 1.11 + t * 0.72, 1.63),
        world(door + n * 5.6 - t * 0.75, 1.46),
        71,
    )
    if i == 12:
        view = ((60.9, 7.05, -19.5), (60, 6.99, -9), 65)
    if i == 16:
        view = ((90.2, 7.08, -9.48), (93, 7.07, -5), 68)
    shots[f"room{i:02d}"] = view
    if i in (0, 3, 8, 10, 15, 18, 19):
        shots[f"front{i:02d}"] = (
            world(door - n * 4.7 - t * 1.15, 1.64),
            world(door + n * 1.7, 2.03),
            69,
        )
if len(sys.argv) > 5:
    shots = {k: shots[k] for k in sys.argv[5:]}
hold = 7
poses = dest / "tour.poses"
poses.write_text("".join((camera(*view) + "\n") * hold for view in shots.values()))
env = dict(
    os.environ,
    VICE_REFERENCE_CAMERA_LIST=str(poses.resolve()),
    VICE_GAMEPLAY_RENDER_PROFILE="standard",
)
env.pop("VICE_REFERENCE_FIXED_CAMERA", None)
tape = dest / "tour.input"
tape.write_text("0 key 43 1\n1 key 43 0\n")
with tempfile.TemporaryDirectory(dir=dest) as td, (dest / "tour.log").open("w") as log:
    scratch = Path(td)
    subprocess.run(
        [
            exe,
            build["runtime_manifest"],
            build["runtime_content_root"],
            td,
            "1920",
            "1080",
            "5",
            str(hold * len(shots)),
            "0",
            "1",
            "0",
            "--gameplay",
            tape,
            "1",
        ],
        env=env,
        stdout=log,
        stderr=subprocess.STDOUT,
        check=True,
    )
    shutil.copyfile(scratch / "frames.csv", dest / "tour.csv")
    with (dest / "tour.csv").open() as f:
        frames = list(csv.DictReader(f))
    assert len(frames) == hold * len(shots)
    for j, (key, view) in enumerate(shots.items()):
        index = (j + 1) * hold - 1
        row = frames[index]
        eye = [float(row["camera_" + v]) for v in "xyz"]
        assert np.allclose(eye, view[0], rtol=0, atol=0.002), (key, eye, view)
        with Image.open(scratch / f"{index}-display.ppm") as im:
            im.save(dest / f"{key}.png", compress_level=2)
            im.resize((800, 450)).save(dest / f"{key}.jpg", quality=92)
        print(key, flush=True)
