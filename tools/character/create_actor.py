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
for name,value in {'gender':1.,'age':.43,'muscle':.48,'weight':.22,'height':.5}.items():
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
  if is_tee and v.co.z<height*.58:
   tuck=max(0,min(1,(height*.58-v.co.z)/(.06*height)));v.co.x*=1-.16*tuck;v.co.y*=1-.18*tuck
  if is_tee and abs(v.co.x)<.24 and height*.56<v.co.z<height*.73:
   waist=max(0,1-abs(v.co.z-height*.61)/(height*.10));v.co.x*=1-.08*waist
  v.co.x*=.99 if is_tee else 1.06
  v.co.y*=1.02 if is_tee else 1.12
 bm.normal_update()
 for v in bm.verts:v.co+=v.normal*((.008 if is_tee else .006)/k)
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
# Visible grey-blue eye material, without projecting the portrait onto the mesh.
eye_mat=bpy.data.materials.new('Eyes');eye_mat.use_nodes=True
tex=eye_mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(assets/'eyes/materials/grey_eye.png'))
eye_mat.node_tree.links.new(tex.outputs['Color'],eye_mat.node_tree.nodes['Principled BSDF'].inputs['Base Color']);eye_mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.18
eyes.data.materials.clear();eyes.data.materials.append(eye_mat)
# Hair clumps have actual volume and a deliberately broken spiky silhouette.
head=rig.data.bones['head'];hc=head.head_local.lerp(head.tail_local,.65)
# Use the fitted hair cap itself as the strand root surface.
for m in hairbase.modifiers:
 if m.type=='ARMATURE':m.show_viewport=False
bpy.context.view_layer.update()
hm=bpy.data.meshes.new_from_object(hairbase.evaluated_get(bpy.context.evaluated_depsgraph_get()))
hairbase.modifiers.clear();hairbase.data=hm
for v in hm.vertices:
 crown=max(0,v.co.z-(hc.z+.025/k));v.co.z-=crown*.22
 v.co.x*=1.06
hm.update()
mod=hairbase.modifiers.new('Skin','ARMATURE');mod.object=rig
capmat=bpy.data.materials.new('Brown hair cap');capmat.diffuse_color=(.065,.039,.022,1);hairbase.data.materials.clear();hairbase.data.materials.append(capmat)
# Stratified surface roots avoid repeated spikes from the same low-poly cap vertex.
# Curved, tapered clumps with finer flyaways break the crown silhouette.
rng=random.Random(728);verts=[];faces=[];colors=[]
triangles=[];weights=[]
hm.calc_loop_triangles()
for tri in hm.loop_triangles:
 a,b,c=[hm.vertices[i] for i in tri.vertices]
 if (a.co.z+b.co.z+c.co.z)/3>hc.z-.025/k:
  triangles.append((a,b,c));weights.append((b.co-a.co).cross(c.co-a.co).length)
for j in range(2300):
 a,b,c=rng.choices(triangles,weights=weights,k=1)[0]
 u=rng.random();v=rng.random()
 if u+v>1:u=1-u;v=1-v
 center=a.co+(b.co-a.co)*u+(c.co-a.co)*v
 n=(a.normal*(1-u-v)+b.normal*u+c.normal*v).normalized()
 crown=max(0,min(1,(center.z-hc.z)*k/.10))
 length=rng.uniform(.025,.060)/k*(1.05+.15*crown)
 width=rng.uniform(.0008,.0022)/k
 sweep=Vector((rng.uniform(-.45,.45),rng.uniform(-.55,.2),.12))
 direction=(n*.65+sweep).normalized()
 side=direction.cross(Vector((0,0,1)))
 if side.length<.01:side=Vector((1,0,0))
 side.normalize();front=direction.cross(side).normalized()
 tone=rng.uniform(.022,.072);highlight=rng.random()<.23
 for plane in range(2):
  lateral=side if plane==0 else front;base=len(verts)
  for row in range(5):
   t=row/4;p=center+direction*(length*t)+side*(math.sin(t*2.5+j)*.006*t/k)
   for sign in [-1,1]:
    verts.append(p+lateral*width*(1-t)**.7*sign)
    c=tone+(t*.055 if highlight else t*.015);colors.append((c,c*.67,c*.40,1))
  for row in range(4):
   a=base+row*2;faces.append((a,a+1,a+3,a+2))
