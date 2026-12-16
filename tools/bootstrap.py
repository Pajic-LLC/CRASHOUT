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
    parser.add_argument('--dxc',type=Path,help='DXC executable for textured material cooking')
    parser.add_argument('--metal-shader-converter',type=Path,help='Apple Metal Shader Converter executable (macOS)')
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
    if subprocess.run(['git','-C',source,'cat-file','-e',lock['revision']+'^{commit}'],
                      stderr=subprocess.DEVNULL).returncode:
        run('git','-C',source,'fetch','origin',lock['revision'])
    run('git','-C',source,'checkout','--detach',lock['revision'])
    actual=subprocess.check_output(['git','-C',str(source),'rev-parse','HEAD'],text=True).strip()
    if actual!=lock['revision']:raise RuntimeError('Engine revision mismatch')
    shader_flags=[]
    if a.dxc:shader_flags.append('-DVICE_DXC_EXECUTABLE='+str(a.dxc.resolve()))
    if a.metal_shader_converter:shader_flags.append('-DVICE_METAL_SHADER_CONVERTER_EXECUTABLE='+str(a.metal_shader_converter.resolve()))
    run('cmake','-S',source,'-B',build,'-DCMAKE_BUILD_TYPE=Release','-DVICE_BUILD_TESTS=OFF','-DVICE_BUILD_EDITOR=OFF','-DVICE_BUILD_LAB=OFF','-DVICE_BUILD_TOOLS=ON','-DVICE_BUILD_PLAYER=ON',*shader_flags)
    run('cmake','--build',build,'--config','Release','--parallel',max(1,a.jobs))
    suffix='.exe' if os.name=='nt' else ''
    candidates=[build/'tools/vice_cli/Release'/('vice'+suffix),build/'tools/vice_cli'/('vice'+suffix)]
    print(next(p for p in candidates if p.is_file()))
