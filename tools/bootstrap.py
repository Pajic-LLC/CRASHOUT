#!/usr/bin/env python3
"""Fetch and build exactly the game's locked VICE revision, outside the game."""
import argparse
import json
import os
from pathlib import Path
import subprocess
from build import ROOT

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--directory',type=Path,required=True,help='Dedicated dependency directory outside this repository')
    parser.add_argument('--jobs',type=int,default=4)
    a=parser.parse_args()
    directory=a.directory.resolve()
    if directory == ROOT or ROOT in directory.parents:
        parser.error('Use a dependency directory outside the CRASHOUT repository')
    directory.mkdir(parents=True,exist_ok=True)
    source=directory/'VICE'; build=directory/'build'
    lock=json.loads((ROOT/'vice.lock.json').read_text())
    def run(*args):subprocess.run(list(map(str,args)),check=True)
    if not source.exists():
        run('git','clone','--no-checkout',lock['repository'],source)
    else:
        dirty=subprocess.check_output(['git','-C',str(source),'status','--porcelain'],text=True)
        if dirty.strip():raise RuntimeError('Dependency checkout has local edits; refusing to replace them')
        remote=subprocess.check_output(['git','-C',str(source),'remote','get-url','origin'],text=True).strip()
        if remote != lock['repository']:raise RuntimeError('Dependency origin differs from lock')
    run('git','-C',source,'fetch','origin',lock['revision'])
    run('git','-C',source,'checkout','--detach',lock['revision'])
    actual=subprocess.check_output(['git','-C',str(source),'rev-parse','HEAD'],text=True).strip()
    if actual!=lock['revision']:raise RuntimeError('Engine revision mismatch')
    run('cmake','-S',source,'-B',build,'-DCMAKE_BUILD_TYPE=Release','-DVICE_BUILD_TESTS=OFF','-DVICE_BUILD_EDITOR=OFF','-DVICE_BUILD_LAB=OFF','-DVICE_BUILD_TOOLS=ON','-DVICE_BUILD_PLAYER=ON')
    run('cmake','--build',build,'--config','Release','--parallel',max(1,a.jobs))
    suffix='.exe' if os.name=='nt' else ''
    candidates=[build/'tools/vice_cli/Release'/('vice'+suffix),build/'tools/vice_cli'/('vice'+suffix)]
    print(next(p for p in candidates if p.is_file()))
