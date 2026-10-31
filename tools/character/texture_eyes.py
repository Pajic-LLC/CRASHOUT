"""Deterministic unlit ocular maps independent of the face atlas."""
from pathlib import Path
import math, random
from PIL import Image
repo=Path(__file__).resolve().parents[2];out=repo/'sources/eyes';out.mkdir(exist_ok=True)
n=1024;albedo=Image.new('RGB',(n,n));orm=Image.new('RGB',(n,n));a=albedo.load();o=orm.load()
rng=random.Random(108);phases=[rng.random()*math.tau for _ in range(4)]
for y in range(n):
 for x in range(n):
  xx=(x+.5)/n-.5;yy=.5-(y+.5)/n;r=math.hypot(xx,yy)*.026;theta=math.atan2(yy,xx)
  vessel=math.sin(theta*11+r*900)**36*max(0,min(1,(r-.0055)/.006))*.06
  rgb=[.46,.44-vessel,.42-vessel];rough=72
  if r<.0056:
   fiber=sum(math.sin(theta*f+r*f*500+p)*.25 for f,p in zip([73,119,173,239],phases))
   ring=math.sin(r*21000+fiber*3)*.5+.5;brightness=.55+.16*fiber+.14*ring
   limbal=max(0,min(1,(.0056-r)/.0005))*.65+.35
   collarette=math.exp(-((r-.0026)/.00035)**2)
   rgb=[brightness*c*limbal+collarette*d for c,d in zip([.20,.25,.28],[.07,.045,.012])];rough=26
  if r<.0022:rgb=[.003,.004,.005]
  a[x,y]=tuple(round(max(0,min(1,12.92*c if c<=.0031308 else 1.055*c**(1/2.4)-.055))*255) for c in rgb)
  o[x,y]=(255,rough,0)
albedo.save(out/'ocular-albedo.png');orm.save(out/'ocular-orm.png')
