#!/usr/bin/env python3
"""Generate a deterministic CycloneDX inventory for a verified offline wheelhouse.

The SBOM describes the exact wheel files present in the package. It does not
certify licenses, vulnerabilities, clinical safety, or regulatory compliance.
"""
from __future__ import annotations

import argparse
import hashlib
from email.parser import BytesParser
from email.policy import compat32
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import stat
import sys
import uuid
from urllib.parse import quote
import zipfile
from typing import Any

if __package__:\n    from . import qrce_wheelhouse\nelse:\n    import qrce_wheelhouse

MANIFEST_NAME = qrce_wheelhouse.MANIFEST
SBOM_SCHEMA_VERSION = "1.6"
MAX_METADATA_BYTES = 1024 * 1024
_LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9.+_-]{0,63}\Z")
_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,255}\Z")
_VERSION = re.compile(r"[A-Za-z0-9][A-Za-z0-9.!+_-]{0,127}\Z")
_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_COMMIT = re.compile(r"[0-9a-f]{40}\Z")


class SBOMError(ValueError):
    """Raised when the verified wheelhouse cannot be represented safely."""


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _canonical_name(value: str) -> str:
    return re.sub(r"[-_.]+", "-", value).lower()


def _purl(name: str, version: str) -> str:
    return f"pkg:pypi/{quote(_canonical_name(name), safe='-')}@{quote(version, safe='._-')}"


def _safe_output_path(output: Path, wheelhouse: Path) -> Path:
    raw = Path(output)
    current = raw
    while current != current.parent:
        if current.is_symlink():
            raise SBOMError("SBOM output path must not contain symlinks")
        current = current.parent
    if raw.exists() or raw.is_symlink():
        raise SBOMError("refusing to overwrite an existing SBOM output")
    try:
        parent = raw.parent.resolve(strict=True)
        wheel_root = wheelhouse.resolve(strict=True)
    except OSError as exc:
        raise SBOMError("SBOM output parent or wheelhouse cannot be resolved") from exc
    if not parent.is_dir() or not wheel_root.is_dir():
        raise SBOMError("SBOM output parent and wheelhouse must be directories")
    resolved = parent / raw.name
    if resolved.parent != wheel_root.parent:
        raise SBOMError("SBOM output must be a direct child of the package root")
    if resolved == wheel_root or wheel_root in resolved.parents:
        raise SBOMError("SBOM output must be outside the wheelhouse directory")
    return resolved


def _read_wheel_metadata(wheel: Path) -> tuple[str, str, str | None, str | None]:
    try:
        with zipfile.ZipFile(wheel, "r") as archive:
            infos = archive.infolist()
            names: set[str] = set()
            metadata_infos = []
            for info in infos:
                name = info.filename
                if (
                    not name
                    or "\\" in name
                    or name.startswith("/")
                    or any(part in {"", ".", ".."} for part in name.rstrip("/").split("/"))
                ):
                    raise SBOMError("wheel archive contains an unsafe path")
                if name in names:
                    raise SBOMError("wheel archive contains duplicate entry names")
                names.add(name)
                mode = (info.external_attr >> 16) & 0xFFFF
                file_type = stat.S_IFMT(mode)
                if file_type not in {0, stat.S_IFREG, stat.S_IFDIR}:
                    raise SBOMError("wheel archive contains a symlink or special entry")
                parts = PurePosixPath(name).parts
                if len(parts) >= 2 and parts[-1] == "METADATA" and parts[-2].endswith(".dist-info"):
                    metadata_infos.append(info)
            if len(metadata_infos) != 1:
                raise SBOMError("each wheel must contain exactly one .dist-info/METADATA file")
            metadata_info = metadata_infos[0]
            if metadata_info.file_size > MAX_METADATA_BYTES:
                raise SBOMError("wheel metadata exceeds the supported size limit")
            message = BytesParser(policy=compat32).parsebytes(archive.read(metadata_info))
    except SBOMError:
        raise
    except (OSError, zipfile.BadZipFile, RuntimeError, KeyError, ValueError):
        raise SBOMError("wheel archive is missing, corrupt, encrypted or unreadable") from None

    names = message.get_all("Name", [])
    versions = message.get_all("Version", [])
    if len(names) != 1 or len(versions) != 1:
        raise SBOMError("wheel metadata must contain exactly one Name and Version")
    name, version = str(names[0]).strip(), str(versions[0]).strip()
    if not _NAME.fullmatch(name) or not _VERSION.fullmatch(version):
        raise SBOMError("wheel metadata contains an invalid package name or version")

    license_expression = message.get_all("License-Expression", [])
    license_legacy = message.get_all("License", [])
    if len(license_expression) > 1 or len(license_legacy) > 1:
        raise SBOMError("wheel metadata contains ambiguous license fields")
    license_value = str(license_expression[0]).strip() if license_expression else (
        str(license_legacy[0]).strip() if license_legacy else None
    )
    license_source = "License-Expression" if license_expression else (
        "License" if license_legacy else None
    )
    if license_value is not None:
        if not license_value or len(license_value) > 512:
            raise SBOMError("wheel license metadata is empty or exceeds the supported size")
        try:
            license_value.encode("utf-8")
        except UnicodeEncodeError:
            raise SBOMError("wheel license metadata is not valid UTF-8") from None
    return name, version, license_value, license_source


