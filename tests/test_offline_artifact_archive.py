""""Synthetic security tests for verifying and safely extracting CI ZIP artifacts."""
from __future__ import annotations

import hashlib
import os
import stat
import warnings
import zipfile
from pathlib import Path

import pytest

from scripts.verify_offline_artifact import (
    ArtifactVerificationError,
    verify_and_extract_artifact,
)


def _archive(path: Path, entries: list[tuple[str, bytes, int | None]]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
        for name, payload, mode in entries:
            info = zipfile.ZipInfo(name)
            info.compress_type = zipfile.ZIP_DEFLATED
            if mode is not None:
                info.external_attr = mode << 16
            bundle.writestr(info, payload)
    return path


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_verifies_out_of_band_digest_and_extracts_regular_files(tmp_path: Path) -> None:
    archive = _archive(tmp_path / "artifact.zip", [
        ("README.md", b"research-only\n", stat.S_IFREG | 0o644),
        ("wheelhouse/example.whl", b"synthetic wheel bytes", stat.S_IFREG | 0o644),
        ("scripts/", b"", stat.S_IFDIR | 0o755),
        ("scripts/run.py", b"print('local')\n", stat.S_IFREG | 0o755),
    ])
    output = tmp_path / "extracted"

    result = verify_and_extract_artifact(archive, _digest(archive), output)

    assert result["status"] == "artifact_sha256_verified_and_extracted"
    assert result["file_count"] == 3
    assert (output / "README.md").read_bytes() == b"research-only\n"
    assert (output / "wheelhouse/example.whl").read_bytes() == b"synthetic wheel bytes"
    assert (output / "scripts/run.py").read_bytes() == b"print('local')\n"
    assert not (tmp_path / "escape.txt").exists()


def test_rejects_digest_mismatch_before_creating_output(tmp_path: Path) -> None:
    archive = _archive(tmp_path / "artifact.zip", [("file.txt", b"content", None)])
    output = tmp_path / "extracted"

    with pytest.raises(ArtifactVerificationError, match="SHA-256"):
        verify_and_extract_artifact(archive, "0" * 64, output)

    assert not output.exists()


@pytest.mark.parametrize("member", [
    "../escape.txt",
    "/absolute.txt",
    "C:/drive.txt",
    "folder//empty-segment.txt",
    "folder/./dot.txt",
    "folder/../parent.txt",
    "folder/e\u0301.txt",
])
def test_rejects_unsafe_member_paths_without_writing_outside(tmp_path: Path, member: str) -> None:
    archive = _archive(tmp_path / "artifact.zip", [(member, b"bad", None)])
    output = tmp_path / "extracted"

    with pytest.raises(ArtifactVerificationError, match="path"):
        verify_and_extract_artifact(archive, _digest(archive), output)

    assert not output.exists()
    assert not (tmp_path / "escape.txt").exists()



def test_rejects_backslash_in_member_path() -> None:
    from scripts.verify_offline_artifact import _safe_archive_path

    with pytest.raises(ArtifactVerificationError, match="path"):
        _safe_archive_path("folder" + chr(92) + "windows.txt", 0)


@pytest.mark.parametrize("character", ["<", ">", '"', "|", "?", "*"])
@pytest.mark.parametrize("component", ["directory", "filename"])
def test_rejects_windows_forbidden_characters_in_every_path_component(character, component):
    from scripts.verify_offline_artifact import _safe_archive_path

    member = f"bad{character}/file.txt" if component == "directory" else f"folder/bad{character}.txt"
    with pytest.raises(ArtifactVerificationError, match="Windows-invalid"):
        _safe_archive_path(member, 0)


def test_accepts_windows_portable_names_with_supported_punctuation():
    from scripts.verify_offline_artifact import _safe_archive_path

    parts, is_directory = _safe_archive_path("folder/.hidden-file_1+2.txt", 0)
    assert parts == ("folder", ".hidden-file_1+2.txt")
    assert is_directory is False


def test_rejects_symlink_and_special_file_entries(tmp_path: Path) -> None:
    for name, mode, message in [
        ("link", stat.S_IFLNK | 0o777, "symlink"),
        ("fifo", stat.S_IFIFO | 0o600, "special"),
    ]:
        archive = _archive(tmp_path / f"{name}.zip", [(name, b"target", mode)])
        output = tmp_path / f"{name}-out"
        with pytest.raises(ArtifactVerificationError, match=message):
            verify_and_extract_artifact(archive, _digest(archive), output)
        assert not output.exists()


def test_rejects_duplicate_and_case_colliding_names(tmp_path: Path) -> None:
    duplicate = tmp_path / "duplicate.zip"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        _archive(duplicate, [
            ("README.md", b"one", None),
            ("README.md", b"two", None),
        ])
    with pytest.raises(ArtifactVerificationError, match="duplicate"):
        verify_and_extract_artifact(duplicate, _digest(duplicate), tmp_path / "duplicate-out")

    collision = _archive(tmp_path / "case.zip", [
        ("Readme.md", b"one", None),
        ("README.MD", b"two", None),
    ])
    with pytest.raises(ArtifactVerificationError, match="duplicate"):
        verify_and_extract_artifact(collision, _digest(collision), tmp_path / "case-out")


def test_rejects_file_directory_prefix_collisions(tmp_path: Path) -> None:
    archive = _archive(tmp_path / "collision.zip", [
        ("data", b"file", None),
        ("data/child.txt", b"child", None),
    ])
    with pytest.raises(ArtifactVerificationError, match="conflict"):
        verify_and_extract_artifact(archive, _digest(archive), tmp_path / "out")


def test_enforces_archive_file_count_member_and_total_limits(tmp_path: Path) -> None:
    archive = _archive(tmp_path / "limits.zip", [
        ("one.txt", b"12345", None),
        ("two.txt", b"67890", None),
    ])
    digest = _digest(archive)
    with pytest.raises(ArtifactVerificationError, match="file count"):
        verify_and_extract_artifact(archive, digest, tmp_path / "count", max_files=1)
    with pytest.raises(ArtifactVerificationError, match="member size"):
        verify_and_extract_artifact(archive, digest, tmp_path / "member", max_member_bytes=4)
    with pytest.raises(ArtifactVerificationError, match="total uncompressed"):
        verify_and_extract_artifact(archive, digest, tmp_path / "total", max_total_bytes=9)


def test_enforces_compression_ratio_limit(tmp_path: Path) -> None:
    archive = _archive(tmp_path / "ratio.zip", [("zeros.bin", b"0" * 100_000, None)])
    with pytest.raises(ArtifactVerificationError, match="compression ratio"):
        verify_and_extract_artifact(
            archive, _digest(archive), tmp_path / "out", max_compression_ratio=2
        )


def test_rejects_corrupt_member_crc_even_when_archive_digest_matches(tmp_path: Path) -> None:
    archive = tmp_path / "crc.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_STORED) as bundle:
        bundle.writestr("payload.txt", b"integrity-check")
    raw = archive.read_bytes()
    archive.write_bytes(raw.replace(b"integrity-check", b"integrity-checX", 1))

    with pytest.raises(ArtifactVerificationError, match="CRC|corrupt|invalid"):
        verify_and_extract_artifact(archive, _digest(archive), tmp_path / "out")


def test_refuses_existing_destination_and_symlinked_archive(tmp_path: Path) -> None:
    archive = _archive(tmp_path / "artifact.zip", [("file.txt", b"content", None)])
    output = tmp_path / "existing"
    output.mkdir()
    with pytest.raises(ArtifactVerificationError, match="already exists"):
        verify_and_extract_artifact(archive, _digest(archive), output)

    alias = tmp_path / "alias.zip"
    try:
        alias.symlink_to(archive)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink creation is unavailable on this runner")
    with pytest.raises(ArtifactVerificationError, match="symlink"):
        verify_and_extract_artifact(alias, _digest(archive), tmp_path / "alias-out")


def test_rejects_non_finite_or_non_integer_resource_limits(tmp_path: Path) -> None:
    archive = _archive(tmp_path / "limits.zip", [("file.txt", b"ok", None)])
    digest = _digest(archive)
    with pytest.raises(ArtifactVerificationError, match="finite positive"):
        verify_and_extract_artifact(
            archive, digest, tmp_path / "nan", max_compression_ratio=float("nan")
        )
    with pytest.raises(ArtifactVerificationError, match="positive integer"):
        verify_and_extract_artifact(archive, digest, tmp_path / "float", max_files=1.5)


def test_rejects_excessive_central_directory_entry_count_before_zip_parser(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from scripts import verify_offline_artifact as verifier

    archive = tmp_path / "many-entries.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_STORED) as bundle:
        for index in range(1027):
            bundle.writestr(f"files/{index:04d}.txt", b"x")
    digest = _digest(archive)
    parser_called = False

    def forbidden_zip_parser(*args, **kwargs):
        nonlocal parser_called
        parser_called = True
        raise AssertionError("ZIP parser must not load an over-limit central directory")

    monkeypatch.setattr(verifier.zipfile, "ZipFile", forbidden_zip_parser)
    with pytest.raises(ArtifactVerificationError, match="entry count"):
        verify_and_extract_artifact(
            archive, digest, tmp_path / "many-out", max_files=1
        )
    assert parser_called is False


def test_rejects_oversized_central_directory_before_zip_parser(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from scripts import verify_offline_artifact as verifier

    archive = _archive(
        tmp_path / "large-central-directory.zip",
        [("a" * 128 + ".txt", b"x", None)],
    )
    digest = _digest(archive)
    parser_called = False

    def forbidden_zip_parser(*args, **kwargs):
        nonlocal parser_called
        parser_called = True
        raise AssertionError("ZIP parser must not load an oversized central directory")

    monkeypatch.setattr(verifier.zipfile, "ZipFile", forbidden_zip_parser)
    with pytest.raises(
        ArtifactVerificationError, match="central directory exceeds"
    ):
        verify_and_extract_artifact(
            archive,
            digest,
            tmp_path / "large-central-directory-out",
            max_central_directory_bytes=64,
        )
    assert parser_called is False


def test_preflight_finds_real_eocd_when_comment_contains_signature(tmp_path: Path) -> None:
    from scripts import verify_offline_artifact as verifier

    archive = _archive(tmp_path / "comment.zip", [("README.md", b"safe", None)])
    with zipfile.ZipFile(archive, "a") as bundle:
        bundle.comment = b"comment contains PK\x05\x06 bytes but is not an EOCD"

    with archive.open("rb") as stream:
        entries, central_bytes = verifier._preflight_zip_directory(
            stream, max_entries=10, max_central_directory_bytes=1024
        )

    assert entries == 1
    assert central_bytes > 0


def test_rejects_zip64_eocd_sentinel_before_zip_parser(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from scripts import verify_offline_artifact as verifier

    archive = _archive(tmp_path / "zip64-sentinel.zip", [("file.txt", b"safe", None)])
    raw = bytearray(archive.read_bytes())
    eocd = raw.rfind(b"PK\x05\x06")
    assert eocd >= 0
    raw[eocd + 8 : eocd + 12] = b"\xff\xff\xff\xff"
    archive.write_bytes(raw)
    digest = _digest(archive)
    parser_called = False

    def forbidden_zip_parser(*args, **kwargs):
        nonlocal parser_called
        parser_called = True
        raise AssertionError("ZIP parser must not load ZIP64 metadata")

    monkeypatch.setattr(verifier.zipfile, "ZipFile", forbidden_zip_parser)
    with pytest.raises(ArtifactVerificationError, match="ZIP64"):
        verify_and_extract_artifact(archive, digest, tmp_path / "zip64-out")
    assert parser_called is False

def test_rejects_underreported_central_directory_count_before_zip_parser(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An EOCD count must not hide more central-directory records from the preflight."""
    import struct

    from scripts import verify_offline_artifact as verifier

    archive = tmp_path / "underreported-count.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_STORED) as bundle:
        for index in range(2):
            bundle.writestr(f"files/{index:04d}.txt", b"x")

    raw = bytearray(archive.read_bytes())
    eocd = raw.rfind(b"PK\x05\x06")
    assert eocd >= 0
    raw[eocd + 8 : eocd + 12] = struct.pack("<HH", 1, 1)
    archive.write_bytes(raw)
    digest = _digest(archive)
    parser_called = False

    def forbidden_zip_parser(*args, **kwargs):
        nonlocal parser_called
        parser_called = True
        raise AssertionError("ZIP parser must not load a mismatched central directory")

    monkeypatch.setattr(verifier.zipfile, "ZipFile", forbidden_zip_parser)
    with pytest.raises(ArtifactVerificationError, match="entry count"):
        verify_and_extract_artifact(archive, digest, tmp_path / "underreported-out")
    assert parser_called is False


def test_underreported_eocd_count_cannot_bypass_pre_parser_entry_limit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A forged small EOCD count must not permit an oversized central directory."""
    import struct

    from scripts import verify_offline_artifact as verifier

    archive = tmp_path / "underreported-over-limit.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_STORED) as bundle:
        for index in range(1027):
            bundle.writestr(f"files/{index:04d}.txt", b"x")

    raw = bytearray(archive.read_bytes())
    eocd = raw.rfind(b"PK\x05\x06")
    assert eocd >= 0
    raw[eocd + 8 : eocd + 12] = struct.pack("<HH", 1, 1)
    archive.write_bytes(raw)
    digest = _digest(archive)
    parser_called = False

    def forbidden_zip_parser(*args, **kwargs):
        nonlocal parser_called
        parser_called = True
        raise AssertionError("ZIP parser must not load an over-limit central directory")

    monkeypatch.setattr(verifier.zipfile, "ZipFile", forbidden_zip_parser)
    with pytest.raises(ArtifactVerificationError, match="entry count"):
        verify_and_extract_artifact(
            archive, digest, tmp_path / "underreported-limit-out", max_files=1
        )
    assert parser_called is False

def test_rejects_zip64_extra_field_before_zip_parser(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The bounded classic-ZIP verifier rejects ZIP64 entry metadata, not only EOCD sentinels."""
    import struct

    from scripts import verify_offline_artifact as verifier

    archive = tmp_path / "zip64-extra.zip"
    info = zipfile.ZipInfo("file.txt")
    info.extra = struct.pack("<HHQ", 0x0001, 8, 0)
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_STORED) as bundle:
        bundle.writestr(info, b"safe")
    digest = _digest(archive)
    parser_called = False

    def forbidden_zip_parser(*args, **kwargs):
        nonlocal parser_called
        parser_called = True
        raise AssertionError("ZIP parser must not load ZIP64 entry metadata")

    monkeypatch.setattr(verifier.zipfile, "ZipFile", forbidden_zip_parser)
    with pytest.raises(ArtifactVerificationError, match="ZIP64"):
        verify_and_extract_artifact(archive, digest, tmp_path / "zip64-extra-out")
    assert parser_called is False


@pytest.mark.skipif(os.name != "posix", reason="POSIX directory permission semantics")
@pytest.mark.parametrize("mode", [0o770, 0o777])
def test_rejects_group_or_world_writable_non_sticky_output_parent(
    tmp_path: Path, mode: int
) -> None:
    """Do not stage verified files beneath a shared writable directory without sticky protection."""
    archive = _archive(tmp_path / "artifact.zip", [("file.txt", b"content", None)])
    parent = tmp_path / "unsafe-parent"
    parent.mkdir()
    parent.chmod(mode)
    try:
        with pytest.raises(ArtifactVerificationError, match="group/world-writable"):
            verify_and_extract_artifact(archive, _digest(archive), parent / "extracted")
        assert not (parent / "extracted").exists()
    finally:
        parent.chmod(0o700)


@pytest.mark.skipif(os.name != "posix", reason="POSIX directory permission semantics")
def test_allows_sticky_shared_output_parent(tmp_path: Path) -> None:
    """A sticky shared directory protects entries owned by the extracting user."""
    archive = _archive(tmp_path / "artifact.zip", [("file.txt", b"content", None)])
    parent = tmp_path / "sticky-parent"
    parent.mkdir()
    parent.chmod(0o1777)
    try:
        result = verify_and_extract_artifact(archive, _digest(archive), parent / "extracted")
        assert result["status"] == "artifact_sha256_verified_and_extracted"
        assert (parent / "extracted" / "file.txt").read_bytes() == b"content"
    finally:
        parent.chmod(0o700)


@pytest.mark.skipif(os.name != "posix", reason="POSIX directory permission semantics")
def test_rejects_group_writable_ancestor_of_output_parent(tmp_path: Path) -> None:
    """A private leaf cannot make a replaceable ancestor safe."""
    archive = _archive(tmp_path / "artifact.zip", [("file.txt", b"content", None)])
    ancestor = tmp_path / "unsafe-ancestor"
    ancestor.mkdir()
    ancestor.chmod(0o770)
    parent = ancestor / "private-parent"
    parent.mkdir()
    parent.chmod(0o700)
    try:
        with pytest.raises(ArtifactVerificationError, match="group/world-writable"):
            verify_and_extract_artifact(archive, _digest(archive), parent / "extracted")
        assert not (parent / "extracted").exists()
    finally:
        ancestor.chmod(0o700)
