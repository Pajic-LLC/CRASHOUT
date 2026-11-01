import os
"""Author a clothed, modular reference-inspired test actor with MPFB in Blender."""
import bpy,sys,os,math,random,json,bmesh
from pathlib import Path
from mathutils import Vector,Quaternion
ROOT=Path(os.environ['CRASHOUT_AUTHORING_ROOT'])
sys.path.insert(0,str(ROOT/'work/vendor/mpfb2/src'))
def local_extension_path(package,*,path='',create=False):
 p=ROOT/'work/character-authoring/mpfb-cache'/path
 if create:p.mkdir(parents=True,exist_ok=True)
 return str(p)
bpy.utils.extension_path_user=local_extension_path
bpy.ops.preferences.addon_enable(module='mpfb')
from mpfb.services.humanservice import HumanService
from mpfb.services.targetservice import TargetService
from mpfb.entities.objectproperties import HumanObjectProperties
from mpfb.services.objectservice import ObjectService
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
assets=ROOT/'work/vendor/system-assets'
human=HumanService.create_human()
# Do not infer ancestry from the reference. Use the tool's neutral base and visible shape controls.
for name,value in {'gender':1.,'age':.43,'muscle':.52,'weight':.12,'height':.5}.items():
 HumanObjectProperties.set_value(name,value,entity_reference=human)
TargetService.reapply_macro_details(human)
# Mild shape changes toward the supplied portrait, retained as authoring controls.
targetroot=ROOT/'work/vendor/mpfb2/src/mpfb/data/targets'
for rel,weight in [('chin/chin-width-decr.target.gz',.12),('chin/chin-prominent-decr.target.gz',.24),('nose/nose-width1-decr.target.gz',.20),('nose/nose-scale-depth-decr.target.gz',.18),('head/head-oval.target.gz',.28),('mouth/mouth-lowerlip-volume-incr.target.gz',.12),('mouth/mouth-upperlip-volume-incr.target.gz',.1)]:
 if (targetroot/rel).exists():TargetService.load_target(human,str(targetroot/rel),weight=weight)
rig=HumanService.add_builtin_rig(human,'game_engine',import_weights=True)
rig.name='ProtagonistRig';human.name='Body'
HumanService.set_character_skin(str(assets/'skins/young_caucasian_male/young_caucasian_male.mhmat'),human,skin_type='MAKESKIN',material_instances=False)
clothes=HumanService.add_mhclo_asset(str(assets/'clothes/male_casualsuit06/male_casualsuit06.mhclo'),human,subdiv_levels=0)
eyes=HumanService.add_mhclo_asset(str(assets/'eyes/low-poly/low-poly.mhclo'),human,asset_type='Eyes',subdiv_levels=0)
eyes.name='Eyes'
hairbase=HumanService.add_mhclo_asset(str(assets/'hair/short02/short02.mhclo'),human,asset_type='Hair',subdiv_levels=0)
hairbase.name='HairBase'
# Keep the garment's fitted occlusion mask, while restoring bare lower legs for shorts.
garment_masks=[(m.vertex_group,m.invert_vertex_group) for m in human.modifiers if m.type=='MASK' and m.name!='Hide helpers']
print('GARMENT_MASKS',garment_masks,flush=True)
# Use the normal evaluated macro shape, without helper geometry or shape-key dependencies.
for mod in human.modifiers:
 if mod.type=='ARMATURE':mod.show_viewport=False
 if mod.type=='MASK' and mod.name!='Hide helpers':mod.show_viewport=False
# Keep bare lower legs when the source trousers are shortened.
for group in human.vertex_groups:
 if group.name.startswith('Delete.'):
  for v in human.data.vertices:
   if v.co.z < .48:
    try:group.remove([v.index])
    except RuntimeError:pass
bpy.context.view_layer.update()
mesh=bpy.data.meshes.new_from_object(human.evaluated_get(bpy.context.evaluated_depsgraph_get()))
human.modifiers.clear();human.data=mesh
# Preserve the full unclothed base as a separate authoring asset before outfit masks.
base=human.copy();base.data=human.data.copy();bpy.context.collection.objects.link(base);base.name='AnatomicalBase';base.hide_render=True;base.hide_set(True);base['runtime_export']=False
# Match the lean torso depth and waist rather than using the loose suit silhouette.
def lean_shape(co):
 z=co.z
 torso=max(0,min(1,(z-.73)/.12))*max(0,min(1,(1.40-z)/.13))
 center=-.025
 if abs(co.x)<.22:
  co.y=center+(co.y-center)*(1-.23*torso)
  waist=max(0,1-abs(z-1.0)/.24);co.x*=1-.10*waist
