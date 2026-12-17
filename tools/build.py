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

from brickell import add_district

ROOT = Path(__file__).resolve().parent.parent

def command(vice, *args):
    result = subprocess.run([str(vice), *map(str, args)], capture_output=True, text=True, timeout=900)
    if result.returncode:
        raise RuntimeError(result.stdout + '\n' + result.stderr)
    return json.loads(result.stdout)['data']

def build(vice, smoke=False, initial_phase=0, *, brickell_bundle=None, tyler=None, wear=("hair","studs"), m3=None, cache_root=None):
    if smoke and brickell_bundle:
        raise ValueError("The vehicle regression requires the original First Block World")
    manifest = json.loads((ROOT / 'build-inputs.json').read_text())
    inputs = {}
    for name in manifest['files']:
        path = ROOT / name
        if path.is_symlink() or not path.is_file() or '..' in Path(name).parts:
            raise ValueError(f'Invalid build input: {name}')
        inputs[name] = path.read_bytes()
    if brickell_bundle:
        add_district(inputs, brickell_bundle)
    if tyler:
        import centre
        centre.install(inputs, tyler, wear)
    if m3:
        import m3_preview
        m3_preview.install(inputs, m3)
    lock = (ROOT / 'vice.lock.json').read_bytes()
    # CMake module builds record absolute SDK source paths. Never share their
    # build tree across engine installations, even at the same locked revision.
    digest = hashlib.sha256(lock + str(vice.resolve()).encode() +
                            json.dumps([smoke, initial_phase]).encode() + Path(__file__).read_bytes())
    for name, content in sorted(inputs.items()):
        digest.update(name.encode() + b'\0' + content)
    if sys.platform == 'darwin':
        cache = Path.home() / 'Library/Caches'
    elif os.name == 'nt':
        cache = Path(os.environ['LOCALAPPDATA'])
    else:
        cache = Path(os.environ.get('XDG_CACHE_HOME', Path.home() / '.cache'))
    stage = (cache_root or cache / 'Pajic/CRASHOUT') / digest.hexdigest() / 'project'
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
    p.add_argument('--brickell-bundle', type=Path, help='Play the composed Hialeah arcade district')
    p.add_argument('--presentation', type=Path,
                   help='Release gate settings with engine, capture, baseline, review and output paths')
    p.add_argument('--tyler', type=Path, help='Cook directory from centre_tyler.py')
    p.add_argument('--wear', nargs='*', choices=['hair','studs','shirt'], default=['hair','studs'])
    p.add_argument('--m3', type=Path, help='Noncommercial preview only, supplied GLB')
    p.add_argument('--cache-root', type=Path)
    a = p.parse_args()
    if (a.m3 or a.tyler) and (not a.brickell_bundle or a.presentation or a.smoke):
        p.error('Scene preview requires a Brickell bundle and a non-release build')
    if a.presentation and (not a.brickell_bundle or a.smoke):
        p.error('Presentation requires the composed Brickell bundle')
    if a.presentation:
        from presentation import release
        settings = json.loads(a.presentation.read_text())
        expected = ('engine','capture','baseline','review','output')
        if set(settings) != set(expected):
            p.error('Presentation settings require engine, capture, baseline, review and output')
        paths = {key:(a.presentation.resolve().parent / value).resolve()
                 for key,value in settings.items()}
        result = build(a.vice.resolve(), brickell_bundle=a.brickell_bundle)
        release(result,a.brickell_bundle,paths['capture'],paths['engine'],paths['baseline'],
                paths['review'],paths['output'])
        result['presentation'] = 'approved'
    else:
        result = build(a.vice.resolve(),a.smoke,brickell_bundle=a.brickell_bundle,tyler=a.tyler,wear=a.wear,m3=a.m3,cache_root=a.cache_root)
    print(json.dumps(result,indent=2))
