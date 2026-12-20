"""Pure geometry regression tests for storefront collision generation."""

import unittest
from shops import collider_bounds, available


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

    def test_shared_corners(self):
        self.assertTrue(available("East NE", 1, "DIOR"))
        self.assertFalse(available("East E", 1, "DIOR"))
        self.assertFalse(available("Miami bridge", 1, "CHANEL"))
        self.assertTrue(available("North cap", 0, "Aritzia"))


if __name__ == "__main__":
    unittest.main()
