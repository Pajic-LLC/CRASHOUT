"""Author the south crossing and its sidewalk and gutter details in metres."""
import math
from random import Random


STREET_EDGE, LANDING = 6.0, 7.8
SIDEWALK_EDGE = 12.6
STREET_HEIGHT, WALK_HEIGHT = .032, .18
START, END = -13.0, 57.0
CROSSING_START, CROSSING_END = -8.8, -5.2


def guid(number):
    return f'c9000000-0000-4000-8000-{number:012x}'


def ramp_height(x):
    return STREET_HEIGHT + (x - STREET_EDGE) * (WALK_HEIGHT - STREET_HEIGHT) / (LANDING - STREET_EDGE)


def surface(mesh, side, x0, x1, z0, z1, y0, y1, color):
    points = [(side*x0, y0, z0), (side*x0, y0, z1), (side*x1, y1, z1), (side*x1, y1, z0)]
    mesh.quad(points if side > 0 else points[::-1], color)


def intervals(start, end, spacing):
    count = round((end - start) / spacing)
    edges = [start + (end - start) * i / count for i in range(count + 1)]
    return zip(edges, edges[1:])


def sidewalk(mesh, side):
    random = Random(2027 + side)
    # A shallow bed behind the joints prevents view-dependent holes in the pavement.
    def panels(x_parts, z_ranges):
        for x0, x1 in x_parts:
            for start, end in z_ranges:
                mesh.box((side*(x0+x1)/2, .084, (start+end)/2), (x1-x0, .168, end-start), (.48,.44,.37))
                for z0, z1 in intervals(start, end, 1.75):
                    tone = random.uniform(.79,.99)
                    surface(mesh, side, x0+.0035, x1-.0035, z0+.004, z1-.004,
                            WALK_HEIGHT, WALK_HEIGHT, (tone,tone*.98,tone*.95))

    panels([(LANDING,9.40),(9.40,11),(11,SIDEWALK_EDGE)], [(START,END)])
    panels([(6.20,LANDING)], [(START,CROSSING_START),(CROSSING_END,END)])

    for start, end in ((START,CROSSING_START),(CROSSING_END,END)):
        for z0,z1 in intervals(start,end,1.65):
            color=(.86,.84,.81)
            z0,z1=z0+.003,z1-.003
            surface(mesh,side,6.0,6.025,z0,z1,.038,.148,(.68,.64,.58))
            surface(mesh,side,6.025,6.065,z0,z1,.148,WALK_HEIGHT,color)
            surface(mesh,side,6.065,6.205,z0,z1,WALK_HEIGHT,WALK_HEIGHT,color)

    surface(mesh,side,STREET_EDGE,LANDING,CROSSING_START,CROSSING_END,
            STREET_HEIGHT,WALK_HEIGHT,(.83,.81,.78))
    for z, reverse in ((CROSSING_START,False),(CROSSING_END,True)):
        points=[(side*STREET_EDGE,STREET_HEIGHT,z),(side*LANDING,WALK_HEIGHT,z),
                (side*STREET_EDGE,WALK_HEIGHT,z)]
        mesh.tri(points[::-1] if reverse != (side > 0) else points,(.75,.71,.64))

    # Channel gives curb runoff a defined path to the sculpted drain openings.
    drains = drain_positions(side)
    edges=[START,*[edge for z in drains for edge in (z-.33,z+.33)],END]
    for z0,z1 in zip(edges[::2],edges[1::2]):
        surface(mesh,side,5.64,6.0,z0,z1,.034,.038,(.58,.55,.50))
    for z in drains:
        surface(mesh,side,5.64,6.0,z-.33,z+.33,.034,.035,(.19,.17,.15))


def drain_positions(side):
    return (-9.82, 6.35, 24.2, 40.3) if side < 0 else (-4.1, 12.3, 31.6, 46.8)


