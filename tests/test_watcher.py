import unittest
from threading import Event
from types import SimpleNamespace
from unittest.mock import patch, call

from baseline import BaselineError
from watcher import (
    ChangeHandler,
    report_changes,
    watch_directory
)


class TestWatcher(unittest.TestCase):

    def setUp(self):
        self.metadata = {
            "sha256": "a" * 64,
            "permissions": "0644",
            "uid": 501,
            "gid": 20
        }

    def test_filesystem_event(self):
        changed = Event()
        handler = ChangeHandler(changed)

        handler.on_any_event(
            SimpleNamespace(event_type="modified")
        )

        self.assertTrue(changed.is_set())

    def test_ignored_event(self):
        changed = Event()
        handler = ChangeHandler(changed)

        handler.on_any_event(
            SimpleNamespace(event_type="opened")
        )

        self.assertFalse(changed.is_set())

    def test_no_duplicate_alert(self):
        baseline = {"example.txt": self.metadata}

        with patch("watcher.log_changes") as logger:
            result = report_changes(baseline, baseline)

            self.assertFalse(result)
            logger.assert_not_called()

    def test_added_file_alert(self):
        current = {"example.txt": self.metadata}

        with patch("watcher.log_changes") as logger:
            result = report_changes({}, current)

            self.assertTrue(result)

            logger.assert_called_once_with([
                {
                    "event_type": "ADDED",
                    "path": "example.txt",
                    "severity": "LOW",
                    "details": []
                }
            ])
                       

    def test_monitoring_loop(self):
        current = {"example.txt": self.metadata}

        with patch("watcher.load_baseline", return_value={}), \
             patch("watcher.scan_directory",
                   side_effect=[current, current]), \
             patch("watcher.Observer") as observer, \
             patch("watcher.Event") as event, \
             patch("watcher.report_changes",
                   side_effect=[True, False]) as report:

            event.return_value.wait.side_effect = [
                None,
                KeyboardInterrupt
            ]

            observer.return_value.is_alive.return_value = True

            self.assertTrue(watch_directory("test_files"))

            self.assertEqual(
                report.call_args_list,
                [
                    call({}, current),
                    call(current, current)
                ]
            )

            observer.return_value.stop.assert_called_once()
            observer.return_value.join.assert_called_once()

    def test_baseline_changed(self):
        current = {"example.txt": self.metadata}

        with patch("watcher.load_baseline",
                   side_effect=[{}, current]), \
             patch("watcher.Observer") as observer:

            with self.assertRaises(BaselineError):
                watch_directory("test_files")

            observer.return_value.stop.assert_called_once()

    def test_scanning_error(self):
        with patch("watcher.load_baseline", return_value={}), \
             patch("watcher.Observer") as observer, \
             patch("watcher.scan_directory",
                   side_effect=OSError("Scan failed")):

            with self.assertRaises(OSError):
                watch_directory("test_files")

            observer.return_value.stop.assert_called_once()
            observer.return_value.join.assert_called_once()


if __name__ == "__main__":
    unittest.main()