def _read_verified_wheel_rows(wheelhouse: Path) -> tuple[list[dict[str, Any]], str]:
    root = Path(wheelhouse)
    if root.is_symlink() or not root.is_dir():
        raise SBOMError("wheelhouse must be an existing non-symlink directory")
    try:
        qrce_wheelhouse.verify(root)
    except (OSError, ValueError, KeyError, TypeError):
        raise SBOMError("wheelhouse verification failed; refusing to generate an SBOM") from None

    manifest_path = root / MANIFEST_NAME
    if manifest_path.is_symlink() or not manifest_path.is_file():
        raise SBOMError("wheelhouse manifest must be a regular file")
    try:
        manifest_bytes = manifest_path.read_bytes()
        manifest = json.loads(manifest_bytes.decode("utf-8"), object_pairs_hook=_unique_object)
    except (OSError, UnicodeError, json.JSONDecodeError, SBOMError):
        raise SBOMError("wheelhouse manifest is missing, ambiguous or invalid") from None
    expected_fields = {
        "schema_version", "scope", "python", "platform", "machine",
        "requirements_sha256", "wheels", "manifest_is_signature",
        "requires_trusted_artifact_delivery", "all_dependency_licenses_independently_reviewed",
        "clinical_validation_completed", "network_runtime",
    }
    if not isinstance(manifest, dict) or set(manifest) != expected_fields:
        raise SBOMError("wheelhouse manifest contains missing or unknown fields")
    if (
        manifest["schema_version"] != "1.0"
        or manifest["manifest_is_signature"] is not False
        or manifest["clinical_validation_completed"] is not False
        or manifest["all_dependency_licenses_independently_reviewed"] is not False
        or manifest["requires_trusted_artifact_delivery"] is not True
        or manifest["python"] != "3.11"
    ):
        raise SBOMError("wheelhouse manifest does not match the supported unsigned research profile")
    rows = manifest.get("wheels")
    if not isinstance(rows, list) or not rows:
        raise SBOMError("wheelhouse manifest contains no wheel records")
    seen: set[str] = set()
    verified: list[dict[str, Any]] = []
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"name", "bytes", "sha256"}:
            raise SBOMError("wheelhouse manifest contains an invalid wheel record")
        filename, size, digest = row["name"], row["bytes"], row["sha256"]
        if (
            not isinstance(filename, str)
            or Path(filename).name != filename
            or not filename.endswith(".whl")
            or filename in seen
            or type(size) is not int
            or size < 0
            or not isinstance(digest, str)
            or not _SHA256.fullmatch(digest)
        ):
            raise SBOMError("wheelhouse manifest contains an unsafe or duplicate wheel record")
        seen.add(filename)
        verified.append({"name": filename, "bytes": size, "sha256": digest})
    return verified, hashlib.sha256(manifest_bytes).hexdigest()


