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

def describe_changes(original, current):
    changes = []

    if original["sha256"] != current["sha256"]:
        changes.append("Content")

    if original["permissions"] != current["permissions"]:
        changes.append("Permissions")

    if original["uid"] != current["uid"]:
        changes.append("Owner")

    if original["gid"] != current["gid"]:
        changes.append("Group")

    return changes