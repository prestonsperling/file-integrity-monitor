
import unittest
from monitor import compare_files


class TestFileMonitor(unittest.TestCase):

    def test_added_file(self):
        baseline = {"file1.txt": "abc"}
        current = {
            "file1.txt": "abc",
            "file2.txt": "def"
        }

        added, modified, deleted, unchanged = compare_files(
            baseline, current
        )

        self.assertEqual(added, ["file2.txt"])

    def test_modified_file(self):
        baseline = {"file1.txt": "abc"}
        current = {"file1.txt": "xyz"}

        added, modified, deleted, unchanged = compare_files(
            baseline, current
        )

        self.assertEqual(modified, ["file1.txt"])

    def test_deleted_file(self):
        baseline = {
            "file1.txt": "abc",
            "file2.txt": "def"
        }

        current = {"file1.txt": "abc"}

        added, modified, deleted, unchanged = compare_files(
            baseline, current
        )

        self.assertEqual(deleted, ["file2.txt"])

    def test_unchanged_file(self):
        baseline = {"file1.txt": "abc"}
        current = {"file1.txt": "abc"}

        added, modified, deleted, unchanged = compare_files(
            baseline, current
        )

        self.assertEqual(unchanged, ["file1.txt"])


if __name__ == "__main__":
    unittest.main()
