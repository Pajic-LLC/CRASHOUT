import os
from pathlib import Path
import json,math
R=Path(__file__).resolve().parent.parent;A=R/'assets';W=Path(os.environ['CRASHOUT_AUTHORING_ROOT'])/'work'
def uid(n):return f'c9000000-0000-4000-8000-{n:012x}'
# Reuse the game's geometry writer without executing its old suburban scene generator.
exec((R/'tools/generate_art.py').read_text().split('# Curved fronds')[0].replace('R=Path(__file__).resolve().parent.parent',''))
class Surface(Mesh):
 def tri(self,pts,c=(1,1,1)):
  before=len(self.v);super().tri(pts,c)
  for i in range(before,len(self.v)):
   v=self.v[i];axis=max(range(3),key=lambda a:abs(v[6+a]));axes=[a for a in range(3) if a!=axis];self.v[i]=(*v[:9],v[axes[0]]*.4,v[axes[1]]*.4)
materials=json.loads((W/'brickell-material-ids.json').read_text())
scene={name:Surface('brickell-'+name,50000+i) for i,name in enumerate(['asphalt','concrete','glazing','metal','marking'])}
world=A/'worlds/first_block.vworld';backup=R/'sources/first-block-layout.vworld'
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
   if number==2:line=line.replace(' resource render_mesh '+uid(1100),' resource render_mesh '+uid(1100)+' resource render_material '+uid(materials['paint']))
   kept.append(line)
# New geometry is authored in metres with world-oriented, tiled UVs.
roads=[((0,.015,25),(12,.03,90)),((45,.015,25),(12,.03,90)),((22.5,.015,-14),(55,.03,12)),((22.5,.015,64),(55,.03,12))]
for center,size in roads:scene['asphalt'].box(center,size,(1,1,1))
extra=[];nextentity=20000
def box(c,s,mat='concrete',collide=False):
 global nextentity
 scene[mat].box(c,s,(1,1,1))
 if collide:
  extra.append(f'entity {uid(nextentity)} spatial {c[0]} {c[1]} {c[2]} 1 transform 0 0 0 1 {s[0]} {s[1]} {s[2]} rigid_box static 0.5 0.5 0.5 0 0 0 0 0 0 .85 0 discrete solid');nextentity+=1
# Raised slabs, tactile curb edges, and shaded arcade entrances.
for sign in [-1,1]:
 box((sign*9.3,.09,22),(6.6,.18,70),collide=True)
 for z in range(-6,57,7):
  box((sign*10.4,1.9,z),(.42,3.6,.42),collide=True)
 box((sign*12,3.75,22),(5.5,.4,70),collide=True)
 for z in range(-6,57,8):
  box((sign*12.9,1.8,z),(1.2,3.3,6.8),'glazing',collide=True)
  box((sign*12.25,1.8,z),( .10,3.3,.10),'metal')
  box((sign*12.25,1.8,z+3.4),(.10,3.3,.10),'metal')
# Compact fictional financial-district towers, each with visible slab/mullion structure.
for cx,cz,sx,sz,height in [(-24,12,18,24,52),(23,28,17,30,68),(-24,47,18,22,40),(25,65,20,15,48)]:
 box((cx,2,cz),(sx+4,4,sz+4),collide=True)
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
for name,m in scene.items():
 m.save();extra.append(f'entity {uid(nextentity)} spatial 0 0 0 1 resource render_mesh {uid(m.id)} resource render_material {uid(materials[name])}');nextentity+=1
# Imported actor parts retain independent outfit material slots.
rigdir=A/'character/protagonist';binding=rigdir/'bindings.vworld'
if binding.exists():
 equipped={node for group in json.loads((R/'sources/appearance.json').read_text())['slots'].values() for node in group}
 for line in binding.read_text().splitlines():
  if not line.startswith('entity ') or 'rig_part ' not in line:continue
  import shlex
  nodes=[shlex.split(n)[1] for n in (rigdir/'character.vrig').read_text().splitlines() if n.startswith('node ')]
  node=int(line.split('rig_part ')[1].split()[1])
  if node not in equipped:continue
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
world.write_text('\n'.join(kept)+'\n')
print('scene vertices',sum(len(m.v) for m in scene.values()),'entities',sum(l.startswith('entity ') for l in kept))
