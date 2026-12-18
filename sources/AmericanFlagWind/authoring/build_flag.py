"""Generate only a neutral, skinned American flag for the stock VICE rig importer.
Run with Blender --background --factory-startup --python build_flag.py -- /tmp/out
No stage is loaded. Unit = metre; X from hoist to fly, Y up, +Z front.
"""
import sys, os, json, math, struct, base64, array, hashlib
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.geometry import delaunay_2d_cdt
from functools import lru_cache
from collections import Counter
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
L=2.12; H=L/1.9; TWOPI=math.tau; DURATION=24; FPS=16
NX,NY=18,4 # 95 joints, under the stock VICE cap of 128
def srgb(v):
 c=v/255.;return c/12.92 if c<.04045 else ((c+.055)/1.055)**2.4
red,ivory,blue,header=[tuple(srgb(i) for i in rgb) for rgb in [(178,35,57),(243,239,225),(28,52,89),(224,217,196)]]
# All divisions and star contours cut the SAME mesh via constrained triangulation:
# no decal planes, z-fighting, or backwards decals on the return face.
points=[];index={};edges=set()
def p(x,y):
 k=(round(x,8),round(y,8))
 if k not in index:index[k]=len(points);points.append(Vector(k))
 return index[k]
def edge(a,b):
 if a!=b:edges.add(tuple(sorted((a,b))))
def line(x1,y1,x2,y2):
 # A long uncrossed CDT constraint overrides interior grid resolution and
 # would create a triangle spanning the whole cloth when the flag bends.
 steps=max(1,math.ceil(math.hypot(x2-x1,y2-y1)/.026));last=p(x1,y1)
 for j in range(1,steps+1):
  k=j/steps;new=p(x1+(x2-x1)*k,y1+(y2-y1)*k);edge(last,new);last=new
def inside(x,y,poly):
 c=False
 for i,(a,b) in enumerate(poly):
  d,e=poly[i-1]
  if (b>y)!=(e>y) and x<(d-a)*(y-b)/(e-b)+a:c=not c
 return c
cw=.4*L;cy=H*6/13
stars=[]
for row in range(9):
 cy0=H-(row+1)*(H-cy)/10
 for col in range(6-(row%2)):
  cx=(1+row%2+col*2)*cw/12; poly=[]
  for n in range(10):
   th=math.pi/2+math.pi*n/5;r=.0616*H*.5*(1 if n%2==0 else .38196601125)
   poly.append((cx+r*math.cos(th),cy0+r*math.sin(th)))
  stars.append((cx,cy0,poly))
  for n in range(10):edge(p(*poly[n]),p(*poly[(n+1)%10]))
# Horizontal seams, canton boundary, small reinforced fly- and hoist-side hems.
for i in range(14):
 y=H*i/13;line(cw if i>6 and i<13 else 0,y,L,y)
line(cw,cy,cw,H);line(0,0,0,H);line(L,0,L,H)
hw=.012*H; fw=.986*L
line(hw,0,hw,H);line(fw,0,fw,H)
for i in range(73):
 for j in range(37):
  p(L*i/72,H*j/36)
xy,_,tris,*_=delaunay_2d_cdt(points,list(edges),[],0,1e-7,False)
maxedge=max((xy[t[j]]-xy[t[(j+1)%3]]).length for t in tris for j in range(3));assert maxedge<.07,maxedge
def color(x,y):
 if x<hw:return header
 if x<cw and y>cy:
  c=blue
  for a,b,s in stars:
   if abs(a-x)<.032*H and abs(b-y)<.032*H and inside(x,y,s):c=ivory;break
 else:
  c=red if int(math.floor((H-y)*13/H))%2==0 else ivory
 return tuple(z*.88 for z in c) if x>fw else c
