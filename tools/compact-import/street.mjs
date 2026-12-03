import { readFileSync, writeFileSync } from 'node:fs';
import { mapVertex, readModel, root, Surface } from './asset.mjs';
import { image } from './material-images.mjs';
import { addCocoplum, bakeCocoplum } from './cocoplum.mjs';
import { cocoplumWind } from './cocoplum-wind.mjs';
import { addPrecastPlanter } from './planter.mjs';

const placements = [
    { file: 'traffic-cone-v1-lod0', location: [-1.91, .034, 17.0], angle: .09 },
    { file: 'traffic-cone-v1-lod0', location: [2.02, .034, 17.1], angle: -.18 },
    { file: 'traffic-cone-v1-lod0', location: [-2.23, .034, 20.2], angle: .33 },
    { file: 'produce-display-v2-lod1', location: [-13.22, .232, 3.44], angle: Math.PI / 2 },
    { file: 'produce-display-v2-lod1', location: [-13.47, .232, -2.34], angle: Math.PI / 2 - .22 },
    { file: 'grocery-shelf-run-v2-lod1', location: [-15.91, .232, 3.72], angle: Math.PI / 2 },
    { file: 'grocery-shelf-run-v2-lod1', location: [-15.91, .232, .89], angle: Math.PI / 2 },
    { file: 'grocery-shelf-run-v2-lod1', location: [-15.91, .232, -2.03], angle: Math.PI / 2 },
    { file: 'potted-houseplant-v1-lod1', location: [-13.06, .232, 9.30], angle: -.6, scale: [1.05,1.05,1.05] },
    { file: 'potted-houseplant-v1-lod1', location: [-13.51, .232, 11.14], angle: 1.3, scale: [.88,.88,.88] },
    { file: 'potted-houseplant-v1-lod1', location: [-13.18, .232, 12.83], angle: 3.42, scale: [1.15,1.15,1.15] },
    { file: 'potted-houseplant-v1-lod1', location: [-13.51, .232, 15.90], angle: -.55 },
    { file: 'potted-houseplant-v1-lod1', location: [-13.06, .232, 17.45], angle: 2.9, scale: [.91,.91,.91] },
    { file: 'potted-houseplant-v1-lod1', location: [-15.60, .232, 12.39], angle: 4.3, scale: [1.16,1.16,1.16] },
    { file: 'potted-houseplant-v1-lod1', location: [-15.49, .232, 16.25], angle: .32, scale: [1.21,1.21,1.21] },
    { file: 'tool-chest-bench-v1-lod1', location: [14.94, .232, 5.83], angle: -Math.PI / 2 },
    { file: 'laptop-v1-lod1', location: [13.34, 1.095, 10.97], angle: -Math.PI / 2 + .20 },
    { file: 'family-sedan-v1-lod1', location: [4.62, .035, 9.12], angle: 0, collider: [1.80,1.25,4.68] },
    { file: 'suv-v1-lod0', location: [-4.59, .035, 9.87], angle: Math.PI, collider: [1.86,1.42,4.50] },
    { file: 'concrete-planter-v1', location: [-8.15, .18, -4.3], angle: Math.PI / 2 },
    { file: 'concrete-planter-v1', location: [8.15, .18, 1], angle: Math.PI / 2 },
    { file: 'concrete-planter-v1', location: [8.65, .18, 16.2], angle: Math.PI / 2 },
    { file: 'city-street-lamp-v1', location: [-6.75, .18, 5.7], angle: Math.PI / 2, scale: [1, .88, .86] },
    { file: 'city-street-lamp-v1', location: [6.75, .18, 24.5], angle: -Math.PI / 2, scale: [1, .88, .86] },
    { file: 'traffic-signal-mast-v1', location: [6.6, .18, 52.65], angle: Math.PI },
    { file: 'traffic-signal-mast-v1', location: [-6.6, .18, -9.75], angle: 0 },
    { file: 'corner-shop-block-v2-lod0', location: [12.4, 0, -38], angle: .05 },
    { file: 'apartment-block-v2-lod2', location: [-21, 0, -37], angle: .14, scale: [.92, 1.12, .97] },
    { file: 'apartment-block-v2-lod0', location: [-10, 0, 86], angle: Math.PI, scale: [1, .89, 1] },
    { file: 'office-tower-v2-lod1', location: [19, 0, 136], angle: Math.PI + .19, scale: [.81, .90, .86] },
    { file: 'concrete-planter-v1', location: [12, .18, -28], angle: 0 },
    { file: 'concrete-planter-v1', location: [3, .18, -26], angle: 0 },
    { file: 'concrete-planter-v1', location: [-8.7, .18, 20], angle: Math.PI / 2 },
    { file: 'city-street-lamp-v1', location: [6.7, .18, -4.7], angle: -Math.PI / 2, scale: [1, .88, .86] },
    { file: 'city-street-lamp-v1', location: [-6.7, .18, 31.5], angle: Math.PI / 2, scale: [1, .88, .86] },
];

