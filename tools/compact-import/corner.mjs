import { readFileSync, writeFileSync } from 'node:fs';
import { root, Surface } from './asset.mjs';
import { dressFloralRoom, floralFixtures } from './floral-room.mjs';

const shops = JSON.parse(readFileSync(new URL('corner.json', import.meta.url)));
const id = (value) => 'c9000000-0000-4000-8000-' + value.toString(16).padStart(12, '0');
const mesh = new Surface('brickell-corner', id(51017));
const sidewalk = new Surface('brickell-arcade-pavers', id(51026));
const finishNames = ['cream', 'sand', 'green', 'clay', 'maroon', 'navy', 'frame',
    'paver', 'curb', 'iron', 'wood', 'glass', 'celadon', 'fern', 'grout', 'bronze', 'canvas'];
const roomFinishes = ['limestone', 'oak', 'chalk', 'opal', 'vase', 'leaf', 'rose', 'pollen', 'ivory'];
const finishes = Object.fromEntries([
    ...finishNames.map((name, i) => [name, [(i % 12) * 128, 1024 + 128 * Math.floor(i / 12), 128, 128]]),
    ...roomFinishes.map((name, i) => [name, [(i % 8) * 128, 640 + 128 * Math.floor(i / 8), 128, 128]]),
]);
const sign = (id) => [1024, id * 192, 512, 192];
const white = { color: [1, 1, 1] };
const glassMaterial = id(40031);
const glassPanels = [];
const subtract = (a, b) => a.map((x, i) => x - b[i]);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];

function panel(frame, points, finish, cut = [0, 0, 1, 1], surface = {}) {
    const position = points.map(frame);
    const normal = cross(subtract(position[1], position[0]), subtract(position[2], position[0]));
    const [x, y, w, h] = typeof finish === 'string' ? finishes[finish] : finish;
    const [left, top, right, bottom] = cut;
    const uv = surface.uv ?? [[left, bottom], [right, bottom], [right, top], [left, top]];
    const origin = surface.normals ? frame([0,0,0]) : null;
    mesh.addFace(position.map((p, index) => {
        const n = origin ? subtract(frame(surface.normals[index]), origin) : normal;
        const length = Math.hypot(...n);
        return { position: p, normal: n.map((component) => component / length),
            uv: [(x + 5 + uv[index][0] * (w - 10)) / 1536,
                 (y + 5 + uv[index][1] * (h - 10)) / 1280] };
    }), white);
}

function box(frame, [x, y, z], [w, h, d], finish) {
    const a = x - w / 2, b = x + w / 2, c = y - h / 2, e = y + h / 2;
    const f = z - d / 2, g = z + d / 2;
    for (const face of [
        [[a,c,g],[b,c,g],[b,e,g],[a,e,g]], [[b,c,f],[a,c,f],[a,e,f],[b,e,f]],
        [[b,c,g],[b,c,f],[b,e,f],[b,e,g]], [[a,c,f],[a,c,g],[a,e,g],[a,e,f]],
        [[a,e,g],[b,e,g],[b,e,f],[a,e,f]], [[a,c,f],[b,c,f],[b,c,g],[a,c,g]],
    ]) panel(frame, face, finish);
}

function arcadeDownlight(x, z) {
    const frame = ([u,y,d]) => [x+u,y,z+d];
    const segments = 32;
    const profile = [
        [3.554,.162], [3.526,.162,'iron'], [3.508,.143,'iron'],
        [3.482,.143,'iron'], [3.469,.130,'bronze'], [3.469,.104,'bronze'],
        [3.479,.093,'iron'], [3.473,.067,'opal'],
    ];
    const rings = profile.map(([y,radius]) => Array.from({length: segments}, (_, i) => {
        const angle = i * 2 * Math.PI / segments;
        return [radius*Math.cos(angle),y,radius*Math.sin(angle)];
    }));
    for (let i = 0; i < segments; i++) {
        const next = (i+1) % segments;
        for (let edge = 1; edge < rings.length; edge++) {
            const above = rings[edge-1], below = rings[edge];
            panel(frame,[above[i],above[next],below[next],below[i]],profile[edge][2]);
        }
        panel(frame,[rings.at(-1)[i],rings.at(-1)[next],[0,3.468,0]],'opal');
    }
    for (const u of [-.116,.116])
        box(frame,[u,3.466,0],[.012,.005,.012],'frame');
}

