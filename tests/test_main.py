import unittest
from unittest.mock import patch

from main import main
from baseline import BaselineError, BaselineAuthenticationError


class TestMain(unittest.TestCase):

    def test_no_changes(self):
        with patch("sys.argv", ["main.py", "check"]), \
             patch("main.load_baseline", return_value={}), \
             patch("main.scan_directory", return_value={}), \
             patch("main.log_changes"):

            self.assertEqual(main(), 0)

    def test_changes_detected(self):
        with patch("sys.argv", ["main.py", "check"]), \
             patch("main.load_baseline", return_value={}), \
             patch("main.scan_directory",
                   return_value={
                       "example.txt": {
                            "sha256": "a" * 64,
                            "permissions": "0644",
                            "uid": 501,
                            "gid": 20
                    } 
                   }), \
             patch("main.log_changes"):

            self.assertEqual(main(), 1)

    def test_baseline_error(self):
        with patch("sys.argv", ["main.py", "check"]), \
             patch("main.load_baseline",
                   side_effect=BaselineError("Invalid baseline")):

            self.assertEqual(main(), 2)

    def test_authentication_failure(self):
        with patch("sys.argv", ["main.py", "check"]), \
             patch("main.load_baseline",
                   side_effect=BaselineAuthenticationError(
                       "Authentication failed"
                   )):

            self.assertEqual(main(), 3)

    def test_scanner_error(self):
        with patch("sys.argv", ["main.py", "check"]), \
             patch("main.load_baseline", return_value={}), \
             patch("main.scan_directory",
                   side_effect=OSError("Scan failed")):

            self.assertEqual(main(), 2)

    def test_invalid_command(self):
        with patch("sys.argv", ["main.py", "invalid"]):
            self.assertEqual(main(), 2)

    def test_missing_argument(self):
        with patch("sys.argv", ["main.py"]):
            self.assertEqual(main(), 2)

    def test_baseline_creation(self):
        with patch("sys.argv", ["main.py", "baseline"]), \
             patch("main.BASELINE_PATH") as baseline_path, \
             patch("main.scan_directory", return_value={}), \
             patch("main.save_baseline"):

            baseline_path.exists.return_value = False

            self.assertEqual(main(), 0)

    def test_existing_baseline(self):
        with patch("sys.argv", ["main.py", "baseline"]), \
             patch("main.BASELINE_PATH") as baseline_path:

            baseline_path.exists.return_value = True

            self.assertEqual(main(), 2)

    def test_watch_no_changes(self):
        with patch("sys.argv", ["main.py", "watch"]), \
             patch("main.watch_directory", return_value=False):

            self.assertEqual(main(), 0)

    def test_watch_changes_detected(self):
        with patch("sys.argv", ["main.py", "watch"]), \
             patch("main.watch_directory", return_value=True):

            self.assertEqual(main(), 1)


if __name__ == "__main__":
    unittest.main()