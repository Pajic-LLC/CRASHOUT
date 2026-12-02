import { readFileSync, writeFileSync } from 'node:fs';
import { mapVertex, normalise, readModel, root, Surface } from './asset.mjs';
import { addCabinDetails } from './cabin-details.mjs';
import { addFrontDetails } from './front-details.mjs';

const document = await readModel('sources/vehicles/compact-tevy-v1.glb');
const materials = document.getRoot().listMaterials();
const id = (value) => 'c9000000-0000-4000-8000-' + value.toString(16).padStart(12, '0');
const glazingMaterial = id(40032);
const glazingRig = id(51118);
const glazingNodes = new Map([
    ['glass_windshield', [0, .65, .76]],
    ['glass_rear', [0, .65, -.76]],
    ['glass_side_L', [1, 0, 0]],
    ['glass_side_R', [-1, 0, 0]],
]);
const glazing = [];
const addedFinishes = {
    'molded-trim': { color: [.033,.032,.029], roughness: .78, metallic: 0 },
    'instrument-black': { color: [.009,.011,.012], roughness: .69, metallic: 0 },
    'satin-bezel': { color: [.14,.145,.14], roughness: .44, metallic: .42 },
    'instrument-mark': { color: [.53,.69,.56], roughness: .75, metallic: 0 },
    'instrument-needle': { color: [.66,.077,.021], roughness: .64, metallic: 0 },
    'grille-satin': { color: [.070,.077,.082], roughness: .39, metallic: .40 },
    'grille-polymer': { color: [.037,.042,.043], roughness: .57, metallic: 0 },
    'lamp-ceramic': { color: [.018,.023,.026], roughness: .40, metallic: .14 },
    'lamp-bezel': { color: [.44,.48,.51], roughness: .24, metallic: .83 },
    'lamp-optic': { color: [.16,.235,.29], roughness: .12, metallic: .64 },
    'lamp-guide': { color: [.63,.76,.80], roughness: .34, metallic: .10 },
    'lamp-marker': { color: [.45,.105,.015], roughness: .28, metallic: .10 },
};
const finishNames = [...materials.map((material) => material.getName()), ...Object.keys(addedFinishes)];
const finish = materials.map((material) => {
    const name = material.getName();
    const glass = name === 'glass';
    const paint = name === 'paint' || name === 'paint_body';
    return {
        color: paint ? [.055, .081, .113] : glass ? [.037, .051, .059] :
            material.getBaseColorFactor().slice(0, 3),
        roughness: paint ? .36 : name === 'leather' || name === 'interior' ? 1 : material.getRoughnessFactor(),
        metallic: paint ? .46 : material.getMetallicFactor(),
        occlusion: glass ? .25 : 1,
    };
});
finish.push(...Object.values(addedFinishes).map((finish) => ({occlusion: 1, ...finish})));
finish.forEach((material, index) => material.swatch = (index + .5) / finish.length);

const scale = [.94, 1, .92];
const offset = [0, -.745, .074];
const frontAnchor = 1.88;
const frontCut = 1.68;
const steering = JSON.parse(readFileSync(new URL('steering.json', import.meta.url)));
const steeringMeshId = 'c9000000-0000-4000-8000-00000000c759';
const steeringEntity = 'c9000000-0000-4000-8000-000000007594';
const vehicleEntity = 'c9000000-0000-4000-8000-000000000002';

function fitCabin(vertex) {
    // Keep the tires and sill at their fitted ride height. The upper body
    // needs clearance for CRASHOUT's existing seated pose.
    const belt = .075;
    if (vertex.position[1] > belt) {
        vertex.position[1] = belt + (vertex.position[1] - belt) * 1.27;
        vertex.normal = normalise([vertex.normal[0], vertex.normal[1] / 1.27, vertex.normal[2]]);
    }
    return vertex;
}

function clipAtBumper(triangle, front) {
    const inside = (vertex) => front ? vertex.position[2] >= frontCut : vertex.position[2] <= frontCut;
    const result = [];
    for (let i = 0; i < triangle.length; i++) {
        const previous = triangle[(i + triangle.length - 1) % triangle.length];
        const current = triangle[i];
        if (inside(previous) !== inside(current)) {
            const t = (frontCut - previous.position[2]) / (current.position[2] - previous.position[2]);
            const interpolate = (a, b) => a.map((value, j) => value + (b[j] - value) * t);
            result.push({
                position: interpolate(previous.position, current.position),
                normal: normalise(interpolate(previous.normal, current.normal)),
            });
        }
        if (inside(current)) result.push(current);
    }
    return result;
}