// A glazed face with a shallow bevel. The dark bed shows through the joints.
function tile(frame, x, y, width, height, finish) {
    const bevel = .007;
    const rim = [[x-width/2,y-height/2,.195],[x+width/2,y-height/2,.195],
        [x+width/2,y+height/2,.195],[x-width/2,y+height/2,.195]];
    const face = [[x-width/2+bevel,y-height/2+bevel,.211],[x+width/2-bevel,y-height/2+bevel,.211],
        [x+width/2-bevel,y+height/2-bevel,.211],[x-width/2+bevel,y+height/2-bevel,.211]];
    panel(frame, face, finish);
    for (let i = 0; i < rim.length; i++) {
        const next = (i + 1) % rim.length;
        panel(frame, [rim[i],rim[next],face[next],face[i]], finish);
    }
}

function floralFrontage(frame, half, door, doorHalf) {
    for (const [left, right] of [[-half+.20, door-doorHalf], [door+doorHalf, half-.20]]) {
        box(frame, [(left+right)/2,.379,.177],[right-left,.292,.043],'grout');
        const count = Math.ceil((right - left) / .28);
        const pitch = (right - left) / count;
        for (let row=0; row<2; row++) {
            for (let index=0; index<count; index++) {
                const finish = (index*7 + row*3 + count) % 11 < 3 ? 'fern' : 'celadon';
                tile(frame,left+(index+.5)*pitch,.312+row*.129,pitch-.009,.121,finish);
            }
        }
        box(frame,[(left+right)/2,.536,.172],[right-left,.049,.149],'bronze');
    }

    const canopyHalf = 1.67;
    const start = door - canopyHalf, step = 2 * canopyHalf / 12;
    for (let strip=0; strip<12; strip++) {
        const a = start + strip*step, b = a+step;
        const finish = strip % 2 === 0 ? 'canvas' : 'green';
        panel(frame, [[a,2.441,1.14],[b,2.441,1.14],[b,2.805,.25],[a,2.805,.25]], finish);
        panel(frame, [[b,2.426,1.14],[a,2.426,1.14],[a,2.79,.25],[b,2.79,.25]], finish);
        const middle = (a+b)/2;
        panel(frame, [[a,2.333,1.145],[b,2.333,1.145],[b,2.435,1.145],[a,2.435,1.145]], finish);
        panel(frame, [[a,2.333,1.145],[middle,2.295,1.145],[b,2.333,1.145]], finish);
        box(frame, [a,2.442,1.142],[.017,.035,.026],'bronze');
    }
    for (const edge of [start,start+2*canopyHalf]) {
        box(frame,[edge,2.41,.70],[.055,.072,.89],'bronze');
        box(frame,[edge,2.55,.27],[.074,.31,.06],'bronze');
    }
    // Brass weather strip and folded door leaves sit outside the clear opening.
    box(frame,[door,.191,.04],[2*doorHalf,.015,.28],'bronze');
    for (const side of [-1,1]) {
        const jamb = door + side * (doorHalf + .052);
        box(frame,[jamb,1.22,-.30],[.106,2.04,.29],'bronze');
        box(frame,[jamb,1.11,-.154],[.033,.27,.052],'iron');
    }
}

