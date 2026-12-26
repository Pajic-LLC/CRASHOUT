"""Run with python -m unittest discover -s tools/bcc."""

import unittest

from escalators import BANKS, N, PITCH, bindings
from shops import collider_bounds


class WestBlock(unittest.TestCase):
    def test_connected_sales_floor(self):
        fronts = [
            dict(
                name="Apple",
                run="West S",
                start=(64, 28.77, 5.42),
                end=(26, 28.77, 5.42),
                entry=(0, 1.68),
                solid_xy=[[28, 31, 13, 15]],
            ),
            dict(
                name="Apple",
                run="Miami W",
                start=(63.71, 0, 5.42),
                end=(63.71, 26.9, 5.42),
                entry=(0, 1.03),
                solid_xy=[],
                portal=(59.57, 21.927, 5.42),
            ),
        ]
        boxes = list(collider_bounds(fronts))

        def occupied(x, y, z):
            return any(
                l <= x <= r and a <= y <= b and u <= z <= v
                for l, r, a, b, u, v in boxes
            )

        self.assertTrue(occupied(63.71, 12, 6))
        self.assertTrue(occupied(29, 14, 6))
        self.assertFalse(occupied(45, 28.77, 6))
        for i in range(110):
            y = 0.5 + 0.2 * i
            self.assertTrue(occupied(59.57, y, 5.45))
            self.assertFalse(occupied(59.57, y, 6))

    def test_banks(self):
        self.assertEqual(len(BANKS), 5)
        self.assertEqual(bindings().count("f}"), len(BANKS))
        for x, y, base, top, direction, gap in BANKS:
            self.assertGreater(gap, 0.83)
            self.assertIn(direction, (-1, 1))
            self.assertLess((top - base) / N, 0.16)
            self.assertAlmostEqual(PITCH * N, 10.906)


if __name__ == "__main__":
    unittest.main()
