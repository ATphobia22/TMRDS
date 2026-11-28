from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import zipfile

import pytest

from scripts import qrce_wheelhouse
from scripts import generate_offline_sbom as sbom


def _wheel(path: Path, metadata: str, *, extra_entries: tuple[tuple[str, str], ...] = ()) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("sample_pkg-1.2.3.dist-info/METADATA", metadata)
        for name, value in extra_entries:
            archive.writestr(name, value)
    return path


def _package(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, wheels: tuple[tuple[str, str, tuple[tuple[str, str], ...]], ...]):
    package_root = tmp_path / "package"
    wheelhouse = package_root / "wheelhouse"
    wheelhouse.mkdir(parents=True)
    requirements = tmp_path / "requirements.txt"
    requirements.write_text("sample-pkg==1.2.3\n", encoding="utf-8")
    monkeypatch.setattr(qrce_wheelhouse, "REQUIREMENTS", requirements)
    for filename, metadata, extra_entries in wheels:
        _wheel(wheelhouse / filename, metadata, extra_entries=extra_entries)
    qrce_wheelhouse.seal(wheelhouse)
    return package_root, wheelhouse


def _generate(package_root: Path, wheelhouse: Path, output_name: str = "SBOM.cdx.json"):
    return sbom.generate_sbom(
        wheelhouse=wheelhouse,
        output=package_root / output_name,
        package_name="TMRDS-QRCE-Offline-Workstation",
        version="research-preview",
        target="win-x64" if sys.platform == "win32" else "linux-x64",
        source_commit="a" * 40,
    )


def test_generates_deterministic_cyclonedx_inventory_with_real_wheel_hashes(tmp_path, monkeypatch):
    metadata = "Metadata-Version: 2.3\nName: Sample_Pkg\nVersion: 1.2.3\nLicense: BSD-3-Clause\n\n"
    package_root, wheelhouse = _package(
        tmp_path, monkeypatch,
        (("sample_pkg-1.2.3-py3-none-any.whl", metadata, ()),),
    )

    first = _generate(package_root, wheelhouse)
    first_bytes = (package_root / "SBOM.cdx.json").read_bytes()
    second = _generate(package_root, wheelhouse, "SBOM-copy.cdx.json")

    assert first_bytes == (package_root / "SBOM-copy.cdx.json").read_bytes()
    assert first == second
    assert first["bomFormat"] == "CycloneDX"
    assert first["specVersion"] == "1.6"
    assert re.fullmatch(r"urn:uuid:[0-9a-f-]{36}", first["serialNumber"])
    assert first["metadata"]["component"]["name"] == "TMRDS-QRCE-Offline-Workstation"
    component = first["components"][0]
    wheel = wheelhouse / "sample_pkg-1.2.3-py3-none-any.whl"
    assert component["name"] == "Sample_Pkg"
    assert component["version"] == "1.2.3"
    assert component["hashes"] == [{
        "alg": "SHA-256",
        "content": hashlib.sha256(wheel.read_bytes()).hexdigest(),
    }]
    assert component["licenses"] == [{"license": {"name": "BSD-3-Clause"}}]
    properties = {item["name"]: item["value"] for item in component["properties"]}
    assert properties["tmrds:license-review"] == "not-performed"
    assert first["metadata"]["properties"]


def test_rejects_tampered_wheel_before_generating_sbom(tmp_path, monkeypatch):
    package_root, wheelhouse = _package(
        tmp_path, monkeypatch,
        (("sample_pkg-1.2.3-py3-none-any.whl",
          "Metadata-Version: 2.3\nName: sample-pkg\nVersion: 1.2.3\n\n", ()),),
    )
    wheel = wheelhouse / "sample_pkg-1.2.3-py3-none-any.whl"
    wheel.write_bytes(wheel.read_bytes() + b"tamper")

    with pytest.raises(ValueError, match="verification failed"):
        _generate(package_root, wheelhouse)


