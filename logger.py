import logging


logging.basicConfig(
    filename="security.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

def log_changes(added, modified, deleted):
    for file_path in added:
        logging.warning(f"ADDED: {file_path}")

    for file_path in modified:
        logging.warning(f"MODIFIED: {file_path}")

    for file_path in deleted:
        logging.warning(f"DELETED: {file_path}")