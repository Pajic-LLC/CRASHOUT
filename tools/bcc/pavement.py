"""Derive cavity and paint wear from the existing CC0 road scan at its native scale."""

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter


def maps(diffuse, normal, roughness, marking):
    # Convert OpenGL tangent normals to image-space slopes (+V points up).
    n = np.asarray(normal, dtype=np.float32) / 127.5 - 1
    nz = np.maximum(n[..., 2], 0.35)
    u, v = -n[..., 0] / nz, n[..., 1] / nz
    # Positive curvature means a recess. Compare two footprints to keep
    # both fine aggregate and the wider joints. No baked directional light.
    pit = np.zeros_like(u)
    for radius in (1.2, 5.0):
        dx = gaussian_filter(u, radius, order=(0, 1), mode="wrap")
        dy = gaussian_filter(v, radius, order=(1, 0), mode="wrap")
        pit += np.maximum(0, dx + dy) * radius
    ao = np.exp(-0.83 * pit).clip(0.49, 1)
    rgb = np.asarray(diffuse, dtype=np.float32)
    g = np.asarray(roughness, dtype=np.float32)
    if marking:
        # Paint binds to the high aggregate but flakes in deep cracks.
        gray = rgb.mean(axis=2)
        coat = ((gray - 27) / 34).clip(0, 1) * ((ao - 0.57) / 0.34).clip(0, 1)
        white = (
            np.array([195, 192, 181], dtype=np.float32) + (gray[..., None] - 84) * 0.32
        )
        rgb = rgb + (white - rgb) * coat[..., None]
        g = g + (g * 0.51 + 44 - g) * coat

    def image(a):
        return Image.fromarray(np.uint8(np.clip(a + 0.5, 0, 255)))

    return image(rgb), image(ao * 255), image(g)
