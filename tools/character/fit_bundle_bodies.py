"""Build lightweight Arcade pedestrians from the supplied human topology."""
import argparse
from math import cos, sin
from pathlib import Path
import shlex
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from sculpt_tyler import ROOT, engine_point, smoothstep

MALE="GEO-body_male_realistic"
FEMALE="GEO-body_female_realistic"
# Skin, shirt, trousers, shoes and hair in linear RGB.
OUTFITS=(
    (FEMALE, (.35,.211,.144),(.17,.264,.231),(.097,.086,.070),(.044,.040,.033),(.042,.024,.015)),
    (MALE, (.43,.278,.194),(.301,.112,.065),(.056,.083,.127),(.134,.122,.105),(.075,.042,.023)),
    (MALE, (.227,.137,.092),(.045,.054,.049),(.132,.117,.093),(.037,.038,.036),(.034,.022,.017)),
    (FEMALE, (.54,.339,.220),(.074,.123,.160),(.206,.151,.094),(.107,.098,.086),(.174,.091,.049)),
    (MALE, (.306,.186,.122),(.188,.201,.159),(.074,.095,.098),(.061,.048,.046),(.048,.030,.022)),
    (MALE, (.241,.146,.090),(.087,.097,.164),(.095,.085,.071),(.15,.14,.13),(.031,.023,.018)),
    (FEMALE, (.446,.291,.200),(.251,.127,.090),(.080,.119,.105),(.093,.074,.062),(.080,.044,.029)),
    (FEMALE, (.351,.213,.144),(.085,.164,.116),(.180,.161,.111),(.060,.057,.050),(.039,.025,.019)),
)


def original(path):
    with bpy.data.libraries.load(str(path),link=False) as (source,target):
        if MALE not in source.objects or FEMALE not in source.objects:
            raise ValueError("The expected realistic body assets are absent")
        target.objects=[MALE,FEMALE]
    return dict(zip((MALE,FEMALE),target.objects,strict=True))


def fitted(source,height,arm_factor,leg_shift):
    mesh=source.data.copy()
    floor=min(v.co.z for v in mesh.vertices)
    ceiling=max(v.co.z for v in mesh.vertices)
    scale=height/(ceiling-floor)
    for vertex in mesh.vertices:
        x,y,z=vertex.co
        side=1 if x>=0 else -1
        span=abs(x)
        arm=smoothstep(.184,.29,span)*smoothstep(.64,.79,z)
        x=side*(span-(span-.169)*arm*arm_factor)
        x-=side*leg_shift*(1-smoothstep(.32,.73,z))
        z=(z-floor)*scale
        vertex.co=(x*scale,(y+.015)*scale,z)
    mesh.update()
    return mesh


def weights(point,source):
    x,_,z=point
    side="left" if x<0 else "right"
    arms=smoothstep(.161,.246,abs(source.x))*smoothstep(.63,.75,source.z)
    legs=1-smoothstep(.85,1.02,z)
    knee=smoothstep(.45,.61,z)
    hands=1-smoothstep(1.00,1.17,z)
    shoulder=1-smoothstep(1.365,1.469,z)
    head=smoothstep(1.37,1.50,z)
    return (
        (f"{side}_thigh",(1-arms)*legs*knee),
        (f"{side}_shin",(1-arms)*legs*(1-knee)),
        (f"{side}_upper_arm",arms*shoulder*(1-hands)),
        (f"{side}_forearm",arms*shoulder*hands),
        ("head",(1-arms)*(1-legs)*head),
        ("chest",arms*(1-shoulder)+(1-arms)*(1-legs)*(1-head)*smoothstep(1.00,1.31,z)),
        ("hips",(1-arms)*(1-legs)*(1-head)*(1-smoothstep(1.00,1.31,z))),
    )


