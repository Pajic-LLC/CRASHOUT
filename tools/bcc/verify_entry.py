"""Check the player camera crosses a retail threshold during a continuous, unforced route."""

import csv, json, sys
from pathlib import Path


def verify(folder, plan, route="enter"):
    if route not in ("enter", "luluwalk", "henrywalk"):
        raise ValueError("Expected enter, luluwalk or henrywalk")
    events = (folder / f"{route}.input").read_text().splitlines()
    ticks = [int(row.split()[0]) for row in events]
    if not ticks or ticks != sorted(ticks):
        raise ValueError("Input events must be chronological")
    if "fixed camera" in (folder / f"{route}.log").read_text().lower():
        raise ValueError("A fixed view cannot verify entry")
    with (folder / f"{route}.csv").open() as f:
        frames = list(csv.DictReader(f))
    if len(frames) != (35 if route == "enter" else 25) or any(
        int(r["frame"]) != i for i, r in enumerate(frames)
    ):
        raise ValueError("Incomplete entry route")

    def camera(row):
        return [float(row["camera_" + axis]) for axis in "xyz"]

    if route in ("luluwalk", "henrywalk"):
        tenant, run, sign = (
            ("lululemon", "Miami W", -1)
            if route == "luluwalk"
            else ("THE HENRY", "Miami E", 1)
        )
        shop = next(
            f
            for f in json.loads(plan.read_text())["fronts"]
            if f["name"] == tenant and f["run"] == run and f["level"] == 1
        )
        xs, y0, z0 = shop["start"]
        centre = (y0 + shop["end"][1]) / 2 - sign * shop["entry"][0]
        x, h, z = camera(frames[-1])
        depth = (x - xs) * sign
        positions = [camera(row) for row in frames]
        if not (
            positions[0][2] > 15
            and any(
                abs(cx - 75) < 4 and abs(cz + centre) < 1.95 for cx, _, cz in positions
            )
            and any(
                1 < (xs - cx) * sign < 4.4 and abs(cz + centre) < shop["entry"][1]
                for cx, _, cz in positions
            )
            and 0.4 < depth < shop["modeled_depth_m"]
            and abs(z + centre) < shop["entry"][1]
            and 1.53 < h - z0 < 1.72
        ):
            raise ValueError(f"Missing street turn or {tenant} threshold crossing")
        return dict(
            start=positions[0],
            end=positions[-1],
            depth_m=round(depth, 3),
            frames=len(frames),
        )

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
    route = sys.argv[3] if len(sys.argv) > 3 else "enter"
    result = verify(folder, Path(sys.argv[2]), route)
    (
        folder
        / (
            {
                "enter": "entry.json",
                "luluwalk": "lululemon-entry.json",
                "henrywalk": "henry-entry.json",
            }[route]
        )
    ).write_text(json.dumps(result, indent=2))
    print(result)
