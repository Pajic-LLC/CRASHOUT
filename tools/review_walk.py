"""Capture Tyler's walk from normal CRASHOUT input, camera and physics."""
import argparse
import csv
import json
from pathlib import Path
import subprocess

W, Q = 38, 32
FPS = 15
TICKS_PER_FRAME = 120 // FPS
DURATION = 11


def route():
    rows = [(16, f"key {W} 1")]
    for tick in (634, 674, 714, 754):
        rows.extend(((tick, f"key {Q} 1"), (tick+1, f"key {Q} 0")))
    rows.append((1252, f"key {W} 0"))
    return "".join(f"{tick} {event}\n" for tick, event in rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", required=True, type=Path)
    parser.add_argument("--capture", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    build = json.loads(args.build.read_text())
    if build["project_id"] != "c9000000-0000-4000-8000-000000002329":
        raise ValueError("The route expects the composed Brickell arcade project")
    frames_dir = args.output / "frames"
    frames_dir.mkdir(parents=True, exist_ok=False)
    tape = args.output / "walk.input"
    tape.write_text(route())
    if args.preview:
        width, height, frames, stride = 960, 540, DURATION, 120
    else:
        width, height, frames, stride = 1280, 720, FPS*DURATION, TICKS_PER_FRAME
    subprocess.run([args.capture, build["runtime_manifest"], build["runtime_content_root"],
                    frames_dir, str(width), str(height), "16", str(frames), "0", "1", "0",
                    "--gameplay", tape, str(stride)], check=True)
    with (frames_dir/"frames.csv").open() as metrics:
        rows = list(csv.DictReader(metrics))
    first, last = rows[0], rows[-1]
    traveled = float(first["camera_z"]) - float(last["camera_z"])
    if len(rows) != frames or traveled < 8:
        raise RuntimeError(f"Traversal fell short: {len(rows)} frames and {traveled:.2f} m along the gallery")
    print(f"Captured {len(rows)} frames. Camera advanced {traveled:.2f} m along the gallery.")


if __name__ == "__main__":
    main()
