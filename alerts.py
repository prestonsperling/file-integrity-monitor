from pathlib import Path
from monitor import describe_changes


SENSITIVE_FILES = {
    "config.txt",
    "config.ini",
    ".env",
    "passwd",
    "shadow",
    "authorized_keys",
    "id_rsa",
    "id_ed25519",
    "credentials.json"
}

SENSITIVE_DIRECTORIES = {
    "important",
    "secrets"
}


def is_sensitive(file_path):
    path = Path(file_path)

    if path.name.lower() in SENSITIVE_FILES:
        return True

    for part in path.parent.parts:
        if part.lower() in SENSITIVE_DIRECTORIES:
            return True

    return False


def classify_severity(
    event_type,
    file_path,
    previous=None,
    current=None
):
    sensitive = is_sensitive(file_path)

    if event_type == "MODIFIED":
        old_permissions = int(previous["permissions"], 8)
        new_permissions = int(current["permissions"], 8)

        new_write_access = (
            new_permissions & ~old_permissions & 0o022
        )

        if sensitive and new_write_access:
            return "CRITICAL"

        if previous["uid"] != current["uid"]:
            return "HIGH"

        if previous["gid"] != current["gid"]:
            return "HIGH"

        if sensitive:
            return "HIGH"

        return "MEDIUM"

    if event_type == "DELETED":
        if sensitive:
            return "HIGH"

        return "MEDIUM"

    if event_type == "ADDED":
        if sensitive:
            return "MEDIUM"

        return "LOW"

    raise ValueError("Invalid event type.")


def build_alerts(previous, current, added, modified, deleted):
    alerts = []

    for file_path in added:
        alerts.append({
            "event_type": "ADDED",
            "path": file_path,
            "severity": classify_severity(
                "ADDED", file_path
            ),
            "details": []
        })

    for file_path in modified:
        alerts.append({
            "event_type": "MODIFIED",
            "path": file_path,
            "severity": classify_severity(
                "MODIFIED",
                file_path,
                previous[file_path],
                current[file_path]
            ),
            "details": describe_changes(
                previous[file_path],
                current[file_path]
            )
        })

    for file_path in deleted:
        alerts.append({
            "event_type": "DELETED",
            "path": file_path,
            "severity": classify_severity(
                "DELETED", file_path
            ),
            "details": []
        })

    return alerts


def format_alert(alert):
    message = (
        f"[{alert['severity']}] "
        f"[{alert['event_type']}] "
        f"{alert['path']}"
    )

    if alert["details"]:
        message += f" ({', '.join(alert['details'])})"

    return message