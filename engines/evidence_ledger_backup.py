"""Authenticated, local-only backup/restore for the operational evidence ledger.

This format protects ledger bytes with AES-256-GCM and a PBKDF2-HMAC-SHA256
key derived from an operator passphrase. It is not a publisher signature,
trusted timestamp, patient-record backup, or a substitute for encrypted host
storage and independently retained recovery material.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import secrets
import stat
import tempfile
from typing import Any

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from .evidence_ledger import EvidenceLedger


MAGIC = b"TMRDS-ELB1"
KDF_ITERATIONS = 600_000
SALT_BYTES = 16
NONCE_BYTES = 12
KEY_BYTES = 32
TAG_BYTES = 16
HEADER_BYTES = len(MAGIC) + 4 + SALT_BYTES + NONCE_BYTES
MAX_PASSPHRASE_BYTES = 1024
MAX_LEDGER_BYTES = 64 * 1024 * 1024
MAX_BACKUP_BYTES = HEADER_BYTES + MAX_LEDGER_BYTES + TAG_BYTES


class EvidenceLedgerBackupError(ValueError):
    """A local ledger backup or restore could not be completed safely."""


def _passphrase_bytes(passphrase: Any) -> bytes:
    if not isinstance(passphrase, str) or len(passphrase) < 12:
        raise EvidenceLedgerBackupError("Passphrase must contain at least 12 characters")
    try:
        encoded = passphrase.encode("utf-8")
    except UnicodeEncodeError:
        raise EvidenceLedgerBackupError("Passphrase encoding is invalid") from None
    if not encoded or len(encoded) > MAX_PASSPHRASE_BYTES:
        raise EvidenceLedgerBackupError("Passphrase length is outside the supported limit")
    return encoded


def _absolute_local_path(value: str | os.PathLike[str]) -> Path:
    try:
        raw = os.fspath(value)
    except TypeError:
        raise EvidenceLedgerBackupError("A local filesystem path is required") from None
    if not isinstance(raw, str) or not raw or "\x00" in raw:
        raise EvidenceLedgerBackupError("A valid local filesystem path is required")
    if raw.startswith("//") or raw.startswith("\\\\"):
        raise EvidenceLedgerBackupError("Network paths are not permitted for ledger backups")
    path = Path(os.path.abspath(raw))
    if not path.name or path.name in {".", ".."}:
        raise EvidenceLedgerBackupError("A file path is required")
    return path


def _is_reparse_point(info: os.stat_result) -> bool:
    flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    attributes = getattr(info, "st_file_attributes", 0)
    return bool(flag and attributes & flag)


def _is_link(info: os.stat_result) -> bool:
    return stat.S_ISLNK(info.st_mode) or _is_reparse_point(info)


def _file_signature(info: os.stat_result) -> tuple[int, ...]:
    return (
        int(info.st_dev),
        int(info.st_ino),
        stat.S_IFMT(info.st_mode),
        int(info.st_nlink),
        int(info.st_size),
        int(getattr(info, "st_mtime_ns", int(info.st_mtime * 1_000_000_000))),
        int(getattr(info, "st_ctime_ns", int(info.st_ctime * 1_000_000_000))),
    )


def _identity(info: os.stat_result) -> tuple[int, int, int]:
    return int(info.st_dev), int(info.st_ino), stat.S_IFMT(info.st_mode)


def _validate_regular_file(info: os.stat_result, label: str) -> None:
    if _is_link(info):
        raise EvidenceLedgerBackupError(f"Symlink or reparse point refused for {label}")
    if not stat.S_ISREG(info.st_mode):
        raise EvidenceLedgerBackupError(f"Only regular files are permitted for {label}")
    if int(info.st_nlink) != 1:
        raise EvidenceLedgerBackupError(f"{label} must be a single-link file")


def _validate_parent_components(parent: Path) -> None:
    current = Path(parent.anchor)
    for component in parent.parts[1:]:
        current = current / component
        try:
            info = current.lstat()
        except OSError:
            raise EvidenceLedgerBackupError("Unable to inspect local parent directory") from None
        if _is_link(info):
            raise EvidenceLedgerBackupError("Symlink or reparse point in parent directory")
        if not stat.S_ISDIR(info.st_mode):
            raise EvidenceLedgerBackupError("A parent path component is not a directory")


def _open_parent(parent: Path) -> int | None:
    _validate_parent_components(parent)
    if os.name == "nt":
        return None
    if (
        not hasattr(os, "O_NOFOLLOW")
        or not hasattr(os, "O_DIRECTORY")
        or os.open not in os.supports_dir_fd
        or os.stat not in os.supports_dir_fd
        or os.unlink not in os.supports_dir_fd
    ):
        raise EvidenceLedgerBackupError(
            "Descriptor-relative local filesystem operations are unavailable"
        )
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    try:
        descriptor = os.open(parent.anchor, flags)
        try:
            for component in parent.parts[1:]:
                child = os.open(component, flags, dir_fd=descriptor)
                os.close(descriptor)
                descriptor = child
            _assert_parent_identity(parent, descriptor)
            return descriptor
        except Exception:
            os.close(descriptor)
            raise
    except EvidenceLedgerBackupError:
        raise
    except OSError:
        raise EvidenceLedgerBackupError(
            "Unable to open local parent directory without following links"
        ) from None


def _assert_parent_identity(parent: Path, descriptor: int | None) -> None:
    if descriptor is None:
        _validate_parent_components(parent)
        return
    try:
        opened = os.fstat(descriptor)
        named = parent.lstat()
    except OSError:
        raise EvidenceLedgerBackupError("Local parent directory changed during operation") from None
    if _is_link(named) or not stat.S_ISDIR(named.st_mode) or _identity(opened) != _identity(named):
        raise EvidenceLedgerBackupError("Local parent directory changed during operation")


def _read_bounded(descriptor: int, limit: int) -> bytes:
    chunks: list[bytes] = []
    total = 0
    while True:
        block = os.read(descriptor, min(1024 * 1024, limit + 1 - total))
        if not block:
            break
        chunks.append(block)
        total += len(block)
        if total > limit:
            raise EvidenceLedgerBackupError("Ledger or backup exceeds the configured size limit")
    return b"".join(chunks)


def _safe_read(value: str | os.PathLike[str], limit: int, label: str) -> bytes:
    path = _absolute_local_path(value)
    parent_fd = _open_parent(path.parent)
    descriptor: int | None = None
    try:
        _assert_parent_identity(path.parent, parent_fd)
        try:
            before = (
                os.stat(path.name, dir_fd=parent_fd, follow_symlinks=False)
                if parent_fd is not None else path.lstat()
            )
        except OSError:
            raise EvidenceLedgerBackupError(f"Unable to inspect {label}") from None
        _validate_regular_file(before, label)
        if before.st_size < 0 or before.st_size > limit:
            raise EvidenceLedgerBackupError(f"{label} exceeds the configured size limit")

        flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_CLOEXEC", 0)
        if os.name != "nt":
            flags |= os.O_NOFOLLOW
        try:
            descriptor = (
                os.open(path.name, flags, dir_fd=parent_fd)
                if parent_fd is not None else os.open(str(path), flags)
            )
            opened = os.fstat(descriptor)
            if _file_signature(opened) != _file_signature(before):
                raise EvidenceLedgerBackupError(f"{label} changed while being opened")
            payload = _read_bounded(descriptor, limit)
            after = os.fstat(descriptor)
            current = (
                os.stat(path.name, dir_fd=parent_fd, follow_symlinks=False)
                if parent_fd is not None else path.lstat()
            )
            if (
                _file_signature(after) != _file_signature(opened)
                or _file_signature(current) != _file_signature(opened)
            ):
                raise EvidenceLedgerBackupError(f"{label} changed while being read")
            _assert_parent_identity(path.parent, parent_fd)
            return payload
        except EvidenceLedgerBackupError:
            raise
        except OSError:
            raise EvidenceLedgerBackupError(f"Unable to read {label} safely") from None
    finally:
        if descriptor is not None:
            os.close(descriptor)
        if parent_fd is not None:
            os.close(parent_fd)


def _write_all(descriptor: int, payload: bytes) -> None:
    remaining = memoryview(payload)
    while remaining:
        written = os.write(descriptor, remaining)
        if written <= 0:
            raise OSError("write made no forward progress")
        remaining = remaining[written:]


def _unlink_if_same(path: Path, identity: tuple[int, int, int]) -> None:
    parent_fd = None
    try:
        parent_fd = _open_parent(path.parent)
        if parent_fd is not None:
            current = os.stat(path.name, dir_fd=parent_fd, follow_symlinks=False)
            if _identity(current) == identity and not _is_link(current):
                os.unlink(path.name, dir_fd=parent_fd)
                os.fsync(parent_fd)
        else:
            current = path.lstat()
            if _identity(current) == identity and not _is_link(current):
                path.unlink()
    except OSError:
        return
    except EvidenceLedgerBackupError:
        return
    finally:
        if parent_fd is not None:
            os.close(parent_fd)


def _write_new(value: str | os.PathLike[str], payload: bytes, label: str) -> tuple[int, int, int]:
    path = _absolute_local_path(value)
    parent_fd = _open_parent(path.parent)
    descriptor: int | None = None
    created_identity: tuple[int, int, int] | None = None
    try:
        _assert_parent_identity(path.parent, parent_fd)
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
        if os.name != "nt":
            flags |= os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
        try:
            descriptor = (
                os.open(path.name, flags, 0o600, dir_fd=parent_fd)
                if parent_fd is not None else os.open(str(path), flags, 0o600)
            )
        except FileExistsError:
            raise EvidenceLedgerBackupError(f"Refusing to overwrite existing {label}") from None
        created_identity = _identity(os.fstat(descriptor))
        _write_all(descriptor, payload)
        os.fsync(descriptor)
        written = os.fstat(descriptor)
        current = (
            os.stat(path.name, dir_fd=parent_fd, follow_symlinks=False)
            if parent_fd is not None else path.lstat()
        )
        if _identity(written) != created_identity or _identity(current) != created_identity:
            raise EvidenceLedgerBackupError(f"{label} changed while being written")
        _assert_parent_identity(path.parent, parent_fd)
        if parent_fd is not None:
            os.fsync(parent_fd)
        return created_identity
    except EvidenceLedgerBackupError:
        if created_identity is not None:
            _unlink_if_same(path, created_identity)
        raise
    except OSError:
        if created_identity is not None:
            _unlink_if_same(path, created_identity)
        raise EvidenceLedgerBackupError(f"Unable to create {label} securely") from None
    finally:
        if descriptor is not None:
            os.close(descriptor)
        if parent_fd is not None:
            os.close(parent_fd)


def _verify_ledger_bytes(payload: bytes) -> dict[str, Any]:
    """Verify the exact captured bytes using the repository's canonical ledger verifier."""
    try:
        with tempfile.TemporaryDirectory(prefix="tmrds-ledger-verify-") as directory:
            ledger_path = Path(directory) / "snapshot.jsonl"
            descriptor = os.open(
                str(ledger_path),
                os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, "O_BINARY", 0),
                0o600,
            )
            try:
                _write_all(descriptor, payload)
                os.fsync(descriptor)
            finally:
                os.close(descriptor)

            # Pre-create a private sidecar so EvidenceLedger's OS lock does not
            # create a broader-permission file under a permissive process umask.
            lock_path = ledger_path.with_name(ledger_path.name + ".lock")
            lock_fd = os.open(
                str(lock_path),
                os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, "O_BINARY", 0),
                0o600,
            )
            os.close(lock_fd)
            return EvidenceLedger(str(ledger_path)).verify()
    except Exception:
        raise EvidenceLedgerBackupError("Ledger integrity verification failed") from None


