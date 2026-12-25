#!/usr/bin/env python3
"""Fetch and build exactly the game's locked VICE revision, outside the game."""
import argparse
import json
import os
import re
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
ENGINE_URL = 'https://github.com/Pajic-LLC/VICE.git'
SHA = re.compile(r'[0-9a-f]{40}')


ENGINE_VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
def verify_validated_channel(lock, channel):
    """Only the exact approved SHA and optional matching release version may promote."""
    schema = channel.get("version") if isinstance(channel, dict) else None
    if type(schema) is not int or schema not in (1, 2):
        raise ValueError("Expected VICE validated channel version 1 or 2")
    approved = channel.get("revision")
    if not isinstance(approved, str) or re.fullmatch(r"[0-9a-f]{40}", approved) is None:
        raise ValueError("VICE validated channel does not contain an approved exact SHA")
    if lock.get("revision") != approved:
        raise ValueError(f"VICE lock drift: {lock.get('revision')} does not match {approved}")
    if schema == 1 and ("engine_version" in lock or "engine_version" in channel):
        raise ValueError("Legacy VICE channel cannot validate a versioned engine lock")
    if schema == 2:
        version = channel.get("engine_version")
        if not isinstance(version, str) or ENGINE_VERSION.fullmatch(version) is None:
            raise ValueError("VICE v2 channel requires a canonical X.Y.Z engine version")
        if lock.get("engine_version") != version:
            raise ValueError(f"VICE engine version drift: expected {version}")
    return approved



def strict_json(contents):
    def ordered(pairs):
        data = {}
        for key, value in pairs:
            if key in data:
                raise ValueError("Duplicate VICE lock/channel field")
            data[key] = value
        return data
    def nonfinite(_):
        raise ValueError("Nonfinite VICE lock/channel field")
    return json.loads(contents, object_pairs_hook=ordered, parse_constant=nonfinite)

def read_lock(path):
    lock = strict_json(path.read_text(encoding='utf-8'))
    if not isinstance(lock, dict) or type(lock.get('version')) is not int or lock.get('version') != 1 or lock.get('repository') != ENGINE_URL:
        raise ValueError('Expected version 1 lock for the official Pajic-LLC/VICE repository')
    if any(not isinstance(lock.get(key), str) or SHA.fullmatch(lock[key]) is None
           for key in ('revision', 'baseline')):
        raise ValueError('VICE revision and baseline must be full lowercase commit SHAs')
    version = lock.get('engine_version')
    if 'engine_version' in lock and (not isinstance(version, str) or ENGINE_VERSION.fullmatch(version) is None):
        raise ValueError('VICE engine_version must be canonical X.Y.Z')
    return lock


