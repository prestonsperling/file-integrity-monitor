import unittest
from baseline import validate_baseline


class TestBaselineValidation(unittest.TestCase):

    def setUp(self):
        self.metadata = {
            "sha256": "a" * 64,
            "permissions": "0644",
            "uid": 501,
            "gid": 20
        }

    def test_valid_baseline(self):
        baseline = {"example.txt": self.metadata}
        self.assertTrue(validate_baseline(baseline))

    def test_invalid_structure(self):
        for baseline in [[], None, 42]:
            self.assertFalse(validate_baseline(baseline))

    def test_invalid_hash_length(self):
        self.metadata["sha256"] = "abc"
        self.assertFalse(
            validate_baseline({"example.txt": self.metadata})
        )

    def test_invalid_hash_characters(self):
        self.metadata["sha256"] = "z" * 64
        self.assertFalse(
            validate_baseline({"example.txt": self.metadata})
        )

    def test_invalid_hash_type(self):
        self.metadata["sha256"] = 12345
        self.assertFalse(
            validate_baseline({"example.txt": self.metadata})
        )

    def test_empty_file_path(self):
        self.assertFalse(
            validate_baseline({"": self.metadata})
        )

    def test_empty_baseline(self):
        self.assertTrue(validate_baseline({}))

    def test_invalid_permissions(self):
        self.metadata["permissions"] = "0999"
        self.assertFalse(
            validate_baseline({"example.txt": self.metadata})
        )

    def test_invalid_uid(self):
        self.metadata["uid"] = "501"
        self.assertFalse(
            validate_baseline({"example.txt": self.metadata})
        )

    def test_invalid_gid(self):
        self.metadata["gid"] = -1
        self.assertFalse(
            validate_baseline({"example.txt": self.metadata})
        )


if __name__ == "__main__":
    unittest.main()