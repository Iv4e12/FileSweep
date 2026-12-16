
import hashlib
import os
import time
from collections import defaultdict
from pathlib import Path


def hash_file(filepath):
    hasher = hashlib.sha256()

    with open(filepath, "rb") as file:
        while chunk := file.read(1024 * 1024):
            hasher.update(chunk)

    return hasher.hexdigest()


def find_duplicates(directory):
    root = Path(directory).expanduser().resolve()

    if not root.is_dir():
        raise ValueError(f"Not a directory: {root}")

    start_time = time.time()

    size_groups = defaultdict(list)
    hash_groups = defaultdict(list)

    errors = 0
    files_checked = 0

    def handle_error(error):
        nonlocal errors
        errors += 1

    print(f"\nSearching for duplicates in: {root}\n")

    # Stage 1: Group files by size
    for current, dirs, files in os.walk(
        root,
        onerror=handle_error
    ):
        for filename in files:
            filepath = Path(current) / filename

            try:
                if filepath.is_symlink():
                    continue

                size = filepath.stat().st_size
                size_groups[size].append(filepath)

            except OSError:
                errors += 1

    # Stage 2: Hash files with matching sizes
    candidates = [
        (size, paths)
        for size, paths in size_groups.items()
        if len(paths) > 1
    ]

    for size, paths in candidates:
        for filepath in paths:
            try:
                file_hash = hash_file(filepath)
                hash_groups[(size, file_hash)].append(filepath)
                files_checked += 1

            except OSError:
                errors += 1

    # Stage 3: Keep groups containing actual duplicates
    duplicate_groups = []

    for (size, file_hash), paths in hash_groups.items():
        if len(paths) > 1:
            duplicate_groups.append({
                "size": size,
                "hash": file_hash,
                "files": paths,
            })

    duplicate_groups.sort(
        key=lambda group: group["size"],
        reverse=True
    )

    potential_savings = sum(
        group["size"] * (len(group["files"]) - 1)
        for group in duplicate_groups
    )

    duration = time.time() - start_time

    return {
        "path": str(root),
        "groups": duplicate_groups,
        "group_count": len(duplicate_groups),
        "duplicate_files": sum(
            len(group["files"]) for group in duplicate_groups
        ),
        "potential_savings": potential_savings,
        "files_checked": files_checked,
        "errors": errors,
        "duration": duration,
    }
