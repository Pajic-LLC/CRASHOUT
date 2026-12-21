"""Check the player camera crosses the TUMI threshold during a continuous, unforced route."""

import csv, json, sys
from pathlib import Path


def verify(folder, plan):
    events = (folder / "enter.input").read_text().splitlines()
    ticks = [int(row.split()[0]) for row in events]
    if not ticks or ticks != sorted(ticks):
        raise ValueError("Input events must be chronological")
    if "fixed camera" in (folder / "enter.log").read_text().lower():
        raise ValueError("A fixed view cannot verify entry")
    with (folder / "enter.csv").open() as f:
        frames = list(csv.DictReader(f))
    if len(frames) != 35 or any(int(r["frame"]) != i for i, r in enumerate(frames)):
        raise ValueError("Incomplete entry route")

    def camera(row):
        return [float(row["camera_" + axis]) for axis in "xyz"]

    shop = next(
        f for f in json.loads(plan.read_text())["fronts"] if f["name"] == "TUMI"
    )
    x0, y0, z0 = shop["start"]
    centre = (x0 + shop["end"][0]) * 0.5 + shop["entry"][0]
    x, h, z = camera(frames[-1])
    depth = -z - y0
    if not (
        0.4 < depth < shop["modeled_depth_m"]
        and abs(centre - x) < shop["entry"][1]
        and 1.55 < h - z0 < 1.72
    ):
        raise ValueError("Player camera did not pass the entrance")
    if not (
        camera(frames[0])[2] > 15
        and any(
            abs(camera(r)[0] - centre) < 2 and -47 < camera(r)[2] < -40 for r in frames
        )
    ):
        raise ValueError("Missing street or arcade approach")
    return dict(
        start=camera(frames[0]),
        end=[x, h, z],
        depth_m=round(depth, 3),
        frames=len(frames),
    )


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    result = verify(folder, Path(sys.argv[2]))
    (folder / "entry.json").write_text(json.dumps(result, indent=2))
    print(result)
