import { readFileSync, writeFileSync } from 'node:fs';
import { mapVertex, readModel, root, Surface } from './asset.mjs';
import { image } from './material-images.mjs';

const id = (value) => 'c9000000-0000-4000-8000-' + value.toString(16).padStart(12, '0');
const meshId = id(51018);
const patioId = id(51025);
const materialId = id(40023);
const surface = new Surface('palma-cafe-fixtures', meshId);
const patio = new Surface('palma-cafe-patio', patioId);
const interiorAnchor = [15.09, 1.61, -4];
const fixtures = [
    ['coffee-bar-counter', -4.1,.206,-3.17, .00],
    ['coffee-bar-counter', -2.9,.206,-3.17, .00],
    ['coffee-bar-counter', -1.7,.206,-3.17, .00],
    ['coffee-bar-counter', -4.1,.206,-5.61, Math.PI],
    ['coffee-bar-counter', -2.9,.206,-5.61, Math.PI],
    ['coffee-bar-counter', -1.7,.206,-5.61, Math.PI],
    ['pastry-display-case', -3.92,1.165,-3.12, -.08],
    ['espresso-machine', -2.24,1.165,-3.19, Math.PI * .60],
    ['espresso-cup', -1.42,1.165,-2.95, -.21],
    ['espresso-cup', -1.55,1.165,-3.01, 1.12],
    ['espresso-cup', -4.54,1.626,-5.81, .65],
    ['espresso-cup', -4.39,1.626,-5.80, 1.23],
    ['espresso-cup', -4.02,1.626,-5.85, .28],
    ['espresso-cup', -3.80,1.95,-5.81, -.2],
    ['espresso-cup', -3.62,1.95,-5.80, 1.7],
    ['espresso-cup', -3.38,1.95,-5.82, 1.1],
    ['espresso-cup', 3.63,.957,-1.57, 3.1],
    ['espresso-cup', -4.29,.957,-1.04, -.62],
    ['dome-pendant-lamp', -3.96,3.02,-2.94, .0],
    ['dome-pendant-lamp', -1.96,3.02,-3.03, .0],
    ['dome-pendant-lamp', 3.52,3.02,-2.70, .0],
    ['bentwood-cafe-chair', 3.02,.201,-1.69, -1.19],
    ['bentwood-cafe-chair', 4.02,.201,-1.52, 1.60],
    ['bentwood-cafe-chair', 3.11,.201,-3.71, -1.60],
    ['bentwood-cafe-chair', 4.39,.201,-3.67, 1.46],
    ['bentwood-cafe-chair', -4.81,.201,-.92, -1.52],
    ['bentwood-cafe-chair', -3.89,.201,-1.05, 1.65],
    ['bentwood-cafe-chair', 2.97,.181,1.29, -1.3],
    ['bentwood-cafe-chair', 4.03,.181,1.16, 1.54],
];
const documents = new Map();
for (const [name] of fixtures) {
    if (!documents.has(name)) {
        documents.set(name, await readModel(`sources/cafe/${name}-v1.glb`));
    }
}

const skip = (material) => ['case_glass_0', 'gauge_glass_0'].includes(material.getName());
const tiles = new Map();
const atlasWidth = 2048, atlasHeight = 1024, size = 512, padding = 8;
const bytes = Object.fromEntries(['color', 'normal', 'orm', 'emission'].map((name) =>
    [name, Buffer.alloc(atlasWidth * atlasHeight * 3)]));
const clamp = (value) => Math.min(1, Math.max(0, value));
const byte = (value) => Math.round(255 * clamp(value));
const sample = (texture, u, v, fallback) => {
    if (!texture) return fallback;
    const px = Math.min(texture.width - 1, Math.floor(u * texture.width));
    const py = Math.min(texture.height - 1, Math.floor(v * texture.height));
    const offset = (py * texture.width + px) * 4;
    return texture.pixels.subarray(offset, offset + 3);
};
for (const document of documents.values()) {
    for (const material of document.getRoot().listMaterials().filter((m) => !skip(m))) {
        const x = (tiles.size % 4) * size, y = Math.floor(tiles.size / 4) * size;
        if (y + size > atlasHeight) throw new Error('Café fixture atlas is full');
        tiles.set(material, [x, y]);
        const color = image(material.getBaseColorTexture());
        const normal = image(material.getNormalTexture());
        const orm = image(material.getMetallicRoughnessTexture());
        const ao = image(material.getOcclusionTexture());
        const emit = material.getEmissiveFactor();
        const strength = material.getExtension('KHR_materials_emissive_strength')?.getEmissiveStrength() ?? 1;
        for (let row=0; row<size; row++) {
            const v = clamp((row - padding + .5) / (size - 2*padding));
            for (let col=0; col<size; col++) {
                const u = clamp((col - padding + .5) / (size - 2*padding));
                const offset = ((y + row) * atlasWidth + x + col) * 3;
                const packed = sample(orm, u, v, [255, 255, 255]);
                bytes.color.set(sample(color,u,v,[255,255,255]),offset);
                bytes.normal.set(sample(normal,u,v,[128,128,255]),offset);
                bytes.orm[offset] = sample(ao,u,v,[255])[0];
                bytes.orm[offset+1] = byte(material.getRoughnessFactor() * packed[1] / 255);
                bytes.orm[offset+2] = byte(material.getMetallicFactor() * packed[2] / 255);
                bytes.emission.set(emit.map((channel) => byte(Math.pow(clamp(channel * strength), 1/2.2))), offset);
            }
        }
    }
}

