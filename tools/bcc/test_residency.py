"""Exercise resource checks on a minimal staged district."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from residency import check_residency, required_counts


class Residency(unittest.TestCase):
    def test_shortfall(self):
        with TemporaryDirectory() as root:
            path = Path(root)
            materials = path / "assets/materials"
            materials.mkdir(parents=True)
            world = path / "first_block.vworld"
            world.write_text(
                "resource render_mesh a resource render_material red\n"
                "resource render_mesh a resource render_material blue\n"
                "resource render_mesh b resource render_material red\n"
            )
            for key in ("red", "blue", "unused"):
                (materials / f"{key}.vmat").write_text(
                    f"id {key}\nbase_color_texture {key}-map\nnormal_texture shared\n"
                )
            build = dict(
                manifest_path=str(path / "game.viceproj"), startup_world=str(world)
            )
            self.assertEqual(required_counts(build), (2, 3))

            def frame(g, t):
                return dict(frame=0, geometry_resources=g, texture_resources=t)

            self.assertEqual(check_residency([frame(2, 3), frame(3, 5)], build), 2)
            for frames in ([], [frame(1, 4)], [frame(2, 3), frame(2, 2)]):
                with self.assertRaises(ValueError):
                    check_residency(frames, build)


if __name__ == "__main__":
    unittest.main()
