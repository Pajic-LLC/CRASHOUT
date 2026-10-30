import os
import bpy,math,json,struct
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
ROOT=Path(os.environ['CRASHOUT_AUTHORING_ROOT'])
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'work/character-authoring/protagonist-source.blend'))
rig=bpy.data.objects['ProtagonistRig'];bpy.context.view_layer.objects.active=rig
rig.animation_data_create();rig.animation_data.action=None
for pb in rig.pose.bones:pb.rotation_mode='QUATERNION'
# Two-bone IK authors stance-preserving intent; runtime physical bindings can override it.
targets={};poles={};ik=[]
for side in ['l','r']:
 for kind,end in [('leg','calf_'+side),('arm','lowerarm_'+side)]:
  target=bpy.data.objects.new(kind+' target '+side,None);bpy.context.collection.objects.link(target)
  pole=bpy.data.objects.new(kind+' pole '+side,None);bpy.context.collection.objects.link(pole)
  targets[kind,side]=target;poles[kind,side]=pole
rest={b.name:b.matrix_local.copy() for b in rig.data.bones}
reach_observations=[]
def solve_limb(first,second,target,pole):
 # Analytic two-link intent with minimal rest-space roll. The old generic IK
 # pole angles introduced a half-turn into mirrored shoulders and calves.
 a=rig.data.bones[first];b=rig.data.bones[second]
 parent_delta=rig.pose.bones[a.parent.name].matrix@a.parent.matrix_local.inverted() if a.parent else Matrix.Identity(4)
 start=parent_delta@a.head_local
 if first.startswith('thigh'):reach_observations.append({'clip':clip,'limb':first,'ratio':(target-start).length/(a.length+b.length)})
 delta=target-start;distance=min(delta.length,a.length+b.length-.0001)
 direction=delta.normalized();length=(a.length*a.length-b.length*b.length+distance*distance)/(2*distance)
 bend=pole-start; bend=(bend-direction*bend.dot(direction)).normalized()
 elbow=start+direction*length+bend*math.sqrt(max(0,a.length*a.length-length*length))
 end=start+direction*distance
 for name,origin,tip in [(first,start,elbow),(second,elbow,end)]:
  bone=rig.data.bones[name];q=(parent_delta.to_3x3()@(bone.tail_local-bone.head_local)).rotation_difference(tip-origin)
  m=q.to_matrix().to_4x4()@parent_delta@rest[name];m.translation=origin;rig.pose.bones[name].matrix=m
  bpy.context.view_layer.update()
def ankle_goal(side,t,clip):
 sign=1 if side=='l' else -1;ankle=rig.data.bones['foot_'+side].head_local.copy()
 if clip=='walk':
  ankle.x=sign*.12;p=(t+(0 if side=='l' else .5))%1
  if p<.62:
   ankle.y+=-.32+.77*p/.62;push=max(0,min(1,(p-.45)/.17));ankle.z+=.08*push*push*(3-2*push)
  else:
   u=(p-.62)/.38;ankle.y+=.45-.77*(u*u*(3-2*u));ankle.z+=.08*(1-u)+.065*math.sin(math.pi*u)
 elif clip=='ride':ankle.y-=.42;ankle.z+=.12
 else:ankle.x=sign*.12
 return ankle
