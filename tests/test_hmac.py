import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from baseline import (
    save_baseline,
    load_baseline,
    BaselineError,
    BaselineAuthenticationError
)


class TestHMAC(unittest.TestCase):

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

        self.file_hashes = {
            "example.txt": {
                "sha256": "a" * 64,
                "permissions": "0644",
                "uid": 501,
                "gid": 20
            }
        }

    def test_valid_hmac(self):
        save_baseline(self.file_hashes)

        self.assertEqual(
            load_baseline(),
            self.file_hashes
        )

    def test_tampered_baseline(self):
        save_baseline(self.file_hashes)

        baseline = json.loads(
            self.baseline_path.read_text()
        )

        baseline["files"]["example.txt"]["sha256"] = "b" * 64

        self.baseline_path.write_text(
            json.dumps(baseline)
        )

        with self.assertRaises(BaselineAuthenticationError):
            load_baseline()

    def test_wrong_key(self):
        save_baseline(self.file_hashes)

        self.key_path.write_bytes(b"b" * 32)

        with self.assertRaises(BaselineAuthenticationError):
            load_baseline()

    def test_missing_key(self):
        save_baseline(self.file_hashes)

        self.key_path.unlink()

        with self.assertRaises(BaselineError):
            load_baseline()

    def test_unsigned_baseline(self):
        self.baseline_path.write_text(
            json.dumps(self.file_hashes)
        )

        with self.assertRaises(BaselineError):
            load_baseline()

    def test_tampered_permissions(self):
        save_baseline(self.file_hashes)

        baseline = json.loads(
            self.baseline_path.read_text()
        )

        baseline["files"]["example.txt"]["permissions"] = "0777"

        self.baseline_path.write_text(
            json.dumps(baseline)
        )

        with self.assertRaises(BaselineAuthenticationError):
            load_baseline()


if __name__ == "__main__":
    unittest.main()