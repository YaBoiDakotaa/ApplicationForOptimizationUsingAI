#!/usr/bin/env python3
"""PC Optimizer: local utility for basic, safe optimization tasks."""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import sys
import tempfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable


@dataclass
class CleanupResult:
    removed_files: int
    removed_dirs: int
    freed_bytes: int


def bytes_to_human(num_bytes: int) -> str:
    units = ["B", "KB", "MB", "GB", "TB"]
    value = float(num_bytes)
    for unit in units:
        if value < 1024.0 or unit == units[-1]:
            return f"{value:.2f} {unit}"
        value /= 1024.0
    return f"{num_bytes} B"


def directory_size(path: Path) -> int:
    total = 0
    for root, _, files in os.walk(path, onerror=lambda _: None):
        for name in files:
            fp = Path(root) / name
            try:
                if not fp.is_symlink():
                    total += fp.stat().st_size
            except (FileNotFoundError, PermissionError, OSError):
                continue
    return total


def cleanup_directory(path: Path) -> CleanupResult:
    removed_files = 0
    removed_dirs = 0
    freed = 0

    if not path.exists() or not path.is_dir():
        return CleanupResult(0, 0, 0)

    for entry in list(path.iterdir()):
        try:
            if entry.is_file() or entry.is_symlink():
                try:
                    freed += entry.stat().st_size
                except (FileNotFoundError, PermissionError, OSError):
                    pass
                entry.unlink(missing_ok=True)
                removed_files += 1
            elif entry.is_dir():
                size = directory_size(entry)
                shutil.rmtree(entry, ignore_errors=True)
                if not entry.exists():
                    freed += size
                    removed_dirs += 1
        except PermissionError:
            continue

    return CleanupResult(removed_files, removed_dirs, freed)


def get_cleanup_targets() -> list[Path]:
    system = platform.system().lower()
    targets: list[Path] = [Path(tempfile.gettempdir())]

    home = Path.home()
    if "windows" in system:
        local_temp = os.environ.get("LOCALAPPDATA")
        if local_temp:
            targets.append(Path(local_temp) / "Temp")
        prefetch = Path("C:/Windows/Prefetch")
        targets.append(prefetch)
    else:
        targets.extend([
            home / ".cache",
            home / ".local" / "share" / "Trash" / "files",
        ])

    # Preserve order while deduplicating
    seen = set()
    unique_targets = []
    for target in targets:
        if target not in seen:
            unique_targets.append(target)
            seen.add(target)
    return unique_targets


def run_cleanup(dry_run: bool = False) -> CleanupResult:
    total = CleanupResult(0, 0, 0)
    for target in get_cleanup_targets():
        if dry_run:
            size = directory_size(target) if target.exists() else 0
            print(f"[DRY RUN] {target} -> potential cleanup: {bytes_to_human(size)}")
            continue

        result = cleanup_directory(target)
        print(
            f"[CLEANUP] {target} -> files: {result.removed_files}, "
            f"dirs: {result.removed_dirs}, freed: {bytes_to_human(result.freed_bytes)}"
        )
        total.removed_files += result.removed_files
        total.removed_dirs += result.removed_dirs
        total.freed_bytes += result.freed_bytes
    return total


def print_system_report() -> None:
    print("=== SYSTEM REPORT ===")
    print(f"Generated: {datetime.now().isoformat(timespec='seconds')}")
    print(f"OS: {platform.platform()}")
    print(f"CPU Cores (logical): {os.cpu_count()}")

    total, used, free = shutil.disk_usage(Path.home().anchor or "/")
    print("Disk Usage:")
    print(f"  Total: {bytes_to_human(total)}")
    print(f"  Used : {bytes_to_human(used)}")
    print(f"  Free : {bytes_to_human(free)}")

    try:
        import psutil  # type: ignore

        mem = psutil.virtual_memory()
        print("Memory:")
        print(f"  Total: {bytes_to_human(mem.total)}")
        print(f"  Used : {bytes_to_human(mem.used)} ({mem.percent}%)")

        top = sorted(psutil.process_iter(["pid", "name", "memory_info"]), key=lambda p: p.info.get("memory_info", [0])[0] if p.info.get("memory_info") else 0, reverse=True)
        print("Top 5 memory-heavy processes:")
        for proc in top[:5]:
            mem_info = proc.info.get("memory_info")
            rss = mem_info.rss if mem_info else 0
            print(f"  PID {proc.info.get('pid'):>6} | {proc.info.get('name','unknown'):<25} | {bytes_to_human(rss)}")
    except Exception:
        print("Install optional dependency 'psutil' for memory/process details: pip install psutil")


def print_tips() -> None:
    print("=== PERFORMANCE TIPS ===")
    tips: Iterable[str] = [
        "Disable unnecessary startup apps.",
        "Keep at least 15-20% of your system drive free.",
        "Use Balanced/High Performance power plan for intensive tasks.",
        "Update GPU/Chipset drivers from your hardware vendor.",
        "Remove unused apps and browser extensions.",
        "Keep OS and security updates current.",
    ]
    for idx, tip in enumerate(tips, start=1):
        print(f"{idx}. {tip}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Local PC optimization helper")
    sub = parser.add_subparsers(dest="command")

    c = sub.add_parser("cleanup", help="Clean temporary/cache files")
    c.add_argument("--dry-run", action="store_true", help="Show potential cleanup only")

    sub.add_parser("report", help="Show system utilization snapshot")
    sub.add_parser("tips", help="Show manual performance recommendations")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "cleanup":
        result = run_cleanup(dry_run=args.dry_run)
        if not args.dry_run:
            print("=== CLEANUP SUMMARY ===")
            print(f"Removed files: {result.removed_files}")
            print(f"Removed dirs : {result.removed_dirs}")
            print(f"Freed space  : {bytes_to_human(result.freed_bytes)}")
        return 0

    if args.command == "report":
        print_system_report()
        return 0

    if args.command == "tips":
        print_tips()
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
