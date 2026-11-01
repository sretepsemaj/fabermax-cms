from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import DEFAULT_SITE_SLUG
from app.models import Site
from app.services.sites.commands import create_site


def get_default_site(db: Session) -> Site:
    """The site used when a request does not name one.

    CMS_DEFAULT_SITE picks it by slug; otherwise it is the first site. A new
    installation without any site gets one, like the settings tables create
    their row on first use.
    """
    site = find_default_site(db)
    return site if site is not None else create_site(db, name="My Site")


def find_default_site(db: Session) -> Site | None:
    """Resolve the default without creating anything (for read-only plans)."""
    if DEFAULT_SITE_SLUG:
        site = db.execute(select(Site).where(Site.slug == DEFAULT_SITE_SLUG)).scalar_one_or_none()
        if site is None:
            raise LookupError(f"CMS_DEFAULT_SITE={DEFAULT_SITE_SLUG!r} does not name an existing site")
        return site

    return db.execute(select(Site).order_by(Site.id).limit(1)).scalar_one_or_none()


ORIGINAL_SITE_ID = 1


def original_site_public_id(db: Session) -> str | None:
    """Public id of the installation's first site, which owned media from before per-site folders."""
    site = db.get(Site, ORIGINAL_SITE_ID)
    return site.public_id if site is not None else None
