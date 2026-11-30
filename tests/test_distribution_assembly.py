"""Cross-platform offline distribution assembler safety contract tests."""
from __future__ import annotations

from pathlib import Path

import pytest

import scripts.assemble_offline_distribution as assembler
from scripts.assemble_offline_distribution import validate_target

from scripts.assemble_offline_distribution import (
    DIRECTORY_MAP,
    FILE_MAP,
    assemble_distribution,
)


def _fixture_repo(root: Path) -> None:
    for source, _ in FILE_MAP:
        path = root / source
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("synthetic-package-fixture\n", encoding="utf-8")
    for source, _ in DIRECTORY_MAP:
        path = root / source
        path.mkdir(parents=True, exist_ok=True)
        (path / "fixture.txt").write_text("synthetic-directory-fixture\n", encoding="utf-8")
    (root / "wheelhouse" / "fixture-1.0-py3-none-any.whl").write_bytes(b"synthetic-wheel")


def test_assembler_copies_only_allowlisted_content_in_sorted_order(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    _fixture_repo(repo)
    (repo / "unlisted-secret.txt").write_text("must not ship", encoding="utf-8")

    result = assemble_distribution(repo, Path("offline-release"))

    assert result["status"] == "assembled_unsigned_package"
    assert result["file_count"] == len(result["files"])
    assert result["files"] == sorted(result["files"])
    output = repo / "offline-release"
    assert (output / "engines/offline_workstation_adapters.py").read_text() == "synthetic-package-fixture\n"
    assert (output / "wheelhouse/fixture-1.0-py3-none-any.whl").read_bytes() == b"synthetic-wheel"
    assert (output / "scripts/generate_offline_sbom.py").is_file()
    assert (output / "engines/evidence_ledger.py").is_file()
    assert (output / "engines/evidence_ledger_backup.py").is_file()
    assert (output / "scripts/evidence_ledger_recovery.py").is_file()
    assert (output / "EVIDENCE-LEDGER-FORMAT.md").is_file()
    assert not (output / "unlisted-secret.txt").exists()


def test_assembler_rejects_symlinked_directory_entries(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    _fixture_repo(repo)
    outside = tmp_path / "outside.txt"
    outside.write_text("outside", encoding="utf-8")
    link = repo / "offline/swarm/escape.txt"
    try:
        link.symlink_to(outside)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink creation is unavailable on this runner")

    with pytest.raises(ValueError, match="Symlinked"):
        assemble_distribution(repo, Path("offline-release"))


def test_assembler_rejects_output_inside_source_and_nonempty_destination(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    _fixture_repo(repo)

    with pytest.raises(ValueError, match="overlap"):
        assemble_distribution(repo, Path("wheelhouse/nested-output"))

    output = repo / "offline-release"
    output.mkdir()
    (output / "keep.txt").write_text("do not overwrite", encoding="utf-8")
    with pytest.raises(ValueError, match="new or empty"):
        assemble_distribution(repo, Path("offline-release"))


def test_assembler_fails_closed_when_required_source_is_missing(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    _fixture_repo(repo)
    (repo / "scripts/distribution_signing.py").unlink()

    with pytest.raises(ValueError, match="missing"):
        assemble_distribution(repo, Path("offline-release"))


def test_assembler_rejects_symlinked_output_path(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    _fixture_repo(repo)
    real_output = tmp_path / "real-output"
    real_output.mkdir()
    output_link = repo / "offline-release"
    try:
        output_link.symlink_to(real_output, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("Directory symlink creation is unavailable on this runner")

    with pytest.raises(ValueError, match="Symlinked package output"):
        assemble_distribution(repo, Path("offline-release"))


def test_assembler_rejects_output_outside_repository_root(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    _fixture_repo(repo)

    with pytest.raises(ValueError, match="child of repository root"):
        assemble_distribution(repo, tmp_path / "outside-release")


def test_target_label_must_match_x64_build_host(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(assembler.sys, "platform", "linux")
    monkeypatch.setattr(assembler.platform, "machine", lambda: "x86_64")
    validate_target("linux-x64")

    monkeypatch.setattr(assembler.sys, "platform", "darwin")
    with pytest.raises(ValueError, match="does not match"):
        validate_target("linux-x64")
