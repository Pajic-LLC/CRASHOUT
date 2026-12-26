"""Open the saved meshes. Compare display glass to the edges of the mapped podiums.
Tests the eight street faces. Recessed doors and horizontal cabinet tops are excluded.
"""

import csv, sys, json
from pathlib import Path

w = Path(sys.argv[-1])
if "--" in sys.argv:
    import bpy

    from mathutils import Vector

    graph = bpy.context.evaluated_depsgraph_get()
    rows = []
    plan = json.loads((w / "tenants.json").read_text())["fronts"]
    for ob in bpy.context.scene.objects:
        run = ob.get("retail_run")
        if run not in ("Miami W", "Miami E", "Miami NW", "Miami NE"):
            continue
        glass = []
        for f in ob.data.polygons:
            if (
                abs(f.normal.x) < 0.999
                or "• vitrine" not in ob.data.materials[f.material_index].name
            ):
                continue
            glass.append(
                [tuple(ob.matrix_world @ ob.data.vertices[v].co) for v in f.vertices]
            )
        assert len(glass) >= 3
        extreme = (max if run.endswith("W") else min)(face[0][0] for face in glass)
        pts = [p for face in glass for p in face if abs(p[0] - extreme) < 0.001]
        # A matching boundary is insufficient if a legacy screen covers the shop.
        direction = Vector((1, 0, 0)) if run.endswith("W") else Vector((-1, 0, 0))
        bottom = min(p[2] for p in pts)
        y0 = min(p[1] for p in pts)
        y1 = max(p[1] for p in pts)
        hits = []
        for j in range(17):
            start = (
                Vector((extreme, y0 + (y1 - y0) * (j + 0.5) / 17, bottom + 1.424))
                + direction * 1.6
            )
            ok, _, _, _, target, _ = bpy.context.scene.ray_cast(
                graph, start, -direction, distance=2.87
            )
            hits.append(target.name if ok else "")
        f = next(
            f
            for f in plan
            if f["segment"] == ob["segment"]
            and f["run"] == run
            and f["name"] == ob["store"]
            and f["level"] == ob["level"]
        )
        sign = 1 if run.endswith("W") else -1
        yc = (f["start"][1] + f["end"][1]) / 2 + sign * f["entry"][0]
        # Allow rays through the actual aperture to miss. Any other
        # object masking the doorway remains a failure.
        visible = hits.count(ob.name) + sum(
            not hit and abs(y0 + (y1 - y0) * (j + 0.5) / 17 - yc) < f["entry"][1]
            for j, hit in enumerate(hits)
        )
        print(ob.name, visible, "/ 17", set(hits) - {ob.name})
        assert visible >= 14, (ob.name, hits)
        rows.append(
            dict(name=ob["store"], level=ob["level"], run=run, pts=pts, hits=hits)
        )
    assert len(rows) == 8
    (w / "vitrines.json").write_text(json.dumps(rows))
else:
    from shapely.geometry import Point, Polygon

    db = json.loads((w / "survey.json").read_text())["landmarks"]
    rows = json.loads((w / "vitrines.json").read_text())
    ledger = json.loads((w / "tenants.json").read_text())["fronts"]
    with (w / "Avenue.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "Store",
                "Level",
                "Elevation",
                "OSM podium",
                "Display plane x (m)",
                "South end y (m)",
                "North end y (m)",
                "Maximum vertex offset to podium boundary (m)",
            ]
        )
        for r in rows:
            way = "1472210259" if r["run"].endswith("W") else "1472210260"
            boundary = Polygon(db[way]).boundary
            pts = r["pts"]
            offset = max(Point(p[:2]).distance(boundary) for p in pts)
            face = next(
                m for m in ledger if all(m[k] == r[k] for k in ("run", "name", "level"))
            )
            assert abs(face["start"][0] - pts[0][0]) < 0.001
            ys = [p[1] for p in pts]
            if r["name"] == "Apple":
                assert r["level"] == 2
                assert (
                    abs(min(ys) - 11.94) < 0.01 and 14.8 < max(ys) - min(ys) < 15.1
                ), "Check north window extent"
            writer.writerow(
                [
                    r["name"],
                    r["level"],
                    r["run"],
                    way,
                    *[round(v, 4) for v in (pts[0][0], min(ys), max(ys), offset)],
                ]
            )
            assert offset < 0.03, (r["name"], offset)
