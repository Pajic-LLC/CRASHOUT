"""Check VICE receiver-ray reuse on the fixed 1080p Brickell route, separately from FPS."""
import argparse
import csv
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys

from native_compare import digest, identity


DOCS = Path(__file__).resolve().parents[1] / 'docs'
TAPE = DOCS / 'brickell-profiles/drive-final/inputs.txt'
ANCHOR = DOCS / 'world-lighting/screen/frames.csv'
FRAMES, WARMUP, STRIDE = 18, 12, 120
MODES = {'default': None, 'trace': 'trace', 'reuse': '1'}


def rows(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def check_route(data, profile):
    """Two bad runs can agree with each other. Also match the recorded route."""
    anchor = rows(ANCHOR)
    if len(data) != FRAMES or len(anchor) != FRAMES:
        raise ValueError('Expected 18 fixed route checkpoints')
    for ref, row in zip(anchor, data):
        for key in ('frame', 'world_ticks', 'camera_sky', 'ray_instances', 'shadow_ray', 'gi_active'):
            if ref[key] != row[key]:
                raise ValueError(f"Route mismatch at frame {ref['frame']}: {key}")
        if row['presentation_profile'] != profile:
            raise ValueError('Capture profile changed')
        for axis in ('x', 'y', 'z', 'qx', 'qy', 'qz', 'qw'):
            key = 'camera_' + axis
            if not math.isclose(float(ref[key]), float(row[key]), rel_tol=0, abs_tol=1e-5):
                raise ValueError(f"Camera mismatch at frame {ref['frame']}: {key}")


def visual_summary(report):
    frames = report['frames']
    if report['size'] != [1920, 1080] or [f['index'] for f in frames] != list(range(FRAMES)):
        raise ValueError('Expected ordered 1080p route comparison')
    if any(frame['display']['edge_count'] <= 0 for frame in frames):
        raise ValueError('Blank or featureless reference display')
    result = {}
    for layer in ('raw', 'resolved', 'display'):
        values = [f[layer] for f in frames]
        result[layer] = dict(changed_pixels=sum(v['changed_pixels'] for v in values),
                             peak=max(v['peak'] for v in values),
                             worst_rmse=max(v['rgb_rmse'] for v in values),
                             worst_change_error=max(v['change_error'] for v in values[1:]))
    return result


COUNTER = re.compile(r'VICE_WORLD_RAY_COUNTERS frame=(\d+) eligible=(\d+) traced=(\d+) reused=(\d+)')


def read_counters(log):
    records = []
    for line in log.splitlines():
        if 'VICE_WORLD_RAY_COUNTERS' not in line:
            continue
        match = COUNTER.search(line)
        if not match:
            raise ValueError('Unrecognized VICE ray counter format')
        frame, eligible, traced, reused = map(int, match.groups())
        if traced + reused != eligible or (records and frame != records[-1][0] + 1):
            raise ValueError('Missing, duplicated or inconsistent ray counters')
        records.append((frame, eligible, traced, reused))
    return records


def ray_summary(control, candidate):
    """Only count measured, paired diffuse rays. Never infer hits from timings."""
    a, b = read_counters(control), read_counters(candidate)
    if not a and not b:
        return dict(status='unavailable')
    if len(a) != len(b) or len(a) not in (WARMUP + FRAMES - 1, WARMUP + FRAMES):
        raise ValueError('Incomplete matched counter traces')
    if any(left[:2] != right[:2] or left[3] for left, right in zip(a, b)):
        raise ValueError('Counter frame, eligible workload or forced-trace mismatch')
    # Diagnostic readback trails execution by one submission.
    window = b[WARMUP:WARMUP + FRAMES - 1]
    eligible = sum(r[1] for r in window)
    reused = sum(r[3] for r in window)
    return dict(status='reduced' if reused else 'no_reduction', frames=len(window),
                first_frame=window[0][0], last_frame=window[-1][0],
                control_traced=eligible, candidate_traced=eligible-reused, reused=reused)


def capture(args, dest, mode, diagnostic=False):
    dest.mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith('VICE_')}
    env.update(VICE_GAMEPLAY_LINEAR='1', VICE_GAMEPLAY_RENDER_PROFILE=args.profile)
    if MODES[mode]:
        env['VICE_WORLD_RAY_REUSE'] = MODES[mode]
    if diagnostic:
        env['VICE_WORLD_RAY_COUNTERS'] = '1'
    log = dest / 'capture.log'
    stage = args.player.resolve().parent
    with log.open('w') as stream:
        subprocess.run([args.capture, stage / 'vice.runtime.viceproj', stage / 'content', dest,
                        '1920', '1080', str(WARMUP), str(FRAMES), '0', '1', '0',
                        '--gameplay', TAPE, str(STRIDE), *(['--timing-only'] if diagnostic else [])],
                       env=env, check=True,
                       stdout=stream, stderr=subprocess.STDOUT)
    text = log.read_text()
    if 'VICE gameplay capture contract: 2' not in text:
        raise ValueError('Missing gameplay capture contract')
    trace = dest / 'frames.csv'
    check_route(rows(trace), args.profile)
    return text


def run(args):
    result = dict(fingerprints=identity(args.player), profile=args.profile, requested_modes=MODES,
                  capture=digest(args.capture), comparator=digest(args.comparator),
                  tape=digest(TAPE), warmup=WARMUP, stride=STRIDE, frames=FRAMES,
                  display_hashes={}, comparisons={})
    args.output.mkdir(parents=True, exist_ok=False)
    for mode in MODES:
        folder = args.output / mode
        capture(args, folder, mode)
        hashes = [digest(folder / f'{i}-display.ppm') for i in range(FRAMES)]
        if len(set(hashes)) == 1:
            raise ValueError(f'Frozen display through day and night: {mode}')
        result['display_hashes'][mode] = hashes
    for mode in ('default', 'trace'):
        proc = subprocess.run([sys.executable, args.comparator, args.output / mode,
                               args.output / 'reuse', '--reference-profile', args.profile,
                               '--profile', args.profile], check=True, stdout=subprocess.PIPE)
        report = json.loads(proc.stdout)
        (args.output / f'{mode}-vs-reuse.json').write_text(
            json.dumps(report, indent=2, allow_nan=False) + '\n')
        result['comparisons'][mode] = visual_summary(report)
    logs = [capture(args, args.output / (label + '-counters'), label, diagnostic=True)
            for label in ('trace', 'reuse')]
    result['diffuse_rays'] = ray_summary(*logs)
    if identity(args.player) != result['fingerprints']:
        raise ValueError('Staged content changed during capture')
    result['rgb_identical'] = all(v['changed_pixels'] == 0
                                  for pair in result['comparisons'].values() for v in pair.values())
    text = json.dumps(result, indent=2, allow_nan=False)
    (args.output / 'summary.json').write_text(text + '\n')
    print(json.dumps({k: result[k] for k in ('comparisons', 'diffuse_rays', 'rgb_identical')},
                     indent=2))
    return result['rgb_identical'] and result['diffuse_rays']['status'] == 'reduced'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('player', 'capture', 'comparator', 'output'):
        parser.add_argument(arg, type=Path)
    parser.add_argument('--profile', choices=('standard', 'interleaved', 'quarter'),
                        default='interleaved')
    sys.exit(0 if run(parser.parse_args()) else 2)