mesh=bpy.data.meshes.new('Hair');mesh.from_pydata(verts,[],faces);mesh.update();hair=bpy.data.objects.new('Hair',mesh);bpy.context.collection.objects.link(hair)
attr=mesh.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='POINT')
for i,c in enumerate(colors):attr.data[i].color=c
hair.parent=rig;group=hair.vertex_groups.new(name='head');group.add(list(range(len(verts))),1,'REPLACE');mod=hair.modifiers.new('Skin','ARMATURE');mod.object=rig
hairmat=bpy.data.materials.new('Hair');hairmat.diffuse_color=(.065,.039,.022,1);hair.data.materials.append(hairmat)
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
 bpy.context.view_layer.objects.active=sock;bpy.ops.object.select_all(action='DESELECT');sock.select_set(True)
 mod=sock.modifiers.new('Union toe envelope','REMESH');mod.mode='VOXEL';mod.voxel_size=.0035/k;mod.use_smooth_shade=True;bpy.ops.object.modifier_apply(modifier=mod.name)
 mod=sock.modifiers.new('Smooth textile envelope','SMOOTH');mod.factor=.8;mod.iterations=6;bpy.ops.object.modifier_apply(modifier=mod.name)
 mod=sock.modifiers.new('Textile envelope detail','DECIMATE');mod.ratio=.28;bpy.ops.object.modifier_apply(modifier=mod.name)
 sock.vertex_groups.clear()
 for g in human.vertex_groups:sock.vertex_groups.new(name=g.name)
 for v in sock.data.vertices:
  _,idx,_=kd.find(v.co)
  for g in human.data.vertices[idx].groups:sock.vertex_groups[g.group].add([v.index],g.weight,'REPLACE')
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
 cx=heel.x;cy=(heel.y+toe.y)/2-.025/k
 # Organic planform with a wider forefoot and rounded toe/heel.
 outline=[]
 for j in range(28):
  a=math.tau*j/28;x=math.cos(a)*(.048/k)*(1+.08*math.sin(a));y=math.sin(a)*.13/k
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
 for j in range(17):
  t=j/16;x=cx+(t-.5)*.104/k
  for y in [cy-.050/k,cy+.035/k]:
   hit,_,_,_=surface.ray_cast(Vector((x,y,.30/k)),Vector((0,0,-1)))
   z=max(.012/k,hit.z+.005/k) if hit is not None else .012/k
   vs.append((x,y,z))
 bm.free()
 for j in range(16):a=j*2;fs.append((a,a+2,a+3,a+1))
 me2=bpy.data.meshes.new('Slide strap');me2.from_pydata(vs,[],fs);me2.update();strap=bpy.data.objects.new('SlideStrap_'+suffix,me2);bpy.context.collection.objects.link(strap)
 thick=strap.modifiers.new('Padded strap thickness','SOLIDIFY');thick.thickness=.004/k;thick.offset=0
 bevel=strap.modifiers.new('Rounded strap edges','BEVEL');bevel.width=.003/k;bevel.segments=3
 for ob in [shoe,strap]:
  ob.parent=rig;g=ob.vertex_groups.new(name='foot_'+suffix);g.add(list(range(len(ob.data.vertices))),1,'REPLACE')
  mod=ob.modifiers.new('Skin','ARMATURE');mod.object=rig
  mat=bpy.data.materials.get('Rubber') or bpy.data.materials.new('Rubber');mat.diffuse_color=(.015,.018,.019,1);mat.use_nodes=True;mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=mat.diffuse_color;mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.72;ob.data.materials.append(mat)
# A modest gold curb chain follows the upper chest, with individual linked rings.
chainparts=[]
for j in range(72):
 t=math.tau*j/72
 x=.090*math.cos(t)/k;y=(-.080-.115*math.sin(t))/k
 z=(1.52-.075*max(0,math.sin(t)))/k
 bpy.ops.mesh.primitive_torus_add(major_segments=8,minor_segments=4,location=(x,y,z),major_radius=.0043/k,minor_radius=.0011/k,rotation=(math.pi/2,0,t+(j%2)*.8))
 ob=bpy.context.object;chainparts.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in chainparts:ob.select_set(True)
bpy.context.view_layer.objects.active=chainparts[0];bpy.ops.object.join();ob=bpy.context.object;ob.name='Necklace'
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);ob.parent=rig
vg=ob.vertex_groups.new(name='spine_03');vg.add(list(range(len(ob.data.vertices))),1,'REPLACE');mod=ob.modifiers.new('Skin','ARMATURE');mod.object=rig
mat=bpy.data.materials.new('Gold');mat.diffuse_color=(.56,.35,.10,1);mat.use_nodes=True
bsdf=mat.node_tree.nodes['Principled BSDF'];bsdf.inputs['Base Color'].default_value=mat.diffuse_color;bsdf.inputs['Metallic'].default_value=1;bsdf.inputs['Roughness'].default_value=.25;ob.data.materials.append(mat)
# Small ear studs are geometry and stay attached to the head.
for sign in [-1,1]:
 bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=.0032/k,location=(sign*.091/k,hc.y+.005/k,hc.z-.105/k))
 ob=bpy.context.object;ob.name='Stud_'+str(sign);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);ob.parent=rig
 g=ob.vertex_groups.new(name='head');g.add(list(range(len(ob.data.vertices))),1,'REPLACE');m=ob.modifiers.new('Skin','ARMATURE');m.object=rig
 mat=bpy.data.materials.new(ob.name);mat.diffuse_color=(.75,.78,.8,1);ob.data.materials.append(mat)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from integrate_facebuilder import integrate
integrate(rig,human,k,Path(__file__).resolve().parents[2])
rig.scale=(k,k,k);rig.location.z=.022
for ob in bpy.data.objects:
 if ob.type=='MESH':
  for p in ob.data.polygons:p.use_smooth=True
# Retain an editable authoring source, no preview presented as engine evidence.
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'work/character-authoring/protagonist-source.blend'))
print('ACTOR_HEIGHT',height*k,'SCALE',k)
print('PARTS',[(o.name,len(o.data.vertices),len(o.data.polygons)) for o in bpy.data.objects if o.type=='MESH'])
