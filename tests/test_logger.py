import json
import tempfile
import unittest

from pathlib import Path
from datetime import datetime, timedelta
from unittest.mock import patch

from logger import (
    write_json_event,
    log_changes
)


class TestLogger(unittest.TestCase):

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)

        self.log_path = Path(temp.name) / "security_events.jsonl"

        log_patch = patch(
            "logger.JSON_LOG_PATH",
            self.log_path
        )

        log_patch.start()
        self.addCleanup(log_patch.stop)

        self.alert = {
            "event_type": "ADDED",
            "severity": "LOW",
            "path": "example.txt",
            "details": []
        }

    def test_json_event_fields(self):
        write_json_event(self.alert)

        event = json.loads(
            self.log_path.read_text()
        )

        self.assertEqual(event["schema_version"], 1)
        self.assertEqual(
            event["source"],
            "file-integrity-monitor"
        )
        self.assertEqual(event["event_type"], "ADDED")
        self.assertEqual(event["severity"], "LOW")
        self.assertEqual(event["path"], "example.txt")
        self.assertEqual(event["details"], [])

        timestamp = datetime.fromisoformat(
            event["timestamp"].replace("Z", "+00:00")
        )

        self.assertEqual(
            timestamp.utcoffset(),
            timedelta(0)
        )

    def test_multiple_events(self):
        write_json_event(self.alert)
        write_json_event(self.alert)

        lines = self.log_path.read_text().splitlines()

        self.assertEqual(len(lines), 2)

        for line in lines:
            self.assertEqual(
                json.loads(line)["severity"],
                "LOW"
            )

    def test_secure_permissions(self):
        write_json_event(self.alert)

        permissions = (
            self.log_path.stat().st_mode & 0o777
        )

        self.assertEqual(permissions, 0o600)

    def test_symbolic_link_rejection(self):
        target = self.log_path.parent / "target.txt"
        target.write_text("Original data")

        self.log_path.symlink_to(target)

        with self.assertRaises(OSError):
            write_json_event(self.alert)

        self.assertEqual(
            target.read_text(),
            "Original data"
        )

    def test_insecure_permissions(self):
        self.log_path.touch()
        self.log_path.chmod(0o644)

        with self.assertRaises(PermissionError):
            write_json_event(self.alert)

    def test_newline_handling(self):
        self.alert["path"] = "example\nfile.txt"

        write_json_event(self.alert)

        lines = self.log_path.read_text().splitlines()

        self.assertEqual(len(lines), 1)

        event = json.loads(lines[0])

        self.assertEqual(
            event["path"],
            "example\nfile.txt"
        )

    def test_no_alerts(self):
        log_changes([])

        self.assertFalse(self.log_path.exists())


if __name__ == "__main__":
    unittest.main()