"""Tests for the VICE lock guard: unreleased main tracking and released-game gating."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from subprocess import CompletedProcess

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from vice_release_guard import (
    ENGINE_URL,
    PinError,
    check_lock,
    game_is_released,
    updated_lock,
    validate_channel,
    validate_lock,
    write_lock,
)


SHA_OLD = "a" * 40
SHA_NEW = "b" * 40
CHANNEL_UNPUBLISHED = {
    "version": 2,
    "engine_version": None,
    "revision": None,
    "engine_run_id": None,
    "consumers": {},
}
CHANNEL_RELEASED = {
    "version": 2,
    "engine_version": "0.2.0",
    "revision": SHA_NEW,
    "engine_run_id": 123456,
    "consumers": {"Pajic-LLC/example": {"revision": SHA_OLD, "run_id": 123}},
}
LOCK = {
    "version": 1,
    "repository": ENGINE_URL,
    "revision": SHA_OLD,
    "status": "Keep game-specific details.",
    "district_shaders": {"fixture": {"sha256": "0123456789abcdef"}},
}
UNRELEASED_LOCK = {
    **LOCK,
    "released": False,
    "channel": "main",
    "status": "Unreleased game tracking published VICE main by exact SHA.",
}
RELEASED_LOCK = {
    **LOCK,
    "released": True,
    "channel": "validated",
}


class VICEReleaseGuardTests(unittest.TestCase):
    def test_unpublished_channel_leaves_existing_lock_valid(self):
        target, version = validate_channel(CHANNEL_UNPUBLISHED)
        self.assertIsNone(target)
        self.assertIsNone(version)
        self.assertEqual(validate_lock(LOCK), SHA_OLD)

    def test_unreleased_game_tracking_main_passes_without_validated_release(self):
        target, version = validate_channel(CHANNEL_UNPUBLISHED)
        self.assertIsNone(target)
        self.assertFalse(game_is_released(UNRELEASED_LOCK))
        self.assertEqual(validate_lock(UNRELEASED_LOCK), SHA_OLD)
        self.assertEqual(check_lock(UNRELEASED_LOCK, target, version), "tracking-main")

    def test_unreleased_game_tracking_main_passes_when_validated_release_differs(self):
        target, version = validate_channel(CHANNEL_RELEASED)
        self.assertEqual(target, SHA_NEW)
        self.assertEqual(check_lock(UNRELEASED_LOCK, target, version), "tracking-main")

    def test_published_matching_lock_passes_for_released_game(self):
        lock = {**RELEASED_LOCK, "revision": SHA_NEW, "engine_version": "0.2.0"}
        target, version = validate_channel(CHANNEL_RELEASED)
        self.assertTrue(game_is_released(lock))
        self.assertEqual(check_lock(lock, target, version), "aligned")

    def test_released_game_stale_revision_fails_closed(self):
        with self.assertRaisesRegex(PinError, "validated VICE is"):
            check_lock(RELEASED_LOCK, SHA_NEW, "0.2.0")

    def test_released_game_requires_published_validated_release(self):
        with self.assertRaisesRegex(PinError, "published validated VICE release"):
            check_lock(RELEASED_LOCK, None, None)

    def test_legacy_lock_without_release_flag_still_uses_validated_gating(self):
        with self.assertRaisesRegex(PinError, "validated VICE is"):
            check_lock(LOCK, SHA_NEW, "0.2.0")

    def test_version_drift_fails_closed_for_released_game(self):
        lock = {**RELEASED_LOCK, "revision": SHA_NEW, "engine_version": "0.1.9"}
        with self.assertRaisesRegex(PinError, "engine version drift"):
            check_lock(lock, SHA_NEW, "0.2.0")

    def test_lock_update_changes_only_engine_identity(self):
        result = updated_lock(LOCK, SHA_NEW, "0.2.0")
        self.assertEqual(result["revision"], SHA_NEW)
        self.assertEqual(result["engine_version"], "0.2.0")
        self.assertEqual(result["status"], LOCK["status"])
        self.assertEqual(result["district_shaders"], LOCK["district_shaders"])

    def test_write_is_valid_json_and_keeps_other_fields(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "vice.lock.json"
            write_lock(path, updated_lock(LOCK, SHA_NEW, "0.2.0"))
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(saved["revision"], SHA_NEW)
            self.assertEqual(saved["engine_version"], "0.2.0")
            self.assertEqual(saved["status"], LOCK["status"])

    @patch("vice_release_guard.subprocess.run")
    def test_apply_guard_allows_only_clean_named_worktree(self, run):
        run.side_effect = [
            CompletedProcess([], 0, stdout="chore/update-vice", stderr=""),
            CompletedProcess([], 0, stdout="", stderr=""),
        ]
        from vice_release_guard import ensure_safe_worktree
        ensure_safe_worktree()

    @patch("vice_release_guard.subprocess.run")
    def test_apply_guard_rejects_default_branch(self, run):
        run.return_value = CompletedProcess([], 0, stdout="main", stderr="")
        from vice_release_guard import ensure_safe_worktree
        with self.assertRaisesRegex(PinError, "default branch"):
            ensure_safe_worktree()

    @patch("vice_release_guard.subprocess.run")
    def test_apply_guard_rejects_dirty_worktree(self, run):
        run.side_effect = [
            CompletedProcess([], 0, stdout="chore/update-vice", stderr=""),
            CompletedProcess([], 0, stdout=" M vice.lock.json", stderr=""),
        ]
        from vice_release_guard import ensure_safe_worktree
        with self.assertRaisesRegex(PinError, "dirty worktree"):
            ensure_safe_worktree()

    def test_malformed_release_is_rejected(self):
        for bad in (
            {**CHANNEL_RELEASED, "revision": "main"},
            {**CHANNEL_RELEASED, "engine_version": "0.02.0"},
            {**CHANNEL_RELEASED, "engine_run_id": None},
            {**CHANNEL_RELEASED, "consumers": {}},
            {**CHANNEL_RELEASED, "version": True},
        ):
            with self.subTest(bad=bad), self.assertRaises(PinError):
                validate_channel(bad)

    def test_malformed_game_lock_is_rejected(self):
        for bad in (
            {**LOCK, "revision": "main"},
            {**LOCK, "repository": "https://example.invalid/VICE.git"},
            {**LOCK, "version": True},
            {**UNRELEASED_LOCK, "channel": "dev"},
            {**UNRELEASED_LOCK, "released": True},
            {**RELEASED_LOCK, "released": False},
            {**LOCK, "released": "no"},
        ):
            with self.subTest(bad=bad), self.assertRaises(PinError):
                validate_lock(bad)


if __name__ == "__main__":
    unittest.main()