function displayRoom(frame, half, door, shop) {
    const room = half - .34;
    box(frame, [0, .19, -2.4], [room * 2, .08, 4.75], 'paver');
    box(frame, [0, 2.81, -2.4], [room * 2, .12, 4.75], 'cream');
    box(frame, [0, 1.54, -4.8], [room * 2, 2.65, .14], shop.finish);
    for (const side of [-1, 1]) {
        box(frame, [side * room, 1.53, -2.52], [.13, 2.63, 4.55], shop.finish);
        box(frame, [side * (room - .04), .268, -2.52], [.12, .10, 4.55], 'frame');
    }
    if (shop.shop !== 1) {
        box(frame, [0, 2.75, -1.8], [4.4, .08, .16], 'iron');
        box(frame, [0, 2.70, -1.8], [4.2, .025, .10], 'cream');
    }
    const right = (room + door + .62) / 2;
    if (shop.shop === 1) {
        dressFloralRoom((center,size,finish) => box(frame,center,size,finish),
            (points,finish,surface) => panel(frame,points,finish,undefined,surface), room);
        for (const x of [-3.1, 1.8, 3.6])
            box(frame, [x,.32,-2.01],[.88,.12,.84],'wood');
    } else if (shop.shop === 2) {
        box(frame, [door,.60,-2.52],[1.46,.76,.83],'green');
        box(frame, [door,1.00,-2.52],[1.54,.055,.89],'wood');
        box(frame, [door+.33,1.10,-2.39],[.30,.19,.24],'iron');
        box(frame, [door+.33,1.219,-2.39],[.22,.041,.14],'frame');
    } else {
        box(frame, [right, .63, -1.32], [3.36,.81,.76], 'navy');
        box(frame, [right, 1.06, -1.32], [3.44,.07,.84], 'wood');
        for (let drawer = 0; drawer < 5; drawer++) {
            const x = right + (drawer - 2)*.63;
            box(frame, [x,.64,-.928], [.59,.46,.04], 'iron');
            box(frame, [x,.75,-.89], [.20,.022,.053], 'frame');
        }
    }
}

