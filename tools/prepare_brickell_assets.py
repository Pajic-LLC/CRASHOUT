import os
from pathlib import Path
from PIL import Image
import json,shutil,hashlib,random,math
R=Path(__file__).resolve().parent.parent;A=R/'assets';W=Path(os.environ['CRASHOUT_AUTHORING_ROOT'])/'work'
def uid(n):return f'c9000000-0000-4000-8000-{n:012x}'
for d in ['materials','textures','images','environments','shaders']:(A/d).mkdir(exist_ok=True)
if os.environ.get('CRASHOUT_ENGINE_SOURCE') and not (A/'shaders/vice_surface_v3.hlsl').exists():
 shutil.copyfile(Path(os.environ['CRASHOUT_ENGINE_SOURCE'])/'assets/shaders/vice_surface_v3.hlsl',A/'shaders/vice_surface_v3.hlsl')
textures={}
def texture(name,image,srgb=False):
 n=45000+len(textures);textures[name]=n
 image.convert('RGB').save(A/f'images/{name}.ppm')
 (A/f'textures/{name}.vtex').write_text(f'vice-texture-source 1\nid {uid(n)}\nimage "images/{name}.ppm"\ncolor_space {"srgb" if srgb else "linear"}\n')
 return n
texture('white',Image.new('RGB',(2,2),(255,255,255)),True)
texture('black',Image.new('RGB',(2,2),(0,0,0)))
texture('normal',Image.new('RGB',(2,2),(128,128,255)))
texture('orm',Image.new('RGB',(2,2),(255,255,255)))
for name in ['asphalt','concrete']:
 texture(name,Image.open(W/f'vendor/textures/{name}-color.jpg').resize((512,512)),True)
 texture(name+'-normal',Image.open(W/f'vendor/textures/{name}-normal.jpg').resize((512,512)))
 rough=Image.open(W/f'vendor/textures/{name}-roughness.jpg').convert('L').resize((512,512));texture(name+'-orm',Image.merge('RGB',(Image.new('L',rough.size,255),rough,Image.new('L',rough.size,0))))
texture('skin',Image.open(W/'vendor/system-assets/skins/young_caucasian_male/young_lightskinned_male_diffuse.png'),True)
texture('eyes',Image.open(W/'vendor/system-assets/eyes/materials/grey_eye.png').resize((256,256)),True)
# Woven fabric response has material detail without baking illumination into color.
rng=random.Random(77);im=Image.new('RGB',(128,128));px=im.load()
for y in range(128):
 for x in range(128):
  c=243+rng.randrange(8)-(6 if (x+y)%2 else 0);px[x,y]=(c,c,c)
texture('cotton',im,True)
texture('face-albedo',Image.open(R/'sources/head/head-albedo.png'),True)
texture('face-normal',Image.open(R/'sources/head/head-normal.png'))
texture('face-orm',Image.open(R/'sources/head/head-orm.png'))
texture('garment-normal',Image.open(W/'vendor/system-assets/clothes/male_casualsuit06/male_casualsuit06_normal.png').resize((2048,2048)))
texture('shorts-albedo',Image.open(R/'sources/outfit/shorts-albedo.png'),True)
texture('ocular-albedo',Image.open(R/'sources/eyes/ocular-albedo.png'),True)
texture('ocular-orm',Image.open(R/'sources/eyes/ocular-orm.png'))
# This stable ID is shared with bake_cockpit_surfaces.py's generated body normal.
textures['skin-normal']=45029
textures['skin-orm']=45055
textures['road-paint']=45035
materials={}
def material(name,color=(1,1,1),metallic=0,roughness=.8,tex='white',normal='normal',orm='orm',normal_scale=.65,fragment='vice_surface_fs'):
 n=40000+len(materials);materials[name]=n
 (A/f'materials/{name}.vmat').write_text(f'''vice-render-material 3
id {uid(n)}
shader "shaders/vice_surface_v3.hlsl"
vertex vice_surface_vs
fragment {fragment}
base_color {' '.join(map(str,color))} 1
metallic {metallic}
roughness {roughness}
base_color_texture {uid(textures[tex])}
normal_texture {uid(textures[normal])}
orm_texture {uid(textures[orm])}
emissive_texture {uid(textures['black'])}
normal_scale {normal_scale}
emissive_color 0 0 0
emissive_intensity 0
sampler linear linear linear repeat repeat repeat 4
''')
 return n
material('asphalt',roughness=1,tex='asphalt',normal='asphalt-normal',orm='asphalt-orm')
material('concrete',roughness=1,tex='concrete',normal='concrete-normal',orm='concrete-orm')
material('glazing',(.11,.23,.28),.75,.14)
material('metal',(.18,.21,.22),.8,.32)
material('paint',(1,1,1),.35,.22)
material('rubber',(.014,.017,.018),0,.7)
material('skin',(.76,.73,.71),roughness=1,tex='skin',normal='skin-normal',
         orm='skin-orm',normal_scale=.78,fragment='crashout_body_skin_fs')
material('eyes',roughness=.18,tex='eyes')
material('hair',(.055,.029,.014),0,.76)
material('tee',(.025,.027,.030),0,.86,tex='cotton',normal='garment-normal')
material('shorts',(1,1,1),0,.86,tex='shorts-albedo',normal='garment-normal')
material('stud',(.7,.73,.76),1,.12)
material('marking',(.85,.82,.72),0,.9,tex='road-paint',normal='asphalt-normal',normal_scale=.24)
material('hair-strands',(1,1,1),0,.82)
material('gold',(.56,.35,.10),1,.25)
material('socks',(.85,.86,.83),0,.95,tex='cotton')
material('face-skin',roughness=1,tex='face-albedo',normal='face-normal',orm='face-orm')
material('face-eyes',roughness=1,tex='ocular-albedo',orm='ocular-orm')
material('waistband',(1,1,1),roughness=.85,tex='cotton')
shutil.copyfile(W/'vendor/textures/afternoon.hdr',A/'images/afternoon.hdr')
(A/'environments/summer.venv').write_text(f'''vice-environment 1
id {uid(49000)}
image "images/afternoon.hdr"
color_space linear
scope global
intensity 0.55
background_intensity 0.65
rotation_degrees -88.96484375
irradiance_size 16 8
specular_size 1024 512
specular_mips 7
brdf_lut_size 32
samples 64
''')
(W/'brickell-material-ids.json').write_text(json.dumps(materials))
# Preserve hash provenance of the downloaded originals as well as cooked inputs.
manifest={str(p.relative_to(W/'vendor')):hashlib.sha256(p.read_bytes()).hexdigest() for p in (W/'vendor/textures').glob('*')}
manifest['makehuman_asset_pack']=hashlib.sha256((W/'vendor/makehuman_system_assets_cc0.zip').read_bytes()).hexdigest()
(R/'docs/third-party-assets.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(materials)
