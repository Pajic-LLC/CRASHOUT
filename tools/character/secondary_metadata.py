"""Derive physics/rig transforms by name after importing the character GLB."""
import bpy, os, json, math, shlex
from pathlib import Path
from mathutils import Matrix, Vector

root=Path(os.environ['CRASHOUT_AUTHORING_ROOT'])/'work/character-authoring'
repo=Path(__file__).resolve().parents[2]
bpy.ops.wm.open_mainfile(filepath=str(root/'protagonist-source.blend'))
rig=bpy.data.objects['ProtagonistRig'];scale=rig.scale.x
nodes=[shlex.split(line)[1] for line in (repo/'assets/character/protagonist/character.vrig').read_text().splitlines() if line.startswith('node ')]
C=Matrix.Rotation(-math.pi/2,4,'X')
result=[]
def binding(name,reference,kind):
    bone=rig.data.bones[name];ref=rig.data.bones[reference]
    # Body COM is the section's geometric center, not the root of its rig bone.
    ob=bpy.data.objects[('HairLock_' if kind=='hair' else 'Necklace_')+name.split('_')[1]]
    transform=rig.matrix_world.inverted()@ob.matrix_world
    center=sum((transform@v.co for v in ob.data.vertices),Vector())/len(ob.data.vertices)
    # Bone-parented source vertices remain in rig coordinates after applying TRS.
    point=C@(center*scale)
    q=(C@bone.matrix_local).to_quaternion();correction=(C@ref.matrix_local).to_quaternion().inverted()
    result.append({'name':name,'kind':kind,'node':nodes.index(name),'reference':nodes.index(reference),'offset':list((ref.matrix_local.inverted()@center)*scale),'correction':[correction.x,correction.y,correction.z,correction.w],'position':list(point),'bone_offset':list(C@((bone.head_local-center)*scale)),'rotation':[q.x,q.y,q.z,q.w]})
for i in range(8):binding('groom_'+str(i),'head','hair')
for i in range(12):binding('chain_'+str(i),'spine_03','chain')
(root/'secondary-metadata.json').write_text(json.dumps(result,indent=2)+'\n')
colliders=[]
# The contact box must sit inside the current fitted shirt, not the old loose suit.
tee=bpy.data.objects['Tee']
chest=[v.co*scale for v in tee.data.vertices if abs(v.co.z*scale-1.43)<.025 and abs(v.co.x*scale)<.12]
front=min(v.y for v in chest);back=max(v.y for v in chest)
chest_position=[0,1.43,-(front+back)*.5]
chest_extent=[.12,.055,max(.02,(back-front)*.5-.004)]
for name,position,extent in [('upper_chest',chest_position,chest_extent),('neck',[0,1.55,.055],[.047,.065,.048])]:
    ref=rig.data.bones['spine_03'];point=C.inverted()@Vector(position)/scale
    q=(C@ref.matrix_local).to_quaternion().inverted()
    colliders.append({'name':name,'reference':nodes.index('spine_03'),'offset':list((ref.matrix_local.inverted()@point)*scale),'correction':[q.x,q.y,q.z,q.w],'position':position,'extent':extent})
(root/'secondary-colliders.json').write_text(json.dumps(colliders,indent=2)+'\n')
print('SECONDARY_BINDINGS',[(v['name'],v['node']) for v in result])
