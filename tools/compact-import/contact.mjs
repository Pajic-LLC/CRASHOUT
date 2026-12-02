import { execFileSync } from 'node:child_process';
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { root, readModel, writeModel } from './asset.mjs';
import { image } from './material-images.mjs';

const vice = process.argv[2];
if (!vice) throw new Error('Pass the absolute path to vice.');
const id = (value) => 'c9000000-0000-4000-8000-' + value.toString(16).padStart(12, '0');
const contact = id(3);
const rig = id(51040);
const finish = id(40029);
const source = 'sources/contacts/casual-walker-v1-lod1.glb';
const document = await readModel(source);
const materials = document.getRoot().listMaterials();
if (materials.length !== 1) throw new Error('Expected one contact material in the pinned asset.');
const [material] = materials;

const color = image(material.getBaseColorTexture());
const normal = image(material.getNormalTexture());
const metallicRoughness = image(material.getMetallicRoughnessTexture());
const occlusion = image(material.getOcclusionTexture());
if (!color || !normal || !metallicRoughness) throw new Error('Missing contact material maps.');
const sample = (source, x, y, channel) => source.pixels[
    (Math.min(source.height-1, Math.floor(y*source.height/color.height)) * source.width +
     Math.min(source.width-1, Math.floor(x*source.width/color.width))) * 4 + channel
];
const width = color.width;
const height = color.height;
const maps = {color:Buffer.alloc(width*height*3), normal:Buffer.alloc(width*height*3), orm:Buffer.alloc(width*height*3)};
const tint = material.getBaseColorFactor();
for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
        const pixel = (y*width+x)*3;
        for (let channel = 0; channel < 3; channel++) {
            maps.color[pixel+channel] = Math.round(sample(color,x,y,channel) * tint[channel] ** (1/2.2));
            maps.normal[pixel+channel] = sample(normal,x,y,channel);
        }
        maps.orm[pixel] = occlusion ? sample(occlusion,x,y,0) : 255;
        maps.orm[pixel+1] = Math.round(sample(metallicRoughness,x,y,1) * material.getRoughnessFactor());
        maps.orm[pixel+2] = Math.round(sample(metallicRoughness,x,y,2) * material.getMetallicFactor());
    }
}
const textureIds = [id(45056), id(45057), id(45058)];
const header = Buffer.from(`P6\n${width} ${height}\n255\n`);
for (const [i, [map, data]] of Object.entries(maps).entries()) {
    writeFileSync(new URL(`assets/images/contact-${map}.ppm`, root), Buffer.concat([header,data]));
    writeFileSync(new URL(`assets/textures/contact-${map}.vtex`, root),
        `vice-texture-source 1\nid ${textureIds[i]}\nimage "images/contact-${map}.ppm"\ncolor_space ${map === 'color' ? 'srgb' : 'linear'}\n`);
}
writeFileSync(new URL('assets/materials/contact.vmat', root), `vice-render-material 3
id ${finish}
shader "shaders/vice_surface_v3.hlsl"
vertex vice_surface_vs
fragment vice_surface_fs
base_color 1 1 1 1
metallic 1
roughness 1
base_color_texture ${textureIds[0]}
normal_texture ${textureIds[1]}
orm_texture ${textureIds[2]}
emissive_texture ${id(45001)}
normal_scale .8
emissive_color 0 0 0
emissive_intensity 0
sampler linear linear linear clamp clamp clamp 4
`);

const scratch = mkdtempSync(join(tmpdir(), 'crashout-contact-'));
try {
    // The rig importer preserves UVs. Material maps are cooked separately above.
    for (const extension of document.getRoot().listExtensionsUsed()) {
        if (extension.extensionName === 'EXT_meshopt_compression') extension.dispose();
    }
    material.setBaseColorTexture(null).setBaseColorFactor([1,1,1,1]).setNormalTexture(null)
        .setMetallicRoughnessTexture(null).setOcclusionTexture(null).setEmissiveTexture(null)
        .setAlphaMode('OPAQUE');
    const unpacked = join(scratch, 'contact.glb');
    await writeModel(unpacked, document);
    const imported = join(scratch, 'rig');
    execFileSync(vice, ['rig','import',unpacked,imported,rig,contact], {stdio:'inherit'});
    const dest = new URL('assets/character/contact/', root);
    mkdirSync(dest, {recursive:true});
    for (const name of ['character.vrig','node_1.vmesh']) {
        copyFileSync(join(imported,name), new URL(name,dest));
    }
    const bindings = readFileSync(join(imported, 'bindings.vworld'), 'utf8').trimEnd().split('\n');
    const resources = [...bindings.filter((line) => line.startsWith('resource ')), 'resource ' + finish];
    const part = bindings.find((line) => line.includes(' rig_part '));
    const world = new URL('assets/worlds/first_block.vworld', root);
    const lines = readFileSync(world,'utf8').trimEnd().split('\n')
        .filter((line) => !resources.includes(line) && !line.startsWith(`entity ${id(203)} `) &&
            !line.startsWith(part.split(' ').slice(0,2).join(' ') + ' '))
        .map((line) => line.startsWith(`entity ${contact} `)
            ? line.replace(`animation ${id(2000)}`, `animation ${rig}`)
                  .replace('spatial 4 0 14 1 character', 'spatial 4 0 14 1 transform 0 1 0 0 1 1 1 character')
            : line);
    lines.splice(1,0,...resources);
    lines.push(part + ' resource render_material ' + finish);
    writeFileSync(world, lines.join('\n')+'\n');
} finally {
    rmSync(scratch,{recursive:true,force:true});
}
