"""Reject reference frames missing required single-region district resources."""

import csv
import json
import re
from pathlib import Path


def required_counts(build):
    # Use the staged source world. A private vehicle overlay can add resources.
    assets = Path(build["manifest_path"]).parent / "assets"
    world = Path(build["startup_world"]).read_text()
    meshes = set(re.findall(r"\bresource render_mesh (\S+)", world))
    materials = set(re.findall(r"\bresource render_material (\S+)", world))
    textures = set()
    for path in (assets / "materials").glob("*.vmat"):
        text = path.read_text()
        key = re.search(r"^id (\S+)", text, re.M)
        if key and key[1] in materials:
            textures.update(
                re.findall(
                    r"^(?:base_color|normal|orm|emissive)_texture (\S+)", text, re.M
                )
            )
    textures.discard("00000000-0000-0000-0000-000000000000")
    if not meshes or not textures:
        raise ValueError("Could not determine Brickell render requirements")
    return len(meshes), len(textures)


def check_residency(rows, build):
    # Resource counts catch broad eviction, but cannot verify individual IDs.
    required = required_counts(build)
    count = 0
    for row in rows:
        actual = int(row["geometry_resources"]), int(row["texture_resources"])
        if any(a < b for a, b in zip(actual, required)):
            raise ValueError(
                f"Partial Brickell load at frame {row['frame']}. "
                f"Resident meshes and textures {actual}, required at least {required}. "
                "Check VICE_GAMEPLAY_RESIDENCY=dense and the engine pin."
            )
        count += 1
    if not count:
        raise ValueError("Empty Brickell frame trace")
    return count


if __name__ == "__main__":
    import sys

    build = json.loads(Path(sys.argv[1]).read_text())
    for name in sys.argv[2:]:
        with Path(name).open() as src:
            print(name, check_residency(csv.DictReader(src), build.get("data", build)))
