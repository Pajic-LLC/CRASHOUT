"""Author the First Block's royal and cabbage palms in their local render space."""

import math
from random import Random


def guid(value):
    return f"c9000000-0000-4000-8000-{value:012x}"


def blade(mesh, rows, color):
    """A folded leaf with a centre ridge and UVs along the individual blade."""
    for i, (low, high) in enumerate(zip(rows, rows[1:])):
        v0, v1 = i / (len(rows) - 1), (i + 1) / (len(rows) - 1)
        for side in range(2):
            u0, u1 = side * .5, (side + 1) * .5
            for points, uv in (
                ((low[side], high[side], high[side + 1]), ((u0, v0), (u0, v1), (u1, v1))),
                ((low[side], high[side + 1], low[side + 1]), ((u0, v0), (u1, v1), (u1, v0))),
            ):
                first = len(mesh.v)
                mesh.tri(points, color)
                for j, (u, v) in enumerate(uv[:len(mesh.v) - first]):
                    mesh.v[first + j] = (*mesh.v[first + j][:9], u, v)


def royal_crown(mesh):
    random = Random(162)
    for count, reach, rise, fall, phase in ((11, 2.95, .52, 1.43, .1),
                                            (9, 2.55, 1.10, .78, .43),
                                            (5, 1.75, 1.62, .30, .71)):
        for i in range(count):
            angle = i * math.tau / count + phase + random.uniform(-.16, .16)
            length = reach * random.uniform(.80, 1.12)
            bend = random.uniform(-.28, .32)
            ca, sa = math.cos(angle), math.sin(angle)

            def position(t, side=0, drop=0):
                x, z = length*t, side + bend*t*t
                y = .09 + rise*math.sin(t*1.63) - fall*t*t + drop
                return (ca*x - sa*z, y, sa*x + ca*z)

            blade(mesh, [[position(t, lateral*.030*(1.06-t), .01*(lateral == 0))
                          for lateral in (-1, 0, 1)] for t in (0, .23, .46, .69, .88, 1)],
                  (.15, .20, .078))
            for side in (-1, 1):
                for k in range(17):
                    start = .21 + k*.043 + random.uniform(-.012, .012)
                    span = .73*math.sin(math.pi*start)**.72*random.uniform(.79, 1.13)
                    sweep = random.uniform(.10, .18)
                    width = random.uniform(.036, .055) * (1.1-.55*start)
                    intensity = random.uniform(.83, 1.18)
                    palette = (.108, .173, .073)
                    if rise < .6 and random.random() < .13:
                        palette = (.225, .181, .074)
                    rows = []
                    for t, profile in ((0, .03), (.35, .92), (.71, .76), (1, .015)):
                        depth = -.29*t*t*span
                        rows.append([position(start+sweep*t+edge*width*profile,
                                              side*span*t, depth+.028*profile*(edge == 0))
                                     for edge in (-1, 0, 1)])
                    blade(mesh, rows, tuple(channel*intensity for channel in palette))


def sabal_crown(mesh):
    random = Random(218)
    for leaf in range(14):
        angle = leaf * 2.39996 + random.uniform(-.13, .12)
        ca, sa = math.cos(angle), math.sin(angle)
        spread = random.uniform(.79, 1.15)
        rise = max(-.75, .78 - leaf*.117) + random.uniform(-.15, .16)

        def position(x, y, z):
            return (ca*x-sa*z, y, sa*x+ca*z)

        shoulder = .93*spread
        blade(mesh, [[position(shoulder*t, t*rise, w*.034*(1.15-t))
                      for w in (-1, 0, 1)] for t in (0, .35, .7, 1)], (.18, .219, .087))
        for k in range(17):
            ray = (k-8)*.135
            length = spread*(1.05-.24*abs(ray))*random.uniform(.89, 1.10)
            rows = []
            for t, width in ((0, 0), (.36, .035), (.71, .064), (1, .001)):
                ridge = .049*t*(1.1-t)
                x = shoulder + math.cos(ray)*length*t
                y = rise + .30*t - (.40+.18*abs(ray))*t*t
                z = math.sin(ray)*length*t
                rows.append([position(x, y+lift, z+offset) for lift, offset in
                             ((0, -width*spread), (ridge, 0), (0, width*spread))])
            color = random.uniform(.82, 1.13)
            blade(mesh, rows, (.126*color, .185*color, .092*color))


