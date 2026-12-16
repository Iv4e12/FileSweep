import os
import time
from pathlib import Path

def scan_directory(directory):
  root = Path(directory).expanduser().resolve()

  if not root.is_dir():
     raise ValueError(f"Not a directory: {root}")

  total_size = 0
  file_count = 0
  folder_count = 0
  errors = 0
  largest_files = []

  start_time = time.time()

  print(f"\nScanning: {root}\n")

  def handle_error(error):
    nonlocal errors
    errors += 1

  for current, dirs, files in os.walk(
    root,
    onerror=handle_error
  ):
    folder_count += 1

    for filename in files:
      filepath = Path(current) / filename

      try:
        size = filepath.stat().st_size

        total_size += size
        file_count += 1

        largest_files.append((size, filepath))
        largest_files.sort(
          key=lambda item: item[0],
          reverse=True
        )

        largest_files = largest_files[:10]

      except (PermissionError, OSError):
        errors += 1

  duration = time.time() - start_time

  return {
    "path": str(root),
    "total_size": total_size,
    "file_count": file_count,
    "folder_count": folder_count,
    "errors": errors,
    "duration": duration,
    "largest_files": largest_files,
  }
