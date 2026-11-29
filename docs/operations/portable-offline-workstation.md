# TMRDS portable offline workstation — actual optional biomedical readers

**Status:** Windows and Linux x86_64 / Python 3.11 **technical research preview workflows**, with unsigned CI artifacts and operator-managed Ed25519 package-signing support. A platform is supported only after its packaging job succeeds on the exact release candidate. These are portable Python wheelhouse bundles, not standalone installers. TMRDS is NOT a ready-to-use clinical diagnostic product or FDA-cleared device. No current release demonstrates accurate automated MRI/CT interpretation, drug efficacy, gene-editing recommendations, or differential diagnosis.

## Locally executed open-source components

| Component | Fixed installation | Actual bounded operation |
|---|---|---|
| pydicom | 3.0.2 | Local DICOM Part-10 metadata, optionally uncompressed MR/CT pixel min/max/mean and CT modality LUT |
| Biopython | 1.88 | Local FASTA/FASTQ sequence count, bases, GC fraction, FASTQ Q20 flags |
| RDKit | 2026.9.2 | Local SMILES and SDF parsing, molecular weight, logP, H-bond and polar surface descriptors |
| pypdf | 7.1.0 | Local PDF page/text-extraction counts (no OCR, no returned full text) |
| Python standard library | Python 3.11 | FHIR Observation/Bundle structure, CSV/TSV lab row/units counts |
| Grover statevector module | repository code | Reproducible six-plane synthetic research coverage experiment, not quantum hardware |

These are actual conditional imports and callable readers in `engines/offline_workstation_adapters.py`, not simply catalog listings. `scripts/qrce_offline_workstation.py doctor` reports installed and enabled packages honestly. No server process, data download, or remote API is required for local file inspection.

**Limits:** Only authorized local files can be inspected. Input is bounded to 64 MiB and 1000 records (except the PDF page cap of 32). The output does not expose patient names/IDs, DICOM UIDs, raw genetic sequences, extracted PDF text, individual laboratory values or FHIR subject references. The authorized operator is still responsible for encryption, source rights, retention, clinical privacy, safe file storage, operating-system access control and deletion. A SHA-256 hash alone is not a signature or HIPAA compliance proof.

## Windows 11 x64 offline build and use

A successful `QRCE Offline Workstation Real Integrations` GitHub Actions job produces `tmrds-offline-python311-win-x64-research-preview` as a **Windows Python wheelhouse artifact**, not a native `.exe`. Prepare and transfer it on a trusted device. Requires separately installed Python 3.11 x64 on the offline laptop. Exact wheel SHA-256s and matching Python/OS profile are checked offline, but artifact authenticity and licensing still require trusted download and human review.

```powershell
# All operations below on the offline laptop after trusted file transfer.
py -3.11 scripts/qrce_wheelhouse.py verify wheelhouse
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --isolated --no-index --find-links wheelhouse -r deploy/offline/requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe scripts/qrce_offline_workstation.py doctor
.\.venv\Scripts\python.exe scripts/qrce_offline_workstation.py inspect "D:\authorized\CT.dcm" --authorized-local --pixel-qc --html-report "local-review.html"
.\.venv\Scripts\python.exe scripts/qrce_offline_workstation.py molecule --smiles "CCO"
.\.venv\Scripts\python.exe scripts/qrce_offline_workstation.py cube
```

**Linked specialist HTML apps / loopback swarm:**

```powershell
.\.venv\Scripts\python.exe scripts/qrce_swarm_local.py --port 8765
# Open http://127.0.0.1:8765/ in the laptop browser
```

The HTML pages run locally and invoke narrowly allowlisted JSON-RPC 2.0 operations to test **built-in synthetic** lab/MR fixtures, RDKit descriptors and six-qubit mathematics. The swarm has no patient-file upload path or external-network transport and does not depend on internet access. The separate CLI can inspect individually authorized local files. View the [swarm architecture and JSON-RPC contract](../architecture/offline-html-swarm.md).

The existing public https://tmrds-public-evidence-api.onrender.com/ is an anonymous **public-source research** service. Never send patient records or laboratory files to that website.