const cabin = new Surface('compact', 'c9000000-0000-4000-8000-00000000044c');
const nose = new Surface('front-assembly', 'c9000000-0000-4000-8000-00000000c739', frontAnchor);
const wheel = new Surface('compact-steering-wheel', steeringMeshId);
const finishes = Object.fromEntries(finishNames.map((name,index) => [name,finish[index]]));
const fascia = [];
for (const node of document.getRoot().listNodes()) {
    const mesh = node.getMesh();
    if (!mesh) continue;
    const matrix = node.getWorldMatrix();
    for (const primitive of mesh.listPrimitives()) {
        const positions = primitive.getAttribute('POSITION');
        const normals = primitive.getAttribute('NORMAL');
        const indices = primitive.getIndices()?.getArray();
        const sourceMaterial = primitive.getMaterial();
        const finishName = sourceMaterial.getName();
        const material = finish[materials.indexOf(sourceMaterial)];
        const frontFinish = finishName === 'light_front_body' || finishName === 'reflector_body' ?
            finishes['lamp-ceramic'] : material;
        if (!positions || !normals || !indices || indices.length % 3 || !material) {
            throw new Error('Unexpected geometry in pinned model: ' + node.getName());
        }
        const data = Array.from({ length: positions.getCount() }, (_, i) =>
            fitCabin(mapVertex(matrix, positions.getElement(i, []), normals.getElement(i, []), scale, offset)));
        const name = node.getName();
        if (sourceMaterial.getName() === 'glass') {
            const exterior = glazingNodes.get(name);
            if (!exterior) throw new Error('Unknown glass panel: ' + name);
            const panelId = glazing.length;
            const surface = new Surface('compact-glass-' + panelId, id(51120 + panelId));
            const min = [Infinity,Infinity,Infinity], max = min.map((n) => -n);
            for (const {position} of data) {
                for (let axis = 0; axis < position.length; axis++) {
                    min[axis] = Math.min(min[axis], position[axis]);
                    max[axis] = Math.max(max[axis], position[axis]);
                }
            }
            const center = min.map((extent, axis) => (extent + max[axis]) * .5);
            for (let i = 0; i < indices.length; i += 3) {
                const triangle = [data[indices[i]],data[indices[i+1]],data[indices[i+2]]];
                const facing = triangle.flatMap(({normal}) => normal.map((n, j) => n * exterior[j]))
                    .reduce((sum, n) => sum + n, 0);
                if (facing <= 0) continue;
                surface.addFace(triangle.map(({position, normal}) => ({
                    position: position.map((value, axis) => value - center[axis]), normal,
                })), {color:[1,1,1], swatch:.5});
            }
            if (surface.triangles.length === 0) throw new Error('Missing outside glass surface: ' + name);
            surface.write();
            glazing.push({name, center, surface, entity: id(30134 + panelId)});
            continue;
        }
        for (let i = 0; i < indices.length; i += 3) {
            const triangle = [data[indices[i]], data[indices[i + 1]], data[indices[i + 2]]];
            if (node.getName() === 'steering_wheel_mesh') {
                wheel.addFace(triangle.map((v) => ({
                    position: v.position.map((coordinate, axis) => coordinate - steering.pivot[axis]),
                    normal: v.normal,
                })), material);
                continue;
            }
            const front = triangle.map((v) => v.position[2] >= frontCut);
            if (name === 'body' && front.some(Boolean)) fascia.push(triangle.map(({position}) => position));
            if (front.every(Boolean)) nose.addFace(triangle, frontFinish);
            else if (front.every((side) => !side)) cabin.addFace(triangle, material);
            else {
                nose.addFace(clipAtBumper(triangle, true), frontFinish);
                cabin.addFace(clipAtBumper(triangle, false), material);
            }
        }
    }
}
addFrontDetails(nose, fascia, finishes);
addCabinDetails(cabin, finishes);
cabin.write();
nose.write();
wheel.write();

