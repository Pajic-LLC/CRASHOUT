"""Hellcat chassis mass is authored from the compact-body box and density."""
from pathlib import Path
import shlex
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORLDS = (
    ROOT / "assets/worlds/first_block.vworld",
    ROOT / "sources/first-block-layout.vworld",
)
CHASSIS = "c9000000-0000-4000-8000-000000000002"
BODY = "c9000000-0000-4000-8000-000000000bb8"
# Pinned VICE derives dynamic mass as 8 * hx * hy * hz * density. There is no
# authored mass or brake-bias field on this pin, so density is the Hellcat-only
# control. 670 kg/m^3 on the 0.85 x 0.25 x 1.8 m half-extents box is 2050.2 kg.
TARGET_DENSITY = 670.0
TARGET_BRAKE_FORCE = 12000.0


def tokens(line):
    return shlex.split(line)


def material_density(lines, material_id):
    for line in lines:
        parts = tokens(line)
        if parts[:1] == ["material"] and parts[1] == material_id:
            return float(parts[3])
    raise AssertionError(f"missing material {material_id}")


def chassis(lines):
    for line in lines:
        parts = tokens(line)
        if parts[:2] == ["entity", CHASSIS]:
            return parts
    raise AssertionError("missing Hellcat chassis entity")


def box_volume(parts):
    rigid = parts.index("rigid_box")
    hx, hy, hz = map(float, parts[rigid + 2 : rigid + 5])
    return 8.0 * hx * hy * hz


def brake_force(parts):
    vehicle = parts.index("vehicle")
    # wheelbase track mount_height wheel_radius suspension_travel spring damping
    # drive_force brake_force ...
    return float(parts[vehicle + 9])


class HellcatMass(unittest.TestCase):
    def test_authored_chassis_mass(self):
        for path in WORLDS:
            with self.subTest(path=str(path.relative_to(ROOT))):
                lines = path.read_text().splitlines()
                density = material_density(lines, BODY)
                parts = chassis(lines)
                self.assertIn(BODY, parts)
                mass = box_volume(parts) * density
                self.assertEqual(density, TARGET_DENSITY)
                self.assertGreaterEqual(mass, 2000.0)
                self.assertLessEqual(mass, 2100.0)
                self.assertEqual(brake_force(parts), TARGET_BRAKE_FORCE)
                users = [
                    tokens(line)[1]
                    for line in lines
                    if tokens(line)[:1] == ["entity"] and BODY in tokens(line)
                ]
                self.assertEqual(users, [CHASSIS])

    def test_game_brake_ramp_unchanged(self):
        source = (ROOT / "game/driving_dynamics.hpp").read_text()
        self.assertIn("service>brake_?(hand?10.f:5.7f):9.f", source)


if __name__ == "__main__":
    unittest.main()
