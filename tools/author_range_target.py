#!/usr/bin/env python3
"""Generate the original First Block range plate and its hit indicator."""

from math import cos, sin, tau
from pathlib import Path


def write_mesh(root, name, resource, faces):
    lines = ['vice-mesh-source 2', f'name {name}',
             f'id c9000000-0000-4000-8000-{resource:012x}']
    for number, (points, normal, color) in enumerate(faces):
        for point in points:
            attributes = (*point, *color, *normal, .5, .5)
            lines.append('vertex ' + ' '.join(f'{value:.6f}' for value in attributes))
        base = number * 3
        lines.append(f'triangle {base} {base + 1} {base + 2}')
    (root / f'{name}.vmesh').write_text('\n'.join(lines) + '\n')


def box_faces(x, y, z, color):
    a, b, c, d = (-x, -y, -z), (-x, y, -z), (x, y, -z), (x, -y, -z)
    e, f, g, h = (-x, -y, z), (-x, y, z), (x, y, z), (x, -y, z)
    for points, normal in (
        ((a, b, c, d), (0, 0, -1)), ((h, g, f, e), (0, 0, 1)),
        ((e, f, b, a), (-1, 0, 0)), ((d, c, g, h), (1, 0, 0)),
        ((b, f, g, c), (0, 1, 0)), ((e, a, d, h), (0, -1, 0)),
    ):
        yield ((points[0], points[1], points[2]), normal, color)
        yield ((points[0], points[2], points[3]), normal, color)


def plate_faces():
    yield from box_faces(.55, .40, .045, (.075, .086, .092))
    pale = (.71, .73, .68)
    orange = (.73, .21, .037)
    for inner, outer, color in ((.29, .305, pale), (.18, .195, pale), (0, .066, orange)):
        for segment in range(36):
            left, right = -tau * segment / 36, -tau * (segment + 1) / 36
            outer_l = (outer * cos(left), outer * sin(left), -.046)
            outer_r = (outer * cos(right), outer * sin(right), -.046)
            inner_l = (inner * cos(left), inner * sin(left), -.046)
            inner_r = (inner * cos(right), inner * sin(right), -.046)
            yield ((inner_l, outer_l, outer_r), (0, 0, -1), color)
            if inner:
                yield ((inner_l, outer_r, inner_r), (0, 0, -1), color)


def indicator_faces():
    size = .027
    top, bottom = (0, size, 0), (0, -size, 0)
    ring = [(size, 0, 0), (0, 0, -size), (-size, 0, 0), (0, 0, size)]
    for i, first in enumerate(ring):
        second = ring[(i + 1) % 4]
        for cap, points in ((top, (top, first, second)), (bottom, (bottom, second, first))):
            normal = ((first[0] + second[0])/size, cap[1]/size,
                      (first[2] + second[2])/size)
            yield (points, tuple(component / 3**.5 for component in normal), (1., .27, .035))


if __name__ == '__main__':
    meshes = Path(__file__).resolve().parent.parent / 'assets/meshes'
    write_mesh(meshes, 'range-plate', 0x4d475, plate_faces())
    write_mesh(meshes, 'range-indicator', 0x4d476, indicator_faces())
    write_mesh(meshes, 'range-post', 0x4d479, box_faces(.07, .59, .06, (.13, .14, .15)))