def surface(index,point,raw):
    x,y,z=point
    arm=abs(raw.x)>.225 and raw.z>.69
    hairline=1.57+.042*(1-smoothstep(-.09,.030,y))+.033*min(1,abs(x)*11)
    if z>hairline:
        return 4,.004
    if z<.098:
        return 3,.005
    if arm:
        wearing_sleeve=z>(1.11,1.19,.91,1.07,1.13,1.02,1.21,1.16)[index]
        return (1,.007) if wearing_sleeve else (0,0)
    if z<(.975,.969,1.005,1.023,.98,.986,1.004,1.014)[index]:
        return 2,.008+.003*sin(z*47)*cos(y*38)
    if z<(1.403,1.37,1.421,1.334,1.39,1.40,1.377,1.348)[index]:
        return 1,.009+.002*sin(z*60+x*19)
    return 0,0


def actors(sources,stage,start):
    recipe=(ROOT/"assets/character/character.vrig").read_text().splitlines()
    nodes=[shlex.split(row)[1] for row in recipe if row.startswith("node ")]
    binding=next(row.split() for row in recipe if row.startswith("skin 11 "))
    joint_count=int(binding[2])
    end=4+17*joint_count
    slots={nodes[int(binding[4+i*17])]:i for i in range(joint_count)}
    for index,(key,*palette) in enumerate(OUTFITS[start:],start):
        source=sources[key]
        body=fitted(source,(1.665,1.73,1.708,1.61,1.79,1.74,1.69,1.62)[index],.61,.044 if index!=0 else .025)
        coords=[v.co.copy() for v in body.vertices]
        zoning=[surface(index,v.co,raw.co) for v,raw in zip(body.vertices,source.data.vertices,strict=True)]
        for v,(material,thickness) in zip(body.vertices,zoning,strict=True):
            v.co+=v.normal*thickness
        body.update()
        body.calc_loop_triangles()
        mesh_id=f"c9000000-0000-4000-8000-{8500+index*2:012x}"
        rig_id=f"c9000000-0000-4000-8000-{8501+index*2:012x}"
        with (stage/f"pedestrian-{index}.vmesh").open("w") as output:
            output.write(f"vice-mesh-source 2\nvirtual_geometry dense\nname pedestrian-{index}\nid {mesh_id}\n")
            for i,(v,(material,_)) in enumerate(zip(body.vertices,zoning,strict=True)):
                contrast=.90+.10*cos(coords[i].z*13+coords[i].x*17)
                rgb=[channel*contrast for channel in palette[material]]
                data=(*engine_point(v.co),*rgb,*engine_point(v.normal),0,0)
                output.write("vertex "+" ".join(f"{v:.8g}" for v in data)+"\n")
            for triangle in body.loop_triangles:
                output.write("triangle "+" ".join(map(str,triangle.vertices))+"\n")
        influence=[]
        for p,raw in zip(coords,source.data.vertices,strict=True):
            joints=sorted(((weight,slots[bone]) for bone, weight in weights(p,raw.co) if weight>.0001),
                          reverse=True)[:4]
            total=sum(weight for weight,_ in joints)
            row=[(slot,weight/total) for weight,slot in joints]+[(0,0)]*(8-len(joints))
            influence.extend(f"{slot} {weight:.9g}" for slot,weight in row)
        newskin=" ".join([*binding[:3],str(len(coords)),*binding[4:end],*influence])
        rows=[]
        for row in recipe:
            row = newskin if row.startswith("skin 11 ") else row
            rows.append(row.replace("c9000000-0000-4000-8000-0000000007d0",rig_id)
                           .replace("c9000000-0000-4000-8000-0000000007d1",mesh_id))
        (stage/f"pedestrian-{index}.vrig").write_text("\n".join(rows)+"\n")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle",type=Path,required=True)
    parser.add_argument("--runtime",type=Path,required=True)
    parser.add_argument("--start",type=int,choices=range(len(OUTFITS)),default=0)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    args.runtime.mkdir(parents=True,exist_ok=True)
    sources=original(args.bundle)
    actors(sources,args.runtime,args.start)
