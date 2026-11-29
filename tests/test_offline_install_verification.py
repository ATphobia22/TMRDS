"""Clean-host offline installation and no-network regression tests."""
from __future__ import annotations

import base64
import csv
import hashlib
import io
from pathlib import Path
import socket
import subprocess
import sys
import zipfile

import pytest

from scripts import qrce_wheelhouse
from scripts import verify_offline_install as verifier


def _wheel(path: Path) -> Path:
    payloads = {
        "fixture_pkg/__init__.py": b"VERSION = '1.0.0'\n",
        "fixture_pkg-1.0.0.dist-info/METADATA": (
            b"Metadata-Version: 2.1\nName: fixture-pkg\nVersion: 1.0.0\n\n"
        ),
        "fixture_pkg-1.0.0.dist-info/WHEEL": (
            b"Wheel-Version: 1.0\nGenerator: tmrds-test\nRoot-Is-Purelib: true\nTag: py3-none-any\n"
        ),
    }
    rows = []
    for name, data in payloads.items():
        digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=").decode()
        rows.append((name, "sha256=" + digest, str(len(data))))
    rows.append(("fixture_pkg-1.0.0.dist-info/RECORD", "", ""))
    buffer = io.StringIO()
    csv.writer(buffer, lineterminator="\n").writerows(rows)
    payloads["fixture_pkg-1.0.0.dist-info/RECORD"] = buffer.getvalue().encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in payloads.items():
            archive.writestr(name, data)
    return path