def test_rejects_wheel_zip_path_traversal(tmp_path, monkeypatch):
    package_root, wheelhouse = _package(
        tmp_path, monkeypatch,
        (("sample_pkg-1.2.3-py3-none-any.whl",
          "Metadata-Version: 2.3\nName: sample-pkg\nVersion: 1.2.3\n\n",
          (("../escape.txt", "not extracted"),)),),
    )

    with pytest.raises(sbom.SBOMError, match="unsafe"):
        _generate(package_root, wheelhouse)


def test_rejects_multiple_metadata_files_in_one_wheel(tmp_path, monkeypatch):
    package_root, wheelhouse = _package(
        tmp_path, monkeypatch,
        (("sample_pkg-1.2.3-py3-none-any.whl",
          "Metadata-Version: 2.3\nName: sample-pkg\nVersion: 1.2.3\n\n",
          (("other-1.0.dist-info/METADATA",
            "Metadata-Version: 2.3\nName: other\nVersion: 1.0\n\n"),)),),
    )

    with pytest.raises(sbom.SBOMError, match="exactly one"):
        _generate(package_root, wheelhouse)


def test_rejects_duplicate_normalized_distribution_names(tmp_path, monkeypatch):
    package_root, wheelhouse = _package(
        tmp_path, monkeypatch,
        (
            ("sample_pkg-1.2.3-py3-none-any.whl",
             "Metadata-Version: 2.3\nName: Sample_Pkg\nVersion: 1.2.3\n\n", ()),
            ("sample-pkg-1.2.4-py3-none-any.whl",
             "Metadata-Version: 2.3\nName: sample-pkg\nVersion: 1.2.4\n\n", ()),
        ),
    )

    with pytest.raises(sbom.SBOMError, match="duplicate"):
        _generate(package_root, wheelhouse)


def test_refuses_to_overwrite_existing_sbom(tmp_path, monkeypatch):
    package_root, wheelhouse = _package(
        tmp_path, monkeypatch,
        (("sample_pkg-1.2.3-py3-none-any.whl",
          "Metadata-Version: 2.3\nName: sample-pkg\nVersion: 1.2.3\n\n", ()),),
    )
    output = package_root / "SBOM.cdx.json"
    output.write_text("operator data", encoding="utf-8")

    with pytest.raises(sbom.SBOMError, match="overwrite"):
        _generate(package_root, wheelhouse)
    assert output.read_text(encoding="utf-8") == "operator data"


def test_rejects_invalid_source_commit_and_target(tmp_path, monkeypatch):
    package_root, wheelhouse = _package(
        tmp_path, monkeypatch,
        (("sample_pkg-1.2.3-py3-none-any.whl",
          "Metadata-Version: 2.3\nName: sample-pkg\nVersion: 1.2.3\n\n", ()),),
    )

    with pytest.raises(sbom.SBOMError, match="target"):
        sbom.generate_sbom(
            wheelhouse=wheelhouse, output=package_root / "bad-target.json",
            package_name="TMRDS", version="research-preview",
            target="macos-arm64", source_commit="a" * 40,
        )
    with pytest.raises(sbom.SBOMError, match="commit"):
        sbom.generate_sbom(
            wheelhouse=wheelhouse, output=package_root / "bad-commit.json",
            package_name="TMRDS", version="research-preview",
            target="win-x64" if sys.platform == "win32" else "linux-x64", source_commit="not-a-commit",
        )


def test_preserves_spdx_license_expression_as_cyclonedx_expression(tmp_path, monkeypatch):
    metadata = (
        "Metadata-Version: 2.3\nName: Sample_Pkg\nVersion: 1.2.3\n"
        "License-Expression: Apache-2.0 AND MIT\n\n"
    )
    package_root, wheelhouse = _package(
        tmp_path, monkeypatch,
        (("sample_pkg-1.2.3-py3-none-any.whl", metadata, ()),),
    )

    bom = _generate(package_root, wheelhouse)

    assert bom["components"][0]["licenses"] == [
        {"expression": "Apache-2.0 AND MIT"}
    ]


