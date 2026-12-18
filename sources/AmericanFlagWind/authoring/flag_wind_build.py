"""Narrow opt-in asset bridge for the original foreground flag. Safe for non-Blender staging."""
from pathlib import Path
import math
SOURCE_SHA='d2ec6dfd579f9ef7eb7be2f455e5fb30c42f7ef6672924fab2235b01b02edc94'
SOURCE_MESH='Diagonal landscape | foreground flag.001'
SOURCE_OBJECT='Display | Diagonal landscape | foreground flag'
RIG='f4000000-0000-4000-8000-000000000213'
MESH='b4000000-0000-4000-8000-000061000213'
MAT='f5000000-0000-4000-8000-000000000005'
OWNER='f2000000-0000-4000-8000-000000000213'
PART='d2000000-0000-4000-8000-000061000213'
def flag_spec(obj,found):
    if obj.name!=SOURCE_OBJECT or getattr(obj.data,"name",None)!=SOURCE_MESH:return None
    import attach_flag
    from mathutils import Matrix
    if (attach_flag.signature(obj.data)!=SOURCE_SHA or tuple(m.name if m else None for m in obj.data.materials)!=attach_flag.SLOTS
        or any(m.name!=attach_flag.MODIFIER for m in obj.modifiers)):
        print("US flag geometry or stack differs from the supported prop: leaving original fabric untouched.");return None
    if found:raise RuntimeError("Flag identity is ambiguous; refusing to export two flags.")
    # Original geometry remains in Blender; only the exporter skips its three fabric slots.
    local,fit=attach_flag.attachment(obj.data)
    if not 0.8<fit<1.2:raise RuntimeError("Foreground flag hoist outside the supported size")
    yup=Matrix.Rotation(-math.pi/2,4,'X')
    pose=yup@obj.matrix_world@Matrix.Translation(local)@Matrix.Scale(fit,4)@yup.inverted()
    pos,q,s=pose.decompose()
    if min(s)<=0 or max(s)-min(s)>.0001:raise RuntimeError("Foreground flag scaling isn't uniform")
    fmt=lambda seq:[float(f"{v:.9g}") for v in seq]
    spec=dict(revision=1,source=SOURCE_SHA,position=fmt(pos),rotation=fmt((q.x,q.y,q.z,q.w)),scale=float(s.x))
    found.append(spec);return spec
def skip_face(spec,material_index):
    return spec is not None and material_index in (2,3,4)
def install_native_bindings(kit,flag,inputs,resources,rows):
    """Materialize only prop asset inputs and two ECS rows, never load a level here."""
    if flag is None:return False
    if flag.get("revision")!=1 or flag.get("source")!=SOURCE_SHA:raise RuntimeError("Unknown native flag descriptor")
    pos,rot,s=flag['position'],flag['rotation'],float(flag['scale'])
    if len(pos)!=3 or len(rot)!=4 or not all(math.isfinite(v) for v in [*pos,*rot,s]) or not(s>0 and abs(sum(x*x for x in rot)-1)<1e-4):
        raise ValueError("Invalid flag pose")
    if {MAT,RIG,MESH}&resources or any(row.startswith(('entity '+OWNER+' ','entity '+PART+' ')) for row in rows):
        raise ValueError("Flag resource or entity ID already in use")
    kit=Path(kit); v=kit/'vice'
    pkg={'assets/meshes/pajic_flag/flag.vmesh':v/'flag.vmesh','assets/character/pajic_flag/flag.vrig':v/'flag.vrig','assets/materials/pajic_flag/flag.vmat':v/'materials'/'flag.vmat'}
    for name in ('normal','one','orm'):
        for ext in ('png','vtex'):
            f='textures/pajic_flag/'+name+'.'+ext;pkg['assets/'+f]=v/f
    if 'assets/shaders/vice_gpu_pbr_surface.hlsl' not in inputs:raise ValueError("The native flag needs the stock VICE PBR shader")
    if pkg.keys()&inputs.keys():raise ValueError("Flag asset paths already registered; not overwriting")
    payload={k:path.read_bytes() for k,path in pkg.items()}
    fmt=lambda a:' '.join(format(n,'.9g') for n in a)
    where='spatial '+fmt(pos)+' 1 transform '+fmt([*rot,s,s,s])
    newrows=[f'entity {OWNER} {where} animation {RIG} 0 0 1 1 1',
             f'entity {PART} {where} rig_part {OWNER} 96 resource render_mesh {MESH} resource render_material {MAT}']
    inputs.update(payload);resources.update((RIG,MESH,MAT));rows.extend(newrows);return True

