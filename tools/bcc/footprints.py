"""Measure visible shell envelopes in Blender world space. Run in Blender and then Python."""

import sys, json, csv
from pathlib import Path

sections = [
    ("Burger King", 300449063, [300449063], 5.34),
    ("Plaza east", 300462441, [300462441], 5.17),
    ("Plaza west", 255188232, [255188232], 5.17),
    ("EAST", 813418712, [133], 78),
    ("Reach", 813418713, [29], 83),
    ("East office", 813418714, [199], 49),
    ("West office", 813418716, [27], 49),
    ("Rise", 813418717, [198], 85),
    ("830 Brickell", 995060605, [136], 3),
    ("Brickell Heights podium", 954745215, [20], 3),
    ("SLS Lux podium", 954745216, [22], 3),
    ("Solitair podium", 954745212, [135], 3),
    ("BCC west podium", 1472210259, [196, 166, 167], 3),
    ("BCC east podium", 1472210260, [165, 197], 3),
    ("BCC north podium", 1472210261, [28], 3),
]
w = Path(sys.argv[-1])
if "bpy" in sys.modules or "--" in sys.argv:
    import bpy

    out = {}
    for label, i, ids, z in sections:
        pts = set()
        for ob in bpy.context.scene.objects:
            extra = (
                ob.name.startswith("Street elevations")
                or ob.get("retail_run")
                in ("Miami W", "Miami NW", "Miami E", "Miami NE")
            ) and label in (
                "BCC west podium",
                "BCC east podium",
            )
            extra |= label == "830 Brickell" and ob.name.startswith("830 foyer |")
            if ob.hide_render or (
                not extra and ob.get("way", ob.get("checkpoint")) not in ids
            ):
                continue
            co = [ob.matrix_world @ v.co for v in ob.data.vertices]
            for e in ob.data.edges:
                a, b = (co[j] for j in e.vertices)
                if (a.z < z) == (b.z < z):
                    continue
                x, y, _ = a.lerp(b, (z - a.z) / (b.z - a.z))
                if (
                    extra
                    and label != "830 Brickell"
                    and (y > 90 or (x < 75) != (label == "BCC west podium"))
                ):
                    continue
                pts.add((round(x, 4), round(y, 4)))
        assert len(pts) > 2, label
        out[label] = sorted(pts)
    (w / "sections.json").write_text(json.dumps(out))
else:
    from shapely.geometry import Polygon, MultiPoint

    db = json.loads((w / "survey.json").read_text())
    points = json.loads((w / "sections.json").read_text())
    with (w / "Footprints.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            (
                "building",
                "OSM way",
                "section z (m)",
                "outer hull IoU",
                "outer hull centre offset (m)",
                "outer hull Hausdorff (m)",
                "mapped area (m2)",
                "section convex envelope (m2)",
            )
        )
        for label, i, ids, z in sections:
            ring = Polygon(db["landmarks"][str(i)])
            plan = ring.convex_hull
            mesh = MultiPoint(points[label]).convex_hull
            metrics = [
                plan.intersection(mesh).area / plan.union(mesh).area,
                plan.centroid.distance(mesh.centroid),
                plan.hausdorff_distance(mesh),
                ring.area,
                mesh.area,
            ]
            writer.writerow([label, i, z, *[round(v, 4) for v in metrics]])
            print(label, *[round(v, 3) for v in metrics])
