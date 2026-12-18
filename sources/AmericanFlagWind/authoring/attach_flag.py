"""Non-destructive, opt-in authoring hook; does not open/save any map or change any other object.
In an OPEN Blender file call attach(target_obj, nearby_flag_cloth_blend_path). Never auto-runs.
For the native game use the separate VICE rig, NOT the default static compound-mesh export.
"""
import bpy, os, hashlib, struct, math, pathlib
from mathutils import Vector
COLLECTION='Pajic | US flag cloth, animated'
MODIFIER='Pajic | Hide static cloth only'
CHILD='Pajic | Animated flag fabric'
SLOTS=('Diagonal landscape | warm pale stone','Diagonal landscape | pole brushed','Diagonal landscape | cloth blue','Diagonal landscape | cloth red','Diagonal landscape | cloth ivory')
FLAG_MESH='Diagonal landscape | foreground flag.001'
EXPECTED='d2ec6dfd579f9ef7eb7be2f455e5fb30c42f7ef6672924fab2235b01b02edc94'
def signature(mesh):
 h=hashlib.sha256()
 for mat in mesh.materials:h.update((mat.name if mat else 'null').encode()+b'\0')
 for p in mesh.polygons:
  h.update(struct.pack('<II',p.material_index,len(p.vertices)))
  for idx in p.vertices:
   h.update(struct.pack('<Ifff',idx,*mesh.vertices[idx].co))
 return h.hexdigest()
def attachment(mesh):
 co=[mesh.vertices[i].co for p in mesh.polygons if p.material_index in (2,3,4) for i in p.vertices]
 x=min(v.x for v in co);hoist=[v for v in co if abs(v.x-x)<.002]
 zlo=min(v.z for v in hoist);zhi=max(v.z for v in hoist)
 y=sum(v.y for v in hoist)/len(hoist)
 return Vector((x,y,zlo)), (zhi-zlo)/(2.12/1.9)
def attach(target,asset_path):
 if not target or target.type!='MESH' or target.data.name!=FLAG_MESH:raise ValueError('Select the original foreground flag prop, not a different scene object.')
 if tuple(m.name if m else None for m in target.data.materials)!=SLOTS or signature(target.data)!=EXPECTED:raise ValueError('The source flag/pole has changed; not touching it.')
 if any(c.get('pajic_flag_wind') for c in target.children) or target.modifiers.get(MODIFIER):raise ValueError('An animated flag is already attached. No duplicate created.')
 source=pathlib.Path(asset_path).resolve(strict=True);pivot,scale=attachment(target.data)
 if not .8<scale<1.2:raise ValueError('Unexpected existing hoist length; not touching it.')
 with bpy.data.libraries.load(str(source),link=False) as (a,b):
  if COLLECTION not in a.collections:raise ValueError('This is not the isolated Pajic cloth collection.')
  b.collections=[COLLECTION]
 col=b.collections[0]
 # Build the replacement and mask before enabling either; no edits to vertices/UVs/materials.
 child=group=mod=None
 try:
  group=bpy.data.node_groups.new('Pajic | hide original cloth material slots','GeometryNodeTree')
  group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
  group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
  inp=group.nodes.new('NodeGroupInput');out=group.nodes.new('NodeGroupOutput')
  delete=group.nodes.new('GeometryNodeDeleteGeometry');delete.domain='FACE';delete.mode='ALL'
  group.links.new(inp.outputs['Geometry'],delete.inputs['Geometry']);group.links.new(delete.outputs['Geometry'],out.inputs['Geometry'])
  selected=None
  for mat in list(target.data.materials)[2:5]:
   n=group.nodes.new('GeometryNodeMaterialSelection');n.inputs['Material'].default_value=mat
   if selected is None:selected=n.outputs['Selection']
   else:
    b=group.nodes.new('FunctionNodeBooleanMath');b.operation='OR';group.links.new(selected,b.inputs[0]);group.links.new(n.outputs['Selection'],b.inputs[1]);selected=b.outputs[0]
  group.links.new(selected,delete.inputs['Selection'])
  child=bpy.data.objects.new(CHILD,None);child['pajic_flag_wind']=True;child.empty_display_size=.035
  target.users_collection[0].objects.link(child);child.parent=target;child.location=pivot;child.scale=(scale,)*3
  child.instance_type='COLLECTION';child.instance_collection=col
  mod=target.modifiers.new(MODIFIER,'NODES');mod.node_group=group
  return child
 except Exception:
  if mod:target.modifiers.remove(mod)
  if child:bpy.data.objects.remove(child,do_unlink=True)
  if group:bpy.data.node_groups.remove(group)
  raise
def detach(target):
 mod=target.modifiers.get(MODIFIER);nodes=mod.node_group if mod and mod.type=='NODES' else None
 children=[c for c in target.children if c.get('pajic_flag_wind')]
 if not nodes or not children:raise ValueError('No complete replacement on this prop; nothing changed.')
 target.modifiers.remove(mod)
 for child in children:bpy.data.objects.remove(child,do_unlink=True)
 if nodes.users==0:bpy.data.node_groups.remove(nodes)

