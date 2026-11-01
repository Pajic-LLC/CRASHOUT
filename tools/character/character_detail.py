"""High resolution authoring surfaces and separately articulated necklace links."""
import bpy, bmesh, math, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from groom_character import parent_bone
from groom_character import mesh_object


def finish_character(rig, body, base, scale, root):
    # Preserve UVs/weights while adding actual silhouette/deformation resolution.
    for ob,levels in [(body,1),(base,1),(bpy.data.objects['Tee'],2),(bpy.data.objects['Shorts'],2)]:
        bpy.context.view_layer.objects.active=ob
        bpy.ops.object.select_all(action='DESELECT');ob.select_set(True)
        armatures=[m for m in ob.modifiers if m.type=='ARMATURE']
        for m in armatures:m.show_viewport=False
        sub=ob.modifiers.new('Surface resolution','SUBSURF');sub.levels=levels
        bpy.ops.object.modifier_move_up(modifier=sub.name)
        # Apply before skinning, retain editable authoring topology/UVs.
        bpy.ops.object.modifier_apply(modifier=sub.name)
        for m in armatures:m.show_viewport=True
    # Fit the loose source shirt to the already shaped anatomical base. Preserve
    # a few millimetres of garment clearance instead of inflating the torso.
    tee=bpy.data.objects['Tee']
    anatomy=BVHTree.FromPolygons([v.co for v in base.data.vertices],
        [tuple(p.vertices) for p in base.data.polygons])
    fit=[]
    for vertex in tee.data.vertices:
        hit,normal,_,distance=anatomy.find_nearest(vertex.co)
        if hit is None or distance>.065/scale:continue
        signed=(vertex.co-hit).dot(normal)
        clearance=.004/scale
        if signed>clearance:
            before=signed*scale
            vertex.co-=normal*(signed-clearance)*.88
            fit.append((before,(vertex.co-hit).dot(normal)*scale))
    (root/'work/character-authoring/tee-fit.json').write_text(json.dumps({
        'vertices_fitted':len(fit),'max_before_m':max(v[0] for v in fit),
        'max_after_m':max(v[1] for v in fit),'clearance_target_m':.004},indent=2))
    tee.data.update()
    # Restrained cloth compression folds, with matching surface UVs retained.
    for name in ['Tee','Shorts']:
        ob=bpy.data.objects[name]
        ob.data.update()
        for v in ob.data.vertices:
            z=v.co.z*scale
            if name=='Tee':
                waist=max(0,1-abs(z-1.04)/.14)
                side=max(0,1-abs(abs(v.co.x*scale)-.15)/.06)
                displacement=.0018*waist*math.sin(z*155+v.co.x*18)+.0012*side*math.sin(z*210+v.co.y*35)
            else:
                displacement=.0015*math.sin(v.co.x*155+v.co.y*40)*max(0,1-abs(z-.88)/.18)
            v.co+=v.normal*displacement/scale
    from garment_occlusion import mask_covered_body
    removed=mask_covered_body(body,bpy.data.objects['Tee'],scale)
    print('FITTED_GARMENT_OCCLUSION_FACES',removed,flush=True)
    shorts=bpy.data.objects['Shorts']
    clothmat=shorts.data.materials[0];clothmat.use_nodes=True
    color_node=clothmat.node_tree.nodes.new('ShaderNodeVertexColor');color_node.layer_name='Color'
    clothmat.node_tree.links.new(color_node.outputs['Color'],clothmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    attr=shorts.data.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='POINT')
    for v,d in zip(shorts.data.vertices,attr.data):
        x,z=abs(v.co.x*scale),v.co.z*scale
        color=(.015,.23,.27)
        if x>.17:color=(.016,.020,.065)
        if .165<x<.171 or .192<x<.197:color=(.48,.62,.65)
        if z<.559 or z>.956:color=(.032,.018,.080)
        if .556<z<.562:color=(.25,.48,.55)
        d.color=(*color,1)
    # Separate patterned underwear band, visible between tee and shorts.
    verts,faces,colors=[],[],[]
    palette=[(.48,.15,.025),(.025,.19,.31),(.48,.35,.035),(.18,.025,.09),(.04,.24,.13)]
    for row in range(5):
        z=(.978+.035*row/4)/scale
        for j in range(128):
            a=math.tau*j/128
            verts.append(Vector((.160*math.cos(a),-.025+.102*math.sin(a),z*scale))/scale)
            tone=palette[(j//5+row*2)%len(palette)] if row in [1,2,3] else (.38,.40,.34)
            colors.append((*tone,1))
            if row:
                n=row*128+j;p=(row-1)*128+j;k=(j+1)%128
                faces.append((p,(row-1)*128+k,row*128+k,n))
    bandmat=bpy.data.materials.new('Patterned waistband');bandmat.diffuse_color=(1,1,1,1);bandmat.use_nodes=True
    color_node=bandmat.node_tree.nodes.new('ShaderNodeVertexColor');color_node.layer_name='Color'
    bandmat.node_tree.links.new(color_node.outputs['Color'],bandmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    band=mesh_object('Waistband',verts,faces,bandmat,colors);band.parent=rig
    group=band.vertex_groups.new(name='pelvis');group.add(list(range(len(verts))),1,'REPLACE')
    mod=band.modifiers.new('Skin','ARMATURE');mod.object=rig
    from necklace_character import build_necklace
    build_necklace(rig,scale,bpy.data.objects['Tee'])
    # Keep a complete anatomical base before outfit occlusion. Replace its old
    # head below the same neck transition, rather than exporting two faces.
    minimum=min(v.co.z for v in bpy.data.objects['FaceBuilderHead'].data.vertices)
    bm=bmesh.new();bm.from_mesh(base.data)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,plane_co=(0,0,minimum+.01/scale),plane_no=(0,0,1),clear_inner=False,clear_outer=True)
    bm.to_mesh(base.data);bm.free();base.parent=rig
    modifier=base.modifiers.new('Skin','ARMATURE');modifier.object=rig
    # Actual topology counts are recorded; subdivision is not a claim of sculpt detail.
    report={ob.name:{'vertices':len(ob.data.vertices),'polygons':len(ob.data.polygons)} for ob in bpy.data.objects if ob.type=='MESH'}
    (root/'work/character-authoring/topology.json').write_text(json.dumps(report,indent=2))
