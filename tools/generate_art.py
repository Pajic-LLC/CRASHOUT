#!/usr/bin/env python3
"""Regenerate original prototype meshes; world layout remains hand authored."""
from pathlib import Path
import math, random, sys
R=Path(__file__).resolve().parent.parent
class Mesh:
 def __init__(self,name,id): self.name=name;self.id=id;self.v=[];self.t=[]
 def tri(self,pts,c):
  a,b,d=pts;u=[b[i]-a[i] for i in range(3)];v=[d[i]-a[i] for i in range(3)];n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];l=math.sqrt(sum(x*x for x in n))
  if l<1e-9:return
  n=[x/l for x in n];base=len(self.v)
  for p in pts:self.v.append((*p,*c,*n,0,0))
  self.t.append((base,base+1,base+2))
 def quad(self,pts,c):self.tri(pts[:3],c);self.tri([pts[0],pts[2],pts[3]],c)
 def box(self,center,size,c):
  x,y,z=center;dx,dy,dz=[a/2 for a in size];a=(x-dx,y-dy,z-dz);b=(x+dx,y-dy,z-dz);d=(x+dx,y+dy,z-dz);e=(x-dx,y+dy,z-dz);f=(x-dx,y-dy,z+dz);g=(x+dx,y-dy,z+dz);h=(x+dx,y+dy,z+dz);i=(x-dx,y+dy,z+dz)
  for p in [[a,e,d,b],[f,g,h,i],[a,f,i,e],[b,d,h,g],[e,i,h,d],[a,b,g,f]]:self.quad(p,c)
 def cylinder(self,center,radius,length,c,axis='y',sides=16):
  def p(angle,t):
   u,v=radius*math.cos(angle),radius*math.sin(angle)
   return tuple(center[i]+([t,u,v] if axis=='x' else [u,t,v])[i] for i in range(3))
  for j in range(sides):
   a=j*math.tau/sides;b=(j+1)*math.tau/sides
   side=[p(a,-length/2),p(a,length/2),p(b,length/2),p(b,-length/2)]
   self.quad(side[::-1] if axis=='x' else side,c)
   for sign in [-1,1]:
    mid=list(center);mid[0 if axis=='x' else 1]+=sign*length/2
    pts=[tuple(mid),p(a,sign*length/2),p(b,sign*length/2)]
    self.tri(pts if (sign==1)==(axis=='x') else pts[::-1],c)
 def save(self):
  lines=['vice-mesh-source 2','name '+self.name,'id c9000000-0000-4000-8000-'+f'{self.id:012x}']
  lines += ['vertex '+' '.join(f'{x:.6g}' for x in v) for v in self.v]
  lines += ['triangle '+' '.join(map(str,t)) for t in self.t]
  (R/'assets/meshes'/f'{self.name}.vmesh').write_text('\n'.join(lines)+'\n')
# Curved fronds and trunk assets for the authored palm landscape.
from palm_landscape import author_palms, update_world as update_palm_world

author_palms(Mesh)
if '--palms' in sys.argv:
 update_palm_world(R/'assets/worlds/first_block.vworld')
 sys.exit(0)
# The compact is generated from its source GLB by tools/compact-import/import.mjs.
# Precast lane barrier, sized to the existing World collider. The sloped base
# and inset markers give the obstacle a readable profile from the driver's eye.
barrier = Mesh('barrier', 1008)
concrete = (.76, .75, .71)
profile = [(-.5, .48), (-.35, .48), (-.26, .30), (.31, .168), (.47, .168)]
for side in (-1, 1):
 for (y0, z0), (y1, z1) in zip(profile, profile[1:]):
  points = [(-.49, y0, side*z0), (.49, y0, side*z0),
            (.49, y1, side*z1), (-.49, y1, side*z1)]
  barrier.quad(points if side == 1 else points[::-1], concrete)
barrier.quad([(-.49,.47,-.168),(-.49,.47,.168),(.49,.47,.168),(.49,.47,-.168)], concrete)
outline = [(y,-z) for y,z in profile]+[(y,z) for y,z in reversed(profile)]
for side in (-1, 1):
 for i,(y,z) in enumerate(outline):
  yy,zz = outline[(i+1) % len(outline)]
  face = [(side*.49,-.04,0),(side*.49,y,z),(side*.49,yy,zz)]
  barrier.tri(face if side == 1 else face[::-1], concrete)
for side in (-1, 1):
 for x in (-.35,.35):
  marker = [(x-.052,.224,side*.193),(x+.052,.224,side*.193),
            (x+.052,.301,side*.173),(x-.052,.301,side*.173)]
  barrier.quad(marker if side == 1 else marker[::-1], (.80,.36,.043))
# Use world-sized concrete UVs even though the barrier mesh uses unit bounds.
for i,v in enumerate(barrier.v):
 axis = max(range(3), key=lambda a: abs(v[6+a]))
 u,w = [a for a in range(3) if a != axis]
 scale = (3.2,1.4,1)
 barrier.v[i] = (*v[:9],v[u]*scale[u]*.5,v[w]*scale[w]*.5)
barrier.save()
# A hip roof with individual tile strips: geometry, not a painted flat lid.
roof=Mesh('roof',1004)
for side in [-1,1]:
 for i in range(28):
  z0=-.5+i/28;z1=z0+1/28-.0015
  for row in range(7):
   t=row/7;u=(row+1)/7
   x0=side*(.5-.44*t);x1=side*(.5-.44*u)
   c=(.26+.025*((i+row)%3),.095+.012*((i+row)%3),.045)
   tile=[(x0,-.5+t,z0),(x1,-.5+u,z0),(x1,-.5+u,z1),(x0,-.5+t,z1)]
   roof.quad(tile if side==1 else tile[::-1],c)
roof.save()
# Muted linear vertex colors; no baked fake light.
for name,c in [('asphalt',(.055,.061,.066)),('grass',(.085,.12,.04)),('white',(.48,.46,.40)),('stucco',(.58,.46,.32)),('glass',(.055,.10,.12))]:
 p=R/'assets/meshes'/f'{name}.vmesh';lines=[]
 for line in p.read_text().splitlines():
  words=line.split()
  if words and words[0]=='vertex':words[4:7]=map(str,c);line=' '.join(words)
  lines.append(line)
 p.write_text('\n'.join(lines)+'\n')
