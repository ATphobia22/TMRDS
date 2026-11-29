#!/usr/bin/env python3
"""Verify a GitHub Actions ZIP digest and safely extract an offline TMRDS artifact.

The expected SHA-256 must be obtained independently from the artifact archive.
This standard-library-only pre-extraction check verifies transport integrity and
ZIP structure; it does not authenticate a publisher or replace the package's
Ed25519 signature verification when a signed package is available.
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
import tempfile
import unicodedata
import zipfile
import zlib
from typing import Any

_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_DRIVE_PREFIX = re.compile(r"^[A-Za-z]:")
_WINDOWS_FORBIDDEN = frozenset('<>"|?*')
_WINDOWS_RESERVED = {
    "CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
    *(f"COM{digit}" for digit in ("¹", "²", "³")),
    *(f"LPT{digit}" for digit in ("¹", "²", "³")),
}
_CHUNK_SIZE = 1024 * 1024
DEFAULT_MAX_ARCHIVE_BYTES = 512 * 1024 * 1024
DEFAULT_MAX_FILES = 20_000
DEFAULT_MAX_MEMBER_BYTES = 1024 * 1024 * 1024
DEFAULT_MAX_TOTAL_BYTES = 2 * 1024 * 1024 * 1024
DEFAULT_MAX_COMPRESSION_RATIO = 1000.0


class ArtifactVerificationError(ValueError):
    """Raised when an artifact digest, ZIP member, or extraction is unsafe."""


def _integer_limit(value: int, label: str) -> None:
    if type(value) is not int or value <= 0:
        raise ArtifactVerificationError(f"{label} must be a positive integer")


def _ratio_limit(value: float) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ArtifactVerificationError("maximum compression ratio must be a finite positive number")


def _hash_stream(stream: Any, *, maximum: int) -> tuple[str, int]:
    digest = hashlib.sha256()
    total = 0
    while True:
        block = stream.read(_CHUNK_SIZE)
        if not block:
            break
        total += len(block)
        if total > maximum:
            raise ArtifactVerificationError("artifact archive exceeds the maximum compressed size")
        digest.update(block)
    return digest.hexdigest(), total


def _copy_and_hash(source: Any, destination: Any, *, maximum: int) -> tuple[str, int]:
    """Copy an input stream into a private snapshot while hashing those exact bytes."""
    digest = hashlib.sha256()
    total = 0
    while True:
        block = source.read(_CHUNK_SIZE)
        if not block:
            break
        total += len(block)
        if total > maximum:
            raise ArtifactVerificationError("artifact archive exceeds the maximum compressed size")
        destination.write(block)
        digest.update(block)
    return digest.hexdigest(), total


def _safe_archive_path(name: str, mode: int) -> tuple[tuple[str, ...], bool]:
    if (
        not isinstance(name, str)
        or not name
        or "\x00" in name
        or "\\" in name
        or name.startswith("/")
        or _DRIVE_PREFIX.match(name)
    ):
        raise ArtifactVerificationError("ZIP member path is absolute or unsafe")

    mode_type = stat.S_IFMT(mode)
    is_directory = name.endswith("/") or mode_type == stat.S_IFDIR
    if mode_type == stat.S_IFLNK:
        raise ArtifactVerificationError("ZIP symlink entries are not permitted")
    if mode_type not in {0, stat.S_IFREG, stat.S_IFDIR}:
        raise ArtifactVerificationError("ZIP special filesystem entries are not permitted")
    if is_directory and mode_type not in {0, stat.S_IFDIR}:
        raise ArtifactVerificationError("ZIP directory has an invalid filesystem type")
    if not is_directory and mode_type not in {0, stat.S_IFREG}:
        raise ArtifactVerificationError("ZIP special filesystem entries are not permitted")

    raw = name[:-1] if is_directory and name.endswith("/") else name
    parts = tuple(raw.split("/"))
    if not parts or any(
        part in {"", ".", ".."}
        or ":" in part
        or part.endswith((" ", "."))
        or any(ord(char) < 32 for char in part)
        or unicodedata.normalize("NFC", part) != part
        for part in parts
    ):
        raise ArtifactVerificationError("ZIP member path contains an unsafe path segment")
    for part in parts:
        if any(char in _WINDOWS_FORBIDDEN for char in part):
            raise ArtifactVerificationError(
                "ZIP member path contains a Windows-invalid filename character"
            )
        device = part.split(".", 1)[0].upper()
        if device in _WINDOWS_RESERVED:
            raise ArtifactVerificationError("ZIP member path uses a reserved Windows device name")
    if PurePosixPath(*parts).as_posix() != raw:
        raise ArtifactVerificationError("ZIP member path is not canonical")
    return parts, is_directory


def _inspect_archive(
    bundle: zipfile.ZipFile,
    *,
    max_files: int,
    max_member_bytes: int,
    max_total_bytes: int,
    max_compression_ratio: float,
) -> tuple[list[tuple[zipfile.ZipInfo, tuple[str, ...]]], int]:
    infos = bundle.infolist()
    if not infos:
        raise ArtifactVerificationError("ZIP archive is empty")
    if len(infos) > max_files * 2 + 1024:
        raise ArtifactVerificationError("ZIP archive contains too many entries")

    seen: set[str] = set()
    files: set[str] = set()
    directories: set[str] = set()
    selected: list[tuple[zipfile.ZipInfo, tuple[str, ...]]] = []
    total = 0

    for info in infos:
        mode = (info.external_attr >> 16) & 0xFFFF
        parts, is_directory = _safe_archive_path(info.filename, mode)
        key = "/".join(part.casefold() for part in parts)
        if key in seen:
            raise ArtifactVerificationError("ZIP archive contains duplicate or case-colliding paths")
        seen.add(key)

        prefixes = ["/".join(part.casefold() for part in parts[:index]) for index in range(1, len(parts))]
        if any(prefix in files for prefix in prefixes):
            raise ArtifactVerificationError("ZIP file/directory path conflict detected")
        directories.update(prefixes)

        if is_directory:
            if key in files:
                raise ArtifactVerificationError("ZIP file/directory path conflict detected")
            directories.add(key)
            continue
        if key in directories:
            raise ArtifactVerificationError("ZIP file/directory path conflict detected")
        files.add(key)

        if info.flag_bits & 0x1:
            raise ArtifactVerificationError("encrypted ZIP members are not supported")
        if info.compress_type not in {
            zipfile.ZIP_STORED,
            zipfile.ZIP_DEFLATED,
            zipfile.ZIP_BZIP2,
            zipfile.ZIP_LZMA,
        }:
            raise ArtifactVerificationError("ZIP member uses an unsupported compression method")
        if type(info.file_size) is not int or type(info.compress_size) is not int:
            raise ArtifactVerificationError("ZIP member has invalid size metadata")
        if info.file_size < 0 or info.compress_size < 0 or info.file_size > max_member_bytes:
            raise ArtifactVerificationError("ZIP member size exceeds the configured limit")
        if info.file_size and not info.compress_size:
            raise ArtifactVerificationError("ZIP member has an invalid compression ratio")
        ratio = info.file_size / max(1, info.compress_size)
        if ratio > max_compression_ratio:
            raise ArtifactVerificationError("ZIP member compression ratio exceeds the configured limit")
        total += info.file_size
        if total > max_total_bytes:
            raise ArtifactVerificationError("ZIP total uncompressed size exceeds the configured limit")
        selected.append((info, parts))
        if len(selected) > max_files:
            raise ArtifactVerificationError("ZIP archive exceeds the maximum file count")

    if not selected:
        raise ArtifactVerificationError("ZIP archive contains no regular files")
    return selected, total


def _rename_directory_no_replace(staging: Path, target: Path) -> None:
    """Atomically rename a complete staging directory without replacing any target.

    Windows os.rename refuses an existing destination. Linux uses renameat2 with
    RENAME_NOREPLACE; if that primitive is unavailable, publication fails closed.
    Both paths are on the same parent filesystem because staging is created there.
    """
    if os.name == "nt":
        # Windows MoveFile semantics used by os.rename fail when the destination exists.
        os.rename(staging, target)
        return

    if sys.platform.startswith("linux"):
        import ctypes
        import errno

        libc = ctypes.CDLL(None, use_errno=True)
        renameat2 = getattr(libc, "renameat2", None)
        if renameat2 is None:
            raise ArtifactVerificationError(
                "atomic no-replace directory publication is unavailable on this Linux runtime"
            )
        renameat2.argtypes = (
            ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint,
        )
        renameat2.restype = ctypes.c_int
        result = renameat2(
            -100, os.fsencode(staging), -100, os.fsencode(target), 1,
        )
        if result == 0:
            return
        error = ctypes.get_errno()
        if error in {errno.EEXIST, errno.ENOTEMPTY}:
            raise FileExistsError(error, os.strerror(error), str(target))
        raise OSError(error, os.strerror(error), str(target))

    raise ArtifactVerificationError(
        "atomic no-replace directory publication is supported only on Windows and Linux"
    )


def _publish_staging_directory(staging: Path, target: Path) -> None:
    """Atomically publish the complete verified tree without replacing a target."""
    try:
        _rename_directory_no_replace(staging, target)
    except FileExistsError as exc:
        raise ArtifactVerificationError(
            "output directory appeared during publication"
        ) from exc
    except OSError as exc:
        raise ArtifactVerificationError(
            "verified artifact could not be published atomically without overwriting output"
        ) from exc


def verify_and_extract_artifact(
    archive_path: Path,
    expected_sha256: str,
    output_dir: Path,
    *,
    max_archive_bytes: int = DEFAULT_MAX_ARCHIVE_BYTES,
    max_files: int = DEFAULT_MAX_FILES,
    max_member_bytes: int = DEFAULT_MAX_MEMBER_BYTES,
    max_total_bytes: int = DEFAULT_MAX_TOTAL_BYTES,
    max_compression_ratio: float = DEFAULT_MAX_COMPRESSION_RATIO,
) -> dict[str, Any]:
    """Verify a separately supplied digest, validate ZIP members, then extract safely."""
    if not isinstance(expected_sha256, str) or not _SHA256.fullmatch(expected_sha256.casefold()):
        raise ArtifactVerificationError("a 64-character expected SHA-256 digest is required")
    for value, label in (
        (max_archive_bytes, "maximum archive size"),
        (max_files, "maximum file count"),
        (max_member_bytes, "maximum member size"),
        (max_total_bytes, "maximum total uncompressed size"),
    ):
        _integer_limit(value, label)
    _ratio_limit(max_compression_ratio)

    archive = Path(archive_path)
    if archive.is_symlink():
        raise ArtifactVerificationError("artifact archive symlink is not permitted")
    raw_output = Path(output_dir)
    if raw_output.name in {"", ".", ".."}:
        raise ArtifactVerificationError("output directory must name a new child directory")
    try:
        parent = raw_output.parent.resolve(strict=True)
    except OSError as exc:
        raise ArtifactVerificationError("output parent directory must already exist") from exc
    if not parent.is_dir():
        raise ArtifactVerificationError("output parent must be a directory")
    target = parent / raw_output.name
    if target.exists() or target.is_symlink():
        raise ArtifactVerificationError("output directory already exists; refusing to overwrite")

    try:
        open_flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
        descriptor = os.open(archive, open_flags)
        with os.fdopen(descriptor, "rb") as source_stream:
            archive_info = os.fstat(source_stream.fileno())
            if not stat.S_ISREG(archive_info.st_mode):
                raise ArtifactVerificationError("artifact archive must be a regular file")
            if archive_info.st_size > max_archive_bytes:
                raise ArtifactVerificationError("artifact archive exceeds the maximum compressed size")
            if archive.is_symlink():
                raise ArtifactVerificationError("artifact archive symlink is not permitted")

            # Hash and extract the same private byte snapshot. Reading the original
            # path once for hashing and again for ZIP parsing/extraction would leave
            # a time-of-check/time-of-use window if another process modified it.
            with tempfile.TemporaryFile(mode="w+b", dir=parent) as snapshot:
                before_digest, hashed_size = _copy_and_hash(
                    source_stream, snapshot, maximum=max_archive_bytes
                )
                if hashed_size != archive_info.st_size:
                    raise ArtifactVerificationError("artifact archive changed while its digest was calculated")
                if not hmac.compare_digest(before_digest, expected_sha256.casefold()):
                    raise ArtifactVerificationError("artifact archive SHA-256 does not match the trusted expected digest")
                snapshot.flush()
                os.fsync(snapshot.fileno())
                snapshot.seek(0)

                with zipfile.ZipFile(snapshot, "r") as bundle:
                    selected, total = _inspect_archive(
                        bundle,
                        max_files=max_files,
                        max_member_bytes=max_member_bytes,
                        max_total_bytes=max_total_bytes,
                        max_compression_ratio=max_compression_ratio,
                    )
                    staging = Path(tempfile.mkdtemp(prefix=".tmrds-artifact-", dir=parent))
                    if os.name == "posix":
                        staging.chmod(0o700)
                    try:
                        for info, parts in selected:
                            destination = staging.joinpath(*parts)
                            destination.parent.mkdir(parents=True, exist_ok=True)
                            written = 0
                            try:
                                with bundle.open(info, "r") as member_stream, destination.open("xb") as output:
                                    while True:
                                        block = member_stream.read(_CHUNK_SIZE)
                                        if not block:
                                            break
                                        written += len(block)
                                        if written > info.file_size or written > max_member_bytes:
                                            raise ArtifactVerificationError("ZIP member expanded beyond its declared size")
                                        output.write(block)
                                    output.flush()
                                    os.fsync(output.fileno())
                            except (zipfile.BadZipFile, RuntimeError, EOFError, OSError, zlib.error) as exc:
                                raise ArtifactVerificationError("ZIP member is corrupt or failed CRC validation") from exc
                            if written != info.file_size:
                                raise ArtifactVerificationError("ZIP member size does not match its declared size")
                            original_mode = (info.external_attr >> 16) & 0o777
                            safe_mode = 0o755 if original_mode & 0o111 else 0o644
                            if os.name == "posix":
                                destination.chmod(safe_mode)
                        for directory in sorted(
                            (path for path in staging.rglob("*") if path.is_dir()),
                            key=lambda item: len(item.parts),
                            reverse=True,
                        ):
                            if os.name == "posix":
                                directory.chmod(0o755)
                        if os.name == "posix":
                            staging.chmod(0o755)

                        snapshot.seek(0)
                        after_digest, _ = _hash_stream(snapshot, maximum=max_archive_bytes)
                        if not hmac.compare_digest(after_digest, expected_sha256.casefold()):
                            raise ArtifactVerificationError("verified archive snapshot changed during extraction")
                        _publish_staging_directory(staging, target)
                        staging = None
                    finally:
                        if staging is not None:
                            shutil.rmtree(staging, ignore_errors=True)
    except ArtifactVerificationError:
        raise
    except (zipfile.BadZipFile, OSError, RuntimeError, EOFError, zlib.error) as exc:
        raise ArtifactVerificationError("artifact ZIP is invalid or could not be extracted") from exc

    return {
        "status": "artifact_sha256_verified_and_extracted",
        "sha256": before_digest,
        "file_count": len(selected),
        "total_uncompressed_bytes": total,
        "output_directory": target.name,
        "publisher_signature_verified": False,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="GitHub Actions artifact ZIP archive")
    parser.add_argument("--expected-sha256", required=True, help="64-character digest obtained outside the ZIP")
    parser.add_argument("--output", required=True, type=Path, help="new extraction directory; must not exist")
    args = parser.parse_args(argv)
    try:
        result = verify_and_extract_artifact(args.archive, args.expected_sha256, args.output)
        print(json.dumps(result, sort_keys=True, indent=2))
        return 0
    except (ArtifactVerificationError, OSError, ValueError) as exc:
        print(f"Artifact verification refused: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
