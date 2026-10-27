from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import SitePublishTarget
from app.services.sites.context import active_site_id

URL = "/api/admin/v1/export"
RESOURCE = "admin.export"


def set_publish_target(db: Session, *, owner: str, repo: str) -> None:
    """Give the active site a GitHub publish target directly, for tests."""
    db.add(
        SitePublishTarget(
            site_id=active_site_id(db),
            owner=owner,
            repo=repo,
            remote_url=f"git@github.com:{owner}/{repo}.git",
        )
    )
    db.commit()
