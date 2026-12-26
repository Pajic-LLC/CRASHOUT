"""Fresh OSM context, fitted directly to v34 landmarks. © OpenStreetMap contributors, ODbL."""

import xml.etree.ElementTree as ET, sys, json, math
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon, LineString, box
from shapely.geometry.polygon import orient
from shapely.ops import transform

xml = ET.parse(sys.argv[1])
nodes = {
    n.get("id"): (
        (float(n.get("lon")) + 80.193) * 100260,
        (float(n.get("lat")) - 25.767) * 110790,
    )
    for n in xml.findall("node")
}
items = []
for way in xml.findall("way"):
    tags = {n.get("k"): n.get("v") for n in way.findall("tag")}
    pts = [nodes[n.get("ref")] for n in way.findall("nd")]
    if not tags or len(pts) < 2:
        continue
    if "building" in tags or "building:part" in tags:
        if len(pts) < 4:
            continue
        p = Polygon(pts).buffer(0)
        if p.geom_type != "Polygon" or p.area < 100:
            continue
    elif "highway" in tags or "railway" in tags:
        p = LineString(pts)
    else:
        continue
    items.append((int(way.get("id")), p, tags))
if len(sys.argv) == 2:
    for i, p, t in items:
        if p.geom_type == "Polygon" and (t.get("name") or t.get("height")):
            print(
                i,
                t.get("name", "-"),
                t.get("height", "?"),
                t.get("building:levels", "-"),
                *(round(v) for v in p.bounds)
            )
    sys.exit()
# Register centres of EAST, Reach, east and west offices, Rise, Heights and 830.
anchors = {
    813418712: (132.95, 8.4),
    813418713: (164.25, 146.95),
    813418714: (156.75, 64.05),
    813418716: (35.3, 64.25),
    813418717: (-57.0, 38.5),
    954745215: (5.65, -91.2),
    995060605: (160.45, -65.85),
}
pairs = []
for i, p, t in items:
    if i not in anchors:
        continue
    x, y, X, Y = p.bounds
    pairs.append([complex((x + X) / 2, (y + Y) / 2), complex(*anchors[i])])
a, b = np.array(pairs).T
rotation = np.vdot(a - a.mean(), b - b.mean())
rotation /= abs(rotation)
shift = b.mean() - rotation * a.mean()


def move(x, y):
    v = rotation * (np.asarray(x) + 1j * np.asarray(y)) + shift
    return v.real, v.imag


err = abs(rotation * a + shift - b)
db = dict(
    landmarks={},
    credit="© OpenStreetMap contributors, ODbL 1.0",
    source="https://api.openstreetmap.org/api/0.6/map?bbox=-80.1977,25.7633,-80.1885,25.7738",
    center_fit_residuals_m=err.tolist(),
    buildings=[],
    links=[],
)


def path(poly):
    return [[round(x, 3), round(y, 3)] for x, y in poly.coords]


for i, p, t in items:
    q = transform(move, p)
    if i in (
        *range(813418712, 813418719),
        300449063,
        300462441,
        255188232,
        1472210259,
        1472210260,
        1472210261,
        954745212,
        954745215,
        954745216,
        995060605,
    ):
        db["landmarks"][str(i)] = path(q.exterior)
    if q.geom_type == "LineString":
        if t.get("highway") not in [
            "primary",
            "secondary",
            "tertiary",
            "trunk",
            "motorway",
            "primary_link",
            "residential",
        ] and t.get("railway") not in [
            "monorail",
            "light_rail",
            "people_mover",
            "subway",
        ]:
            continue
        rail = "railway" in t
        if not rail:
            q = q.difference(box(-44, -132, 151, 155))
        if q.is_empty:
            continue
        for line in getattr(q, "geoms", [q]):
            if line.length < 5:
                continue
            db["links"].append(
                dict(
                    way=i,
                    name=t.get("name"),
                    rail=rail,
                    lanes=int(t.get("lanes", "2").split(";")[0]),
                    pts=path(line),
                )
            )
        continue
    if not q.is_valid or q.is_empty:
        continue
    x, y = q.centroid.coords[0]
    neighbours = {
        435378384,
        436110281,
        435237577,
        435578816,
        435578493,
        436109442,
        435237191,
        435532183,
        436124777,
    }
    if (
        i not in neighbours
        and q.intersects(box(-84, -114, 191, 187))
        and i not in (435374802, 435731870)
    ):
        continue
    if not (-275 < x < 492 and -345 < y < 570):
        continue
    height = t.get("height", "").split(" ")[0]
    try:
        h = float(height) if height else float(t["building:levels"]) * 3.21
    except (KeyError, ValueError):
        continue
    if (
        i not in neighbours
        and (h < 24 or (not t.get("name") and h < 55))
        and i
        not in (
            435374802,
            435731870,
            435388983,
            435844851,
            467881434,
            483446239,
        )
    ):
        continue
    if q.area < 240 or i in (
        436125524,
        467881434,
        467881431,
        467881433,
        993169130,
        301421477,
        1105062273,
        1105062274,
        1105062279,
        1105062280,
        453591591,
    ):
        continue
    q = orient(q)
    db["buildings"].append(
        dict(
            way=i,
            name=t.get("name"),
            height=h,
            levels=(
                int(t["building:levels"])
                if t.get("building:levels", "").isdigit()
                else None
            ),
            use=t.get("building", t.get("building:part")),
            pts=path(q.exterior),
        )
    )
Path(sys.argv[2]).write_text(json.dumps(db, indent=1))
print(err, len(db["buildings"]), len(db["links"]))
for row in db["buildings"]:
    print(
        row["way"],
        row["name"],
        round(row["height"]),
        tuple(np.mean(row["pts"], axis=0).astype(int).tolist()),
    )
