from __future__ import annotations

import os
import subprocess
from datetime import UTC, datetime
from pathlib import Path

import pytest

from app.schemas.export import ExportRun
from app.services.export import publisher
from app.services.export.publisher import ExportPublishError, _run_git


def test_failed_git_command_raises_safe_publish_error(tmp_path: Path) -> None:
    command = ["git", "-c", "user.name=Deploy", "ls-remote", str(tmp_path / "missing-repo")]

    with pytest.raises(ExportPublishError) as raised:
        _run_git(command, cwd=tmp_path, env=dict(os.environ))

    assert raised.value.public_message == "GitHub publish failed during `git ls-remote`."
    assert str(tmp_path) not in raised.value.public_message
    assert "missing-repo" in str(raised.value)


def test_slow_git_command_raises_safe_publish_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def slow(command, **kwargs):
        raise subprocess.TimeoutExpired(command, kwargs["timeout"])

    monkeypatch.setattr(subprocess, "run", slow)
    command = ["git", "clone", "--depth", "1", "git@github.com:owner/site.git", str(tmp_path / "publish-repo")]

    with pytest.raises(ExportPublishError) as raised:
        _run_git(command, cwd=tmp_path, env=dict(os.environ), timeout=7)

    assert raised.value.public_message == (
        "GitHub took too long to answer during `git clone`. Nothing new was published; try Publish again."
    )
    assert "owner/site" not in raised.value.public_message
    assert str(tmp_path) not in raised.value.public_message
    assert "Timed out after 7 seconds" in str(raised.value)


def test_publish_downloads_only_the_latest_version_and_allows_github_more_time(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def git(*args: str, cwd: Path) -> str:
        return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout

    remote = tmp_path / "customer.git"
    git("init", "--bare", "--initial-branch=main", str(remote), cwd=tmp_path)
    seed = tmp_path / "seed"
    git("clone", str(remote), str(seed), cwd=tmp_path)
    for number in range(3):
        (seed / "index.html").write_text(f"<h1>Publish {number}</h1>")
        git("add", "-A", cwd=seed)
        git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-m", f"publish {number}", cwd=seed)
    git("push", "origin", "HEAD:main", cwd=seed)

    timeouts: dict[str, int] = {}
    real_run_git = publisher._run_git

    def recording_run_git(command: list[str], *, cwd: Path, env: dict[str, str], timeout: int = publisher.LOCAL_GIT_TIMEOUT_SECONDS) -> str:
        timeouts[publisher._git_step(command)] = timeout
        return real_run_git(command, cwd=cwd, env=env, timeout=timeout)

    monkeypatch.setattr(publisher, "_run_git", recording_run_git)
    workspace = tmp_path / "run"
    (workspace / "repo").mkdir(parents=True)
    (workspace / "repo" / "index.html").write_text("<h1>New</h1>")
    run = ExportRun(id="run", created_at=datetime.now(UTC), status="repo_shaped", stage="published", output_path=str(workspace))

    result = publisher.push_repo_to_remote(
        run=run,
        repo_path=workspace / "repo",
        remote_url=remote.as_uri(),  # file:// so git honours --depth as it does for GitHub
        private_key_path=tmp_path / "no-key",
        branch="main",
    )

    assert result.status == "published"
    publish_root = workspace / "work" / "publish-repo"
    assert git("rev-parse", "--is-shallow-repository", cwd=publish_root).strip() == "true"
    assert git("--git-dir", str(remote), "show", "main:index.html", cwd=tmp_path) == "<h1>New</h1>"
    assert git("--git-dir", str(remote), "rev-list", "--count", "main", cwd=tmp_path).strip() == "4"
    assert timeouts["clone"] == timeouts["push"] == publisher.REMOTE_GIT_TIMEOUT_SECONDS
    assert timeouts["commit"] == publisher.LOCAL_GIT_TIMEOUT_SECONDS
