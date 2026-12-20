"""Measure native 1080p window cadence without substituting offscreen render timings."""
import argparse
import csv
import json
import math
import os
from pathlib import Path
import statistics
import subprocess
import time


def summarize(rows,profile='standard'):
    if profile not in ('standard','interleaved','quarter'):
        raise ValueError('Unsupported test profile')
    if not rows or any((r['profile'],r['width'],r['height']) != (profile,'1920','1080') for r in rows):
        raise ValueError(f'Expected uninterrupted {profile} 1920x1080 gameplay')
    first = int(rows[0]['frame'])
    if any(int(row['frame']) != first+i for i,row in enumerate(rows)):
        raise ValueError('Missing runtime frames')
    metrics = {}
    for column in ('wall_ms','sim_ms','update_ms','render_wall_ms','gpu_ms','device_bytes'):
        values = sorted(float(row[column]) for row in rows)
        if not all(math.isfinite(n) and n >= 0 for n in values):
            raise ValueError(column)
        metrics[column] = dict(median=statistics.median(values),
                               p95=values[math.ceil(.95*len(rows))-1],max=values[-1])
    elapsed = sum(float(r['wall_ms']) for r in rows)
    timing={}
    if 'fixed_ticks' in rows[0]:
        ticks=sum(int(r['fixed_ticks']) for r in rows)
        admitted=sum(float(r['clock_ms'])-float(r['discarded_ms']) for r in rows)
        if abs(ticks*1000/120-admitted)>1000/120+.001*len(rows):
            raise ValueError('Simulation diverged by more than one fixed tick')
        timing=dict(fixed_ticks=ticks,admitted_ms=admitted,
                    discarded_ms=sum(float(r['discarded_ms']) for r in rows))
    return dict(profile=profile,**timing,samples=len(rows),fps=1000*len(rows)/elapsed,
                over_60hz_budget=sum(float(r['wall_ms'])>1000/60 for r in rows),metrics=metrics)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--samples',type=int,default=120)
    parser.add_argument('--profile',choices=('standard','interleaved','quarter'),default='standard')
    args=parser.parse_args()
    if args.samples < 1: parser.error('samples must be positive')
    dest=args.output.resolve()
    dest.mkdir(parents=True,exist_ok=False)
    trace=dest/'native.csv'
    exe=args.executable.resolve()
    env=dict(os.environ,VICE_GAMEPLAY_WINDOW='1080p',VICE_GAMEPLAY_RENDER_PROFILE=args.profile,
             VICE_RUNTIME_HUD='1',VICE_RUNTIME_TRACE=str(trace))
    with (dest/'native.log').open('w') as log:
        game=subprocess.Popen([exe],cwd=exe.parent,env=env,stdout=log,stderr=subprocess.STDOUT)
        try:
            deadline=time.monotonic()+180
            while time.monotonic()<deadline and game.poll() is None:
                if trace.exists() and trace.read_bytes().count(b'\n')>args.samples: break
                time.sleep(.25)
            else:
                raise RuntimeError('Incomplete native run, inspect native.log')
        finally:
            if game.poll() is None:
                game.terminate()
                game.wait(timeout=10)
    # The trace may have a partial buffered row when the test process is stopped.
    lines=trace.read_bytes().splitlines(keepends=True)
    if not lines[-1].endswith(b'\n'): lines.pop()
    trace.write_bytes(b''.join(lines))
    with trace.open() as f: result=summarize(list(csv.DictReader(f)),args.profile)
    text=json.dumps(result,indent=2)
    (dest/'summary.json').write_text(text+'\n')
    print(text)
