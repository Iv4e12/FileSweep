
import os
import time
import shutil
import subprocess
from pathlib import Path

TEMP_EXTENSIONS = {
    ".tmp", ".temp", ".bak", ".old", ".swp", ".part"
}

TEMP_NAMES = {
    "thumbs.db",
    ".ds_store",
    "desktop.ini"
}

OLD_DAYS = 30
LARGE_FILE_SIZE = 500 * 1024 * 1024


def scan_cleanup(directory):
    root = Path(directory).expanduser().resolve()

    if not root.is_dir():
        raise ValueError(f"Not a directory: {root}")

    results = {
        "path": str(root),
        "empty_folders": [],
        "temporary_files": [],
        "old_files": [],
        "large_files": [],
        "errors": 0,
        "duration": 0
    }

    start_time = time.time()
    current_time = time.time()
    old_threshold = OLD_DAYS * 86400

    def handle_error(error):
        results["errors"] += 1

    for current, dirs, files in os.walk(
        root,
        topdown=False,
        onerror=handle_error
    ):
        current_path = Path(current)

        for folder in dirs:
            folder_path = current_path / folder

            try:
                if folder_path.is_symlink():
                    continue

                if not any(folder_path.iterdir()):
                    results["empty_folders"].append(folder_path)

            except OSError:
                results["errors"] += 1

        for filename in files:
            filepath = current_path / filename

            try:
                if filepath.is_symlink():
                    continue

                stats = filepath.stat()
                size = stats.st_size
                age = current_time - stats.st_mtime

                if (
                    filepath.suffix.lower() in TEMP_EXTENSIONS
                    or filename.lower() in TEMP_NAMES
                ):
                    results["temporary_files"].append(filepath)

                if age > old_threshold:
                    results["old_files"].append({
                        "path": filepath,
                        "days": int(age / 86400),
                        "size": size
                    })

                if size > LARGE_FILE_SIZE:
                    results["large_files"].append({
                        "path": filepath,
                        "size": size
                    })

            except OSError:
                results["errors"] += 1

    results["duration"] = time.time() - start_time

    results["large_files"].sort(
        key=lambda item: item["size"],
        reverse=True
    )

    results["old_files"].sort(
        key=lambda item: item["days"],
        reverse=True
    )

    return results


def move_to_trash(filepath, allowed_root):
    filepath = Path(filepath).resolve()
    allowed_root = Path(allowed_root).resolve()

    if filepath == allowed_root or allowed_root not in filepath.parents:
        raise ValueError("Refusing to move something outside the scanned directory.")

    if filepath.is_symlink():
        raise ValueError("Refusing to move symbolic links.")

    if not filepath.exists():
        raise FileNotFoundError(f"File no longer exists: {filepath}")

    if not filepath.is_file():
        raise ValueError("Only regular files can be moved to Trash.")

    gio = shutil.which("gio")

    if not gio:
        raise RuntimeError("The 'gio' command is unavailable. Nothing was moved.")

    result = subprocess.run(
        [gio, "trash", str(filepath)],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(
            result.stderr.strip() or "Could not move file to Trash."
        )

    return True


def review_cleanup(results):
    candidates = {}

    for filepath in results["temporary_files"]:
        candidates[str(filepath)] = {
            "path": filepath,
            "reason": "Temporary file"
        }

    for item in results["old_files"]:
        candidates.setdefault(str(item["path"]), {
            "path": item["path"],
            "reason": f"Old file ({item['days']} days)"
        })

    for item in results["large_files"]:
        candidates.setdefault(str(item["path"]), {
            "path": item["path"],
            "reason": "Large file"
        })

    candidates = list(candidates.values())

    if not candidates:
        print("No file candidates found.")
        return

    print(f"\nFound {len(candidates)} unique file candidates.")
    print("Nothing will be moved without your confirmation.")

    for index, item in enumerate(candidates, 1):
        filepath = item["path"]

        try:
            size = filepath.stat().st_size
        except OSError:
            print(f"\n[{index}/{len(candidates)}] File unavailable: {filepath}")
            continue

        print("\n" + "-" * 55)
        print(f"[{index}/{len(candidates)}]")
        print(f"File:   {filepath.name}")
        print(f"Path:   {filepath}")
        print(f"Size:   {size:,} bytes")
        print(f"Reason: {item['reason']}")

        while True:
            choice = input("\n[K]eep / [T]rash / [Q]uit: ").strip().lower()

            if choice in ("k", "keep"):
                print("Kept.")
                break

            elif choice in ("t", "trash"):
                try:
                    move_to_trash(filepath, results["path"])
                    print("Moved to Trash.")
                except (OSError, ValueError, RuntimeError) as error:
                    print(f"Could not move file: {error}")

                break

            elif choice in ("q", "quit"):
                print("Review stopped.")
                return

            else:
                print("Invalid choice. Enter K, T, or Q.")

    print("\nCleanup review finished.")