def tangent(u,v,t):
 tt=TWOPI*t/DURATION
 gust=.64+.20*math.sin(2*tt+.7)+.12*math.sin(3*tt-1.1)
 # broad pressure waves, travelling from hoist outward. Fly edge carries finer flutter.
 g=u*u*(3-2*u)
 a=g*( (.46+.57*gust)*math.sin(TWOPI*1.43*u-16*tt+.42*v+.24*math.sin(3*tt))
       +(.15+.13*gust)*math.sin(TWOPI*2.62*u-26*tt-.60*v+.16*math.sin(2*tt))
       +.22*math.sin(4*tt+.35) +.10*u*math.sin(TWOPI*3.55*u-37*tt+1.12*v))
 b=g*(-.22+.11*gust+.105*math.sin(TWOPI*1.13*u-10*tt+1.12*v)+.09*(v-.42)*math.sin(TWOPI*u-9*tt))
 return Vector((math.cos(a)*math.cos(b),math.sin(b),math.sin(a)*math.cos(b)))
def nodetrack(v,t):
 # Arc-length integrated tangents keep the cloth length stable through gusts.
 a=Vector((0,H*v,0));prev=tangent(0,v,t);res=[a.copy()]
 for i in range(1,NX*5+1):
  new=tangent(i/(NX*5),v,t);a+=(prev+new)*(.5*L/(NX*5));prev=new
  if i%5==0:res.append(a.copy())
 return res
frames=[]
for no in range(DURATION*FPS+1):
 t=(no%(DURATION*FPS))/FPS;frame=[]
 for j in range(NY+1):
  v=j/NY;row=nodetrack(v,t);low=nodetrack(v-.002,t);up=nodetrack(v+.002,t)
  for i,center in enumerate(row):
   a=tangent(i/NX,v,t).normalized();b=(up[i]-low[i]).normalized();c=a.cross(b).normalized();b=c.cross(a).normalized()
   q=Matrix((a,b,c)).transposed().to_quaternion()
   k=j*(NX+1)+i
   if frames and q.dot(frames[-1][k][1])<0:q.negate()
   frame.append((center,q))
 frames.append(frame)
