import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';

export const root = new URL('../../', import.meta.url);
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS)
    .registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
export const writeModel = (path, document) => io.write(path, document);
export const readModel = (path) => io.read(fileURLToPath(new URL(path, root)));

export function normalise(vector) {
    const magnitude = Math.hypot(...vector);
    return vector.map((component) => component / magnitude);
}

export function mapVertex(matrix, position, normal, scale = [1, 1, 1], offset = [0, 0, 0]) {
    const linear = (vector, row) =>
        matrix[row] * vector[0] + matrix[4 + row] * vector[1] + matrix[8 + row] * vector[2];
    const columns = [0, 4, 8].map((start) => matrix.slice(start, start + 3));
    const cross = (a, b) => [a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0]];
    const [a, b, c] = columns;
    const cofactors = [cross(b, c), cross(c, a), cross(a, b)];
    const determinant = a.reduce((sum, value, index) => sum + value * cofactors[0][index], 0);
    const sign = determinant < 0 ? -1 : 1;
    return {
        position: scale.map((factor, row) => (linear(position, row) + matrix[12 + row]) * factor + offset[row]),
        normal: normalise(scale.map((factor, row) =>
            sign * cofactors.reduce((sum, column, index) => sum + column[row] * normal[index], 0) / factor)),
    };
}

export class Surface {
    constructor(name, id, localZ = 0) {
        this.name = name;
        this.id = id;
        this.localZ = localZ;
        this.vertices = new Map();
        this.triangles = [];
    }

    addFace(face, material) {
        if (face.length < 3) return [];
        const indices = face.map(({ position, normal, uv, vertexColor }) => {
            const local = [position[0], position[1], position[2] - this.localZ];
            const key = [...local, ...(vertexColor ?? material.color), ...normal, ...(uv ?? [material.swatch, .5])]
                .map((value) => Number(value.toFixed(6))).join(' ');
            if (!this.vertices.has(key)) this.vertices.set(key, this.vertices.size);
            return this.vertices.get(key);
        });
        for (let i = 1; i < indices.length - 1; i++) {
            const triangle = [indices[0], indices[i], indices[i + 1]];
            if (new Set(triangle).size === 3) this.triangles.push(triangle);
        }
        return indices;
    }

    write() {
        const vertices = Array.from(this.vertices.keys(), (v) => 'vertex ' + v);
        const triangles = this.triangles.map((t) => 'triangle ' + t.join(' '));
        const lines = ['vice-mesh-source 2', 'name ' + this.name, 'id ' + this.id,
            'virtual_geometry dense', ...vertices, ...triangles];
        writeFileSync(new URL('assets/meshes/' + this.name + '.vmesh', root), lines.join('\n') + '\n');
        console.log(this.name, vertices.length, 'vertices,', triangles.length, 'triangles');
    }
}
