import { normalise } from './asset.mjs';

const cross = (a, b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];
const subtract = (a, b) => a.map((value, i) => value - b[i]);

export function addCabinDetails(surface, finishes) {
    // Instrument panel in fitted vehicle coordinates. The face follows the
    // upward tilt of the binnacle so it can be seen from the driver eye.
    const panel = (x, y, offset = 0) => [x, .395 + y, .275 + .67*y - offset];
    const shape = (points, finish, offset = 0) => {
        const positions = points.map(([x,y]) => panel(x,y,offset));
        const origin = positions[0];
        const normal = normalise(cross(subtract(positions[2],origin),subtract(positions[1],origin)));
        surface.addFace(positions.reverse().map((position) => ({position,normal})), finishes[finish]);
    };
    const rectangle = (x, y, width, height, finish, offset = 0) =>
        shape([[x-width/2,y-height/2],[x+width/2,y-height/2],
            [x+width/2,y+height/2],[x-width/2,y+height/2]], finish, offset);

    shape([[.142,-.104],[.552,-.104],[.548,.031],[.520,.071],
        [.177,.071],[.146,.029]], 'molded-trim');
    shape([[.160,-.088],[.534,-.088],[.528,.024],[.507,.052],
        [.187,.052],[.163,.020]], 'instrument-black', .004);
    for (const [cx, radius, needle] of [[.256,.066,3.75],[.435,.057,3.12]]) {
        const cy = -.022;
        const point = (angle, r) => [cx+Math.cos(angle)*r, cy+Math.sin(angle)*r];
        const ring = (inner, outer, finish, offset) => {
            for (let i = 0; i < 32; i++) {
                const a = i*Math.PI/16, b = (i+1)*Math.PI/16;
                shape([point(a,inner),point(a,outer),point(b,outer),point(b,inner)], finish, offset);
            }
        };
        ring(radius*.94,radius,'satin-bezel',.006);
        ring(radius*.21,radius*.23,'molded-trim',.006);
        for (let i = 0; i <= 24; i++) {
            const a = Math.PI * (1.24 - 1.49*i/24);
            const low = radius*(i%4===0 ? .72 : .83);
            shape([point(a-.012,low),point(a-.012,radius*.9),
                   point(a+.012,radius*.9),point(a+.012,low)], 'instrument-mark', .008);
        }
        shape([point(needle-.26,radius*.12),point(needle,radius*.83),
               point(needle+.26,radius*.12)], 'instrument-needle', .009);
        rectangle(cx,cy,.013,.010,'satin-bezel',.010);
    }
    rectangle(.346,-.045,.047,.021,'molded-trim',.007);
    for (let i = 0; i < 5; i++)
        rectangle(.33+i*.008,-.045,.004,.006,'instrument-mark',.008);

    rectangle(.006,-.037,.157,.083,'molded-trim',.002);
    rectangle(.006,-.037,.143,.068,'instrument-black',.005);
    for (let i = 0; i < 5; i++)
        rectangle(.007,-.062+i*.012,.135,.0032,'satin-bezel',.007);
    rectangle(.016,-.035,.015,.023,'molded-trim',.009);
}