n=(NX+1)*(NY+1);rest=[Vector((L*(i%(NX+1))/NX,H*(i//(NX+1))/NY,0)) for i in range(n)]
def weights(x,y):
 u=max(0,min(1,x/L))*NX;v=max(0,min(1,y/H))*NY;a=min(NX-1,int(u));b=min(NY-1,int(v));u-=a;v-=b;k=b*(NX+1)+a
 return (k,k+1,k+NX+1,k+NX+2),((1-u)*(1-v),u*(1-v),(1-u)*v,u*v)
V=[];N=[];C=[];UV=[];J=[];W=[];I=[];cache={}
for tri in tris:
 if len(tri)!=3:continue
 pp=[xy[i] for i in tri]
 if (pp[1]-pp[0]).cross(pp[2]-pp[0])<0:tri=tuple(reversed(tri))
 c=color(sum(a.x for a in pp)/3,sum(a.y for a in pp)/3)
 for sign in (1,-1):
  for idx in (tri if sign>0 else reversed(tri)):
   k=(idx,sign,c)
   if k not in cache:
    x,y=xy[idx];js,ws=weights(x,y);cache[k]=len(V)
    V.append((x,y,.001*sign));N.append((0,0,sign));C.append(c);UV.append((x/L,1-y/H));J.append(js);W.append(ws)
   I.append(cache[k])
data=bytearray();views=[];accessors=[]
def acc(values,t,fmt='f',target=0):
 while len(data)%4:data.append(0)
 off=len(data);arr=array.array(fmt,(z for v in values for z in v));data.extend(arr.tobytes())
 view={'buffer':0,'byteOffset':off,'byteLength':len(data)-off}
 if target:view['target']=target
 views.append(view);a={'bufferView':len(views)-1,'componentType':{'f':5126,'H':5123,'I':5125}[fmt],'count':len(values),'type':t};accessors.append(a);return len(accessors)-1
pos=acc(V,'VEC3',target=34962);accessors[pos].update(min=[0,0,-.001],max=[L,H,.001])
attrs={'POSITION':pos,'NORMAL':acc(N,'VEC3',target=34962),'COLOR_0':acc(C,'VEC3',target=34962),'TEXCOORD_0':acc(UV,'VEC2',target=34962),'JOINTS_0':acc(J,'VEC4','H',34962),'WEIGHTS_0':acc(W,'VEC4',target=34962)}
ii=acc([(i,) for i in I],'SCALAR','H' if len(V)<65536 else 'I',34963)
nodes=[{'name':('Hoist' if k%(NX+1)==0 else 'Cloth')+'_%d_%d'%(k%(NX+1),k//(NX+1)),'translation':list(v)} for k,v in enumerate(rest)]
# One logical prop with a skeleton root, no world, vehicle, or pole in the file.
root=len(nodes);nodes.append({'name':'FlagRig','children':list(range(n))})
meshnode=len(nodes);nodes.append({'name':'US Flag | woven field','mesh':0,'skin':0})
ib=acc([(1,0,0,0,0,1,0,0,0,0,1,0,-v.x,-v.y,0,1) for v in rest],'MAT4')
times=acc([(k/FPS,) for k in range(len(frames))],'SCALAR');accessors[times].update(min=[0],max=[DURATION]);sam=[];ch=[]
for k in range(n):
 if k%(NX+1)==0:continue # hoist has zero tracks; wind cannot move either corner.
 for path,t,vals in [('translation','VEC3',[tuple(f[k][0]) for f in frames]),('rotation','VEC4',[(f[k][1].x,f[k][1].y,f[k][1].z,f[k][1].w) for f in frames])]:
  sam.append({'input':times,'output':acc(vals,t),'interpolation':'LINEAR'});ch.append({'sampler':len(sam)-1,'target':{'node':k,'path':path}})
g={'asset':{'version':'2.0','generator':'Pajic flag cloth 1.0'},'scene':0,'scenes':[{'nodes':[root,meshnode]}],'nodes':nodes,'meshes':[{'name':'US flag two-sided cloth','primitives':[{'attributes':attrs,'indices':ii,'material':0}]}],'materials':[{'name':'Dyed woven cloth','doubleSided':False,'pbrMetallicRoughness':{'baseColorFactor':[1,1,1,1],'metallicFactor':0,'roughnessFactor':.86}}],'skins':[{'joints':list(range(n)),'skeleton':root,'inverseBindMatrices':ib}],'animations':[{'name':'wind','samplers':sam,'channels':ch}],'bufferViews':views,'accessors':accessors,'buffers':[{'byteLength':len(data),'uri':'data:application/octet-stream;base64,'+base64.b64encode(data).decode()}]}
(out/'flag.gltf').write_text(json.dumps(g,separators=(',',':')))
def realdist(v0,v1):return (v0-v1).length
assert len(stars)==50 and sum(1 for i in range(13) if i%2==0)==7
assert all(max(abs(sum(w)-1),-min(w))<1.e-5 for w in W)
assert all(realdist(t[k][0],rest[k])<2e-6 for t in frames for k in range(0,n,NX+1))
assert all(realdist(frames[0][k][0],frames[-1][k][0])<2e-6 and abs(frames[0][k][1].dot(frames[-1][k][1]))>.99999 for k in range(n))
fly=NX+(NY//2)*(NX+1);peak=max(f[fly][0].z for f in frames)-min(f[fly][0].z for f in frames)
assert peak>.20
result={'strip_rows':13,'stars':len(stars),'size_m':[L,H],'skinned_vertices':len(V),'max_rest_edge_m':round(maxedge,5),'front_triangles':len(I)//6,'back_triangles':len(I)//6,'joints':n,'wind_loop_seconds':DURATION,'keys_per_channel':len(frames),'hoist_motion_m':0,'fly_center_travel_z_m':round(peak,4),'interval_pose_closure':True,'unrelated_game_files_read':False}
(out/'validation.json').write_text(json.dumps(result,indent=2));print('FLAG VALIDATION',result)

