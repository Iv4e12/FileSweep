
# FileSweep

**A lightweight terminal storage manager for Linux.**

FileSweep helps you understand your storage, find duplicate files, analyze file types, and review files that may be worth removing.

## Features

- **Directory Scanner** — Scan folders and find the largest files.
- **Duplicate Finder** — Find duplicate files using SHA-256 hashing.
- **File Type Analyzer** — See how much space different file types use.
- **Storage Overview** — See storage usage and the largest folders.
- **Cleanup Assistant** — Find temporary, old, large files and empty folders.
- **Interactive Trash Chooser** — Keep files or move selected files to your system Trash.

## Requirements

- Linux
- Python 3
- `gio` (for moving files to Tras)

No external Python packags required.

## Installation

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd FileSweep
```

Run FileSweep:

```bash
python3 main.py --help
```

## Usage

### Scan a directory

```bash
python3 main.py scan ~/Downloads
```

### Find duplicate files

```bash
python3 main.py duplicates ~/Downloads
```

### Analyze file types

```bash
python3 main.py analyze ~/
```

### Storage overview

```bash
python3 main.py storage ~/
```

### Cleanup assistant

```bash
python3 main.py cleanup ~/Downloads
```

## Safety

- Files are never permanently deleted by the cleanup chooser.
- Selected files are moved to the system Trash.
- You can keep files or quit the review at any time.
- Symbolic links are skipped.

## Project Structure

```text
FileSweep/
├── main.py
├── README.md
└── filesweep/
    ├── __init__.py
    ├── scanner.py
    ├── duplicates.py
    ├── analyzer.py
    ├── storage.py
    └── cleanup.py

```

## License

MIT License
