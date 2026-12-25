"""Validate immutable VICE lock IDs and upstream reachability, without network."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from bootstrap import ENGINE_URL, confirm_publication, read_lock, verify_validated_channel


class EnginePin(unittest.TestCase):
    def test_lock_schema(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'vice.lock.json'
            valid = dict(version=1, repository=ENGINE_URL, revision='a'*40, baseline='b'*40)
            path.write_text(json.dumps(valid))
            self.assertEqual(read_lock(path), valid)
            for change in (dict(revision='main'), dict(revision='1234'), dict(baseline=None),
                           dict(repository=ENGINE_URL + '.other'), dict(version=2), dict(version=True)):
                path.write_text(json.dumps({**valid, **change}))
                with self.assertRaises(ValueError):
                    read_lock(path)
            for invalid in ('{"version":1,"version":1}','{"version":1,"status":NaN}','[]'):
                path.write_text(invalid)
                with self.assertRaises(ValueError):read_lock(path)

    def test_publication(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            remote = root / 'upstream'
            clone = root / 'consumer'

            def git(where, *args):
                return subprocess.check_output(['git', '-C', where, *args], text=True).strip()

            remote.mkdir()
            git(remote, 'init', '-b', 'main')
            git(remote, 'config', 'user.name', 'Fixture')
            git(remote, 'config', 'user.email', 'fixture@example.invalid')
            git(remote, 'commit', '--allow-empty', '-m', 'main')
            published = git(remote, 'rev-parse', 'HEAD')
            git(remote, 'checkout', '-b', 'staging')
            git(remote, 'commit', '--allow-empty', '-m', 'candidate')
            staged = git(remote, 'rev-parse', 'HEAD')
            git(root, 'clone', '-b', 'main', str(remote), str(clone))
            self.assertEqual(confirm_publication(dict(revision=published), clone), published)
            with self.assertRaisesRegex(RuntimeError, 'not published'):
                confirm_publication(dict(revision=staged), clone)
            git(remote, 'checkout', 'main')
            git(remote, 'merge', '--ff-only', 'staging')
            self.assertEqual(confirm_publication(dict(revision=staged), clone), staged)
            self.assertEqual(git(clone, 'rev-parse', 'HEAD'), published)


    def test_validated_release_target(self):
        sha = "a" * 40
        lock = {"revision": sha, "engine_version": "0.7.2"}
        legacy = {"version": 1, "revision": sha}
        current = {"version": 2, "revision": sha, "engine_version": "0.7.2"}
        self.assertEqual(verify_validated_channel({"revision": sha}, legacy), sha)
        with self.assertRaisesRegex(ValueError, "Legacy"):
            verify_validated_channel(lock, legacy)
        with self.assertRaisesRegex(ValueError, "Legacy"):
            verify_validated_channel({"revision": sha}, {**legacy, "engine_version": "0.7.2"})
        self.assertEqual(verify_validated_channel(lock, current), sha)
        for channel in ({"version": 1, "revision": None}, {**current, "version": 3},
                        {**current, "version": True}, {**current, "revision": "main"},
                        {**current, "engine_version": None}, {**current, "engine_version": "0.07.2"},
                        {**current, "engine_version": "v0.7.2"}):
            with self.subTest(channel=channel), self.assertRaises(ValueError):
                verify_validated_channel(lock, channel)
        for drifted in ({"revision": sha}, {**lock, "revision": "b" * 40},
                        {**lock, "engine_version": "0.7.1"}):
            with self.subTest(lock=drifted), self.assertRaisesRegex(ValueError, "drift"):
                verify_validated_channel(drifted, current)


if __name__ == '__main__':
    unittest.main()