for (const { x, start, bays, bayWidth, stories, direction } of [
    { x: -14.66, start: 24, bays: 2, bayWidth: 12, stories: 52, direction: -1 },
    { x: 14.16, start: 13, bays: 3, bayWidth: 10, stories: 68, direction: 1 },
]) {
    for (let bay = 0; bay < bays; bay++) {
        for (let y = 0; y < stories; y += 16) {
            placements.push({
                file: 'facade-office-module-v1-lod1',
                location: [x, 4 + y, start + direction * bay * bayWidth],
                angle: -direction * Math.PI / 2,
                scale: [bayWidth / 12, Math.min(16, stories - y) / 16, 1],
            });
        }
    }
}

const width = 2048, height = 2048;
const atlases = Object.fromEntries(['color', 'normal', 'orm', 'emission'].map((name) =>
    [name, Buffer.alloc(width * height * 3)]));
const documents = new Map();
for (const { file } of placements) {
    if (!documents.has(file)) documents.set(file, await readModel('sources/street/' + file + '.glb'));
}

const materialTiles = new Map();
const white = [255, 255, 255];
const flatNormal = [128, 128, 255];
const black = [0, 0, 0];
const inset = 3;
const saturate = (n) => Math.max(0, Math.min(1, n));
const byte = (n) => Math.round(saturate(n) * 255);
const sample = (texture, u, v, fallback) => {
    if (!texture) return fallback;
    const x = Math.min(texture.width - 1, Math.floor(u * texture.width));
    const y = Math.min(texture.height - 1, Math.floor(v * texture.height));
    const location = (y * texture.width + x) * 4;
    return texture.pixels.subarray(location, location + 3);
};

function writeTile(material, tile) {
    const color = image(material.getBaseColorTexture());
    const orm = image(material.getMetallicRoughnessTexture());
    const normal = image(material.getNormalTexture());
    const occlusion = image(material.getOcclusionTexture());
    const emissive = image(material.getEmissiveTexture());
    const emissiveFactor = material.getEmissiveFactor();
    const strength = material.getExtension('KHR_materials_emissive_strength')?.getEmissiveStrength() ?? 1;
    const metallic = material.getMetallicFactor();
    const roughness = material.getRoughnessFactor();
    const aoStrength = material.getOcclusionStrength();
    const inner = tile.size - 2 * inset;
    for (let y = 0; y < tile.size; y++) {
        const v = saturate((y - inset + .5) / inner);
        for (let x = 0; x < tile.size; x++) {
            const u = saturate((x - inset + .5) / inner);
            const pixel = ((tile.y + y) * width + tile.x + x) * 3;
            const colorSample = sample(color, u, v, white);
            const ormSample = sample(orm, u, v, white);
            const aoSample = sample(occlusion, u, v, white);
            const normalSample = sample(normal, u, v, flatNormal);
            const emissionSample = sample(emissive, u, v, emissiveFactor.some(Boolean) ? white : black);
            atlases.color.set(colorSample, pixel);
            atlases.normal.set(normalSample, pixel);
            atlases.orm[pixel] = byte(1 - aoStrength * (1 - aoSample[0] / 255));
            atlases.orm[pixel + 1] = byte(roughness * ormSample[1] / 255);
            atlases.orm[pixel + 2] = byte(metallic * ormSample[2] / 255);
            for (let channel = 0; channel < 3; channel++) {
                const amount = (emissionSample[channel] / 255) ** 2.2;
                atlases.emission[pixel + channel] = byte((saturate(amount * emissiveFactor[channel] * strength * .22)) ** (1 / 2.2));
            }
        }
    }
}

const smallTiles = Array.from({ length: (width / 256) * (height / 256) }, (_, i) => ({
    x: i % (width / 256) * 256, y: Math.floor(i / (width / 256)) * 256, size: 256,
})).filter(({x,y}) => (x >= 512 || y >= 512) &&
    (x !== width - 256 || y !== height - 256));
