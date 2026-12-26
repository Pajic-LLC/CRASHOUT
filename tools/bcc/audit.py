"""Inspect the saved .blend, separately from generation.

Cross-check the actual triangulated roof edges against the registered polygons.
The 46 contextual outlines were authored from the same map, so this checks for
placement or export mistakes. It does not measure OSM's real-world accuracy.
"""

from pathlib import Path
import json, csv, sys, math

w = Path(sys.argv[-1])
if "--" in sys.argv:
    import bpy

    records = {}
    for o in bpy.context.scene.objects:
        idx = o.get("checkpoint")
        if idx is not None and 60 <= idx < 133:
            raise ValueError(o.name)
        if "osm_way" not in o:
            continue
        assert not o.hide_render
        way = str(o["osm_way"])
        assert way not in records
        faces = []
        for f in o.data.polygons:
            if len(f.vertices) != 3:
                continue
            pts = [o.matrix_world @ o.data.vertices[i].co for i in f.vertices]
            if max(v.z for v in pts) - min(v.z for v in pts) < 0.00001:
                faces.append([tuple(v) for v in pts])
        records[way] = faces
    (w / "roofs.json").write_text(json.dumps(records))
    print("Checked buildings", len(records), "Linked files", len(bpy.data.libraries))
else:
    from shapely.geometry import Polygon
    from shapely.ops import unary_union

    data = json.loads((w / "survey.json").read_text())["buildings"]
    roofs = json.loads((w / "roofs.json").read_text())
    assert len(data) == len(roofs)
    records = []
    for item in data:
        way = str(item["way"])
        p = Polygon(item["pts"])
        q = unary_union(
            [
                Polygon([(x, y) for x, y, z in face])
                for face in roofs[way]
                if abs(face[0][2] - item["height"]) < 0.001
            ]
        )
        iou = q.intersection(p).area / q.union(p).area
        dist = q.boundary.hausdorff_distance(p.boundary)
        records.append(
            [way, item["name"] or "", item["height"], round(iou, 7), round(dist, 6)]
        )
    with (w / "Context.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "OSM way",
                "mapped name",
                "roof z (m)",
                "roof polygon IoU",
                "boundary Hausdorff (m)",
            ]
        )
        writer.writerows(records)
    print(
        "Context rings",
        len(records),
        "Lowest agreement",
        min(r[3] for r in records),
        "Maximum edge deviation",
        max(r[-1] for r in records),
    )
    if any(r[3] < 0.999 or not math.isfinite(r[4]) or r[4] > 0.01 for r in records):
        raise ValueError("Check Context.csv for changed placement")
