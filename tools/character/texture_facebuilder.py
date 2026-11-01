import bpy,math,json,os,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(os.environ['CRASHOUT_AUTHORING_ROOT'])/'work/facebuilder-character'
REFERENCES=Path(os.environ['CRASHOUT_REFERENCE_ROOT'])
bpy.ops.wm.open_mainfile(filepath=str(R/'head-inspection.blend'));head=bpy.data.objects['FaceBuilderHead'];mesh=head.data
surface=BVHTree.FromPolygons([v.co for v in mesh.vertices],[list(p.vertices) for p in mesh.polygons])
bounds=[(min(v.co[i] for v in mesh.vertices),max(v.co[i] for v in mesh.vertices)) for i in range(3)];center=Vector([sum(a)/2 for a in bounds]);extent=max(b-a for a,b in bounds)*1.15
# Landmarks are recorded on orthographic clay views and paired with normalized reference coordinates.
# The affine projections preserve the editable 3D source and original FaceBuilder UVs.
def front_point(px,py):
 x=center.x+(px/1000-.5)*extent;z=center.z+(.5-py/1000)*extent
 hit,_,_,_=surface.ray_cast(Vector((x,-10,z)),Vector((0,1,0)))
 if hit is None:raise ValueError(('front landmark misses head',px,py))
 return hit
front_pairs=[((411,368),(424,745)),((586,368),(662,745)),((499,480),(545,879)),((434,555),(455,1004)),((561,555),(635,1004)),((498,665),(545,1158)),((304,490),(290,912)),((694,490),(809,912))]
F=np.array([[*front_point(*a),1] for a,b in front_pairs]);T=np.array([[b[0]/1086,1-b[1]/1448] for a,b in front_pairs]);coef=np.linalg.lstsq(F,T,rcond=None)[0]
print('FRONT_FIT_PIXEL_RMS',np.sqrt(np.mean(((F@coef-T)*[1086,1448])**2)),flush=True)
mat=bpy.data.materials.new('FaceBuilder projected skin');mat.use_nodes=True;n=mat.node_tree.nodes;n.clear();l=mat.node_tree.links
geo=n.new('ShaderNodeNewGeometry')
def mathnode(op,a,b=None):
 o=n.new('ShaderNodeMath');o.operation=op
 for i,v in enumerate([a,b]):
  if v is None:continue
  if hasattr(v,'is_output'):l.new(v,o.inputs[i])
  else:o.inputs[i].default_value=v
 return o.outputs[0]
def affine_texture(path,coeff):
 combine=n.new('ShaderNodeCombineXYZ')
 for axis in range(2):
  dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';l.new(geo.outputs['Position'],dot.inputs[0]);dot.inputs[1].default_value=tuple(coeff[:3,axis]);value=mathnode('ADD',dot.outputs['Value'],float(coeff[3,axis]));l.new(value,combine.inputs[axis])
 tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(path));tex.extension='EXTEND';l.new(combine.outputs['Vector'],tex.inputs['Vector']);return tex.outputs['Color']
def skin_color(color):
 sep=n.new('ShaderNodeSeparateColor');sep.mode='RGB';l.new(color,sep.inputs[0])
 valid=mathnode('MULTIPLY',mathnode('SUBTRACT',mathnode('SUBTRACT',sep.outputs['Red'],sep.outputs['Green']),.035),20)
 valid=mathnode('MINIMUM',mathnode('MAXIMUM',valid,0),1)
 mixskin=n.new('ShaderNodeMixRGB');l.new(valid,mixskin.inputs[0]);mixskin.inputs[1].default_value=(.417,.214,.135,1);l.new(color,mixskin.inputs[2]);return mixskin.outputs[0]
