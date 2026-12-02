#!/usr/bin/env python3
"""Drive normal game controls, then inspect authoritative checkpoints."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import subprocess
import shlex
import re
import math
from build import ROOT, build, command

def ident(n):
    return f'c9000000-0000-4000-8000-{n:012x}'

def entity(world, n):
    return next(e for e in world['entities'] if e['id'] == ident(n))

def payload(owner, n):
    d = next(p for p in owner['component_payloads'] if p['type'] == ident(n))
    return {f['id']: f['value'] for f in d['fields']}

def smoke(vice):
    nodes=[shlex.split(line)[1] for line in (ROOT/'assets/character/protagonist/character.vrig').read_text().splitlines() if line.startswith('node ')]
    feet=json.loads((ROOT/'sources/foot-bindings.json').read_text())
    for side,binding in zip(['l','r'],feet):
        assert nodes[binding['node']]=='foot_'+side, (side,binding)
    generated=(ROOT/'game/foot_bindings.hpp').read_text()
    assert re.search(r'foot_nodes\[2\]=\{'+','.join(str(f['node']) for f in feet)+r'\}',generated)
    pane_centers = [
        tuple(map(float, shlex.split(line)[3:6]))
        for line in (ROOT/'assets/character/compact-glass.vrig').read_text().splitlines()
        if line.startswith('node ')
    ]
    assert len(pane_centers) == 4
    before = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
              for name in json.loads((ROOT / 'build-inputs.json').read_text())['files']}
    staged = build(vice, True)
    exe = staged['game_executable']
    evidence = {}
    with tempfile.TemporaryDirectory(prefix='crashout-smoke-') as temp:
        root = Path(temp)
        previous = None
        for name, steps in [('walking',120), ('driving',240), ('complete',2400), ('resumed',120)]:
            checkpoint = root / (name + '.vworldc')
            args = ['runtime','simulate',exe,steps,checkpoint]
            if previous:
                args += ['--restore',previous]
            command(vice,*args)
            world = command(vice,'world','inspect',checkpoint)
            session = payload(entity(world,5),4000)
            condition = payload(entity(world,2),4001)
            assert int(session[4]) == 0, (name,session)
            evidence[name] = {'session':session,'condition':condition,
                              'player':entity(world,1),'car':entity(world,2),'camera':entity(world,4),
                              'relations':world['relations'],'causal_history':world['causal_history'],
                              'clock':world['world_clock'],
                              'front':entity(world,620),'connection':entity(world,621),
                              'panes':[entity(world,30134+i) for i in range(4)],
                              'soles':[entity(world,601),entity(world,604)],
                              'secondary':[entity(world,701+i*3) for i in range(20)],
                              'sha256':hashlib.sha256(checkpoint.read_bytes()).hexdigest()}
            previous = checkpoint
        for name,state in evidence.items():
            chassis = state['car']['spatial']['global_position']
            for i, (pane, center) in enumerate(zip(state['panes'],pane_centers)):
                assert pane['rig_part'] == {'root':ident(2),'node':i}, (name,pane)
                assert math.isclose(math.dist(chassis,pane['spatial']['global_position']),
                                    math.hypot(*center),abs_tol=1e-4), (name,pane)
            origin=state['player']['spatial']['global_position']
            for part in state['secondary']:
                position=part['spatial']['global_position']
                assert part['physical_rig'] is not None,(name,part['id'])
                assert all(math.isfinite(v) for v in position),(name,part['id'],position)
                assert math.hypot(position[0]-origin[0],position[2]-origin[2])<.65,(name,part['id'],position,origin)
                assert .7<position[1]-origin[1]<2.2,(name,part['id'],position,origin)
        walk,drive,done,resume = (evidence[n] for n in ('walking','driving','complete','resumed'))
        assert int(walk['session'][2]) == 0 and walk['player']['spatial']['global_position'][0] > -4
        assert int(drive['session'][2]) == 1 and drive['player']['character_attachment']['carrier'] == ident(2)
        assert drive['car']['vehicle']['distance'] > .1
        cockpit_lens = drive['camera']['camera_lens']
        assert math.isclose(cockpit_lens['near_plane'], .20, abs_tol=1e-5)
        assert math.isclose(cockpit_lens['vertical_fov_radians'], math.radians(64), abs_tol=1e-5)
        cockpit_eye = drive['camera']['spatial']['global_position']
        car_center = drive['car']['spatial']['global_position']
        assert .6 < math.dist(cockpit_eye, car_center) < 1
        restored_cockpit = root / 'cockpit-restored.vworldc'
        command(vice, 'runtime', 'simulate', exe, 4, restored_cockpit, '--restore', root / 'driving.vworldc')
        restored_world = command(vice, 'world', 'inspect', restored_cockpit)
        restored_camera = entity(restored_world, 4)
        assert restored_camera['camera_lens'] == cockpit_lens
        assert .6 < math.dist(restored_camera['spatial']['global_position'],
                              entity(restored_world, 2)['spatial']['global_position']) < 1
        for outside in (walk, done, resume):
            assert math.isclose(outside['camera']['camera_lens']['near_plane'], .05, abs_tol=1e-5)
        assert int(done['session'][2]) == 4 and int(done['session'][5]) == 1
        assert done['player']['character_attachment'] is None
        assert int(done['condition'][2]) == 1 and done['condition'][1] > 0
        for before_impact in [walk,drive]:
            assert before_impact['connection']['swing_twist_joint']['record'].split()[-1]=='0'
            assert before_impact['front']['dependency']['available'] is True
        # Structural failure is separate from the game's legacy scalar consequence.
        assert int(resume['session'][1]) == 4 and int(resume['session'][2]) == 4
        assert resume['condition'][1] == done['condition'][1]
        assert resume['condition'][2] == done['condition'][2]
        assert resume['relations'] == done['relations']
        assert resume['clock']['ticks'] > done['clock']['ticks']
        events = done['causal_history']['events']
        facts = [e for e in events if e['kind']=='world_event']
        conversation = facts[-1]
        assert conversation['payload'][0]['fields'][0]['value'] == '3'
        assert conversation['parent_sequence'] > 0 and conversation['parent_state']=='included'
        connection=done['connection']['swing_twist_joint']['record'].split()
        assert connection[-1]=='1' and float(connection[-3])>float(connection[-4]), connection
        assert done['front']['dependency']['available'] is False
        assert resume['front']['dependency']['available'] is False
        assert resume['connection']['swing_twist_joint']==done['connection']['swing_twist_joint']
        for sole in done['soles']:
            assert sole['rigid_box'] is not None and sole['spatial'] is not None
        structural=[e for e in events if e['kind']=='constraint_broken' and e['subject']==ident(621)]
        assert len(structural)==1, structural
        assert done['front']['dependency']['break_impulse']>250
        continued = resume['causal_history']['events']
        resumed_fact = [e for e in continued if e['kind']=='world_event'][-1]
        assert resumed_fact['parent_id'] == conversation['id']
        assert resumed_fact['parent_state']=='included'
        assert resume['causal_history']['history_id'] == done['causal_history']['history_id']
        assert {e['id'] for e in events}.issubset({e['id'] for e in continued})
    invalid = build(vice, True, initial_phase=99)
    with tempfile.TemporaryDirectory(prefix='crashout-invalid-') as temp:
        rejected = Path(temp) / 'must-not-exist.vworldc'
        process = subprocess.run([str(vice),'runtime','simulate',invalid['game_executable'],'1',str(rejected)], capture_output=True, text=True, timeout=60)
        assert process.returncode == 3 and not rejected.exists(), (process.stdout, process.stderr)
    assert before == {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in before}
    return {'ok':True,'checks':['walk','mount_and_drive','cockpit_camera_and_exit_lens','physics_contact_damage','safe_exit',
            'contact_consequence','checkpoint_restore_each_phase','persistent_causal_chain',
            'no_duplicate_damage_or_conversation','invalid_game_state_rejected','source_unchanged',
            'solver_structural_failure','dependent_light_failure','wreck_persists','glazing_remains_on_chassis',
            'physical_soles_checkpointed','foot_bindings_match_imported_hierarchy','structure_survives_preimpact_motion','secondary_articulation_persists_and_stays_bounded'],'observed':evidence}

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--vice',type=Path,required=True)
    parser.add_argument('--output',type=Path)
    a=parser.parse_args()
    result=smoke(a.vice.resolve())
    text=json.dumps(result,indent=2)+'\n'
    if a.output:
        a.output.parent.mkdir(parents=True,exist_ok=True)
        a.output.write_text(text)
    print(json.dumps({'ok':result['ok'],'checks':result['checks']}))