const swatchTiles = Array.from({length: 64}, (_, i) => ({
    x: width - 256 + (i % 8) * 32, y: height - 256 + Math.floor(i / 8) * 32, size: 32,
}));
let small = 0;
let swatch = 0;
for (const document of documents.values()) {
    for (const material of document.getRoot().listMaterials()) {
        const name = material.getName();
        let tile;
        if (name === 'office_facade.001') tile = { x: 0, y: 0, size: 512 };
        else {
            const textured = material.getBaseColorTexture() || material.getNormalTexture() ||
                material.getMetallicRoughnessTexture() || material.getOcclusionTexture() ||
                material.getEmissiveTexture();
            tile = textured ? smallTiles[small++] : swatchTiles[swatch++];
            if (!tile) throw new Error('Street material atlas has no room for ' + name);
        }
        materialTiles.set(material, tile);
        writeTile(material, tile);
    }
}

const guid = (value) => 'c9000000-0000-4000-8000-' + value.toString(16).padStart(12, '0');
const surface = new Surface('brickell-street-details', guid(0xc748));
const leaves = new Surface('brickell-cocoplum-leaves', guid(0xd32c));
const shoots = new Surface('brickell-cocoplum-shoots', guid(0xd32d));
const planters = new Surface('brickell-precast-planters', guid(0xd32e));
const planterMaterial = guid(0x9c68);
const planterEntity = guid(0x76b8);
const planterColliders = [];

const leavesMaterial = guid(0x9c66);
const leavesEntity = guid(0x76b5);
const shootsEntity = guid(0x76b6);
const windEntity = guid(0x76b7);
const windRig = guid(0xe4c0);
const wind = cocoplumWind(windRig, leaves, shoots);
const leafTile = smallTiles[small];
if (!leafTile || !swatchTiles[swatch]) throw new Error('Street atlas has no room for cocoplum');
bakeCocoplum(atlases, width, leafTile, swatchTiles[swatch], inset);
const atlasUv = (tile, u, v) => [
    (tile.x + inset + u * (tile.size - 2 * inset)) / width,
    (tile.y + inset + v * (tile.size - 2 * inset)) / height,
];
const parked = placements.filter(({collider}) => collider).map((placement, index) => {
    const vehicle = index === 0 ? 'sedan' : 'suv';
    const [x, y, z] = placement.location;
    return {
        ...placement,
        // Keep the reflection and transparency sort origin in the cabin.
        pivot: [x, y + .85, z],
        parts: [
            ['body', guid(0x48c61)],
            ['paint', guid(0x48c62)],
            ['glass', guid(0x9c60)],
        ].map(([part, material], slot) => ({
            part, material, entity: guid(0x76a0 + index * 3 + slot),
            mesh: new Surface(`parked-${vehicle}-${part}`, guid(0xd420 + index * 3 + slot)),
        })),
    };
});
const parkedByFile = new Map(parked.map((vehicle) => [vehicle.file, vehicle]));
for (const { file, location, angle, scale } of placements) {
    const vehicle = parkedByFile.get(file);
    const sine = Math.sin(angle), cosine = Math.cos(angle);
    const rotate = ([x, y, z]) => [cosine * x + sine * z, y, -sine * x + cosine * z];
    if (file === 'concrete-planter-v1') {
        const toWorld = (position) => rotate(position).map((n, axis) => n + location[axis]);
        addCocoplum(leaves, shoots, wind, location, toWorld, rotate, (u,v) => atlasUv(leafTile,u,v),
            atlasUv(swatchTiles[swatch], .5, .5));
        const index = planterColliders.length;
        addPrecastPlanter(planters, toWorld, index);
        const [x,y,z] = location;
        const id = guid(0x76c0 + index);
        const transform = [0,Math.sin(angle/2),0,Math.cos(angle/2),1,1,1].join(' ');
        planterColliders.push({id, line:
            `entity ${id} spatial ${x} ${y+.38} ${z} 1 transform ${transform} rigid_box static .96 .38 .46 0 0 0 0 0 0 .85 0 discrete solid`});
        continue;
    }
    for (const node of documents.get(file).getRoot().listNodes()) {
        if (!node.getMesh()) continue;
        const matrix = node.getWorldMatrix();
        for (const primitive of node.getMesh().listPrimitives()) {
            const material = primitive.getMaterial();
            const tile = materialTiles.get(material);
            const name = material.getName();
            const isOpticalSurface = material.getExtension('KHR_materials_transmission') !== null;
            const part = isOpticalSurface ? 'glass' : ['paint', 'paint_body'].includes(name) ? 'paint' : 'body';
            const target = vehicle?.parts.find((entry) => entry.part === part)?.mesh ?? surface;
            const color = material.getBaseColorFactor().slice(0, 3);
            if (file.startsWith('family-sedan') && part === 'paint') {
                color.splice(0, color.length, .062, .088, .115);
            }
            const positions = primitive.getAttribute('POSITION');
            const normals = primitive.getAttribute('NORMAL');
            const uv = primitive.getAttribute('TEXCOORD_0');
            const vertexColors = primitive.getAttribute('COLOR_0');
            const indices = primitive.getIndices().getArray();
            const vertices = Array.from({ length: positions.getCount() }, (_, index) => {
                const local = mapVertex(matrix, positions.getElement(index, []), normals.getElement(index, []), scale);
                const sourceUv = uv?.getElement(index, []) ?? [.5, .5];
                const [u, v] = sourceUv.map(saturate);
                return {
                    vertexColor: part === 'glass' && vehicle ? [1, 1, 1] : vertexColors?.getElement(index, [])?.slice(0, 3)
                        .map((value, channel) => value * color[channel]) ?? color,
                    position: rotate(local.position).map((n, axis) => n + location[axis] - (vehicle?.pivot[axis] ?? 0)),
                    normal: rotate(local.normal),
                    uv: atlasUv(tile, u, v),
                };
            });
            for (let i = 0; i < indices.length; i += 3)
                target.addFace([vertices[indices[i]], vertices[indices[i + 1]], vertices[indices[i + 2]]], { color });
        }
    }
}
surface.write();
leaves.write();
shoots.write();
planters.write();
wind.write();
for (const {parts} of parked) {
    for (const {mesh} of parts) {
        if (!mesh.triangles.length) throw new Error(`No triangles imported for ${mesh.name}`);
        mesh.write();
    }
}
const header = Buffer.from(`P6\n${width} ${height}\n255\n`);
for (const [channel, pixels] of Object.entries(atlases))
    writeFileSync(new URL(`assets/images/street-${channel}.ppm`, root), Buffer.concat([header, pixels]));