frontal=affine_texture(REFERENCES/'568367FE-C8E0-42D0-8EC5-3127CD85A3B4.png',coef)
def side_point(px,py,sign):
 y=center.y+(px/1000-.5)*extent;z=center.z+(.5-py/1000)*extent
 hit,_,_,_=surface.ray_cast(Vector((10*sign,y,z)),Vector((-sign,0,0)))
 if hit is None:raise ValueError(('side landmark misses head',px,py))
 return hit
clay=[(300,366),(202,463),(279,557),(350,646),(525,535),(550,455),(586,615)]
side_refs=[('right',1,'Untitled 80 2.png',(941,1672),[(611,572),(503,648),(552,748),(627,819),(853,712),(875,647),(776,795)]),('left',-1,'Untitled 86.png',(1122,1402),[(415,489),(484,552),(454,627),(410,681),(177,554),(162,489),(279,658)])]
sidecolors=[];side_coefficients={}
for name,sign,file,size,points in side_refs:
 A=np.array([[*side_point(*a,sign),1] for a in clay]);B=np.array([[x/size[0],1-y/size[1]] for x,y in points]);reduced=np.linalg.lstsq(A[:,1:],B,rcond=None)[0];cf=np.vstack([np.zeros((1,2)),reduced]);side_coefficients[name]=cf.tolist();print(name,'FIT_PIXEL_RMS',np.sqrt(np.mean(((A@cf-B)*size)**2)),flush=True)
 color=affine_texture(REFERENCES/file,cf)
 # Global gain brings the shaded indoor profiles toward the frontal exposure.
 gain=n.new('ShaderNodeMixRGB');gain.blend_type='MULTIPLY';gain.inputs[0].default_value=1;gain.inputs[2].default_value=(1.0,.98,.96,1) if sign==1 else (1.0,1.0,.98,1);l.new(color,gain.inputs[1]);sidecolors.append(skin_color(gain.outputs[0]))
sepn=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Normal'],sepn.inputs[0]);sepp=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Position'],sepp.inputs[0])
front=mathnode('POWER',mathnode('MAXIMUM',mathnode('MULTIPLY',sepn.outputs['Y'],-1),0),3)
right=mathnode('POWER',mathnode('MAXIMUM',sepn.outputs['X'],0),3)
left=mathnode('POWER',mathnode('MAXIMUM',mathnode('MULTIPLY',sepn.outputs['X'],-1),0),3)
absolute_x=mathnode('ABSOLUTE',sepp.outputs['X']);side_mask=mathnode('MULTIPLY',mathnode('SUBTRACT',absolute_x,.42),1/.22);side_mask=mathnode('MINIMUM',mathnode('MAXIMUM',side_mask,0),1)
right=mathnode('MULTIPLY',right,side_mask);left=mathnode('MULTIPLY',left,side_mask)
front_surface=mathnode('MINIMUM',mathnode('MAXIMUM',mathnode('MULTIPLY',mathnode('SUBTRACT',mathnode('MULTIPLY',sepp.outputs['Y'],-1),.1),3),0),1)
front=mathnode('MAXIMUM',front,mathnode('MULTIPLY',mathnode('MULTIPLY',mathnode('SUBTRACT',1,side_mask),.5),front_surface))
side_front=mathnode('MINIMUM',mathnode('MAXIMUM',mathnode('MULTIPLY',mathnode('SUBTRACT',.45,sepp.outputs['Y']),4),0),1)
right=mathnode('MULTIPLY',right,side_front);left=mathnode('MULTIPLY',left,side_front)
side_height=mathnode('MINIMUM',mathnode('MAXIMUM',mathnode('MULTIPLY',mathnode('ADD',sepp.outputs['Z'],.30),4),0),1)
right=mathnode('MULTIPLY',right,side_height);left=mathnode('MULTIPLY',left,side_height)
front_clean=skin_color(frontal);photo_mix=n.new('ShaderNodeMixRGB');lateral_mask=mathnode('MINIMUM',mathnode('MAXIMUM',mathnode('MULTIPLY',mathnode('SUBTRACT',absolute_x,.35),10),0),1);l.new(lateral_mask,photo_mix.inputs[0]);l.new(frontal,photo_mix.inputs[1]);l.new(front_clean,photo_mix.inputs[2]);frontal=photo_mix.outputs[0]
total=mathnode('ADD',mathnode('ADD',front,right),left);total=mathnode('MAXIMUM',total,.001)
# Normalize view weights. A low sum retains neutral skin on unseen rear surfaces.
colors=[]
for color,weight in [(frontal,front),(sidecolors[0],right),(sidecolors[1],left)]:
 scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';l.new(color,scale.inputs[0]);l.new(mathnode('DIVIDE',weight,total),scale.inputs[3]);colors.append(scale.outputs[0])