def confirm_publication(lock, checkout):
    subprocess.run(['git', '-C', checkout, 'fetch', '--no-tags', 'origin',
                    '+refs/heads/main:refs/remotes/origin/main'], check=True)
    head = subprocess.check_output(['git', '-C', checkout, 'rev-parse',
                                    'refs/remotes/origin/main'], text=True).strip()
    if subprocess.run(['git', '-C', checkout, 'merge-base', '--is-ancestor',
                       lock['revision'], head]).returncode:
        raise RuntimeError(f"Locked VICE {lock['revision']} is not published on VICE main ({head})")
    return head


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--directory',type=Path,required=True,help='Dedicated dependency directory outside this repository')
    parser.add_argument('--jobs',type=int,default=4)
    parser.add_argument('--dxc',type=Path,help='DXC executable for textured material cooking')
    parser.add_argument('--metal-shader-converter',type=Path,help='Apple Metal Shader Converter executable (macOS)')
    parser.add_argument('--verify-published', action='store_true',
                        help='Verify the pin is on VICE main without checking out or building the engine')
    parser.add_argument('--expect-engine-version', help='Exact approved engine release version X.Y.Z')
    parser.add_argument('--verify-validated', action='store_true',
                        help='Verify the lock matches the version and exact SHA of the validated stable channel; no build')
    a=parser.parse_args()
    directory=a.directory.resolve()
    if directory == ROOT or ROOT in directory.parents:
        parser.error('Use a dependency directory outside the CRASHOUT repository')
    lock = read_lock(ROOT/'vice.lock.json')
    if a.expect_engine_version is not None:
        if ENGINE_VERSION.fullmatch(a.expect_engine_version) is None:
            parser.error('Expected version must be canonical X.Y.Z')
        if lock.get('engine_version') != a.expect_engine_version:
            parser.error(f"VICE engine version drift: locked {lock.get('engine_version')}, expected {a.expect_engine_version}")
    directory.mkdir(parents=True,exist_ok=True)
    source=directory/'VICE'; build=directory/'build'
    def run(*args):subprocess.run(list(map(str,args)),check=True)
    if not source.exists():
        flags = ('--filter=blob:none', '--single-branch', '--branch', 'main') if (a.verify_published or a.verify_validated) else ()
        run('git','clone','--no-checkout',*flags,lock['repository'],source)
    else:
        if not (a.verify_published or a.verify_validated):
            dirty=subprocess.check_output(['git','-C',str(source),'status','--porcelain'],text=True)
            if dirty.strip():raise RuntimeError('Dependency checkout has local edits; refusing to replace them')
        remote=subprocess.check_output(['git','-C',str(source),'remote','get-url','origin'],text=True).strip()
        if remote != lock['repository']:raise RuntimeError('Dependency origin differs from lock')
    if a.verify_published or a.verify_validated:
        head = confirm_publication(lock, source)
        from engine_shader_sync import verify_versioned
        shader_sync = verify_versioned(ROOT, source)
        result = {'revision': lock['revision'], 'vice_main': head, 'stock_shader_sync': shader_sync['status']}
        if a.verify_validated:
            channel = strict_json(subprocess.check_output(
                ['git', '-C', source, 'show', f'{head}:release/validated-engine.json'], text=True))
            verify_validated_channel(lock, channel)
            if 'engine_version' in channel:
                result['engine_version'] = channel['engine_version']
        print(json.dumps(result))
        raise SystemExit(0)
    if subprocess.run(['git','-C',source,'cat-file','-e',lock['revision']+'^{commit}'],
                      stderr=subprocess.DEVNULL).returncode:
        run('git','-C',source,'fetch','origin',lock['revision'])
    run('git','-c','core.autocrlf=false','-C',source,'checkout','--detach',lock['revision'])
    actual=subprocess.check_output(['git','-C',str(source),'rev-parse','HEAD'],text=True).strip()
    if actual!=lock['revision']:raise RuntimeError('Engine revision mismatch')
    from engine_shader_sync import verify_versioned
    verify_versioned(ROOT, source)
    shader_flags=[]
    if a.dxc:shader_flags.append('-DVICE_DXC_EXECUTABLE='+str(a.dxc.resolve()))
    if a.metal_shader_converter:shader_flags.append('-DVICE_METAL_SHADER_CONVERTER_EXECUTABLE='+str(a.metal_shader_converter.resolve()))
    run('cmake','-S',source,'-B',build,'-DCMAKE_BUILD_TYPE=Release','-DVICE_BUILD_TESTS=OFF','-DVICE_BUILD_EDITOR=OFF','-DVICE_BUILD_LAB=OFF','-DVICE_BUILD_TOOLS=ON','-DVICE_BUILD_PLAYER=ON',*shader_flags)
    run('cmake','--build',build,'--config','Release','--parallel',max(1,a.jobs))
    suffix='.exe' if os.name=='nt' else ''
    candidates=[build/'tools/vice_cli/Release'/('vice'+suffix),build/'tools/vice_cli'/('vice'+suffix)]
    print(next(p for p in candidates if p.is_file()))
