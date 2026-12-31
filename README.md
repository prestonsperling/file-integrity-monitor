
# File Integrity Monitor (FIM)

[![Automated Tests](https://github.com/prestonsperling/file-integrity-monitor/actions/workflows/tests.yml/badge.svg)](https://github.com/prestonsperling/file-integrity-monitor/actions/workflows/tests.yml)

A Python-based endpoint security monitoring tool designed to detect unauthorized file changes, verify file integrity, and generate prioritized security alerts.

The tool combines SHA-256 cryptographic hashing, HMAC-SHA256 baseline authentication, filesystem metadata monitoring, real-time event detection, and structured security logging.

## Key Features

- SHA-256 file integrity verification
- HMAC-SHA256 authenticated baselines
- Secure cryptographic key generation and management
- Recursive directory scanning
- File creation, modification, and deletion detection
- File permission and ownership monitoring
- Symbolic link and special file handling
- Atomic baseline storage and authenticated backups
- Controlled baseline updates with user confirmation
- Real-time filesystem monitoring using Watchdog
- Severity-based security alerts
- Configurable monitoring directories and exclusions
- Human-readable and structured JSON Lines security logs
- Standardized exit codes and error handling
- 86+ automated unit tests
- GitHub Actions continuous integration

## Technologies Used

- Python
- SHA-256 and HMAC-SHA256
- Watchdog
- argparse
- JSON and JSON Lines
- POSIX filesystem operations
- Python unittest and coverage.py
- Git and GitHub Actions

## Project Architecture

```mermaid
flowchart TD
    A[Command-Line Interface] --> B[Monitoring Configuration]
    B --> C[Directory Scanner]
    C --> D[SHA-256 and Metadata Collection]
    D --> E[Integrity Comparison]
    F[Authenticated Baseline] --> E
    E --> G[Severity Classification]
    G --> H[Terminal Alerts]
    G --> I[Security Logs]
    G --> J[JSON Lines Events]
    K[Watchdog Observer] --> C
```

## Project Structure

```text
file-integrity-monitor/
├── .github/
│   └── workflows/
│       └── tests.yml
├── tests/
├── alerts.py
├── baseline.py
├── config.py
├── hashing.py
├── logger.py
├── main.py
├── monitor.py
├── scanner.py
├── watcher.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation

The project is designed for macOS and Linux.

Clone the repository:

```bash
git clone https://github.com/prestonsperling/file-integrity-monitor.git
cd file-integrity-monitor
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python3 -m pip install -r requirements.txt
```

## Initial Setup

Generate a 256-bit secret key for baseline authentication:

```bash
python3 - <<'PY'
import os
import secrets
from baseline import KEY_PATH

KEY_PATH.parent.mkdir(
    mode=0o700,
    parents=True,
    exist_ok=True
)

try:
    fd = os.open(
        KEY_PATH,
        os.O_WRONLY | os.O_CREAT | os.O_EXCL,
        0o600
    )

    with os.fdopen(fd, "wb") as file:
        file.write(secrets.token_bytes(32))

    print("Secret key created successfully.")

except FileExistsError:
    print("Existing secret key preserved.")
PY
```

The key is stored outside the repository and should never be shared or committed to GitHub.

Create a sample monitoring directory:

```bash
mkdir -p test_files/important

echo "Original file contents" > test_files/example.txt
echo "Sample configuration" > test_files/important/config.txt
```

## Usage

### Create an Authenticated Baseline

```bash
python3 main.py baseline --directory test_files --exclude "*.tmp"
```

Create baselines only from files in a known, trusted state.

### Check File Integrity

```bash
python3 main.py check --directory test_files --exclude "*.tmp"
```

### Display Changes Only

```bash
python3 main.py check --directory test_files --exclude "*.tmp" --changes-only
```

### Real-Time Monitoring

```bash
python3 main.py watch --directory test_files --exclude "*.tmp"
```

Customize the periodic fallback scan interval:

```bash
python3 main.py watch --directory test_files --exclude "*.tmp" --interval 10
```

Press Ctrl+C to stop monitoring.

### Update the Baseline

```bash
python3 main.py update-baseline --directory test_files --exclude "*.tmp"
```

Review the detected changes before approving the update. An authenticated backup of the previous baseline is created before replacement.

### Display Command-Line Help

```bash
python3 main.py --help
```

The directory and exclusion settings must match those stored in the authenticated baseline.

## Example Security Alerts

```text
[LOW] [ADDED] test_files/new.txt
[MEDIUM] [MODIFIED] test_files/example.txt (Content)
[HIGH] [MODIFIED] test_files/important/config.txt (Owner)
[CRITICAL] [MODIFIED] test_files/important/config.txt (Permissions)
```

Illustrative output; actual paths and results depend on the monitoring configuration.

## Alert Severity Levels

| Severity | Description |
|---|---|
| LOW | Ordinary file additions |
| MEDIUM | Ordinary modifications or deletions, and sensitive file additions |
| HIGH | Sensitive file changes or deletions, and ownership changes |
| CRITICAL | Newly granted group or other write access to sensitive files |

Severity levels represent rule-based security priorities rather than confirmed malicious activity.

## Security Logging

The tool generates two types of security logs:

- `security.log`: Human-readable security events.
- `security_events.jsonl`: Structured, machine-readable security events.

Example JSON event:

```json
{
    "schema_version": 1,
    "timestamp": "2026-12-30T22:30:15.000Z",
    "source": "file-integrity-monitor",
    "event_type": "MODIFIED",
    "severity": "MEDIUM",
    "path": "/example/test_files/example.txt",
    "details": ["Content"]
}
```

Structured logs are designed to support future integration with security monitoring and SIEM tools.

## Exit Codes

| Code | Meaning |
|---|---|
| 0 | Successful operation or no changes detected |
| 1 | File integrity changes detected |
| 2 | Operational or configuration error |
| 3 | Baseline authentication failure |

## Testing and Continuous Integration

Run the automated test suite:

```bash
python3 -m unittest discover -s tests -v
```

The project includes more than 80 automated tests covering:

- File integrity comparison
- Cryptographic baseline authentication
- Baseline validation and secure storage
- Filesystem metadata collection
- Symbolic links and special files
- Real-time monitoring behavior
- Severity classification
- Command-line argument validation
- Configuration authentication
- Structured security logging

GitHub Actions is configured to run the automated test suite on macOS and Ubuntu using Python 3.13 and 3.15.

### Code Coverage

The local test suite achieved approximately 89% statement coverage during development.

To generate a coverage report:

```bash
python3 -m pip install coverage
python3 -m coverage run --source=. --omit="tests/*,.venv/*" -m unittest discover -s tests -v
python3 -m coverage report -m
```

## Security Considerations and Limitations

- Baseline authentication depends on the protection of the secret HMAC key.
- An attacker with access to both the baseline and secret key could bypass baseline authentication.
- Previously authenticated baselines may be replayed.
- File monitoring identifies changes but does not conclusively determine malicious intent.
- Brief filesystem changes may occur between scans.
- File movements are represented as additions and deletions.
- Filesystem race conditions are reduced but not completely eliminated.
- Security logs are not tamper-proof.
- The tool supports one active monitoring baseline at a time.

This project is intended for cybersecurity education, portfolio demonstration, and authorized monitoring. It is not a replacement for a production-grade endpoint detection and response platform.

## Future Improvements

- Integration with a Security Log Analyzer
- Multiple monitoring profiles
- Remote ## What I Learned

## Author

Preston Sperling

Computer Science student focusing on cybersecurity at Oregon State University.