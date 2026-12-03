import { normalise } from './asset.mjs';

const white = {color: [1, 1, 1]};
const concreteRepeat = 1.8;
const soilTint = [.20, .104, .049];

const difference = (a, b) => a.map((value, i) => value - b[i]);
const cross = (a, b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];

function roundedRectangle(halfWidth, halfDepth, radius) {
    const points = [];
    for (let corner = 0; corner < 4; corner++) {
        const start = corner * Math.PI / 2;
        const sx = corner === 0 || corner === 3 ? 1 : -1;
        const sz = corner < 2 ? 1 : -1;
        const cx = sx * (halfWidth - radius);
        const cz = sz * (halfDepth - radius);
        for (let step = 0; step <= 12; step++) {
            const angle = start + step * Math.PI / 24;
            points.push([cx + radius * Math.cos(angle), cz + radius * Math.sin(angle)]);
        }
        const next = (corner + 1) % 4;
        const nextX = (next === 0 || next === 3 ? 1 : -1) * (halfWidth - radius);
        const nextZ = (next < 2 ? 1 : -1) * (halfDepth - radius);
        const angle = start + Math.PI / 2;
        const divisions = corner % 2 ? 10 : 24;
        for (let step = 1; step < divisions; step++) {
            const fraction = step / divisions;
            points.push([
                cx + (nextX - cx) * fraction + radius * Math.cos(angle),
                cz + (nextZ - cz) * fraction + radius * Math.sin(angle),
            ]);
        }
    }
    return points;
}

export function addPrecastPlanter(mesh, toWorld, index) {
    // Outside, foot reveal, taper, rolled lip, inside, then the soil line.
    // Local metres match the existing cocoplum root height and planter envelope.
    const profile = [
        [.899,.421,.099,.009,.62], [.922,.446,.108,.028,.66],
        [.928,.452,.111,.067,.69], [.927,.450,.110,.088,.70],
        [.944,.465,.118,.105,.75], [.957,.473,.123,.167,.86],
        [.986,.490,.135,.674,.99], [.996,.499,.140,.753,1.0],
        [.989,.493,.137,.777,1.0], [.973,.478,.130,.793,1.05],
        [.889,.396,.110,.798,1.02], [.870,.380,.105,.784,.95],
        [.866,.376,.102,.748,.81], [.859,.369,.101,.711,.78],
    ];
    const loops = profile.map(([x,z,r]) => roundedRectangle(x,z,r));
    const count = loops[0].length;
    const rim = loops[9];
    const distances = [0];
    for (let j = 0; j < count; j++) {
        const [x,z] = rim[j], [nx,nz] = rim[(j+1)%count];
        distances.push(distances.at(-1) + Math.hypot(nx-x,nz-z));
    }

    const chip = 44 + index * 9;
    const tone = .94 + (index * 7 % 9) * .011;
    const point = (ring, j) => {
        const [x,z] = loops[ring][j%count];
        const falloff = Math.max(0, 1 - Math.abs(j%count-chip) / 1.5);
        const depth = ring >= 8 && ring <= 11 ? (.011 + index * .001) * falloff : 0;
        return [x*(1-depth*.53), profile[ring][3]-depth, z*(1-depth*.53)];
    };
    const rotated = list => list.map(toWorld);
    function face(points, uv, tint) {
        const positions = rotated(points);
        const normal = normalise(cross(difference(positions[1],positions[0]), difference(positions[2],positions[0])));
        mesh.addFace(positions.map((position,i) => ({position, normal, uv:uv[i], vertexColor:tint[i]})),white);
    }
    const tint = (ring,j) => {
        const edge = profile[ring][4];
        const stain = 1 - .08 * (1 - edge) * Math.cos(distances[j] * 9 + index);
        const finish = Math.min(1, tone*edge*stain);
        return [finish,finish,finish*.985];
    };
    for (let r = 0; r < profile.length-1; r++) {
        for (let j = 0; j < count; j++) {
            const points = [point(r,j),point(r+1,j),point(r+1,j+1),point(r,j+1)];
            const uv = r === 9
                ? points.map(([x,,z]) => [(x+index*.417)/concreteRepeat,-z/concreteRepeat])
                : [j,j,j+1,j+1].map((vertex,k) => [
                    (distances[vertex]+index*.417)/concreteRepeat,
                    -points[k][1]/concreteRepeat,
                ]);
            face(points,uv,[tint(r,j),tint(r+1,j),tint(r+1,j+1),tint(r,j+1)]);
        }
    }

    const bed = loops.at(-1).map(([x,z],j) => [
        x, .736 + .007 * Math.cos(j*.83+index) * Math.cos(j*.19), z,
    ]);
    const soilUv = ([x,,z]) => [(x+index*.417)*.95,-z*.95];
    for (let j = 0; j < count; j++) {
        const points = [[0,.749,0],bed[(j+1)%count],bed[j]];
        face(points,points.map(soilUv),points.map(() => soilTint));
    }

    let state = Math.imul(index+1,2654435761) >>> 0;
    const sample = () => {
        state = (Math.imul(state,1664525)+1013904223) >>> 0;
        return state/4294967296;
    };
    for (let chipIndex = 0; chipIndex < 108; chipIndex++) {
        const x = (sample()-.5)*1.54, z = (sample()-.5)*.62;
        const y = .742 + .006 * sample();
        const angle = sample() * 2*Math.PI;
        const width = .009+.013*sample(), length = .018+.040*sample();
        const cs=Math.cos(angle), sn=Math.sin(angle);
        const shape = [[-length,-width,0],[-length,width,0],[length*.67,width*.7,0],[length,-width*.6,0],[0,0,.006+.008*sample()]];
        const vertices = shape.map(([u,v,h]) => [x+u*cs-v*sn,y+h,z+u*sn+v*cs]);
        const color = soilTint.map(n => n*(1.05+.75*sample()));
        for (let j = 0; j < 4; j++) {
            const points = [vertices[j],vertices[(j+1)%4],vertices[4]];
            face(points,points.map(soilUv),points.map(() => color));
        }
    }
}
