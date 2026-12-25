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

from brickell import GLASS_QA_ENGINE, GLASS_QA_SHADER_SHA256, add_district, glass_qa_shader

ROOT = Path(__file__).resolve().parent.parent

def command(vice, *args):
    result = subprocess.run([str(vice), *map(str, args)], capture_output=True, text=True, timeout=900)
    if result.returncode:
        raise RuntimeError(result.stdout + '\n' + result.stderr)
    return json.loads(result.stdout)['data']

def build(vice, smoke=False, initial_phase=0, *, brickell_bundle=None, tyler=None, wear=("hair","studs"), m3=None, cache_root=None,
          glass_qa_engine=None):
    if smoke and brickell_bundle:
        raise ValueError("The vehicle regression requires the original First Block World")
    if glass_qa_engine is None:
        from engine_shader_sync import verify_built_cli
        verify_built_cli(ROOT, vice)
    manifest = json.loads((ROOT / 'build-inputs.json').read_text())
    inputs = {}
    for name in manifest['files']:
        path = ROOT / name
        if path.is_symlink() or not path.is_file() or '..' in Path(name).parts:
            raise ValueError(f'Invalid build input: {name}')
        inputs[name] = path.read_bytes()
    qa_shader = None
    qa_receipt = None
    if glass_qa_engine is not None:
        if not brickell_bundle or cache_root is None or smoke or tyler or m3:
            raise ValueError('Glass QA requires an isolated cache and plain Brickell bundle build')
        if cache_root.resolve() == ROOT or ROOT in cache_root.resolve().parents:
            raise ValueError('Glass QA cache must be outside CRASHOUT source')
        qa_shader = glass_qa_shader(glass_qa_engine, vice)
        with vice.open('rb') as stream:
            cli_sha256 = hashlib.file_digest(stream, 'sha256').hexdigest()
        district_bytes = (brickell_bundle/'district.json').read_bytes()
        review = json.loads(district_bytes).get('glass_review')
        room_count = len(review['rooms']) if review is not None else 0
        if review is not None and (room_count != 16 or review['storefront'] != 'Side A'):
            raise ValueError('Glass QA expected the 16 authored Rise panes and the Side A storefront')
        qa_receipt = dict(engine=GLASS_QA_ENGINE, shader_sha256=GLASS_QA_SHADER_SHA256,
                          cli_sha256=cli_sha256,
                          district_sha256=hashlib.sha256(district_bytes).hexdigest(),
                          room_count=room_count)
    if brickell_bundle:
        add_district(inputs, brickell_bundle, qa_shader=qa_shader)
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
    default_root = cache / 'Pajic/CRASHOUT'
    if (os.name == 'nt' and os.environ.get('GITHUB_ACTIONS') == 'true' and
            os.environ.get('RUNNER_ENVIRONMENT') == 'github-hosted'):
        # MSBuild FileTracker cannot open deep .tlog paths below LocalAppData.
        # Keep the full immutable key, shortening only the disposable CI parent.
        default_root = Path(os.environ['RUNNER_TEMP']) / 'co'
    stage = (cache_root or default_root) / digest.hexdigest() / 'project'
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
    result = command(vice, 'project', 'build', stage / 'crashout.viceproj')
    if qa_receipt is not None:
        result['glass_qa'] = qa_receipt
    return result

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
    p.add_argument('--glass-qa-engine', type=Path,
                   help='Opt-in exact window-room QA engine source; requires --brickell-bundle and --cache-root')
    a = p.parse_args()
    if (a.m3 or a.tyler) and (not a.brickell_bundle or a.presentation or a.smoke):
        p.error('Scene preview requires a Brickell bundle and a non-release build')
    if a.presentation and a.glass_qa_engine:
        p.error('The glass QA engine is not a presentation release build')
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
        result = build(a.vice.resolve(),a.smoke,brickell_bundle=a.brickell_bundle,tyler=a.tyler,wear=a.wear,m3=a.m3,cache_root=a.cache_root,
                       glass_qa_engine=a.glass_qa_engine)
    print(json.dumps(result,indent=2))
