"""Rigid wheel groups of the checked Ddiaz M3. Keep the calipers separate from rolling hubs."""

import io
import numpy as np
from m3_glass_stage import ident, rotate


def install(inputs, rows, resources, car, pose, groups):
    # Split only after verifying the complete six-window donor including original body hash.
    path = "assets/meshes/compact.vmesh"
    mesh = inputs[path].decode().splitlines()
    points = np.array([s.split()[1:] for s in mesh if s.startswith("vertex ")], float)
    triangles = np.array(
        [s.split()[1:] for s in mesh if s.startswith("triangle ")], int
    )
    role = np.full(len(triangles), -1)
    for name, start, count in groups:
        if not any(
            k in name for k in ("SM_Brake_", "SM_Disk_", "SM_Hub_", "M_Tire_High")
        ):
            continue
        sel = slice(start, start + count)
        xyz = points[triangles[sel], :3]
        side = (xyz[:, :, 0] > 0).astype(int) + 2 * (xyz[:, :, 2] < 0)
        assert (side == side[:, 0:1]).all()
        role[sel] = side[:, 0] * 2 + int("SM_Brake_" in name)
    assert np.bincount(role[role >= 0]).tolist() == [2963, 663] * 4

    def emit(index, header, pivot):
        faces = triangles[role == index]
        unique, indices = np.unique(faces.ravel(), return_inverse=True)
        data = points[unique].copy()
        data[:, :3] -= pivot
        out = io.StringIO()
        out.write("\n".join(header) + "\n")
        np.savetxt(out, data, fmt="vertex " + " ".join(["%.9g"] * 11))
        np.savetxt(out, indices.reshape(-1, 3), fmt="triangle %d %d %d")
        return out.getvalue().encode()

    inputs[path] = emit(-1, mesh[:4], np.zeros(3))
    material = car[car.index("render_material") + 1]
    for i in range(8):
        pivot = [
            0.78863 if i & 2 else -0.78863,
            -0.393106,
            -1.235527 if i >= 4 else 1.494799,
        ]
        key = ident(52200 + i)
        name = "m3-wheel-" + str(i)
        header = mesh[:2] + ["name " + name, "id " + key]
        inputs["assets/meshes/" + name + ".vmesh"] = emit(i, header, pivot)
        assert key not in resources
        resources.add(key)
        xyz = np.array(pose.xyz) + rotate(pose.xyzw, pivot)
        p = " ".join(map(str, xyz))
        q = " ".join(map(str, pose.xyzw))
        rows.append(
            f"entity {ident(8800+i)} spatial {p} {pose.region} transform {q} 1 1 1 resource render_mesh {key} resource render_material {material}"
        )
