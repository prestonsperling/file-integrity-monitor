import hashlib
import os
import stat

def hash_file(file_path):
    sha256 = hashlib.sha256()

    flags = (
        os.O_RDONLY
        | os.O_NOFOLLOW
        | os.O_NONBLOCK
    )

    fd = os.open(file_path, flags)

    with os.fdopen(fd, "rb") as file:
        file_info = os.fstat(file.fileno())
        
        if not stat.S_ISREG(file_info.st_mode):
            raise OSError(
                f"Not a regular file: {file_path}"
            )
        
        while True:
            data = file.read(4096)

            if not data:
                break

            sha256.update(data)

    return sha256.hexdigest()