def _wheelhouse(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    requirements = tmp_path / "requirements.txt"
    requirements.write_text("fixture-pkg==1.0.0\n", encoding="utf-8")
    wheelhouse = tmp_path / "wheelhouse"
    wheelhouse.mkdir()
    _wheel(wheelhouse / "fixture_pkg-1.0.0-py3-none-any.whl")
    monkeypatch.setattr(qrce_wheelhouse, "REQUIREMENTS", requirements)
    qrce_wheelhouse.seal(wheelhouse)
    return wheelhouse, requirements


def test_runtime_requires_python_311_and_matching_x64_platform(monkeypatch):
    monkeypatch.setattr(verifier.sys, "version_info", (3, 11, 9, "final", 0))
    monkeypatch.setattr(verifier.sys, "platform", "linux")
    monkeypatch.setattr(verifier.platform, "machine", lambda: "x86_64")
    verifier._validate_runtime_target("linux-x64")
    with pytest.raises(verifier.OfflineInstallError, match="target"):
        verifier._validate_runtime_target("win-x64")
    monkeypatch.setattr(verifier.sys, "version_info", (3, 12, 0, "final", 0))
    with pytest.raises(verifier.OfflineInstallError, match="Python 3.11"):
        verifier._validate_runtime_target("linux-x64")


def test_unsigned_preview_requires_explicit_opt_in(tmp_path):
    package = tmp_path / "package"
    package.mkdir()
    with pytest.raises(verifier.OfflineInstallError, match="explicit preview opt-in"):
        verifier._verify_package_trust(
            package, allow_unsigned_preview=False, public_key=None, expected_fingerprint=None,
        )


def test_signed_package_requires_independent_key_and_fingerprint(tmp_path):
    package = tmp_path / "package"
    package.mkdir()
    (package / "DISTRIBUTION-MANIFEST.sig.json").write_text("{}", encoding="utf-8")
    with pytest.raises(verifier.OfflineInstallError, match="trusted public key"):
        verifier._verify_package_trust(
            package, allow_unsigned_preview=False, public_key=None, expected_fingerprint=None,
        )


def test_package_provenance_requires_exact_target_and_source_commit():
    manifest = {"package": {"target": "linux-x64"}, "source_commit": "a" * 40}
    verifier._validate_package_provenance(
        manifest, target="linux-x64", expected_source_commit="a" * 40,
    )
    with pytest.raises(verifier.OfflineInstallError, match="target"):
        verifier._validate_package_provenance(
            manifest, target="win-x64", expected_source_commit="a" * 40,
        )
    with pytest.raises(verifier.OfflineInstallError, match="source commit"):
        verifier._validate_package_provenance(
            manifest, target="linux-x64", expected_source_commit="b" * 40,
        )
    with pytest.raises(verifier.OfflineInstallError, match="full lowercase Git SHA"):
        verifier._validate_package_provenance(
            manifest, target="linux-x64", expected_source_commit="not-a-sha",
        )


def test_network_guard_blocks_dns_tcp_and_udp_send_paths(tmp_path):
    guard = verifier._write_network_guard(tmp_path / "guard")
    env = verifier._guarded_environment()
    fake_venv = tmp_path / "empty-venv"
    site_packages = (
        fake_venv / "Lib" / "site-packages"
        if sys.platform == "win32"
        else fake_venv / "lib" / ("python%d.%d" % sys.version_info[:2]) / "site-packages"
    )
    site_packages.mkdir(parents=True)
    probes = [
        "import socket; socket.getaddrinfo('example.invalid', 443)",
        "import socket; socket.socket().connect(('127.0.0.1', 9))",
        "import socket; socket.socket(socket.AF_INET, socket.SOCK_DGRAM).sendto(b'x', ('127.0.0.1', 9))",
        "import socket; socket.gethostbyname('localhost')",
        "import socket; socket.gethostbyname_ex('localhost')",
        "import socket; socket.gethostbyaddr('127.0.0.1')",
        "import socket; socket.getnameinfo(('127.0.0.1', 9), 0)",
    ]
    if hasattr(socket.socket, "sendmsg"):
        probes.append(
            "import socket; socket.socket(socket.AF_INET, socket.SOCK_DGRAM).sendmsg([b'x'], [], 0, ('127.0.0.1', 9))"
        )
    for probe in probes:
        with pytest.raises(verifier.OfflineInstallError, match="failed"):
            verifier._run_guarded(
                Path(sys.executable), guard / "offline_bootstrap.py", fake_venv, "code", [probe],
                env=env, label="Network-denial probe",
            )


def test_clean_venv_installs_only_from_verified_local_wheelhouse(tmp_path, monkeypatch):
    wheelhouse, requirements = _wheelhouse(tmp_path, monkeypatch)
    venv_dir = tmp_path / "isolated-venv"
    interpreter, report = verifier.install_wheelhouse(
        wheelhouse, requirements, venv_dir, tmp_path / "install-network-guard",
    )
    assert report["status"] == "sha256_inventory_verified_not_signed"
    assert report["wheel_count"] == 1
    guard = tmp_path / "install-network-guard"
    output = verifier._run_guarded(
        interpreter, guard / "offline_bootstrap.py", venv_dir, "code",
        [
            "import importlib.metadata, fixture_pkg; "
            "print(importlib.metadata.version('fixture-pkg')); "
            "print(fixture_pkg.VERSION)"
        ],
        env=verifier._guarded_environment(), label="Synthetic isolated wheel verification",
    )
    assert output.splitlines() == ["1.0.0", "1.0.0"]


def test_tampered_wheel_is_rejected_before_virtual_environment_creation(tmp_path, monkeypatch):
    wheelhouse, requirements = _wheelhouse(tmp_path, monkeypatch)
    wheel = next(wheelhouse.glob("*.whl"))
    wheel.write_bytes(wheel.read_bytes() + b"tampered")
    venv_dir = tmp_path / "must-not-exist"
    with pytest.raises(verifier.OfflineInstallError, match="integrity verification"):
        verifier.install_wheelhouse(
            wheelhouse, requirements, venv_dir, tmp_path / "install-network-guard",
        )
    assert not venv_dir.exists()


def test_existing_venv_destination_is_never_reused(tmp_path, monkeypatch):
    wheelhouse, requirements = _wheelhouse(tmp_path, monkeypatch)
    venv_dir = tmp_path / "existing"
    venv_dir.mkdir()
    (venv_dir / "keep.txt").write_text("do not replace", encoding="utf-8")
    with pytest.raises(verifier.OfflineInstallError, match="new or empty"):
        verifier.install_wheelhouse(
            wheelhouse, requirements, venv_dir, tmp_path / "install-network-guard",
        )
    assert (venv_dir / "keep.txt").read_text(encoding="utf-8") == "do not replace"
