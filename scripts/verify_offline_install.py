#!/usr/bin/env python3
"""Verify a TMRDS offline package in a fresh, network-denied Python 3.11 venv.

Unsigned CI previews require the explicit --allow-unsigned-preview switch.
Signed packages require a separately trusted public key and fingerprint.
This is an installation/research smoke test, not clinical validation.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
import venv
from pathlib import Path
from typing import Any

SIGNATURE_NAME = "DISTRIBUTION-MANIFEST.sig.json"

if __package__:
    from . import qrce_wheelhouse
else:
    import qrce_wheelhouse



class OfflineInstallError(RuntimeError):
    """A bounded offline installation or smoke check failed."""


def _validate_runtime_target(target: str) -> None:
    if sys.version_info[:2] != (3, 11):
        raise OfflineInstallError("The portable wheelhouse requires Python 3.11")
    if platform.machine().casefold() not in {"x86_64", "amd64"}:
        raise OfflineInstallError("The portable wheelhouse requires x86_64")
    expected = {"win-x64": "win32", "linux-x64": "linux"}.get(target)
    if expected is None or sys.platform != expected:
        raise OfflineInstallError("Package target does not match the current operating system")


def _load_distribution_signing():
    try:
        if __package__:
            from . import distribution_signing
        else:
            import distribution_signing
    except ImportError:
        raise OfflineInstallError(
            "Trusted source Python requires cryptography before package verification"
        ) from None
    return distribution_signing


def _verify_package_trust(
    root: Path,
    *,
    allow_unsigned_preview: bool,
    public_key: Path | None,
    expected_fingerprint: str | None,
) -> tuple[dict[str, Any], bool]:
    signature = root / SIGNATURE_NAME
    if signature.exists() or signature.is_symlink():
        if public_key is None or expected_fingerprint is None:
            raise OfflineInstallError("Signed package requires a trusted public key and out-of-band fingerprint")
        if allow_unsigned_preview:
            raise OfflineInstallError("Unsigned-preview override is invalid for a signed package")
        signing = _load_distribution_signing()
        return signing.verify_distribution(root, public_key, expected_fingerprint), True
    if public_key is not None or expected_fingerprint is not None:
        raise OfflineInstallError("Public key and fingerprint supplied for an unsigned package")
    if not allow_unsigned_preview:
        raise OfflineInstallError("Unsigned package refused; explicit preview opt-in is required")
    signing = _load_distribution_signing()
    return signing.verify_manifest(root), False


def _validate_package_provenance(
    manifest: dict[str, Any],
    *,
    target: str,
    expected_source_commit: str,
) -> None:
    if not re.fullmatch(r"[0-9a-f]{40}", expected_source_commit):
        raise OfflineInstallError("Expected source commit must be a full lowercase Git SHA")
    package = manifest.get("package")
    if not isinstance(package, dict) or package.get("target") != target:
        raise OfflineInstallError("Distribution manifest target does not match the requested platform")
    if manifest.get("source_commit") != expected_source_commit:
        raise OfflineInstallError("Distribution manifest source commit does not match the expected commit")


def _write_network_guard(directory: Path) -> Path:
    """Create a -S bootstrap that blocks sockets before loading venv packages."""
    directory.mkdir(parents=True, exist_ok=False)
    bootstrap = directory / "offline_bootstrap.py"
    bootstrap.write_text(
        "from pathlib import Path\n"
        "import runpy, site, socket, sys\n"
        "def _deny(*args, **kwargs):\n"
        "    raise RuntimeError('TMRDS offline verifier blocked a network operation')\n"
        "for _method in ('connect', 'connect_ex', 'bind', 'listen', 'accept', 'send', 'sendall', 'sendto', 'sendfile'):\\n"
        "    if hasattr(socket.socket, _method):\\n"
        "        setattr(socket.socket, _method, _deny)\\n"
        "if hasattr(socket.socket, 'sendmsg'):\\n"
        "    socket.socket.sendmsg = _deny\\n"
        "socket.create_connection = _deny\\n"
        "for _resolver in ('getaddrinfo', 'gethostbyname', 'gethostbyname_ex', 'gethostbyaddr', 'getnameinfo', 'getfqdn'):\\n"
        "    if hasattr(socket, _resolver):\\n"
        "        setattr(socket, _resolver, _deny)\\n"
        "venv_root = Path(sys.argv[1]).resolve(strict=True)\n"
        "sys.prefix = str(venv_root)\n"
        "sys.exec_prefix = str(venv_root)\n"
        "site_packages = (venv_root / 'Lib' / 'site-packages' if sys.platform == 'win32' "
        "else venv_root / 'lib' / ('python%d.%d' % sys.version_info[:2]) / 'site-packages')\n"
        "site.addsitedir(str(site_packages))\n"
        "mode, *payload = sys.argv[2:]\n"
        "if mode == 'module':\n"
        "    sys.argv = payload\n"
        "    runpy.run_module(payload[0], run_name='__main__')\n"
        "elif mode == 'path':\n"
        "    sys.argv = payload\n"
        "    runpy.run_path(payload[0], run_name='__main__')\n"
        "elif mode == 'code':\n"
        "    sys.argv = ['-c']\n"
        "    exec(payload[0], {'__name__': '__main__'})\n"
        "else:\n"
        "    raise SystemExit('unsupported offline bootstrap mode')\n",
        encoding="utf-8",
    )
    return bootstrap


def _guarded_environment() -> dict[str, str]:
    env = dict(os.environ)
    for name in (
        "PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "PIP_INDEX_URL",
        "PIP_EXTRA_INDEX_URL", "PIP_TRUSTED_HOST", "PIP_FIND_LINKS",
        "PIP_TARGET", "PIP_PREFIX", "PIP_USER", "PIP_NO_INDEX", "PIP_CONFIG_FILE",
    ):
        env.pop(name, None)
    env.update({
        "PYTHONNOUSERSITE": "1",
        "PIP_CONFIG_FILE": os.devnull,
        "PIP_DISABLE_PIP_VERSION_CHECK": "1",
        "PIP_NO_INPUT": "1",
        "PIP_NO_INDEX": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
    })
    return env


def _run(
    command: list[str],
    *,
    env: dict[str, str],
    label: str,
    cwd: Path | None = None,
    timeout: int = 300,
) -> str:
    try:
        result = subprocess.run(
            command, cwd=str(cwd) if cwd else None, env=env, check=False,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired):
        raise OfflineInstallError(label + " could not be completed") from None
    if result.returncode != 0:
        raise OfflineInstallError(label + " failed (exit " + str(result.returncode) + ")")
    return result.stdout


def _run_guarded(
    interpreter: Path,
    bootstrap: Path,
    venv_directory: Path,
    mode: str,
    arguments: list[str],
    *,
    env: dict[str, str],
    label: str,
    cwd: Path | None = None,
    timeout: int = 300,
) -> str:
    return _run(
        [str(interpreter), "-S", str(bootstrap), str(venv_directory), mode, *arguments],
        env=env, label=label, cwd=cwd, timeout=timeout,
    )


def install_wheelhouse(
    wheelhouse: Path,
    requirements: Path,
    venv_directory: Path,
    network_guard_directory: Path,
) -> tuple[Path, dict[str, Any]]:
    """Create a new isolated venv and install only from a verified local wheelhouse."""
    if venv_directory.exists() and (
        venv_directory.is_symlink() or not venv_directory.is_dir() or any(venv_directory.iterdir())
    ):
        raise OfflineInstallError("Temporary virtual environment path must be new or empty")
    if requirements.is_symlink() or not requirements.is_file():
        raise OfflineInstallError("Pinned offline requirements file is missing or unsafe")
    if wheelhouse.is_symlink() or not wheelhouse.is_dir():
        raise OfflineInstallError("Offline wheelhouse is missing or unsafe")

    original_requirements = qrce_wheelhouse.REQUIREMENTS
    qrce_wheelhouse.REQUIREMENTS = requirements
    try:
        wheelhouse_report = qrce_wheelhouse.verify(wheelhouse)
    except (OSError, ValueError, KeyError, TypeError):
        raise OfflineInstallError("Offline wheelhouse integrity verification failed") from None
    finally:
        qrce_wheelhouse.REQUIREMENTS = original_requirements

    try:
        venv.EnvBuilder(with_pip=True, clear=True).create(venv_directory)
    except (OSError, subprocess.SubprocessError):
        raise OfflineInstallError("Unable to create isolated Python environment") from None
    interpreter = (
        venv_directory / "Scripts" / "python.exe"
        if os.name == "nt" else venv_directory / "bin" / "python"
    )
    if not interpreter.is_file():
        raise OfflineInstallError("Isolated Python interpreter was not created")

    bootstrap = _write_network_guard(network_guard_directory)
    env = _guarded_environment()
    _run_guarded(
        interpreter, bootstrap, venv_directory, "module",
        [
            "pip", "--isolated", "--disable-pip-version-check", "--no-input",
            "install", "--no-index", "--find-links", str(wheelhouse.resolve(strict=True)),
            "-r", str(requirements.resolve(strict=True)),
        ],
        env=env, label="Offline wheelhouse installation", timeout=600,
    )
    _run_guarded(
        interpreter, bootstrap, venv_directory, "module", ["pip", "--isolated", "check"],
        env=env, label="Offline dependency consistency check",
    )
    return interpreter, wheelhouse_report


def _json_command(
    interpreter: Path,
    bootstrap: Path,
    venv_directory: Path,
    script: Path,
    arguments: list[str],
    *,
    env: dict[str, str],
    label: str,
    cwd: Path,
) -> dict[str, Any]:
    output = _run_guarded(
        interpreter, bootstrap, venv_directory, "path", [str(script), *arguments],
        env=env, label=label, cwd=cwd, timeout=180,
    )
    try:
        value = json.loads(output)
    except (TypeError, ValueError):
        raise OfflineInstallError(label + " did not return valid JSON") from None
    if not isinstance(value, dict):
        raise OfflineInstallError(label + " returned an invalid result shape")
    return value


def _create_synthetic_reader_fixtures(
    interpreter: Path,
    bootstrap: Path,
    venv_directory: Path,
    directory: Path,
    *,
    env: dict[str, str],
) -> None:
    generator = directory / "create_synthetic_fixtures.py"
    generator.write_text(
        """from pathlib import Path
