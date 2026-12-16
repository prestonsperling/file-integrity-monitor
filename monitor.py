def compare_files(baseline, current):
    added = []
    modified = []
    deleted = []
    unchanged = []

    for file_path in current:
        if file_path not in baseline:
            added.append(file_path)

        elif current[file_path] != baseline[file_path]:
            modified.append(file_path)

        else:
            unchanged.append(file_path)

    for file_path in baseline:
        if file_path not in current:
            deleted.append(file_path)

    return added, modified, deleted, unchanged