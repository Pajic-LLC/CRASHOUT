import bpy,json,math,os
from pathlib import Path
from mathutils import Vector
R=Path(os.environ['CRASHOUT_AUTHORING_ROOT'])/'work/facebuilder-character'
R.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.wm.obj_import(filepath=str(Path(__file__).resolve().parents[2]/'sources/head/head.obj'),forward_axis='NEGATIVE_Z',up_axis='Y')
o=bpy.context.selected_objects[0];o.name='FaceBuilderHead';bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
vs=o.data.vertices;bounds=[(min(v.co[i] for v in vs),max(v.co[i] for v in vs)) for i in range(3)]
print('HEAD_BOUNDS',bounds,flush=True)
seen=set();adj=[[] for v in vs]
for e in o.data.edges:
 a,b=e.vertices;adj[a].append(b);adj[b].append(a)
parts=[]
for v in vs:
 if v.index in seen:continue
 todo=[v.index];part=[]
 while todo:
  a=todo.pop()
  if a in seen:continue
  seen.add(a);part.append(a);todo.extend(adj[a])
 parts.append({'vertices':len(part),'bounds':[(min(vs[i].co[a] for i in part),max(vs[i].co[a] for i in part)) for a in range(3)]})
print('HEAD_COMPONENTS',parts,flush=True)
mat=bpy.data.materials.new('Inspection clay');mat.use_nodes=True;bsdf=mat.node_tree.nodes['Principled BSDF'];bsdf.inputs['Base Color'].default_value=(.42,.34,.30,1);bsdf.inputs['Roughness'].default_value=.6;o.data.materials.clear();o.data.materials.append(mat)
for p in o.data.polygons:p.use_smooth=True
center=Vector([sum(a)/2 for a in bounds]);extent=max(b-a for a,b in bounds)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.render.resolution_x=1000;scene.render.resolution_y=1000;scene.render.resolution_percentage=100;scene.world.color=(.12,.12,.12)
for name,loc,power in [('Key',(-3,-5,5),500),('Fill',(4,-2,1),200),('Rim',(2,4,4),350)]:
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=4;ob=bpy.data.objects.new(name,d);scene.collection.objects.link(ob);ob.location=center+Vector(loc);ob.rotation_euler=(center-ob.location).to_track_quat('-Z','Y').to_euler()
d=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',d);scene.collection.objects.link(cam);scene.camera=cam;d.type='ORTHO';d.ortho_scale=extent*1.15
for name,offset in [('front',(0,-8,0)),('profile',(8,0,0)),('three-quarter',(5,-8,0))]:
 cam.location=center+Vector(offset);cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(R/(name+'.png'));bpy.ops.render.render(write_still=True)
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
# UV layout is retained; background UV export requires a GPU context.
bpy.ops.wm.save_as_mainfile(filepath=str(R/'head-inspection.blend'))
(R/'inspection.json').write_text(json.dumps({'bounds':bounds,'components':parts,'vertices':len(vs),'faces':len(o.data.polygons),'uv_layers':[u.name for u in o.data.uv_layers]},indent=2))
