"""Build a separate private Charger project from a staged Brickell City Centre source tree."""

import os
import shutil
import sys
from pathlib import Path

from brickell import FIRST_BLOCK, ident
from charger_preview import install

base, dest, engine = map(Path, sys.argv[1:4])
root = Path(__file__).resolve().parents[1]
if dest.resolve() == base.resolve() or (dest.exists() and not (dest / ".charger-stage").exists()):
    raise ValueError("Use a fresh staging directory")
if not dest.exists():
    dest.mkdir()
    (dest / ".charger-stage").touch()
    for folder in ("assets", "game"):
        shutil.copytree(
            base / folder, dest / folder, ignore=shutil.ignore_patterns("m3-*", "m3_preview.hpp", "*.pyc")
        )
    shutil.copyfile(base / "crashout.viceproj", dest / "crashout.viceproj")
for shader in ("vice_surface_v3.hlsl", "vice_gpu_pbr_surface.hlsl"):
    shutil.copyfile(engine / "assets/shaders" / shader, dest / "assets/shaders" / shader)
rows = (base / FIRST_BLOCK).read_text().splitlines()
retired = {
    ident(i) for i in [*range(8790, 8796), *range(8800, 8809), *range(52179, 52186), *range(52200, 52209)]
}
rows = [r for r in rows if len(r.split()) < 2 or r.split()[1] not in retired]
# Place the Charger beside the same pedestrian start and keep all existing scene bindings.
for i, r in enumerate(rows):
    tokens = r.split()
    if not r.startswith("entity "):
        continue
    if tokens[1] in (ident(2), ident(620)):
        tokens[3] = str(float(tokens[3]) - 2.02)
        rows[i] = " ".join(tokens)
inputs = {
    FIRST_BLOCK: ("\n".join(rows) + "\n").encode(),
    "assets/materials/paint.vmat": (root / "assets/materials/paint.vmat").read_bytes(),
}
install(inputs, os.environ["CRASHOUT_HELLCAT_LIBRARY"])
for k, v in inputs.items():
    path = dest / k
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_bytes() != v:
        path.write_bytes(v)
for f in ("arcade_audio.hpp", "driving_dynamics.hpp", "game.cpp", "gameplay_controls.hpp"):
    body = (root / "game" / f).read_text()
    if f == "game.cpp":
        body = (
            body.replace("CRASHOUT First Block:", "CRASHOUT Brickell City Centre:")
            + '\nextern "C" VICE_GAME_MODULE_EXPORT void vice_enable_local_first_person_v1() {}\n'
        )
    if f == "gameplay_controls.hpp":
        data = (
            (base / "game" / f)
            .read_text()
            .split("// Noncombat controls")[0]
            .replace("#define CRASHOUT_M3_WHEELS 1", "")
        )
        body = data + body
    (dest / "game" / f).write_text(body)
eye = (base / "game/ego_camera.hpp").read_text().replace(".32075f,.365f,-.145f", ".355f,.477f,.045f")
eye = eye.replace("active_lens.near_plane=near_plane;", "active_lens.near_plane=cabin?.115f:near_plane;")
(dest / "game/ego_camera.hpp").write_text(eye)
proj = (base / "crashout.viceproj").read_text().splitlines()
proj[3] = (
    'game_name "CRASHOUT | Brickell City Centre | Charger | VICE 2844dd3f | E enter   L lights   C view   1 day   2 night"'
)
(dest / "crashout.viceproj").write_text("\n".join(proj) + "\n")
