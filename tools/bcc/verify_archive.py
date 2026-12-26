"""Reload the handoff in a clean Blender process and compare the packed inputs."""

import bpy, sys, json, hashlib
from pathlib import Path

root = Path(sys.argv[-1])
d = bpy.data
checks = json.loads((root / "checks.json").read_text())
assert len(d.libraries) == 0
for n in ("README.md", "credits.md", "checks.json", "tenants.json", "survey.json"):
    assert d.texts.get(n)
for path in (root / "maps").iterdir():
    if path.suffix.lower() not in (".png", ".jpg", ".hdr"):
        continue
    im = d.images.get(path.name)
    assert im and im.packed_file, path
    assert (
        hashlib.sha256(im.packed_file.data).digest()
        == hashlib.sha256(path.read_bytes()).digest()
    ), path
    assert min(im.size) > 0, path
for im in d.images:
    if im.source == "FILE":
        assert im.packed_file, im.name
assert sum(o.name.startswith("Retail |") for o in d.objects) == checks["fronts"]
print(
    "Packed images",
    sum(im.packed_file is not None for im in d.images),
    "Retail assemblies",
    checks["fronts"],
    "Room panoramas",
    len(checks["rooms"]),
)

# Trace each pane at eye height from the terrace. Check the saved geometry,
# including any separately batched returns that can reseal the new opening.
from mathutils import Vector

scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()
for bay in range(24):
    u = (bay + 0.5) * 1.5
    eye = Vector((94.97 + u * 0.99947 - 0.03255, -29.63 + u * 0.03255 + 0.99947, 1.53))
    hit, pt, n, idx, ob, _ = scene.ray_cast(
        deps, eye, Vector((0.03255, -0.99947, 0)), distance=1.6
    )
    if bay in (19, 20):
        assert not hit, (bay, ob)
    else:
        assert hit and ob.name.startswith("Gekkō |"), (bay, ob)
        assert ob.data.materials[ob.data.polygons[idx].material_index].name.endswith(
            "• vitrine"
        ), bay
print("SLS Lux north facade verified at 22 panes and two clear entry bays")

# Re-test the previously open void and two continuous public aisles from the
# reloaded package. The deck surface lives at 5.45 m above the project datum.
for x in range(130, 176):
    for y in (31.78, 44.68):
        hit, pt, _, _, ob, _ = scene.ray_cast(
            deps, Vector((x, y, 6.96)), Vector((0, 0, -1)), distance=1.58
        )
        assert hit and 5.42 <= pt.z < 5.47, (x, y, pt, ob)
for x, y in [(134.5, 38.2), (141, 38), (155, 36), (165, 41), (171.5, 38)]:
    hit, pt, _, _, ob, _ = scene.ray_cast(
        deps, Vector((x, y, 5.7)), Vector((0, 0, -1)), distance=0.32
    )
    assert hit and 5.42 <= pt.z < 5.47 and ob.name.startswith("East garden"), (
        x,
        y,
        pt,
        ob,
    )
for z, x, store in [(7.02, 175, "ZARA"), (12.31, 171, "PASIÓN DEL CIELO")]:
    hit, pt, _, _, ob, _ = scene.ray_cast(
        deps, Vector((x, 38.28, z)), Vector((1, 0, 0)), distance=3.1
    )
    # Look beside the open portal, into the fixed light.
    if not hit or ob.get("store") != store:
        hit, pt, n, idx, ob, _ = scene.ray_cast(
            deps, Vector((x, 40.32, z)), Vector((1, 0, 0)), distance=3.1
        )
    assert hit and ob.get("store") == store, (store, ob)
print("Checked east garden aisles, inlay, Zara and cafe sightlines")


# South-of-Eighth roof checks.
s = bpy.context.scene
d = bpy.context.evaluated_depsgraph_get()
screen = next(x for x in s.objects if x.name.startswith("830 Brickell | pivot"))
print("Garage vanes", screen["articulated_panels_static"])
for x, y, z in [(41, -95, 166.6), (-25, -94, 161), (113, -48, 189)]:
    hit, pt, n, idx, ob, _ = s.ray_cast(
        d, Vector((x, y - 6.83, z + 3)), Vector((0, 0, -1)), distance=4
    )
    print(x, y, "pool", round(pt.z, 3), ob.name)
    assert hit and ob.data.materials[
        ob.data.polygons[idx].material_index
    ].name.endswith("• pool")
for y in [32.62, 34.39, 42.15, 43.94]:
    hit, pt, n, idx, ob, _ = s.ray_cast(
        d, Vector((172.86, y, 12.2)), Vector((0, 0, -1)), distance=1
    )
    assert hit and ob.name.startswith("Garden cafe |"), (ob, y)
print("Four bistro tables checked")


