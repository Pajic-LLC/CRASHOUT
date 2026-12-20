"""Read gameplay telemetry independently of the scene authoring pipeline."""

import csv, sys, json
from pathlib import Path
from PIL import Image

folder = Path(sys.argv[1])


def rows(name):
    with (folder / (name + ".csv")).open() as src:
        records = list(csv.DictReader(src))
    for idx, r in enumerate(records):
        if int(r["frame"]) != idx or r["presentation_profile"] != "standard":
            raise ValueError(name)
    return records


summary = {}
for name, expected in [
    ("plazawalk", 28),
    ("arrival", 6),
    ("arrival-night", 6),
    ("arcade", 120),
    ("stairs", 48),
    ("dinner", 28),
    ("promenade", 240),
]:
    data = rows(name)
    if name == "promenade":
        # The follow-camera route samples 100 simulation steps per frame.
        # Also accept the original 24-step tape, checking the full duration.
        if data and int(data[0]["world_ticks"]) == 833333:
            expected, duration = 60, 50_000_000
        else:
            duration = 48_000_000
        if not data or abs(int(data[-1]["world_ticks"]) - duration) > 1:
            raise ValueError("Incomplete promenade replay")
    if len(data) != expected:
        raise ValueError(name)

    def xyz(r):
        return [float(r[k]) for k in ("camera_x", "camera_y", "camera_z")]

    start, last = xyz(data[0]), xyz(data[-1])
    selected = folder / (
        name
        + (f"-{expected-1:02d}" if expected > 6 and name != "dinner" else "")
        + ".png"
    )
    with Image.open(selected) as image:
        if image.size != (1920, 1080):
            raise ValueError(selected)
        image.verify()
    if name == "promenade":
        if not (
            start[2] > 15
            and 113 < last[0] < 123
            and last[2] < -115
            and 1 < last[1] < 2.2
        ):
            raise ValueError("East route did not reach the north palm court")
    elif name == "plazawalk":
        # A clear view from the intersection does not prove access to the lot.
        if not (
            73 < start[0] < 76
            and 15 < start[2] < 19
            and 37 < last[0] < 43
            and 36 < last[2] < 40
            and 1.35 < last[1] < 1.65
            and any(33 < xyz(r)[0] < 38 and 22 < xyz(r)[2] < 28 for r in data)
        ):
            raise ValueError("Did not enter the Eighth Street parking court")
    elif name == "dinner":
        # The view must cross from outside to the inner side of the glass
        # in the entry bay. Earlier samples must have passed the terrace.
        if not (
            start[0] < 77
            and 123.2 < last[0] < 126.7
            and 30.2 < last[2] < 36.8
            and any(123.1 < xyz(r)[0] < 126.9 and 24 < xyz(r)[2] < 28.8 for r in data)
        ):
            raise ValueError("Gekkō entrance route obstructed")
    elif expected > 6 and not (start[2] > 15 and last[2] < -35 and last[0] < 55):
        raise ValueError("Route failed " + name)
    # The two level-one walks finish on the shared concourse slab.
    # Check eye height as well as plan position to catch buried feet.
    if name in ("promenade", "arcade") and abs(last[1] - 1.526) > 0.015:
        raise ValueError("Player did not reach the finished gallery floor")
    if name == "stairs" and last[1] < 6.6:
        raise ValueError("Did not reach upper gallery height")
    summary[name] = dict(
        frames=len(data),
        start_camera_m=start,
        last_camera_m=last,
        sky=data[-1]["camera_sky"],
    )
if summary["arrival"]["sky"] == summary["arrival-night"]["sky"]:
    raise ValueError("Sky did not change")
(folder / "routes.json").write_text(json.dumps(summary, indent=2) + "\n")
print("Routes and profiles passed")
