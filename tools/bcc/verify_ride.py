"""Verify the unforced camera trace from the avenue, up the west escalator to Unit 221."""

import csv
import json
from pathlib import Path
import sys


def verify(folder, plan):
    front = next(
        r
        for r in json.loads(plan.read_text())["fronts"]
        if (r["name"], r["run"], r["level"]) == ("Apple", "West S", 2)
    )
    tape = (folder / "ride.input").read_text().splitlines()
    held = set()
    for line in tape:
        tick, kind, key, state = line.split()
        if kind != "key" or 2725 < int(tick) < 5350:
            raise ValueError("Unexpected input during idle ride")
        if int(tick) <= 2725:
            if state == "1":
                held.add(key)
            else:
                held.discard(key)
    if held or "fixed camera" in (folder / "ride.log").read_text().lower():
        raise ValueError("Expected released controls and normal player camera")
    with (folder / "ride.csv").open() as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 53 or any(
        int(r["frame"]) != i or int(r["world_ticks"]) != 1000000 * (i + 1)
        for i, r in enumerate(rows)
    ):
        raise ValueError("Expected 53 consecutive one-second gameplay samples")
    camera = [tuple(float(r["camera_" + k]) for k in "xyz") for r in rows]
    idle = camera[23:44]
    x, y, z = camera[-1]
    mid = (front["start"][0] + front["end"][0]) / 2
    depth = z + front["start"][1]
    if not (
        camera[0][1] < 1.8
        and idle[-1][1] - idle[0][1] > 4
        and all(
            a[0] > b[0] and a[1] < b[1] and abs(a[2] - b[2]) < 0.1
            for a, b in zip(idle, idle[1:])
        )
    ):
        raise ValueError("Escalator ride failed to ascend while idle")
    if not (
        abs(mid - x) < front["entry"][1]
        and 4 < depth < front["modeled_depth_m"]
        and 1.5 < y - front["start"][2] < 1.8
        and camera[47][2] < -front["start"][1]
    ):
        raise ValueError("Camera missed the gallery door")
    return dict(
        camera_depth_m=round(depth, 3),
        idle_camera_rise_m=round(idle[-1][1] - idle[0][1], 3),
        idle_sample_seconds=len(idle) - 1,
    )


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    info = verify(folder, Path(sys.argv[2]))
    (folder / "ride.json").write_text(json.dumps(info, indent=2))
    print(info)
