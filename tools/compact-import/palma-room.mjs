import {readFileSync, writeFileSync} from 'node:fs';
import {root, Surface} from './asset.mjs';

const id = (value) => 'c9000000-0000-4000-8000-' + value.toString(16).padStart(12, '0');
const anchor = [15.09, 1.61, -4];
const finishes = [
    ['plaster', 40024, 1], ['terrazzo', 40025, 2], ['walnut', 40026, 1],
    ['ceramic', 40027, 1.05], ['decor', 40021, 1],
];
const batches = new Map(finishes.map(([key,material,repeat],i) => [
    key,{mesh: new Surface('palma-room-'+key,id(51020+i)), material:id(material), repeat},
]));
const trim = {
    frame:[768,1024,128,128], brass:[1152,1024,128,128], cream:[0,1024,128,128],
    green:[256,1024,128,128], tan:[128,1024,128,128], red:[384,1024,128,128],
    menu:[1024,768,512,256], wallSign:[0,0,512,512],
};
const local = ([u,y,d]) => [11.98-d-anchor[0], y-anchor[1], u];
const difference = (a,b) => a.map((value,i) => value-b[i]);
const cross = (a,b) => [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];

function face(points, material, tile, color = [1,1,1]) {
    const batch = batches.get(material);
    const p = points.map(local);
    const n = cross(difference(p[1],p[0]),difference(p[2],p[0]));
    const magnitude = Math.hypot(...n);
    if (magnitude < 1e-9) return;
    const normal = n.map((value) => value/magnitude);
    const axis = Math.abs(n[0]) > Math.abs(n[2]) ? 2 : 0;
    const floor = Math.abs(normal[1]) > .707;
    const t = [[0,1],[1,1],[1,0],[0,0]];
    batch.mesh.addFace(p.map((position,i) => ({
        position,
        normal,
        uv: tile ? [(tile[0]+5+t[i][0]*(tile[2]-10))/1536,(tile[1]+5+t[i][1]*(tile[3]-10))/1280] :
            [position[floor ? 0 : axis]/batch.repeat, -position[floor ? 2 : 1]/batch.repeat],
    })),{color});
}

function box([x,y,d],[w,h,l],material,tile,color) {
    const a=x-w/2,b=x+w/2,c=y-h/2,e=y+h/2,f=d-l/2,g=d+l/2;
    for (const points of [
        [[a,c,g],[b,c,g],[b,e,g],[a,e,g]], [[b,c,f],[a,c,f],[a,e,f],[b,e,f]],
        [[b,c,g],[b,c,f],[b,e,f],[b,e,g]], [[a,c,f],[a,c,g],[a,e,g],[a,e,f]],
        [[a,e,g],[b,e,g],[b,e,f],[a,e,f]], [[a,c,f],[b,c,f],[b,c,g],[a,c,g]],
    ]) face(points,material,tile,color);
}

function cylinder([x,y,z], radius, height, tile, color, top = radius, sides = 16) {
    const at = (angle, vertical, r) => [x+r*Math.cos(angle), y+vertical, z+r*Math.sin(angle)];
    for (let i=0; i<sides; i++) {
        const a=i*2*Math.PI/sides, b=(i+1)*2*Math.PI/sides;
        const a0=at(a,0,radius), b0=at(b,0,radius), a1=at(a,height,top), b1=at(b,height,top);
        face([a0,a1,b1,b0],'decor',tile,color);
        face([[x,y+height,z],b1,a1],'decor',tile,color);
    }
}

box([0,.10,-3.06],[11.84,.199,6.30],'terrazzo');
box([0,3.12,-3.06],[11.84,.20,6.30],'plaster');
box([0,1.65,-6.22],[11.84,2.94,.18],'plaster');
for (const side of [-1,1]) {
    box([side*5.85,1.64,-3.06],[.18,2.95,6.30],'plaster');
    box([side*5.745,.795,-3.06],[.035,1.18,6.04],'ceramic');
    box([side*5.706,1.411,-3.06],[.068,.080,6.06],'walnut');
    box([side*5.709,.245,-3.06],[.072,.088,6.06],'decor',trim.frame);
}
box([-2.91,1.676,-6.096],[5.72,1.64,.060],'ceramic');
box([0,.25,-6.096],[11.65,.10,.061],'decor',trim.frame);
box([-2.96,2.84,-5.79],[5.72,.22,.72],'walnut');
box([-2.96,2.707,-5.63],[5.69,.054,.14],'decor',trim.frame);
box([2.98,1.18,-6.071],[3.94,.095,.12],'walnut');
face([[.63,1.76,-6.058],[4.86,1.76,-6.058],[4.86,2.78,-6.058],[.63,2.78,-6.058]],'decor',trim.menu);
for (const u of [.61,4.88]) box([u,2.27,-6.040],[.065,1.091,.065],'walnut');
for (const y of [1.737,2.803]) box([2.745,y,-6.040],[4.335,.065,.065],'walnut');
face([[-5.747,1.73,-1.29],[-5.747,1.73,-3.00],
      [-5.747,2.63,-3.00],[-5.747,2.63,-1.29]],'decor',trim.wallSign);