function frontage(side, z, width, finish, shop) {
    const frame = ([u, y, depth]) => [side * (11.98 - depth), y, z + side * u];
    const half = width / 2;
    const cafe = shop?.shop === 0;
    const floral = shop?.shop === 1;
    const openEntry = cafe || floral;
    const door = floral ? -1 : shop?.shop % 2 ? -1.5 : 1.3;
    const doorHalf = cafe ? .78 : floral ? .70 : .62;
    const front = (left, bottom, right, top, depth, surface, cut) =>
        panel(frame, [[left,bottom,depth],[right,bottom,depth],[right,top,depth],[left,top,depth]], surface, cut);
    // A shallow reveal with separate sill, lintel, returns and framed storefronts.
    if (openEntry) {
        for (const [left, right] of [[-half, door - doorHalf], [door + doorHalf, half]]) {
            box(frame, [(left + right) / 2, floral ? .375 : .31, 0],
                [right - left, floral ? .30 : .25, .30], finish);
        }
    } else {
        box(frame, [0, .38, 0], [width, .40, .32], finish);
    }
    box(frame, [0, 3.36, 0], [width, .71, .34], finish);
    for (const edge of [-1, 1]) {
        box(frame, [edge * (half - .17), 1.77, 0], [.34, 2.9, .40], finish);
        box(frame, [edge * (half - .34), 1.79, -.13], [.11, 2.43, .43], 'frame');
    }
    if (!openEntry) box(frame, [0, .58, .14], [width - .63, .07, .32], 'frame');
    if (!shop) {
        front(-half + .31, .58, half - .31, 3.05, -.25, 'iron');
        for (let i = 0; i < 14; i++)
            box(frame, [0, .67 + i * .166, -.19], [width - .66, .027, .06], i % 4 ? 'iron' : 'frame');
        return;
    }
    const glazing = new Surface('storefront-glass-' + shop.shop, id(51104 + shop.shop));
    const glassOrigin = frame([0,1.62,-.17]);
    const glassNormal = [-side,0,0];
    const glassPane = (left, right, bottom, top) => {
        const geometry = [
            [left,bottom,[0,1]], [right,bottom,[1,1]],
            [right,top,[1,0]], [left,top,[0,0]],
        ];
        glazing.addFace(geometry.map(([u,y,uv]) => ({
            position: subtract(frame([u,y,-.17]), glassOrigin),
            normal: glassNormal,
            uv,
        })), white);
    };

    const edges = [-half + .34, door - doorHalf, door + doorHalf, half - .34];
    for (let i = 0; i < edges.length; i++) {
        box(frame, [edges[i], 1.63, -.08], [.075, 2.16, .33], floral ? 'bronze' : 'frame');
        if (i === edges.length - 1) continue;
        const left = edges[i], right = edges[i + 1];
        if (!openEntry || i !== 1) glassPane(left, right, cafe ? .437 : floral ? .53 : .60, 2.70);
        if (cafe) continue;
        if (i === 1) {
            box(frame, [door, 2.38, -.12], [1.20,.06,.13], 'frame');
            if (floral) {
                glassPane(left, right, 2.41, 2.70);
                continue;
            }
            box(frame, [door, 1.52, -.12], [1.20,.05,.13], 'frame');
        }
        const sections = i === 1 ? 1 : Math.ceil((right - left) / 1.52);
        for (let j = 1; j < sections; j++)
            box(frame, [left + (right - left) * j / sections, 1.65, -.10], [.045, 2.12, .19], shop.sign);
        box(frame, [(left + right) / 2, 2.29, -.08], [right - left, .055, .26], 'frame');
    }
    glazing.write();
    glassPanels.push({surface: glazing, origin: glassOrigin, entity: id(30124 + shop.shop)});
    box(frame, [0, 2.71, -.025], [width - .63, .095, .32], 'frame');
    if (cafe) {
        box(frame, [door, .188, .12], [1.58, .014, .46], 'iron');
        for (const u of [-half+.52, half-.56]) {
            for (let fold = 0; fold < 3; fold++) {
                const x = u + (fold - 1) * .10;
                box(frame, [x, 1.42, -.24], [.045, 2.41, .47], 'frame');
                box(frame, [x, 2.60, -.24], [.10, .07, .49], 'iron');
            }
        }
    } else if (!floral) {
        box(frame, [door, .377, .12], [1.31, .33, .46], 'frame');
        box(frame, [door + .41, 1.17, .12], [.065, .29, .10], 'iron');
    }
    box(frame, [0, 3.13, .18], [width - .66, .58, .16], shop.sign);
    const plaque = Math.min(3.9, width - 1.1) / 2;
    front(-plaque, 2.89, plaque, 3.37, .266, sign(shop.shop));
    if (floral) {
        floralFrontage(frame, half, door, doorHalf);
    } else {
        // Canopy pitched into the arcade, with individual welded brackets.
        const a = half - .62;
        panel(frame, [[-a,2.46,1.11],[a,2.46,1.11],[a,2.78,.16],[-a,2.78,.16]], shop.canopy);
        box(frame, [0, 2.41, 1.07], [2 * a, .15, .10], shop.canopy);
        for (let u = -a + .15; u < a; u += 1.5)
            box(frame, [u, 2.36, .76], [.045, .09, .57], 'frame');
    }

    if (!cafe) displayRoom(frame, half, door, shop);
    if (shop.shop === 2) {
        for (let n = 0; n < 6; n++) {
            const x = 3.1 + (n % 3) * .57, y = .31 + Math.floor(n / 3) * .24;
            box(frame, [x, y, 1.49], [.51, .22, .42], n % 2 ? 'wood' : 'green');
            for (let slat = 0; slat < 2; slat++)
                box(frame, [x, y - .065 + slat * .105, 1.713], [.49, .033, .025], 'frame');
        }
    }
}

