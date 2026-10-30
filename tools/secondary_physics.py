"""Author persistent secondary bodies using VICE's generic articulated rig path."""
import json, math, shlex


def append_secondary(repo, work, source, uid):
    parts=json.loads((work/'character-authoring/secondary-metadata.json').read_text())
    nodes=[shlex.split(line)[1] for line in (repo/'assets/character/protagonist/character.vrig').read_text().splitlines() if line.startswith('node ')]
    for p in parts:
        assert nodes[p['node']]==p['name'],p
    def numbers(values):return ' '.join(format(v,'.9g') for v in values)
    source+='\n# Secondary articulation: real World bodies, persistent poses and rig overrides.\n'
    source+=f'material {uid(3110)} "Hair guide effective mass" 25 .3 .01 none\n'
    source+=f'material {uid(3111)} "Fine jewelry effective mass" 900 .4 .01 none\n'
    anchors=[];bodies=[]
    for i,p in enumerate(parts):
        hair=p['kind']=='hair';anchor=700+i*3;body=anchor+1;joint=anchor+2
        position=p['position'];world=[position[0]-5,position[1]+.052,position[2]]
        extent=[.018,.022,.018] if hair else [.012,.003,.007]
        mat=3110 if hair else 3111
        source+=f'entity {uid(body)} spatial {numbers(world)} 1 rigid_box dynamic {numbers(extent)} 0 0 0 0 0 0 .4 .01 continuous solid material {uid(mat)} physical_rig 1 {uid(1)} {p["node"]} {numbers(p["bone_offset"])} {numbers(p["rotation"])}\n'
        # Rooted hair bundles; chain suspension only at the two upper sides.
        if hair or i in [8,14]:
            source+=f'entity {uid(anchor)} spatial {numbers(world)} 1 rigid_box kinematic .004 .004 .004 0 0 0 0 0 0 0 0 discrete trigger\n'
            # A bounded inertial spring returns the guide toward its authored rest.
            half,twist,freq,torque=(.20,.14,7,.003) if hair else (.45,.5,3,.012)
            frame='0 0 0 1 0 0 0 1 0'
            source+=f'entity {uid(joint)} none swing_twist_joint 2 {uid(anchor)} {uid(body)} {frame} {frame} {half} {-twist} {twist} 2 2 0 0 0 1 0 0 0 {freq} .85 {torque} {torque} 1 0 0 0 0\n'
            anchors.append({'entity':anchor,**p})
        bodies.append(body)
        source+=f'relation {uid(1)} e8000000-0000-4000-8000-000000000001 {uid(body)}\n'
    # Closed necklace: neighboring section frames meet halfway between COMs.
    for j in range(12):
        first=8+j;second=8+(j+1)%12
        a=parts[first]['position'];b=parts[second]['position'];delta=[(b[k]-a[k])*.5 for k in range(3)]
        framea=numbers(delta)+' 1 0 0 0 1 0';frameb=numbers([-v for v in delta])+' 1 0 0 0 1 0'
        source+=f'entity {uid(800+j)} none swing_twist_joint 2 {uid(701+first*3)} {uid(701+second*3)} {framea} {frameb} .65 -.8 .8 0 0 0 0 0 1 0 0 0 0 1 0 0 1 0 0 0 0\n'
    # Tiny neighboring colliders must not fight their own closed constraints.
    # Fine hair/chain contact is an aggregate approximation, not strand/cloth FEM.
    for i,a in enumerate(bodies):
        for b in bodies[i+1:]:source+=f'relation {uid(a)} e8000000-0000-4000-8000-000000000001 {uid(b)}\n'
    for i,p in enumerate(json.loads((work/'character-authoring/secondary-colliders.json').read_text())):
        owner=880+i;world=[p['position'][0]-5,p['position'][1]+.052,p['position'][2]]
        source+=f'entity {uid(owner)} spatial {numbers(world)} 1 rigid_box kinematic {numbers(p["extent"])} 0 0 0 0 0 0 .4 .01 discrete solid\n'
        anchors.append({'entity':owner,**p})
        source+=f'relation {uid(1)} e8000000-0000-4000-8000-000000000001 {uid(owner)}\n'
        # The proxies provide jewelry contact; they must not push the car or shoes.
        for other in [2,601,604,620]+([880] if i else []):
            source+=f'relation {uid(owner)} e8000000-0000-4000-8000-000000000001 {uid(other)}\n'
    lines=['// Generated from imported names and authored secondary frames.','#pragma once',
           'struct SecondaryAnchor {unsigned entity,node;Vector3 offset;Quaternion correction;};',
           'constexpr SecondaryAnchor secondary_anchors[]={']
    def cpp(value):
        s=format(value,'.9g')
        return s+('F' if any(c in s for c in '.eE') else '.0F')
    for a in anchors:
        vec='{'+','.join(cpp(v) for v in a['offset'])+'}'
        q='{'+','.join(cpp(v) for v in a['correction'])+'}'
        lines.append('{'+str(a['entity'])+','+str(a['reference'])+','+vec+','+q+'},')
    lines+=['};']
    (repo/'game/secondary_bindings.hpp').write_text('\n'.join(lines)+'\n')
    (repo/'sources/secondary-bindings.json').write_text(json.dumps(parts,indent=2)+'\n')
    return source