def trunk_mesh(mesh, royal):
    # Current trunk entities scale local y by six metres. The upper royal
    # crownshaft is compressed into the upper fifth of the same silhouette.
    sides = 20
    height = -.5
    stations = []
    for i in range(39):
        t = i / 39
        height = -.5 + t
        radius = (.55 - .13*t if royal else .50 - .15*t) + .105*math.exp(-t*45)
        radius += (.011 if royal else .033)*math.sin(i*2.77)
        stations.append((height, radius))
    stations.append((.5, .34 if royal else .38))
    for i, ((lo, r0), (hi, r1)) in enumerate(zip(stations, stations[1:])):
        for j in range(sides):
            def point(k, y, r):
                a = k*math.tau/sides
                return (r*math.cos(a), y, r*math.sin(a))
            color = (.94, .92, .86) if royal else (.79, .67, .51)
            if royal and i > 32:
                color = (.42, .65, .38)
            tone = 1 + (.048 if royal else .11)*math.sin(i*1.44+j*.6)
            first = len(mesh.v)
            mesh.quad([point(j,lo,r0),point(j,hi,r1),point(j+1,hi,r1),point(j+1,lo,r0)],
                      tuple(v*tone for v in color))
            for n, u in enumerate((j,j,j+1,j,j+1,j+1)):
                vertex = mesh.v[first+n]
                mesh.v[first+n] = (*vertex[:9], u/sides, (vertex[1]+.5)*4)


SABAL_TRUNK, SABAL_CROWN = 0x4d430, 0x4d431


def author_palms(mesh_type):
    for name, id_, author in (("palm", 1007, royal_crown), ("trunk", 1006, lambda m: trunk_mesh(m, True)),
                               ("sabal-crown", SABAL_CROWN, sabal_crown),
                               ("sabal-trunk", SABAL_TRUNK, lambda m: trunk_mesh(m, False))):
        mesh = mesh_type(name, id_)
        author(mesh)
        mesh.save()


def update_world(path):
    source = path.read_text().splitlines()
    layouts = (
        (False, 6.10, 1.04, .83), (True, 5.32, .92, 1.93),
        (False, 6.48, 1.05, 2.8), (True, 5.78, .90, .43),
        (True, 5.16, .96, 2.15), (False, 6.38, 1.10, .26),
        (True, 5.66, .90, 1.63), (False, 6.11, .99, 2.89),
    )
    plants = {guid(0x4e55+2*i+j): (i, layout, j) for i, layout in enumerate(layouts) for j in (0, 1)}
    trunk_entities = {guid(0x4d440+i) for i in range(len(layouts))}
    resources = [f"resource {guid(SABAL_TRUNK)}", f"resource {guid(SABAL_CROWN)}"]
    result = [source[0], *resources]
    for line in source[1:]:
        if line in resources:
            continue
        parts = line.split()
        if parts and parts[0] == "entity" and parts[1] in trunk_entities:
            continue
        current = plants.get(parts[1]) if parts and parts[0] == "entity" else None
        if current is None:
            result.append(line)
            continue
        index, (sabal, height, width, yaw), crown = current
        if crown:
            parts = parts[:7]
            parts[4] = str(height)
            mesh = SABAL_CROWN if sabal else 1007
            result.append(" ".join(parts) +
                          f" transform 0 {math.sin(yaw/2):.7f} 0 {math.cos(yaw/2):.7f} {width} 1 {width}" +
                          f" resource render_mesh {guid(mesh)} resource render_material {guid(0x9c5e)}")
        else:
            result.append(line.split(" resource ", 1)[0])
            x, z, region = parts[3], parts[5], parts[6]
            length = height - .18
            y = .18 + length/2
            scale = .48 if sabal else .61
            mesh = SABAL_TRUNK if sabal else 1006
            result.append(f"entity {guid(0x4d440+index)} spatial {x} {y:.4f} {z} {region}" +
                          f" transform 0 0 0 1 {scale} {length:.4f} {scale}" +
                          f" resource render_mesh {guid(mesh)} resource render_material {guid(0x9c56)}")
    path.write_text("\n".join(result)+"\n")
