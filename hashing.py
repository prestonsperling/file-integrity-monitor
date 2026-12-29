import hashlib
import os
import stat


def file_state(info):
    return (
        info.st_dev,
        info.st_ino,
        info.st_mode,
        info.st_uid,
        info.st_gid,
        info.st_size,
        info.st_mtime_ns,
        info.st_ctime_ns
    )


def hash_file(file_path, include_metadata=False):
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

        final_info = os.fstat(file.fileno())

        if file_state(file_info) != file_state(final_info):
            raise OSError(
                f"File changed during scanning: {file_path}"
            )
    
    file_hash = sha256.hexdigest()

    if include_metadata:
        return {
            "sha256": file_hash,
            "permissions": format(
                stat.S_IMODE(file_info.st_mode), "04o"
            ),
            "uid": file_info.st_uid,
            "gid": file_info.st_gid
        }
    
    return file_hash
