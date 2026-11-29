""""Synthetic tests for reproducible, pinned Ed25519 distribution verification."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.asymmetric.rsa import generate_private_key

from scripts.distribution_signing import (
    DistributionError,
    create_manifest,
    sign_manifest,
    verify_distribution,
    verify_manifest,
    _read_key,
)


def _package(tmp_path: Path) -> Path:
    root = tmp_path / "offline-release"
    (root / "scripts").mkdir(parents=True)
    (root / "README.md").write_text("Synthetic research-only package\n", encoding="utf-8")
    (root / "scripts" / "runner.py").write_text("print('synthetic')\n", encoding="utf-8")
    return root


def _keypair(tmp_path: Path, *, ed25519: bool = True):
    tmp_path.mkdir(parents=True, exist_ok=True)
    private = Ed25519PrivateKey.generate() if ed25519 else generate_private_key(
        public_exponent=65537, key_size=2048
    )
    private_path = tmp_path / "release-private.pem"
    private_path.write_bytes(private.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ))
    if os.name == "posix":
        private_path.chmod(0o600)
    public = private.public_key()
    public_path = tmp_path / "release-public.pem"
    public_path.write_bytes(public.public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    ))
    if ed25519:
        raw = public.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        fingerprint = hashlib.sha256(raw).hexdigest()
    else:
        fingerprint = ""
    return private_path, public_path, fingerprint


def _create(root: Path):
    return create_manifest(
        root,
        package_name="TMRDS-QRCE-Offline-Workstation",
        version="research-preview",
        target="win-x64",
        source_commit="47739aa5f66c78b5f8a857aa365bebcf6c29bcad",
    )


def test_manifest_is_deterministic_and_inventory_only(tmp_path: Path):
    first = _package(tmp_path / "one")
    second = _package(tmp_path / "two")
    first_manifest = create_manifest(first, "TMRDS-QRCE", "research-preview", "win-x64")
    second_manifest = create_manifest(second, "TMRDS-QRCE", "research-preview", "win-x64")
    assert first_manifest == second_manifest
    assert "patient" not in json.dumps(first_manifest).casefold()
    assert first_manifest["claims"]["research_only"] is True
    assert first_manifest["claims"]["clinical_validation_completed"] is False
    assert verify_manifest(first)["status"] == "inventory_verified_not_signed"


def test_inventory_rejects_modified_missing_and_unlisted_files(tmp_path: Path):
    root = _package(tmp_path)
    _create(root)
    (root / "README.md").write_text("modified\n", encoding="utf-8")
    with pytest.raises(DistributionError, match="hash|size|inventory"):
        verify_manifest(root)
    (root / "README.md").write_text("Synthetic research-only package\n", encoding="utf-8")
    (root / "unlisted.bin").write_bytes(b"unexpected")
    with pytest.raises(DistributionError, match="inventory"):
        verify_manifest(root)


def test_ed25519_signature_verifies_only_with_pinned_trusted_key(tmp_path: Path):
    root = _package(tmp_path)
    _create(root)
    private_path, public_path, fingerprint = _keypair(tmp_path)
    signed = sign_manifest(root, private_path)
    assert signed["algorithm"] == "Ed25519"
    assert signed["public_key_sha256"] == fingerprint
    verified = verify_distribution(root, public_path, fingerprint)
    assert verified["status"] == "signature_verified"
    assert verified["clinical_validation_completed"] is False
    with pytest.raises(DistributionError, match="fingerprint"):
        verify_distribution(root, public_path, "0" * 64)


def test_manifest_tampering_invalidates_signature(tmp_path: Path):
    root = _package(tmp_path)
    _create(root)
    private_path, public_path, fingerprint = _keypair(tmp_path)
    sign_manifest(root, private_path)
    path = root / "DISTRIBUTION-MANIFEST.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    manifest["package"]["version"] = "tampered"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(DistributionError, match="signature|manifest"):
        verify_distribution(root, public_path, fingerprint)


def test_signing_refuses_private_key_inside_package_and_weak_posix_permissions(tmp_path: Path):
    root = _package(tmp_path)
    _create(root)
    inside = root / "private.pem"
    inside.write_text("not a key", encoding="utf-8")
    with pytest.raises(DistributionError, match="outside"):
        sign_manifest(root, inside)

    private_path, _, _ = _keypair(tmp_path / "keys")
    if os.name == "posix":
        private_path.chmod(0o644)
        with pytest.raises(DistributionError, match="permissions"):
            sign_manifest(root, private_path)


def test_signing_rejects_non_ed25519_keys_and_refuses_overwrite(tmp_path: Path):
    root = _package(tmp_path)
    _create(root)
    rsa_path, _, _ = _keypair(tmp_path / "rsa", ed25519=False)
    with pytest.raises(DistributionError, match="Ed25519"):
        sign_manifest(root, rsa_path)

    private_path, _, _ = _keypair(tmp_path / "ed")
    sign_manifest(root, private_path)
    with pytest.raises(DistributionError, match="already exists"):
        sign_manifest(root, private_path)


def test_symlinks_and_path_traversal_are_rejected(tmp_path: Path):
    root = _package(tmp_path)
    outside = tmp_path / "outside.txt"
    outside.write_text("outside", encoding="utf-8")
    link = root / "escape.txt"
    try:
        link.symlink_to(outside)
    except OSError:
        pytest.skip("Symlinks unavailable on this platform")
    with pytest.raises(DistributionError, match="symlink"):
        create_manifest(root, "TMRDS-QRCE", "research-preview", "win-x64")

    link.unlink()
    _create(root)
    manifest_path = root / "DISTRIBUTION-MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["files"][0]["path"] = "../outside.txt"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(DistributionError, match="path"):
        verify_manifest(root)


def test_manifest_refuses_clinical_or_quantum_claim_escalation_before_signing(tmp_path: Path):
    root = _package(tmp_path)
    _create(root)
    manifest_path = root / "DISTRIBUTION-MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["claims"]["clinical_efficacy_claimed"] = True
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    private_path, _, _ = _keypair(tmp_path / "keys")

    with pytest.raises(DistributionError, match="claims"):
        sign_manifest(root, private_path)
    assert not (root / "DISTRIBUTION-MANIFEST.sig.json").exists()


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (lambda value: value["claims"].update(quantum_advantage_claimed=True), "claims"),
        (lambda value: value["claims"].update(unreviewed_claim=True), "claims"),
        (lambda value: value.update(unreviewed_metadata="unexpected"), "manifest"),
        (lambda value: value["files"][0].update(unreviewed_field="unexpected"), "file record"),
    ],
)
def test_manifest_schema_rejects_claim_and_field_extension(tmp_path: Path, mutate, message: str):
    root = _package(tmp_path)
    _create(root)
    manifest_path = root / "DISTRIBUTION-MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    mutate(manifest)
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(DistributionError, match=message):
        verify_manifest(root)


def test_manifest_json_rejects_duplicate_keys(tmp_path: Path):
    root = _package(tmp_path)
    _create(root)
    path = root / "DISTRIBUTION-MANIFEST.json"
    raw = path.read_text(encoding="utf-8")
    raw = raw.replace('"research_only": true', '"research_only": true, "research_only": false', 1)
    path.write_text(raw, encoding="utf-8")
    with pytest.raises(DistributionError, match="duplicate"):
        verify_manifest(root)


def test_signature_envelope_rejects_unrecognized_claim_fields(tmp_path: Path):
    root = _package(tmp_path)
    _create(root)
    private_path, public_path, fingerprint = _keypair(tmp_path / "keys")
    sign_manifest(root, private_path)
    path = root / "DISTRIBUTION-MANIFEST.sig.json"
    envelope = json.loads(path.read_text(encoding="utf-8"))
    envelope["clinical_efficacy_claimed"] = True
    path.write_text(json.dumps(envelope), encoding="utf-8")
    with pytest.raises(DistributionError, match="signature envelope"):
        verify_distribution(root, public_path, fingerprint)


def test_inventory_rejects_symlink_swap_between_metadata_check_and_open(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A path replaced after lstat must not be followed while inventorying."""
    root = _package(tmp_path)
    target = root / "README.md"
    outside = tmp_path / "outside.txt"
    outside.write_text("external data with same length\n", encoding="utf-8")
    original_stat = os.stat
    swapped = False

    def replace_after_nofollow_stat(path, *args, **kwargs):
        nonlocal swapped
        result = original_stat(path, *args, **kwargs)
        is_nofollow = kwargs.get("follow_symlinks") is False
        matches_target = (
            path == "README.md"
            or (isinstance(path, (str, os.PathLike)) and Path(path) == target)
        )
        if not swapped and is_nofollow and matches_target:
            target.unlink()
            target.symlink_to(outside)
            swapped = True
        return result

    monkeypatch.setattr(os, "stat", replace_after_nofollow_stat)
    with pytest.raises(DistributionError, match="symlink|changed|regular|opened"):
        _create(root)
    assert swapped
    assert target.is_symlink()