for (const shop of shops) frontage(shop.side, shop.z, shop.width, shop.finish, shop);

function shopBlock(side) {
    const main = ([u, y, depth]) => [side * (11.98 - depth), y, .75 + side * u];
    const corner = ([u, y, depth]) => [side * 17.5 - u, y, -10.82 - depth];
    // Each shop has its own shell. Leave the shared building core behind its display room.
    box(main, [0, 1.91, -8.95], [23.2, 3.46, 4.5], 'sand');
    box(main, [0, 5.73, -5.45], [23.2, 4.2, 11.5], side > 0 ? 'sand' : 'cream');
    box(main, [0, 7.92, -5.25], [23.55, .26, 11.8], 'cream');
    box(main, [0, 4.15, .22], [23.55, .31, .43], 'cream');
    box(main, [0, 6.03, .17], [23.3, .13, .35], 'cream');
    for (let bay = -8.9; bay < 10; bay += 3.55) {
        box(main, [bay, 5.6, .235], [2.83, 2.25, .33], 'frame');
        box(main, [bay, 5.65, .428], [2.62, 1.97, .095], 'glass');
        box(main, [bay, 5.56, .50], [.055, 1.96, .075], 'frame');
        box(main, [bay, 5.09, .50], [2.7, .061, .07], 'frame');
        box(main, [bay, 4.61, .54], [2.96, .10, .33], 'cream');
        box(main, [bay + 1.72, 5.72, .28], [.16, 3.05, .40], 'cream');
    }
    for (const u of [-4.4, -1.7, 1, 3.7]) {
        box(corner, [u, 1.05, .14], [2.27, 1.43, .29], 'cream');
        box(corner, [u, 2.36, .17], [2.27, .98, .34], 'frame');
        box(corner, [u, 2.37, .36], [2.12, .82, .047], 'glass');
        box(corner, [u, 5.65, .18], [2.24, 2.2, .36], 'frame');
        box(corner, [u, 5.65, .38], [2.05, 1.99, .065], 'glass');
        box(corner, [u, 5.65, .44], [.07, 1.98, .085], 'frame');
    }
    box(corner, [0, 3.02, .26], [11.5, .19, .50], 'cream');
    box(corner, [0, 6.79, .19], [11.5, .13, .34], 'cream');
}

const arcadeFloor = .184;
const drainNear = 9.55, drainFar = 9.81, drainLength = .60;
const westDrains = [9.7, 17.45, 23.05];
const street = (p) => p;

function arcadePaving(side, near, far, start, end) {
    const a = side > 0 ? near : -far, b = side > 0 ? far : -near;
    sidewalk.addFace([[a,start],[a,end],[b,end],[b,start]].map(([x,z]) => ({
        position:[x,arcadeFloor,z], normal:[0,1,0], uv:[x/1.8,-z/1.8],
    })),white);
}

function arcadeDrain(z) {
    const x = -(drainNear + drainFar) / 2;
    const width = drainFar - drainNear;
    const rim = .022;
    box(street, [x, arcadeFloor-.003, z], [width, .004, drainLength], 'iron');
    for (const side of [-1, 1]) {
        box(street, [x+side*(width-rim)/2, arcadeFloor, z], [rim, .006, drainLength], 'bronze');
        box(street, [x, arcadeFloor, z+side*(drainLength-rim)/2], [width-2*rim, .006, rim], 'bronze');
    }
    for (let i = 1; i < 15; i++) {
        const slot = z + (i/15-.5)*(drainLength-2*rim);
        box(street, [x, arcadeFloor, slot], [width-2*rim, .006, .016], 'frame');
    }
}

