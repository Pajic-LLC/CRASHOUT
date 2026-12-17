"""Portable glass QA fixtures. Nothing here claims a native render."""
import csv
import hashlib
import json
import os
from pathlib import Path
import sys
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import glass_review as qa
import brickell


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

    def test_explicit_qa_requires_authored_room_bundle(self):
        a = self.capture("mapped-baseline")
        b = self.capture("mapped-upgrade", change=True)
        for root, count in ((a, 0), (b, 0)):
            path = root / "capture.json"
            receipt = qa.read(path)
            receipt["fingerprints"]["qa_build"] = dict(room_count=count, engine="a"*40,
                shader_sha256="same", cli_sha256="same", district_sha256=root.name)
            qa.write(path, receipt)
        with self.assertRaisesRegex(ValueError, "0-to-16 room comparison"):
            qa.compare(a, b)
        path = b / "capture.json"
        receipt = qa.read(path)
        receipt["fingerprints"]["qa_build"]["room_count"] = 16
        qa.write(path, receipt)
        self.assertEqual(qa.compare(a, b)["status"], "needs_visual_review")

    def test_fails_closed_on_wrong_camera_or_unsupported_binary(self):
        with self.assertRaisesRegex(ValueError, "Wrong fixed camera"):
            self.capture("wrong", wrong=True)
        with self.assertRaisesRegex(ValueError, "did not acknowledge"):
            self.capture("old-engine", marker=False)

    def test_exact_shader_room_handoff(self):
        root = self.root
        candidate = b'fixture: authored window room shader'
        source = root / 'engine'
        (source / 'assets/shaders').mkdir(parents=True)
        source_shader = source / 'assets/shaders/vice_surface_v3.hlsl'
        source_shader.write_bytes(candidate)
        for cmd in (['init'], ['add', '.'], ['-c', 'user.name=Fixture',
                    '-c', 'user.email=fixture@example.invalid', 'commit', '-m', 'Fixture']):
            subprocess.run(['git', '-C', source, *cmd], check=True, capture_output=True)
        head = subprocess.check_output(['git', '-C', source, 'rev-parse', 'HEAD'], text=True).strip()
        build = root / 'native'
        (build / 'tools').mkdir(parents=True)
        cli = build / 'tools/vice'
        cli.touch()
        cache = build / 'CMakeCache.txt'
        cache.write_text(f'CMAKE_HOME_DIRECTORY:INTERNAL={source}\n')
        name = source_shader.name
        sha = hashlib.sha256(candidate).hexdigest()
        verified_root = brickell.Path(brickell.__file__).parents[1]
        production = verified_root / 'tools/brickell_shaders' / name
        with patch.object(brickell, 'GLASS_QA_ENGINE', head), \
             patch.object(brickell, 'GLASS_QA_SHADER_SHA256', sha):
            self.assertEqual(brickell.glass_qa_shader(source, cli), candidate)
            self.assertEqual(brickell.district_shader(name, candidate, qa_shader=candidate), candidate)
            self.assertEqual(brickell.district_shader(name, production.read_bytes()), production.read_bytes())
            with self.assertRaisesRegex(ValueError, 'Unreviewed district shader'):
                brickell.district_shader(name, candidate)
            with self.assertRaisesRegex(ValueError, 'Unreviewed glass QA surface shader'):
                brickell.district_shader(name, b'extra', qa_shader=candidate)
            cache.write_text(f'CMAKE_HOME_DIRECTORY:INTERNAL={root}\n')
            with self.assertRaisesRegex(ValueError, 'different engine source'):
                brickell.glass_qa_shader(source, cli)
            cache.write_text(f'CMAKE_HOME_DIRECTORY:INTERNAL={source}\n')
            source_shader.write_bytes(b'local modifications')
            with self.assertRaisesRegex(ValueError, 'unchanged engine checkout'):
                brickell.glass_qa_shader(source, cli)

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
