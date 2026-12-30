import sys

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


folder_path = "test_files"

EXIT_SUCCESS = 0
EXIT_CHANGES = 1
EXIT_ERROR = 2
EXIT_AUTH_FAILURE = 3

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 main.py [baseline|check]")
        return EXIT_ERROR
    
    command = sys.argv[1]

    try:
        if command == "baseline":
            if BASELINE_PATH.exists():
                print("A baseline already exists.")
                print("Delete or back up the old baseline first.")
                return EXIT_ERROR
            
            current_files = scan_directory(folder_path)
            save_baseline(current_files)
            print("Files saved:", len(current_files))

            return EXIT_SUCCESS

        elif command == "check":
            baseline = load_baseline()

            if baseline is None:
                return 
            
            current_files = scan_directory(folder_path)

            added, modified, deleted, unchanged = compare_files(
                baseline, current_files
            )

            log_changes(added, modified, deleted)

            print("\nFILE INTEGRITY REPORT")
            print("---------------------------")

            for file_path in added:
                print("[ADDED]", file_path)

            for file_path in modified:
                changes = describe_changes(
                    baseline[file_path],
                    current_files[file_path]
                )

                print(
                    f"[MODIFIED] {file_path}"
                    f"({', '.join(changes)})"
                )

            for file_path in deleted:
                print("[DELETED]", file_path)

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
            baseline = load_baseline()
            current_files = scan_directory(folder_path)

            added, modified, deleted, unchanged = compare_files(
                baseline, current_files
            )

            if not (added or modified or deleted):
                print("No changes to update")
                return EXIT_SUCCESS
            
            print("\nBASELINE UPDATE REVIEW")
            print("---------------------------")

            for file_path in added:
                print("[ADDED]", file_path)

            for file_path in modified:
                print("[MODIFIED]", file_path)

            for file_path in deleted:
                print("[DELETED]", file_path)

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
            
            update_baseline(current_files, baseline)

            return EXIT_SUCCESS
        
        elif command == "watch":
            detected_changes = watch_directory(folder_path)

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