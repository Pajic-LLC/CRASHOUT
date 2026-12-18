"""Matched HDR surroundings for native IBL and the Cycles captures."""

import io, sys
import numpy as np
from scipy.ndimage import map_coordinates
from pathlib import Path


# Irradiance and background are separate from local scene probes.
def skyhdr(dark):
    h = 512
    w = h * 2
    lat, lon = np.mgrid[0:h, 0:w]
    alt = (0.5 - (lat + 0.5) / h) * np.pi
    azi = ((lon + 0.5) / w - 0.5) * 2 * np.pi
    u = np.sin(alt).clip(0, 1)
    a = np.array([0.046, 0.067, 0.128] if dark else [1.14, 1.28, 1.48])
    b = np.array([0.002, 0.006, 0.022] if dark else [0.157, 0.371, 0.762])
    rgb = a + (b - a) * u[:, :, None] ** 0.53
    rng = np.random.default_rng(67)
    cx = np.cos(azi) * np.cos(alt) / (u + 0.12)
    cy = np.sin(azi) * np.cos(alt) / (u + 0.12)
    noise = sum(
        map_coordinates(
            rng.normal(size=(128, 128)),
            [cx * 2**i, cy * 2**i],
            order=1,
            mode="grid-wrap",
        )
        / (1.8**i)
        for i in range(6)
    )
    rgb += (
        np.clip(noise - 0.22, 0, 1)[:, :, None]
        * (0.019 if dark else 1.04)
        * np.clip(u * 6, 0, 1)[:, :, None]
    )
    if not dark:
        # Shared world-space direction to the key light. This is the broad
        # circumsolar aureole only. Direct irradiance comes from the sun.
        mu = (-0.43131755 * np.cos(azi) + 0.43131757 * np.sin(azi)) * np.cos(
            alt
        ) + 0.79242054 * np.sin(alt)
        halo = np.exp(16 * (mu - 1)) * 0.54 + np.exp(240 * (mu - 1)) * 1.6
        rgb += halo[:, :, None] * np.array([1.0, 0.93, 0.81])
    below = 1 - np.exp(np.minimum(alt, 0) * 5)
    bounce = np.array([0.013, 0.014, 0.019] if dark else [0.19, 0.174, 0.156])
    rgb = rgb * (1 - below[:, :, None]) + bounce * below[:, :, None]
    exponent = np.frexp(rgb.max(axis=2))[1]
    raw = np.dstack((np.ldexp(rgb, 8 - exponent[:, :, None]), exponent + 128)).astype(
        "uint8"
    )
    buf = io.BytesIO()
    buf.write(f"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y {h} +X {w}\n".encode())
    for row in raw:
        buf.write(bytes([2, 2, 4, 0]))
        for ch in row.T:
            for pack in ch.reshape(-1, 64):
                buf.write(bytes([64]) + pack.tobytes())
    return buf.getvalue()


if __name__ == "__main__":
    for mode in ("day", "night"):
        (Path(sys.argv[1]) / (mode + ".hdr")).write_bytes(skyhdr(mode == "night"))