const worldPath = new URL('assets/worlds/first_block.vworld', root);
const resources = [steeringMeshId,glazingMaterial,glazingRig,...glazing.map(({surface}) => surface.id)];
const visualEntities = [steeringEntity,...glazing.map(({entity}) => entity)];
const lines = readFileSync(worldPath, 'utf8').trimEnd().split('\n').filter((line) =>
    !resources.includes(line.split(' ')[1]) &&
    !visualEntities.some((entity) => line.startsWith('entity ' + entity + ' ')));
const authoredCar = lines.find((line) => line.startsWith('entity ' + vehicleEntity + ' spatial '));
if (!authoredCar) throw new Error('Missing compact chassis');
const carPosition = authoredCar.split(' ').slice(3,6).map(Number);
const initialWheel = steering.pivot.map((offset, axis) => (carPosition[axis] + offset).toFixed(6));
lines.splice(1, 0, ...resources.map((resource) => 'resource ' + resource));
const carLine = lines.indexOf(authoredCar);
const glazingAnimation = ` animation ${glazingRig} 0 0 1 0 0`;
lines[carLine] = authoredCar.replace(glazingAnimation, '') + glazingAnimation;
for (const [node, {entity, center, surface}] of glazing.entries()) {
    const pos = center.map((offset, axis) => (carPosition[axis] + offset).toFixed(6));
    lines.push(`entity ${entity} spatial ${pos.join(' ')} 1 rig_part ${vehicleEntity} ${node} resource render_mesh ${surface.id} resource render_material ${glazingMaterial}`);
}
const rigSource = ['vice-rig 2', 'id ' + glazingRig,
    ...glazing.map(({name, center, surface}) =>
        `node "${name}" -1 ${center.join(' ')} 0 0 0 1 1 ${surface.id}`),
    'clip "closed" 1',
];
writeFileSync(new URL('assets/character/compact-glass.vrig', root), rigSource.join('\n') + '\n');
lines.push(`entity ${steeringEntity} spatial ${initialWheel.join(' ')} 1 resource render_mesh ${steeringMeshId} resource render_material c9000000-0000-4000-8000-000000009c53`);
writeFileSync(worldPath, lines.join('\n') + '\n');

const up = normalise(steering.up);
const axis = [0, up[2], -up[1]];
const floats = (values) => values.map((value) => value.toFixed(8) + 'F').join(', ');
writeFileSync(new URL('game/steering_geometry.hpp', root), `// Generated by tools/compact-import/import.mjs.
constexpr Vector3 steering_pivot{${floats(steering.pivot)}};
constexpr Vector3 steering_axis{${floats(axis)}};
constexpr float steering_travel = ${floats([steering.travel_degrees * Math.PI / 180])};
`);

const row = Buffer.from(finish.flatMap(({ occlusion, roughness, metallic }) =>
    Array.from({ length: 16 }, () => [occlusion, roughness, metallic].map((n) => Math.round(255 * n))).flat()));
const header = Buffer.from('P6\n' + row.length / 3 + ' 4\n255\n');
writeFileSync(new URL('assets/images/compact-orm.ppm', root), Buffer.concat([header, row, row, row, row]));

const baseShader = readFileSync(new URL('assets/shaders/vice_surface_v3.hlsl', root), 'utf8');
const glazingShader = readFileSync(new URL('glazing.hlsl', import.meta.url), 'utf8');
const swatchIndex = (name) => finishNames.indexOf(name);
const cabinSwatches = `\nstatic const float compact_swatch_count = ${finishNames.length}.0;
static const uint compact_leather_swatch = ${swatchIndex('leather')};
static const uint compact_interior_swatch = ${swatchIndex('interior')};
static const uint compact_paint_swatch = ${swatchIndex('paint_body')};
static const uint compact_trim_paint_swatch = ${swatchIndex('paint')};
static const uint compact_instrument_mark = ${swatchIndex('instrument-mark')};
static const uint compact_instrument_needle = ${swatchIndex('instrument-needle')};\n`;
const exteriorSwatches = `\nstatic const uint compact_daytime_lamp = ${swatchIndex('lamp-guide')};\nstatic const uint compact_tire_swatch = ${swatchIndex('tire')};\n`;
writeFileSync(new URL('assets/shaders/compact.hlsl', root),
    baseShader + cabinSwatches + exteriorSwatches + glazingShader);