for ob in [human,base]:
 for vertex in ob.data.vertices:lean_shape(vertex.co)

# Cull covered body faces using the original fitted garment mask, preserving calves.
bm=bmesh.new();bm.from_mesh(human.data);deform=bm.verts.layers.deform.active
mask_indices=[(human.vertex_groups[name].index,invert) for name,invert in garment_masks if name in human.vertex_groups]
height=max(v.co.z for v in bm.verts)-min(v.co.z for v in bm.verts)
cut=height*.30-.005
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,plane_co=(0,0,cut),plane_no=(0,0,1),clear_inner=False,clear_outer=False)
masked={v for v in bm.verts if any((v[deform].get(index,0)>.5)==invert for index,invert in mask_indices)}
# Garment occlusion extends under the sleeve edge through its skin-weight blend.
for _ in range(2):masked.update({e.other_vert(v) for v in list(masked) for e in v.link_edges if abs(e.other_vert(v).co.x)>.20})
covered=[f for f in bm.faces if f.calc_center_median().z>=cut and (any(v in masked for v in f.verts) or (f.calc_center_median().z<height*.65 and abs(f.calc_center_median().x)<.24))]
bmesh.ops.delete(bm,geom=covered,context='FACES');bm.to_mesh(human.data);bm.free()
arm=human.modifiers.new('Skin','ARMATURE');arm.object=rig
height=max(v.co.z for v in human.data.vertices)-min(v.co.z for v in human.data.vertices)
k=1.80/height
# Freeze cloth fit; split the two connected garment components and shorten the trousers.
for mod in clothes.modifiers:
 if mod.type=='ARMATURE':mod.show_viewport=False
bpy.context.view_layer.update()
clothmesh=bpy.data.meshes.new_from_object(clothes.evaluated_get(bpy.context.evaluated_depsgraph_get()))
clothes.modifiers.clear();clothes.data=clothmesh
bm=bmesh.new();bm.from_mesh(clothes.data);bm.verts.ensure_lookup_table()
seen=set();components=[]
for v in bm.verts:
 if v.index in seen:continue
 todo=[v];part=[]
 while todo:
  a=todo.pop()
  if a.index in seen:continue
  seen.add(a.index);part.append(a)
  todo.extend(e.other_vert(a) for e in a.link_edges)
 components.append(part)
teeindices={v.index for part in components if sum(v.co.z for v in part)/len(part)>height*.58 for v in part}
bm.free()
for name,is_tee in [('Tee',True),('Shorts',False)]:
 ob=clothes.copy();ob.data=clothes.data.copy();bpy.context.collection.objects.link(ob);ob.name=name
 bm=bmesh.new();bm.from_mesh(ob.data);bm.verts.ensure_lookup_table()
 bad=[v for v in bm.verts if (v.index in teeindices)!=is_tee]
 bmesh.ops.delete(bm,geom=bad,context='VERTS')
 if not is_tee:
  bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,plane_co=(0,0,height*.30),plane_no=(0,0,1),clear_inner=True,clear_outer=False)
 for v in bm.verts:
  lean_shape(v.co)
  if is_tee and v.co.z<height*.58:
   tuck=max(0,min(1,(height*.58-v.co.z)/(.06*height)));v.co.x*=1-.16*tuck;v.co.y*=1-.18*tuck
  if is_tee and abs(v.co.x)<.24 and height*.56<v.co.z<height*.73:
   waist=max(0,1-abs(v.co.z-height*.61)/(height*.10));v.co.x*=1-.08*waist
  v.co.x*=.99 if is_tee else .98
  v.co.y*=1.0 if is_tee else 1.03
 if is_tee:
  bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,plane_co=(0,0,1.015/k),plane_no=(0,0,1),clear_inner=True,clear_outer=False)
 else:
  for v in bm.verts:v.co.z-=.035/k*max(0,min(1,(v.co.z*k-.87)/.15))
 bm.normal_update()
 for v in bm.verts:v.co+=v.normal*((.003 if is_tee else .004)/k)
 bm.to_mesh(ob.data);bm.free()
 ob.data.materials.clear()
 mat=bpy.data.materials.new(name+' fabric');mat.diffuse_color=(.018,.020,.022,1) if is_tee else (.018,.31,.34,1);mat.use_nodes=True
 bsdf=mat.node_tree.nodes.get('Principled BSDF');bsdf.inputs['Base Color'].default_value=mat.diffuse_color;bsdf.inputs['Roughness'].default_value=.86
 noise=mat.node_tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=180
 bump=mat.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.12;bump.inputs['Distance'].default_value=.001
 mat.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);mat.node_tree.links.new(bump.outputs['Normal'],bsdf.inputs['Normal'])
 ob.data.materials.append(mat)
 solid=ob.modifiers.new('Cloth thickness','SOLIDIFY');solid.thickness=.0015;solid.offset=0
 mod=ob.modifiers.new('Skin','ARMATURE');mod.object=rig
