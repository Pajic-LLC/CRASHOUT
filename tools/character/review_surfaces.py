"""Check authoring integrity; this cannot accept likeness or image quality."""
import bpy, os, json, math, bmesh
from pathlib import Path
from mathutils import Vector
root=Path(os.environ['CRASHOUT_AUTHORING_ROOT'])/'work/character-authoring'
bpy.ops.wm.open_mainfile(filepath=str(root/'protagonist-animated.blend'))
rig=bpy.data.objects['ProtagonistRig'];bones=set(rig.data.bones.keys());topology={}
assert all(name in bpy.data.actions for name in ['idle','walk','ride'])
for ob in bpy.context.scene.objects:
    if ob.type!='MESH':continue
    topology[ob.name]={'vertices':len(ob.data.vertices),'polygons':len(ob.data.polygons)}
    assert all(math.isfinite(c) for v in ob.data.vertices for c in v.co),ob.name
    if not ob.get('runtime_export',True):continue
    if any(m.type=='ARMATURE' for m in ob.modifiers):
        valid={g.index for g in ob.vertex_groups if g.name in bones}
        assert all(any(g.group in valid and g.weight>0 for g in v.groups) for v in ob.data.vertices),('Unweighted vertex',ob.name)
    elif ob.parent_type=='BONE':assert ob.parent==rig and ob.parent_bone in bones,ob.name
ocular=bpy.data.objects['FaceBuilderEyes'];half=len(ocular.data.vertices)//2
centers=[sum((v.co for v in list(ocular.data.vertices)[start:start+half]),Vector())/half for start in [0,half]]
normal_tests=[p.normal.dot(p.center-centers[0 if p.vertices[0]<half else 1])>0 for p in ocular.data.polygons if p.area>1e-10]
assert all(normal_tests),'Inward ocular normals'
assert len(ocular.data.uv_layers)>0,'Missing independent ocular UVs'
report={'ok':True,'visual_acceptance':False,'weighted_surfaces_checked':True,'ocular_outward_fraction':sum(normal_tests)/len(normal_tests),'topology':topology}
(root/'surface-review.json').write_text(json.dumps(report,indent=2)+'\n')
(root/'topology.json').write_text(json.dumps(topology,indent=2)+'\n')
print('SURFACE_INTEGRITY_PASSED')
