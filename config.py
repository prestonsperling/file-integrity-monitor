from pathlib import Path
from fnmatch import fnmatchcase

from baseline import KEY_PATH


def make_scope(directory, exclusions=None):
    original = Path(directory).expanduser()

    if original.is_symlink():
        raise ValueError(
            "Monitoring directory cannot be a symbolic link."
        )

    root = original.resolve()

    if Path.cwd().is_relative_to(root):
        raise ValueError(
            "Choose a directory that does not contain "
            "the project's working directory."
        )

    if KEY_PATH.resolve().is_relative_to(root):
        raise ValueError(
            "Monitoring directory cannot contain the secret key."
        )

    patterns = sorted(set(exclusions or []))

    if any(not pattern.strip() for pattern in patterns):
        raise ValueError("Exclusion patterns cannot be empty.")

    return {
        "directory": str(root),
        "exclusions": patterns
    }


def is_excluded(file_path, root_path, exclusions):
    path = Path(file_path)

    relative = path.relative_to(
        Path(root_path)
    ).as_posix()

    for pattern in exclusions:
        if fnmatchcase(path.name, pattern):
            return True

        if fnmatchcase(relative, pattern):
            return True

    return False