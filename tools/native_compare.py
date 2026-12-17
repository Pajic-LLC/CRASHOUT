"""Run an A/B/B/A native cadence comparison with shared project content."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def identity(player):
    """Keep cooked engine kernels separate from game assets and modules."""
    player = player.resolve(strict=True)
    root = player.parent
    assets = hashlib.sha256()
    kernels = hashlib.sha256()
    for name in ('vice.runtime.viceproj', 'content', 'modules'):
        base = root / name
        if not base.exists():
            raise ValueError(f'Missing staged game component {name}')
        for item in sorted(base.rglob('*')) if base.is_dir() else [base]:
            if item.is_file():
                relative = item.relative_to(root)
                target = kernels if 'runtime-shaders' in relative.parts else assets
                target.update(relative.as_posix().encode() + b'\0' + bytes.fromhex(digest(item)))
    return dict(player=digest(player), assets=assets.hexdigest(), shaders=kernels.hexdigest())


def compare(args):
    players = {'A': args.baseline, 'B': args.candidate}
    fingerprints = {label: identity(player) for label, player in players.items()}
    if fingerprints['A']['assets'] != fingerprints['B']['assets']:
        raise ValueError('Staged game content or modules differ')
    modes = {'A': None, 'B': None}
    if args.world_ray_reuse:
        if fingerprints['A'] != fingerprints['B']:
            raise ValueError('World ray A/B requires identical players, shaders and game content')
        modes = {'A': 'trace' if args.world_ray_reuse == 'trace' else None, 'B': '1'}
    args.output.mkdir(parents=True, exist_ok=False)
    result = dict(fingerprints=fingerprints, profile=args.profile, runs=[],
                  requested_world_ray_reuse=modes, complete=False)
    for index, label in enumerate('ABBA', 1):
        folder = args.output / f'{index}-{label}'
        # Never include diagnostic readback, old hit-radiance reuse or other overrides.
        env = {k: v for k, v in os.environ.items() if not k.startswith('VICE_')}
        if modes[label]:
            env['VICE_WORLD_RAY_REUSE'] = modes[label]
        subprocess.run([sys.executable, Path(__file__).with_name('native_cadence.py'),
                        players[label], folder, '--profile', args.profile,
                        '--samples', str(args.samples), '--warmup', str(args.warmup)],
                       env=env, check=True)
        run = json.loads((folder / 'summary.json').read_text())
        if index > 1 and run['first_frame'] != result['runs'][0]['first_frame']:
            raise ValueError('Mismatched native sampling windows')
        result['runs'].append(dict(build=label, **run))
        result['complete'] = index == 4
        (args.output / 'comparison.json').write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--profile', choices=('standard', 'interleaved', 'quarter'), default='standard')
    parser.add_argument('--samples', type=int, default=120)
    parser.add_argument('--warmup', type=int, default=0, help='Native frames excluded at startup')
    parser.add_argument('--world-ray-reuse', choices=('default', 'trace'),
                        help='Use the same player twice. A is this control, B requests ray reuse.')
    compare(parser.parse_args())
