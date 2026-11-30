#!/usr/bin/env python3
"""Interactive local backup/restore for the generic TMRDS evidence ledger.

Passphrases are read with getpass and are never accepted as command-line
arguments or environment variables. This utility does not handle patient data.
"""
from __future__ import annotations

import argparse
import getpass
import hmac
import json
import sys
from pathlib import Path
import warnings

if __package__ in {None, ""}:
    # Support direct execution from a source checkout and python -m execution.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from engines.evidence_ledger_backup import (
    EvidenceLedgerBackupError,
    backup_ledger,
    restore_ledger,
)


class _SafeArgumentParser(argparse.ArgumentParser):
    """Avoid echoing unknown argument values, which could contain a secret."""

    def error(self, _message: str) -> None:
        self.print_usage(sys.stderr)
        self.exit(2, "Error: invalid command-line arguments; see --help.\n")


def _parser() -> argparse.ArgumentParser:
    parser = _SafeArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    backup = commands.add_parser("backup", help="create a new encrypted ledger backup")
    backup.add_argument("--source", type=Path, required=True, help="local operational ledger JSONL")
    backup.add_argument("--output", type=Path, required=True, help="new backup archive path")

    restore = commands.add_parser("restore", help="restore an encrypted backup to a new file")
    restore.add_argument("--backup", type=Path, required=True, help="local TMRDS-ELB1 archive")
    restore.add_argument("--target", type=Path, required=True, help="new destination ledger JSONL")
    return parser


def _prompt(prompt: str) -> str:
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            return getpass.getpass(prompt)
    except getpass.GetPassWarning:
        raise EvidenceLedgerBackupError(
            "A terminal with passphrase echo disabled is required"
        ) from None
    except OSError:
        raise EvidenceLedgerBackupError(
            "A terminal with passphrase echo disabled is required"
        ) from None
    except (EOFError, KeyboardInterrupt):
        raise EvidenceLedgerBackupError("Passphrase input was cancelled") from None


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "backup":
            secret = _prompt("Backup passphrase (20+ random characters recommended): ")
            confirmation = _prompt("Confirm backup passphrase: ")
            try:
                matches = hmac.compare_digest(
                    secret.encode("utf-8"),
                    confirmation.encode("utf-8"),
                )
            except UnicodeEncodeError:
                raise EvidenceLedgerBackupError("Passphrase encoding is invalid") from None
            if not matches:
                raise EvidenceLedgerBackupError("Passphrase confirmation did not match")
            report = backup_ledger(args.source, args.output, secret)
        else:
            secret = _prompt("Backup passphrase: ")
            report = restore_ledger(args.backup, args.target, secret)

        print(json.dumps(report, sort_keys=True, separators=(",", ":")))
        return 0
    except EvidenceLedgerBackupError as error:
        print(f"Evidence-ledger recovery refused: {error}", file=sys.stderr)
        return 2
    except OSError:
        print("Evidence-ledger recovery failed due to a local filesystem error.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
