"""Windows device-name rejection tests for offline ZIP extraction."""
from __future__ import annotations

import pytest

from scripts.verify_offline_artifact import (
    ArtifactVerificationError,
    _safe_archive_path,
)


@pytest.mark.parametrize(
    "name",
    [
        "CONIN$",
        "conin$",
        "CONOUT$",
        "ConOut$",
        "COM¹",
        "COM²",
        "COM³",
        "com¹",
        "LPT¹",
        "LPT²",
        "LPT³",
        "lpt³",
    ],
)
def test_rejects_windows_reserved_device_names_in_nested_paths(name: str) -> None:
    with pytest.raises(ArtifactVerificationError, match="reserved Windows device name"):
        _safe_archive_path(f"nested/{name}.txt", 0)
