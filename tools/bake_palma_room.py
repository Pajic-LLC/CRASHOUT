"""Bake the café's scanned finishes and a local HDR environment for its open frontage."""
from pathlib import Path

import numpy as np
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SOURCES = ROOT / "sources/cafe/materials"
FINISHES = (
    ("plaster", "white_plaster_02", (.81, .79, .74), .21, 1),
    ("terrazzo", "terrazzo_tiles", (.76, .85, .89), .72, 1),
    ("walnut", "smoked_walnut_veneer", (.48, .40, .32), .58, 1),
    ("ceramic", "long_white_tiles", (.11, .245, .198), .67, .75),
    ("pavers", "concrete_pavement", (.71, .73, .74), .64, 1),
)


def uid(number):
    return f"c9000000-0000-4000-8000-{number:012x}"


def bake_finishes():
    for i, (name, source, tint, relief, roughness) in enumerate(FINISHES):
        first = 45040 + i * 3
        for offset, (kind, source_kind) in enumerate((("color", "diff"), ("normal", "nor_gl"), ("orm", "arm"))):
            output = f"palma-{name}-{kind}"
            with Image.open(SOURCES / f"{source}_{source_kind}_2k.jpg") as original:
                rgb = original.convert("RGB").resize((1024, 1024), Image.Resampling.LANCZOS)
            if name == "plaster" and kind == "color":
                # A painted finish keeps the scan's pores and small blemishes.
                rgb = Image.blend(rgb, Image.new("RGB", rgb.size, (201, 198, 190)), .66)
            rgb.save(ASSETS / f"images/{output}.ppm")
            colorspace = "srgb" if kind == "color" else "linear"
            (ASSETS / f"textures/{output}.vtex").write_text(
                f'vice-texture-source 1\nid {uid(first + offset)}\n'
                f'image "images/{output}.ppm"\ncolor_space {colorspace}\n'
            )
        (ASSETS / f"materials/palma-{name}.vmat").write_text(f'''vice-render-material 3
id {uid(40024 + i)}
shader "shaders/vice_surface_v3.hlsl"
vertex vice_surface_vs
fragment vice_surface_fs
base_color {' '.join(map(str, tint))} 1
metallic 0
roughness {roughness}
base_color_texture {uid(first)}
normal_texture {uid(first + 1)}
orm_texture {uid(first + 2)}
emissive_texture {uid(45001)}
normal_scale {relief}
emissive_color 0 0 0
emissive_intensity 0
sampler linear linear linear repeat repeat repeat 4
''')


def read_sky(path):
    """Read the scanline RGBE format used by the project's source panorama."""
    with path.open("rb") as stream:
        for line in stream:
            if not line.strip():
                break
        _, height, _, width = stream.readline().split()
        width, height = int(width), int(height)
        encoded = np.zeros((height, width, 4), dtype=np.uint8)
        for row in encoded:
            if stream.read(4) != bytes((2, 2, width >> 8, width & 255)):
                raise ValueError("Unexpected RGBE scanline")
            for channel in range(4):
                pixels = bytearray()
                while len(pixels) < width:
                    count = stream.read(1)[0]
                    pixels.extend(stream.read(1) * (count - 128) if count > 128 else stream.read(count))
                row[:, channel] = np.frombuffer(pixels, dtype=np.uint8)
    return encoded[:, :, :3] * np.exp2(encoded[:, :, 3:].astype(np.float32) - 136)


def write_hdr(path, rgb):
    height, width = rgb.shape[:2]
    mantissa, power = np.frexp(np.max(rgb, axis=-1))
    scale = np.divide(mantissa * 256, np.max(rgb, axis=-1), out=np.zeros_like(mantissa), where=mantissa > 0)
    payload = np.concatenate([rgb * scale[..., None], (power + 128)[..., None]], axis=-1)
    encoded = np.clip(payload, 0, 255).astype(np.uint8)
    with path.open("wb") as stream:
        stream.write(f"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y {height} +X {width}\n".encode())
        for row in encoded:
            stream.write(bytes((2, 2, width >> 8, width & 255)))
            for channel in row.T:
                for start in range(0, width, 128):
                    block = channel[start:start + 128]
                    stream.write(bytes((len(block),)) + block.tobytes())


def bake_probe():
    width, height = 384, 192
    latitude = np.pi * (np.arange(height)[:, None] + .5) / height
    longitude = 2 * np.pi * ((np.arange(width)[None, :] + .5) / width - .5)
    dx = np.sin(latitude) * np.cos(longitude)
    dy = np.broadcast_to(np.cos(latitude), dx.shape)
    dz = np.sin(latitude) * np.sin(longitude)
    rays = np.stack((dx, dy, dz), axis=-1)
    room_half_extents = np.array((3.11, 1.41, 5.83))
    t = room_half_extents / np.maximum(np.abs(rays), 1e-8)
    face = np.argmin(t, axis=-1)
    hit = rays * np.min(t, axis=-1)[..., None]
    opening = (face == 0) & (dx < 0) & (hit[..., 1] < 1.05) & (hit[..., 1] > -1.12)

    plaster = np.array((.31, .272, .219))
    ceiling = np.array((.145, .118, .091))
    floor = np.array((.122, .103, .083))
    room = np.where((face == 1)[..., None], np.where((dy > 0)[..., None], ceiling, floor), plaster)
    daylight = np.exp(-(.27 * (hit[..., 0] + room_half_extents[0]))**2)
    room *= (.36 + .77 * daylight)[..., None]

    sky = read_sky(ASSETS / "images/afternoon.hdr")
    sh, sw = sky.shape[:2]
    environment = (ASSETS / "environments/summer.venv").read_text().splitlines()
    rotation = float(next(line.split()[1] for line in environment if line.startswith("rotation_degrees ")))
    sky_x = (np.mod(longitude + np.deg2rad(rotation) + np.pi, 2 * np.pi) / (2 * np.pi) * sw).astype(int)
    sky_y = (latitude / np.pi * sh).astype(int)
    outside = .8 * np.clip(sky[sky_y, sky_x], .13, 2.25)
    outside = np.where((dy < .0)[..., None], np.array((.47, .47, .43)), outside)
    room = np.where(opening[..., None], outside, room)
    write_hdr(ASSETS / "images/palma-local.hdr", room)


if __name__ == "__main__":
    bake_finishes()
    bake_probe()
