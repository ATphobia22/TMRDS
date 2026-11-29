"""Interactive evidence-ledger recovery CLI contracts; all fixtures are synthetic."""
from __future__ import annotations

import json
import warnings
from pathlib import Path

import pytest

from engines.evidence_ledger import EvidenceLedger
from scripts import evidence_ledger_recovery as cli


PASSPHRASE = "synthetic-local-recovery-passphrase-2026"


def _ledger(path: Path) -> EvidenceLedger:
    ledger = EvidenceLedger(str(path))
    ledger.append({"record_type": "synthetic_recovery_test", "count": 1})
    return ledger


def _prompt_values(monkeypatch, values):
    prompts = iter(values)
    seen = []

    def fake_getpass(prompt):
        seen.append(prompt)
        return next(prompts)

    monkeypatch.setattr(cli.getpass, "getpass", fake_getpass)
    return seen


def test_backup_command_prompts_twice_and_emits_nonsecret_report(tmp_path, monkeypatch, capsys):
    source = tmp_path / "ledger.jsonl"
    _ledger(source)
    archive = tmp_path / "ledger.tmrdsbak"
    prompts = _prompt_values(monkeypatch, [PASSPHRASE, PASSPHRASE])

    assert cli.main(["backup", "--source", str(source), "--output", str(archive)]) == 0

    captured = capsys.readouterr()
    report = json.loads(captured.out)
    assert report["status"] == "backup_created_and_verified"
    assert report["encrypted"] is True
    assert len(prompts) == 2
    assert archive.exists()
    assert PASSPHRASE not in captured.out + captured.err


def test_backup_confirmation_mismatch_does_not_create_archive(tmp_path, monkeypatch, capsys):
    source = tmp_path / "ledger.jsonl"
    _ledger(source)
    archive = tmp_path / "ledger.tmrdsbak"
    _prompt_values(monkeypatch, [PASSPHRASE, "different-local-recovery-passphrase"])

    assert cli.main(["backup", "--source", str(source), "--output", str(archive)]) == 2

    captured = capsys.readouterr()
    assert "confirmation did not match" in captured.err
    assert not archive.exists()
    assert PASSPHRASE not in captured.out + captured.err


def test_restore_command_prompts_once_and_preserves_verified_ledger(tmp_path, monkeypatch, capsys):
    source = tmp_path / "ledger.jsonl"
    ledger = _ledger(source)
    from engines.evidence_ledger_backup import backup_ledger

    archive = tmp_path / "ledger.tmrdsbak"
    backup_ledger(source, archive, PASSPHRASE)
    target = tmp_path / "restored.jsonl"
    prompts = _prompt_values(monkeypatch, [PASSPHRASE])

    assert cli.main(["restore", "--backup", str(archive), "--target", str(target)]) == 0

    captured = capsys.readouterr()
    report = json.loads(captured.out)
    assert report["status"] == "restore_created_and_verified"
    assert report["last_hash"] == ledger.verify()["last_hash"]
    assert target.read_bytes() == source.read_bytes()
    assert len(prompts) == 1
    assert PASSPHRASE not in captured.out + captured.err


def test_cancelled_prompt_fails_without_creating_backup(tmp_path, monkeypatch, capsys):
    source = tmp_path / "ledger.jsonl"
    _ledger(source)
    archive = tmp_path / "ledger.tmrdsbak"

    def cancelled(_prompt):
        raise KeyboardInterrupt

    monkeypatch.setattr(cli.getpass, "getpass", cancelled)
    assert cli.main(["backup", "--source", str(source), "--output", str(archive)]) == 2
    assert "cancelled" in capsys.readouterr().err.lower()
    assert not archive.exists()


def test_cli_help_does_not_offer_plaintext_passphrase_argument(capsys):
    with pytest.raises(SystemExit) as exit_info:
        cli.main(["backup", "--help"])
    assert exit_info.value.code == 0
    help_text = capsys.readouterr().out
    assert "--source" in help_text
    assert "--output" in help_text
    assert "--passphrase" not in help_text

def test_insecure_echo_fallback_is_rejected_before_backup_io(tmp_path, monkeypatch, capsys):
    source = tmp_path / "ledger.jsonl"
    _ledger(source)
    archive = tmp_path / "ledger.tmrdsbak"

    def echo_fallback(_prompt):
        warnings.warn("terminal echo cannot be disabled", cli.getpass.GetPassWarning)
        return PASSPHRASE

    monkeypatch.setattr(cli.getpass, "getpass", echo_fallback)
    assert cli.main(["backup", "--source", str(source), "--output", str(archive)]) == 2
    captured = capsys.readouterr()
    assert "echo disabled" in captured.err
    assert PASSPHRASE not in captured.out + captured.err
    assert not archive.exists()

def test_unknown_argument_does_not_echo_possible_passphrase(tmp_path, capsys):
    with pytest.raises(SystemExit) as exit_info:
        cli.main([
            "backup",
            "--source", str(tmp_path / "ledger.jsonl"),
            "--output", str(tmp_path / "ledger.tmrdsbak"),
            "--passphrase", PASSPHRASE,
        ])
    captured = capsys.readouterr()
    assert exit_info.value.code == 2
    assert "invalid command-line arguments" in captured.err
    assert PASSPHRASE not in captured.out + captured.err
    assert not (tmp_path / "ledger.tmrdsbak").exists()

def test_unavailable_terminal_fails_closed_without_backup_io(tmp_path, monkeypatch, capsys):
    source = tmp_path / "ledger.jsonl"
    _ledger(source)
    archive = tmp_path / "ledger.tmrdsbak"

    def unavailable(_prompt):
        raise OSError("no controlling terminal")

    monkeypatch.setattr(cli.getpass, "getpass", unavailable)
    assert cli.main(["backup", "--source", str(source), "--output", str(archive)]) == 2
    assert "terminal with passphrase echo disabled" in capsys.readouterr().err
    assert not archive.exists()