# The lobby must be visible through a single layer of real glazing at both
# former floor bands, with real room depth before reaching the slatted wall.
for x in (164, 170):
    for z in (1.48, 4.43):
        direction = Vector((0, -1, 0))
        hit, pt, n, idx, ob, _ = scene.ray_cast(
            deps, Vector((x, -25, z)), direction, distance=7
        )
        assert hit and ob.name.startswith("830 foyer |")
        assert ob.data.materials[ob.data.polygons[idx].material_index].name.endswith(
            "• vitrine"
        )
        hit, far, n, idx, ob, _ = scene.ray_cast(
            deps, pt + 0.01 * direction, direction, distance=20
        )
        assert hit and ob.name.startswith("830 lobby |") and (pt - far).length > 12
print("830 Brickell lobby glazing and depth verified")

# Test the geometry, including non-convex portions of the restaurant footprints.
ledger = json.loads((root / "tenants.json").read_text())["fronts"]
deep = [f for f in ledger if f.get("modeled_depth_m")]
assert len(deep) == len(ledger) == 115
blocked = []
for f in deep:
    obj = next(
        o
        for o in scene.objects
        if o.get("segment") == f["segment"]
        and o.get("retail_run") == f["run"]
        and o.get("level") == f["level"]
        and o.get("store") == f["name"]
    )
    s, e = Vector(f["start"]), Vector(f["end"])
    tangent = (e - s).normalized()
    normal = Vector((-tangent.y, tangent.x, 0))
    portal = (s + e) * 0.5 + tangent * f["entry"][0]
    if "portal" in f:
        portal = Vector(f["portal"])
        normal = Vector((*f["approach"], 0))
        tangent = Vector((normal.y, -normal.x, 0))
    # Test the complete public approach and the path to the back fixtures
    # for the corner refits. Start before the old exterior fins and rails.
    crossing = f.get("detail") == "crossings"
    approach, reach = (1.44, 4.9) if crossing else (0.29, 1.65)
    for lateral in [-0.31, 0, 0.31]:
        for height in [0.36, 1.22, 1.72]:
            org = (
                portal + tangent * lateral + Vector((0, 0, height)) - normal * approach
            )
            hit, pt, n, idx, other, _ = scene.ray_cast(
                deps, org, normal, distance=approach + reach
            )
            if hit:
                blocked.append(
                    [
                        f["run"],
                        f["name"],
                        lateral,
                        height,
                        other.name,
                        tuple(round(v, 3) for v in pt),
                    ]
                )
    normal = Vector((-((e - s).normalized()).y, ((e - s).normalized()).x, 0))
    proj = [(v.co - s).dot(normal) for v in obj.data.vertices]
    assert max(proj) > 6.6, (f["name"], max(proj))
    # Probe above the main display plinths and below the lintel.
    clear = 0
    for i in range(1, 10):
        org = s.lerp(e, i / 10) + normal * 1.21 + Vector((0, 0, 1.98))
        hit, pt, n, idx, other, _ = scene.ray_cast(deps, org, normal, distance=6)
        if hit and other == obj and (pt - org).length > 3.9:
            clear += 1
    print("Bay", f["name"], clear)
    # Freestanding fixtures can interrupt a sightline. The entry test above checks movement.
(root / "door-obstructions.json").write_text(json.dumps(blocked, indent=2))
print("Blocked door samples", len(blocked), blocked[:6])
assert not blocked, "Inspect door-obstructions.json"
db = json.loads((root / "survey.json").read_text())
for way in [300449063, 300462441, 255188232]:
    ob = next(o for o in scene.objects if o.get("way") == way)
    slab = 0.48 if way == 300449063 else 0.167
    rim = {
        tuple(round(k, 3) for k in v.co[:2])
        for v in ob.data.vertices
        if abs(v.co.z - slab) < 1e-5
    }
    assert rim == set(map(tuple, db["landmarks"][str(way)])), (way, rim)
    print("Mapped slab", way, len(rim))

# Test the actual surfaces facing the street, including the opaque part of the frontage.
# Glazing-only validation would also pass with a full-width window in place of the wall.
for y, z, finish in [
    (2.95, 7.8, "satin porcelain"),
    (5.82, 7.72, "backlit"),
    (10.3, 7.31, "satin porcelain"),
    (12.6, 7.58, "vitrine"),
    (19.88, 7.58, "vitrine"),
    (2.83, 3.92, "oxide"),
    (9.8, 1.7, "vitrine"),
]:
    hit, pt, _, index, obj, _ = scene.ray_cast(
        deps, Vector((65.5, y, z)), Vector((-1, 0, 0)), distance=2.35
    )
    assert hit and obj.get("retail_run") == "Miami W", (y, z, obj)
    found = obj.data.materials[obj.data.polygons[index].material_index].name
    assert ("• " + finish) in found, (y, z, found)
print("West corner checked against October 2026 frontage sequence")
# Check from beyond the outer edge of the former gallery. A rail could hide the sign
# from street level even if the central ray at 1.6 m in front of the glass is clear.
for z in (6.03, 6.57, 7.71):
    hit, point, _, _, owner, _ = scene.ray_cast(
        deps, Vector((68.51, 5.82, z)), Vector((-1, 0, 0)), distance=5.0
    )
    assert hit and owner.get("store") == "Apple", (owner, point)
