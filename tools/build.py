#!/usr/bin/env python3
"""Stage immutable source inputs outside cloud-synced authoring directories."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent

def command(vice, *args):
    result = subprocess.run([str(vice), *map(str, args)], capture_output=True, text=True, timeout=300)
    if result.returncode:
        raise RuntimeError(result.stdout + '\n' + result.stderr)
    return json.loads(result.stdout)['data']

def stage_path(fingerprint):
    override = os.environ.get('CRASHOUT_STAGE_ROOT')
    if override is not None:
        cache = Path(override)
        if not cache.is_absolute():
            raise ValueError('CRASHOUT_STAGE_ROOT must be an absolute scratch directory')
        cache = cache.resolve()
        if cache == ROOT or ROOT in cache.parents:
            raise ValueError('CRASHOUT_STAGE_ROOT must be outside the source repository')
        return cache / fingerprint / 'project'
    if sys.platform == 'darwin':
        cache = Path.home() / 'Library/Caches'
    elif os.name == 'nt':
        cache = Path(os.environ['LOCALAPPDATA'])
    else:
        cache = Path(os.environ.get('XDG_CACHE_HOME', Path.home() / '.cache'))
    return cache / 'Pajic/CRASHOUT' / fingerprint / 'project'


def build(vice, smoke=False, initial_phase=0):
    manifest = json.loads((ROOT / 'build-inputs.json').read_text())
    inputs = {}
    for name in manifest['files']:
        path = ROOT / name
        if path.is_symlink() or not path.is_file() or '..' in Path(name).parts:
            raise ValueError(f'Invalid build input: {name}')
        inputs[name] = path.read_bytes()
    lock = (ROOT / 'vice.lock.json').read_bytes()
    # CMake module builds record absolute SDK source paths. Never share their
    # build tree across engine installations, even at the same locked revision.
    digest = hashlib.sha256(lock + str(vice.resolve()).encode() +
                            json.dumps([smoke, initial_phase]).encode() + Path(__file__).read_bytes())
    for name, content in sorted(inputs.items()):
        digest.update(name.encode() + b'\0' + content)
    stage = stage_path(digest.hexdigest())
    stage.mkdir(parents=True, exist_ok=True)
    for name, content in inputs.items():
        dest = stage / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(content)
    if smoke:
        world = stage / 'assets/worlds/first_block.vworld'
        source = world.read_text()
        # Game-owned test driver flag. Native play defaults to human input.
        source = source.replace('vice-world-source 1\n', '''vice-world-source 1
component c9000000-0000-4000-8000-000000000fa0 1 "SessionState" fields 8 1 integer "launch_count" 2 integer "phase" 3 bool "smoke_mode" 4 integer "health" 5 integer "interactions" 6 id "cause_history" 7 id "cause_id" 8 integer "cause_sequence"
''', 1)
        source = source.replace('entity c9000000-0000-4000-8000-000000000005 none', 'entity c9000000-0000-4000-8000-000000000005 none state c9000000-0000-4000-8000-000000000fa0 1 8 1 integer 0 2 integer 0 3 bool 1 4 integer 0 5 integer 0 6 id c9000000-0000-4000-8000-000000000005 7 id c9000000-0000-4000-8000-000000000005 8 integer 0')
        source = source.replace('2 integer 0 3 bool 1', f'2 integer {initial_phase} 3 bool 1', 1)
        world.write_text(source)
    return command(vice, 'project', 'build', stage / 'crashout.viceproj')

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--vice', type=Path, required=True)
    p.add_argument('--smoke', action='store_true')
    a = p.parse_args()
    print(json.dumps(build(a.vice.resolve(), a.smoke), indent=2))
