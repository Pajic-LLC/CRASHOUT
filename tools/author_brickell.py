import os
from pathlib import Path
import json,math
import street_infrastructure
R=Path(__file__).resolve().parent.parent;A=R/'assets';W=Path(os.environ.get('CRASHOUT_AUTHORING_ROOT', R))/'work'
def uid(n):return f'c9000000-0000-4000-8000-{n:012x}'
# Reuse the game's geometry writer without executing its old suburban scene generator.
exec((R/'tools/generate_art.py').read_text().split('# Curved fronds')[0].replace('R=Path(__file__).resolve().parent.parent',''))
class Surface(Mesh):
 def tri(self,pts,c=(1,1,1)):
  uv_scale={"brickell-asphalt":.16,"utility-pavement-patches":.16,"brickell-concrete":.25,"brickell-curbside":.50}.get(self.name,.4)
  before=len(self.v);super().tri(pts,c)
  for i in range(before,len(self.v)):
   v=self.v[i];axis=max(range(3),key=lambda a:abs(v[6+a]));axes=[a for a in range(3) if a!=axis];self.v[i]=(*v[:9],v[axes[0]]*uv_scale,v[axes[1]]*uv_scale)
scene={name:Surface('brickell-'+name,50000+i) for i,name in enumerate(['asphalt','concrete','glazing','metal','marking'])}
scene['curbside']=Surface('brickell-curbside',0xd32f)
world=A/'worlds/first_block.vworld';backup=R/'sources/first-block-layout.vworld'
compact_material=40019
if not backup.exists():backup.write_bytes(world.read_bytes())
old=backup.read_text().splitlines();kept=[]
for line in old:
 if line.startswith(('vice-world','region','material')):kept.append(line)
 elif line.startswith('entity '):
  number=int(line.split()[1].split('-')[-1],16)
  if number in [1,2,3,4,5,6,7,10,11,12,13,14,203]:
   if number in [11,12,13,14]:
    line=line.split(' resource render_mesh')[0]+' rigid_box static 0.5 0.5 0.5 0 0 0 0 0 0 .9 0 discrete solid'
   if number==1:line=line.replace(uid(2000),uid(2100))
   if number==2:line=line.replace(' resource render_mesh '+uid(1100),' resource render_mesh '+uid(1100)+' resource render_material '+uid(compact_material))
   kept.append(line)
# New geometry is authored in metres with world-oriented, tiled UVs.
roads=[((0,.015,25),(12,.03,90)),((45,.015,25),(12,.03,90)),((22.5,.015,-14),(55,.03,12)),((22.5,.015,64),(55,.03,12))]
for center,size in roads:scene['asphalt'].box(center,size,(1,1,1))
extra=[];nextentity=20000
def box(c,s,mat='concrete',collide=False):
 global nextentity
 if mat is not None:scene[mat].box(c,s,(1,1,1))
 if collide:
  extra.append(f'entity {uid(nextentity)} spatial {c[0]} {c[1]} {c[2]} 1 transform 0 0 0 1 {s[0]} {s[1]} {s[2]} rigid_box static 0.5 0.5 0.5 0 0 0 0 0 0 .85 0 discrete solid');nextentity+=1
# Keep authored collision volumes while the shop rooms replace the opaque arcade backing.
shops = json.loads((R/'tools/compact-import/corner.json').read_text())
def exposed_facade(side, start, end):
 intervals = [(start,end)]
 for shop in shops:
  if shop['side'] != side:continue
  low,high = shop['z']-shop['width']/2,shop['z']+shop['width']/2
  intervals = [(max(start,left),min(end,right)) for a,b in intervals
               for left,right in [(a,min(b,low)),(max(a,high),b)] if right-left>.01]
 return intervals

# Raised slabs, tactile curb edges, and shaded arcade entrances.
for sign in [-1,1]:
 box((sign*9.3,.09,22),(6.6,.18,70),None,collide=True)
 street_infrastructure.sidewalk(scene['curbside'],sign)
 for z in range(-6,57,7):
  box((sign*10.4,1.9,z),(.42,3.6,.42),collide=True)
 box((sign*12,3.75,22),(5.5,.4,70),collide=True)
 for z in range(-6,57,8):
  start,end=z-3.4,z+3.4
  if sign==1 and -10<end and start<2:
   if end>2:box((12.9,1.8,(2+end)/2),(1.2,3.3,end-2),None,collide=True)
   else:nextentity+=1
  else:
   box((sign*12.9,1.8,z),(1.2,3.3,6.8),None,collide=True)
  for low,high in exposed_facade(sign,start,end):
   box((sign*12.9,1.8,(low+high)/2),(1.2,3.3,high-low),'glazing')
   for seam in (low,high):
    box((sign*12.25,1.8,seam),(.10,3.3,.10),'metal')
