"""Check the final baked-in site and retail collision strips against the new walk-in geometry."""

from pathlib import Path
import json, sys
import numpy as np


def limits(file):
    points = np.array(
        [
            list(map(float, row.split()[1:4]))
            for row in file.read_text().splitlines()
            if row.startswith("vertex ")
        ]
    )
    assert len(points) > 0 and len(points) % 8 == 0
    points = points[:, [0, 2, 1]] * [1, -1, 1]
    boxes = points.reshape(-1, 8, 3)
    return boxes.min(axis=1), boxes.max(axis=1)


def check(root):
    directory = root / "stage/assets/meshes"
    files = sorted(directory.glob("site-collision-*.vmesh")) + sorted(
        directory.glob("retail-collision-*.vmesh")
    )
    assert len(files) > 4 and len(list(directory.glob("retail-collision-*.vmesh"))) == 4
    bounds = [limits(f) for f in files]
    lo, hi = [np.concatenate(parts) for parts in zip(*bounds)]
    spaces = [
        r
        for r in json.loads((root / "tenants.json").read_text())["fronts"]
        if r.get("detail") == "crossings"
    ]
    assert len(spaces) == 20
    for r in spaces:
        start, end = np.array(r["start"]), np.array(r["end"])
        t = (end - start) / np.linalg.norm(end - start)
        normal = np.array([-t[1], t[0], 0])
        gate = (start + end) / 2 + t * r["entry"][0]
        if "portal" in r:
            gate = np.array(r["portal"])
            normal = np.array([*r["approach"], 0])
        near = gate - normal * 1.44
        far = gate + normal * 4.9
        lower = np.minimum(near, far) + [-0.31, -0.31, 0.21]
        upper = np.maximum(near, far) + [0.31, 0.31, 1.84]
        hits = ((lo < upper) & (hi > lower)).all(axis=1)
        if hits.any():
            raise ValueError((r["name"], r["run"], lo[hits], hi[hits]))
    return {
        "segments": len(spaces),
        "collision_meshes": len(files),
        "boxes": len(lo),
        "approach_m": 1.44,
        "depth_m": 4.9,
        "width_m": 0.62,
    }


if __name__ == "__main__":
    root = Path(sys.argv[1])
    result = check(root)
    (root / "crossings.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result)
