#!/usr/bin/env python3
"""Regenerate original prototype meshes; world layout remains hand authored."""
from pathlib import Path
import math, random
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
# Curved fronds with separate narrow leaflets, in metres around each crown.
palm=Mesh('palm',1007);rng=random.Random(18)
for j in range(11):
 a=j*math.tau/11;length=rng.uniform(2.3,3.5)
 def point(t,side=0):
  r=length*t;return (math.cos(a)*r-math.sin(a)*side,.6*math.sin(t*math.pi)-1.1*t*t,math.sin(a)*r+math.cos(a)*side)
 for k in range(9):
  t=k/9;u=(k+1)/9;w=.035*(1-t)+.008
  palm.quad([point(t,-w),point(u,-w*.8),point(u,w*.8),point(t,w)],(.20,.29,.065))
 for k in range(1,17):
  t=k/18;leaf=.58*math.sin(math.pi*t)**.5
  for sign in [-1,1]:
   base=point(t);tip=point(min(t+.14,1),sign*leaf);ridge=point(t+.025,sign*leaf*.45)
   ridge=(ridge[0],ridge[1]+.08,ridge[2]);c=(.075+rng.random()*.025,.18+rng.random()*.07,.035)
   palm.tri([base,ridge,tip],c);palm.tri([base,tip,point(t+.045)],tuple(v*.85 for v in c))
palm.save()
trunk=Mesh('trunk',1006)
for k in range(24):
 y=-.5+k/24;r=.52-.17*(k/24)
 for j in range(12):
  a=j*math.tau/12;b=(j+1)*math.tau/12
  def p(ang,yy,rr):return (.1*math.sin((yy+.5)*2)+rr*math.cos(ang),yy,rr*math.sin(ang))
  c=tuple(v*(.86+.18*((j+k)%3)/2) for v in (.29,.22,.14))
  trunk.quad([p(a,y,r),p(a,y+1/24,r-.01),p(b,y+1/24,r-.01),p(b,y,r)],c)
trunk.save()
car=Mesh('compact',1100);paint=(.035,.18,.22);black=(.018,.023,.026);glass=(.055,.10,.13);trim=(.2,.23,.24)
car.box((0,0,0),(1.7,.48,3.6),paint)
# Tapered cabin, leaving a believable hood and hatch silhouette.
lo=[(-.79,.23,-1.15),(.79,.23,-1.15),(.79,.23,.95),(-.79,.23,.95)]
hi=[(-.64,.93,-.72),(.64,.93,-.72),(.64,.93,.38),(-.64,.93,.38)]
car.quad(hi[::-1],paint)
for j in range(4):
 k=(j+1)%4;car.quad([lo[j],hi[j],hi[k],lo[k]],glass)
# Pillars and door edges remain visible against the dark glazing.
for x in [-.65,.65]: car.box((x,.6,-.13),(.065,.63,.065),paint)
for x in [-.805,.805]:
 car.box((x,.25,-.05),(.04,.08,2.15),paint)
 for z in [-.65,.55]:car.box((x,.12,z),(.035,.035,.19),trim)
 car.box((x*1.12,.5,.54),(.18,.13,.25),paint)
for x in [-.88,.88]:
 for z in [-1.17,1.19]:
  car.cylinder((x,-.22,z),.33,.23,black,'x',24)
  car.cylinder((x+math.copysign(.122,x),-.22,z),.20,.012,trim,'x',20)
  car.cylinder((x+math.copysign(.13,x),-.22,z),.07,.015,black,'x',12)
# The front bumper/lights are a separate physical assembly; retain only the rear here.
for z in [-1.82]:
 car.box((0,-.11,z),(1.58,.14,.09),black)
 car.box((0,.05,z),( .7,.14,.025),(.025,.03,.032))
 for x in [-.58,.58]:car.box((x,.13,z),( .35,.16,.045),(.7,.76,.68) if z>0 else (.38,.015,.01))
car.save()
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