for (const [name,u,y,d,yaw] of fixtures) {
    const c=Math.cos(yaw), s=Math.sin(yaw);
    const rotate = ([x,y,z]) => [c*x+s*z,y,-s*x+c*z];
    const target = d > 0 ? patio : surface;
    const offset = d > 0 ? [0,0,0] : interiorAnchor;
    for (const node of documents.get(name).getRoot().listNodes()) {
        if (!node.getMesh()) continue;
        const matrix = node.getWorldMatrix();
        for (const primitive of node.getMesh().listPrimitives()) {
            const source = primitive.getMaterial();
            if (skip(source)) continue;
            const [tx,ty] = tiles.get(source);
            const positions = primitive.getAttribute('POSITION');
            const normals = primitive.getAttribute('NORMAL');
            const uv = primitive.getAttribute('TEXCOORD_0');
            const color = source.getBaseColorFactor().slice(0,3);
            const vertices = Array.from({ length: positions.getCount() }, (_, index) => {
                const point = mapVertex(matrix,positions.getElement(index,[]),normals.getElement(index,[]));
                const [x1,y1,z1] = rotate(point.position);
                const [nx,ny,nz] = rotate(point.normal);
                const [tu,tv] = uv?.getElement(index,[]) ?? [.5,.5];
                const veneer = name === 'coffee-bar-counter' && y1 < .88 ? [.73,.64,.54] : [1,1,1];
                return {
                    position:[11.98 - d - z1 - offset[0], y + y1 - offset[1], -4 + u + x1 - offset[2]],
                    normal:[-nz,ny,nx],
                    vertexColor:color.map((channel, index) => channel * veneer[index]),
                    uv:[(tx + padding + clamp(tu) * (size - 2*padding))/atlasWidth,
                        (ty + padding + clamp(tv) * (size - 2*padding))/atlasHeight],
                };
            });
            const indices = primitive.getIndices().getArray();
            for (let i=0; i<indices.length; i+=3) {
                target.addFace([vertices[indices[i]],vertices[indices[i+1]],vertices[indices[i+2]]],{color});
            }
        }
    }
}
surface.write();
patio.write();
const header = Buffer.from(`P6\n${atlasWidth} ${atlasHeight}\n255\n`);
for (const [key,data] of Object.entries(bytes))
    writeFileSync(new URL(`assets/images/palma-${key}.ppm`,root),Buffer.concat([header,data]));

const worldPath = new URL('assets/worlds/first_block.vworld',root);
const definitions = new Map([[30046,
    `spatial ${interiorAnchor.join(' ')} 1 resource render_mesh ${meshId} resource render_material ${materialId}`],
    [30080,`spatial 0 0 0 1 resource render_mesh ${patioId} resource render_material ${materialId}`]]);
let entity = 30050;
for (const [x,y,z,sx,sy,sz] of [
    [15.05,.101,-4,6.24,.202,11.7], [18.20,1.65,-4,.2,2.9,11.7],
    [15.08,1.64,-9.85,6.24,2.95,.18], [15.08,1.64,1.85,6.24,2.95,.18],
    [15.15,.684,-6.9,.74,.952,3.60], [17.60,.684,-6.9,.74,.952,3.60],
    [13.60,.564,-.55,.66,.74,.73], [15.67,.564,-.18,.66,.74,.73],
    [13.04,.564,-8.47,.66,.74,.73],
]) {
    definitions.set(entity++,
        `spatial ${x} ${y} ${z} 1 transform 0 0 0 1 ${sx} ${sy} ${sz} rigid_box static 0.5 0.5 0.5 0 0 0 0 0 0 .84 0 discrete solid`);
}
for (const [x,y,z,intensity,range] of [
    [14.92,2.06,-7.96,8,4.8], [15.01,2.06,-5.96,7,4.6], [14.68,2.06,-.48,7,4.6],
]) {
    definitions.set(entity++,`spatial ${x} ${y} ${z} 1 light point 1 .79 .60 ${intensity} ${range} enabled`);
}
const rows = readFileSync(worldPath,'utf8').trimEnd().split('\n').filter((row) => {
    const [kind,resource] = row.split(' ',2);
    return !(kind === 'resource' && [materialId,meshId,patioId].includes(resource)) &&
           !(kind === 'entity' && [...definitions.keys()].some((n) => id(n) === resource));
});
rows.splice(1,0,`resource ${materialId}`,`resource ${meshId}`,`resource ${patioId}`);
for (const [n,definition] of definitions) rows.push(`entity ${id(n)} ${definition}`);
writeFileSync(worldPath,rows.join('\n')+'\n');
