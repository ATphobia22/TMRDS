#!/usr/bin/env python3
"""Create and verify reproducible Ed25519-signed TMRDS distribution manifests.

The private signing key is supplied by an operator and must never enter the
repository, CI, the package directory, or a patient-data workflow. Verification
requires an independently pinned SHA-256 fingerprint for the trusted public key.
The inventory manifest is not a signature until the separate sign operation.
"""
from __future__ import annotations

from contextlib import contextmanager
import argparse
import base64
import hashlib
import hmac
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
from typing import Any, Iterator

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

MANIFEST_NAME = "DISTRIBUTION-MANIFEST.json"
SIGNATURE_NAME = "DISTRIBUTION-MANIFEST.sig.json"
MANIFEST_SCHEMA = "tmrds.distribution-manifest.v1"
SIGNATURE_SCHEMA = "tmrds.ed25519-signature.v1"
_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_SOURCE_COMMIT = re.compile(r"[0-9a-f]{40}\Z")
_LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9.+_-]{0,63}\Z")
MAX_FILES = 10_000
MAX_FILE_BYTES = 2 * 1024 * 1024 * 1024
MAX_TOTAL_BYTES = 8 * 1024 * 1024 * 1024
MAX_MANIFEST_BYTES = 16 * 1024 * 1024
MAX_KEY_BYTES = 16 * 1024
_HAS_DIRFD_OPEN = os.open in os.supports_dir_fd
_HAS_DIRFD_STAT = os.stat in os.supports_dir_fd


class DistributionError(ValueError):
    """Raised when a package, manifest, key or signature is unsafe or invalid."""


def _safe_root(value: Path) -> Path:
    root = Path(value)
    if root.is_symlink() or not root.is_dir():
        raise DistributionError("package root must be an existing, non-symlink directory")
    try:
        return root.resolve(strict=True)
    except OSError as exc:
        raise DistributionError("package root cannot be resolved") from exc


def _same_file_identity(left: os.stat_result, right: os.stat_result) -> bool:
    """Compare stable filesystem identity without mutable timestamps or sizes."""
    return (
        left.st_dev == right.st_dev
        and left.st_ino == right.st_ino
        and stat.S_IFMT(left.st_mode) == stat.S_IFMT(right.st_mode)
    )


def _same_directory_identity(left: os.stat_result, right: os.stat_result) -> bool:
    return stat.S_ISDIR(left.st_mode) and stat.S_ISDIR(right.st_mode) and _same_file_identity(left, right)


