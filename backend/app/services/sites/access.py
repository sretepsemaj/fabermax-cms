from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AdminUser, Site, SiteMembership

OPERATOR_ROLE = "operator"


@dataclass(frozen=True)
class SiteContext:
    """The site a request works on and who is working on it."""

    site_id: int
    site_slug: str
    user: AdminUser | None
    # "owner" or "editor" from the membership, "operator" for a platform
    # operator, None for an anonymous visitor of a public site.
    role: str | None


def site_role(db: Session, user: AdminUser, site_id: int) -> str | None:
    """How the user may work on the site, or None when they may not."""
    if user.is_platform_operator:
        return OPERATOR_ROLE
    return db.execute(
        select(SiteMembership.role).where(
            SiteMembership.site_id == site_id,
            SiteMembership.admin_user_id == user.id,
        )
    ).scalar_one_or_none()


def site_context(site: Site, user: AdminUser | None, role: str | None) -> SiteContext:
    return SiteContext(site_id=site.id, site_slug=site.slug, user=user, role=role)
