# Local EvidenceLedger format and integrity contract

## Purpose

`engines/evidence_ledger.py` provides a local JSONL execution/provenance log for bounded research workflows. It is not the authoritative biomedical evidence database, a clinical record, a digital signature system, or a trusted timestamp service.

## Record format

New entries use schema version 2:

- `schema_version`: integer `2`
- `ts`: UTC ISO-8601 write time
- `previous_hash`: SHA-256 of the immediately preceding entry, or 64 zeroes for the first entry
- caller-supplied operational metadata
- `content_hash`: SHA-256 of canonical JSON for all preceding fields, excluding `content_hash`

Canonical JSON sorts object keys, uses compact separators, UTF-8, and rejects NaN/Infinity and non-JSON values. The writer serializes same-process and cross-process appends with a sidecar OS lock, appends one JSONL record, flushes it, and calls `fsync`.

## Verification and compatibility

- `verify()` reads the complete file and checks every record before reporting success.
- `EvidenceLedger.verify_bytes(raw)` applies the same canonical v1/v2 parser directly to an immutable `bytes` snapshot. It performs no path reads, directory creation, locking, or temporary-file I/O; backup/restore uses it to verify the exact bytes already captured by the bounded file reader.
- V2 entries must link to the preceding record hash; edits, reordering, and interior deletion break verification.
- Existing v1 entries are verified using the original v1 serialization. A new v2 record anchors to the last valid v1 hash. The report labels this as `PARTIAL_LEGACY_PREFIX`; it does not pretend the legacy prefix had a hash chain.
- Malformed JSON, invalid UTF-8, blank lines, incomplete final lines, unsupported versions, mismatched hashes, and broken links fail closed.
- `append()` verifies the complete existing ledger before writing. It refuses to extend a corrupt file.
- `recent()` also verifies the full ledger; it never silently skips corrupt entries.
- `status()` reports `INTEGRITY_ERROR` rather than `READY` if verification fails.

## Security and privacy limitations

A SHA-256 chain detects accidental or unsophisticated modification of records when the current head is trusted. It does **not** prevent an attacker with write access from rewriting the whole file and recomputing every hash. It also cannot detect deletion of the final records unless the latest head hash is anchored independently.

For stronger audit evidence, export and sign the ledger head in a separately controlled system, protect the signing key outside this host, and retain immutable backups. Do not describe the local JSONL file as WORM storage, non-repudiation, or cryptographic proof of who created a record.

Never put PHI, patient identifiers, free-text clinical notes, genomic values, raw FHIR resources, credentials, or patient-linked packet hashes into this generic ledger. Keep private clinical context in an explicitly authorized, access-controlled local data store with encryption, retention, and deletion controls. The QRCE research orchestrator writes operational counts only; its patient reference, problem description, and packet hash are excluded from the ledger.

Newly created ledger files use restrictive owner-only permissions where supported. Existing file permissions, host encryption, backups, access controls, retention, and deletion remain operator responsibilities. The ledger is local by default and performs no network transmission.

## Encrypted local backup and restore (format TMRDS-ELB1)

```python
from getpass import getpass
from engines.evidence_ledger_backup import backup_ledger, restore_ledger

secret = getpass("Recovery passphrase: ")
backup_ledger(
    "data/research/evidence_ledger.jsonl",
    "recovery/evidence-ledger.tmrdsbak",
    secret,
)
# Restore only to a new path; existing targets are never overwritten.
restore_ledger(
    "recovery/evidence-ledger.tmrdsbak",
    "recovery/restored-evidence-ledger.jsonl",
    secret,
)
```

The engines/evidence_ledger_backup.py module implements a bounded, local-only encrypted backup for the generic operational evidence ledger. It is not a general workstation/profile backup and must not be used to package patient records, DICOM studies, genomic files, credentials, or other clinical data.