def _open_directory_chain(path: Path) -> int:
    """Open an absolute POSIX directory path one no-follow component at a time."""
    if (
        os.name != "posix"
        or not path.is_absolute()
        or not _HAS_DIRFD_OPEN
        or not _HAS_DIRFD_STAT
        or not hasattr(os, "O_NOFOLLOW")
        or not hasattr(os, "O_DIRECTORY")
    ):
        raise DistributionError("descriptor-relative no-follow package-root access is unavailable")

    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    descriptor = -1
    try:
        descriptor = os.open(os.sep, flags)
        for component in path.parts[1:]:
            if component in {"", ".", ".."}:
                raise DistributionError("package root contains a non-canonical path component")
            child = os.open(component, flags, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        return descriptor
    except DistributionError:
        if descriptor >= 0:
            os.close(descriptor)
        raise
    except OSError as exc:
        if descriptor >= 0:
            os.close(descriptor)
        raise DistributionError("package root path is not a stable no-follow directory chain") from exc


def _open_package_root(value: Path) -> tuple[Path, int]:
    """Pin the package directory itself, not merely its pathname."""
    absolute = Path(os.path.abspath(os.fspath(value)))
    if absolute == absolute.parent:
        raise DistributionError("filesystem root cannot be used as a distribution package")
    try:
        parent = absolute.parent.resolve(strict=True)
    except OSError as exc:
        raise DistributionError("package root parent cannot be resolved") from exc

    parent_fd = _open_directory_chain(parent)
    root_fd = -1
    try:
        try:
            before = os.stat(absolute.name, dir_fd=parent_fd, follow_symlinks=False)
        except OSError as exc:
            raise DistributionError("package root is missing or unsafe") from exc
        if stat.S_ISLNK(before.st_mode) or not stat.S_ISDIR(before.st_mode):
            raise DistributionError("package root must be a non-link directory")

        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
        try:
            root_fd = os.open(absolute.name, flags, dir_fd=parent_fd)
        except OSError as exc:
            raise DistributionError("package root could not be opened without following links") from exc
        opened = os.fstat(root_fd)
        if not _same_directory_identity(before, opened):
            raise DistributionError("package root changed between metadata inspection and open")
        return parent / absolute.name, root_fd
    except Exception:
        if root_fd >= 0:
            os.close(root_fd)
        raise
    finally:
        os.close(parent_fd)


def _assert_package_root_path(root: Path, root_fd: int) -> None:
    """Reject a package path that no longer names the pinned directory handle."""
    current_fd = _open_directory_chain(root)
    try:
        if not _same_directory_identity(os.fstat(root_fd), os.fstat(current_fd)):
            raise DistributionError("package root directory path changed during operation")
    finally:
        os.close(current_fd)


@contextmanager
def _package_root(value: Path) -> Iterator[tuple[Path, int | None]]:
    """Keep package operations anchored to one directory identity where supported."""
    if os.name == "posix":
        root, root_fd = _open_package_root(value)
        try:
            yield root, root_fd
        finally:
            try:
                _assert_package_root_path(root, root_fd)
            finally:
                os.close(root_fd)
        return

    root = _safe_root(value)
    try:
        before = root.lstat()
    except OSError as exc:
        raise DistributionError("package root is missing or unsafe") from exc
    if not stat.S_ISDIR(before.st_mode) or _is_reparse_point(before):
        raise DistributionError("package root must be a non-reparse directory")
    try:
        yield root, None
    finally:
        try:
            after = root.lstat()
        except OSError as exc:
            raise DistributionError("package root path changed during operation") from exc
        if not _same_directory_identity(before, after):
            raise DistributionError("package root directory path changed during operation")


def _entry_exists(root: Path, name: str, root_fd: int | None) -> bool:
    if root_fd is not None:
        try:
            os.stat(name, dir_fd=root_fd, follow_symlinks=False)
            return True
        except FileNotFoundError:
            return False
        except OSError as exc:
            raise DistributionError("package metadata path could not be inspected safely") from exc
    path = root / name
    return path.exists() or path.is_symlink()


def _safe_relative(value: Any) -> str:
    if not isinstance(value, str) or not value or "\\" in value or "\x00" in value or ":" in value:
        raise DistributionError("manifest contains an unsafe relative path")
    if value.startswith("/") or PurePosixPath(value).is_absolute():
        raise DistributionError("manifest contains an absolute path")
    parts = value.split("/")
    if any(part in {"", ".", ".."} for part in parts):
        raise DistributionError("manifest contains a path traversal segment")
    if PurePosixPath(value).as_posix() != value:
        raise DistributionError("manifest path is not canonical")
    return value


def _canonical_json(value: dict[str, Any]) -> bytes:
    try:
        return json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise DistributionError("manifest is not canonical JSON data") from exc


def _same_file_state(left: os.stat_result, right: os.stat_result) -> bool:
    """Compare identity and mutation-sensitive metadata for one opened file."""
    fields = (
        "st_dev", "st_ino", "st_mode", "st_nlink", "st_size",
        "st_mtime_ns", "st_ctime_ns",
    )
    return all(getattr(left, field, None) == getattr(right, field, None) for field in fields)


def _hash_open_file(fd: int, expected: os.stat_result, relative: str) -> tuple[str, int]:
    """Hash an already-open descriptor and reject identity or metadata changes."""
    opened = os.fstat(fd)
    if not stat.S_ISREG(opened.st_mode):
        raise DistributionError("package contains a non-regular filesystem entry")
    if opened.st_nlink != 1:
        raise DistributionError("package contains a hard link")
    if not _same_file_state(expected, opened):
        raise DistributionError("package file changed between metadata inspection and open")
    if opened.st_size < 0 or opened.st_size > MAX_FILE_BYTES:
        raise DistributionError("package file exceeds the supported size limit")

    digest = hashlib.sha256()
    total = 0
    while True:
        block = os.read(fd, 1024 * 1024)
        if not block:
            break
        total += len(block)
        if total > MAX_FILE_BYTES:
            raise DistributionError("package file grew beyond the supported size limit")
        digest.update(block)

    after = os.fstat(fd)
    if not _same_file_state(opened, after) or total != opened.st_size:
        raise DistributionError("package file changed while its inventory hash was computed")
    return digest.hexdigest(), total


def _inventory_posix(root: Path, root_fd: int) -> list[dict[str, Any]]:
    """Inventory from a pinned root descriptor; path replacement cannot redirect the walk."""
    if (
        not hasattr(os, "fwalk")
        or not hasattr(os, "O_NOFOLLOW")
        or not _HAS_DIRFD_OPEN
        or not _HAS_DIRFD_STAT
    ):
        raise DistributionError("descriptor-relative no-follow inventory is unavailable")

    files: list[dict[str, Any]] = []
    total = 0
    flags = (
        os.O_RDONLY
        | os.O_NOFOLLOW
        | getattr(os, "O_CLOEXEC", 0)
        | getattr(os, "O_NONBLOCK", 0)
    )

    def fail_walk(error: OSError) -> None:
        raise error

    try:
        for directory, dirnames, filenames, directory_fd in os.fwalk(
            ".", topdown=True, onerror=fail_walk, follow_symlinks=False, dir_fd=root_fd
        ):
            relative_directory = Path(directory).relative_to(Path("."))
            dirnames.sort()
            filenames.sort()

            for name in dirnames:
                try:
                    metadata = os.stat(name, dir_fd=directory_fd, follow_symlinks=False)
                except OSError as exc:
                    raise DistributionError("package directory could not be inspected safely") from exc
                if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISDIR(metadata.st_mode):
                    raise DistributionError("package contains a symlink or non-directory entry")

            for name in filenames:
                relative = (relative_directory / name).as_posix()
                _safe_relative(relative)
                try:
                    metadata = os.stat(name, dir_fd=directory_fd, follow_symlinks=False)
                except OSError as exc:
                    raise DistributionError("package file could not be inspected safely") from exc
                if stat.S_ISLNK(metadata.st_mode):
                    raise DistributionError("package contains a symlink")
                if not stat.S_ISREG(metadata.st_mode):
                    raise DistributionError("package contains a non-regular filesystem entry")
                if metadata.st_nlink != 1:
                    raise DistributionError("package contains a hard link")

                if relative in {MANIFEST_NAME, SIGNATURE_NAME}:
                    continue

                try:
                    descriptor = os.open(name, flags, dir_fd=directory_fd)
                except OSError as exc:
                    raise DistributionError(
                        "package file could not be opened without following links"
                    ) from exc
                try:
                    digest, size = _hash_open_file(descriptor, metadata, relative)
                    current = os.stat(name, dir_fd=directory_fd, follow_symlinks=False)
                    if not _same_file_state(metadata, current):
                        raise DistributionError("package file path changed during inventory")
                finally:
                    os.close(descriptor)

                total += size
                if total > MAX_TOTAL_BYTES:
                    raise DistributionError("package exceeds the supported total size limit")
                files.append({"path": relative, "size_bytes": size, "sha256": digest})
                if len(files) > MAX_FILES:
                    raise DistributionError("package contains too many files")
    except DistributionError:
        raise
    except OSError as exc:
        raise DistributionError("package tree could not be inspected safely") from exc

    _assert_package_root_path(root, root_fd)
    if not files:
        raise DistributionError("package contains no regular files")
    return sorted(files, key=lambda row: row["path"])


def _is_reparse_point(metadata: os.stat_result) -> bool:
    attribute = getattr(metadata, "st_file_attributes", 0)
    reparse_flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x0400)
    return bool(attribute & reparse_flag)


