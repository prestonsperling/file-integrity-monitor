import sys
import argparse
import math

from scanner import scan_directory
from baseline import (
    BASELINE_PATH,
    save_baseline,
    load_baseline,
    update_baseline,
    BaselineError,
    BaselineAuthenticationError
)
from monitor import compare_files, describe_changes
from logger import log_changes
from watcher import watch_directory
from alerts import build_alerts, format_alert
from config import make_scope



EXIT_SUCCESS = 0
EXIT_CHANGES = 1
EXIT_ERROR = 2
EXIT_AUTH_FAILURE = 3

def positive_interval(value):
    try:
        interval = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError(
            "Interval must be a number."
        )

    if not math.isfinite(interval) or interval <= 0:
        raise argparse.ArgumentTypeError(
            "Interval must be a positive, finite number."
        )

    return interval

def create_parser():
    parser = argparse.ArgumentParser(
        description="Python File Integrity Monitor"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    baseline_parser = subparsers.add_parser(
        "baseline",
        help="Create an authenticated baseline"
    )

    check_parser = subparsers.add_parser(
        "check",
        help="Check files for integrity changes"
    )

    check_parser.add_argument(
        "--changes-only",
        action="store_true",
        help="Hide unchanged files from the report"
    )

    watch_parser = subparsers.add_parser(
        "watch",
        help="Continuously monitor file changes"
    )

    watch_parser.add_argument(
        "--interval",
        type=positive_interval,
        default=5,
        help="Periodic scan interval in seconds (default: 5)"
    )

    update_parser = subparsers.add_parser(
        "update-baseline",
        help="Review and approve baseline changes"
    )

    for command_parser in (
        baseline_parser,
        check_parser,
        watch_parser,
        update_parser
    ):
        command_parser.add_argument(
            "--directory",
            default="test_files",
            help="Directory to monitor"
        )

        command_parser.add_argument(
            "--exclude",
            action="append",
            default=[],
            help="File or directory pattern to exclude"
        )

    return parser

def main():
    parser = create_parser()

    try:
        args = parser.parse_args()
    except SystemExit as error:
        return error.code
    
    command = args.command

    try:
        scope = make_scope(args.directory, args.exclude)

        folder_path = scope["directory"]
        exclusions = scope["exclusions"]

        if command == "baseline":
            if BASELINE_PATH.exists():
                print("A baseline already exists.")
                print("Delete or back up the old baseline first.")
                return EXIT_ERROR
            
            current_files = scan_directory(folder_path, exclusions)
            save_baseline(current_files, scope = scope)
            print("Files saved:", len(current_files))

            return EXIT_SUCCESS

        elif command == "check":
            baseline = load_baseline(scope=scope)

            if baseline is None:
                return 
            
            current_files = scan_directory(folder_path, exclusions)

            added, modified, deleted, unchanged = compare_files(
                baseline, current_files
            )

            alerts = build_alerts(
                baseline,
                current_files,
                added,
                modified,
                deleted
            )

            log_changes(alerts)

            print("\nFILE INTEGRITY REPORT")
            print("---------------------------")

            for alert in alerts:
                print(format_alert(alert))

            if not args.changes_only:
                for file_path in unchanged:
                    print("[OK]", file_path)

            print("\nSummary:")
            print("Added:", len(added))
            print("Modified:", len(modified))
            print("Deleted:", len(deleted))
            print("Unchanged:", len(unchanged))

            if added or modified or deleted:
                return EXIT_CHANGES
            
            return EXIT_SUCCESS
        
        elif command == "update-baseline":
            baseline = load_baseline(scope=scope)
            current_files = scan_directory(folder_path, exclusions)

            added, modified, deleted, unchanged = compare_files(
                baseline, current_files
            )

            if not (added or modified or deleted):
                print("No changes to update")
                return EXIT_SUCCESS
            
            print("\nBASELINE UPDATE REVIEW")
            print("---------------------------")

            alerts = build_alerts(
                baseline,
                current_files,
                added,
                modified,
                deleted
            )

            for alert in alerts:
                print(format_alert(alert))

            try:
                confirmation = input(
                    "Approve these changes? (yes/no): "
                ).strip().lower()

            except EOFError:
                print("Baseline update cancelled.")
                return EXIT_ERROR
            
            if confirmation != "yes":
                print("Baseline update cancelled.")
                return EXIT_ERROR
            
            update_baseline(current_files, baseline, scope=scope)

            return EXIT_SUCCESS
        
        elif command == "watch":
            detected_changes = watch_directory(
                folder_path,
                interval=args.interval,
                exclusions=exclusions,
                scope=scope
            )

            if detected_changes:
                return EXIT_CHANGES

            return EXIT_SUCCESS

        else:
            print("Unknown command.")
            print("Usage: python3 main.py [baseline|check|update-baseline|watch]")
            return EXIT_ERROR

    except BaselineAuthenticationError as error:
        print("SECURITY ALERT:", error)
        return EXIT_AUTH_FAILURE

    except (BaselineError, OSError, ValueError) as error:
        print("Error:", error)
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())