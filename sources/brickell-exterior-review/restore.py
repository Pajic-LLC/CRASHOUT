#!/usr/bin/env python3
"""Recover the exact Blender scene from this private offline Git handoff."""
import argparse, hashlib, json, os, tempfile, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent

def checked_write(dest, sources, size, sha):
    digest = hashlib.sha256()
    n = 0
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        if dest.stat().st_size == size and hashlib.sha256(dest.read_bytes()).hexdigest() == sha:
            return
        raise ValueError("Refusing to overwrite a different file: "+str(dest))
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as f:
            tmp = Path(f.name)
            for b in sources:
                digest.update(b); n += len(b); f.write(b)
        if n != size or digest.hexdigest() != sha:
            raise ValueError("Checksum mismatch: "+dest.name)
        os.link(tmp, dest)
    finally:
        if tmp: tmp.unlink(missing_ok=True)

def safe_part(root, part):
    path = (root / part["path"]).resolve()
    if root not in path.parents: raise ValueError("Unsafe part path")
    data = path.read_bytes()
    if len(data) != part["size"] or hashlib.sha256(data).hexdigest() != part["sha256"]:
        raise ValueError("Bad part: "+path.name)
    return data

def restore(ver, out):
    a = json.loads((ROOT / "manifest.json").read_text())["packages"][ver]
    z = out / ver / Path(a["name"]).name
    checked_write(z, (safe_part(ROOT,p) for p in a["parts"]), a["size"], a["sha256"])
    scene = a["scene"]
    target = z.parent / Path(scene["name"]).name
    with zipfile.ZipFile(z) as bundle:
        if bundle.testzip() is not None: raise ValueError("Damaged archive")
        with bundle.open(scene["name"]) as src:
            checked_write(target, iter(lambda:src.read(1024*1024),b""), scene["size"], scene["sha256"])
    print(f'{ver}: {target} [{scene["sha256"]}]')

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("version", nargs="?", choices=("v34","v32","v31"), default="v34")
    p.add_argument("--all", action="store_true")
    p.add_argument("--output", type=Path, default=ROOT/"restored")
    args = p.parse_args()
    try:
        for v in (("v34","v31","v32") if args.all else (args.version,)):
            restore(v, args.output)
    except (ValueError, OSError, KeyError, zipfile.BadZipFile) as e:
        p.exit(1, str(e)+"\n")