# Compact fictional financial-district towers, each with visible slab/mullion structure.
podium_colliders = {}
for cx,cz,sx,sz,height in [(-24,12,18,24,52),(23,28,17,30,68),(-24,47,18,22,40),(25,65,20,15,48)]:
 podium_width = sx+4
 far_edge = cx+math.copysign(podium_width/2,cx)
 near_edge = math.copysign(18.7,cx)
 podium = ((far_edge+near_edge)/2,2,cz)
 podium_size = (abs(far_edge-near_edge),4,sz+4)
 box(podium,podium_size,collide=True)
 podium_colliders[extra[-1].split()[1]] = extra[-1]
 box((cx,height/2+4,cz),(sx,height,sz),'glazing')
 box((cx,height+4.2,cz),(sx+.5,.4,sz+.5))
 for y in range(7,height+4,3):box((cx,y,cz),(sx+.25,.16,sz+.25))
 for x in range(round(cx-sx/2),round(cx+sx/2)+1,2):
  for z in [cz-sz/2-.03,cz+sz/2+.03]:box((x,height/2+4,z),(.075,height,.09),'metal')
 for z in range(round(cz-sz/2),round(cz+sz/2)+1,2):
  for x in [cx-sx/2-.03,cx+sx/2+.03]:box((x,height/2+4,z),(.09,height,.075),'metal')
 # Solid core gives buildings collision without thousands of window bodies.
 extra.append(f'entity {uid(nextentity)} spatial {cx} {height/2+4} {cz} 1 transform 0 0 0 1 {sx} {height} {sz} rigid_box static 0.5 0.5 0.5 0 0 0 0 0 0 .8 0 discrete solid');nextentity+=1
# Lane and pedestrian markings are separate thin surface geometry.
for z in range(-8,58,6):box((0,.034,z),(.12,.004,2.6),'marking')
for z in [-7,56]:
 for x in range(-5,6,2):box((x,.036,z),(1.15,.004,3.5),'marking')
# Elevated transit structure establishes a South Florida urban scale behind the test route.
box((0,8.5,75),(80,.8,5.3),collide=True)
for x in range(-35,46,16):box((x,4.3,75),(1.3,8.6,1.3),collide=True)
# Palm trees reuse the original geometry with separate structural colliders.
for sign in [-1,1]:
 for z in [0,15,33,49]:
  x=sign*7.1
  extra.append(f'entity {uid(nextentity)} spatial {x} 3.1 {z} 1 transform 0 0 0 1 .34 6 .34 rigid_box static 0.5 0.5 0.5 0 0 0 0 0 0 .8 0 discrete solid resource render_mesh {uid(1006)}');nextentity+=1
  extra.append(f'entity {uid(nextentity)} spatial {x} 6.1 {z} 1 resource render_mesh {uid(1007)}');nextentity+=1
def with_curbside(lines):
 records=[f'resource {uid(0xd32f)}',f'resource {uid(0x9c69)}',
          f'entity {uid(0x76b9)} spatial 0 0 0 1 resource render_mesh {uid(0xd32f)} resource render_material {uid(0x9c69)}']
 lines=[line for line in lines if line not in records]
 return [lines[0],*records[:2],*lines[1:],records[2]]

infrastructure=[Surface('pedestrian-inlay',0xd310),Surface('street-ironwork',0xd311),
                Surface('crossing-stop-bars',0xd312),Surface('utility-pavement-patches',0xd313)]
street_infrastructure.details(*infrastructure)
for mesh in infrastructure:mesh.save()
if '--street-infrastructure' in sys.argv or '--facade-meshes' in sys.argv:
 names=('concrete','curbside') if '--street-infrastructure' in sys.argv else ('concrete','curbside','glazing','metal')
 for name in names:scene[name].save()
 lines = world.read_text().splitlines()
 if '--facade-meshes' in sys.argv:
  lines = [podium_colliders.get(line.split()[1],line) if line.startswith('entity ') else line for line in lines]
 world.write_text('\n'.join(street_infrastructure.refresh_world(with_curbside(lines)))+'\n')
 sys.exit(0)
materials=json.loads((W/'brickell-material-ids.json').read_text())
materials['curbside']=0x9c69
for name,m in scene.items():
 m.save()
 entity_id=0x76b9 if name=='curbside' else nextentity
 extra.append(f'entity {uid(entity_id)} spatial 0 0 0 1 resource render_mesh {uid(m.id)} resource render_material {uid(materials[name])}')
 if name!='curbside':nextentity+=1
# Imported actor parts retain independent outfit material slots.
rigdir=A/'character/protagonist';binding=rigdir/'bindings.vworld'
if binding.exists():
 for line in binding.read_text().splitlines():
  if not line.startswith('entity ') or 'rig_part ' not in line:continue
  import shlex
  nodes=[shlex.split(n)[1] for n in (rigdir/'character.vrig').read_text().splitlines() if n.startswith('node ')]
  node=int(line.split('rig_part ')[1].split()[1])
  names={'Body':'skin','Eyes':'eyes','FaceBuilderHead':'face-skin','FaceBuilderEyes':'face-eyes','Hair':'hair-strands','HairBase':'hair','Necklace':'gold','Socks_l':'socks','Socks_r':'socks','Shorts':'shorts','SlideStrap_l':'rubber','SlideStrap_r':'rubber','Stud_-1':'stud','Stud_1':'stud','Tee':'tee'}
  name=nodes[node]
  if name.startswith(('HairLock_','Eyebrow_')):names[name]='hair-strands'
  if name=='Waistband':names[name]='waistband'
  if name.startswith('Necklace_'):names[name]='gold'
  if name in names:extra.append(line+' resource render_material '+uid(materials[names[nodes[node]]]))
# Every referenced resource is explicitly declared; no host-only asset lookup.
refs=set()
for line in kept+extra:
 words=line.split()
 for key in ['render_mesh','render_material','animation']:
  if key in words:refs.add(words[words.index(key)+1])
kept[1:1]=['resource '+r for r in sorted(refs)]
kept += extra
world.write_text('\n'.join(street_infrastructure.refresh_world(kept))+'\n')
print('scene vertices',sum(len(m.v) for m in scene.values()),'entities',sum(l.startswith('entity ') for l in kept))
