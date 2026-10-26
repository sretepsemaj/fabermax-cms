from __future__ import annotations

import os
import subprocess
from pathlib import Path

from app.models import SitePublishTarget
from app.schemas.export import ExportDeployKeyStatus, ExportRepoConnection
from app.services.export.errors import publish_target_missing

DEFAULT_KEY_ROOT = Path("/opt/fabermax/secrets/ssh")


def get_repo_connection_status(target: SitePublishTarget | None) -> ExportRepoConnection:
    """Where and whether this site can publish; empty when it has no target."""
    if target is None:
        return ExportRepoConnection(
            owner="",
            repo="",
            remote_url="",
            deploy_key=ExportDeployKeyStatus(configured=False, private_key_path="", public_key_path=""),
            ready_for_push=False,
        )

    private_path = deploy_private_key_path(target)
    public_path = deploy_public_key_path(target)
    public_key = _read_public_key(public_path)
    fingerprint = deploy_public_key_fingerprint(public_path) if public_key else None
    configured = private_path.is_file() and public_path.is_file() and bool(public_key)
    return ExportRepoConnection(
        owner=target.owner,
        repo=target.repo,
        remote_url=target.remote_url,
        branch=target.branch,
        pages_source="root",
        deploy_key=ExportDeployKeyStatus(
            configured=configured,
            private_key_path=str(private_path),
            public_key_path=str(public_path),
            public_key=public_key,
            fingerprint=fingerprint,
        ),
        ready_for_push=configured,
    )


def ensure_deploy_key(target: SitePublishTarget | None) -> ExportRepoConnection:
    if target is None:
        raise publish_target_missing()
    private_path = deploy_private_key_path(target)
    public_path = deploy_public_key_path(target)
    private_path.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
    private_path.parent.chmod(0o700)
    if not private_path.exists() or not public_path.exists():
        result = subprocess.run(
            [
                "ssh-keygen",
                "-t",
                "ed25519",
                "-C",
                f"fabermax-deploy:{target.owner}/{target.repo}",
                "-f",
                str(private_path),
                "-N",
                "",
            ],
            text=True,
            capture_output=True,
            check=False,
        )
        if result.returncode != 0:
            output = "\n".join(part for part in [result.stdout, result.stderr] if part).strip()
            raise RuntimeError(output or f"ssh-keygen exited with {result.returncode}")
    private_path.chmod(0o600)
    public_path.chmod(0o644)
    private_path.parent.chmod(0o700)
    return get_repo_connection_status(target)


def deploy_private_key_path(target: SitePublishTarget) -> Path:
    """The site's deploy key. A key from before per-site folders keeps working until moved."""
    site_key = site_deploy_key_path(target)
    legacy_key = legacy_deploy_key_path(target)
    if not site_key.exists() and legacy_key.exists():
        return legacy_key
    return site_key


def deploy_public_key_path(target: SitePublishTarget) -> Path:
    return deploy_private_key_path(target).with_suffix(".pub")


def site_deploy_key_path(target: SitePublishTarget) -> Path:
    return deploy_key_root() / "sites" / target.site.public_id / "id_ed25519"


def legacy_deploy_key_path(target: SitePublishTarget) -> Path:
    # Keys were stored per repository name before they were stored per site.
    return deploy_key_root() / target.repo / "id_ed25519"


def deploy_key_root() -> Path:
    return Path(os.environ.get("FABERMAX_DEPLOY_KEY_ROOT", str(DEFAULT_KEY_ROOT)))


def deploy_public_key_fingerprint(path: Path) -> str | None:
    result = subprocess.run(["ssh-keygen", "-lf", str(path)], text=True, capture_output=True, check=False)
    if result.returncode != 0:
        return None
    return result.stdout.strip() or None


def _read_public_key(path: Path) -> str | None:
    if not path.is_file():
        return None
    value = path.read_text(encoding="utf-8").strip()
    return value or None