def test_rejects_duplicate_wheelhouse_manifest_keys(tmp_path, monkeypatch):
    package_root, wheelhouse = _package(
        tmp_path, monkeypatch,
        (("sample_pkg-1.2.3-py3-none-any.whl",
          "Metadata-Version: 2.3\nName: sample-pkg\nVersion: 1.2.3\n\n", ()),),
    )
    manifest_path = wheelhouse / qrce_wheelhouse.MANIFEST
    manifest_text = manifest_path.read_text(encoding="utf-8")
    manifest_text = manifest_text.replace(
        '"schema_version": "1.0",',
        '"schema_version": "1.0", "schema_version": "1.0",',
        1,
    )
    manifest_path.write_text(manifest_text, encoding="utf-8")

    with pytest.raises(sbom.SBOMError, match="ambiguous"):
        _generate(package_root, wheelhouse)


def test_rejects_symlinked_wheelhouse_path_components(tmp_path, monkeypatch):
    package_root, wheelhouse = _package(
        tmp_path, monkeypatch,
        (("sample_pkg-1.2.3-py3-none-any.whl",
          "Metadata-Version: 2.3\nName: sample-pkg\nVersion: 1.2.3\n\n", ()),),
    )
    alias = package_root / "wheelhouse-link"
    try:
        alias.symlink_to(wheelhouse, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("Directory symlink creation is unavailable on this runner")

    with pytest.raises(sbom.SBOMError, match="symlinks"):
        sbom.generate_sbom(
            wheelhouse=alias, output=package_root / "linked.json",
            package_name="TMRDS", version="research-preview",
            target="win-x64" if sys.platform == "win32" else "linux-x64",
            source_commit="a" * 40,
        )


def test_rejects_sbom_output_outside_package_root(tmp_path, monkeypatch):
    package_root, wheelhouse = _package(
        tmp_path, monkeypatch,
        (("sample_pkg-1.2.3-py3-none-any.whl",
          "Metadata-Version: 2.3\nName: sample-pkg\nVersion: 1.2.3\n\n", ()),),
    )

    with pytest.raises(sbom.SBOMError, match="direct child"):
        sbom.generate_sbom(
            wheelhouse=wheelhouse, output=tmp_path / "outside.json",
            package_name="TMRDS", version="research-preview",
            target="win-x64" if sys.platform == "win32" else "linux-x64",
            source_commit="a" * 40,
        )


def test_packaged_sbom_cli_imports_sibling_wheelhouse_module(tmp_path, monkeypatch):
    package_root = tmp_path / "package"
    wheelhouse = package_root / "wheelhouse"
    requirements = package_root / "deploy" / "offline" / "requirements.txt"
    wheelhouse.mkdir(parents=True)
    requirements.parent.mkdir(parents=True)
    requirements.write_text("sample-pkg==1.2.3\\n", encoding="utf-8")
    monkeypatch.setattr(qrce_wheelhouse, "REQUIREMENTS", requirements)
    _wheel(
        wheelhouse / "sample_pkg-1.2.3-py3-none-any.whl",
        "Metadata-Version: 2.3\\nName: sample-pkg\\nVersion: 1.2.3\\n\\n",
    )
    qrce_wheelhouse.seal(wheelhouse)

    scripts_dir = package_root / "scripts"
    scripts_dir.mkdir()
    shutil.copy2(Path(sbom.__file__), scripts_dir / "generate_offline_sbom.py")
    shutil.copy2(Path(qrce_wheelhouse.__file__), scripts_dir / "qrce_wheelhouse.py")
    target = "win-x64" if sys.platform == "win32" else "linux-x64"
    command = [
        sys.executable,
        str(scripts_dir / "generate_offline_sbom.py"),
        "--wheelhouse", str(wheelhouse),
        "--output", str(package_root / "SBOM.cdx.json"),
        "--package-name", "TMRDS-QRCE-Offline-Workstation",
        "--version", "research-preview",
        "--target", target,
        "--source-commit", "a" * 40,
    ]
    result = subprocess.run(command, cwd=package_root, capture_output=True, text=True, check=False)

    assert result.returncode == 0, result.stderr
    assert '"status": "sbom_created"' in result.stdout
    assert (package_root / "SBOM.cdx.json").is_file()
