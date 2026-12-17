"""Check short-lived staging does not weaken cache isolation."""
import os
from pathlib import Path, PureWindowsPath
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from build import ROOT, stage_path


class StagePath(unittest.TestCase):
    def test_fingerprint_is_preserved_under_short_root(self):
        with TemporaryDirectory() as folder, patch.dict(os.environ, {'CRASHOUT_STAGE_ROOT': folder}):
            root = Path(folder).resolve()
            self.assertEqual(stage_path('a'*64), root / ('a'*64) / 'project')
            self.assertNotEqual(stage_path('a'*64), stage_path('b'*64))

    def test_invalid_root_fails(self):
        for path in ('relative/stage', str(ROOT / 'not-source')):
            with patch.dict(os.environ, {'CRASHOUT_STAGE_ROOT': path}), self.assertRaises(ValueError):
                stage_path('a'*64)

    def test_windows_fixture_path_budget(self):
        # Historical FTK1011: the runner's MSBuild TryCompile file tracker.
        suffix = PureWindowsPath('a'*64, 'project', '.vice', 'build', 'game-module',
                                 'crashout', 'cmake', 'CMakeFiles', 'CMakeScratch', 'TryCompile-e2k0mq',
                                 'cmTC_ffdfe.dir', 'Debug', 'cmTC_ffdfe.tlog', 'link-rc.write.1.tlog')
        old = PureWindowsPath(r'C:\Users\runneradmin\AppData\Local\Pajic\CRASHOUT') / suffix
        short = PureWindowsPath(r'D:\a\_temp\cr') / suffix
        self.assertGreater(len(str(old)), 259)
        self.assertLess(len(str(short)), 260)


if __name__ == '__main__':
    unittest.main()
