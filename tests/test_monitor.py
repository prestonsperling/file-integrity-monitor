
import unittest
from monitor import compare_files, describe_changes


class TestFileMonitor(unittest.TestCase):

    def setUp(self):
        self.metadata = {
            "sha256": "a" * 64,
            "permissions": "0644",
            "uid": 501,
            "gid": 20
        }
                            

    def test_added_file(self):
        baseline = {"file1.txt": "abc"}
        current = {"example.txt": self.metadata}

        added, modified, deleted, unchanged = compare_files(
            baseline, current
        )

        self.assertEqual(added, ["example.txt"])

    def test_modified_file(self):
        baseline = {"example.txt": self.metadata.copy()}
        
        current = {"example.txt": self.metadata.copy()}
        current["example.txt"]["sha256"] = "b" * 64

        added, modified, deleted, unchanged = compare_files(
            baseline, current
        )

        self.assertEqual(modified, ["example.txt"])

    def test_deleted_file(self):
        baseline = {"example.txt": self.metadata}
        current = {}

        added, modified, deleted, unchanged = compare_files(
            baseline, current
        )

        self.assertEqual(deleted, ["example.txt"])

    def test_unchanged_file(self):
        baseline = {"example.txt": self.metadata.copy()}
        current = {"example.txt": self.metadata.copy()}

        added, modified, deleted, unchanged = compare_files(
            baseline, current
        )

        self.assertEqual(unchanged, ["example.txt"])

    def test_permission_change(self):
        original = self.metadata.copy()
        current = self.metadata.copy()

        current["permissions"] = "0600"

        self.assertEqual(
            describe_changes(original, current),
            ["Permissions"]
        )

        result = compare_files(
            {"example.txt": original},
            {"example.txt": current}
        )

        self.assertEqual(result[1], ["example.txt"])

    def test_owner_change(self):
        original = self.metadata.copy()
        current = self.metadata.copy()

        current["uid"] = 502

        self.assertEqual(
            describe_changes(original, current),
            ["Owner"]
        )

    def test_group_change(self):
        original = self.metadata.copy()
        current = self.metadata.copy()

        current["gid"] = 21

        self.assertEqual(
            describe_changes(original, current),
            ["Group"]
        )

    def test_multiple_changes(self):
        original = self.metadata.copy()
        current = self.metadata.copy()

        current["sha256"] = "b" * 64
        current["permissions"] = "0600"

        self.assertEqual(
            describe_changes(original, current),
            ["Content", "Permissions"]
        )

if __name__ == "__main__":
    unittest.main()
