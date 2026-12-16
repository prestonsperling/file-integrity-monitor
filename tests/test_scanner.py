
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scanner import scan_directory


class TestScanner(unittest.TestCase):

    def test_unreadable_file(self):
        with tempfile.TemporaryDirectory() as folder:
            test_file = Path(folder) / "example.txt"
            test_file.write_text("Test data")

            with patch(
                "scanner.hash_file",
                side_effect=PermissionError("Access denied")
            ):
                with self.assertRaises(OSError):
                    scan_directory(folder)


if __name__ == "__main__":
    unittest.main()