- Format identifier: TMRDS-ELB1; unknown versions and KDF parameters are rejected.
- Encryption: AES-256-GCM with a 96-bit random nonce and authenticated header.
- Key derivation: PBKDF2-HMAC-SHA256, 600,000 iterations, 128-bit random salt.
- Maximum plaintext ledger size: 64 MiB. The format has a fixed header and authenticated ciphertext/tag.
- A passphrase of at least 12 characters is required for compatibility; operators should use a randomly generated, unique passphrase of at least 20 characters and store it in an approved local password manager. The passphrase is never stored in the archive. There is no recovery path if it is lost.
- Backup reads a single-link regular local file, rejects network paths, symlinks/reparse points and symlinked parent components, and verifies the exact captured ledger bytes using `EvidenceLedger.verify_bytes()` before encryption.
- Restore authenticates/decrypts before creating a destination, verifies the ledger chain, creates a new owner-restricted file where POSIX permissions apply, then re-reads and verifies the restored bytes and ledger head. Existing destinations are refused; no overwrite mode exists.
- POSIX reads/writes use descriptor-relative parent traversal and no-follow opens where supported. Windows checks reparse points and opened-handle/path identity, but inherited NTFS ACLs remain the operator's responsibility.
- The backup and restore results explicitly report publisher_signature_verified=false. Passphrase-based authenticated encryption is not an Ed25519 publisher signature, trusted timestamp, immutable backup, or independent provenance anchor.
- patient_data_presence_assessed=false means the module does not inspect or classify ledger contents. The generic ledger contract prohibits PHI; operators must not put PHI into it.
- Ledger snapshot verification is performed entirely in memory. The captured plaintext ledger bytes are not staged in a temporary file or directory for integrity verification. Host encryption, access control, retention, off-host recovery custody and deletion remain operator responsibilities.

The regression suite in `tests/test_evidence_ledger_backup.py` uses synthetic ledger entries. It covers v2 and legacy-prefix preservation, empty ledgers, wrong passphrases, ciphertext tampering, corrupt source rejection, overwrite refusal, short passphrases, symlinks, hard links, network paths, parent symlinks, byte-verifier equivalence, and backup/restore execution with temporary-directory creation prohibited. These tests establish software behavior only; they do not establish recovery-point objectives, disaster-recovery readiness, clinical-data backup suitability, or regulatory compliance.


## Interactive local recovery CLI

The source-checkout utility `scripts/evidence_ledger_recovery.py` wraps the backup/restore functions without accepting secrets in command-line arguments or environment variables. It uses the terminal's non-echoing `getpass` prompt; a `GetPassWarning` echo fallback is treated as an error, invalid argument values are not echoed, and backup requires a second confirmation prompt. The command prints a non-secret JSON verification report only.

Create a backup:

```powershell
py -3.11 scripts/evidence_ledger_recovery.py backup --source .\data\research\evidence_ledger.jsonl --output .\recovery\evidence-ledger.tmrdsbak
```

Restore to a new file (existing targets are refused):

```powershell
py -3.11 scripts/evidence_ledger_recovery.py restore --backup .\recovery\evidence-ledger.tmrdsbak --target .\recovery\restored-evidence-ledger.jsonl
```

On Linux, use `python3.11` in place of `py -3.11`. The CLI requires the project environment to provide the already-pinned `cryptography` dependency. Do not put the passphrase in a shell history, command argument, environment variable, script, CI secret, or log. If the terminal cannot provide a protected prompt, the command fails rather than reading a secret from an unsafe source.

The CLI is source-checkout-only at this checkpoint. It has not yet been added to the portable Windows/Linux wheelhouse allowlist; do not assume the existing offline artifact contains this command or the encrypted-ledger modules.

## Windows recovery regression job

The `windows-evidence-ledger-recovery` job in the existing `.github/workflows/ci.yml` runs the ledger integrity, encrypted backup/restore, and CLI regression suites on Windows x64 with Python 3.11. It installs the pinned `cryptography==50.0.2` and `pytest==9.2.0` wheels and invokes the CLI help entry point. Symlink tests may be skipped only when the runner cannot create the required link; this is reported by pytest and is not treated as equivalent to a passing symlink test.

These hosted tests establish Windows Python behavior for synthetic operational ledgers. They do not establish NTFS ACL policy, endpoint protection, full workstation backup, recovery-point objectives, or disaster-recovery readiness.