const worldPath = new URL('assets/worlds/first_block.vworld', root);
const colliderId = (i) => guid(30104 + i);
const ownedEntities = new Set(parked.flatMap(({parts}, i) => [colliderId(i), ...parts.map(({entity}) => entity)]));
ownedEntities.add(leavesEntity);
ownedEntities.add(shootsEntity);
ownedEntities.add(windEntity);
ownedEntities.add(planterEntity);
for (const {id} of planterColliders) ownedEntities.add(id);
const ownedResources = new Set([guid(0x48c61), guid(0x48c62), ...parked.flatMap(
    ({parts}) => parts.map(({mesh}) => mesh.id)
)]);
ownedResources.add(leaves.id);
ownedResources.add(leavesMaterial);
ownedResources.add(shoots.id);
ownedResources.add(windRig);
ownedResources.add(planters.id);
ownedResources.add(planterMaterial);
const worldLines = readFileSync(worldPath, 'utf8').trimEnd().split('\n')
    .filter((line) => {
        const [kind, id] = line.split(' ', 3);
        return !(kind === 'entity' && ownedEntities.has(id)) && !(kind === 'resource' && ownedResources.has(id));
    });
worldLines.splice(1,0,...Array.from(ownedResources, (id) => 'resource ' + id));
worldLines.push(`entity ${windEntity} spatial 0 0 0 1 animation ${windRig} 0 0 1 1 1`);
worldLines.push(`entity ${leavesEntity} spatial 0 0 0 1 rig_part ${windEntity} 1 resource render_mesh ${leaves.id} resource render_material ${leavesMaterial}`);
worldLines.push(`entity ${shootsEntity} spatial 0 0 0 1 rig_part ${windEntity} 2 resource render_mesh ${shoots.id} resource render_material ${guid(0x9c54)}`);
worldLines.push(`entity ${planterEntity} spatial 0 0 0 1 resource render_mesh ${planters.id} resource render_material ${planterMaterial}`);
for (const {line} of planterColliders) worldLines.push(line);
for (const [i, {location: [x, y, z], collider: [w, h, d]}] of parked.entries()) {
    worldLines.push(`entity ${colliderId(i)} spatial ${x} ${y + h/2} ${z} 1 transform 0 0 0 1 ${w} ${h} ${d} rigid_box static .5 .5 .5 0 0 0 0 0 0 .82 .05 discrete solid`);
    const {pivot, parts} = parked[i];
    for (const {entity, mesh, material} of parts) {
        worldLines.push(`entity ${entity} spatial ${pivot.join(' ')} 1 resource render_mesh ${mesh.id} resource render_material ${material}`);
    }
}
writeFileSync(worldPath, worldLines.join('\n') + '\n');
