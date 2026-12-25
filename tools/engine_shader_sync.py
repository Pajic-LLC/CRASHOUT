#!/usr/bin/env python3
"""Synchronize only the known stock First Block and Brickell shader snapshots to an exact VICE pin.

Preparation writes a NEW review directory, not the repository or its live lock.
A versioned consumer build/verification requires byte equality with the exact
upstream Git object. Unknown custom input shaders remain rejected by district_shader.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

OFFICIAL = "https://github.com/Pajic-LLC/VICE.git"
ROOT = Path(__file__).resolve().parents[1]
NAMES = ("vice_surface_v3.hlsl", "vice_gpu_pbr_surface.hlsl")
PROJECT_SURFACE = "assets/shaders/vice_surface_v3.hlsl"
# Exact historical upstream VICE blob b85402cb619f938cf8f62846603488af328bad1c
# independently matched to CRASHOUT main1a1d0fb; not an arbitrary local override.
LEGACY_PROJECT_SURFACE_SHA256 = "44dd7d104207fc9fae853299041f9a667e35104116f4776ea344f7daee56b5af"
HASH = re.compile(r"[0-9a-f]{64}")
REVISION = re.compile(r"[0-9a-f]{40}")
SEMVER = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")


def sha(data): return hashlib.sha256(data).hexdigest()


def need(ok, reason):
    if not ok: raise ValueError(reason)


def parse_version(version):
    need(type(version) is str and SEMVER.fullmatch(version), "Expected canonical stable X.Y.Z version")
    return tuple(map(int, version.split('.')))


def read_lock(path):
    def unique(pairs):
        out = {}
        for key, value in pairs:
            need(key not in out, "Duplicate lock field")
            out[key] = value
        return out
    def nonfinite(_):raise ValueError('Nonfinite lock field')
    lock = json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique, parse_constant=nonfinite)
    need(type(lock) is dict and type(lock.get('version')) is int and lock['version'] == 1 and
         lock.get('repository') == OFFICIAL and all(type(lock.get(k)) is str and REVISION.fullmatch(lock[k])
         for k in ('revision', 'baseline')), "Not an exact official VICE consumer lock")
    pins = lock.get('district_shaders')
    need(type(pins) is dict and set(pins) == set(NAMES), "Unexpected stock shader inventory; review additional files separately")
    for name, row in pins.items():
        need(type(row) is dict and set(row) == {'sha256','migrate_from'} and type(row['sha256']) is str and HASH.fullmatch(row['sha256']) and
             type(row['migrate_from']) is list and all(type(x) is str and HASH.fullmatch(x) for x in row['migrate_from']) and
             len(set(row['migrate_from'])) == len(row['migrate_from']), "Invalid reviewed shader digest/legacy set: " + name)
    if 'engine_version' in lock: parse_version(lock['engine_version'])
    return lock


def git(repo, *args):
    return subprocess.check_output(['git','-C',str(repo),*args], timeout=60)


def verify_origin(repo):
    need(git(repo, 'remote', 'get-url', 'origin').decode().strip() == OFFICIAL, "Shader source origin is not official VICE")


def read_exact_upstream(repo, revision):
    verify_origin(repo)
    need(type(revision) is str and REVISION.fullmatch(revision), "Expected full lowercase immutable engine SHA")
    need(git(repo,'rev-parse',revision+'^{commit}').decode().strip() == revision, "Engine commit identity mismatch")
    files = {}
    for name in NAMES:
        path='assets/shaders/'+name
        row=git(repo,'ls-tree',revision,'--',path).decode().strip()
        need(row.startswith('100644 blob ') and row.endswith('\t'+path), "Missing ordinary upstream shader: "+name)
        files[name]=git(repo,'show',revision+':'+path)
        need(0<len(files[name])<=4*1024*1024,"Unexpected upstream shader size")
    return files


def existing_copies(root,lock):
    files={}
    for name in NAMES:
        path=root/'tools'/'brickell_shaders'/name
        need(path.is_file() and not path.is_symlink(),"Stock shader is not an ordinary local file: "+name)
        files[name]=path.read_bytes()
        need(sha(files[name])==lock['district_shaders'][name]['sha256'],"Modified/unreviewed consumer stock shader: "+name)
    project = root/PROJECT_SURFACE
    need(project.is_file() and not project.is_symlink(), "Missing ordinary First Block stock surface shader")
    files[PROJECT_SURFACE]=project.read_bytes()
    expected=lock['district_shaders'][NAMES[0]]['sha256'] if 'engine_version' in lock else LEGACY_PROJECT_SURFACE_SHA256
    need(sha(files[PROJECT_SURFACE])==expected, "Modified/unreviewed First Block stock surface shader; preserve and review it separately")
    return files


def verify_versioned(root,engine):
    lock=read_lock(root/'vice.lock.json')
    if 'engine_version' not in lock:
        return {'status':'LEGACY_UNVERSIONED_LOCK_NOT_NEW_ENGINE_EVIDENCE'}
    upstream=read_exact_upstream(engine,lock['revision']); copies=existing_copies(root,lock)
    need(all(copies[n]==upstream[n] for n in NAMES) and copies[PROJECT_SURFACE]==upstream[NAMES[0]],
         "Versioned lock stock shader snapshots drift from its exact VICE source; prepare a reviewed synchronized pin")
    return {'status':'EXACT_VERSIONED_STOCK_SHADER_SYNC','revision':lock['revision'],'engine_version':lock['engine_version'],
            'shader_sha256':{name:sha(data) for name,data in upstream.items()}}


def verify_built_cli(root,vice):
    lock=read_lock(root/'vice.lock.json')
    if 'engine_version' not in lock: return
    cli=vice.resolve(strict=True)
    engine=None
    for parent in cli.parents:
        cache=parent/'CMakeCache.txt'
        if cache.is_file():
            homes=[x.split('=',1)[1] for x in cache.read_text(encoding='utf-8').splitlines() if x.startswith('CMAKE_HOME_DIRECTORY:INTERNAL=')]
            need(len(homes)==1,"Ambiguous VICE CLI build source")
            engine=Path(homes[0]).resolve(strict=True); break
    need(engine is not None,"Versioned Brickell build needs CLI from exact pinned VICE source; use bootstrap.py")
    need(git(engine,'rev-parse','HEAD').decode().strip()==lock['revision'],"VICE CLI source HEAD differs from exact consumer lock")
    need(not git(engine,'status','--porcelain','-uall').strip(), "VICE CLI source has local edits; use clean exact bootstrap")
    upstream=read_exact_upstream(engine,lock['revision'])
    for name,data in upstream.items():
        path=engine/'assets'/'shaders'/name
        need(path.is_file() and not path.is_symlink() and path.read_bytes()==data,"Changed working engine stock shader: "+name)
    verify_versioned(root,engine)


def prepare(root,engine,expected_main,version,out):
    lock=read_lock(root/'vice.lock.json');old=existing_copies(root,lock);parse_version(version)
    if 'engine_version' in lock:
        need(parse_version(version)>parse_version(lock['engine_version']),"Advance a published candidate version only monotonically")
    verify_origin(engine)
    need(type(expected_main) is str and REVISION.fullmatch(expected_main) and
         git(engine,'rev-parse','refs/remotes/origin/main').decode().strip()==expected_main,
         "Use freshly fetched exact official main after its required engine CI, not a moving branch or stale revision")
    upstream=read_exact_upstream(engine,expected_main)
    result={**lock,'revision':expected_main,'engine_version':version,
            'status':'DEV-only exact reviewed proposed engine version; native consumer compatibility and channel publication required.'}
    result['district_shaders']={}
    for name in NAMES:
        prev=lock['district_shaders'][name]
        # Keep existing narrowly approved historical migration hashes; add the
        # exact previously reviewed stock input, never unknown custom shader.
        migration=list(dict.fromkeys([*prev['migrate_from'],sha(old[name]),
                                     *([sha(old[PROJECT_SURFACE])] if name==NAMES[0] else [])]))
        result['district_shaders'][name]={'sha256':sha(upstream[name]),'migrate_from':migration}
    out=out.absolute();parent=out.parent.resolve(strict=True)
    need(parent==out.parent and not out.exists() and not out.is_symlink() and
         not out.is_relative_to(root.resolve(strict=True)) and not out.is_relative_to(engine.resolve(strict=True)),
         "Preparation requires a fresh canonical review directory outside both source repositories")
    dest=out/'tools'/'brickell_shaders';dest.mkdir(parents=True)
    (out/'vice.lock.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    for name,data in upstream.items(): (dest/name).write_bytes(data)
    project=out/PROJECT_SURFACE;project.parent.mkdir(parents=True);project.write_bytes(upstream[NAMES[0]])
    receipt={'status':'DEV_SOURCE_PREPARATION_ONLY','revision':expected_main,'engine_version':version,
             'previous_revision':lock['revision'],'engine_tree':git(engine,'rev-parse',expected_main+'^{tree}').decode().strip(),
             'previous_shader_sha256':{n:sha(d) for n,d in old.items()},'new_shader_sha256':{**{n:sha(d) for n,d in upstream.items()},PROJECT_SURFACE:sha(upstream[NAMES[0]])},
             'required_before_application':'verify exact upstream engine hosted CI, normal consumer native gates and private Brickell visual acceptance separately'}
    (out/'shader-preparation-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    return receipt


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--vice-checkout',type=Path,required=True)
    p.add_argument('--prepare',type=Path);p.add_argument('--expected-main-sha');p.add_argument('--proposed-engine-version')
    a=p.parse_args()
    if a.prepare:
        need(a.expected_main_sha and a.proposed_engine_version,"Preparation needs an exact verified main SHA and proposed semantic version")
        result=prepare(ROOT,a.vice_checkout,a.expected_main_sha,a.proposed_engine_version,a.prepare)
    else:
        need(not a.expected_main_sha and not a.proposed_engine_version,"Version and SHA arguments are preparation-only")
        result=verify_versioned(ROOT,a.vice_checkout)
    print(json.dumps(result,sort_keys=True))


if __name__=='__main__':main()
