import os
import time
from pathlib import Path


def get_storage_overview(directory):
    root = Path(directory).expanduser().resolve()

    if not root.is_dir():
        raise ValueError(f"Not a directory: {root}")

    folder_sizes = {}
    total_size = 0
    total_files = 0
    errors = 0
    start_time = time.time()

    def handle_error(error):
        nonlocal errors
        errors += 1

    for current, dirs, files in os.walk(root, onerror=handle_error):
        dirs[:] = [
            name for name in dirs
            if not (Path(current) / name).is_symlink()
        ]

        for filename in files:
            filepath = Path(current) / filename

            try:
                if filepath.is_symlink():
                    continue

                size = filepath.stat().st_size
                total_size += size
                total_files += 1

                folder = str(Path(current).relative_to(root))
                folder_sizes[folder] = folder_sizes.get(folder, 0) + size

            except OSError:
                errors += 1

    largest_folders = sorted(
        folder_sizes.items(),
        key=lambda item: item[1],
        reverse=True
    )[:10]

    return {
        "path": str(root),
        "total_size": total_size,
        "total_files": total_files,
        "largest_folders": largest_folders,
        "errors": errors,
        "duration": time.time() - start_time
    }
