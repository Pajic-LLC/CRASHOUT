import os
import bpy,json
from pathlib import Path
from mathutils import Matrix,Vector
R=Path(os.environ['CRASHOUT_AUTHORING_ROOT'])/'work/character-authoring'
bpy.ops.wm.open_mainfile(filepath=str(R/'protagonist-source.blend'));rig=bpy.data.objects['ProtagonistRig'];k=rig.scale.x
C=Matrix.Rotation(-1.5707963267948966,4,'X');result=[]
import shlex
rigfile=Path(__file__).resolve().parents[2]/'assets/character/protagonist/character.vrig'
nodes=[shlex.split(line)[1] for line in rigfile.read_text().splitlines() if line.startswith('node ')]
for suffix in ['l','r']:
 node=nodes.index('foot_'+suffix)
 bone=rig.data.bones['foot_'+suffix];heel=bone.head_local;toe=bone.tail_local
 shoe=bpy.data.objects['Slide_'+suffix];cy=sum(v.co.y for v in shoe.data.vertices)/len(shoe.data.vertices)
 sole=Vector((heel.x,cy,-.007/k));anchor=sole+Vector((0,-.040/k,.018/k))
 offset=bone.matrix_local.inverted()@anchor
 q=(C@bone.matrix_local).to_quaternion().inverted()
 # Runtime foot query is metres including armature scale, so the offset is scaled.
 result.append({'node':node,'offset':list(offset*k),'correction':[q.x,q.y,q.z,q.w], 'initial':list(C@(anchor*k))+[],'sole_center':list(C@(sole*k))})
(R/'foot-metadata.json').write_text(json.dumps(result,indent=2));print(result)