def _derive_key(passphrase: bytes, salt: bytes) -> bytes:
    return PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KEY_BYTES,
        salt=salt,
        iterations=KDF_ITERATIONS,
    ).derive(passphrase)


def _encrypt(payload: bytes, passphrase: bytes) -> bytes:
    salt = secrets.token_bytes(SALT_BYTES)
    nonce = secrets.token_bytes(NONCE_BYTES)
    header = MAGIC + KDF_ITERATIONS.to_bytes(4, "big") + salt + nonce
    ciphertext = AESGCM(_derive_key(passphrase, salt)).encrypt(nonce, payload, header)
    return header + ciphertext


def _decrypt(blob: bytes, passphrase: bytes) -> bytes:
    if len(blob) > MAX_BACKUP_BYTES or len(blob) < HEADER_BYTES + TAG_BYTES:
        raise EvidenceLedgerBackupError("Invalid or oversized evidence-ledger backup")
    if not blob.startswith(MAGIC):
        raise EvidenceLedgerBackupError("Unsupported evidence-ledger backup format")
    offset = len(MAGIC)
    iterations = int.from_bytes(blob[offset:offset + 4], "big")
    if iterations != KDF_ITERATIONS:
        raise EvidenceLedgerBackupError("Unsupported evidence-ledger backup KDF parameters")
    salt_start = offset + 4
    salt = blob[salt_start:salt_start + SALT_BYTES]
    nonce_start = salt_start + SALT_BYTES
    nonce = blob[nonce_start:nonce_start + NONCE_BYTES]
    header = blob[:HEADER_BYTES]
    ciphertext = blob[HEADER_BYTES:]
    try:
        return AESGCM(_derive_key(passphrase, salt)).decrypt(nonce, ciphertext, header)
    except Exception:
        raise EvidenceLedgerBackupError("Evidence-ledger backup authentication failed") from None


