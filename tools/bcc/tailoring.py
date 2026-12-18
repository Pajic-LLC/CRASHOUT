"""Brickell-only actor material bindings for the fitted Tyler asset."""

import numpy as np
import io
from PIL import Image
from scipy.ndimage import gaussian_filter


def install(inputs, ident):
    # The inherited tessellation contains isolated broad hair fins up to
    # 13 cm across. Remove only the outsize faces, retaining the strand roots,
    # rig node and original head, face, curl colour and silhouette.
    key = "assets/character/centre/tyler-hair.vmesh"
    lines = inputs[key].splitlines()
    vertices = np.array(
        [line.split()[1:4] for line in lines if line.startswith(b"vertex ")],
        dtype=float,
    )
    tris = np.array(
        [line.split()[1:4] for line in lines if line.startswith(b"triangle ")],
        dtype=int,
    )
    p, q, r = vertices[tris].transpose(1, 0, 2)
    area = np.linalg.norm(np.cross(p - q, r - q), axis=1) * 0.5
    valid = iter(area < 0.00045)
    inputs[key] = (
        b"\n".join(
            line for line in lines if not line.startswith(b"triangle ") or next(valid)
        )
        + b"\n"
    )
    print(
        "Removed broad hair faces", np.count_nonzero(area >= 0.00045), "of", len(area)
    )

    # Tileable, tangent-space microstructure. This does not replace the
    # authored albedos or the face normal. Roughness is perceptual.
    rng = np.random.default_rng(234)

    def bind(name, number, texture):
        stream = io.BytesIO()
        Image.fromarray(np.uint8(np.clip(texture, 0, 1) * 255 + 0.5)).save(
            stream, "PPM"
        )
        inputs[f"assets/images/{name}.ppm"] = stream.getvalue()
        inputs[f"assets/textures/{name}.vtex"] = (
            f'vice-texture-source 1\nid {ident(number)}\nimage "images/{name}.ppm"\ncolor_space linear\n'
        ).encode()

    for fabric in (False, True):
        n = 512 if fabric else 1024
        u, v = np.mgrid[:n, :n] * 2 * np.pi / n

        def noise(radius):
            x = gaussian_filter(rng.normal(size=(n, n)), radius, mode="wrap")
            return x / np.std(x)

        if fabric:
            field = np.sin(117 * u) * np.sin(117 * v) + 0.32 * noise(0.71)
            gloss = 0.823 + 0.045 * noise(2) + 0.033 * field
        else:
            field = noise(0.56) * 0.38 + noise(1.7) * 0.14
            gloss = 0.668 + 0.046 * noise(14) + 0.036 * noise(1.8)
        normal = np.stack(
            [
                np.roll(field, 1, axis=0) - field,
                np.roll(field, 1, axis=1) - field,
                np.ones_like(field),
            ],
            axis=2,
        )
        normal /= np.linalg.norm(normal, axis=2, keepdims=True)
        base = 8820 if fabric else 8810
        tag = "weave" if fabric else "epidermis"
        bind(tag + "-normal", base, normal * 0.5 + 0.5)
        bind(
            tag + "-orm",
            base + 1,
            np.stack([np.ones_like(gloss), gloss, np.zeros_like(gloss)], axis=2),
        )
    for name in [
        "centre-body",
        "face-skin",
        "centre-shorts",
        "centre-waistband",
        "centre-indigo",
    ]:
        path = "assets/materials/" + name + ".vmat"
        s = inputs[path].decode()
        fabric = name not in ("centre-body", "face-skin")
        base = 8820 if fabric else 8810
        if not fabric:
            s = s.replace("fragment vice_surface_fs", "fragment vice_skin_fs")
        if name != "face-skin":
            s = s.replace(ident(45002), ident(base)).replace(
                "normal_scale 0\n",
                "normal_scale " + (".31" if fabric else ".138") + "\n",
            )
        s = (
            s.replace(ident(45003), ident(base + 1))
            .replace("roughness 0.57", "roughness " + (".985" if fabric else ".898"))
            .replace("roughness 0.63", "roughness .828")
        )
        inputs[path] = s.encode()
    for path in (
        "assets/character/centre/tyler-hair.vmat",
        "assets/materials/centre-espresso.vmat",
    ):
        inputs[path] = inputs[path].replace(b"roughness 0.6\n", b"roughness 0.48\n")
