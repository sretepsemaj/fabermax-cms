from __future__ import annotations

import os
import shlex
import shutil
import subprocess
from pathlib import Path

from sqlalchemy.orm import Session

from app.schemas.export import ExportPublishResult, ExportRun
from app.services.export.connection import get_repo_connection_status
from app.services.export.manifest import latest_export_run
from app.services.export.targets import get_publish_target
from app.services.sites.stage import may_go_public, site_not_public_yet

# Local git steps are quick; talking to GitHub moves a whole site's pictures and can be slow.
LOCAL_GIT_TIMEOUT_SECONDS = 120
REMOTE_GIT_TIMEOUT_SECONDS = 600


class ExportPublishError(RuntimeError):
    """A publish failure with a message that is safe to show the user.

    str(error) keeps the full diagnostic for the server log; `public_message`
    leaves out command output, remote URLs and server paths.
    """

    def __init__(self, public_message: str, *, detail: str | None = None) -> None:
        super().__init__(detail or public_message)
        self.public_message = public_message


def publish_latest_export(db: Session) -> ExportPublishResult:
    run = latest_export_run(db)
    connection = get_repo_connection_status(get_publish_target(db))
    blockers = deploy_blockers(run, connection)
    if not may_go_public(db):
        blockers.insert(0, site_not_public_yet().message)
    repo_path = Path(run.output_path) / "repo" if run and run.output_path else None
    if blockers:
        return ExportPublishResult(
            status="blocked",
            message=blockers[0],
            blockers=blockers,
            run_id=run.id if run else None,
            repo_path=str(repo_path) if repo_path else None,
            remote_url=connection.remote_url,
            branch=connection.branch,
        )
    assert run is not None and repo_path is not None
    target = get_publish_target(db)
    return push_repo_to_remote(
        run=run,
        repo_path=repo_path,
        remote_url=connection.remote_url,
        private_key_path=Path(connection.deploy_key.private_key_path),
        branch=connection.branch,
        custom_domain=target.custom_domain if target else None,
    )


def deploy_blockers(run: ExportRun | None, connection) -> list[str]:
    blockers: list[str] = []
    if run is None or not run.output_path:
        return ["Export not built yet"]
    workspace = Path(run.output_path)
    if not (workspace / "dist" / "index.html").is_file():
        blockers.append("Export not built yet")
    if run.status != "repo_shaped" or run.stage not in {"github_publish_not_implemented", "published"}:
        blockers.append("Repo shaping not completed")
    repo_path = workspace / "repo"
    if not (repo_path / "index.html").is_file():
        blockers.append("Repo shaping not completed")
    if not connection.deploy_key.configured or not Path(connection.deploy_key.private_key_path).is_file():
        blockers.append("SSH deploy key missing")
    if not connection.remote_url:
        blockers.append("Git remote not configured")
    if not connection.ready_for_push or connection.remote_url and not remote_is_reachable(
        remote_url=connection.remote_url,
        private_key_path=Path(connection.deploy_key.private_key_path),
    ):
        blockers.append("Repo not ready for push")
    return blockers


def remote_is_reachable(*, remote_url: str, private_key_path: Path) -> bool:
    result = subprocess.run(
        ["git", "ls-remote", remote_url, "HEAD", "refs/heads/main"],
        env=_git_env(private_key_path),
        text=True,
        capture_output=True,
        check=False,
        timeout=30,
    )
    return result.returncode == 0