def generate_sbom(
    *,
    wheelhouse: Path,
    output: Path,
    package_name: str,
    version: str,
    target: str,
    source_commit: str,
) -> dict[str, Any]:
    """Create a deterministic CycloneDX 1.6 component inventory from exact wheel bytes."""
    if not isinstance(package_name, str) or not _LABEL.fullmatch(package_name):
        raise SBOMError("package name must be a safe label")
    if not isinstance(version, str) or not _LABEL.fullmatch(version):
        raise SBOMError("package version must be a safe label")
    if target not in {"win-x64", "linux-x64"}:
        raise SBOMError("target must be win-x64 or linux-x64")
    if not isinstance(source_commit, str) or not _COMMIT.fullmatch(source_commit):
        raise SBOMError("source commit must be a full lowercase 40-character commit SHA")

    expected_platform = {"win-x64": "win32", "linux-x64": "linux"}[target]
    machine = platform.machine().casefold()
    if sys.platform != expected_platform or machine not in {"x86_64", "amd64"}:
        raise SBOMError("target does not match the current x86_64 build host")

    raw_wheelhouse = Path(wheelhouse)
    current_wheelhouse = raw_wheelhouse.absolute()
    while current_wheelhouse != current_wheelhouse.parent:
        if current_wheelhouse.is_symlink():
            raise SBOMError("wheelhouse path must not contain symlinks")
        current_wheelhouse = current_wheelhouse.parent
    wheelhouse_root = raw_wheelhouse.resolve(strict=True)
    output_path = _safe_output_path(Path(output), wheelhouse_root)
    rows, wheelhouse_digest = _read_verified_wheel_rows(wheelhouse_root)

    components: list[dict[str, Any]] = []
    seen_distributions: set[str] = set()
    for row in rows:
        wheel = wheelhouse_root / row["name"]
        name, package_version, license_value, license_source = _read_wheel_metadata(wheel)
        canonical = _canonical_name(name)
        if canonical in seen_distributions:
            raise SBOMError("wheelhouse contains duplicate normalized distributions")
        seen_distributions.add(canonical)
        purl = _purl(name, package_version)
        component: dict[str, Any] = {
            "type": "library",
            "bom-ref": purl,
            "name": name,
            "version": package_version,
            "purl": purl,
            "hashes": [{"alg": "SHA-256", "content": row["sha256"]}],
            "properties": [
                {"name": "tmrds:wheel-filename", "value": row["name"]},
                {"name": "tmrds:license-review", "value": "not-performed"},
            ],
        }
        if license_value is not None:
            component["licenses"] = (
                [{"expression": license_value}]
                if license_source == "License-Expression"
                else [{"license": {"name": license_value}}]
            )
            component["properties"].append({
                "name": "tmrds:license-metadata-source",
                "value": license_source or "unknown",
            })
        else:
            component["properties"].append({
                "name": "tmrds:license-metadata",
                "value": "not-provided",
            })
        components.append(component)

    components.sort(key=lambda item: item["bom-ref"])
    root_purl = (
        f"pkg:generic/{quote(package_name, safe='-._')}@{quote(version, safe='-._')}"
        f"?target={quote(target, safe='-')}"
    )
    serial = uuid.uuid5(
        uuid.NAMESPACE_URL,
        f"urn:tmrds:offline-sbom:{source_commit}:{target}:{wheelhouse_digest}",
    )
    bom: dict[str, Any] = {
        "bomFormat": "CycloneDX",
        "specVersion": SBOM_SCHEMA_VERSION,
        "serialNumber": f"urn:uuid:{serial}",
        "version": 1,
        "metadata": {
            "component": {
                "type": "application",
                "bom-ref": root_purl,
                "name": package_name,
                "version": version,
                "purl": root_purl,
            },
            "properties": [
                {"name": "tmrds:source-commit", "value": source_commit},
                {"name": "tmrds:target", "value": target},
                {"name": "tmrds:wheelhouse-manifest-sha256", "value": wheelhouse_digest},
                {"name": "tmrds:research-only", "value": "true"},
                {"name": "tmrds:clinical-validation-completed", "value": "false"},
                {"name": "tmrds:dependency-license-review", "value": "not-performed"},
                {"name": "tmrds:dependency-graph", "value": "component-inventory-only"},
            ],
        },
        "components": components,
    }
    payload = json.dumps(
        bom, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False
    ).encode("utf-8") + b"\n"
    try:
        with output_path.open("xb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        if os.name == "posix":
            output_path.chmod(0o644)
    except FileExistsError:
        raise SBOMError("refusing to overwrite an existing SBOM output") from None
    except OSError:
        output_path.unlink(missing_ok=True)
        raise SBOMError("unable to write SBOM output") from None
    return bom


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise SBOMError("wheelhouse manifest contains duplicate JSON keys")
        result[key] = value
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheelhouse", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--package-name", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--target", choices=("win-x64", "linux-x64"), required=True)
    parser.add_argument("--source-commit", required=True)
    args = parser.parse_args(argv)
    try:
        bom = generate_sbom(
            wheelhouse=args.wheelhouse,
            output=args.output,
            package_name=args.package_name,
            version=args.version,
            target=args.target,
            source_commit=args.source_commit,
        )
        print(json.dumps({
            "status": "sbom_created",
            "format": bom["bomFormat"],
            "spec_version": bom["specVersion"],
            "component_count": len(bom["components"]),
            "serial_number": bom["serialNumber"],
            "research_only": True,
            "license_review_completed": False,
        }, sort_keys=True, indent=2))
        return 0
    except (OSError, SBOMError, ValueError) as error:
        print("Offline SBOM generation refused: " + str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
