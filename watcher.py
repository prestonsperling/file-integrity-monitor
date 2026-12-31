from threading import Event

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from baseline import load_baseline, BaselineError
from scanner import scan_directory
from monitor import compare_files, describe_changes
from logger import log_changes
from alerts import build_alerts, format_alert


class ChangeHandler(FileSystemEventHandler):

    def __init__(self, changed):
        self.changed = changed

    def on_any_event(self, event):
        if event.event_type in (
            "created",
            "modified",
            "deleted",
            "moved"
        ):
            self.changed.set()


def report_changes(previous, current):
    added, modified, deleted, unchanged = compare_files(
        previous, current
    )

    if not (added or modified or deleted):
        return False

    alerts = build_alerts(
        previous,
        current,
        added,
        modified,
        deleted
    )

    for alert in alerts:
        print(format_alert(alert), flush=True)

    log_changes(alerts)

    return True


def watch_directory(
        folder_path, 
        interval=5,
        exclusions=(),
        scope=None
    ):
    baseline = load_baseline(scope=scope)

    previous = baseline
    detected_changes = False

    changed = Event()

    observer = Observer()

    observer.schedule(
        ChangeHandler(changed),
        folder_path,
        recursive=True
    )

    observer.start()

    try:
        print("\nREAL-TIME FILE INTEGRITY MONITOR")
        print("--------------------------------")
        print("Monitoring:", folder_path)
        print("Press Ctrl+C to stop monitoring.\n")

        while True:
            if load_baseline(announce=False, scope=scope) != baseline:
                raise BaselineError(
                    "Baseline changed during monitoring. "
                    "Restart the monitor."
                )

            current = scan_directory(folder_path, exclusions)

            if report_changes(previous, current):
                detected_changes = True

            previous = current

            if not observer.is_alive():
                raise OSError("Filesystem observer stopped.")

            changed.wait(timeout=interval)
            changed.clear()

    except KeyboardInterrupt:
        print("\nMonitoring stopped.")

    finally:
        observer.stop()
        observer.join()

    return detected_changes