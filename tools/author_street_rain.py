#!/usr/bin/env python3
"""Generate deterministic seeds and ribbon corners for First Block's rain volume."""

import random
from pathlib import Path


def write_rain_mesh(path):
    seed = random.Random(61429)
    lines = [
        'vice-mesh-source 2',
        'name street-rain',
        'id c9000000-0000-4000-8000-00000004d461',
    ]
    for drop in range(5600):
        x = seed.uniform(-9.5, 9.5)
        y = seed.uniform(0.0, 12.0)
        z = seed.uniform(-43.0, 43.0)
        size = seed.random()
        brightness = seed.random()
        speed = seed.choice((0, 1))
        for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
            # Give the source quad area before the vertex shader billboards it.
            px, py = x + (u - .5) * .02, y + (v - .5) * .2
            lines.append(
                f'vertex {px:.6f} {py:.6f} {z:.6f} '
                f'{size:.5f} {brightness:.5f} {speed} 0 0 1 {u} {v}'
            )
        i = drop * 4
        lines.append(f'triangle {i} {i + 1} {i + 2}')
        lines.append(f'triangle {i} {i + 2} {i + 3}')
    path.write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    root = Path(__file__).resolve().parent.parent
    write_rain_mesh(root / 'assets/meshes/street-rain.vmesh')
