import tempfile
import unittest
from pathlib import Path

from config import make_scope
from scanner import scan_directory


class TestConfig(unittest.TestCase):

    def test_directory_scope(self):
        with tempfile.TemporaryDirectory() as folder:
            scope = make_scope(folder, ["*.tmp"])

            self.assertEqual(
                scope["directory"],
                str(Path(folder).resolve())
            )

            self.assertEqual(
                scope["exclusions"],
                ["*.tmp"]
            )

    def test_normalized_exclusions(self):
        with tempfile.TemporaryDirectory() as folder:
            scope = make_scope(
                folder,
                ["*.tmp", "*.log", "*.tmp"]
            )

            self.assertEqual(
                scope["exclusions"],
                ["*.log", "*.tmp"]
            )

    def test_excluded_file(self):
        with tempfile.TemporaryDirectory() as folder:
            ignored = Path(folder) / "example.tmp"
            included = Path(folder) / "example.txt"

            ignored.write_text("Temporary")
            included.write_text("Monitored")

            results = scan_directory(folder, ["*.tmp"])

            self.assertNotIn(str(ignored), results)
            self.assertIn(str(included), results)

    def test_excluded_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            cache = Path(folder) / "cache"
            cache.mkdir()

            test_file = cache / "example.txt"
            test_file.write_text("Test")

            results = scan_directory(folder, ["cache"])

            self.assertEqual(results, {})

    def test_invalid_project_directory(self):
        with self.assertRaises(ValueError):
            make_scope(".")


if __name__ == "__main__":
    unittest.main()