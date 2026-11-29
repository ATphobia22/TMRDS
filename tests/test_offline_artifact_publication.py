"""Regression tests for no-replace publication of verified ZIP extractions."""
from __future__ import annotations

import hashlib
from pathlib import Path
import zipfile

import pytest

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
    original_mkdir = Path.mkdir
    competitor_won = False

    def race_destination_creation(self: Path, *args, **kwargs) -> None:
        nonlocal competitor_won
        if self == output and not competitor_won:
            original_mkdir(self, mode=0o755)
            competitor_won = True
            raise FileExistsError("simulated concurrent destination creation")
        original_mkdir(self, *args, **kwargs)

    monkeypatch.setattr(Path, "mkdir", race_destination_creation)

    with pytest.raises(ArtifactVerificationError, match="appeared during extraction"):
        verify_and_extract_artifact(archive, digest, output)

    assert competitor_won
    assert output.is_dir()
    assert list(output.iterdir()) == []
