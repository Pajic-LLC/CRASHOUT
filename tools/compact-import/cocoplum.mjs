import { normalise } from './asset.mjs';

const tau = 2 * Math.PI;
const goldenAngle = Math.PI * (3 - Math.sqrt(5));
const bladeOutline = [[0,0], [.22,.64], [.49,.95], [.76,.91], [.94,.52], [1,0],
    [.92,-.48], [.73,-.91], [.48,-1], [.21,-.60]];

// Alternate, upward-facing leaves and bronze growing tips follow the inland
// cocoplum used for South Florida hedges (UF/IFAS EP553).
export function addCocoplum(leaves, stems, wind, location, toWorld, rotate, leafUv, stemUv) {
    let state = (Math.round(location[0] * 1000) ^ Math.imul(Math.round(location[2] * 1000), 65537)) >>> 0;
    const random = () => {
        state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
        return state / 4294967296;
    };
    const stem = {color: [.075, .042, .024]};
    const vertex = (position, normal, uv, vertexColor) => ({
        position: toWorld(position), normal: rotate(normal), uv, vertexColor,
    });

    function shoot(origin, end, thickness, startJoint, endJoint) {
        const axis = normalise(end.map((value, i) => value - origin[i]));
        const across = normalise([-axis[2], 0, axis[0]]);
        const along = [axis[1] * across[2], axis[2] * across[0] - axis[0] * across[2], -axis[1] * across[0]];
        const rings = [origin, end].map((center, ring) => Array.from({length: 5}, (_, i) => {
            const phi = i * tau / 5;
            const normal = across.map((n, j) => n * Math.cos(phi) + along[j] * Math.sin(phi));
            const radius = ring ? thickness * .23 : thickness;
            return vertex(center.map((value, j) => value + normal[j] * radius), normal, stemUv);
        }));
        for (let i = 0; i < 5; i++) {
            const j = (i + 1) % 5;
            wind.face(stems, [rings[0][i], rings[0][j], rings[1][j], rings[1][i]], stem,
                [startJoint,startJoint,endJoint,endJoint]);
        }
    }

    function leaf(origin, angle, length, inclination, bronze, joint) {
        const x = Math.cos(angle), z = Math.sin(angle);
        const width = length * (.37 + random() * .13);
        const asymmetry = (random() - .5) * .16;
        const variation = .66 + random() * .51;
        const tint = (bronze ? [.24, .097, .045] : [.112, .184, .058]).map(n => n * variation);
        const underside = tint.map((n, i) => n * [.82, .78, 1.05][i]);
        const points = [[.51, 0], ...bladeOutline].map(([u, v]) => {
            const s = width * (v + asymmetry * Math.sin(Math.PI * u));
            const rise = length * (inclination * u + .17 * Math.sin(Math.PI * u) * (1 - .56 * v * v));
            const normal = normalise([-inclination * x - v * z * .29, 1, -inclination * z + v * x * .29]);
            const position = [origin[0] + length * u * x - s * z, origin[1] + rise, origin[2] + length * u * z + s * x];
            return {position, normal, uv: leafUv(u, .5 + .48 * v)};
        });
        const front = points.map(p => vertex(p.position, p.normal, p.uv, tint));
        const back = points.map(p => vertex(p.position, p.normal.map(n => -n), p.uv, underside));
        for (let i = 1; i <= bladeOutline.length; i++) {
            const next = i === bladeOutline.length ? 1 : i + 1;
            wind.face(leaves, [front[0], front[i], front[next]], stem, [joint,joint,joint]);
            wind.face(leaves, [back[0], back[next], back[i]], stem, [joint,joint,joint]);
        }
    }

    for (const center of [-.59, 0, .59]) {
        const crown = center + (random() - .5) * .07;
        const root = [crown, .747, (random() - .5) * .09];
        const phase = random() * tau;
        const trunk = wind.attach(toWorld(root), 0, phase);
        const forks = Array.from({length: 3}, (_, i) => {
            const theta = phase + i * tau / 3;
            const joint = [root[0] + .10 * Math.cos(theta), root[1] + .08 + random() * .08,
                root[2] + .082 * Math.sin(theta)];
            const fork = wind.attach(toWorld(joint), trunk, theta);
            shoot(root, joint, .009, 0, fork);
            return { position: joint, fork };
        });
        for (let branch = 0; branch < 13; branch++) {
            const { position: joint, fork } = forks[branch % forks.length];
            const azimuth = phase + branch * goldenAngle + (random() - .5) * .62;
            const radius = .15 + random() * .20;
            const end = [crown + radius * Math.cos(azimuth),
                root[1] + .19 + .26 * random() + .055 * (1 - Math.abs(center)),
                root[2] + .88 * radius * Math.sin(azimuth)];
            shoot(joint, end, .003 + .003 * random(), fork, fork);
            for (let pair = 0; pair < 7; pair++) {
                const t = .22 + pair * .11 + .05 * (random() - .5);
                for (let side = 0; side < 2; side++) {
                    const position = joint.map((n, i) => n + (end[i] - n) * (t + .048 * side));
                    const direction = azimuth + (side ? 1 : -1) * (.34 + random() * 1.35);
                    const bronze = pair >= 5 && random() < .19;
                    const length = .052 + .036 * random() - (bronze ? .009 : 0);
                    leaf(position, direction, length, -.25 + .92 * random(), bronze, fork);
                }
            }
        }
    }
}

export function bakeCocoplum(atlases, width, leaf, twig, inset) {
    const clamp = n => Math.max(0, Math.min(1, n));
    const height = (u, v) => {
        const across = Math.abs(v - .5);
        const midrib = Math.exp(-across * across * 4400) * (1 - .67 * u);
        const laterals = Math.max(0, Math.cos((u - across * .69) * 47)) ** 16;
        return midrib + .29 * laterals * Math.sin(Math.PI * clamp(u)) * Math.max(0, 1 - across * 2);
    };
    for (let y = 0; y < leaf.size; y++) {
        const v = clamp((y - inset + .5) / (leaf.size - 2 * inset));
        for (let x = 0; x < leaf.size; x++) {
            const u = clamp((x - inset + .5) / (leaf.size - 2 * inset));
            const vein = height(u, v);
            const mottling = 7 * Math.sin(56 * u + 2 * Math.cos(41 * v)) * Math.sin(37 * v);
            const base = Math.round(213 + mottling + 22 * vein - 13 * Math.abs(v - .5));
            const step = 1 / leaf.size;
            const dx = .17 * (height(u - step, v) - height(u + step, v));
            const dy = .17 * (height(u, v - step) - height(u, v + step));
            const normal = normalise([dx, dy, 1]).map(n => Math.round(127.5 * (n + 1)));
            const index = ((leaf.y + y) * width + leaf.x + x) * 3;
            atlases.color.set([base, base, base - 8], index);
            atlases.normal.set(normal, index);
            // The foliage shader reads blue as optical thickness. The blade
            // thins toward its margin, with denser material along the veins.
            const thickness = clamp(.48 - .52 * Math.abs(v - .5) - .22 * u + .40 * vein);
            atlases.orm.set([255, Math.round(154 + mottling + 13 * vein), Math.round(255 * thickness)], index);
        }
    }
    for (let y = 0; y < twig.size; y++) {
        for (let x = 0; x < twig.size; x++) {
            const index = ((twig.y + y) * width + twig.x + x) * 3;
            atlases.color.set([235, 224, 208], index);
            atlases.normal.set([128, 128, 255], index);
            atlases.orm.set([255, 211, 0], index);
        }
    }
}
