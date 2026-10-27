from __future__ import annotations

import subprocess
from datetime import UTC, datetime
from pathlib import Path

import pytest

from app.schemas.export import ExportRun
from app.services.export.publisher import push_repo_to_remote


def _git(*args: str, cwd: Path) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


@pytest.fixture
def remote(tmp_path: Path) -> Path:
    """A customer repository whose CNAME was set up by hand."""
    remote = tmp_path / "customer.git"
    _git("init", "--bare", "--initial-branch=main", str(remote), cwd=tmp_path)
    seed = tmp_path / "seed"
    _git("clone", str(remote), str(seed), cwd=tmp_path)
    (seed / "CNAME").write_text("old.example.com\n")
    _git("add", "CNAME", cwd=seed)
    _git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-m", "seed", cwd=seed)
    _git("push", "origin", "HEAD:main", cwd=seed)
    return remote


def _publish(tmp_path: Path, remote: Path, custom_domain: str | None) -> str:
    workspace = tmp_path / "run"
    (workspace / "repo").mkdir(parents=True)
    (workspace / "repo" / "index.html").write_text("<h1>Home</h1>")
    run = ExportRun(id="run", created_at=datetime.now(UTC), status="repo_shaped", stage="published", output_path=str(workspace))
    push_repo_to_remote(
        run=run,
        repo_path=workspace / "repo",
        remote_url=str(remote),
        private_key_path=tmp_path / "no-key",
        branch="main",
        custom_domain=custom_domain,
    )
    return _git("--git-dir", str(remote), "show", "main:CNAME", cwd=tmp_path)


def test_publish_writes_the_sites_domain_to_cname(tmp_path: Path, remote: Path) -> None:
    assert _publish(tmp_path, remote, "example.com") == "example.com\n"


def test_publish_without_a_domain_keeps_the_repositorys_cname(tmp_path: Path, remote: Path) -> None:
    assert _publish(tmp_path, remote, None) == "old.example.com\n"
