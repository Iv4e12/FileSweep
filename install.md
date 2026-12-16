
# Installing FileSweep

## Requirements

- Linux
- Python 3
- Git
- `gio` (for the Trash feature)

No external Python packages are required.

## 1. Clone the repository

```bash
git clone (https://github.com/Iv4e12/FileSweep)
```

## 2. Enter the project directory

```bash
cd FileSweep
```

## 3. Check Python

```bash
python3 --version
```

## 4. Run FileSweep

```bash
python3 main.py --help
```

## 5. Optional: Check the installation

```bash
python3 -m py_compile main.py filesweep/*.py
```

If the command finishes without errors, the Python files compile successfully.

## Troubleshooting

### Python is not installed

Install Python 3 using your Linux distribution's package manager.

### The Trash feature does not work

Make sure `gio` is installed and available in your PATH.

### Permission errors

Some directories require additiona
l permissions to scan.