def push_repo_to_remote(
    *, run: ExportRun, repo_path: Path, remote_url: str, private_key_path: Path, branch: str, custom_domain: str | None = None
) -> ExportPublishResult:
    publish_root = Path(run.output_path or "") / "work" / "publish-repo"
    if publish_root.exists():
        shutil.rmtree(publish_root)
    publish_root.parent.mkdir(parents=True, exist_ok=True)
    env = _git_env(private_key_path)
    # Only the latest version is needed: every publish replaces the whole tree, and a full
    # clone grows with each publish because the history keeps every earlier set of pictures.
    _run_git(
        ["git", "clone", "--depth", "1", "--single-branch", "--no-tags", remote_url, str(publish_root)],
        cwd=repo_path,
        env=env,
        timeout=REMOTE_GIT_TIMEOUT_SECONDS,
    )
    _run_git(["git", "checkout", "-B", branch], cwd=publish_root, env=env)
    _replace_tree(repo_path, publish_root)
    if custom_domain:
        # The domain set in FaberMax wins over a CNAME the repository already had.
        (publish_root / "CNAME").write_text(f"{custom_domain}\n", encoding="utf-8")
    _run_git(["git", "add", "-A"], cwd=publish_root, env=env)
    changed = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=publish_root, env=env, check=False).returncode != 0
    if not changed:
        return ExportPublishResult(status="unchanged", message="GitHub repository already matches the latest export. No new commit was pushed. Check GitHub Pages for deployment status.", blockers=[], run_id=run.id, repo_path=str(repo_path), remote_url=remote_url, branch=branch)
    _run_git(["git", "-c", "user.name=FaberMax Deploy", "-c", "user.email=deploy@fabermax.local", "commit", "-m", f"Publish CMS export {run.id}"], cwd=publish_root, env=env)
    commit = _run_git(["git", "rev-parse", "HEAD"], cwd=publish_root, env=env).strip()
    _run_git(["git", "push", "origin", branch], cwd=publish_root, env=env, timeout=REMOTE_GIT_TIMEOUT_SECONDS)
    return ExportPublishResult(status="published", message="Export pushed to GitHub. Check GitHub Pages for deployment status.", blockers=[], run_id=run.id, repo_path=str(repo_path), remote_url=remote_url, branch=branch, commit=commit)


def _replace_tree(source: Path, target: Path) -> None:
    source_cname = source / "CNAME"
    target_cname = target / "CNAME"
    # Check before deleting anything, and compare bytes without domain normalization.
    if (source_cname.exists() and target_cname.exists()
            and source_cname.read_bytes() != target_cname.read_bytes()):
        raise ExportPublishError("CNAME conflict: generated output differs from destination; destination left unchanged.")
    preserve_cname = target_cname.exists() and not source_cname.exists()

    for child in target.iterdir():
        if child.name == ".git" or (child.name == "CNAME" and preserve_cname):
            continue
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()
    for child in source.iterdir():
        if child.name == ".git":
            continue
        destination = target / child.name
        if child.is_dir():
            shutil.copytree(child, destination)
        else:
            shutil.copy2(child, destination)


def _git_env(private_key_path: Path) -> dict[str, str]:
    if private_key_path.is_file():
        key = shlex.quote(str(private_key_path))
        known_hosts = shlex.quote(str(private_key_path.parent / "known_hosts"))
        return {**os.environ, "GIT_SSH_COMMAND": f"ssh -i {key} -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile={known_hosts}"}
    return dict(os.environ)


def _run_git(command: list[str], *, cwd: Path, env: dict[str, str], timeout: int = LOCAL_GIT_TIMEOUT_SECONDS) -> str:
    try:
        result = subprocess.run(command, cwd=cwd, env=env, text=True, capture_output=True, check=False, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        raise ExportPublishError(
            f"GitHub took too long to answer during `git {_git_step(command)}`. "
            "Nothing new was published; try Publish again.",
            detail=f"Timed out after {timeout} seconds: {' '.join(command)}",
        ) from exc
    if result.returncode != 0:
        output = "\n".join(part for part in [result.stdout, result.stderr] if part).strip()
        raise ExportPublishError(
            f"GitHub publish failed during `git {_git_step(command)}`.",
            detail=output or f"Command failed: {' '.join(command)}",
        )
    return result.stdout.strip()


def _git_step(command: list[str]) -> str:
    """The git subcommand, skipping options such as `-c user.name=...`."""
    args = iter(command[1:])
    for arg in args:
        if arg == "-c":
            next(args, None)
            continue
        if not arg.startswith("-"):
            return arg
    return "command"