bpy.data.objects.remove(clothes,do_unlink=True)
# Closed white crew socks use the fitted human surface and retain anatomical skin weights.
# Voxel union removes individual toe grooves before transferring the original weights.
from mathutils.kdtree import KDTree
kd=KDTree(len(human.data.vertices))
for v in human.data.vertices:kd.insert(v.co,v.index)
kd.balance()
for side,sign in [('l',1),('r',-1)]:
 sock=human.copy();sock.data=human.data.copy();bpy.context.collection.objects.link(sock);sock.name='Socks_'+side;sock.modifiers.clear()
 bm=bmesh.new();bm.from_mesh(sock.data)
 bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,plane_co=(0,0,.24/k),plane_no=(0,0,1),clear_inner=False,clear_outer=True)
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.x*sign<0],context='VERTS')
 bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)
 bm.normal_update()
 for v in bm.verts:v.co+=v.normal*.002/k
 bm.to_mesh(sock.data);bm.free()
 # Union a continuous textile toe box around the separate anatomical toes.
 foot=rig.data.bones['foot_'+side]
 front=min(v.co.y for v in sock.data.vertices)
 bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=(foot.head_local.x,front+.047/k,.025/k))
 cap=bpy.context.object;cap.scale=(.054/k,.050/k,.030/k)
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 bpy.ops.object.select_all(action='DESELECT');sock.select_set(True);cap.select_set(True);bpy.context.view_layer.objects.active=sock;bpy.ops.object.join()
 bpy.context.view_layer.objects.active=sock;bpy.ops.object.select_all(action='DESELECT');sock.select_set(True)
 mod=sock.modifiers.new('Union toe envelope','REMESH');mod.mode='VOXEL';mod.voxel_size=.0035/k;mod.use_smooth_shade=True;bpy.ops.object.modifier_apply(modifier=mod.name)
 mod=sock.modifiers.new('Smooth textile envelope','SMOOTH');mod.factor=.8;mod.iterations=6;bpy.ops.object.modifier_apply(modifier=mod.name)
 mod=sock.modifiers.new('Textile envelope detail','DECIMATE');mod.ratio=.65;bpy.ops.object.modifier_apply(modifier=mod.name)
 sock.data.update()
 for v in sock.data.vertices:
  z=v.co.z*k;fade=max(0,min(1,(z-.105)/.025))*max(0,min(1,(.242-z)/.012))
  theta=math.atan2(v.co.y-.005/k,v.co.x-foot.head_local.x)
  v.co+=v.normal*(.00022/k*math.cos(theta*72)*fade)
 sock.vertex_groups.clear()
 for g in human.vertex_groups:sock.vertex_groups.new(name=g.name)
 for v in sock.data.vertices:
  _,idx,_=kd.find(v.co)
  for g in human.data.vertices[idx].groups:sock.vertex_groups[g.group].add([v.index],g.weight,'REPLACE')
 # The upper vamp is carried by the same foot as the strap; ball weights otherwise
 # push the sock through a rigid strap during authored toe-off.
 foot_group=sock.vertex_groups['foot_'+side]
 for v in sock.data.vertices:
  if v.co.z*k<.105:
   for group in sock.vertex_groups:
    try:group.remove([v.index])
    except RuntimeError:pass
   foot_group.add([v.index],1,'REPLACE')
 mod=sock.modifiers.new('Skin','ARMATURE');mod.object=rig;sock.parent=rig
 mat=bpy.data.materials.get('White ribbed socks') or bpy.data.materials.new('White ribbed socks');mat.use_nodes=True;mat.diffuse_color=(.85,.86,.83,1)
 bsdf=mat.node_tree.nodes['Principled BSDF'];bsdf.inputs['Base Color'].default_value=mat.diffuse_color;bsdf.inputs['Roughness'].default_value=.9;sock.data.materials.clear();sock.data.materials.append(mat)