import sys
import numpy as np
from pydicom.dataset import FileDataset, FileMetaDataset
from pydicom.uid import ExplicitVRLittleEndian, MRImageStorage, generate_uid
from pypdf import PdfWriter
from rdkit import Chem

root = Path(sys.argv[1])
meta = FileMetaDataset()
meta.MediaStorageSOPClassUID = MRImageStorage
meta.MediaStorageSOPInstanceUID = generate_uid()
meta.TransferSyntaxUID = ExplicitVRLittleEndian
meta.ImplementationClassUID = generate_uid()
dicom_path = root / 'synthetic.dcm'
ds = FileDataset(str(dicom_path), {}, file_meta=meta, preamble=b'\\0' * 128)
ds.SOPClassUID = meta.MediaStorageSOPClassUID
ds.SOPInstanceUID = meta.MediaStorageSOPInstanceUID
ds.Modality = 'MR'
ds.PatientName = 'SYNTHETIC^ONLY'
ds.PatientID = 'SYNTHETIC-ONLY'
ds.Rows = 2
ds.Columns = 2
ds.SamplesPerPixel = 1
ds.PhotometricInterpretation = 'MONOCHROME2'
ds.BitsAllocated = 16
ds.BitsStored = 16
ds.HighBit = 15
ds.PixelRepresentation = 0
ds.PixelData = np.asarray([[0, 1], [2, 3]], dtype=np.uint16).tobytes()
ds.save_as(dicom_path, enforce_file_format=True)

