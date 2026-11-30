#!/usr/bin/env python3
"""Assemble the allowlisted TMRDS offline research workstation on any build OS.

The assembler copies only named application files and named data directories.
It rejects symlinks, special files, source/output overlap, and overwrite of an
existing non-empty destination. It does not install dependencies or sign output.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys

FILE_MAP: tuple[tuple[str, str], ...] = (
    ("engines/__init__.py", "engines/__init__.py"),
    ("engines/evidence_ledger.py", "engines/evidence_ledger.py"),
    ("engines/evidence_ledger_backup.py", "engines/evidence_ledger_backup.py"),
    ("engines/offline_workstation_adapters.py", "engines/offline_workstation_adapters.py"),
    ("engines/cube_grover_research.py", "engines/cube_grover_research.py"),
    ("engines/qrce_research_formats.py", "engines/qrce_research_formats.py"),
    ("engines/offline_specialist_swarm.py", "engines/offline_specialist_swarm.py"),
    ("scripts/qrce_offline_workstation.py", "scripts/qrce_offline_workstation.py"),
    ("scripts/evidence_ledger_recovery.py", "scripts/evidence_ledger_recovery.py"),
    ("docs/EVIDENCE_LEDGER_FORMAT.md", "EVIDENCE-LEDGER-FORMAT.md"),
    ("scripts/qrce_wheelhouse.py", "scripts/qrce_wheelhouse.py"),
    ("scripts/distribution_signing.py", "scripts/distribution_signing.py"),
    ("scripts/verify_offline_install.py", "scripts/verify_offline_install.py"),
    ("scripts/generate_offline_sbom.py", "scripts/generate_offline_sbom.py"),
    ("scripts/qrce_swarm_local.py", "scripts/qrce_swarm_local.py"),
    ("scripts/run_offline_swarm.py", "scripts/run_offline_swarm.py"),
    ("docs/integrations/offline-specialist-swarm-20261123.md", "OFFLINE-SWARM-LITE.md"),
    ("deploy/offline/requirements.txt", "deploy/offline/requirements.txt"),
    ("docs/operations/portable-offline-workstation.md", "README.md"),
)
DIRECTORY_MAP: tuple[tuple[str, str], ...] = (
    ("offline/swarm", "offline/swarm"),
    ("deploy/offline/swarm", "deploy/offline/swarm"),
    ("wheelhouse", "wheelhouse"),
)


def _inside(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def _validate_relative(value: str) -> PurePosixPath:
    rel = PurePosixPath(value)
    if rel.is_absolute() or not rel.parts or any(part in {"", ".", ".."} for part in rel.parts):
        raise ValueError("Package paths must be non-empty relative paths without traversal")
    return rel


def _source_path(root: Path, relative: str) -> Path:
    rel = _validate_relative(relative)
    candidate = root.joinpath(*rel.parts)
    current = candidate
    while current != root:
        if current.is_symlink():
            raise ValueError("Symlinked package source is not permitted")
        current = current.parent
    if not candidate.exists():
        raise ValueError("Required package source is missing")
    resolved = candidate.resolve(strict=True)
    if not _inside(resolved, root):
        raise ValueError("Package source escapes repository root")
    return candidate


def _regular_files(source: Path) -> list[Path]:
    if source.is_symlink():
        raise ValueError("Symlinked package source is not permitted")
    if source.is_file():
        if not stat.S_ISREG(source.stat(follow_symlinks=False).st_mode):
            raise ValueError("Package source must be a regular file")
        return [source]
    if not source.is_dir():
        raise ValueError("Package source must be a file or directory")

    found: list[Path] = []
    for current, directories, filenames in os.walk(source, topdown=True, followlinks=False):
        base = Path(current)
        for name in directories:
            child = base / name
            if child.is_symlink() or not child.is_dir():
                raise ValueError("Symlinked or special package directory is not permitted")
        for name in filenames:
            child = base / name
            if child.is_symlink() or not stat.S_ISREG(child.stat(follow_symlinks=False).st_mode):
                raise ValueError("Symlinked or special package file is not permitted")
            found.append(child)
    return sorted(found, key=lambda item: item.relative_to(source).as_posix())


def validate_target(target: str) -> None:
    """Prevent a wheelhouse from being labeled for a different build host."""
    machine = platform.machine().casefold()
    is_x64 = machine in {"x86_64", "amd64"}
    expected_platform = {"win-x64": "win32", "linux-x64": "linux"}.get(target)
    if expected_platform is None or sys.platform != expected_platform or not is_x64:
        raise ValueError("Distribution target does not match the current x86_64 build host")


def assemble_distribution(repo_root: Path, output_dir: Path) -> dict[str, object]:
    """Copy the fixed offline workstation allowlist to a fresh output directory."""
    root = repo_root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Repository root must be a directory")
    raw_output = output_dir if output_dir.is_absolute() else root / output_dir
    current = raw_output
    while current != current.parent:
        if current.is_symlink():
            raise ValueError("Symlinked package output path is not permitted")
        current = current.parent
    output = raw_output.resolve(strict=False)
    if output == root or not _inside(output, root):
        raise ValueError("Package output must be a child of repository root")

    sources = [(_source_path(root, src), _validate_relative(dst)) for src, dst in FILE_MAP]
    sources.extend((_source_path(root, src), _validate_relative(dst)) for src, dst in DIRECTORY_MAP)

    for source, _ in sources:
        source_resolved = source.resolve(strict=True)
        if output == source_resolved or _inside(output, source_resolved) or _inside(source_resolved, output):
            raise ValueError("Package output must not overlap an allowlisted source")

    if output.exists():
        if output.is_symlink() or not output.is_dir():
            raise ValueError("Package output must be a real directory")
        if any(output.iterdir()):
            raise ValueError("Package output must be new or empty")
    output.mkdir(parents=True, exist_ok=True)

    copied: list[str] = []
    for source, destination in sources:
        target = output.joinpath(*destination.parts)
        if source.is_file():
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                raise ValueError("Package destination collision")
            shutil.copy2(source, target)
            copied.append(destination.as_posix())
            continue

        for item in _regular_files(source):
            relative = item.relative_to(source)
            target_file = target / relative
            target_file.parent.mkdir(parents=True, exist_ok=True)
            if target_file.exists():
                raise ValueError("Package destination collision")
            shutil.copy2(item, target_file)
            copied.append((destination / PurePosixPath(relative.as_posix())).as_posix())

    copied.sort()
    if not copied:
        raise ValueError("Refusing to assemble an empty package")
    return {"status": "assembled_unsigned_package", "file_count": len(copied), "files": copied}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--target", choices=("win-x64", "linux-x64"), required=True)
    args = parser.parse_args(argv)
    try:
        validate_target(args.target)
        result = assemble_distribution(args.repo_root, args.output)
        result["target"] = args.target
        print(json.dumps(result, sort_keys=True, indent=2))
        return 0
    except (OSError, ValueError) as error:
        print("Offline package assembly refused: " + str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