clips=[]
def set_world(pb,matrix):pb.matrix=matrix
for clip,duration in [('idle',2.),('walk',1.),('ride',2.)]:
 action=bpy.data.actions.new(clip);action.use_fake_user=True;rig.animation_data.action=action
 frames=round(duration*30)
 for frame in range(frames+1):
  bpy.context.scene.frame_set(frame)
  for con in ik:con.mute=False
  for pb in rig.pose.bones:
   pb.matrix_basis=Matrix.Identity(4)
   if pb.name.startswith(('index_','middle_','ring_','pinky_')):
    joint=pb.name.split('_')[1];pb.rotation_quaternion=Quaternion((1,0,0),(-.18 if joint=='01' else -.30))
  t=frame/frames;phase=math.tau*t
  pelvis=rest['pelvis'].copy();pelvis.translation.z += (-.36 if clip=='ride' else -.035+.007*math.cos(phase*2) if clip=='walk' else .004*math.sin(phase))
  if clip=='walk':
   translation=pelvis.translation.copy();translation.x+=.007*math.sin(phase)
   pelvis=Quaternion((0,0,1),.02*math.cos(phase)).to_matrix().to_4x4()@pelvis;pelvis.translation=translation
  if clip=='walk':
   # Fit the pelvis to the leg support envelope, instead of clamping unreachable feet.
   drop=0
   for side in ['l','r']:
    thigh=rig.data.bones['thigh_'+side];calf=rig.data.bones['calf_'+side]
    hip=pelvis@rest['pelvis'].inverted()@thigh.head_local;goal=ankle_goal(side,t,clip)
    horizontal=(hip.x-goal.x)**2+(hip.y-goal.y)**2
    reachable=math.sqrt(max(0,((thigh.length+calf.length)*.995)**2-horizontal))
    drop=min(drop,goal.z+reachable-hip.z)
   pelvis.translation.z+=drop
  rig.pose.bones['pelvis'].matrix=pelvis
  bpy.context.view_layer.update()
  if clip=='walk':
   pb=rig.pose.bones['spine_03'];m=pb.matrix.copy();position=m.translation.copy();m=Quaternion((0,0,1),-.035*math.cos(phase)).to_matrix().to_4x4()@m;m.translation=position;pb.matrix=m;bpy.context.view_layer.update()
  for side,sign in [('l',1),('r',-1)]:
   ankle=ankle_goal(side,t,clip)
   targets['leg',side].location=rig.matrix_world@ankle
   poles['leg',side].location=rig.matrix_world@Vector((sign*.15,-.75,.48))
   wrist=Vector((sign*.24,-.055,.835))
   if clip=='walk':wrist.y+=sign*.10*math.cos(phase);wrist.z+=.025*math.cos(phase*2)
   if clip=='ride':wrist=Vector((sign*.22,-.42,.94))
   targets['arm',side].location=rig.matrix_world@wrist
   poles['arm',side].location=rig.matrix_world@Vector((sign*.55,.2,1.0))
  bpy.context.view_layer.update()
  for side,sign in [('l',1),('r',-1)]:
   solve_limb('upperarm_'+side,'lowerarm_'+side,rig.matrix_world.inverted()@targets['arm',side].location,Vector((sign*.20,.18,1.10)))
   solve_limb('thigh_'+side,'calf_'+side,rig.matrix_world.inverted()@targets['leg',side].location,Vector((sign*.12,-.65,.48)))
  # Align both hands anatomically, rather than inheriting mirrored IK roll.
  for side in ['l','r']:
   hand=rig.pose.bones['hand_'+side];origin=rig.data.bones['hand_'+side].head_local
   along=(rig.data.bones['middle_01_'+side].head_local-origin).normalized()
   across=rig.data.bones['pinky_01_'+side].head_local-rig.data.bones['index_01_'+side].head_local
   across=(across-along*across.dot(along)).normalized();normal=across.cross(along).normalized()
   source=Matrix((across,along,normal)).transposed()
   down=Vector((0,-.12,-1)).normalized() if clip!='ride' else Vector((0,-1,.1)).normalized()
   cross=Vector((0,1,-.12)).normalized() if clip!='ride' else Vector((1 if side=='l' else -1,0,0))
   # A right-handed target basis keeps hand scale positive.
   target=Matrix((cross,down,cross.cross(down).normalized())).transposed()
   rotation=target@source.transposed()@rest[hand.name].to_3x3()
   m=rotation.to_4x4();m.translation=hand.head.copy();hand.matrix=m
  bpy.context.view_layer.update()
  # Curl anatomically toward each palm in world space, independent of mirrored bone roll.
  for side,sign in [('l',1),('r',-1)]:
   inward=Vector((-sign,0,0))
   for finger in ['index','middle','ring','pinky']:
    for joint,angle in [('01',.12),('02',.28),('03',.20)]:
     pb=rig.pose.bones[finger+'_'+joint+'_'+side]
     pb.matrix_basis=Matrix.Identity(4);bpy.context.view_layer.update()
     direction=(pb.tail-pb.head).normalized();axis=direction.cross(inward)
     if axis.length>.001:
      matrix=Quaternion(axis.normalized(),angle).to_matrix().to_4x4()@pb.matrix
      matrix.translation=pb.head.copy();pb.matrix=matrix;bpy.context.view_layer.update()
  # Keep the foot's intended world orientation stable through stance rather than inheriting calf pitch.
  for side in ['l','r']:
   pb=rig.pose.bones['foot_'+side];m=pb.matrix.copy();location=m.translation.copy();q=rest[pb.name].to_quaternion()
   if clip=='walk':
    ankle.x=sign*.12
    p=(t+(0 if side=='l' else .5))%1;u=max(0,(p-.62)/.38)
    roll=(-.12*(1-p/.12) if p<.12 else .45*max(0,min(1,(p-.45)/.17)) if p<.62 else .45*(1-u)-.12*math.sin(math.pi*u))
    q=Quaternion((1,0,0),roll)@q
   m=q.to_matrix().to_4x4();m.translation=location;pb.matrix=m
  bpy.context.view_layer.update()
  evaluated=rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
  matrices={b.name:evaluated.pose.bones[b.name].matrix.copy() for b in rig.data.bones}
  for con in ik:con.mute=True
  for b in rig.data.bones:
   pb=rig.pose.bones[b.name];pb.matrix=matrices[b.name]
   pb.keyframe_insert('location',frame=frame,group=b.name);pb.keyframe_insert('rotation_quaternion',frame=frame,group=b.name);pb.keyframe_insert('scale',frame=frame,group=b.name)
  print('BAKE',clip,frame,flush=True) if frame%15==0 else None
 clips.append(action)
