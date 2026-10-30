import json,struct
from pathlib import Path
p=Path(__file__).with_name('protagonist.glb');b=p.read_bytes();l=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+l]);binary=bytearray(b[20+l+8:])
for n in j['nodes']:
 if 'scale' in n:
  s=n['scale'];assert max(s)-min(s)<1e-4;n['scale']=[sum(s)/3]*3
for a in j['animations']:
 for ch in a['channels']:
  if ch['target']['path']!='scale':continue
  acc=j['accessors'][a['samplers'][ch['sampler']]['output']];view=j['bufferViews'][acc['bufferView']];offset=view.get('byteOffset',0)+acc.get('byteOffset',0);stride=view.get('byteStride',12)
  for i in range(acc['count']):
   s=struct.unpack_from('<3f',binary,offset+i*stride);assert max(s)-min(s)<1e-4;struct.pack_into('<3f',binary,offset+i*stride,*([sum(s)/3]*3))
j['animations'].sort(key=lambda a:['idle','walk','ride'].index(a['name']))
s=json.dumps(j,separators=(',',':')).encode();s+=b' '*(-len(s)%4);body=struct.pack('<I4s',len(s),b'JSON')+s+struct.pack('<I4s',len(binary),b'BIN\x00')+binary;p.write_bytes(struct.pack('<4sII',b'glTF',2,len(body)+12)+body)
