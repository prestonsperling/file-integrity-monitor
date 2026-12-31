import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from baseline import (
    save_baseline,
    load_baseline,
    update_baseline,
    BaselineError,
    BaselineAuthenticationError
)


class TestStorage(unittest.TestCase):

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)

        folder = Path(temp.name)

        self.baseline_path = folder / "baseline.json"
        self.key_path = folder / "baseline.key"

        self.key_path.write_bytes(b"a" * 32)
        self.key_path.chmod(0o600)

        baseline_patch = patch(
            "baseline.BASELINE_PATH",
            self.baseline_path
        )

        key_patch = patch(
            "baseline.KEY_PATH",
            self.key_path
        )

        baseline_patch.start()
        key_patch.start()

        self.addCleanup(baseline_patch.stop)
        self.addCleanup(key_patch.stop)

        self.original = {
            "example.txt": {
                "sha256": "a" * 64,
                "permissions": "0644",
                "uid": 501,
                "gid": 20
            }
        }

        self.updated = {
            "example.txt": {
                "sha256": "b" * 64,
                "permissions": "0600",
                "uid": 501,
                "gid": 20
            }
        }

    def test_secure_permissions(self):
        save_baseline(self.original)

        permissions = self.baseline_path.stat().st_mode & 0o777

        self.assertEqual(permissions, 0o600)

    def test_overwrite_prevention(self):
        save_baseline(self.original)

        with self.assertRaises(FileExistsError):
            save_baseline(self.updated)

        self.assertEqual(load_baseline(), self.original)

    def test_successful_update(self):
        save_baseline(self.original)

        backup = update_baseline(
            self.updated,
            self.original
        )

        self.assertEqual(load_baseline(), self.updated)
        self.assertTrue(backup.exists())

        with patch("baseline.BASELINE_PATH", backup):
            self.assertEqual(
                load_baseline(),
                self.original
            )

    def test_failed_update(self):
        save_baseline(self.original)

        with patch(
            "baseline.os.replace",
            side_effect=OSError("Update failed")
        ):
            with self.assertRaises(OSError):
                update_baseline(
                    self.updated,
                    self.original
                )

        self.assertEqual(load_baseline(), self.original)

    def test_tampered_baseline_update(self):
        save_baseline(self.original)

        baseline = json.loads(
            self.baseline_path.read_text()
        )

        baseline["files"]["example.txt"]["sha256"] = "c" * 64

        self.baseline_path.write_text(
            json.dumps(baseline)
        )

        with self.assertRaises(BaselineAuthenticationError):
            update_baseline(
                self.updated,
                self.original
            )

    def test_unexpected_baseline_change(self):
        save_baseline(self.original)

        with self.assertRaises(BaselineError):
            update_baseline(
                self.updated,
                {}
            )

    def test_scope_mismatch(self):
        scope = {
            "directory": "/example",
            "exclusions": ["*.tmp"]
        }

        save_baseline(self.original, scope=scope)

        different_scope = {
            "directory": "/different",
            "exclusions": ["*.tmp"]
        }

        with self.assertRaises(BaselineError):
            load_baseline(scope=different_scope)

    def test_tampered_scope(self):
        scope = {
            "directory": "/example",
            "exclusions": []
        }

        save_baseline(self.original, scope=scope)

        baseline = json.loads(
            self.baseline_path.read_text()
        )

        baseline["scope"]["directory"] = "/modified"

        self.baseline_path.write_text(
            json.dumps(baseline)
        )

        with self.assertRaises(BaselineAuthenticationError):
            load_baseline(scope=scope)

if __name__ == "__main__":
    unittest.main()