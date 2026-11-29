"""Regression tests for atomic no-replace publication of verified ZIP extractions."""
from __future__ import annotations

import hashlib
from pathlib import Path
import zipfile

import pytest

from scripts import verify_offline_artifact as verifier
from scripts.verify_offline_artifact import (
    ArtifactVerificationError,
    verify_and_extract_artifact,
)


def _archive(path: Path) -> tuple[Path, str]:
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
        bundle.writestr("README.md", b"synthetic research preview\n")
    return path, hashlib.sha256(path.read_bytes()).hexdigest()


def test_destination_created_after_preflight_is_never_replaced(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    archive, digest = _archive(tmp_path / "artifact.zip")
    output = tmp_path / "extracted"
    original_publish = getattr(verifier, "_rename_directory_no_replace", None)
    competitor_won = False

    def race_destination_creation(staging: Path, target: Path) -> None:
        nonlocal competitor_won
        target.mkdir()
        (target / "owner-created.txt").write_text("leave this directory untouched", encoding="utf-8")
        competitor_won = True
        if original_publish is not None:
            original_publish(staging, target)

    monkeypatch.setattr(
        verifier, "_rename_directory_no_replace", race_destination_creation, raising=False
    )

    with pytest.raises(ArtifactVerificationError, match="appeared during publication"):
        verify_and_extract_artifact(archive, digest, output)

    assert competitor_won
    assert output.is_dir()
    assert sorted(path.name for path in output.iterdir()) == ["owner-created.txt"]
    assert (output / "owner-created.txt").read_text(encoding="utf-8") == (
        "leave this directory untouched"
    )


def test_failed_atomic_publication_leaves_no_partial_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    archive, digest = _archive(tmp_path / "artifact.zip")
    output = tmp_path / "extracted"

    def fail_publication(staging: Path, target: Path) -> None:
        raise OSError("injected atomic rename failure")

    monkeypatch.setattr(
        verifier, "_rename_directory_no_replace", fail_publication, raising=False
    )

    with pytest.raises(ArtifactVerificationError, match="could not be published atomically"):
        verify_and_extract_artifact(archive, digest, output)

    assert not output.exists()


def test_extraction_uses_the_exact_archive_bytes_that_were_hashed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    archive, digest = _archive(tmp_path / "artifact.zip")
    output = tmp_path / "extracted"
    original_payload = b"synthetic research preview\n"
    original_inspect = verifier._inspect_archive
    source_mutated = False

    def mutate_source_after_inspection(bundle: zipfile.ZipFile, **kwargs: object):
        nonlocal source_mutated
        inspected = original_inspect(bundle, **kwargs)
        info = inspected[0][0][0]
        data_offset = (
            info.header_offset
            + 30
            + len(info.filename.encode("utf-8"))
            + len(info.extra)
        )
        with archive.open("r+b") as mutable:
            mutable.seek(data_offset)
            first_byte = mutable.read(1)
            assert first_byte
            mutable.seek(data_offset)
            mutable.write(bytes((first_byte[0] ^ 0x01,)))
            mutable.flush()
        source_mutated = True
        return inspected

    monkeypatch.setattr(verifier, "_inspect_archive", mutate_source_after_inspection)

    result = verify_and_extract_artifact(archive, digest, output)

    assert source_mutated
    assert result["sha256"] == digest
    assert hashlib.sha256(archive.read_bytes()).hexdigest() != digest
    assert (output / "README.md").read_bytes() == original_payload
