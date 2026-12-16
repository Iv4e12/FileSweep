import os
import time
from pathlib import Path
from collections import defaultdict


FILE_TYPES = {
  "Images": {
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".svg", ".ico", ".tiff", ".heic"
  },
  "Videos": {
    ".mp4", ".mkv", ".avi", ".mov", ".webm", ".flv", ".wmv", ".m4v"
  },
  "Audio": {
    ".mp3", ".wav", ".ogg", ".flac", ".aac", ".m4a", ".wma", ".opus"
  },
  "Documents": {
    ".pdf", ".doc", ".docx", ".txt", ".odt", ".rtf", ".xls", ".xlsx", ".ppt", ".pptx", ".csv"
  },
  "Archives": {
    ".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz", ".iso"
  },
  "Executables": {
    ".exe", ".msi", ".appimage", ".deb", ".rpm", ".bin", ".sh"
  },
  "Code": {
    ".py", ".js", ".html", ".css", ".cpp", ".c", ".h", ".java", ".rs", ".go", ".json", ".xml", ".yaml", ".yml", ".toml"
  }
}

def analyze_directory(directory):
  root = Path(directory).expanduser().resolve()

  if not root.is_dir():
     raise ValueError(f"Not a directory: {root}")

  results = defaultdict(lambda: {"size": 0, "count": 0})
  errors = 0
  total_size = 0
  total_files = 0

  start_time = time.time()

  def handle_error(error):
    nonlocal errors
    errors += 1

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
        extension = filepath.suffix.lower()

        category = "Other"

        for name, extensions in FILE_TYPES.items():
          if extension in extensions:
             category = name
             break

        results[category]["size"] += size
        results[category]["count"] += 1

        total_size += size
        total_files += 1
      
      except OSError:
        errors +=1

  return {
    "path": str(root),
    "categories": dict(results),
    "total_size": total_size,
    "total_files": total_files,
    "errors": errors,
    "duration": time.time() - start_time
  } 
