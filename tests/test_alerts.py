import logging
import unittest
from unittest.mock import patch

from alerts import (
    classify_severity,
    build_alerts,
    format_alert
)
from logger import log_changes


class TestAlerts(unittest.TestCase):

    def setUp(self):
        self.original = {
            "sha256": "a" * 64,
            "permissions": "0644",
            "uid": 501,
            "gid": 20
        }

        self.updated = self.original.copy()
        self.updated["sha256"] = "b" * 64

    def test_ordinary_addition(self):
        self.assertEqual(
            classify_severity("ADDED", "example.txt"),
            "LOW"
        )

    def test_sensitive_addition(self):
        self.assertEqual(
            classify_severity("ADDED", "config.txt"),
            "MEDIUM"
        )

    def test_ordinary_modification(self):
        self.assertEqual(
            classify_severity(
                "MODIFIED",
                "example.txt",
                self.original,
                self.updated
            ),
            "MEDIUM"
        )

    def test_sensitive_modification(self):
        self.assertEqual(
            classify_severity(
                "MODIFIED",
                "important/example.txt",
                self.original,
                self.updated
            ),
            "HIGH"
        )

    def test_sensitive_deletion(self):
        self.assertEqual(
            classify_severity("DELETED", "config.txt"),
            "HIGH"
        )

    def test_ordinary_deletion(self):
        self.assertEqual(
            classify_severity("DELETED", "example.txt"),
            "MEDIUM"
        )

    def test_ownership_change(self):
        self.updated["uid"] = 502

        self.assertEqual(
            classify_severity(
                "MODIFIED",
                "example.txt",
                self.original,
                self.updated
            ),
            "HIGH"
        )

    def test_dangerous_permissions(self):
        self.updated["permissions"] = "0777"

        self.assertEqual(
            classify_severity(
                "MODIFIED",
                "config.txt",
                self.original,
                self.updated
            ),
            "CRITICAL"
        )

    def test_existing_write_permissions(self):
        self.original["permissions"] = "0666"
        self.updated["permissions"] = "0666"

        self.assertEqual(
            classify_severity(
                "MODIFIED",
                "config.txt",
                self.original,
                self.updated
            ),
            "HIGH"
        )

    def test_alert_generation_and_logging(self):
        alerts = build_alerts(
            {},
            {"example.txt": self.original},
            ["example.txt"],
            [],
            []
        )

        self.assertEqual(len(alerts), 1)

        self.assertEqual(
            format_alert(alerts[0]),
            "[LOW] [ADDED] example.txt"
        )

        with patch("logger.logging.log") as mock_log, \
            patch("logger.write_json_event") as mock_json:

            log_changes(alerts)

            mock_log.assert_called_once_with(
                logging.INFO,
                "%s",
                "[LOW] [ADDED] example.txt"
            )

            mock_json.assert_called_once_with(alerts[0])


if __name__ == "__main__":
    unittest.main()