## Distribution integrity and operator signing

The wheelhouse SHA-256 manifest protects against accidental file changes but is **not a publisher signature**. CI creates `DISTRIBUTION-MANIFEST.json` over every file in each assembled Windows or Linux package and verifies that inventory. The CI artifacts remain **unsigned**: no private signing key is stored in GitHub, no signature is created by CI, and no public release is published by this workflow.

A release operator may sign the completed package on a separately controlled machine with an existing unencrypted Ed25519 PEM private key. Do not put the private key in the repository, CI, package directory, or a patient-data workflow. On POSIX, the signing utility requires owner-only `0600` permissions; on Windows, the operator must enforce an equivalent restrictive NTFS ACL.

```powershell
# Run from a trusted Python environment with cryptography installed.
py -3.11 scripts/distribution_signing.py sign .\offline-release --private-key C:\secure\keys\tmrds-release-ed25519.pem
# Record the returned public_key_sha256 fingerprint in a trusted channel.

# On the receiving workstation, verify BEFORE installing package wheels.
py -3.11 scripts/distribution_signing.py verify .\offline-release --public-key .\trusted-tmrds-release.pem --expected-public-key-sha256 <64-character-out-of-band-fingerprint>
```

The verifier requires a trusted Python environment that already has `cryptography` installed from a separately trusted source; do not bootstrap trust by installing an unverified wheel from the package being checked. The expected public-key fingerprint must be obtained independently of the package. The signature authenticates package bytes against that key; it does not establish dependency-license review, clinical validation, efficacy, or regulatory status. If the package changes after manifest creation, rebuild the manifest and sign again.

The signing utility reads the selected key through a single checked file descriptor rather than validating a pathname and reopening it. It rejects visible symlinks/reparse points, non-regular files, oversized keys, changed file identity/metadata, and (for private keys) hard links or non-owner-only POSIX permissions. POSIX opens use `O_NOFOLLOW` where available; the opened handle and path are rechecked after the bounded read. Windows ACL enforcement remains the release operator's responsibility, and same-user or privileged-administrator interference is outside this protection claim.

The manifest and signature-envelope JSON files are also read through a single bounded file descriptor. The reader rejects symlinks/reparse points, non-regular files, hard links, oversized metadata, and file/path identity or metadata changes during the read. POSIX requires `O_NOFOLLOW`; Windows uses opened-handle and post-read identity checks, with ACL enforcement still assigned to the operator. Signature verification loads the manifest once and uses that same parsed object for both inventory validation and Ed25519 verification, avoiding a second pathname read that could validate a different manifest snapshot. These checks do not protect against same-user or privileged-administrator modification of the package directory.

## Offline medical knowledge and deployment boundaries

Kiwix/WikiMed offers separately downloadable ZIM files and an offline reader, but no WHO, FDA, clinical guideline or PubMed full-text archive is bundled in this research preview. Licensed corpora need source versions, terms, citation integrity, snapshot hashes, editorial update dates, incremental/whole-file update strategy, and explicit staleness warnings before use. The `evidence` specialist panel reports `not_installed` until a real offline content pack is verified.

Weasis and 3D Slicer can be launched as **independent installed software** on a secure offline laptop, but they are **not** included or executed in this artifact. Existing OHIF/Orthanc and MONAI integrations remain separate controlled research services. Clinical software cannot become safe simply because it is open source or because two apps can exchange JSON.

## Clinical deployment prerequisites

Before using real patient cases for care: define clinical intended use, secure authentication/role control and encryption, local audit/retention, consent, independent security assessment, validated DICOM rendering and orientation, medical terminology/reference ranges, benchmarks against independently reviewed local cases (with sensitivity/specificity/false negatives), clinician acceptance tests, device/regulatory assessment and facility training. A fast parser is not a laboratory analyzer, a valid reference range, or evidence of a treatment. Current software shall not autonomously prescribe, diagnose, or suggest gene-editing procedures.

## Relevant original documentation

- https://pydicom.github.io/pydicom/stable/guides/user/working_with_pixel_data.html
- https://biopython.org/
- https://www.rdkit.org/docs/
- https://pypdf.readthedocs.io/
- https://kiwix.org/
- https://weasis.org/