add=n.new('ShaderNodeVectorMath');add.operation='ADD';l.new(colors[0],add.inputs[0]);l.new(colors[1],add.inputs[1]);add2=n.new('ShaderNodeVectorMath');add2.operation='ADD';l.new(add.outputs[0],add2.inputs[0]);l.new(colors[2],add2.inputs[1])
mask=mathnode('MULTIPLY',mathnode('ADD',sepp.outputs['Z'],1.05),3);mask=mathnode('MINIMUM',mathnode('MAXIMUM',mask,0),1);coverage=mathnode('MINIMUM',mathnode('MULTIPLY',total,3),1);weight=mathnode('MULTIPLY',coverage,mask)
front_region=mathnode('MINIMUM',mathnode('MAXIMUM',mathnode('MULTIPLY',mathnode('SUBTRACT',mathnode('MULTIPLY',sepp.outputs['Y'],-1),.20),2.5),0),1)
upper_region=mathnode('MINIMUM',mathnode('MAXIMUM',mathnode('MULTIPLY',mathnode('ADD',sepp.outputs['Z'],.20),1/.30),0),1)
weight=mathnode('MULTIPLY',weight,mathnode('MAXIMUM',front_region,upper_region))
central_width=mathnode('MINIMUM',mathnode('MAXIMUM',mathnode('MULTIPLY',mathnode('SUBTRACT',.60,absolute_x),10),0),1)
central_front=mathnode('MINIMUM',mathnode('MAXIMUM',mathnode('MULTIPLY',mathnode('SUBTRACT',mathnode('MULTIPLY',sepp.outputs['Y'],-1),.40),5),0),1)
central_region=mathnode('MULTIPLY',central_width,central_front)
upper_safe=mathnode('MINIMUM',mathnode('MAXIMUM',mathnode('MULTIPLY',mathnode('ADD',sepp.outputs['Z'],.15),5),0),1)
weight=mathnode('MULTIPLY',weight,mathnode('MAXIMUM',central_region,upper_safe))
mix=n.new('ShaderNodeMixRGB');l.new(weight,mix.inputs[0]);mix.inputs[1].default_value=(.417,.214,.135,1);l.new(add2.outputs[0],mix.inputs[2])
# Skin is an independent asset: explicitly exclude photographed scalp hair,
# eyebrows and jewelry in head object space, rather than relying on hue tests.
def saturate(value):return mathnode('MINIMUM',mathnode('MAXIMUM',value,0),1)
def ellipse(cx,cz,rx,rz):
 dx=mathnode('DIVIDE',mathnode('SUBTRACT',absolute_x,cx),rx)
 dz=mathnode('DIVIDE',mathnode('SUBTRACT',sepp.outputs['Z'],cz),rz)
 return saturate(mathnode('MULTIPLY',mathnode('SUBTRACT',1,mathnode('ADD',mathnode('MULTIPLY',dx,dx),mathnode('MULTIPLY',dz,dz))),5))
