import argparse
import sys

from filesweep.scanner import scan_directory
from filesweep.duplicates import find_duplicates
from filesweep.analyzer import analyze_directory
from filesweep.storage import get_storage_overview
from filesweep.cleanup import scan_cleanup, review_cleanup

PURPLE = "\033[95m"
CYAN = "\033[96m"
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
RESET = "\033[0m"
BOLD = "\033[1m"


def banner():
    print(rf"""
{PURPLE}{BOLD}
  _____ _ _      ____
 |  ___(_) | ___/ ___|_      _____  ___ _ __
 | |_  | | |/ _ \___ \ \ /\ / / _ \/ _ \ '_ \
 |  _| | | |  __/___) \ V  V /  __/  __/ |_) |
 |_|   |_|\___/____/ \_/\_/ \___|\___| .__/
                                       |_|
{RESET}{CYAN}  Lightweight terminal storage manager{RESET}
""")


def format_size(size):
    units = ["B", "KB", "MB", "GB", "TB"]
    for unit in units:
        if size < 1024 or unit == "TB":
            return f"{size:.2f} {unit}"
        size /= 1024


def display_results(results):
    print(f"\n{BOLD}SCAN RESULTS{RESET}")
    print("-" * 45)
    print(f"Directory:  {results['path']}")
    print(f"Total size: {GREEN}{format_size(results['total_size'])}{RESET}")
    print(f"Files:      {results['file_count']}")
    print(f"Folders:    {results['folder_count']}")
    print(f"Errors:     {RED}{results['errors']}{RESET}")
    print(f"Duration:   {results['duration']:.2f} seconds")
    print(f"\n{BOLD}10 LARGEST FILES{RESET}")
    print("-" * 45)

    if not results["largest_files"]:
        print("No files found.")
    else:
        for size, filepath in results["largest_files"]:
            print(f"{format_size(size):>12}  {filepath}")


def display_duplicates(results):
    print(f"\n{BOLD}DUPLICATE REPORT{RESET}")
    print("-" * 45)
    print(f"Directory:          {results['path']}")
    print(f"Duplicate groups:   {results['group_count']}")
    print(f"Duplicate files:    {results['duplicate_files']}")
    print(f"Potential savings:  {GREEN}{format_size(results['potential_savings'])}{RESET}")
    print(f"Files hashed:       {results['files_checked']}")
    print(f"Errors:             {RED}{results['errors']}{RESET}")
    print(f"Duration:           {results['duration']:.2f} seconds")
    print(f"\n{BOLD}DUPLICATE GROUPS{RESET}")
    print("-" * 45)

    if not results["groups"]:
        print("No duplicates found.")
        return

    for index, group in enumerate(results["groups"], 1):
        print(f"\n{YELLOW}Group {index}{RESET}")
        print(f"Size: {format_size(group['size'])}")

        for filepath in group["files"]:
            print(f"  {filepath}")


def display_analysis(results):
    print(f"\n{BOLD}FILE TYPE ANALYSIS{RESET}")
    print("-" * 55)
    print(f"Directory: {results['path']}\n")

    for category, data in sorted(
        results["categories"].items(),
        key=lambda item: item[1]["size"],
        reverse=True
    ):
        print(
            f"{category:<15} "
            f"{format_size(data['size']):>12} "
            f"{data['count']:>8} files"
        )

    print("-" * 55)
    print(f"TOTAL: {format_size(results['total_size'])}")
    print(f"Files: {results['total_files']}")
    print(f"Errors: {results['errors']}")
    print(f"Duration: {results['duration']:.2f} seconds")