## Offline package SBOM

Each Windows/Linux packaging job generates `SBOM.cdx.json` after wheelhouse checksum verification and package assembly, but before the full distribution manifest is created. The generator reads each verified wheel's `.dist-info/METADATA`, records the package name/version, package URL, and SHA-256 of the exact wheel bytes, then emits deterministic CycloneDX 1.6 JSON. The serial number is derived from the source commit, target and wheelhouse-manifest digest; no wall-clock timestamp is inserted. The SBOM itself is included in `DISTRIBUTION-MANIFEST.json`, so a later operator-managed Ed25519 signature covers the SBOM along with every other package file.

The SBOM is deliberately a **component inventory only**: it does not claim a dependency graph, vulnerability scan, license audit, or license approval. License values are copied as untrusted wheel metadata when present; every component is explicitly marked `tmrds:license-review=not-performed`. The BOM metadata marks `tmrds:dependency-graph=component-inventory-only`, `tmrds:dependency-license-review=not-performed`, and `tmrds:clinical-validation-completed=false`. A separate supply-chain audit and human license review remain required before distribution.

The generator refuses an unverified/tampered wheelhouse, duplicate normalized distributions, ambiguous or missing wheel metadata, unsafe ZIP member paths, symlinks, invalid source commits/targets, and overwriting an existing SBOM. The inventory is deterministic for identical wheelhouse bytes, package metadata and source commit.


## Pre-extraction artifact ZIP verification

The GitHub Actions artifact is a ZIP container around the package directory. Verify its SHA-256 **before extracting it**. The helper `scripts/verify_offline_artifact.py` uses only the Python standard library and must be obtained from a separate TMRDS source checkout pinned to the exact `head_sha` of the workflow run that created the artifact. It is intentionally not used as its own trust bootstrap from inside the unverified ZIP.

For a public repository, retrieve the artifact's `digest` field from GitHub's artifact metadata (the value is prefixed with `sha256:`). The GitHub CLI example below requires access to the repository's Actions artifact metadata:

```bash
# In a separate trusted source checkout:
git clone https://github.com/ATphobia22/TMRDS.git tmrds-source
cd tmrds-source
git fetch origin <workflow-run-head-branch>
git checkout --detach <workflow-run-head-sha>

# Obtain the digest from the GitHub artifact metadata, not from inside the ZIP.
digest=$(gh api repos/ATphobia22/TMRDS/actions/artifacts/<artifact-id> --jq .digest | sed 's/^sha256://')

# The destination must not already exist.
python scripts/verify_offline_artifact.py /path/to/downloaded-artifact.zip \
  --expected-sha256 "$digest" \
  --output /path/to/offline-release
```

On Windows PowerShell, the same sequence is:

```powershell
git clone https://github.com/ATphobia22/TMRDS.git tmrds-source
Set-Location tmrds-source
git fetch origin <workflow-run-head-branch>
git checkout --detach <workflow-run-head-sha>
$Digest = gh api repos/ATphobia22/TMRDS/actions/artifacts/<artifact-id> --jq .digest
$Digest = $Digest -replace '^sha256:', ''
python scripts/verify_offline_artifact.py C:\path\to\downloaded-artifact.zip `
  --expected-sha256 $Digest `
  --output C:\path\to\offline-release
```

The verifier rejects a digest mismatch, malformed ZIP, path traversal, absolute/drive paths, Windows-forbidden filename characters, symlinks, special filesystem entries, duplicate or case-colliding paths, file/directory collisions, encrypted members, unsupported compression, CRC failures, excessive member/file counts, oversized members or total expansion, and excessive compression ratios. It writes files into a new destination and refuses to overwrite an existing directory. Resource limits are conservative defaults in the script.

The verifier first copies the opened archive into a private temporary snapshot while computing SHA-256, then validates and extracts only that snapshot. It rechecks the snapshot digest before publishing the completed directory. This prevents a process that can modify the original download during verification from changing the bytes after the digest check but before ZIP member reads. The temporary snapshot is removed on success or failure; allow temporary disk space up to the configured maximum archive size. This is a local file-consistency control, not publisher authentication or protection against a compromised verifier/runtime.

