"""Metal gameplay readbacks. No camera override on the walk or arrival."""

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


views = {
    "southsign": ((64.4, 1.68, 32.5), (54.95, 3.08, 43.63), 64),
    "varv": ((7.593, 1.66, -42.47), (4.7, 2.12, -47.97), 67),
    "courtfront": ((69, 1.68, 28.3), (54.45, 3.01, 43.63), 57),
    "king": ((78.6, 1.7, 51.6), (66, 2.6, 53.25), 60),
    "drive": ((63, 1.7, 29.45), (48, 2.62, 43), 61),
    "wings": ((22, 1.68, 31), (25, 2.3, 47.3), 65),
    "lobster": ((159, 12.36, -42.93), (163, 12.82, -48.12), 68),
    "ice": ((167.69, 12.33, -43.39), (167, 12.4, -48.2), 58),
    "cosmetics": ((102, 7.11, -33.13), (100, 7.3, -28.68), 66),
    "bags": ((41.17, 1.68, -42.22), (41, 2, -48), 60),
    "kit": ((16, 1.68, -33.53), (15, 2, -28), 68),
    "lobby": ((164.19, 1.69, 25.11), (167, 2.19, 40.21), 65),
    "reception": ((161.72, 1.69, 33.51), (166.9, 2, 41), 64),
    "plaza": ((190.3, 1.78, 41.2), (183.45, 3.1, 36.48), 61),
    "screen": ((169, 1.66, 17.9), (173, 9.8, 33.1), 70),
    "pools": ((5, 232, 165), (49, 139, 84), 67),
    "coffee": ((172.63, 12.35, -31.04), (172.96, 11.94, -35.74), 67),
    "veil": ((198, 8.2, 14.9), (177, 13.31, 35.52), 74),
    "fromabove": ((133.24, 12.38, -38.34), (172, 7.4, -38.27), 56),
    "garden": ((152, 7.044, -37.21), (176.8, 7.9, -38.28), 61),
    "palms": ((148.14, 12.36, -31.13), (166, 7.86, -39.3), 64),
    "ribbon": ((153.7, 12.37, -45.8), (136, 17.3, -36.3), 71),
    "terracedining": ((126.1, 1.62, 21.32), (111.8, 1.59, 28.99), 61),
    "sushi": ((124.88, 1.62, 31.6), (111.6, 1.4, 33.51), 67),
    "paint": ((74.5, 1.19, 11.43), (78.34, 0.79, 14.71), 44),
    "driver": ((74.01, 1.44, 10.93), (74.18, 1.41, 13.47), 33),
    "paving": ((69.83, 0.61, 8.46), (77.7, 0.33, 13.28), 48),
    "reflect": ((80.74, 1.37, 18.36), (78.29, 0.71, 14.47), 45),
    "turn": ((112.1, 1.69, -43.31), (119.7, 2.7, -51.6), 63),
    "court": ((154.2, 7.04, -30.5), (168.1, 8.21, -47), 69),
    "oculus": ((256.1, 199, -58.5), (314, 113, -191), 55),
    "tailor": ((52.54, 1.69, -43.07), (58.1, 2.09, -48.5), 63),
    "atrium": ((132.45, 7, -31.08), (109, 10.2, -43.3), 71),
    "north": ((118.6, 1.74, -113), (120, 7, -151), 66),
    "westinside": ((61.7, 1.69, -43), (43.4, 3.08, -46), 61),
    "terrace": ((112.21, 8.4, -91), (121, 13, -117), 62),
    "signal": ((75.2, 1.76, 18.8), (76, 8, -20), 60),
    "crossing": ((75.65, 1.8, -8.1), (76.6, 8.9, -28), 68),
    "west": ((71.2, 1.66, -38.55), (49, 3, -38.55), 58),
    "seventh": ((91.7, 1.78, -89.6), (112, 7.8, -89.8), 61),
    "gallery": ((70.35, 6.99, -31.3), (49, 8.44, -39), 60),
    "hotel": ((74, 78, 40), (123, 95, -4), 68),
    "aerial": ((-139, 237, 248), (65, 54, -56), 54),
    "east": ((72, 1.76, -12), (88.6, 2.1, -18), 56),
    "room": ((71, 1.7, -51), (64, 1.85, -54), 51),
}
# The local controller follows sustained strafe input and needs a
# compensating turn at the west stairs. Preserve the base-game tapes.
follow = (Path(build["manifest_path"]).parent / "game/on_foot_follow.hpp").is_file()
views.update(
    {
        "menswear": ((5, 1.66, -48.94), (4.4, 1.5, -53.22), 73),
        "aritzia": ((118.4, 1.68, -166.1), (120, 2.15, -172.1), 68),
        "jacobs": ((31.43, 1.63, -49.44), (30.1, 1.48, -53.67), 73),
        "lounge": ((118.6, 1.62, -172.32), (115.3, 1.52, -176.2), 76),
        "machines": ((4.65, 7.12, -30.9), (5.12, 7.25, -26.9), 68),
        "tumiinside": ((40.5, 1.68, -49.8), (39.4, 1.5, -53.5), 71),
        "uppercafe": ((143.0, 12.33, -34.1), (144, 12.42, -28.5), 62),
        "newcourt": ((37.43, 1.68, 39.62), (32.7, 2.1, 47.81), 62),
    }
)
for name in sys.argv[4:]:
    env = dict(
        os.environ,
        VICE_GAMEPLAY_RENDER_PROFILE="standard",
        VICE_GAMEPLAY_RESIDENCY="dense",
    )
    view = name.split("-")[0]
    night = "night" in name
    tape = dest / (name + ".input")
    key = 44 if night else 43
    frames = 6
    stride = 12
    events = f"0 key {key} 1\n1 key {key} 0\n"
    env.pop("VICE_REFERENCE_FIXED_CAMERA", None)
    if view not in views and view not in (
        "arrival",
        "enter",
        "luluwalk",
        "henrywalk",
        "gait",
        "plazawalk",
        "dinner",
        "walk",
        "promenade",
        "arcade",
        "stairs",
        "ride",
    ):
        raise ValueError(f"Unknown capture view {view}")
    if view in views:
        env["VICE_REFERENCE_FIXED_CAMERA"] = camera(*views[view])
    if view == "henrywalk":
        events += "2 key 38 1\n3 key 5 1\n864 key 38 0\n"
        for i in range(6):
            t = 866 + 9 * i
            events += f"{t} key 32 1\n{t+2} key 32 0\n"
        events += (
            "926 key 38 1\n1340 key 16 1\n1400 key 16 0\n1549 key 38 0\n1550 key 5 0\n"
        )
        frames, stride = 25, 70
    if view == "luluwalk":
        events += "2 key 38 1\n3 key 5 1\n543 key 38 0\n"
        for i in range(6):
            t = 545 + 9 * i
            events += f"{t} key 33 1\n{t+2} key 33 0\n"
        events += "605 key 38 1\n1090 key 38 0\n1091 key 5 0\n"
        frames, stride = 25, 48
    if view == "enter":
        events += "2 key 38 1\n3 key 5 1\n1653 key 38 0\n"
        for start, code in [(1655, 33), (2790, 32)]:
            for i in range(6):
                t = start + 9 * i
                events += f"{t} key {code} 1\n{t+2} key {code} 0\n"
        events += (
            "1715 key 38 1\n2740 key 38 0\n2850 key 38 1\n3186 key 38 0\n3187 key 5 0\n"
        )
        frames, stride = 35, 96
    if view == "gait":
        events += "2 key 38 1\n330 key 38 0\n"
        frames, stride = 32, 10
    if view == "plazawalk":
        # Reach the lot from Eighth on foot, then face the restaurant tower.
        events += "2 key 38 1\n3 key 5 1\n116 key 38 0\n"
        for start, turn, stop in [(140, 33, 1340), (1380, 33, 2240), (2280, 33, 2590)]:
            for i in range(6):
                tick = start + 9 * i
                events += f"{tick} key {turn} 1\n{tick+2} key {turn} 0\n"
            events += f"{start+60} key 38 1\n{stop} key 38 0\n"
        events += "2612 key 5 0\n"
        frames = 28
        stride = 96
    if view == "dinner":
        # Clear the parked vehicle, turn east on 8th, then turn south
        # through the gap on the restaurant's north elevation.
        events += "2 key 38 1\n3 key 5 1\n116 key 38 0\n"
        for start in (140, 1720):
            for i in range(6):
                tick = start + 9 * i
                events += f"{tick} key 32 1\n{tick+2} key 32 0\n"
            events += (
                "200 key 38 1\n1698 key 38 0\n"
                if start == 140
                else "1780 key 38 1\n2530 key 38 0\n2531 key 5 0\n"
            )
        frames = 28
        stride = 96
    if view == "walk":
        events += "2 key 38 1\n3 key 5 1\n1250 key 38 0\n1251 key 5 0\n"
        frames = 60
        stride = 22
    if view == "promenade" and follow:
        events += "2 key 38 1\n3 key 5 1\n1653 key 38 0\n"
        for start, keycode in ((1655, 32), (3163, 33)):
            for i in range(6):
                tick = start + 9 * i
                events += f"{tick} key {keycode} 1\n{tick+2} key {keycode} 0\n"
            events += (
                "1715 key 38 1\n3104 key 38 0\n"
                if start == 1655
                else "3222 key 38 1\n5870 key 38 0\n5871 key 5 0\n"
            )
        frames = 60
        stride = 100
    elif view == "promenade":
        events += "2 key 38 1\n3 key 5 1\n1653 key 38 0\n"
        for start, keycode in ((1655, 32), (3096, 33)):
            for i in range(6):
                tick = start + 9 * i
                events += f"{tick} key {keycode} 1\n{tick+2} key {keycode} 0\n"
            events += (
                "1715 key 38 1\n3037 key 38 0\n"
                if start == 1655
                else "3155 key 38 1\n5630 key 38 0\n5631 key 5 0\n"
            )
        frames = 240
        stride = 24
    if view in ("arcade", "stairs", "ride"):
        events += "2 key 38 1\n3 key 5 1\n1653 key 38 0\n"
        for i in range(6):
            tick = 1655 + i * 9
            events += f"{tick} key 33 1\n{tick+2} key 33 0\n"
        if view in ("stairs", "ride"):
            if follow:
                events += "1715 key 38 1\n2180 key 38 0\n2285 key 16 1\n2467 key 16 0\n2490 key 32 1\n2492 key 32 0\n2500 key 32 1\n2502 key 32 0\n2510 key 32 1\n2512 key 32 0\n2550 key 38 1\n3070 key 38 0\n3071 key 5 0\n"
            else:
                events += "1715 key 38 1\n2180 key 38 0\n2285 key 16 1\n2441 key 16 0\n2542 key 38 1\n3062 key 38 0\n3063 key 5 0\n"
            frames = 48
            stride = 68
            if view == "ride":
                # Approach the ascending lane, release all controls, then enter West 221.
                events = (
                    events[: events.index("2550 key")]
                    + "2550 key 16 1\n2594 key 16 0\n2604 key 38 1\n2724 key 38 0\n2725 key 5 0\n"
                )
                events += "5350 key 5 1\n5351 key 38 1\n5436 key 38 0\n"
                for j in range(5):
                    tick = 5485 + j * 9
                    events += f"{tick} key 33 1\n{tick+2} key 33 0\n"
                events += "5545 key 38 1\n6050 key 38 0\n6051 key 5 0\n"
                frames, stride = 53, 120
        else:
            events += "1715 key 38 1\n2590 key 38 0\n2591 key 5 0\n"
            frames = 120
            stride = 23
    # Turns and linear moves are composed independently. Preserve order on equal ticks.
    ordered = sorted(events.splitlines(), key=lambda row: int(row.split()[0]))
    tape.write_text("\n".join(ordered) + "\n")
    with tempfile.TemporaryDirectory(dir=dest) as td, (dest / (name + ".log")).open(
        "w"
    ) as log:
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
                str(frames),
                "0",
                "1",
                "0",
                "--gameplay",
                tape,
                str(stride),
            ],
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
            check=True,
        )
        shutil.copyfile(scratch / "frames.csv", dest / (name + ".csv"))
        from residency import check_residency

        with (scratch / "frames.csv").open() as trace:
            check_residency(csv.DictReader(trace), build)
        for i in (
            range(frames)
            if view
            in (
                "walk",
                "arcade",
                "stairs",
                "ride",
                "promenade",
                "plazawalk",
                "enter",
                "luluwalk",
                "henrywalk",
                "gait",
            )
            else [frames - 1]
        ):
            im = Image.open(scratch / f"{i}-display.ppm")
            path = dest / (
                name
                + (
                    f"-{i:02d}"
                    if view
                    in (
                        "walk",
                        "arcade",
                        "stairs",
                        "ride",
                        "promenade",
                        "plazawalk",
                        "enter",
                        "luluwalk",
                        "henrywalk",
                        "gait",
                    )
                    else ""
                )
                + ".png"
            )
            im.save(path, compress_level=2)
            if i == frames - 1:
                im.resize((960, 540)).save(dest / (name + ".jpg"), quality=91)
    print(name, flush=True)
