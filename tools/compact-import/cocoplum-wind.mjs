import { mkdirSync, writeFileSync } from 'node:fs';
import { root } from './asset.mjs';

const clipLength = 16;
const keyIntervals = 128;
const format = (value) => Number(value.toFixed(7));

export function cocoplumWind(id, leaves, shoots) {
    const parts = [leaves, shoots];
    const nodes = [
        { name: 'Anchored roots', parent: -1, pivot: [0,0,0] },
        ...parts.map(part => ({name: part.name, parent: 0, pivot: [0,0,0], mesh: part.id})),
    ];
    const joints = [0];
    const binding = new Map(parts.map(part => [part, []]));

    function attach(pivot, parent, phase) {
        const joint = joints.length;
        joints.push(nodes.length);
        nodes.push({name: `Cocoplum joint ${joint}`, pivot, parent: joints[parent], phase});
        return joint;
    }

    function face(surface, vertices, material, influence) {
        const indices = surface.addFace(vertices, material);
        const weights = binding.get(surface);
        for (const [corner, vertex] of indices.entries()) {
            const joint = influence[corner];
            if (weights[vertex] !== undefined && weights[vertex] !== joint)
                throw new Error('A cocoplum vertex has conflicting wind joints');
            weights[vertex] = joint;
        }
    }

    function rotation(node, sample, strength) {
        const time = (sample % keyIntervals) * 2 * Math.PI / keyIntervals;
        const [x,,z] = node.pivot;
        const wave = time - .055*x - .09*z;
        const gust = Math.max(0, Math.sin(wave + .7)) ** 2;
        const major = node.parent === 0;
        const bendX = strength * (major
            ? .024 * Math.sin(3*wave+.23) + .014 * Math.sin(5*time+node.phase)
            : .028 * Math.sin(17*time+node.phase) + .015 * Math.sin(23*time+.6*node.phase));
        const bendZ = strength * (major
            ? -.033 - .064*gust - .040*Math.sin(3*wave) - .014*Math.sin(7*time+node.phase)
            : -.026*gust + .031*Math.sin(13*time+node.phase));
        const xSin = Math.sin(bendX/2), xCos = Math.cos(bendX/2);
        const zSin = Math.sin(bendZ/2), zCos = Math.cos(bendZ/2);
        return [zCos*xSin,zSin*xSin,zSin*xCos,zCos*xCos].map(format);
    }

    function write() {
        const rig = ['vice-rig 2', `id ${id}`];
        for (const node of nodes) {
            const parent = nodes[node.parent]?.pivot ?? [0,0,0];
            const local = node.pivot.map((value, i) => format(value - parent[i]));
            rig.push(`node "${node.name}" ${node.parent} ${local.join(' ')} 0 0 0 1 1 ${node.mesh ?? 'none'}`);
        }
        for (const [partIndex, part] of parts.entries()) {
            const weights = binding.get(part);
            if (part.vertices.size !== weights.length || weights.includes(undefined))
                throw new Error(`Incomplete cocoplum weights for ${part.name}`);
            rig.push(`skin ${partIndex+1} ${joints.length} ${weights.length}`);
            for (const index of joints) {
                const pivot = nodes[index].pivot.map(value => format(-value));
                rig.push(`${index} 1 0 0 0 0 1 0 0 0 0 1 0 ${pivot.join(' ')} 1`);
            }
            for (const joint of weights) rig.push(`${joint} 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0`);
        }
        for (const [name,strength] of [['Coastal breeze',1],['Rain gusts',1.65]]) {
            rig.push(`clip "${name}" ${clipLength}`);
            for (const index of joints.slice(1)) {
                rig.push(`track ${index} 1 0 ${keyIntervals+1}`);
                for (let sample = 0; sample <= keyIntervals; sample++) {
                    rig.push(`${sample*clipLength/keyIntervals} ${rotation(nodes[index],sample,strength).join(' ')}`);
                }
            }
        }
        const directory = new URL('assets/presentation/', root);
        mkdirSync(directory, {recursive: true});
        writeFileSync(new URL('cocoplum-wind.vrig', directory), rig.join('\n') + '\n');
    }

    return {attach, face, write};
}
