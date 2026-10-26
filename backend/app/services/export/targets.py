from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import SitePublishTarget
from app.services.sites.context import active_site_id


def get_publish_target(db: Session) -> SitePublishTarget | None:
    """The active site's publish target, or None when it has not been set up."""
    return db.execute(
        select(SitePublishTarget).where(SitePublishTarget.site_id == active_site_id(db))
    ).scalar_one_or_none()
