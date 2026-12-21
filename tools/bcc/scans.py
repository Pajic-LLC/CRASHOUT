"""Resolve CC0 Poly Haven surface maps and verify them before the Blender pass."""

import json, hashlib, subprocess, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

dest = Path(sys.argv[1])
dest.mkdir(exist_ok=True, parents=True)


def fetch(url):
    return subprocess.check_output(
        [
            "curl",
            "-fsSL",
            "--retry",
            "3",
            "--max-time",
            "120",
            "-A",
            "CRASHOUT-architecture/1.0",
            url,
        ]
    )


def get(name):
    data = json.loads(fetch("https://api.polyhaven.com/files/" + name))
    for kind in ("Diffuse", "nor_gl", "Rough"):
        spec = data[kind]["2k"]["jpg"]
        path = dest / f"{name}-{kind}.jpg"

        def ok(raw):
            return hashlib.md5(raw).hexdigest() == spec["md5"]

        if path.exists() and ok(path.read_bytes()):
            continue
        blob = fetch(spec["url"])
        if not ok(blob):
            raise ValueError(spec["url"])
        path.write_bytes(blob)
        print(path.name, len(blob), flush=True)


with ThreadPoolExecutor(4) as pool:
    list(
        pool.map(
            get,
            "grey_tiles granite_tile granite_tile_04 rosewood_veneer_02 marble_01 concrete_pavement_02 brushed_concrete_03 rough_linen white_stucco_02 fine_grained_wood bark_platanus wood_chips cotton_jersey poly_wool_herringbone denim_fabric leather_white white_oak_veneer terrazzo_tiles".split(),
        )
    )