def details(tactile, iron, paint, asphalt):
    for side in (-1,1):
        for tile_z in (-8.40,-7.70,-7.00,-6.30,-5.60):
            x0,x1=6.095,6.67
            surface(tactile,side,x0,x1,tile_z-.345,tile_z+.345,
                    ramp_height(x0)+.004,ramp_height(x1)+.004,(.65,.365,.028))
            for row in range(8):
                z=tile_z+(row-3.5)*.082
                for column in range(7):
                    x=6.135+column*.082
                    tactile.cylinder((side*x,ramp_height(x)+.009,z),.013,.011,
                                      (.72,.425,.036),sides=8)
        for z in drain_positions(side):
            x=side*5.82
            iron.box((x,.035,z),(.32,.007,.642),(.22,.20,.16))
            for x_offset in (-.149,.149):
                iron.box((x+x_offset,.045,z),(.023,.023,.650),(.63,.52,.42))
            for z_offset in (-.309,.309):
                iron.box((x,.045,z+z_offset),(.32,.023,.027),(.70,.59,.49))
            for bar in range(11):
                iron.box((x,.044,z+(bar-5)*.052),(.29,.021,.022),(.56,.48,.38))
        z = -9.33 if side > 0 else -4.64
        surface(paint,side,.35,5.45,z-.166,z+.166,.041,.041,(.77,.75,.71))

    for x,z,width,length in [(-2.8,-10.9,1.22,2.2),(2.45,7.9,1.10,3.25),(-2.65,25.2,1.35,2.75)]:
        # Two cuts outline the rolled patch and the darker hand-sealed edge.
        perimeter=[(-.46,-.5),(-.52,-.21),(-.47,.31),(-.41,.49),(.45,.5),(.50,.20),(.47,-.46)]
        outer=[(x+u*width,.033,z+v*length) for u,v in perimeter]
        inner=[(x+u*(width-.08),.034,z+v*(length-.10)) for u,v in perimeter]
        for i,p in enumerate(outer):
            j=(i+1)%len(outer)
            asphalt.quad([p,outer[j],inner[j],inner[i]],(.63,.60,.57))
            asphalt.tri([(x,.034,z),inner[i],inner[j]],(.83,.81,.78))
        iron.cylinder((x,.035,z),.365,.010,(.36,.29,.22),sides=32)
        iron.cylinder((x,.044,z),.318,.014,(.67,.56,.45),sides=32)
        for i in range(-4,5):
            width=2*math.sqrt(.295**2-(i*.051)**2)
            iron.box((x,.053,z+i*.051),(width,.008,.014),(.41,.36,.29))


def refresh_world(lines):
    meshes=[(0xd310,0x9c61),(0xd311,0x9c43),(0xd312,0x9c4c),(0xd313,0x9c40)]
    ids=set(range(0x7640,0x764a)) | {0x4e20,0x4e33}
    replaced={guid(i) for i in ids}
    resources={'resource '+guid(mesh) for mesh,_ in meshes} | {'resource '+guid(0x9c61)}
    lines=[line for line in lines if line not in resources and
           not (line.startswith('entity ') and line.split()[1] in replaced)]
    lines[1:1]=sorted(resources)

    def collider(entity, x, y, z, width, height, depth, rotation=0):
        return (f'entity {guid(entity)} spatial {x:.8g} {y:.8g} {z:.8g} 1 '
                f'transform 0 0 {math.sin(rotation/2):.8g} {math.cos(rotation/2):.8g} '
                f'{width:.8g} {height:.8g} {depth:.8g} rigid_box static .5 .5 .5 0 0 0 0 0 0 .85 0 discrete solid')

    for i,side in enumerate((-1,1)):
        root=0x4e20 if side<0 else 0x4e33
        lines.append(collider(root,side*(LANDING+SIDEWALK_EDGE)/2,.09,22,4.8,.18,70))
        for j,(a,b) in enumerate(((START,CROSSING_START),(CROSSING_END,END))):
            lines.append(collider(0x7640+i*3+j,side*6.9,.09,(a+b)/2,1.8,.18,b-a))
        rise=WALK_HEIGHT-STREET_HEIGHT
        angle=side*math.atan2(rise,LANDING-STREET_EDGE)
        lines.append(collider(0x7642+i*3,side*6.9+math.sin(angle)*.045,
                     (STREET_HEIGHT+WALK_HEIGHT)/2-math.cos(angle)*.045,-7,
                     math.hypot(1.8,rise),.09,CROSSING_END-CROSSING_START,angle))
    for index,(mesh,material) in enumerate(meshes):
        lines.append(f'entity {guid(0x7646+index)} spatial 0 0 0 1 resource render_mesh {guid(mesh)} resource render_material {guid(material)}')
    return lines
