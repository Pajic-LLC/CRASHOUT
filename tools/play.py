#!/usr/bin/env python3
"""Development console launcher; World checkpoints are the only saved game state."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from build import LIGHTING_PRESETS, ROOT, build, command

def user_data():
    if sys.platform=='darwin':return Path.home()/'Library/Application Support/Pajic/CRASHOUT'
    if os.name=='nt':return Path(os.environ['LOCALAPPDATA'])/'Pajic/CRASHOUT'
    return Path(os.environ.get('XDG_STATE_HOME',Path.home()/'.local/state'))/'Pajic/CRASHOUT'

def slot_name(value):
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,48}',value):raise ValueError('Slot uses 1–48 letters, numbers, underscores or hyphens')
    return value

def launch(vice,stage,resume=None,storage=None,*,lighting='daylight',weapon_range=False):
    storage=storage or user_data()
    storage.mkdir(parents=True,exist_ok=True)
    exe=Path(stage['game_executable'])
    lock=json.loads((ROOT/'vice.lock.json').read_text())
    source=None
    if resume:
        metadata=json.loads((storage/(slot_name(resume)+'.json')).read_text())
        if metadata.get('lighting','daylight')!=lighting:
            raise ValueError('The selected lighting must match the saved world')
        if metadata.get('weapon_range',False)!=weapon_range:
            raise ValueError('The weapon range setting must match the saved world')
        if metadata['engine_revision']!=lock['revision'] or metadata['project_id']!='c9000000-0000-4000-8000-000000002328':
            raise ValueError('Save belongs to a different engine/project revision; explicit migration required')
        source=storage/metadata['checkpoint']
        if source.parent!=storage or source.is_symlink() or hashlib.sha256(source.read_bytes()).hexdigest()!=metadata['sha256']:
            raise ValueError('Save identity or checksum mismatch')
        command(vice,'world','validate',source)

    # Isolate mutable launch state. Authoring source and cached build remain immutable.
    directory=Path(tempfile.mkdtemp(prefix='crashout-play-'))
    copied=directory/'stage';shutil.copytree(exe.parent,copied)
    if source is not None:
        worlds=list((copied/'content').rglob('first_block.vworldc'))
        if len(worlds)!=1:raise ValueError('Staged startup World is ambiguous')
        shutil.copyfile(source,worlds[0])
    session_name=uuid.uuid4().hex
    sessions=directory/'sessions';session=sessions/session_name
    log=(directory/'runtime.log').open('w')
    process=subprocess.Popen([str(copied/exe.name),'--vice-dev-session',str(sessions),session_name],cwd=copied,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
    return process,log,session,directory,storage,lock

def save(vice,session,storage,lock,slot,*,lighting='daylight',weapon_range=False):
    slot_name(slot)
    checkpoint=storage/(slot+'-'+uuid.uuid4().hex+'.vworldc')
    command(vice,'runtime','checkpoint',session,checkpoint)
    command(vice,'world','validate',checkpoint)
    pointer={'version':1,'project_id':'c9000000-0000-4000-8000-000000002328','engine_revision':lock['revision'],'checkpoint':checkpoint.name,'sha256':hashlib.sha256(checkpoint.read_bytes()).hexdigest()}
    pointer['lighting']=lighting
    pointer['weapon_range']=weapon_range
    temp=storage/(slot+'.'+uuid.uuid4().hex+'.tmp')
    temp.write_text(json.dumps(pointer,indent=2)+'\n')
    os.replace(temp,storage/(slot+'.json'))
    return checkpoint

def stop(process,log):
    if process.poll() is None:
        process.terminate()
        try:process.wait(timeout=5)
        except subprocess.TimeoutExpired:process.kill();process.wait(timeout=5)
    log.close()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vice',type=Path,required=True)
    p.add_argument('--resume',type=slot_name)
    p.add_argument('--lighting',choices=LIGHTING_PRESETS)
    p.add_argument('--weapon-range', action='store_true', default=None)
    a=p.parse_args();vice=a.vice.resolve()
    storage=user_data()
    lighting=a.lighting or 'daylight'
    weapon_range=bool(a.weapon_range)
    if a.resume:
        metadata=json.loads((storage/(a.resume+'.json')).read_text())
        lighting=metadata.get('lighting','daylight')
        if lighting not in LIGHTING_PRESETS or (a.lighting and a.lighting!=lighting):
            p.error('The selected lighting must match the saved world')
        weapon_range=metadata.get('weapon_range',False)
        if type(weapon_range) is not bool or (a.weapon_range and not weapon_range):
            p.error('The weapon range setting must match the saved world')
    staged=build(vice,lighting=lighting,weapon_range=weapon_range)
    process,log,session,directory,storage,lock=launch(
        vice,staged,a.resume,storage,lighting=lighting,weapon_range=weapon_range)
    print('Native game launched. Console commands: save SLOT, quit. Saves: '+str(storage))
    print('Runtime log: '+str(directory/'runtime.log'))
    try:
        for line in sys.stdin:
            words=line.split()
            if words==['quit']:break
            if len(words)==2 and words[0]=='save':
                try:print('Saved '+str(save(vice,session,storage,lock,words[1],
                                            lighting=lighting,weapon_range=weapon_range)))
                except (ValueError,RuntimeError,OSError) as e:print('Save failed: '+str(e))
            else:print('Commands: save SLOT, quit')
            if process.poll() is not None:break
    except KeyboardInterrupt:pass
    finally:stop(process,log)