def display_storage(results):
    print(f"\n{BOLD}STORAGE OVERVIEW{RESET}")
    print("-" * 55)
    print(f"Directory: {results['path']}")
    print(f"Total size: {GREEN}{format_size(results['total_size'])}{RESET}")
    print(f"Total files: {results['total_files']}")
    print(f"Errors: {RED}{results['errors']}{RESET}")
    print(f"Duration: {results['duration']:.2f} seconds")

    print(f"\n{BOLD}10 LARGEST FOLDERS{RESET}")
    print("-" * 55)

    if not results["largest_folders"]:
        print("No folders found.")
    else:
        for folder, size in results["largest_folders"]:
            print(f"{format_size(size):>12}  {folder}")


def display_cleanup(results):
    print(f"\n{BOLD}CLEANUP ASSISTANT{RESET}")
    print("=" * 55)
    print(f"Directory: {results['path']}")

    print(f"\n{YELLOW}EMPTY FOLDERS ({len(results['empty_folders'])}){RESET}")
    print("-" * 55)

    if results["empty_folders"]:
        for folder in results["empty_folders"]:
            print(f"  {folder}")
    else:
        print("  None found.")

    print(f"\n{YELLOW}TEMPORARY FILES ({len(results['temporary_files'])}){RESET}")
    print("-" * 55)

    if results["temporary_files"]:
        for filepath in results["temporary_files"]:
            print(f"  {filepath}")
    else:
        print("  None found.")

    print(f"\n{YELLOW}OLD FILES ({len(results['old_files'])}){RESET}")
    print("-" * 55)

    if results["old_files"]:
        for item in results["old_files"][:20]:
            print(
                f"  {item['days']} days old | "
                f"{format_size(item['size']):>10} | "
                f"{item['path']}"
            )

        if len(results["old_files"]) > 20:
            print(f"  ...and {len(results['old_files']) - 20} more.")
    else:
        print("  None found.")

    print(f"\n{YELLOW}LARGE FILES ({len(results['large_files'])}){RESET}")
    print("-" * 55)

    if results["large_files"]:
        for item in results["large_files"][:20]:
            print(
                f"  {format_size(item['size']):>10} | "
                f"{item['path']}"
            )

        if len(results["large_files"]) > 20:
            print(f"  ...and {len(results['large_files']) - 20} more.")
    else:
        print("  None found.")

    print("\n" + "=" * 55)
    print(f"Errors: {results['errors']}")
    print(f"Duration: {results['duration']:.2f} seconds")
    print(f"{GREEN}Nothing was deleted or moved.{RESET}")


def main():
    parser = argparse.ArgumentParser(
        description="FileSweep - Terminal storage manager"
    )
    subparsers = parser.add_subparsers(dest="command")

    scan_parser = subparsers.add_parser("scan", help="Scan a directory")
    scan_parser.add_argument("path", nargs="?", default="~")

    duplicate_parser = subparsers.add_parser(
        "duplicates", help="Find duplicate files"
    )
    duplicate_parser.add_argument("path", nargs="?", default="~")

    analyze_parser = subparsers.add_parser(
        "analyze", help="Analyze file types"
    )
    analyze_parser.add_argument("path", nargs="?", default="~")

    storage_parser = subparsers.add_parser(
        "storage", help="Show storage overview"
    )
    storage_parser.add_argument("path", nargs="?", default="~")

    cleanup_parser = subparsers.add_parser(
        "cleanup", help="Find files that may need cleanup"
    )
    cleanup_parser.add_argument("path", nargs="?", default="~")

    args = parser.parse_args()
    banner()

    try:
        if args.command == "scan":
            results = scan_directory(args.path)
            display_results(results)

        elif args.command == "duplicates":
            results = find_duplicates(args.path)
            display_duplicates(results)

        elif args.command == "analyze":
            results = analyze_directory(args.path)
            display_analysis(results)

        elif args.command == "storage":
            results = get_storage_overview(args.path)
            display_storage(results)

        elif args.command == "cleanup":
            results = scan_cleanup(args.path)
            display_cleanup(results)
            review_cleanup(results)

        else:
            parser.print_help()

    except (ValueError, OSError) as error:
        print(f"{RED}[ERROR]{RESET} {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()

