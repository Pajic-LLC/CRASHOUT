"""Bake close-range material detail using NumPy and Pillow."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


def skin_surfaces(images, random):
    skin = Image.open(images / "skin.ppm").convert("L")
    fine = np.asarray(skin.filter(ImageFilter.GaussianBlur(.8)), dtype=np.float32) / 255
    smooth = np.asarray(skin.filter(ImageFilter.GaussianBlur(3.1)), dtype=np.float32) / 255
    detail = np.clip(fine - smooth, -.028, .028)
    # Keep broad photographed color out of the normal map. Add fine pore relief separately.
    pore_noise = Image.fromarray(np.uint8(random.random(fine.shape) * 255))
    pores = np.asarray(pore_noise.filter(ImageFilter.GaussianBlur(.82)), dtype=np.float32) / 255 - .5
    height = detail * 3.2 + pores * .48
    dy, dx = np.gradient(height)
    normal = np.stack((-dx, dy, np.ones_like(dx)), axis=-1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    Image.fromarray(np.uint8(np.round((normal * .5 + .5) * 255))).save(images / "skin-normal.ppm")
    roughness = np.clip(.73 - detail * 1.15 - pores * .31, .61, .85)
    orm = np.stack((np.ones_like(roughness), roughness, np.zeros_like(roughness)), axis=-1)
    Image.fromarray(np.uint8(np.round(orm * 255))).save(images / "skin-orm.ppm")


def cabin_grain(images, random):
    size, cells = 256, 32
    sites = random.uniform(.15, .85, (cells, cells, 2))
    y, x = np.mgrid[:size, :size] * (cells / size)
    xx, yy = x.astype(int), y.astype(int)
    nearest = np.full((size, size), np.inf)
    next_nearest = nearest.copy()
    for row in (-1, 0, 1):
        for column in (-1, 0, 1):
            sample = sites[(yy + row) % cells, (xx + column) % cells]
            distance = np.hypot(xx + column + sample[:, :, 0] - x, yy + row + sample[:, :, 1] - y)
            next_nearest = np.minimum(next_nearest, np.maximum(nearest, distance))
            nearest = np.minimum(nearest, distance)
    relief = 1 - np.exp(-5 * (next_nearest - nearest))
    roughness = .73 + .15 * relief
    shade = .73 + .23 * relief
    data = np.stack((relief, roughness, shade), axis=-1)
    Image.fromarray(np.uint8(np.round(data * 255))).save(images / "cabin-grain.ppm")


if __name__ == "__main__":
    images = Path(__file__).resolve().parents[1] / "assets/images"
    random = np.random.default_rng(3019)
    skin_surfaces(images, np.random.default_rng(3020))
    cabin_grain(images, random)
