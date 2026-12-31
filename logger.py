import logging
import json
import os
import stat

from pathlib import Path
from datetime import datetime, timezone
from alerts import format_alert


JSON_LOG_PATH = Path("security_events.jsonl")


logging.basicConfig(
    filename="security.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

LOG_LEVELS = {
    "LOW": logging.INFO,
    "MEDIUM": logging.WARNING,
    "HIGH": logging.ERROR,
    "CRITICAL": logging.CRITICAL
}

def build_json_event(alert):
    timestamp = datetime.now(timezone.utc).isoformat(
        timespec="milliseconds"
    ).replace("+00:00", "Z")

    return {
        "schema_version": 1,
        "timestamp": timestamp,
        "source": "file-integrity-monitor",
        "event_type": alert["event_type"],
        "severity": alert["severity"],
        "path": alert["path"],
        "details": alert["details"]
    }

def write_json_event(alert):
    event = build_json_event(alert)

    flags = (
        os.O_WRONLY
        | os.O_CREAT
        | os.O_APPEND
        | os.O_NOFOLLOW
        | os.O_NONBLOCK
    )

    fd = os.open(JSON_LOG_PATH, flags, 0o600)

    with os.fdopen(fd, "a", encoding="utf-8") as file:
        file_info = os.fstat(file.fileno())

        if not stat.S_ISREG(file_info.st_mode):
            raise OSError("Invalid JSON log file")
        
        if file_info.st_mode & 0o077:
            raise PermissionError(
                "JSON log permissions are too open."
            )

        file.write(json.dumps(event) + "\n")

    
def log_changes(alerts):
    for alert in alerts:
        level = LOG_LEVELS[alert["severity"]]

        write_json_event(alert)

        message = format_alert(alert)
        message = message.replace("\n", "\\n")
        message = message.replace("\r,", "\\r")

        logging.log(level, "%s", message)