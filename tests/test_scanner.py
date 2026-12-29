import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scanner import scan_directory
from hashing import hash_file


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

    def test_regular_file(self):
        with tempfile.TemporaryDirectory() as folder:
            test_file = Path(folder) / "example.txt"
            test_file.write_text("Hello")

            results = scan_directory(folder)

            self.assertEqual(
                results[str(test_file)]["sha256"],
                hash_file(test_file)
            )

    def test_recursive_scan(self):
        with tempfile.TemporaryDirectory() as folder:
            subfolder = Path(folder) / "subfolder"
            subfolder.mkdir()

            test_file = subfolder / "example.txt"
            test_file.write_text("Hello")

            results = scan_directory(folder)

            self.assertIn(str(test_file), results)

    def test_symbolic_link_file(self):
        with tempfile.TemporaryDirectory() as folder:
            original = Path(folder) / "original.txt"
            original.write_text("Test data")

            link = Path(folder) / "link.txt"
            link.symlink_to(original)

            results = scan_directory(folder)

            self.assertIn(str(original), results)
            self.assertNotIn(str(link), results)

    def test_symbolic_link_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            with tempfile.TemporaryDirectory() as outside:
                test_file = Path(outside) / "outside.txt"
                test_file.write_text("External data")

                link = Path(folder) / "linked_folder"
                link.symlink_to(outside)

                results = scan_directory(folder)

                self.assertEqual(results, {})

    def test_named_pipe(self):
        with tempfile.TemporaryDirectory() as folder:
            pipe = Path(folder) / "test_pipe"
            os.mkfifo(pipe)

            results = scan_directory(folder)

            self.assertNotIn(str(pipe), results)

    def test_hash_symbolic_link(self):
        with tempfile.TemporaryDirectory() as folder:
            original = Path(folder) / "original.txt"
            original.write_text("Test data")

            link = Path(folder) / "link.txt"
            link.symlink_to(original)

            with self.assertRaises(OSError):
                hash_file(link)

    def test_file_metadata(self):
        with tempfile.TemporaryDirectory() as folder:
            test_file = Path(folder) / "example.txt"
            test_file.write_text("Test data")
            test_file.chmod(0o640)

            results = scan_directory(folder)

            metadata = results[str(test_file)]
            file_info = test_file.stat()

            self.assertEqual(
                metadata["permissions"], "0640"
            )

            self.assertEqual(
                metadata["uid"], file_info.st_uid
            )

            self.assertEqual(
                metadata["gid"], file_info.st_gid
            )


if __name__ == "__main__":
    unittest.main()
