import sys
import json
import os

from scanner import scan_directory
from baseline import save_baseline, load_baseline
from monitor import compare_files
from logger import log_changes


folder_path = "test_files"

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 main.py [baseline|check]")
        return
    
    command = sys.argv[1]

    try:
        if command == "baseline":
            if os.path.exists("baseline.json"):
                print("A baseline already exists.")
                print("Delete or back up the old baseline first.")
                return
            
            current_files = scan_directory(folder_path)
            save_baseline(current_files)
            print("Files saved:", len(current_files))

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
                print("[MODIFIED]", file_path)

            for file_path in deleted:
                print("[DELETED]", file_path)

            for file_path in unchanged:
                print("[OK]", file_path)

            print("\nSummary:")
            print("Added:", len(added))
            print("Modified:", len(modified))
            print("Deleted:", len(deleted))
            print("Unchanged:", len(unchanged))

        else:
            print("Unknown command.")
            print("Usage: python3 main.py [baseline|check]")

    except (OSError, PermissionError) as error:
        print("File system error:", error)

if __name__ == "__main__":
    main()