# Covered skin is removed from this outfit variant, preventing sock/body z-fighting.
bm=bmesh.new();bm.from_mesh(human.data)
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,plane_co=(0,0,.237/k),plane_no=(0,0,1),clear_inner=True,clear_outer=False)
bm.to_mesh(human.data);bm.free()
# Rounded rubber soles and open-toe straps. Named separate outfit parts.
for suffix in ['l','r']:
 foot=rig.data.bones['foot_'+suffix];heel=foot.head_local;toe=foot.tail_local
 side=1 if suffix=='l' else -1
 cx=heel.x
 sock=bpy.data.objects['Socks_'+suffix]
 cy=(min(v.co.y for v in sock.data.vertices)+max(v.co.y for v in sock.data.vertices))*.5
 # Organic planform with a wider forefoot and rounded toe/heel.
 outline=[]
 for j in range(28):
  a=math.tau*j/28;x=math.cos(a)*(.064/k)*(1+.08*math.sin(a));y=math.sin(a)*.145/k
  outline.append((cx+x,cy+y))
 vs=[];fs=[]
 for z in [-.020/k,.006/k]:vs.extend((x,y,z) for x,y in outline)
 fs.extend([tuple(range(27,-1,-1)),tuple(range(28,56))])
 for j in range(28):a=j;b=(j+1)%28;fs.append((a,b,b+28,a+28))
 me=bpy.data.meshes.new('Slide sole');me.from_pydata(vs,[],fs);me.update();shoe=bpy.data.objects.new('Slide_'+suffix,me);bpy.context.collection.objects.link(shoe)
 # Arch strap, open heel and visible toes.
 vs=[];fs=[]
 from mathutils.bvhtree import BVHTree
 sock=bpy.data.objects['Socks_'+suffix];bm=bmesh.new();bm.from_mesh(sock.data);surface=BVHTree.FromBMesh(bm)
 for j in range(25):
  t=j/24;x=cx+(t-.5)*.132/k
  for row in range(9):
   y=cy+(-.110+.085*row/8)/k
   hit,_,_,_=surface.ray_cast(Vector((x,y,.30/k)),Vector((0,0,-1)))
   z=max(.014/k,hit.z+.006/k) if hit is not None else .014/k
   vs.append((x,y,z))
 bm.free()
 for j in range(24):
  for row in range(8):
   a=j*9+row;fs.append((a,a+9,a+10,a+1))
 me2=bpy.data.meshes.new('Slide strap');me2.from_pydata(vs,[],fs);me2.update();strap=bpy.data.objects.new('SlideStrap_'+suffix,me2);bpy.context.collection.objects.link(strap)
 thick=strap.modifiers.new('Padded strap thickness','SOLIDIFY');thick.thickness=.004/k;thick.offset=1
 bevel=strap.modifiers.new('Rounded strap edges','BEVEL');bevel.width=.003/k;bevel.segments=3
 for ob in [shoe,strap]:
  ob.parent=rig;g=ob.vertex_groups.new(name='foot_'+suffix);g.add(list(range(len(ob.data.vertices))),1,'REPLACE')
  mod=ob.modifiers.new('Skin','ARMATURE');mod.object=rig
  mat=bpy.data.materials.get('Rubber') or bpy.data.materials.new('Rubber');mat.diffuse_color=(.015,.018,.019,1);mat.use_nodes=True;mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=mat.diffuse_color;mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.72;ob.data.materials.append(mat)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from integrate_facebuilder import integrate
integrate(rig,human,k,Path(__file__).resolve().parents[2])
from character_detail import finish_character
finish_character(rig,human,base,k,ROOT)
rig.scale=(k,k,k);rig.location.z=.022
for ob in bpy.data.objects:
 if ob.type=='MESH':
  for p in ob.data.polygons:p.use_smooth=True
# Retain an editable authoring source, no preview presented as engine evidence.
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'work/character-authoring/protagonist-source.blend'))
print('ACTOR_HEIGHT',height*k,'SCALE',k)
print('PARTS',[(o.name,len(o.data.vertices),len(o.data.polygons)) for o in bpy.data.objects if o.type=='MESH'])
