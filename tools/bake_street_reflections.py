"""Stitch six native linear HDR camera captures for each First Block probe."""
import argparse
import math
from pathlib import Path

import numpy as np

from bake_palma_room import write_hdr


ASSETS = Path(__file__).resolve().parents[1] / "assets"
FACES = {
    "forward": (0, 0),
    "back": (math.pi, 0),
    "west": (-math.pi / 2, 0),
    "east": (math.pi / 2, 0),
    "up": (0, math.pi / 2),
    "down": (0, -math.pi / 2),
}
PROBES = {
    "carriageway": ("bf6a", "75ce", (0, 1.65, 3.8), (8.5, 1.40, 17), .75, 1),
    "market": ("bf6b", "75cf", (-9.95, 1.64, 3.35), (3.5, 1.54, 6.9), .8, 2),
}


def guid(suffix):
    return f"c9000000-0000-4000-8000-00000000{suffix}"


def read_face(path):
    with path.open("rb") as stream:
        magic, width, height = stream.readline().split()
        if magic != b"R16F":
            raise ValueError(f"Invalid HDR camera capture {path}")
        shape = int(height), int(width), 4
        image = np.frombuffer(stream.read(), dtype="<f2").reshape(shape)[:, :, :3]
    if not np.isfinite(image).all():
        raise ValueError(f"Non-finite radiance in {path}")
    return image.astype(np.float32)


def panorama(captures, width):
    height = width // 2
    y, x = np.mgrid[:height, :width]
    theta = math.pi * (y + .5) / height
    phi = math.tau * ((x + .5) / width - .5)
    directions = np.stack((
        np.sin(theta) * np.cos(phi), np.cos(theta), np.sin(theta) * np.sin(phi),
    ), axis=-1)

    projection = []
    for yaw, pitch in FACES.values():
        forward = np.array((math.sin(yaw) * math.cos(pitch), math.sin(pitch),
                            math.cos(yaw) * math.cos(pitch)))
        up = np.array((-math.sin(yaw) * math.sin(pitch), math.cos(pitch),
                       -math.cos(yaw) * math.sin(pitch)))
        right = np.cross(forward, up)
        projection.append((directions @ forward, directions @ right, directions @ up))
    owners = np.argmax(np.stack([item[0] for item in projection]), axis=0)

    radiance = np.empty((height, width, 3), dtype=np.float32)
    for index, (name, (depth, horizontal, vertical)) in enumerate(zip(FACES, projection)):
        image = read_face(captures / f"{name}.r16f")
        face_height, face_width = image.shape[:2]
        if face_width < face_height:
            raise ValueError(f"Expected landscape 90 degree vertical FOV for {name}")
        mask = owners == index
        face_x = (face_width - 1) / 2 + horizontal[mask] / depth[mask] * face_height / 2
        face_y = (face_height - 1) / 2 - vertical[mask] / depth[mask] * face_height / 2
        face_x = np.clip(face_x, 0, face_width - 1)
        face_y = np.clip(face_y, 0, face_height - 1)
        fx, fy = face_x.astype(int), face_y.astype(int)
        nx, ny = np.minimum(fx + 1, face_width - 1), np.minimum(fy + 1, face_height - 1)
        wx, wy = (face_x - fx)[:, None], (face_y - fy)[:, None]
        top = image[fy, fx] * (1 - wx) + image[fy, nx] * wx
        bottom = image[ny, fx] * (1 - wx) + image[ny, nx] * wx
        radiance[mask] = np.maximum(top * (1 - wy) + bottom * wy, 0)
    return radiance


def bake(captures):
    world = ASSETS / "worlds/first_block.vworld"
    lines = world.read_text().splitlines()
    for name, (environment, entity, origin, extent, blend, priority) in PROBES.items():
        hdr = ASSETS / f"images/street-reflections-{name}.hdr"
        write_hdr(hdr, panorama(captures / name, 1024))
        manifest = ASSETS / f"environments/street-reflections-{name}.venv"
        manifest.write_text(f'''vice-environment 1
id {guid(environment)}
image "images/{hdr.name}"
color_space linear
scope local
intensity 1
rotation_degrees 0
lighting_sun_disk .7777778 .26074 2.6
irradiance_size 24 12
specular_size 1024 512
specular_mips 7
brdf_lut_size 32
samples 128
''')
        resource = "resource " + guid(environment)
        key = "entity " + guid(entity) + " "
        lines = [line for line in lines if line != resource and not line.startswith(key)]
        lines.insert(1, resource)
        location = " ".join(map(str, origin))
        volume = " ".join(map(str, extent))
        lines.append(f"{key}spatial {location} 1 reflection_probe {volume} {blend} "
                     f"{priority} enabled resource reflection_environment {guid(environment)}")
    world.write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captures", type=Path)
    parser.add_argument("--overcast-carriageway", action="store_true",
                        help="Bake the overcast road probe from six faces at (0, 1.35, 3.8).")
    args = parser.parse_args()
    if args.overcast_carriageway:
        write_hdr(ASSETS / "images/street-reflections-carriageway-overcast.hdr", panorama(args.captures, 1024))
    else:
        bake(args.captures)