for (const side of [-1, 1]) {
    shopBlock(side);
    // Keep the existing walk envelope and world-aligned UVs. Cut the west
    // rain line at its three flush drains.
    let start = -12.985;
    for (const z of side === -1 ? westDrains : []) {
        const rimStart = z-drainLength/2, rimEnd = z+drainLength/2;
        arcadePaving(side,9.4,11.976,start,rimStart);
        arcadePaving(side,9.4,drainNear,rimStart,rimEnd);
        arcadePaving(side,drainFar,11.976,rimStart,rimEnd);
        arcadeDrain(z);
        start = rimEnd;
    }
    arcadePaving(side,9.4,11.976,start,56.985);
    arcadePaving(side,11.976,12.588,-12.985,-10);
    arcadePaving(side,11.976,12.588,2,56.985);
    const bays = side === -1 ? [24.5, 35.5, 46.5] : [19.5, 30.5, 41.5, 52.5];
    bays.forEach((z, index) => frontage(side, z, 10.75, index % 2 ? 'sand' : 'cream'));
    for (const z of [-6, 1, 8, 15, 22, 29, 36, 43, 50, 57]) {
        box(street, [side * 10.4, .37, z], [.56, .38, .56], 'sand');
        box(street, [side * 10.4, 1.95, z], [.456, 3, .456], 'cream');
        box(street, [side * 10.4, 3.48, z], [.52, .17, .52], 'sand');
    }
    const northWarningZ = 55.6;
    box(street, [side * 6.65, .19, northWarningZ], [1.14, .018, 1.24], 'curb');
    for (let i = -3; i <= 3; i++)
        for (let j = -4; j <= 4; j++)
            box(street, [side * 6.65 + .14 * i, .206, northWarningZ + .12 * j], [.044, .014, .044], 'curb');
    // A paved apron closes the open foreground under the backdrop blocks.
    for (let x = 4; x < 27; x += 2.1)
        for (let z = -30; z <= -21; z += 2.1)
            box(street, [side * x, .07, z], [2.075, .14, 2.075], 'paver');
}

// The concrete soffit starts at 3.55 m. Place the spots below the recessed lens.
const arcadeFixtures = [
    [-10.93,3.85,6.2], [-10.91,11.85,5.7],
    [-10.88,19.95,6.7], [-10.94,26.9,5.6],
];
const arcadeLights = arcadeFixtures.map(([x,z,intensity], index) => {
    arcadeDownlight(x,z);
    return `entity ${id(0x7655 + index)} spatial ${x} 3.416 ${z} 1 light spot 1 .88 .73 ${intensity} 6.5 65 .24 -1 0 0 enabled`;
});
writeFileSync(new URL('sources/lighting/arcade-lights.vworld.inc', root), arcadeLights.join('\n') + '\n');

// The buildings across the intersection give the corner a visible street wall.
const crossStreet = ([u,y,d]) => [30 + u, y, -25 + d];
box(crossStreet, [0, 3.2, -4.4], [36, 6.4, 8.8], 'clay');
box(crossStreet, [0, 6.71, -4.51], [36.6, .43, 9.25], 'cream');
box(crossStreet, [0, 3.04, .13], [36.3, .26, .41], 'cream');
for (let u = -15.45; u < 16; u += 3.45) {
    box(crossStreet, [u, 1.62, .03], [2.74, 2.25, .20], 'frame');
    box(crossStreet, [u, 1.63, .155], [2.55, 2.02, .055], 'glass');
    box(crossStreet, [u, 4.71, .056], [2.32, 1.78, .21], 'frame');
    box(crossStreet, [u, 4.70, .218], [2.17, 1.58, .058], 'glass');
    box(crossStreet, [u, 3.80, .312], [2.47, .13, .36], 'cream');
}

mesh.write();
sidewalk.write();
const path = new URL('assets/worlds/first_block.vworld', root);
const material = id(40021), bark = id(40022), entity = id(30045), meshId = id(51017);
const paving = id(40028), pavingEntity = id(30081);
const resources = [material, bark, meshId, paving, sidewalk.id, glassMaterial,
    ...glassPanels.map(({surface}) => surface.id)];
