# Python File Integrity Monitor

A Python-based cybersecurity tool that monitors directories for file changes using SHA-256 hashing. The program detects added, modified, and deleted files and generates timestamped security alerts.

## Features

- Calculates SHA-256 hashes to verify file integrity.
- Recursively scans directories and subdirectories.
- Creates and stores a baseline of original file hashes in JSON.
- Detects added, modified, deleted, and unchanged files.
- Records detected changes in a timestamped security log.
- Handles common file system errors.
- Includes automated tests using Python's `unittest` library.
- Prevents accidental overwriting of an existing baseline.

## Technologies Used

- Python 3
- SHA-256 (`hashlib`)
- JSON
- Python `os` module
- Python `logging` module
- Python `unittest`
- Git and GitHub

## How It Works

The program creates a baseline containing SHA-256 hashes of all files in a monitored directory. During future scans, it calculates the current hashes and compares them with the stored baseline.

Files are classified into four categories:

- **Added:** A new file was found that wasn't in the baseline.
- **Modified:** A file's current hash differs from its baseline hash.
- **Deleted:** A file from the baseline is no longer present.
- **Unchanged:** A file's hash still matches the baseline.

Detected changes are displayed in the terminal and recorded in `security.log`.

## Installation

Clone the repository:

```bash
git clone https://github.com/prestonsperling/file-integrity-monitor.git
cd file-integrity-monitor
```

No third-party Python packages are required.

## Usage

Create a folder to monitor:

```bash
mkdir test_files
echo "Original file contents" > test_files/example.txt
```

Create the initial baseline:

```bash
python3 main.py baseline
```

Check for changes:

```bash
python3 main.py check
```

To test modification detection:

```bash
echo "Modified contents" >> test_files/example.txt
python3 main.py check
```

## Example Output

```text
FILE INTEGRITY REPORT
---------------------------
[ADDED] test_files/new.txt
[MODIFIED] test_files/example.txt
[DELETED] test_files/notes.txt
[OK] test_files/config.txt

Summary:
Added: 1
Modified: 1
Deleted: 1
Unchanged: 1
```

*This output is an illustrative example. Actual results depend on the files and saved baseline.*

## Running Tests

Run all automated tests:

```bash
python3 -m unittest discover -s tests -v
```

The tests check file-change classification and scanner error handling.

## Security Considerations

This program is a basic file integrity monitoring tool designed for learning and demonstration.

It detects changes in file contents using cryptographic hashes, but it does not determine whether changes are malicious.

The baseline is stored locally and should be protected from unauthorized modification. The baseline overwrite check helps prevent mistakes but does not provide tamper-proof storage.

Log timestamps show when changes were detected, not necessarily when they occurred.

## Future Improvements

- Automatic scheduled scans.
- Email notifications for suspicious changes.
- Configurable monitoring directories.
- JSON security reports.
- Stronger baseline protection and validation.
- Better handling of symbolic links and filesystem race conditions.

## What I Learned

Through this project, I practiced Python file handling, cryptographic hashing, JSON data storage, recursive directory scanning, error handling, and automated testing.

I also learned how file integrity monitoring supports security investigations by identifying changes to monitored files and maintaining a history of detected events.