def _inventory_portable(root: Path) -> list[dict[str, Any]]:
    """Best-effort Windows inventory with opened-handle identity checks.

    Windows ACLs and reparse-point policy remain an operator responsibility;
    this function rejects visible reparse points and detects path replacement
    by comparing lstat, opened-handle, and post-read metadata.
    """
    files: list[dict[str, Any]] = []
    total = 0
    paths = sorted(root.rglob("*"), key=lambda item: item.relative_to(root).as_posix())
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOINHERIT", 0)

    for path in paths:
        relative = path.relative_to(root).as_posix()
        _safe_relative(relative)
        try:
            before = path.lstat()
        except OSError as exc:
            raise DistributionError("package path could not be inspected safely") from exc
        if stat.S_ISLNK(before.st_mode) or _is_reparse_point(before):
            raise DistributionError("package contains a symlink or reparse point")
        if stat.S_ISDIR(before.st_mode):
            continue
        if not stat.S_ISREG(before.st_mode):
            raise DistributionError("package contains a non-regular filesystem entry")
        if before.st_nlink != 1:
            raise DistributionError("package contains a hard link")
        if relative in {MANIFEST_NAME, SIGNATURE_NAME}:
            continue

        try:
            descriptor = os.open(path, flags)
        except OSError as exc:
            raise DistributionError("package file could not be opened safely") from exc
        try:
            digest, size = _hash_open_file(descriptor, before, relative)
            after = path.lstat()
            if stat.S_ISLNK(after.st_mode) or _is_reparse_point(after) or not _same_file_state(before, after):
                raise DistributionError("package file path changed during inventory")
        finally:
            os.close(descriptor)

        total += size
        if total > MAX_TOTAL_BYTES:
            raise DistributionError("package exceeds the supported total size limit")
        files.append({"path": relative, "size_bytes": size, "sha256": digest})
        if len(files) > MAX_FILES:
            raise DistributionError("package contains too many files")

    if not files:
        raise DistributionError("package contains no regular files")
    return files