def backup_ledger(
    source_path: str | os.PathLike[str],
    backup_path: str | os.PathLike[str],
    passphrase: str,
) -> dict[str, Any]:
    """Create a new authenticated encrypted backup of a verified local ledger."""
    secret = _passphrase_bytes(passphrase)
    source = _safe_read(source_path, MAX_LEDGER_BYTES, "source ledger")
    report = _verify_ledger_bytes(source)
    encrypted = _encrypt(source, secret)
    backup = _absolute_local_path(backup_path)
    identity = _write_new(backup, encrypted, "backup archive")
    try:
        written = _safe_read(backup, MAX_BACKUP_BYTES, "backup archive")
        if written != encrypted or _decrypt(written, secret) != source:
            raise EvidenceLedgerBackupError("New backup did not reproduce the verified ledger bytes")
        verified = _verify_ledger_bytes(_decrypt(written, secret))
        if verified.get("last_hash") != report.get("last_hash"):
            raise EvidenceLedgerBackupError("New backup ledger head did not verify")
    except Exception as error:
        _unlink_if_same(backup, identity)
        if isinstance(error, EvidenceLedgerBackupError):
            raise
        raise EvidenceLedgerBackupError("New backup verification failed") from None
    return {
        "status": "backup_created_and_verified",
        "format": "TMRDS-ELB1",
        "encrypted": True,
        "cipher": "AES-256-GCM",
        "kdf": "PBKDF2-HMAC-SHA256",
        "kdf_iterations": KDF_ITERATIONS,
        "entry_count": report["entry_count"],
        "chain_status": report["chain_status"],
        "last_hash": report["last_hash"],
        "backup_bytes": len(encrypted),
        "backup_sha256": hashlib.sha256(encrypted).hexdigest(),
        "publisher_signature_verified": False,
        "patient_data_presence_assessed": False,
    }


