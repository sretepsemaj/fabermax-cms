from __future__ import annotations

import os
from pathlib import Path

import pytest

from app.services.export.publisher import ExportPublishError, _run_git


def test_failed_git_command_raises_safe_publish_error(tmp_path: Path) -> None:
    command = ["git", "-c", "user.name=Deploy", "ls-remote", str(tmp_path / "missing-repo")]

    with pytest.raises(ExportPublishError) as raised:
        _run_git(command, cwd=tmp_path, env=dict(os.environ))

    assert raised.value.public_message == "GitHub publish failed during `git ls-remote`."
    assert str(tmp_path) not in raised.value.public_message
    assert "missing-repo" in str(raised.value)
