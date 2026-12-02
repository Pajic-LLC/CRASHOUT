import { normalise } from './asset.mjs';

// These details are fitted to the assembled nose in front view. Projecting each
// vertex onto the source fascia keeps the outer lamp ends on its curved corners.
export function addFrontDetails(nose, fascia, finishes) {
    const projected = fascia.map(([a, b, c]) => ({a, b, c,
        area: (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1]),
        minX: Math.min(a[0], b[0], c[0]), maxX: Math.max(a[0], b[0], c[0]),
        minY: Math.min(a[1], b[1], c[1]), maxY: Math.max(a[1], b[1], c[1]),
    })).filter(({area}) => Math.abs(area) > 1e-8);
    const heights = new Map();
    function depth(x, y) {
        const key = `${x},${y}`;
        if (heights.has(key)) return heights.get(key);
        let z = -Infinity;
        for (const {a, b, c, area, minX, maxX, minY, maxY} of projected) {
            if (x < minX || x > maxX || y < minY || y > maxY) continue;
            const u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / area;
            const v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / area;
            const w = 1 - u - v;
            if (Math.min(u, v, w) >= -1e-6) z = Math.max(z, u*a[2] + v*b[2] + w*c[2]);
        }
        if (!Number.isFinite(z)) throw new Error(`Front detail misses the fascia at ${key}`);
        heights.set(key, z);
        return z;
    }

    function vertex(x, y, height, bevel = [0, 0]) {
        const dx = (depth(x + .0005, y) - depth(x - .0005, y)) / .001;
        const dy = (depth(x, y + .0005) - depth(x, y - .0005)) / .001;
        return {position: [x, y, depth(x, y) + height],
            normal: normalise([-dx + bevel[0], -dy + bevel[1], 1])};
    }
    function face(vertices, material, side = 1) {
        nose.addFace(side < 0 ? vertices.reverse() : vertices, finishes[material]);
    }
    function strip(path, rows, material, side = 1) {
        const samples = path.map(([u, y, width = 1]) => rows.map(([off, lift, slope]) =>
            vertex(side*u, y + off*width, lift, [0, slope])));
        for (let i = 1; i < samples.length; ++i) {
            for (let j = 1; j < rows.length; ++j) {
                face([samples[i-1][j-1], samples[i][j-1], samples[i][j], samples[i-1][j]], material, side);
            }
        }
    }
    function grilleSlats(limit, y, spacing, count, material, height) {
        for (let row = 0; row < count; ++row) {
            const across = limit(row);
            const path = Array.from({length: 21}, (_, i) => [-across + 2*across*i/20, y + spacing*row]);
            strip(path, [[-.0035, .002, -.7], [.0015, height, -.15], [.004, height-.001, .65],
                [.0055, .002, 1]], material);
        }
    }
    grilleSlats((row) => [.238, .260, .278, .290, .298, .301][row],
        -.127, .018, 6, 'grille-satin', .008);
    grilleSlats((row) => [.390, .423, .440, .446, .434][row],
        -.408, .027, 5, 'grille-polymer', .012);

    for (const side of [1, -1]) {
        const guide = [[.383,-.018,.55],[.406,-.006],[.44,.004],[.49,.011],[.54,.014],
            [.59,.014],[.64,.015],[.69,.016],[.722,.016],[.744,.014],[.759,.004,.6]];
        strip(guide, [[-.010,.002,-.9],[-.007,.011,-.3],[.007,.011,.3],[.010,.002,.9]],
            'lamp-ceramic', side);
        strip(guide, [[-.004,.012,-.4],[.004,.012,.4]], 'lamp-guide', side);

        for (const [u, y, radius] of [[.476,-.041,.022],[.618,-.034,.023]]) {
            const ring = (r, height, slope) => Array.from({length: 24}, (_, i) => {
                const angle = i * Math.PI/12;
                const x = Math.cos(angle), v = Math.sin(angle);
                return vertex(side*(u + x*r), y + v*r*.86, height, [side*x*slope,v*slope]);
            });
            const profiles = [ring(radius * 1.47,.003,.8), ring(radius * 1.24,.018,.6),
                ring(radius,.019,-.4), ring(radius * .78,.014,-.7), ring(radius * .64,.020,.55)];
            const opticalCenter = vertex(side*u,y,.028);
            for (let i = 0; i < 24; ++i) {
                const j = (i+1)%24;
                for (const [index, finish] of ['lamp-ceramic','lamp-bezel','lamp-ceramic','lamp-bezel'].entries()) {
                    const outside = profiles[index], inside = profiles[index+1];
                    face([outside[i],outside[j],inside[j],inside[i]], finish, side);
                }
                face([profiles[4][i],profiles[4][j],opticalCenter], 'lamp-optic', side);
            }
        }

        const marker = [[.697,-.038,.65],[.717,-.027],[.735,-.020],[.751,-.013,.65]];
        strip(marker, [[-.004,.004,-.8],[0,.010,0],[.004,.004,.8]], 'lamp-marker', side);
    }

    // Stamped, recessed badge insert with two polished faces.
    const badge = [[-.027,-.065],[0,-.080],[.027,-.065],[0,-.047]];
    const inner = badge.map(([x,y]) => [x*.77,-.064+(y+.064)*.66]);
    for (let i = 0; i < badge.length; ++i) {
        const j = (i+1)%badge.length;
        face([vertex(...badge[i],.010),vertex(...badge[j],.010),
            vertex(...inner[j],.018),vertex(...inner[i],.018)], 'lamp-bezel');
        face([vertex(...inner[i],.018),vertex(...inner[j],.018),vertex(0,-.064,.019)],
            i < 2 ? 'lamp-ceramic' : 'lamp-optic');
    }
}