for (const d of [-1.27,-3.02]) box([-5.72,2.18,d],[.051,.928,.041],'walnut');
for (const y of [1.71,2.65]) box([-5.72,y,-2.145],[.051,.041,1.79],'walnut');
for (const y of [1.59,1.92,2.25]) {
    box([-2.85,y,-5.83],[4.7,.051,.44],'walnut');
    box([-2.85,y+.011,-5.599],[4.72,.035,.031],'walnut');
    for (const u of [-4.83,-2.69,-.77]) box([u,y-.085,-5.98],[.053,.155,.241],'decor',trim.brass);
}

// Counter stock has volume and is set back behind the pastry display.
for (const [i,u] of [-4.86,-4.61,-4.32,-3.85,-3.57,-3.19,-2.69,-2.42,-2.13,-1.65,-1.37,-1.06].entries()) {
    const height = .132+(i*17%7)*.017;
    const depth = -5.81+(i*11%9)*.007;
    const y = i<9 ? 2.277 : 1.947;
    const bag = [trim.tan, trim.red, trim.frame][i%3];
    box([u,y+height/2,depth],[.139,height,.080],'decor',bag);
    box([u,y+height*.46,depth+.043],[.103,.074,.006],'decor',trim.cream);
    box([u,y+height+.013,depth],[.122,.026,.034],'decor',bag);
}
for (const [i,u] of [-4.88,-4.51,-3.78,-2.74,-2.31,-1.91].entries()) {
    const y = i<4 ? 1.617 : 1.947;
    const h = .109+(i%3)*.024;
    cylinder([u,y,-5.85],.043,h,trim.cream,[.78,.73,.52]);
    cylinder([u,y+h,-5.85],.045,.014,trim.frame,[.80,.78,.71]);
}
box([-3.92,1.427,-3.12],[.764,.016,.345],'decor',trim.brass);
for (const u of [-4.27,-3.57]) {
    box([u,1.348,-3.12],[.020,.146,.018],'decor',trim.brass);
}

for (const [u,d] of [[3.45,-1.61],[3.82,-3.69],[-4.47,-1.06],[3.52,1.20]]) {
    box([u,.921,d],[.725,.043,.64],'walnut');
    box([u,.945,d],[.700,.010,.615],'walnut');
    cylinder([u,.221,d],.046,.679,trim.frame,[.78,.83,.77]);
    cylinder([u,.207,d],.229,.022,trim.frame,[.78,.83,.77]);
}

function plant(u,d,index) {
    cylinder([u,.201,d],.175,.355,trim.red,[.89,.79,.66],.229);
    cylinder([u,.527,d],.230,.038,trim.red,[.91,.79,.68]);
    cylinder([u,.559,d],.207,.012,trim.frame,[.55,.46,.38]);
    for(let i=0;i<12;i++) {
        const angle=i*2.399+index;
        const x=Math.cos(angle),z=Math.sin(angle);
        const length=.24+(i*7%9)*.044, rise=.52+(i*17%11)*.058;
        const width=.080+(i*5%9)*.014;
        const anchor=[u+x*.044,.565,d+z*.044];
        const root=[u+x*.115,rise+.46,d+z*.115];
        face([anchor,[anchor[0]-.009,anchor[1],anchor[2]],root,[root[0]+.011,root[1],root[2]]],
            'decor',trim.green,[.8,1,.7]);
        const point=(t,side) => [root[0]+x*length*t-z*side*width*Math.sin(t*Math.PI),
            root[1]+.22*Math.sin(t*Math.PI)-.23*t*t-.052*Math.abs(side),root[2]+z*length*t+x*side*width*Math.sin(t*Math.PI)];
        for(let j=0;j<10;j++) for (const s of [-1,1]) {
            const a=(j+.01)/10,b=(j+1)/10;
            face([point(a,0), point(b,0), point(b,s), point(a,s)],'decor',trim.green,
                s<0?[.73,1,.72]:[.62,.87,.67]);
        }
    }
}
plant(-5.27,-.56,.5);
plant(5.03,-4.85,2.1);

const env = id(49001), probe = id(30074);
const resources = [env];
const entities = new Map([[probe,
    `spatial ${anchor.join(' ')} 1 reflection_probe 3.11 1.41 5.83 .45 10 enabled resource reflection_environment ${env}`]]);
for (const [index,{mesh,material}] of [...batches.values()].entries()) {
    mesh.write();
    resources.push(mesh.id);
    if (material !== id(40021)) resources.push(material);
    entities.set(id(30075+index),
        `spatial ${anchor.join(' ')} 1 resource render_mesh ${mesh.id} resource render_material ${material}`);
}
const path = new URL('assets/worlds/first_block.vworld',root);
const rows = readFileSync(path,'utf8').trimEnd().split('\n').filter((row) => {
    const [kind,key] = row.split(' ',2);
    return !(kind==='resource' && resources.includes(key)) && !(kind==='entity' && entities.has(key));
});
rows.splice(1,0,...resources.map((key)=>'resource '+key));
for(const [key,definition] of entities) rows.push(`entity ${key} ${definition}`);
writeFileSync(path,rows.join('\n')+'\n');
