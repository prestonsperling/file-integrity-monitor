import unittest
from baseline import validate_baseline


class TestBaselineValidation(unittest.TestCase):
    def test_valid_baseline(self):
        baseline = {"example.txt": "a" * 64}
        self.assertTrue(validate_baseline(baseline))

    def test_invalid_structure(self):
        for baseline in [[], None, 42]:
            self.assertFalse(validate_baseline(baseline))

    def test_invalid_hash_length(self):
        baseline = {"example.txt": "abc"}
        self.assertFalse(validate_baseline(baseline))

    def test_invalid_hash_characters(self):
        baseline = {"example.txt": "z" * 64}
        self.assertFalse(validate_baseline(baseline))

    def test_invalid_hash_type(self):
        baseline = {"example.txt": 12345}
        self.assertFalse(validate_baseline(baseline))

    def test_empty_file_path(self):
        baseline = {"": "a" * 64}
        self.assertFalse(validate_baseline(baseline))

    def test_empty_baseline(self):
        self.assertTrue(validate_baseline({}))


if __name__ == "__main__":
    unittest.main()