A successful result means only that the downloaded ZIP matched the independently retrieved GitHub artifact digest and was safely extracted. The digest is an integrity check, **not a publisher signature**. After extraction, inspect the package's research-only manifest. For a future signed package, verify its Ed25519 signature against a separately trusted public-key fingerprint before installing any wheel:

```powershell
# Unsigned current preview: inventory integrity only (cryptography must be trusted separately).
py -3.11 scripts\distribution_signing.py verify-manifest C:\path\to\offline-release

# Signed release only: require an independently distributed key and fingerprint.
py -3.11 scripts\distribution_signing.py verify C:\path\to\offline-release `
  --public-key C:\secure\trusted-tmrds-release.pem `
  --expected-public-key-sha256 <64-character-out-of-band-fingerprint>
```

The current Windows/Linux CI previews remain unsigned. Do not describe a successful ZIP digest check or unsigned inventory check as publisher authentication.


## Clean-host offline installation verification

The packaging workflow now runs `scripts/verify_offline_install.py` against the **assembled package**, after its full-file inventory is created and checked. The helper must be obtained from a separate trusted TMRDS source checkout pinned to the expected source commit; do not use an untrusted copy from inside an unsigned archive as the verification bootstrap.

The helper first verifies the package inventory (and, when a signature file is present, requires a separately trusted Ed25519 public key plus its out-of-band SHA-256 fingerprint). Unsigned CI previews are refused unless `--allow-unsigned-preview` is explicitly supplied. It also requires the manifest's platform target and source commit to match explicit command-line values.

It then creates a temporary Python 3.11 virtual environment, verifies the wheelhouse against the packaged pinned requirements, installs with `pip --no-index` from the local wheelhouse only, and runs `pip check`. In that fresh environment it runs workstation diagnostics, RDKit descriptors, the classical Grover statevector simulation, and synthetic DICOM pixel-QC, FASTA, SDF, PDF and FHIR Observation readers. The synthetic fixtures are created inside the temporary directory and are deleted with the temporary environment.

The Python subprocess bootstrap starts with `-S`, installs a socket/DNS deny guard before adding the venv site-packages, and then runs pip and the packaged CLI. This catches accidental Python-level network use during the tested steps; it is **not an operating-system firewall** and does not replace host network isolation or endpoint controls. The report explicitly records whether a publisher signature was verified and never treats an unsigned inventory as publisher authentication.

Example for an unsigned CI research preview, after the ZIP has been independently digest-verified and safely extracted:

```bash
python trusted-source/scripts/verify_offline_install.py extracted-package \\
  --target linux-x64 \\
  --expected-source-commit <40-character-workflow-head-sha> \\
  --allow-unsigned-preview
```

For an operator-signed package, omit `--allow-unsigned-preview` and supply both `--public-key` and `--expected-public-key-sha256` from a separately trusted channel. The verifier requires `cryptography` in the trusted source Python environment before it can verify a signature; do not install that bootstrap dependency from the unverified package. A successful smoke test is installation evidence only, not clinical validation or a production deployment approval.


### No-replace extraction destination

After validating and extracting all members into a private staging directory, the verifier publishes the complete directory with one same-filesystem no-replace rename. Windows uses `os.rename`, which refuses an existing destination; Linux uses `renameat2(RENAME_NOREPLACE)`. If another process creates the destination after the initial preflight check, the atomic rename fails and leaves the competing path untouched. Linux publication fails closed if the required no-replace primitive is unavailable; it does not fall back to a sequence of path-based file moves. Because staging is created beneath the resolved destination parent, publication stays on the same filesystem and the completed tree becomes visible as one directory operation. On Windows, the directory inherits the parent directory's ACL; operators should therefore use a destination parent restricted to the intended account. Treat the destination as unavailable until the verifier returns success.


### Extraction parent ownership and permissions