const floralRoom = [
    [[-14.38,.105,13],[4.80,.25,11.32]],
    [[-16.78,1.54,13],[.14,2.65,11.32]],
    [[-14.50,1.53,7.34],[4.55,2.63,.13]],
    [[-14.50,1.53,18.66],[4.55,2.63,.13]],
    [[-15.80,.74,13],[.77,1.03,4.52]],
];
const floralEntities = floralRoom.map((_, index) => id(0x77f0 + index));
const floralLightIds = floralFixtures.map((_, index) => id(0x77f5 + index));
const generatedEntities = [entity,pavingEntity,id(20030),...glassPanels.map((panel) => panel.entity),
    ...floralEntities,...floralLightIds];
const lines = readFileSync(path, 'utf8').trimEnd().split('\n')
    .filter((line) => !resources.some((resource) => line === 'resource ' + resource) &&
        !generatedEntities.some((key) => line.startsWith('entity ' + key + ' ')))
    .map((line) => line.endsWith('resource render_mesh ' + id(1006))
        ? line + ' resource render_material ' + bark : line);
const arcade = lines.findIndex((line) => line.startsWith('entity ' + id(20031) + ' '));
if (arcade < 0) throw new Error('Missing arcade wall next to Café Palma');
lines[arcade] = lines[arcade].replace('12.9 1.8 2 1 transform 0 0 0 1 1.2 3.3 6.8',
    '12.9 1.8 3.7 1 transform 0 0 0 1 1.2 3.3 3.4');
const rigid = 'rigid_box static 0.5 0.5 0.5 0 0 0 0 0 0 .85 0 discrete solid';
function solid(entity, position, size) {
    return `entity ${entity} spatial ${position.join(' ')} 1 transform 0 0 0 1 ${size.join(' ')} ${rigid}`;
}
for (const [number, center] of [[0x4e2d,9.95],[0x4e2e,18.05]]) {
    const key = id(number);
    const index = lines.findIndex((line) => line.startsWith('entity ' + key + ' '));
    if (index < 0) throw new Error('Missing Luna Floral arcade wall');
    lines[index] = solid(key, [-12.9,1.8,center], [1.2,3.3,6.7]);
}
for (let index=0; index<floralRoom.length; index++) {
    lines.push(solid(floralEntities[index], ...floralRoom[index]));
}
const floralShop = shops.find((shop) => shop.shop === 1);
for (const [index, [x,y,depth]] of floralFixtures.entries()) {
    // Keep the broad beam below the opal shade and aim it toward the worktop.
    const position = [floralShop.side*(11.98-depth),y-.096,floralShop.z+floralShop.side*x]
        .map(value => value.toFixed(3));
    lines.push(`entity ${floralLightIds[index]} spatial ${position.join(' ')} 1 light spot 1 .91 .77 4.8 4.4 70 -.18 -1 0 0 enabled`);
}
lines.splice(1, 0, ...resources.map((key) => 'resource ' + key));
lines.push(`entity ${entity} spatial 0 0 0 1 resource render_mesh ${meshId} resource render_material ${material}`);
lines.push(`entity ${pavingEntity} spatial 0 0 0 1 resource render_mesh ${sidewalk.id} resource render_material ${paving}`);
for (const {surface, origin, entity} of glassPanels) {
    lines.push(`entity ${entity} spatial ${origin.join(' ')} 1 resource render_mesh ${surface.id} resource render_material ${glassMaterial}`);
}
writeFileSync(path, lines.join('\n') + '\n');
const lighting = readFileSync(new URL('assets/shaders/vice_surface_v3.hlsl', root), 'utf8');
const glazing = readFileSync(new URL('storefront-glass.hlsl', import.meta.url), 'utf8');
writeFileSync(new URL('assets/shaders/storefront-glass.hlsl', root), lighting + '\n' + glazing);
