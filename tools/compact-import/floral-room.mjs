// Shop-local coordinates are width, height, and distance toward the street.
export const floralFixtures = [[-2.05,2.357,-3.55],[2.05,2.357,-3.55]];

export function dressFloralRoom(box, panel, room) {
    // Narrow joints and alternating tile faces run past the threshold.
    for (let row = 0; row < 8; row++) {
        for (let column = 0; column < 18; column++) {
            const x = -room + .04 + column * .625;
            const depth = -.05 - row * .58;
            const finish = (column * 5 + row * 3) % 11 < 3 ? 'vase' : 'limestone';
            panel([[x,.233,depth],[x+.610,.233,depth],[x+.610,.233,depth-.568],
                [x,.233,depth-.568]], finish);
        }
    }

    // Fluted counter face. Broad faces and recessed grooves catch light independently.
    box([0,.70,-3.82],[4.38,.93,.66],'fern');
    box([0,.302,-3.465],[4.39,.139,.027],'bronze');
    for (let slat = 0; slat < 48; slat++) {
        const x = -2.116 + slat * .090;
        const bands = [[-.043,-3.475],[-.032,-3.447],[-.016,-3.433],
            [.016,-3.433],[.032,-3.447],[.043,-3.475]];
        for (let segment = 1; segment < bands.length; segment++) {
            const [a, ad] = bands[segment - 1], [b, bd] = bands[segment];
            panel([[x+a,.367,ad],[x+b,.367,bd],[x+b,1.125,bd],[x+a,1.125,ad]], 'fern');
        }
    }
    box([0,1.157,-3.822],[4.52,.053,.768],'oak');
    box([0,1.196,-3.821],[4.46,.027,.71],'oak');

    // Wall-mounted shelves have an open bay at each side for taller stems.
    box([0,1.81,-4.704],[8.76,1.80,.062],'chalk');
    for (const x of [-4.32,-2.94,-1.43,1.43,2.94,4.32]) {
        box([x,1.85,-4.64],[.055,1.78,.081],'oak');
        for (const height of [1.02,1.55,2.08])
            box([x,height-.075,-4.54],[.063,.17,.25],'bronze');
    }
    for (const [x,width] of [[-2.88,2.93],[2.88,2.93],[0,2.72]]) {
        for (const y of [1.02,1.55,2.08]) {
            if (x === 0 && y === 1.55) continue;
            box([x,y,-4.50],[width,.055,.41],'oak');
            box([x,y+.008,-4.278],[width-.04,.046,.037],'oak');
        }
    }
    // A small illuminated glass shade over each work zone.
    for (const [x,y,depth] of floralFixtures) {
        box([x,y+.363,depth],[.16,.074,.16],'bronze');
        box([x,y+.193,depth],[.022,.29,.022],'bronze');
        box([x,y+.038,depth],[.41,.056,.27],'bronze');
        box([x,y,depth],[.36,.029,.21],'opal');
    }

    function vase(x, y, z, scale, finish) {
        const profile = [[.067,0],[.083,.012],[.108,.09],[.113,.17],
            [.10,.235],[.067,.274],[.063,.297],[.067,.309],
            [.056,.309],[.050,.289],[.062,.243],[.077,.18]];
        const ring = (index, sector) => {
            const [radius,height] = profile[index];
            const [lastRadius,lastHeight] = profile[Math.max(index-1,0)];
            const [nextRadius,nextHeight] = profile[Math.min(index+1,profile.length-1)];
            const angle = sector * Math.PI / 14;
            const cosine = Math.cos(angle), sine = Math.sin(angle);
            const rise = nextHeight-lastHeight;
            return {
                position: [x+scale*radius*cosine,y+scale*height,z+scale*radius*sine],
                normal: [rise*cosine,lastRadius-nextRadius,rise*sine],
                uv: [sector/28,1-index/(profile.length-1)],
            };
        };
        for (let index = 0; index < profile.length-1; index++) {
            for (let side = 0; side < 28; side++) {
                const face = [ring(index,side),ring(index+1,side),
                    ring(index+1,side+1),ring(index,side+1)];
                panel(face.map(vertex => vertex.position), finish, {
                    normals: face.map(vertex => vertex.normal),
                    uv: face.map(vertex => vertex.uv),
                });
            }
        }
    }
    function blade(x, y, z, angle, length, spread, rise, finish, twist) {
        const along = [Math.cos(angle),Math.sin(angle)];
        const point = (step, offset) => {
            const t = step / 6;
            const profile = Math.pow(Math.max(.008,Math.sin(Math.PI*t)),.68);
            const width = spread*profile*offset;
            const cup = (.20*offset*offset+twist*offset*t)*spread*profile;
            return [x+along[0]*length*t-along[1]*width,
                y+rise*t+length*.22*Math.sin(Math.PI*t)+cup,
                z+along[1]*length*t+along[0]*width];
        };
        for (let side=0; side<2; side++) {
            const offset = side ? 1 : -1;
            for (let i=0; i<6; i++) {
                const face = [point(i,0),point(i+1,0),point(i+1,offset),point(i,offset)];
                const back = face.map(([px,py,pz]) => [px,py-.0013,pz]).reverse();
                panel(side ? face : face.reverse(), finish);
                panel(side ? back : back.reverse(), finish);
            }
        }
    }
    function bouquet(x, y, z, scale, seed) {
        vase(x,y,z,scale,seed % 2 ? 'vase' : 'celadon');
        for (let stem=0; stem<9; stem++) {
            const angle = stem*2.39996 + seed*.78;
            const spread = .032 + .022*stem;
            const px = x+scale*spread*Math.cos(angle);
            const pz = z+scale*spread*Math.sin(angle);
            const height = scale*(.35+((stem*7+seed)%8)*.039);
            const stemBottom = y+scale*.243;
            for (let side=0; side<3; side++) {
                const a = side * Math.PI*2/3, b = (side+1) * Math.PI*2/3;
                panel([[x+.004*Math.cos(a),stemBottom,z+.004*Math.sin(a)],
                    [px+.003*Math.cos(a),y+height,pz+.003*Math.sin(a)],
                    [px+.003*Math.cos(b),y+height,pz+.003*Math.sin(b)],
                    [x+.004*Math.cos(b),stemBottom,z+.004*Math.sin(b)]],'leaf');
            }
            blade(px,y+height*.84,pz,angle+.25,.142*scale,.039*scale,.035*scale,'leaf',.23);
            for (let petal=0; petal<5; petal++) {
                const color = ['rose','pollen','ivory'][(stem+seed)%3];
                const petalAngle=angle+petal*Math.PI*2/5;
                blade(px,y+height,pz,petalAngle,.069*scale,.033*scale,.016*scale,
                    color,petal%2 ? .22 : -.16);
            }
        }
    }
    for (const [x,depth,scale,seed] of [[-1.42,-3.82,1,1],[.26,-3.84,.77,3],
        [1.49,-3.89,1.06,5]]) {
        bouquet(x,1.211,depth,scale,seed);
    }
    for (const [x,y,scale,seed] of [[-4,1.576,.61,8],[-3.11,2.106,.62,4],
        [-2.38,1.576,.56,7],[2.2,1.576,.62,2],[3.3,2.106,.67,9],[4,1.047,.53,3]]) {
        bouquet(x,y,-4.49,scale,seed);
    }
    for (const x of [-3.75,-3.40,-.72,-.34,1.93,3.61,3.94]) {
        vase(x,2.106,-4.51,.48,x % 2 > 0 ? 'vase' : 'fern');
    }
}
