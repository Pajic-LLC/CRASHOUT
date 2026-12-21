"""Pure geometry regression tests for storefront collision generation."""

import unittest
from shops import collider_bounds, available, shell_mesh, returns


class Doors(unittest.TestCase):
    def test_four_orientations(self):
        for dx, dy in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
            with self.subTest(dx=dx, dy=dy):
                front = dict(
                    start=(30, 60, 5.42),
                    end=(30 + 10 * dx, 60 + 10 * dy, 5.42),
                    entry=(0.5, 1.4),
                    fixtures=[(-2, -2, 1.7, 0.9)],
                )

                def point(u, v, z=1.42):
                    return (
                        30 + (5 + u) * dx - v * dy,
                        60 + (5 + u) * dy + v * dx,
                        5.42 + z,
                    )

                def blocked(pt):
                    return any(
                        all(box[i * 2] <= pt[i] <= box[i * 2 + 1] for i in range(3))
                        for box in collider_bounds([front])
                    )

                for a in [-0.3, 0, 1.25]:
                    for i in range(64):
                        self.assertFalse(blocked(point(a, i / 10)))
                self.assertTrue(blocked(point(0, 2, 0.05)))
                self.assertTrue(blocked(point(-2, 3, 0.81)))
                self.assertTrue(blocked(point(2, 0.02)))
                self.assertTrue(blocked(point(0, 6.63)))
                self.assertTrue(blocked(point(4.95, 3.2)))
                del front["entry"]
                self.assertTrue(blocked(point(0.5, 0)))

    def test_static_mesh(self):
        # The character queries the front side of triangles. Check every face,
        # including the bottom of each slab, and signed volume after Y-up conversion.
        bounds = [(2, 5, -7, -3, 1, 3), (-3, -1, 2, 3, 0, 5)]
        lines = shell_mesh("two", bounds).splitlines()
        vs = [
            tuple(map(float, row.split()[1:]))[:3]
            for row in lines
            if row.startswith("vertex ")
        ]
        fs = [
            tuple(map(int, row.split()[1:]))
            for row in lines
            if row.startswith("triangle ")
        ]
        self.assertEqual((len(vs), len(fs)), (16, 24))
        for i, (x, X, y, Y, z, Z) in enumerate(bounds):
            self.assertEqual(
                set(vs[i * 8 : i * 8 + 8]),
                {(u, h, -v) for u in [x, X] for v in [y, Y] for h in [z, Z]},
            )
            center = ((x + X) / 2, (z + Z) / 2, -(y + Y) / 2)
            volume = 0
            for face in fs[i * 12 : i * 12 + 12]:
                self.assertTrue(all(v // 8 == i for v in face))
                a, b, c = [[n - m for n, m in zip(vs[idx], center)] for idx in face]
                v = sum(
                    a[t] * (b[t - 2] * c[t - 1] - b[t - 1] * c[t - 2]) for t in range(3)
                )
                self.assertGreater(v, 0)
                volume += v / 6
            self.assertAlmostEqual(volume, (X - x) * (Y - y) * (Z - z))
        for bad in [[], [(2, 1, 0, 1, 0, 1)]]:
            with self.assertRaises(ValueError):
                shell_mesh("bad", bad)

    def test_corner_return_and_upper_window(self):
        front = dict(
            start=(0, 0, 0),
            end=(12, 0, 0),
            entry=(2.68, 1.25),
            fixtures=[],
            name="SANDRO",
            run="East W",
            returns_m=returns("East W", 1, "SANDRO"),
        )

        def solid(x, y):
            return any(
                a <= x <= b and c <= y <= d and e <= 1 <= f
                for a, b, c, d, e, f in collider_bounds([front])
            )

        self.assertTrue(solid(3, 1.31))
        self.assertFalse(solid(3, 4))
        self.assertFalse(any(solid(8.68, j / 10) for j in range(-10, 65)))
        front.update(
            name="Apple",
            run="Miami W",
            portal=[0, 0, 0],
            access="internal",
            returns_m=(0, 0),
        )
        self.assertTrue(solid(8.68, 0))
        self.assertFalse(solid(11.95, 4))
        self.assertTrue(solid(11.95, 5.8))

    def test_shared_corners(self):
        self.assertTrue(available("East NE", 1, "DIOR"))
        self.assertTrue(available("East E", 1, "DIOR"))
        self.assertTrue(available("Miami bridge", 1, "CHANEL"))
        self.assertTrue(available("North cap", 0, "Aritzia"))


if __name__ == "__main__":
    unittest.main()
