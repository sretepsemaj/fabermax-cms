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


def sites_for_user(db: Session, user: AdminUser) -> list[tuple[Site, str]]:
    """Every site the user may open with their role, by name; all sites for an operator."""
    if user.is_platform_operator:
        sites = db.execute(select(Site).order_by(Site.name, Site.id)).scalars()
        return [(site, OPERATOR_ROLE) for site in sites]
    rows = db.execute(
        select(Site, SiteMembership.role)
        .join(SiteMembership, SiteMembership.site_id == Site.id)
        .where(SiteMembership.admin_user_id == user.id)
        .order_by(Site.name, Site.id)
    ).all()
    return [(site, role) for site, role in rows]


def site_context(site: Site, user: AdminUser | None, role: str | None) -> SiteContext:
    return SiteContext(site_id=site.id, site_slug=site.slug, user=user, role=role)
