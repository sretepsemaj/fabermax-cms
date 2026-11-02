"""Connecting a site to the GitHub repository it publishes to."""
from __future__ import annotations

from pathlib import Path

from sqlalchemy.orm import Session

from app.models import SitePublishTarget
from app.schemas.export import ExportRepoConnection, ExportRepositoryCheck
from app.services.export.connection import get_repo_connection_status
from app.services.export.errors import publish_target_missing
from app.services.export.publisher import remote_is_reachable
from app.services.export.targets import get_publish_target
from app.services.sites.context import active_site_id
from app.services.sites.stage import ensure_may_go_public


def set_publish_target(db: Session, repository: str) -> ExportRepoConnection:
    """Point the active site at a GitHub repository, given as owner/repo.

    The site keeps its deploy key: it belongs to the site, not the repository,
    so the customer adds the same key to whichever repository they choose.
    """
    ensure_may_go_public(db)
    owner, repo = repository.split("/", 1)
    target = get_publish_target(db)
    if target is None:
        target = SitePublishTarget(site_id=active_site_id(db), provider="github", branch="main")
        db.add(target)
    target.owner = owner
    target.repo = repo
    target.remote_url = f"git@github.com:{owner}/{repo}.git"
    db.commit()
    db.refresh(target)
    return get_repo_connection_status(target)


def check_publish_target(db: Session) -> ExportRepositoryCheck:
    """Whether GitHub lets the site's deploy key reach its repository."""
    target = get_publish_target(db)
    if target is None:
        raise publish_target_missing()
    connection = get_repo_connection_status(target)
    name = f"{target.owner}/{target.repo}"
    if not connection.deploy_key.configured:
        return ExportRepositoryCheck(reachable=False, message="Create the deploy key first, then add it to the repository.")
    if not remote_is_reachable(remote_url=target.remote_url, private_key_path=Path(connection.deploy_key.private_key_path)):
        return ExportRepositoryCheck(
            reachable=False,
            message=(
                f"GitHub did not let FaberMax reach {name}. Check the address, and that the deploy key "
                "is in the repository's Deploy keys with write access."
            ),
        )
    return ExportRepositoryCheck(
        reachable=True,
        message=f"Connected. FaberMax can reach {name}; make sure the key has write access before publishing.",
    )