@pytest.mark.skipif(os.name != "posix", reason="POSIX hard-link semantics required")
def test_inventory_rejects_hard_linked_package_files(tmp_path: Path) -> None:
    """Hard links allow an out-of-tree alias to mutate bytes after signing."""
    root = _package(tmp_path)
    outside = tmp_path / "outside.txt"
    outside.write_text("shared bytes\n", encoding="utf-8")
    os.link(outside, root / "linked.txt")
    with pytest.raises(DistributionError, match="hard link"):
        _create(root)


@pytest.mark.skipif(os.name != "posix", reason="POSIX O_NOFOLLOW symlink semantics required")
def test_key_reader_rejects_symlink_swap_after_lstat(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A key path replaced after lstat must not be followed during the read."""
    key_path = tmp_path / "release-public.pem"
    outside = tmp_path / "outside.pem"
    key_path.write_bytes(b"trusted public key placeholder\\n")
    outside.write_bytes(b"attacker-controlled external bytes\\n")
    original_lstat = Path.lstat
    swapped = False

    def replace_after_lstat(path: Path, *args, **kwargs):
        nonlocal swapped
        result = original_lstat(path, *args, **kwargs)
        if path == key_path and not swapped:
            key_path.unlink()
            key_path.symlink_to(outside)
            swapped = True
        return result

    monkeypatch.setattr(Path, "lstat", replace_after_lstat)
    with pytest.raises(DistributionError, match="unsafe|cannot be read|opened without following|no-follow"):
        _read_key(key_path, private=False)
    assert swapped
    assert key_path.is_symlink()

@pytest.mark.skipif(os.name != "posix", reason="POSIX O_NOFOLLOW symlink semantics required")
def test_manifest_reader_rejects_symlink_swap_after_lstat(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A manifest path replaced after lstat must not be followed during JSON loading."""
    root = _package(tmp_path)
    _create(root)
    manifest_path = root / "DISTRIBUTION-MANIFEST.json"
    outside = tmp_path / "outside-manifest.json"
    outside.write_bytes(manifest_path.read_bytes())
    original_lstat = Path.lstat
    swapped = False

    def replace_after_lstat(path: Path, *args, **kwargs):
        nonlocal swapped
        result = original_lstat(path, *args, **kwargs)
        if path == manifest_path and not swapped:
            manifest_path.unlink()
            manifest_path.symlink_to(outside)
            swapped = True
        return result

    monkeypatch.setattr(Path, "lstat", replace_after_lstat)
    with pytest.raises(DistributionError, match="symlink|changed|unsafe|without following"):
        verify_manifest(root)
    assert swapped
    assert manifest_path.is_symlink()


@pytest.mark.skipif(os.name != "posix", reason="POSIX O_NOFOLLOW symlink semantics required")
def test_signature_reader_rejects_symlink_swap_after_lstat(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A signature envelope path replaced after lstat must not be followed."""
    root = _package(tmp_path)
    _create(root)
    private_path, public_path, fingerprint = _keypair(tmp_path / "keys")
    sign_manifest(root, private_path)
    signature_path = root / "DISTRIBUTION-MANIFEST.sig.json"
    outside = tmp_path / "outside-signature.json"
    outside.write_bytes(signature_path.read_bytes())
    original_lstat = Path.lstat
    swapped = False

    def replace_after_lstat(path: Path, *args, **kwargs):
        nonlocal swapped
        result = original_lstat(path, *args, **kwargs)
        if path == signature_path and not swapped:
            signature_path.unlink()
            signature_path.symlink_to(outside)
            swapped = True
        return result

    monkeypatch.setattr(Path, "lstat", replace_after_lstat)
    with pytest.raises(DistributionError, match="symlink|changed|unsafe|without following"):
        verify_distribution(root, public_path, fingerprint)
    assert swapped
    assert signature_path.is_symlink()


@pytest.mark.skipif(os.name != "posix", reason="POSIX hard-link semantics required")
def test_metadata_reader_rejects_hard_linked_manifest(tmp_path: Path) -> None:
    """A metadata file with an external hard-link alias is not a stable trust input."""
    root = _package(tmp_path)
    _create(root)
    manifest_path = root / "DISTRIBUTION-MANIFEST.json"
    os.link(manifest_path, tmp_path / "outside-manifest-link.json")
    with pytest.raises(DistributionError, match="hard link"):
        verify_manifest(root)



@pytest.mark.skipif(os.name != "posix", reason="POSIX directory-descriptor semantics required")
def test_inventory_rejects_package_root_replacement_during_walk(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A package-root rename/replacement must not redirect inventory or metadata writes."""
    root = _package(tmp_path)
    replacement = tmp_path / "replacement-package"
    replacement.mkdir()
    (replacement / "README.md").write_text("attacker-controlled replacement\\n", encoding="utf-8")
    original = tmp_path / "original-package"
    original_fwalk = os.fwalk
    replaced = False

    def replace_root_before_walk(top, *args, **kwargs):
        nonlocal replaced
        if not replaced and top == "." and kwargs.get("dir_fd") is not None:
            os.rename(root, original)
            os.rename(replacement, root)
            replaced = True
        yield from original_fwalk(top, *args, **kwargs)

    monkeypatch.setattr(os, "fwalk", replace_root_before_walk)
    with pytest.raises(DistributionError, match="root|directory|changed"):
        _create(root)

    assert replaced, "the regression must replace the path after its descriptor is opened"
    assert not (root / "DISTRIBUTION-MANIFEST.json").exists()
    assert not (original / "DISTRIBUTION-MANIFEST.json").exists()
