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
LIGHTING_PRESETS = ('daylight', 'overcast', 'sunset', 'night', 'night-beam', 'rain', 'after-rain')


def apply_wet_street_materials(inputs):
    for material, fragment in (
        ('asphalt', 'crashout_wet_asphalt_fs'),
        ('concrete', 'crashout_wet_concrete_fs'),
        ('curb-concrete', 'crashout_wet_concrete_fs'),
        ('marking', 'crashout_wet_marking_fs'),
    ):
        path = f'assets/materials/{material}.vmat'
        directives = {'shader': 'shader "shaders/street-surfaces.hlsl"', 'fragment': f'fragment {fragment}'}
        lines = inputs[path].decode().splitlines()
        inputs[path] = ('\n'.join(directives.get(line.split(' ', 1)[0], line) for line in lines) + '\n').encode()
    for material, fragment in (
        ('palma-pavers', 'crashout_wet_arcade_pavers_fs'),
        ('precast-planter', 'crashout_wet_precast_planter_fs'),
    ):
        path = f'assets/materials/{material}.vmat'
        inputs[path] = inputs[path].replace(
            b'fragment vice_surface_fs\n', f'fragment {fragment}\n'.encode(), 1
        )


def command(vice, *args):
    result = subprocess.run([str(vice), *map(str, args)], capture_output=True, text=True, timeout=300)
    if result.returncode:
        raise RuntimeError(result.stdout + '\n' + result.stderr)
    return json.loads(result.stdout)['data']

def apply_lighting(inputs, lighting):
    if lighting == 'daylight':
        return
    if lighting not in LIGHTING_PRESETS:
        raise ValueError(f'Unknown First Block lighting preset: {lighting}')
    # VICE binds a single global environment. Retain its resource identity
    # across presets and remove baked sunny exterior reflections for this sky.
    night = lighting in ('night', 'night-beam')
    raining = lighting == 'rain'
    wet = raining or lighting == 'after-rain'
    sunset = lighting == 'sunset'
    sky = {'night-beam': 'night', 'after-rain': 'overcast', 'rain': 'overcast'}.get(lighting, lighting)
    inputs['assets/environments/summer.venv'] = inputs[f'sources/lighting/{sky}.venv']
    world = 'assets/worlds/first_block.vworld'
    lines = inputs[world].decode().splitlines()
    sun = 'entity c9000000-0000-4000-8000-000000000007 '
    daylight_probes = tuple('entity c9000000-0000-4000-8000-' + suffix
                            for suffix in ('0000000075ce ', '0000000075cf '))
    headlight_entity = 'entity c9000000-0000-4000-8000-00000000026c '
    foliage_wind_entity = 'entity c9000000-0000-4000-8000-0000000076b7 '
    directional = ' light directional .55 .68 1 .065 enabled' if night else ' light directional .89 .94 1 .14 enabled'
    for index, line in enumerate(lines):
        if line.startswith(sun):
            if sunset:
                lines[index] = inputs['sources/lighting/sunset-sun.vworld.inc'].decode().strip()
            else:
                lines[index] = line.split(' light directional ', 1)[0] + directional
        elif wet and line.startswith(daylight_probes[0]):
            lines[index] = inputs['sources/lighting/after-rain-probe.vworld.inc'].decode().strip()
        elif line.startswith(daylight_probes):
            lines[index] = line.replace(' enabled resource reflection_environment ',
                                        ' disabled resource reflection_environment ')
        elif lighting == 'night-beam' and line.startswith(headlight_entity):
            # The lamp assembly is a rigid body aligned with the car's local +Z.
            before, point = line.split(' light point ', 1)
            _, after = point.split(' enabled', 1)
            lines[index] = before + ' light spot 1 .95 .82 22 24 24 0 -.13 1 .42 enabled' + after
        elif night and line.startswith('entity c9000000-0000-4000-8000-00000000756c '):
            # Reserve a light slot for the market. The café retains two warm sources.
            lines[index] = line.removesuffix(' enabled') + ' disabled'
        elif raining and line.startswith(foliage_wind_entity):
            prefix, _, clock, rate, playing, loop = line.rsplit(' ', 5)
            lines[index] = ' '.join((prefix, '1', clock, rate, playing, loop))
    if night:
        for rig in ('night-lights', 'arcade-lights'):
            lines.extend(inputs[f'sources/lighting/{rig}.vworld.inc'].decode().splitlines())
    if raining:
        lines.extend(inputs['sources/lighting/rain.vworld.inc'].decode().splitlines())
    inputs[world] = ('\n'.join(lines) + '\n').encode()
    if wet:
        inputs['assets/environments/street-reflections-carriageway.venv'] = inputs['sources/lighting/after-rain-road.venv']
        apply_wet_street_materials(inputs)


def apply_weapon_range(inputs):
    world = 'assets/worlds/first_block.vworld'
    inputs[world] = (inputs[world].rstrip(b'\n') + b'\n' +
                     inputs['sources/weapon-range.vworld.inc'])


def build(vice, smoke=False, initial_phase=0, *, lighting='daylight', weapon_range=False):
    manifest = json.loads((ROOT / 'build-inputs.json').read_text())
    inputs = {}
    for name in manifest['files']:
        path = ROOT / name
        if path.is_symlink() or not path.is_file() or '..' in Path(name).parts:
            raise ValueError(f'Invalid build input: {name}')
        inputs[name] = path.read_bytes()
    apply_lighting(inputs, lighting)
    if weapon_range:
        apply_weapon_range(inputs)
    lock = (ROOT / 'vice.lock.json').read_bytes()
    # CMake module builds record absolute SDK source paths. Never share their
    # build tree across engine installations, even at the same locked revision.
    digest = hashlib.sha256(lock + str(vice.resolve()).encode() +
                            json.dumps([smoke, initial_phase, lighting, weapon_range]).encode() + Path(__file__).read_bytes())
    for name, content in sorted(inputs.items()):
        digest.update(name.encode() + b'\0' + content)
    if sys.platform == 'darwin':
        cache = Path.home() / 'Library/Caches'
    elif os.name == 'nt':
        cache = Path(os.environ['LOCALAPPDATA'])
    else:
        cache = Path(os.environ.get('XDG_CACHE_HOME', Path.home() / '.cache'))
    stage = cache / 'Pajic/CRASHOUT' / digest.hexdigest() / 'project'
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
    p.add_argument('--lighting', choices=LIGHTING_PRESETS, default='daylight')
    p.add_argument('--weapon-range', action='store_true')
    a = p.parse_args()
    print(json.dumps(build(a.vice.resolve(), a.smoke, lighting=a.lighting,
                           weapon_range=a.weapon_range), indent=2))
