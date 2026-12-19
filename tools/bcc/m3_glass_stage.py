"""Pure BMW-only source manifest adapter. It never reads/writes project or world files."""

from __future__ import annotations
from dataclasses import dataclass
import hashlib, json, math
from collections.abc import Mapping, Iterable

BASE = "c9000000-0000-4000-8000-"
ORDER = ("windshield", "rear", "left-front", "right-front", "left-rear", "right-rear")
FACES = (130, 104, 42, 68, 44, 66)
MATERIAL = 52179
MESH_FIRST = 52180
PANE_FIRST = 8790
GLASS_ENTRY = "vice_colored_architectural_glass_fs"


def ident(n):
    return BASE + f"{n:012x}"


def sha(data):
    return hashlib.sha256(data).hexdigest()


@dataclass(frozen=True)
class Pose:
    xyz: tuple[float, float, float]
    xyzw: tuple[float, float, float, float]
    region: int
    scale: tuple[float, float, float] = (1.0, 1.0, 1.0)


@dataclass(frozen=True)
class Bindings:
    resources: tuple[str, ...]
    entities: tuple[str, ...]


def rotate(q, v):
    x, y, z, w = q
    a, b, c = v
    s, t, u = 2 * (y * c - z * b), 2 * (z * a - x * c), 2 * (x * b - y * a)
    return (
        a + w * s + y * u - z * t,
        b + w * t + z * s - x * u,
        c + w * u + x * t - y * s,
    )


def plan(
    *,
    opt_in: bool,
    body: Pose,
    body_entity: str,
    body_resource: str,
    body_sha256: str,
    expected: Mapping[str, str],
    staged: Mapping[str, bytes],
    occupied_ids: Iterable[str],
    loaded_resources: Iterable[str],
) -> Bindings:
    if not opt_in:
        return Bindings((), ())
    if body_entity != ident(2) or body_resource != ident(1100):
        raise ValueError(
            "Only the verified named BMW body carrier may mount these panes"
        )
    if (
        len(body.xyz) != 3
        or len(body.xyzw) != 4
        or body.scale != (1.0, 1.0, 1.0)
        or not all(map(math.isfinite, (*body.xyz, *body.xyzw)))
        or abs(math.hypot(*body.xyzw) - 1) > 0.0001
        or not 0 < body.region < 2**63
    ):
        raise ValueError("BMW authored pose is missing, non-unit, or invalid")
    body_key = "assets/meshes/compact.vmesh"
    receipt_key = "game/m3-glass-local-placements.json"
    material_key = "assets/materials/m3-cabin-glass.vmat"
    shader_key = "assets/shaders/vice_surface_v3.hlsl"
    required = {
        body_key,
        receipt_key,
        material_key,
        shader_key,
        *(f"assets/meshes/m3-glass-{name}.vmesh" for name in ORDER),
    }
    if not required.issubset(expected) or not required.issubset(staged):
        raise ValueError(
            "Missing verified BMW artifact, required pane, or optical shader"
        )
    for key in required:
        if sha(staged[key]) != expected[key]:
            raise ValueError("Unexpected bytes for " + key)
    if body_sha256 != expected[body_key]:
        raise ValueError(
            "Original opaque bytes or a different BMW body were paired with new panes"
        )
    body_lines = staged[body_key].decode().splitlines()
    if f"id {body_resource}" not in body_lines:
        raise ValueError("BMW body geometry no longer keeps its existing mesh ID")
    if (
        f"fragment {GLASS_ENTRY}" not in staged[material_key].decode().splitlines()
        or GLASS_ENTRY not in staged[shader_key].decode()
    ):
        raise ValueError("The exact paired colored-glass shader is required")
    want_res = {ident(MATERIAL), *(ident(MESH_FIRST + i) for i in range(6))}
    pane_ids = {ident(PANE_FIRST + i) for i in range(6)}
    if want_res.intersection(loaded_resources) or pane_ids.intersection(occupied_ids):
        raise ValueError("ID already in use; refuse additive BMW assembly")
    r = json.loads(staged[receipt_key])
    entities = []
    if not isinstance(r, list) or len(r) != 6:
        raise ValueError("Require exactly six verified panes")
    for i, row in enumerate(r):
        role = ORDER[i]
        mesh = ident(MESH_FIRST + i)
        material = ident(MATERIAL)
        entity = ident(PANE_FIRST + i)
        if (
            row["role"],
            row["entity"],
            row["mesh"],
            row["material"],
            row["face_count_per_side"],
        ) != (role, PANE_FIRST + i, mesh, material, FACES[i]):
            raise ValueError("Unexpected BMW panel role, identity or topology")
        panel = staged[f"assets/meshes/m3-glass-{role}.vmesh"].decode().splitlines()
        if (
            f"id {mesh}" not in panel
            or sum(x.startswith("triangle ") for x in panel) != 2 * FACES[i]
        ):
            raise ValueError("Cabin pane mismatch: expected exact two-sided cabin pane")
        p = tuple(map(float, row["body_local_pivot"]))
        if (
            len(p) != 3
            or not all(map(math.isfinite, p))
            or not 0.18 < p[1] < 0.52
            or math.hypot(*p) > 2
        ):
            raise ValueError("Unexpected canonical BMW pane pivot")
        d = rotate(body.xyzw, p)
        xyz = tuple(a + b for a, b in zip(body.xyz, d))
        co = lambda vv: " ".join(format(x, ".16g") for x in vv)
        entities.append(
            f"entity {entity} spatial {co(xyz)} {body.region} transform {co(body.xyzw)} 1 1 1 resource render_mesh {mesh} resource render_material {material}"
        )
    return Bindings(tuple(sorted(want_res)), tuple(entities))


# Local GLB extraction fingerprints. Engine shaders evolve independently.
ASSET_HASHES = {
    "assets/materials/m3-cabin-glass.vmat": "7cc9d09dda51beb283f19147dee2a38bddd92eb220fb01d85ead0faa62ca42bd",
    "assets/meshes/compact.vmesh": "0e8e4deba90f8270ec86deef75a2dd3d8cf14fef736e37181421d2a5c6246d07",
    "assets/meshes/m3-glass-left-front.vmesh": "e0bf9db41d261dff610d50c355e5f483d36a64aa3ffe6469cb2cfd01a24d0054",
    "assets/meshes/m3-glass-left-rear.vmesh": "6b1091673c0f8b815f24f19692f844a51c24bee096314425d97c735908e8747a",
    "assets/meshes/m3-glass-rear.vmesh": "9dd38e954b0bce94a9ac6ee564b40423615d4132966bcf30312ade577977d74c",
    "assets/meshes/m3-glass-right-front.vmesh": "d8db7ec51a02b15f5c13a5df1cc62fc66efe66abf26152a449c2002726d82d24",
    "assets/meshes/m3-glass-right-rear.vmesh": "6e48589d2b3fbec19c8b680d892146772175ea3c35ee68d4910cadee76aba27c",
    "assets/meshes/m3-glass-windshield.vmesh": "c7532fd9592dc1d77d4675201b4100d0f2368dfe47c27382e2eb97c975063f75",
    "game/m3-glass-local-placements.json": "7713826d6b10ada42bca2eb543eaf395fd5d4e0ff4a95702d9b3f2af39630803",
}
