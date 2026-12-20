"""Regression checks for a locally cooked preview, without changing First Block."""

import argparse
from pathlib import Path
import json
from brickell import FIRST_BLOCK, ident, add_district
from centre import install
import m3_preview


def verify(stage, bundle, m3):
    root = Path(__file__).resolve().parents[1]
    original = {
        key: (root / key).read_bytes()
        for key in json.loads((root / "build-inputs.json").read_text())["files"]
    }
    add_district(original, bundle)
    assert ident(2100) in original[FIRST_BLOCK].decode()
    for wear in [(), ("shirt",), ("studs", "hair"), ("hair", "studs", "shirt")]:
        data = original.copy()
        install(data, stage, wear)
        world = data[FIRST_BLOCK].decode()
        ids = [
            line.split()[1] for line in world.splitlines() if line.startswith("entity ")
        ]
        assert len(set(ids)) == len(ids)
        assert "animation " + ident(8600) in world and "physical_rig " not in world
        assert "89000000-" not in world and "e9000000-" not in world
        for part, slot in [(8655, "hair"), (8657, "studs"), (8658, "shirt")]:
            assert (ident(part) in ids) == (slot in wear)
        for part in (8650, 8651, 8652, 8653, 8654):
            assert ident(part) in ids
        assert all("resource " + ident(i) in world for i in range(8770, 8773))
    assert "game/m3_preview.hpp" not in original
    m3_preview.install(data, m3)
    for key, num, count in [("compact", 1100, 71273), ("front-assembly", 51001, 12463)]:
        mesh = data[f"assets/meshes/{key}.vmesh"].decode()
        assert "id " + ident(num) + "\n" in mesh
        assert mesh.count("\ntriangle ") == count
        assert "nan" not in mesh.lower()
    print(
        "Four outfit selections, rig replacement, material variants and both M3 meshes passed."
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for key in ("stage", "bundle", "m3"):
        p.add_argument(key, type=Path)
    args = p.parse_args()
    verify(args.stage, args.bundle, args.m3)