# Above the front hairline and behind the temples, photographs contain hair.
hairline=mathnode('SUBTRACT',.68,mathnode('MULTIPLY',absolute_x,.45))
scalp=saturate(mathnode('MULTIPLY',mathnode('SUBTRACT',sepp.outputs['Z'],hairline),18))
brow=ellipse(.345,.555,.245,.145)
brow=mathnode('MULTIPLY',brow,saturate(mathnode('MULTIPLY',mathnode('SUBTRACT',-.65,sepp.outputs['Y']),8)))
stud=ellipse(.703,-.110,.050,.060)
exclusion=mathnode('MAXIMUM',scalp,brow)
# Neighboring forehead skin provides a clean replacement, with no drawn brows.
clean_coeff=coef.copy();clean_coeff[0,:]*=.12;clean_coeff[1,:]=0;clean_coeff[2,:]*=.08
clean_coeff[3,:]=np.array([0.51,1-625/1448])-clean_coeff[2,:]*.55
clean=skin_color(affine_texture(REFERENCES/'568367FE-C8E0-42D0-8EC5-3127CD85A3B4.png',clean_coeff))
cleanmix=n.new('ShaderNodeMixRGB');l.new(exclusion,cleanmix.inputs[0]);l.new(mix.outputs[0],cleanmix.inputs[1]);l.new(clean,cleanmix.inputs[2])
# Jewelry needs a small local lobe repair, not a forehead-colored ear patch.
ear_coeff=coef.copy();ear_coeff[3,:]+=coef[2,:]*.085
ear_skin=skin_color(affine_texture(REFERENCES/'568367FE-C8E0-42D0-8EC5-3127CD85A3B4.png',ear_coeff))
ear_mix=n.new('ShaderNodeMixRGB');l.new(stud,ear_mix.inputs[0]);l.new(cleanmix.outputs[0],ear_mix.inputs[1]);l.new(ear_skin,ear_mix.inputs[2])
emission=n.new('ShaderNodeEmission');l.new(ear_mix.outputs[0],emission.inputs['Color']);out=n.new('ShaderNodeOutputMaterial');l.new(emission.outputs[0],out.inputs['Surface']);head.data.materials.clear();head.data.materials.append(mat)
# Bake the native 3D material into the supplied UV layout; no photo is used as a billboard.
image=bpy.data.images.new('FaceBuilder head albedo',width=4096,height=4096,alpha=False);image.colorspace_settings.name='sRGB';target=n.new('ShaderNodeTexImage');target.image=image;n.active=target
bpy.ops.object.select_all(action='DESELECT');head.select_set(True);bpy.context.view_layer.objects.active=head
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=1;scene.render.bake.margin=16;bpy.ops.object.bake(type='EMIT');image.filepath_raw=str(R/'head-albedo.png');image.file_format='PNG';image.save()
# The review material uses the baked surface under scene lights.
n.clear();tex=n.new('ShaderNodeTexImage');tex.image=image;bsdf=n.new('ShaderNodeBsdfPrincipled');l.new(tex.outputs['Color'],bsdf.inputs['Base Color']);bsdf.inputs['Roughness'].default_value=.52;bsdf.inputs['Subsurface Weight'].default_value=.055;out=n.new('ShaderNodeOutputMaterial');l.new(bsdf.outputs[0],out.inputs['Surface'])
scene.cycles.samples=32
for name,offset in [('front',(0,-8,0)),('profile',(8,0,0)),('three-quarter',(4,-8,0))]:
 cam=scene.camera;cam.location=center+Vector(offset);cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(R/('textured-'+name+'.png'));bpy.ops.render.render(write_still=True)
for unused in list(bpy.data.images):
 if unused!=image and unused.source=='FILE' and unused.users==0:bpy.data.images.remove(unused)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'head-textured.blend'));(R/'photo-projection.json').write_text(json.dumps({'front_coefficients':coef.tolist(),'side_coefficients':side_coefficients,'front_points':F[:,:3].tolist(),'pixel_rms':float(np.sqrt(np.mean(((F@coef-T)*[1086,1448])**2))),'landmarks':front_pairs},indent=2))