writer = PdfWriter()
writer.add_blank_page(width=300, height=300)
with (root / 'synthetic.pdf').open('wb') as stream:
    writer.write(stream)

writer = Chem.SDWriter(str(root / 'synthetic.sdf'))
writer.write(Chem.MolFromSmiles('CCO'))
writer.close()
""",
        encoding="utf-8",
    )
    _run_guarded(
        interpreter, bootstrap, venv_directory, "path",
        [str(generator), str(directory)],
        env=env, label="Synthetic local-reader fixture generation",
        cwd=directory, timeout=180,
    )
    (directory / "synthetic.fasta").write_text(
        ">SYNTHETIC-SEQUENCE-ONLY\nACGTACGTNN\n", encoding="utf-8"
    )
    bundle = {
        "resourceType": "Bundle", "type": "collection",
        "entry": [{
            "resource": {
                "resourceType": "Observation",
                "subject": {"reference": "Patient/SYNTHETIC-ONLY"},
                "code": {"coding": [{"system": "http://loinc.org", "code": "718-7"}]},
                "valueQuantity": {"value": 42.0, "unit": "synthetic-unit"},
            }
        }],
    }
    (directory / "synthetic-observations.json").write_text(
        json.dumps(bundle, sort_keys=True), encoding="utf-8"
    )


def verify_and_smoke(
    package_root: Path,
    *,
    target: str,
    expected_source_commit: str,
    allow_unsigned_preview: bool = False,
    public_key: Path | None = None,
    expected_public_key_sha256: str | None = None,
) -> dict[str, Any]:
    """Verify package trust, then install and exercise it in a fresh network-denied venv."""
    root = Path(package_root)
    if root.is_symlink() or not root.is_dir():
        raise OfflineInstallError("Package root must be an existing non-symlink directory")
    root = root.resolve(strict=True)
    _validate_runtime_target(target)
    try:
        trust_report, signature_verified = _verify_package_trust(
            root, allow_unsigned_preview=allow_unsigned_preview,
            public_key=public_key, expected_fingerprint=expected_public_key_sha256,
        )
    except (OSError, ValueError):
        raise OfflineInstallError("Package inventory or publisher-signature verification failed") from None
    try:
        manifest = json.loads((root / "DISTRIBUTION-MANIFEST.json").read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError):
        raise OfflineInstallError("Distribution manifest could not be read after verification") from None
    _validate_package_provenance(
        manifest, target=target, expected_source_commit=expected_source_commit,
    )

    requirements = root / "deploy" / "offline" / "requirements.txt"
    wheelhouse = root / "wheelhouse"
    workstation = root / "scripts" / "qrce_offline_workstation.py"
    if any(path.is_symlink() or not path.is_file() for path in (requirements, workstation)):
        raise OfflineInstallError("Required offline workstation files are missing or unsafe")
    if wheelhouse.is_symlink() or not wheelhouse.is_dir():
        raise OfflineInstallError("Package wheelhouse is missing or unsafe")

    with tempfile.TemporaryDirectory(prefix="tmrds-clean-offline-install-") as temporary:
        workspace = Path(temporary)
        venv_directory = workspace / "venv"
        interpreter, wheelhouse_report = install_wheelhouse(
            wheelhouse, requirements, venv_directory, workspace / "install-network-guard",
        )
        runtime_bootstrap = _write_network_guard(workspace / "runtime-network-guard")
        runtime_env = _guarded_environment()

        doctor = _json_command(
            interpreter, runtime_bootstrap, venv_directory, workstation, ["doctor"],
            env=runtime_env, label="Installed workstation diagnostics", cwd=root,
        )
        components = doctor.get("components")
        expected_components = {"dicom", "sequences", "chemistry", "papers"}
        if (
            doctor.get("clinical_validation_completed") is not False
            or not isinstance(components, dict)
            or set(components) != expected_components
            or doctor.get("not_installed_or_not_verified") != []
            or any(item.get("enabled") is not True for item in components.values())
        ):
            raise OfflineInstallError("Installed diagnostics did not verify every pinned reader")

        molecule = _json_command(
            interpreter, runtime_bootstrap, venv_directory, workstation,
            ["molecule", "--smiles", "CCO"], env=runtime_env,
            label="RDKit molecular-descriptor smoke test", cwd=root,
        )
        if (
            molecule.get("atom_count") != 3
            or molecule.get("therapeutic_efficacy_predicted") is not False
            or molecule.get("binding_affinity_calculated") is not False
        ):
            raise OfflineInstallError("RDKit local descriptor smoke test failed")

        cube = _json_command(
            interpreter, runtime_bootstrap, venv_directory, workstation,
            ["cube", "--required", "disease_phenotype,target_pathway,trials_labels", "--max-planes", "4"],
            env=runtime_env, label="Classical Grover research simulation smoke test", cwd=root,
        )
        execution = cube.get("execution")
        governance = cube.get("governance")
        if (
            cube.get("backend") != "classical_exact_statevector_simulator"
            or cube.get("simulated_quantum_advantage_claimed") is not False
            or not isinstance(execution, dict)
            or execution.get("quantum_hardware_used") is not False
            or not isinstance(governance, dict)
            or governance.get("cure_claim") is not False
        ):
            raise OfflineInstallError("Classical research simulation safety contract failed")

        fixtures = workspace / "synthetic-fixtures"
        fixtures.mkdir()
        _create_synthetic_reader_fixtures(
            interpreter, runtime_bootstrap, venv_directory, fixtures, env=runtime_env,
        )
        reader_expectations = {
            "synthetic.dcm": ("dicom", {"modality": "MR", "pixel_qc_performed": True, "pixel_count": 4}),
            "synthetic.fasta": ("fasta", {"sequence_count": 1, "raw_sequences_returned": False}),
            "synthetic.sdf": ("sdf", {"molecules": 1, "parsed_molecules": 1, "structures_returned": False}),
            "synthetic.pdf": ("pdf", {"pages": 1, "ocr_performed": False}),
            "synthetic-observations.json": ("fhir_json", {"observations": 1, "values_returned": False}),
        }
        forbidden = {
            "synthetic.dcm": ("SYNTHETIC^ONLY", "SYNTHETIC-ONLY"),
            "synthetic.fasta": ("SYNTHETIC-SEQUENCE-ONLY", "ACGTACGTNN"),
            "synthetic.sdf": ("CCO",),
            "synthetic.pdf": (),
            "synthetic-observations.json": ("SYNTHETIC-ONLY", "42.0", "718-7", "synthetic-unit"),
        }
        for filename, (format_name, expected) in reader_expectations.items():
            arguments = ["inspect", str(fixtures / filename), "--authorized-local"]
            if filename == "synthetic.dcm":
                arguments.append("--pixel-qc")
            result = _json_command(
                interpreter, runtime_bootstrap, venv_directory, workstation, arguments,
                env=runtime_env, label="Synthetic " + format_name + " local-reader smoke test", cwd=root,
            )
            serialized = json.dumps(result, sort_keys=True)
            if (
                result.get("format") != format_name
                or any(result.get(key) != value for key, value in expected.items())
                or result.get("network_calls") != 0
                or result.get("patient_identifiers_returned") is not False
                or result.get("diagnosis_generated") is not False
                or result.get("treatment_recommended") is not False
                or any(token in serialized for token in forbidden[filename])
            ):
                raise OfflineInstallError("Synthetic " + format_name + " reader privacy/safety contract failed")

    return {
        "status": "offline_install_verified_signature_verified" if signature_verified
                  else "offline_install_verified_unsigned_preview",
        "target": target, "python": "3.11",
        "package_inventory_status": trust_report.get("status"),
        "publisher_signature_verified": signature_verified,
        "wheelhouse_status": wheelhouse_report.get("status"),
        "wheel_count": wheelhouse_report.get("wheel_count"),
        "installed_components": ["chemistry", "dicom", "papers", "sequences"],
        "smoke_tests": [
            "isolated_venv_install_no_index", "pip_check", "workstation_doctor",
            "rdkit_descriptors", "classical_grover_statevector", "synthetic_dicom_pixel_qc",
            "synthetic_fasta", "synthetic_sdf", "synthetic_pdf", "synthetic_fhir_observation",
        ],
        "network_policy": "python_socket_and_dns_blocked_before_venv_packages_load; not_an_os_firewall",
        "clinical_validation_completed": False, "quantum_hardware_used": False,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path, help="Extracted offline package directory")
    parser.add_argument("--target", choices=("win-x64", "linux-x64"), required=True)
    parser.add_argument("--allow-unsigned-preview", action="store_true",
                        help="Explicitly allow an unsigned CI research preview")
    parser.add_argument("--public-key", type=Path, help="Trusted Ed25519 public key for a signed package")
    parser.add_argument("--expected-public-key-sha256",
                        help="Out-of-band SHA-256 fingerprint for the trusted public key")
    parser.add_argument("--expected-source-commit", required=True,
                        help="Exact 40-character source commit recorded in the package manifest")
    args = parser.parse_args(argv)
    try:
        report = verify_and_smoke(
            args.package, target=args.target,
            allow_unsigned_preview=args.allow_unsigned_preview,
            public_key=args.public_key,
            expected_public_key_sha256=args.expected_public_key_sha256,
            expected_source_commit=args.expected_source_commit,
        )
        print(json.dumps(report, sort_keys=True, indent=2))
        return 0
    except (OfflineInstallError, OSError, ValueError) as error:
        print("Offline installation verification refused: " + str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
