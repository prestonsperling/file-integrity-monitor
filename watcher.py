from threading import Event

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from baseline import load_baseline, BaselineError
from scanner import scan_directory
from monitor import compare_files, describe_changes
from logger import log_changes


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

    for file_path in added:
        print(f"[ADDED] {file_path}", flush=True)

    for file_path in modified:
        changes = describe_changes(
            previous[file_path],
            current[file_path]
        )

        print(
            f"[MODIFIED] {file_path} "
            f"({', '.join(changes)})",
            flush=True
        )

    for file_path in deleted:
        print(f"[DELETED] {file_path}", flush=True)

    log_changes(added, modified, deleted)

    return True


def watch_directory(folder_path, interval=5):
    baseline = load_baseline()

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
            if load_baseline(announce=False) != baseline:
                raise BaselineError(
                    "Baseline changed during monitoring. "
                    "Restart the monitor."
                )

            current = scan_directory(folder_path)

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