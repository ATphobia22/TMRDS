"""Encrypted local evidence-ledger backup/restore regression contracts."""
from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from engines.evidence_ledger import EvidenceLedger
from engines.evidence_ledger_backup import (
    EvidenceLedgerBackupError,
    backup_ledger,
    restore_ledger,
)

PASSPHRASE = "local-recovery-passphrase-2026"


def populated_ledger(path: Path) -> EvidenceLedger:
    ledger = EvidenceLedger(str(path))
    for count in range(1, 4):
        ledger.append({
            "record_type": "synthetic_research_run",
            "payload": {"count": count},
        })
    return ledger


def legacy_prefix_ledger(path: Path) -> EvidenceLedger:
    ledger = EvidenceLedger(str(path))
    legacy = {
        "ts": "2026-01-01T00:00:00Z",
        "record_type": "legacy_synthetic_run",
        "payload": {"count": 1},
    }
    legacy["content_hash"] = ledger.content_hash(legacy)
    path.write_text(json.dumps(legacy, separators=(",", ":")) + "\n", encoding="utf-8")
    ledger.append({"record_type": "synthetic_v2_run", "payload": {"count": 2}})
    return ledger


def test_encrypted_backup_restore_preserves_exact_v2_ledger_bytes_and_head(tmp_path):
    source = tmp_path / "evidence_ledger.jsonl"
    ledger = populated_ledger(source)
    original = source.read_bytes()
    backup = tmp_path / "evidence-ledger.tmrdsbak"
    restored_path = tmp_path / "restored-evidence-ledger.jsonl"

    created = backup_ledger(source, backup, PASSPHRASE)

    assert created["status"] == "backup_created_and_verified"
    assert created["encrypted"] is True
    assert created["entry_count"] == 3
    assert created["chain_status"] == "VERIFIED"
    assert created["publisher_signature_verified"] is False
    assert created["patient_data_presence_assessed"] is False
    assert backup.read_bytes().startswith(b"TMRDS-ELB1")
    assert PASSPHRASE.encode() not in backup.read_bytes()

    restored = restore_ledger(backup, restored_path, PASSPHRASE)

    assert restored_path.read_bytes() == original
    assert restored["status"] == "restore_created_and_verified"
    assert restored["last_hash"] == ledger.verify()["last_hash"]
    assert restored["entry_count"] == 3
    assert restored["encrypted_backup_authenticated"] is True
    assert restored["publisher_signature_verified"] is False
    assert restored["overwrite_performed"] is False
    assert EvidenceLedger(str(restored_path)).verify()["valid"] is True


def test_legacy_prefix_and_v2_suffix_survive_backup_restore(tmp_path):
    source = tmp_path / "legacy-ledger.jsonl"
    ledger = legacy_prefix_ledger(source)
    backup = tmp_path / "legacy.tmrdsbak"
    restored_path = tmp_path / "restored-legacy.jsonl"

    created = backup_ledger(source, backup, PASSPHRASE)
    restored = restore_ledger(backup, restored_path, PASSPHRASE)

    assert created["chain_status"] == "PARTIAL_LEGACY_PREFIX"
    assert restored["chain_status"] == "PARTIAL_LEGACY_PREFIX"
    assert restored_path.read_bytes() == source.read_bytes()
    assert EvidenceLedger(str(restored_path)).verify()["last_hash"] == ledger.verify()["last_hash"]


def test_empty_ledger_can_be_backed_up_and_restored(tmp_path):
    source = tmp_path / "empty.jsonl"
    source.write_bytes(b"")
    backup = tmp_path / "empty.tmrdsbak"
    restored = tmp_path / "empty-restored.jsonl"

    created = backup_ledger(source, backup, PASSPHRASE)
    result = restore_ledger(backup, restored, PASSPHRASE)

    assert created["entry_count"] == result["entry_count"] == 0
    assert result["last_hash"] is None
    assert restored.read_bytes() == b""


def test_wrong_passphrase_and_ciphertext_tampering_fail_closed(tmp_path):
    source = tmp_path / "ledger.jsonl"
    populated_ledger(source)
    backup = tmp_path / "backup.tmrdsbak"
    backup_ledger(source, backup, PASSPHRASE)

    with pytest.raises(EvidenceLedgerBackupError, match="authentication failed"):
        restore_ledger(backup, tmp_path / "wrong.jsonl", "wrong-password-long")
    assert not (tmp_path / "wrong.jsonl").exists()

    damaged = bytearray(backup.read_bytes())
    damaged[-1] ^= 1
    backup.write_bytes(damaged)
    with pytest.raises(EvidenceLedgerBackupError, match="authentication failed"):
        restore_ledger(backup, tmp_path / "tampered.jsonl", PASSPHRASE)
    assert not (tmp_path / "tampered.jsonl").exists()


def test_corrupt_source_ledger_cannot_be_backed_up(tmp_path):
    source = tmp_path / "ledger.jsonl"
    populated_ledger(source)
    source.write_bytes(source.read_bytes().replace(b'"count":1', b'"count":9'))

    with pytest.raises(EvidenceLedgerBackupError, match="integrity verification"):
        backup_ledger(source, tmp_path / "backup.tmrdsbak", PASSPHRASE)
    assert not (tmp_path / "backup.tmrdsbak").exists()


