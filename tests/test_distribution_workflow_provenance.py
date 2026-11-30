"""Regression tests for exact-source provenance in offline distribution jobs."""
from __future__ import annotations

import re
from pathlib import Path

WORKFLOW = Path(".github/workflows/qrce-offline-workstation.yml")
SOURCE_REF = "${{ github.event.pull_request.head.sha || github.sha }}"


def _job_body(workflow: str, name: str) -> str:
    match = re.search(
        rf"(?ms)^  {re.escape(name)}:\n(.*?)(?=^  [A-Za-z0-9_-]+:\n|\Z)",
        workflow,
    )
    assert match is not None, f"missing workflow job: {name}"
    return match.group(1)


def _checkout_step(job: str) -> str:
    assert "- uses: actions/checkout@" in job
    return job.split("- uses: actions/checkout@", 1)[1].split("\n      - ", 1)[0]


def _provenance_step(job: str) -> str:
    marker = "- name: Verify artifact source revision"
    assert marker in job, "packaging job must verify the checked-out source revision"
    return job.split(marker, 1)[1].split("\n      - ", 1)[0]


def test_windows_packaging_checks_out_and_verifies_exact_manifest_source():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    job = _job_body(workflow, "windows-binary-packaging")
    checkout = _checkout_step(job)
    provenance = _provenance_step(job)

    assert f"ref: {SOURCE_REF}" in checkout
    assert "persist-credentials: false" in checkout
    assert "shell: pwsh" in provenance
    assert "git rev-parse HEAD" in provenance
    assert "EXPECTED_SOURCE_COMMIT" in provenance
    assert job.index("Verify artifact source revision") < job.index(
        "Create and verify deterministic full-package inventory"
    )
    assert f'--source-commit "{SOURCE_REF}"' in job


def test_linux_packaging_checks_out_and_verifies_exact_manifest_source():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    job = _job_body(workflow, "linux-offline-packaging")
    checkout = _checkout_step(job)
    provenance = _provenance_step(job)

    assert f"ref: {SOURCE_REF}" in checkout
    assert "persist-credentials: false" in checkout
    assert "git rev-parse HEAD" in provenance
    assert "EXPECTED_SOURCE_COMMIT" in provenance
    assert job.index("Verify artifact source revision") < job.index(
        "Create and verify deterministic full-package inventory"
    )
    assert f'--source-commit "{SOURCE_REF}"' in job