def restore_ledger(
    backup_path: str | os.PathLike[str],
    target_path: str | os.PathLike[str],
    passphrase: str,
) -> dict[str, Any]:
    """Authenticate, verify, and restore ledger bytes without overwriting a target."""
    secret = _passphrase_bytes(passphrase)
    encrypted = _safe_read(backup_path, MAX_BACKUP_BYTES, "backup archive")
    plaintext = _decrypt(encrypted, secret)
    report = _verify_ledger_bytes(plaintext)
    target = _absolute_local_path(target_path)
    identity = _write_new(target, plaintext, "restore target")
    try:
        restored = _safe_read(target, MAX_LEDGER_BYTES, "restored ledger")
        if restored != plaintext:
            raise EvidenceLedgerBackupError("Restored ledger bytes do not match the authenticated backup")
        verified = _verify_ledger_bytes(restored)
        if (
            verified.get("last_hash") != report.get("last_hash")
            or verified.get("entry_count") != report.get("entry_count")
            or verified.get("chain_status") != report.get("chain_status")
        ):
            raise EvidenceLedgerBackupError("Restored ledger integrity report changed")
    except Exception as error:
        _unlink_if_same(target, identity)
        if isinstance(error, EvidenceLedgerBackupError):
            raise
        raise EvidenceLedgerBackupError("Restored ledger verification failed") from None
    return {
        "status": "restore_created_and_verified",
        "format": "TMRDS-ELB1",
        "entry_count": verified["entry_count"],
        "chain_status": verified["chain_status"],
        "last_hash": verified["last_hash"],
        "ledger_sha256": hashlib.sha256(restored).hexdigest(),
        "encrypted_backup_authenticated": True,
        "publisher_signature_verified": False,
        "overwrite_performed": False,
        "patient_data_presence_assessed": False,
    }
