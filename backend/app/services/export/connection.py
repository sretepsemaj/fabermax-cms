from __future__ import annotations

import os
import subprocess
from pathlib import Path

from app.schemas.export import ExportDeployKeyStatus, ExportRepoConnection

DEFAULT_OWNER = "wendyfostercreative"
DEFAULT_REPO = "wendyfostercreative-site"
DEFAULT_REMOTE_URL = "git@github.com:wendyfostercreative/wendyfostercreative-site.git"
DEFAULT_KEY_ROOT = Path("/opt/fabermax/secrets/ssh")


def get_repo_connection_status() -> ExportRepoConnection:
    private_path = deploy_private_key_path()
    public_path = deploy_public_key_path()
    public_key = _read_public_key(public_path)
    fingerprint = deploy_public_key_fingerprint(public_path) if public_key else None
    configured = private_path.is_file() and public_path.is_file() and bool(public_key)
    return ExportRepoConnection(
        owner=repo_owner(),
        repo=repo_name(),
        remote_url=repo_remote_url(),
        branch="main",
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


def ensure_deploy_key() -> ExportRepoConnection:
    private_path = deploy_private_key_path()
    public_path = deploy_public_key_path()
    private_path.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
    private_path.parent.chmod(0o700)
    if not private_path.exists() or not public_path.exists():
        result = subprocess.run(
            [
                "ssh-keygen",
                "-t",
                "ed25519",
                "-C",
                f"fabermax-deploy:{repo_owner()}/{repo_name()}",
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
    return get_repo_connection_status()


def deploy_private_key_path() -> Path:
    return deploy_key_root() / repo_name() / "id_ed25519"


def repo_owner() -> str:
    return os.environ.get("FABERMAX_EXPORT_REPO_OWNER", DEFAULT_OWNER)


def repo_name() -> str:
    return os.environ.get("FABERMAX_EXPORT_REPO_NAME", DEFAULT_REPO)


def repo_remote_url() -> str:
    return os.environ.get("FABERMAX_EXPORT_REMOTE_URL", DEFAULT_REMOTE_URL)


def deploy_public_key_path() -> Path:
    return deploy_private_key_path().with_suffix(".pub")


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