def test_restore_refuses_to_overwrite_existing_target(tmp_path):
    source = tmp_path / "ledger.jsonl"
    populated_ledger(source)
    backup = tmp_path / "backup.tmrdsbak"
    backup_ledger(source, backup, PASSPHRASE)
    target = tmp_path / "existing.jsonl"
    target.write_text("preserve-existing-content", encoding="utf-8")

    with pytest.raises(EvidenceLedgerBackupError, match="overwrite"):
        restore_ledger(backup, target, PASSPHRASE)
    assert target.read_text(encoding="utf-8") == "preserve-existing-content"


def test_backup_refuses_to_overwrite_existing_archive(tmp_path):
    source = tmp_path / "ledger.jsonl"
    populated_ledger(source)
    target = tmp_path / "existing.tmrdsbak"
    target.write_text("preserve-existing-content", encoding="utf-8")

    with pytest.raises(EvidenceLedgerBackupError, match="overwrite"):
        backup_ledger(source, target, PASSPHRASE)
    assert target.read_text(encoding="utf-8") == "preserve-existing-content"


@pytest.mark.parametrize("value", ["short", "", None])
def test_short_or_missing_passphrase_is_rejected_before_io(tmp_path, value):
    with pytest.raises(EvidenceLedgerBackupError, match="12 characters"):
        backup_ledger(tmp_path / "missing.jsonl", tmp_path / "backup.tmrdsbak", value)


def test_symlink_source_and_backup_are_rejected(tmp_path):
    source = tmp_path / "ledger.jsonl"
    populated_ledger(source)
    source_link = tmp_path / "ledger-link.jsonl"
    try:
        source_link.symlink_to(source)
    except (OSError, NotImplementedError):
        pytest.skip("symlink creation is unavailable on this runner")

    with pytest.raises(EvidenceLedgerBackupError, match="Symlink"):
        backup_ledger(source_link, tmp_path / "backup.tmrdsbak", PASSPHRASE)

    backup = tmp_path / "backup.tmrdsbak"
    backup_ledger(source, backup, PASSPHRASE)
    backup_link = tmp_path / "backup-link.tmrdsbak"
    backup_link.symlink_to(backup)
    with pytest.raises(EvidenceLedgerBackupError, match="Symlink"):
        restore_ledger(backup_link, tmp_path / "restored.jsonl", PASSPHRASE)


def test_hard_link_source_is_rejected(tmp_path):
    source = tmp_path / "ledger.jsonl"
    populated_ledger(source)
    second_name = tmp_path / "second-name.jsonl"
    try:
        os.link(source, second_name)
    except OSError:
        pytest.skip("hard links are unavailable on this runner")

    with pytest.raises(EvidenceLedgerBackupError, match="single-link"):
        backup_ledger(source, tmp_path / "backup.tmrdsbak", PASSPHRASE)


def test_network_paths_and_parent_symlinks_are_rejected(tmp_path):
    source = tmp_path / "ledger.jsonl"
    populated_ledger(source)
    with pytest.raises(EvidenceLedgerBackupError, match="Network paths"):
        backup_ledger(Path("//server/share/ledger.jsonl"), tmp_path / "backup.tmrdsbak", PASSPHRASE)

    outside = tmp_path / "outside"
    outside.mkdir()
    alias = tmp_path / "alias"
    try:
        alias.symlink_to(outside, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("directory symlink creation is unavailable on this runner")

    with pytest.raises(EvidenceLedgerBackupError, match="Symlink"):
        backup_ledger(source, alias / "backup.tmrdsbak", PASSPHRASE)



def test_backup_and_restore_verify_ledger_bytes_without_temporary_plaintext_files(monkeypatch, tmp_path):
    import tempfile

    source = tmp_path / "ledger.jsonl"
    ledger = populated_ledger(source)
    original = source.read_bytes()
    backup = tmp_path / "ledger.tmrdsbak"
    restored = tmp_path / "restored.jsonl"

    def reject_temporary_directory(*_args, **_kwargs):
        raise AssertionError("ledger plaintext must not be written to a temporary directory")

    monkeypatch.setattr(tempfile, "TemporaryDirectory", reject_temporary_directory)

    created = backup_ledger(source, backup, PASSPHRASE)
    restored_report = restore_ledger(backup, restored, PASSPHRASE)

    assert restored.read_bytes() == original
    assert created["last_hash"] == ledger.verify()["last_hash"]
    assert restored_report["last_hash"] == created["last_hash"]
    assert restored_report["entry_count"] == created["entry_count"]


def test_evidence_ledger_verify_bytes_matches_file_verification(monkeypatch, tmp_path):
    source = tmp_path / "ledger.jsonl"
    ledger = populated_ledger(source)
    raw = source.read_bytes()
    expected = ledger.verify()

    def reject_path_reads(*_args, **_kwargs):
        raise AssertionError("byte verification must not read a filesystem path")

    monkeypatch.setattr(Path, "read_bytes", reject_path_reads)

    assert EvidenceLedger.verify_bytes(raw) == expected


@pytest.mark.parametrize("payload", [None, "not-bytes", bytearray(b"")])
def test_evidence_ledger_verify_bytes_rejects_non_bytes(payload):
    with pytest.raises(ValueError, match="bytes"):
        EvidenceLedger.verify_bytes(payload)
