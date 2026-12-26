"""Capture gameplay views of display details, entrances and the twenty crossing rooms. Pass build JSON, executable, output directory, tenants JSON and optional shot names."""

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
shots.update(
    {
        "street": ((74.86, 1.56, 16.81), (74.86, 1.96, -11), 67),
        "cole": ((45.92, 7.06, -44.71), (44.08, 7.62, -48.22), 66),
        "footwear": ((47.95, 6.82, -46.97), (48.55, 6.43, -48.65), 49),
        "lasting": ((43.4, 6.83, -52.38), (42.1, 6.89, -53.88), 54),
        "forms": ((54.06, 7.02, -45.99), (53.19, 6.73, -48.74), 55),
        "pair": ((49.87, 7.04, -43.02), (52.99, 7.55, -49.1), 61),
        "reiss": ((55.11, 7.01, -49.22), (55.89, 6.86, -53.82), 65),
        "tumi": ((40.78, 1.65, -50.17), (39.55, 1.57, -53.73), 64),
        "bag": ((25.48, 1.48, -46.68), (24.73, 1.19, -48.8), 46),
        "jacobs": ((28.35, 1.48, -51.59), (27.25, 1.506, -53.82), 59),
        "nike": ((5.46, 1.58, -25.32), (5.44, 1.32, -22.77), 66),
        "fitness": ((4.46, 1.72, -31.18), (5.1, 1.92, -27.21), 68),
        "varvatos": ((5.6, 1.53, -50.32), (3.37, 1.57, -53.47), 62),
        "edit": ((98.05, 7.01, -45.27), (95, 7.33, -48.63), 58),
        "frames": ((107.71, 7.01, -74.35), (103.92, 6.79, -74.3), 58),
        "perfume": ((74.73, 7.06, -36.97), (73.69, 6.919, -38.65), 52),
        "beauty": ((99.54, 7.04, -27.23), (96.14, 6.98, -23.62), 62),
        "scent": ((125.82, 1.48, -39.43), (127.92, 1.42, -40.51), 50),
        "glasses": ((78.27, 7.01, -36.91), (79.39, 6.92, -38.76), 49),
        "twill": ((60.38, 1.66, -16.08), (57.65, 1.56, -17.18), 59),
        "warm": ((89.69, 1.69, -16.65), (93.14, 1.45, -17.17), 65),
        "garden": ((167.7, 7.073, -37.204), (179.2, 7.9, -39.13), 58),
        "zara": ((174.23, 7.04, -35.82), (177.84, 6.81, -34.23), 56),
    }
)
shots.update(
    {
        "apple": ((45, 7.06, -33.66), (45, 7.88, -27), 69),
        "hall": ((45, 7.06, -27.19), (39, 6.91, -15), 66),
        "forum": ((58.16, 7.06, -9.59), (54.06, 7.19, -1.23), 66),
        "avenue": ((75.1, 5.66, -10.32), (63, 5.43, -13), 70),
        "street": ((71.1, 1.67, -22.3), (63, 3.94, -12), 67),
        "station": ((61.79, 1.67, -36.5), (54, 3.08, -37.34), 60),
        "gallery": ((41.5, 7.06, -31.36), (51, 7.69, -35.56), 63),
        "frameart": ((-92, 2.12, -27.8), (-92, 3.87, -36.5), 64),
        "mary": ((37, 4.1, 137), (24, 5, 161), 56),
    }
)


# West elevations. Geographic road-camera centres transformed by survey.py.
def street_camera(x, y, bearing, pitch, hfov, height=2.61):
    angle, elev = np.radians([bearing + 1.87, pitch])
    target = (x + np.sin(angle), height + np.tan(elev), -y - np.cos(angle))
    return (
        (x, height, -y),
        target,
        np.degrees(2 * np.arctan(np.tan(np.radians(hfov / 2)) * 9 / 16)),
    )


shots.update(
    {
        "corner": street_camera(69.679, -8.980, 309, 22, 82),
        "front": street_camera(72.965, 8.773, 266, 20, 90),
        "return": street_camera(63.955, -12.011, 356, 24, 86),
        "northwindow": street_camera(72.965, 8.773, 310, 15, 84),
        "sidewalk": street_camera(70.5, 0.3, 308, 18, 91, 1.65),
        "approach": street_camera(77.7, -10.1, 314, 14, 86, 1.65),
    }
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
    VICE_GAMEPLAY_RESIDENCY="dense",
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
    from residency import check_residency

    check_residency(frames, build)
    for j, (key, view) in enumerate(shots.items()):
        index = (j + 1) * hold - 1
        row = frames[index]
        eye = [float(row["camera_" + v]) for v in "xyz"]
        assert np.allclose(eye, view[0], rtol=0, atol=0.002), (key, eye, view)
        with Image.open(scratch / f"{index}-display.ppm") as im:
            im.save(dest / f"{key}.png", compress_level=2)
            im.resize((800, 450)).save(dest / f"{key}.jpg", quality=92)
        print(key, flush=True)