On POSIX systems, the pre-extraction verifier inspects the resolved output parent and every ancestor before creating the private archive snapshot or staging directory. It refuses directories that are group/world-writable without the sticky bit, sticky-writable directories owned by an unrelated UID, and owner-writable ancestors owned by an unrelated UID. A shared sticky directory such as a root-owned `/tmp` is accepted; the sticky bit prevents other UIDs from renaming or deleting entries owned by the extracting user. The policy is intentionally conservative and can require choosing a private output directory when a workspace is group-shared.

This check protects against cross-UID replacement of the snapshot, staging directory, or destination path through writable ancestors. It does not defend against a malicious process running as the same UID, root, or a privileged administrator changing permissions concurrently. Use a dedicated unprivileged account for untrusted archive handling.

The standard-library verifier does not inspect Windows access-control lists. On Windows, use a destination parent whose ACL grants write/modify access only to the intended operator account and trusted administrators. Do not extract into a shared writable directory. Network and removable filesystems must provide the documented atomic-rename semantics; otherwise use a local trusted filesystem.


### ZIP metadata preflight limits

Before constructing `zipfile.ZipFile` (which materializes one `ZipInfo` object per central-directory entry), the verifier reads only the bounded end-of-central-directory window and validates the classic EOCD record. The default central-directory byte limit is 16 MiB. It then scans the raw 46-byte central-directory file headers and their bounded filename/extra/comment fields without creating `ZipInfo` objects. The scanner counts actual records, stops immediately at `2 * max_files + 1024`, validates extra-field framing, rejects per-entry ZIP64 sentinel/extra-field metadata, and requires the actual record count to equal the EOCD count. The parsed `ZipFile` entry count is checked again after construction as defense in depth.

Multi-disk and ZIP64 metadata are rejected deliberately; current TMRDS CI wheelhouse artifacts are far below classic ZIP limits. The archive must have a valid EOCD comment length and central-directory bounds. Counting the raw records rather than trusting the untrusted EOCD count prevents a forged low count from bypassing the pre-parser entry limit and forcing unnecessary `ZipInfo` allocation. The 16 MiB central-directory cap also bounds the temporary raw scan buffer. These checks do not replace the later per-file, total-uncompressed-size, compression-ratio, path and CRC checks.


### Package inventory file-handle consistency

The package manifest generator and verifier do not hash files by reopening an unchecked pathname. On POSIX systems, the package root is opened from a canonical parent directory through a component-by-component `O_NOFOLLOW | O_DIRECTORY` chain and pinned by a directory descriptor. Inventory uses `os.fwalk(".", dir_fd=root_fd)`; child files are opened relative to their already-open directory descriptors with `O_NOFOLLOW`, accepted only when they are regular files with a single hard link, and checked for device/inode/type/link-count/size/mtime/ctime stability before and after hashing. Manifest and signature-envelope reads are opened relative to the pinned package-root descriptor, and newly created metadata uses descriptor-relative exclusive/no-follow creation. The package pathname is reopened without following links and compared with the pinned directory identity before inventory completes and after each package operation. A root rename/replacement therefore cannot redirect POSIX inventory or metadata writes into a different directory; the operation fails if the original root is no longer present at the supplied path. If required descriptor-relative primitives are unavailable, the operation fails closed.

The Windows implementation remains path-based because the Python implementation does not use a native directory-relative handle API there. It rejects visible symlinks and reparse points, rejects files with multiple hard links, and compares the initial path metadata, opened-handle metadata, post-read handle metadata, and final path metadata. The package-root directory identity is also compared before and after each operation. This is best-effort replacement detection, not a Windows ACL or kernel-handle security audit; a sufficiently timed same-user replacement and restoration is not excluded. The operator must keep the package root and its parent directories writable only by the release operator and trusted administrators.

These controls reduce cross-path symlink/hard-link and concurrent replacement risks during inventory. They do not protect against a malicious process running as the same user, root, or a privileged administrator that can modify the package concurrently or alter filesystem metadata. Use a dedicated unprivileged release account, keep the package directory private while signing, and run the inventory/signature verification again on the final transferred package. A passing inventory is not publisher authentication unless the Ed25519 signature is independently verified against the trusted key fingerprint.
