import os
import stat
from hashing import hash_file
from config import is_excluded


def scan_directory(folder_path, exclusions=()):
    root_info = os.lstat(folder_path)

    if not stat.S_ISDIR(root_info.st_mode):
        raise NotADirectoryError(
            f"Invalid directory: {folder_path}"
        )
    
    file_hashes = {}

    def handle_error(error):
        raise error
    
    for root, folders, files in os.walk(
        folder_path, 
        onerror=handle_error,
        followlinks=False
    ):
        for folder in folders[:]:
            folder_name = os.path.join(root, folder)
            
            if is_excluded(folder_name, folder_path, exclusions):
                folders.remove(folder)
                continue

            folder_info = os.lstat(folder_name)

            if not stat.S_ISDIR(folder_info.st_mode):
                print(f"Skipping directory link: {folder_name}")
                folders.remove(folder)
        
        for filename in files:
            file_path = os.path.join(root, filename)

            if is_excluded(file_path, folder_path, exclusions):
                continue

            try:
                file_info = os.lstat(file_path)
                
                if stat.S_ISLNK(file_info.st_mode):
                    print(f"Skipping symbolic link: {file_path}")
                    continue

                if not stat.S_ISREG(file_info.st_mode):
                    print(f"Skipping special file: {file_path}")
                    continue

                file_hashes[file_path] = hash_file(
                    file_path,
                    include_metadata=True)

            except OSError as error:
                raise OSError(
                    f"Could not scan {file_path}: {error}"
                ) from error
            
    return file_hashes
