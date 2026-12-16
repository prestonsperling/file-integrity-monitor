import os
from hashing import hash_file


def scan_directory(folder_path):
    if not os.path.isdir(folder_path):
        raise FileNotFoundError(
            f"Directory not found: {folder_path}"
        )
    file_hashes = {}

    def handle_error(error):
        raise error
    
    for root, folder, files in os.walk(
        folder_path, onerror=handle_error
    ):
        for filename in files:
            file_path = os.path.join(root, filename)

            try:
                file_hashes[file_path] = hash_file(file_path)
            except OSError as error:
                raise OSError(
                    f"Could not scan {file_path}: {error}"
                ) from error
            
    return file_hashes
