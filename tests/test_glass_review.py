"""Portable glass QA fixtures. Nothing here claims a native render."""
import csv
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import glass_review as qa


class GlassReview(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        root = self.root
        (root / "content").mkdir()
        for name in ("player", "module", "manifest", "fake_capture"):
            (root / name).write_text(name)
        qa.write(root / "build.json", dict(project_id="c9000000-0000-4000-8000-000000002329",
                 game_output_root=str(root), runtime_manifest=str(root / "manifest"),
                 runtime_content_root=str(root / "content"), game_executable=str(root / "player"),
                 game_module={"output": str(root / "module")}))
        qa.write(root / "district.json", dict(sky_profiles={"clear": "day-sky", "night": "night-sky"},
                 review_cameras={label: dict(position=[10*i, 2, 4], rotation=[0,0,0,1],
                                             field_of_view=47, near=.05, far=200)
                                 for i, label in enumerate(qa.CAMERAS.values())}))
        small = patch.object(qa, "SIZE", (160, 90))
        small.start()
        self.addCleanup(small.stop)

    def capture(self, name, *, change=False, wrong=False, marker=True, blank=False):
        def fake(command, env, stdout, **unused):
            self.assertNotIn("VICE_REFERENCE_DISABLE", env)
            self.assertEqual(env["VICE_GAMEPLAY_RENDER_PROFILE"], qa.PROFILE)
            dest, tape = command[3], command[-2]
            cam = [float(x) for x in env["VICE_REFERENCE_FIXED_CAMERA"].split()]
            self.assertEqual(cam[-3:], [47, .05, 200])
            night = int(tape.read_text().split()[2]) == qa.NIGHT
            if marker:
                stdout.write(qa.CONTRACT + "\n")
            trace = dict(zip(("camera_x", "camera_y", "camera_z", "camera_qx", "camera_qy",
                              "camera_qz", "camera_qw"), cam))
            trace.update(presentation_profile=qa.PROFILE, camera_sky="night-sky" if night else "day-sky",
                         render_ms=12.0, gpu_ms=9.0, gi_active=1, shadow_ray=1)
            if wrong:
                trace["camera_z"] += 1
            with (dest / "frames.csv").open("w", newline="") as stream:
                w = csv.DictWriter(stream, fieldnames=["frame", "world_ticks", *trace])
                w.writeheader()
                for i in range(qa.FRAMES):
                    w.writerow(dict(trace, frame=i, world_ticks=(i+1)*100000))
            pic = Image.new("RGB", qa.SIZE, (15, 15, 15))
            if not blank:
                draw = ImageDraw.Draw(pic)
                base = 45 + int(cam[0]) + (0 if night else 62)
                draw.rectangle((43, 26, 110, 66), fill=(base, base, base))
                if change:
                    draw.rectangle((62, 28, 91, 52), fill=(base+25, base+25, base+25))
            pic.save(dest / f"{qa.FRAMES-1}-display.ppm")

        root = self.root
        args = argparse_namespace(root, name)
        with patch.dict(os.environ, {"VICE_REFERENCE_DISABLE":"gi"}), \
             patch.object(qa.subprocess, "run", side_effect=fake):
            qa.capture(args)
        return args.output

    def test_positive_evidence_and_no_op(self):
        a = self.capture("before")
        b = self.capture("after", change=True)
        good = qa.compare(a, b)
        self.assertEqual(good["status"], "needs_visual_review")
        self.assertEqual(len(good["shots"]), 8)
        self.assertEqual(qa.compare(a, a)["status"], "no_measurable_change")
        (b / "tower-frontal-day.png").unlink()
        with self.assertRaises(FileNotFoundError):
            qa.compare(a, b)

    def test_fails_closed_on_wrong_camera_or_unsupported_binary(self):
        with self.assertRaisesRegex(ValueError, "Wrong fixed camera"):
            self.capture("wrong", wrong=True)
        with self.assertRaisesRegex(ValueError, "did not acknowledge"):
            self.capture("old-engine", marker=False)

    def test_fails_on_blank_or_relabelled_sky(self):
        a = self.capture("valid")
        b = self.capture("blank", blank=True)
        with self.assertRaisesRegex(ValueError, "Blank or featureless"):
            qa.compare(a, b)
        r = json.loads((a / "capture.json").read_text())
        r["shots"]["tower-grazing-night"]["sky"] = "day-sky"
        qa.write(a / "capture.json", r)
        with self.assertRaisesRegex(ValueError, "Wrong fixed camera"):
            qa.compare(a, a)


def argparse_namespace(root, name):
    from argparse import Namespace
    return Namespace(build=root / "build.json", district=root / "district.json",
                     capture=root / "fake_capture", output=root / name, game_revision="1"*40,
                     engine_revision="2"*40)


if __name__ == "__main__":
    unittest.main()