for con in ik:
 for pb in rig.pose.bones:
  if con in pb.constraints.values():pb.constraints.remove(con);break
for ob in list(targets.values())+list(poles.values()):bpy.data.objects.remove(ob,do_unlink=True)
rig.animation_data.action=clips[0];bpy.context.scene.frame_set(0);bpy.context.view_layer.update()
assert max(v['ratio'] for v in reach_observations if v['clip']=='walk')<1.001, 'Unreachable walking foot target'
(ROOT/'work/character-authoring/gait-reach.json').write_text(json.dumps({'max_leg_reach':{name:max(v['ratio'] for v in reach_observations if v['clip']==name) for name in ['idle','walk','ride']},'samples':reach_observations},indent=2))
# Render only the dressed source asset for internal shape/fit QA.
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=32
scene.render.resolution_x=640;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.world.color=(.32,.32,.32)
def area(name,pos,power,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;ob=bpy.data.objects.new(name,d);scene.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(Vector((0,0,1.1))-ob.location).to_track_quat('-Z','Y').to_euler()
area('Key',(2,-3,4),450,4);area('Fill',(-3,-1,2),250,3);area('Rim',(1,2,3),350,2)
d=bpy.data.cameras.new('Asset QA camera');cam=bpy.data.objects.new('Asset QA camera',d);scene.collection.objects.link(cam);cam.location=(.9,-4,1.45);cam.rotation_euler=(Vector((0,0,1.0))-cam.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=2.12;scene.camera=cam
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'work/character-authoring/protagonist-animated.blend'))
# Export the real rig and outfit parts only, without preview lights/camera/ground.
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True)
for ob in bpy.data.objects:
 if ob.type=='MESH' and ob.get('runtime_export',True):ob.select_set(True)
bpy.context.view_layer.objects.active=rig
opts={'filepath':str(ROOT/'work/character-authoring/protagonist.glb'),'export_format':'GLB','use_selection':True,'export_materials':'NONE','export_animations':True,'export_animation_mode':'ACTIONS','export_skins':True,'export_texcoords':True,'export_normals':True,'export_force_sampling':True,'export_frame_range':False,'export_anim_single_armature':True,'export_morph':False,'export_cameras':False,'export_lights':False}
props=bpy.ops.export_scene.gltf.get_rna_type().properties
opts={k:v for k,v in opts.items() if k in props}
bpy.ops.export_scene.gltf(**opts)
scene.render.filepath=str(ROOT/'work/character-authoring/actor-qa.png');bpy.ops.render.render(write_still=True)