def _inventory(root: Path, root_fd: int | None = None) -> list[dict[str, Any]]:
    if os.name == "posix":
        if root_fd is None:
            raise DistributionError("POSIX package inventory requires a pinned root descriptor")
        return _inventory_posix(root, root_fd)
    return _inventory_portable(root)


def _write_new(
    path: Path, payload: bytes, *, mode: int = 0o644, dir_fd: int | None = None
) -> None:
    if dir_fd is not None:
        if not _HAS_DIRFD_OPEN or not hasattr(os, "O_NOFOLLOW"):
            raise DistributionError("descriptor-relative metadata creation is unavailable")
        flags = (
            os.O_WRONLY
            | os.O_CREAT
            | os.O_EXCL
            | os.O_NOFOLLOW
            | getattr(os, "O_CLOEXEC", 0)
            | getattr(os, "O_BINARY", 0)
        )
        descriptor = -1
        try:
            try:
                descriptor = os.open(path.name, flags, mode, dir_fd=dir_fd)
            except FileExistsError as exc:
                raise DistributionError("output already exists; refusing to overwrite") from exc
            created = os.fstat(descriptor)
            if not stat.S_ISREG(created.st_mode) or created.st_nlink != 1:
                raise DistributionError("new distribution metadata is not a single-link regular file")
            remaining = memoryview(payload)
            while remaining:
                written = os.write(descriptor, remaining)
                if written <= 0:
                    raise OSError("short write while creating distribution metadata")
                remaining = remaining[written:]
            if hasattr(os, "fchmod"):
                os.fchmod(descriptor, mode)
            os.fsync(descriptor)
            after = os.fstat(descriptor)
            entry = os.stat(path.name, dir_fd=dir_fd, follow_symlinks=False)
            if (
                not stat.S_ISREG(entry.st_mode)
                or entry.st_nlink != 1
                or not _same_file_state(after, entry)
            ):
                raise DistributionError("distribution metadata path changed while being written")
        except (OSError, DistributionError) as exc:
            if descriptor >= 0:
                try:
                    opened = os.fstat(descriptor)
                    current = os.stat(path.name, dir_fd=dir_fd, follow_symlinks=False)
                    if _same_file_identity(opened, current):
                        os.unlink(path.name, dir_fd=dir_fd)
                except OSError:
                    pass
            if isinstance(exc, DistributionError):
                raise
            raise DistributionError("unable to write distribution metadata") from exc
        finally:
            if descriptor >= 0:
                os.close(descriptor)
        return

    try:
        with path.open("xb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        if os.name == "posix":
            path.chmod(mode)
    except FileExistsError as exc:
        raise DistributionError("output already exists; refusing to overwrite") from exc
    except OSError as exc:
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass
        raise DistributionError("unable to write distribution metadata") from exc


def _reject_duplicate_json_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Reject duplicate object keys instead of accepting parser-dependent last-wins data."""
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DistributionError("metadata contains a duplicate JSON key")
        result[key] = value
    return result


def _read_checked_file(
    path: Path, *, maximum: int, label: str, dir_fd: int | None = None
) -> bytes:
    """Read one regular file through a checked handle without reopening its path."""
    file_path = Path(path)
    try:
        before = file_path.lstat()
    except OSError as exc:
        raise DistributionError(f"{label} is missing or unsafe") from exc
    if (
        stat.S_ISLNK(before.st_mode)
        or _is_reparse_point(before)
        or not stat.S_ISREG(before.st_mode)
    ):
        raise DistributionError(f"{label} is not a regular, non-link file")
    if before.st_nlink != 1:
        raise DistributionError(f"{label} must not have hard links")
    if before.st_size <= 0 or before.st_size > maximum:
        raise DistributionError(f"{label} has an invalid size")
    if os.name == "posix" and not hasattr(os, "O_NOFOLLOW"):
        raise DistributionError("no-follow metadata reads are unavailable on this POSIX runtime")

    flags = (
        os.O_RDONLY
        | getattr(os, "O_BINARY", 0)
        | getattr(os, "O_CLOEXEC", 0)
        | getattr(os, "O_NOFOLLOW", 0)
        | getattr(os, "O_NONBLOCK", 0)
    )
    try:
        if dir_fd is None:
            descriptor = os.open(file_path, flags)
        else:
            if not _HAS_DIRFD_OPEN:
                raise DistributionError("descriptor-relative metadata reads are unavailable")
            descriptor = os.open(file_path.name, flags, dir_fd=dir_fd)
    except OSError as exc:
        raise DistributionError(f"{label} could not be opened without following links") from exc

    try:
        opened = os.fstat(descriptor)
        if (
            not stat.S_ISREG(opened.st_mode)
            or _is_reparse_point(opened)
            or opened.st_nlink != 1
            or not _same_file_state(before, opened)
        ):
            raise DistributionError(f"{label} changed between metadata inspection and open")
        if opened.st_size <= 0 or opened.st_size > maximum:
            raise DistributionError(f"{label} exceeds the supported size limit")

        chunks: list[bytes] = []
        total = 0
        while True:
            block = os.read(descriptor, min(64 * 1024, maximum - total + 1))
            if not block:
                break
            total += len(block)
            if total > maximum:
                raise DistributionError(f"{label} exceeds the supported size limit")
            chunks.append(block)

        after = os.fstat(descriptor)
        if not _same_file_state(opened, after) or total != opened.st_size:
            raise DistributionError(f"{label} changed while it was being read")
        try:
            current = file_path.lstat()
        except OSError as exc:
            raise DistributionError(f"{label} path changed while it was being read") from exc
        if (
            stat.S_ISLNK(current.st_mode)
            or _is_reparse_point(current)
            or not _same_file_state(before, current)
        ):
            raise DistributionError(f"{label} path changed while it was being read")
        return b"".join(chunks)
    except OSError as exc:
        raise DistributionError(f"{label} cannot be read safely") from exc
    finally:
        os.close(descriptor)


def _load_json_file(
    path: Path, *, maximum: int = MAX_MANIFEST_BYTES, dir_fd: int | None = None
) -> dict[str, Any]:
    raw = _read_checked_file(path, maximum=maximum, label="metadata file", dir_fd=dir_fd)
    try:
        value = json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=_reject_duplicate_json_keys,
        )
    except (UnicodeError, json.JSONDecodeError):
        raise DistributionError("metadata file is missing or invalid JSON") from None
    if not isinstance(value, dict):
        raise DistributionError("metadata root must be a JSON object")
    return value


def _validate_manifest_shape(manifest: dict[str, Any]) -> None:
    required_fields = {
        "schema", "package", "source_commit", "files",
        "file_count", "total_size_bytes", "claims",
    }
    if set(manifest) != required_fields:
        raise DistributionError("manifest contains missing or unrecognized fields")
    if manifest.get("schema") != MANIFEST_SCHEMA:
        raise DistributionError("unsupported distribution manifest schema")
    package = manifest.get("package")
    if not isinstance(package, dict) or set(package) != {"name", "version", "target"} or not all(
        isinstance(package.get(field), str) and _LABEL.fullmatch(package[field])
        for field in ("name", "version", "target")
    ):
        raise DistributionError("manifest package metadata is invalid")
    commit = manifest.get("source_commit")
    if commit is not None and (not isinstance(commit, str) or not _SOURCE_COMMIT.fullmatch(commit)):
        raise DistributionError("manifest source commit must be a full lowercase Git SHA")
    claims = manifest.get("claims")
    required_claims = {
        "research_only": True,
        "clinical_validation_completed": False,
        "clinical_efficacy_claimed": False,
        "quantum_advantage_claimed": False,
    }
    if (
        not isinstance(claims, dict)
        or set(claims) != set(required_claims)
        or any(type(claims.get(key)) is not bool for key in required_claims)
        or claims != required_claims
    ):
        raise DistributionError(
            "manifest claims must remain research-only with no clinical validation, "
            "clinical efficacy, or quantum advantage claim"
        )


def create_manifest(
    root: Path,
    package_name: str,
    version: str,
    target: str,
    source_commit: str | None = None,
) -> dict[str, Any]:
    """Create a deterministic inventory manifest inside a pinned package directory."""
    with _package_root(root) as (package_root, root_fd):
        if not all(isinstance(value, str) and _LABEL.fullmatch(value)
                   for value in (package_name, version, target)):
            raise DistributionError("package name, version and target must be safe labels")
        if source_commit is not None and (
            not isinstance(source_commit, str) or not _SOURCE_COMMIT.fullmatch(source_commit)
        ):
            raise DistributionError("source commit must be a full lowercase Git SHA")
        manifest_path = package_root / MANIFEST_NAME
        if _entry_exists(package_root, MANIFEST_NAME, root_fd) or _entry_exists(
            package_root, SIGNATURE_NAME, root_fd
        ):
            raise DistributionError("distribution metadata already exists; refusing to replace it")
        files = _inventory(package_root, root_fd)
        if root_fd is not None:
            _assert_package_root_path(package_root, root_fd)
        manifest = {
            "schema": MANIFEST_SCHEMA,
            "package": {"name": package_name, "version": version, "target": target},
            "source_commit": source_commit,
            "files": files,
            "file_count": len(files),
            "total_size_bytes": sum(row["size_bytes"] for row in files),
            "claims": {
                "research_only": True,
                "clinical_validation_completed": False,
                "clinical_efficacy_claimed": False,
                "quantum_advantage_claimed": False,
            },
        }
        payload = json.dumps(
            manifest, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False
        ).encode("utf-8") + b"\n"
        _write_new(manifest_path, payload, dir_fd=root_fd)
        if root_fd is not None:
            _assert_package_root_path(package_root, root_fd)
        return manifest


def _verify_manifest_data(
    package_root: Path, manifest: dict[str, Any], root_fd: int | None = None
) -> dict[str, Any]:
    """Verify package bytes against one already-read manifest object."""
    _validate_manifest_shape(manifest)
    rows = manifest.get("files")
    if not isinstance(rows, list) or not rows or len(rows) > MAX_FILES:
        raise DistributionError("manifest file inventory is empty or oversized")
    expected: dict[str, tuple[int, str]] = {}
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"path", "size_bytes", "sha256"}:
            raise DistributionError("manifest file record contains missing or unrecognized fields")
        relative = _safe_relative(row.get("path"))
        size = row.get("size_bytes")
        digest = row.get("sha256")
        if type(size) is not int or size < 0 or not isinstance(digest, str) or not _SHA256.fullmatch(digest):
            raise DistributionError("manifest file record has invalid size or SHA-256")
        if relative in expected:
            raise DistributionError("manifest contains duplicate file paths")
        expected[relative] = (size, digest)
    if type(manifest.get("file_count")) is not int or manifest["file_count"] != len(expected):
        raise DistributionError("manifest file count does not match its inventory")
    if type(manifest.get("total_size_bytes")) is not int or manifest["total_size_bytes"] != sum(
        size for size, _ in expected.values()
    ):
        raise DistributionError("manifest total size does not match its inventory")

    actual_rows = _inventory(package_root, root_fd)
    actual = {row["path"]: row for row in actual_rows}
    if set(actual) != set(expected):
        raise DistributionError("package inventory differs from the manifest")
    for relative, (size, digest) in expected.items():
        record = actual[relative]
        if record["size_bytes"] != size or not hmac.compare_digest(record["sha256"], digest):
            raise DistributionError("package file size or hash mismatch")
    return {
        "status": "inventory_verified_not_signed",
        "file_count": len(actual_rows),
        "total_size_bytes": sum(row["size_bytes"] for row in actual_rows),
        "clinical_validation_completed": False,
    }


def verify_manifest(root: Path) -> dict[str, Any]:
    """Verify every package file against its unsigned inventory manifest."""
    with _package_root(root) as (package_root, root_fd):
        manifest = _load_json_file(package_root / MANIFEST_NAME, dir_fd=root_fd)
        return _verify_manifest_data(package_root, manifest, root_fd)


def _read_key(path: Path, *, private: bool) -> bytes:
    """Read a key through one checked handle; never reopen a validated pathname."""
    key_path = Path(path)
    try:
        before = key_path.lstat()
    except OSError as exc:
        raise DistributionError("key file is missing or unsafe") from exc
    if stat.S_ISLNK(before.st_mode) or _is_reparse_point(before) or not stat.S_ISREG(before.st_mode):
        raise DistributionError("key file is missing or unsafe")
    if before.st_size <= 0 or before.st_size > MAX_KEY_BYTES:
        raise DistributionError("key file has an invalid size")
    if private and before.st_nlink > 1:
        raise DistributionError("private key file must not have hard links")
    if private and os.name == "posix" and stat.S_IMODE(before.st_mode) & 0o077:
        raise DistributionError("private key file permissions must be owner-only (0600)")

    flags = (
        os.O_RDONLY
        | getattr(os, "O_BINARY", 0)
        | getattr(os, "O_CLOEXEC", 0)
        | getattr(os, "O_NOFOLLOW", 0)
        | getattr(os, "O_NONBLOCK", 0)
    )
    try:
        descriptor = os.open(key_path, flags)
    except OSError as exc:
        raise DistributionError("key file could not be opened without following links") from exc

    try:
        opened = os.fstat(descriptor)
        if (
            not stat.S_ISREG(opened.st_mode)
            or _is_reparse_point(opened)
            or not _same_file_state(before, opened)
        ):
            raise DistributionError("key file changed between metadata inspection and open")
        if opened.st_size <= 0 or opened.st_size > MAX_KEY_BYTES:
            raise DistributionError("key file has an invalid size")
        if private and opened.st_nlink > 1:
            raise DistributionError("private key file must not have hard links")
        if private and os.name == "posix" and stat.S_IMODE(opened.st_mode) & 0o077:
            raise DistributionError("private key file permissions must be owner-only (0600)")

        chunks: list[bytes] = []
        total = 0
        while True:
            block = os.read(descriptor, min(4096, MAX_KEY_BYTES + 1 - total))
            if not block:
                break
            total += len(block)
            if total > MAX_KEY_BYTES:
                raise DistributionError("key file exceeds the supported size limit")
            chunks.append(block)

        after = os.fstat(descriptor)
        if not _same_file_state(opened, after) or total != opened.st_size:
            raise DistributionError("key file changed while it was being read")
        try:
            current = key_path.lstat()
        except OSError as exc:
            raise DistributionError("key file path changed while it was being read") from exc
        if (
            stat.S_ISLNK(current.st_mode)
            or _is_reparse_point(current)
            or not _same_file_state(before, current)
        ):
            raise DistributionError("key file path changed while it was being read")
        return b"".join(chunks)
    except OSError as exc:
        raise DistributionError("key file cannot be read safely") from exc
    finally:
        os.close(descriptor)


def _load_private_key(path: Path, package_root: Path) -> Ed25519PrivateKey:
    key_path = Path(path)
    try:
        resolved = key_path.resolve(strict=True)
        resolved.relative_to(package_root)
    except ValueError:
        pass
    except OSError as exc:
        raise DistributionError("private key file is missing") from exc
    else:
        raise DistributionError("private signing key must remain outside the package directory")
    try:
        key = serialization.load_pem_private_key(_read_key(key_path, private=True), password=None)
    except DistributionError:
        raise
    except (TypeError, ValueError):
        raise DistributionError("private key must be an unencrypted PEM Ed25519 key") from None
    if not isinstance(key, Ed25519PrivateKey):
        raise DistributionError("only Ed25519 private keys are supported")
    return key


def _load_public_key(path: Path) -> Ed25519PublicKey:
    try:
        key = serialization.load_pem_public_key(_read_key(path, private=False))
    except DistributionError:
        raise
    except (TypeError, ValueError):
        raise DistributionError("public key must be a valid PEM Ed25519 key") from None
    if not isinstance(key, Ed25519PublicKey):
        raise DistributionError("only Ed25519 public keys are supported")
    return key


def _public_fingerprint(key: Ed25519PublicKey) -> str:
    raw = key.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return hashlib.sha256(raw).hexdigest()


def sign_manifest(root: Path, private_key_path: Path) -> dict[str, str]:
    """Sign a verified manifest; never generate, store or export a private key."""
    with _package_root(root) as (package_root, root_fd):
        private_key = _load_private_key(Path(private_key_path), package_root)
        manifest = _load_json_file(package_root / MANIFEST_NAME, dir_fd=root_fd)
        _verify_manifest_data(package_root, manifest, root_fd)
        if root_fd is not None:
            _assert_package_root_path(package_root, root_fd)
        message = _canonical_json(manifest)
        public_fingerprint = _public_fingerprint(private_key.public_key())
        envelope = {
            "schema": SIGNATURE_SCHEMA,
            "algorithm": "Ed25519",
            "manifest_sha256": hashlib.sha256(message).hexdigest(),
            "public_key_sha256": public_fingerprint,
            "signature_base64": base64.b64encode(private_key.sign(message)).decode("ascii"),
        }
        payload = json.dumps(
            envelope, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False
        ).encode("ascii") + b"\n"
        _write_new(package_root / SIGNATURE_NAME, payload, dir_fd=root_fd)
        if root_fd is not None:
            _assert_package_root_path(package_root, root_fd)
        return {
            "status": "signed",
            "algorithm": "Ed25519",
            "public_key_sha256": public_fingerprint,
            "manifest_sha256": envelope["manifest_sha256"],
        }


def verify_distribution(
    root: Path,
    public_key_path: Path,
    expected_public_key_sha256: str,
) -> dict[str, Any]:
    """Verify package inventory and signature against an out-of-band key pin."""
    with _package_root(root) as (package_root, root_fd):
        manifest = _load_json_file(package_root / MANIFEST_NAME, dir_fd=root_fd)
        inventory = _verify_manifest_data(package_root, manifest, root_fd)
        if not isinstance(expected_public_key_sha256, str) or not _SHA256.fullmatch(
            expected_public_key_sha256.casefold()
        ):
            raise DistributionError("a 64-character trusted public-key SHA-256 fingerprint is required")
        public_key = _load_public_key(Path(public_key_path))
        fingerprint = _public_fingerprint(public_key)
        if not hmac.compare_digest(fingerprint, expected_public_key_sha256.casefold()):
            raise DistributionError("trusted public-key fingerprint mismatch")
        envelope = _load_json_file(
            package_root / SIGNATURE_NAME, maximum=MAX_KEY_BYTES, dir_fd=root_fd
        )
        if set(envelope) != {
            "schema", "algorithm", "manifest_sha256", "public_key_sha256", "signature_base64",
        }:
            raise DistributionError("signature envelope contains missing or unrecognized fields")
        if envelope.get("schema") != SIGNATURE_SCHEMA or envelope.get("algorithm") != "Ed25519":
            raise DistributionError("unsupported distribution signature envelope")
        message = _canonical_json(manifest)
        manifest_digest = hashlib.sha256(message).hexdigest()
        if not isinstance(envelope.get("manifest_sha256"), str) or not hmac.compare_digest(
            envelope["manifest_sha256"], manifest_digest
        ):
            raise DistributionError("signature manifest digest mismatch")
        if not isinstance(envelope.get("public_key_sha256"), str) or not hmac.compare_digest(
            envelope["public_key_sha256"], fingerprint
        ):
            raise DistributionError("signature public-key fingerprint mismatch")
        encoded = envelope.get("signature_base64")
        if not isinstance(encoded, str):
            raise DistributionError("signature value is missing")
        try:
            signature = base64.b64decode(encoded, validate=True)
        except (ValueError, TypeError):
            raise DistributionError("signature value is not valid base64") from None
        if len(signature) != 64:
            raise DistributionError("Ed25519 signature must contain exactly 64 bytes")
        try:
            public_key.verify(signature, message)
        except InvalidSignature:
            raise DistributionError("Ed25519 signature verification failed") from None
        return {
            "status": "signature_verified",
            "algorithm": "Ed25519",
            "public_key_sha256": fingerprint,
            "file_count": inventory["file_count"],
            "total_size_bytes": inventory["total_size_bytes"],
            "research_only": True,
            "clinical_validation_completed": False,
        }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)

    create = commands.add_parser("manifest", help="create an unsigned deterministic package inventory")
    create.add_argument("root", type=Path)
    create.add_argument("--package-name", required=True)
    create.add_argument("--version", required=True)
    create.add_argument("--target", required=True)
    create.add_argument("--source-commit")

    check = commands.add_parser("verify-manifest", help="verify package hashes without claiming a signature")
    check.add_argument("root", type=Path)

    sign = commands.add_parser("sign", help="sign an existing manifest with an operator-managed key")
    sign.add_argument("root", type=Path)
    sign.add_argument("--private-key", required=True, type=Path)

    verify = commands.add_parser("verify", help="verify inventory and Ed25519 signature against a pinned key")
    verify.add_argument("root", type=Path)
    verify.add_argument("--public-key", required=True, type=Path)
    verify.add_argument("--expected-public-key-sha256", required=True)

    args = parser.parse_args(argv)
    try:
        if args.action == "manifest":
            result = create_manifest(
                args.root, args.package_name, args.version, args.target, args.source_commit
            )
            output: dict[str, Any] = {
                "status": "manifest_created_not_signed",
                "package": result["package"],
                "file_count": result["file_count"],
                "total_size_bytes": result["total_size_bytes"],
            }
        elif args.action == "verify-manifest":
            output = verify_manifest(args.root)
        elif args.action == "sign":
            output = sign_manifest(args.root, args.private_key)
        else:
            output = verify_distribution(
                args.root, args.public_key, args.expected_public_key_sha256
            )
        print(json.dumps(output, sort_keys=True, indent=2))
        return 0
    except (DistributionError, OSError, ValueError) as exc:
        print(f"Distribution operation refused: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
