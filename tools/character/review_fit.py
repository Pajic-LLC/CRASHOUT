"""Measure authored sock/vamp clearance across idle, walk and seated samples.

This verifies the modeled upper against the evaluated sock, not ground-contact
or soft textile simulation. Runtime sole/chain motion is reviewed separately.
"""
import bpy, os, json, math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(os.environ['CRASHOUT_AUTHORING_ROOT'])/'work/character-authoring'
bpy.ops.wm.open_mainfile(filepath=str(root/'protagonist-animated.blend'))
rig=bpy.data.objects['ProtagonistRig'];report=[]
for action in ['idle','walk','ride']:
    rig.animation_data.action=bpy.data.actions[action]
    end=30 if action=='walk' else 60
    for frame in range(0,end+1,5):
        bpy.context.scene.frame_set(frame);bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
        for side in ['l','r']:
            sock=bpy.data.objects['Socks_'+side];strap=bpy.data.objects['SlideStrap_'+side]
            se=sock.evaluated_get(deps);sm=se.to_mesh()
            for modifier in strap.modifiers:
                if modifier.type in ['SOLIDIFY','BEVEL']:modifier.show_viewport=False
            bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
            te=strap.evaluated_get(deps);tm=te.to_mesh();inv=te.matrix_world.inverted()
            bvh=BVHTree.FromPolygons([inv@se.matrix_world@v.co for v in sm.vertices],[tuple(p.vertices) for p in sm.polygons])
            # Evaluate the original fitted midsurface; thickness is outward.
            clearances=[]
            # Measure along the fitted foot's up direction. A world-vertical ray
            # at toe-off can hit the shin instead of the surface under the vamp.
            delta=rig.pose.bones['foot_'+side].matrix@rig.data.bones['foot_'+side].matrix_local.inverted()
            up=((inv@rig.matrix_world).to_3x3()@delta.to_3x3()@Vector((0,0,1))).normalized()
            for vertex in tm.vertices:
                hit,_,_,_=bvh.ray_cast(vertex.co+up*.03,-up,.08)
                if hit is not None:clearances.append((vertex.co-hit).dot(up)*rig.scale.x)
            se.to_mesh_clear()
            te.to_mesh_clear()
            if clearances:
                report.append({'clip':action,'frame':frame,'side':side,'min_vamp_clearance_m':min(clearances)})
assert report,'No sock/vamp samples'
minimum=min(v['min_vamp_clearance_m'] for v in report)
(root/'fit-review.json').write_text(json.dumps({'ok':minimum>.002,'min_vamp_clearance_m':minimum,'samples':report},indent=2)+'\n')
assert minimum>.002,('Sock intersects modeled vamp',minimum)
print('MINIMUM_VAMP_CLEARANCE_METRES',minimum)
