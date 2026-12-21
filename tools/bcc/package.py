"""Package the tested runtime and its own reference database."""

import json, sys, shutil
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
from internal_mac import package

w, app = map(Path, sys.argv[1:])
meta = json.loads((w / "build.json").read_text())
if not meta["ok"]:
    raise RuntimeError(meta["diagnostics"])
package(meta["data"], app, dense_residency=True)
resources = app / "Contents/Resources"
shutil.copyfile(here / "credits.md", resources / "SceneCredits.md")
shutil.copyfile(w / "survey.json", resources / "survey.json")
shutil.copyfile(w / "tenants.json", resources / "tenants.json")
