"""Where a site is in a sale, and what that allows.

FaberMax builds a site for a business before they buy: a demo, to show at
the meeting. A business that says no keeps its site, marked "said_no", so
FaberMax can go back later with something better. Neither may go public:
no GitHub repository, no published copy, no custom domain. Their photos and
words stay private until the owner says yes and the site becomes a customer.

Only a platform operator (FaberMax) sets the stage.
"""
from __future__ import annotations

from typing import Literal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AdminUser, Site
from app.services.errors import DomainError
from app.services.sites.context import active_site_id
from app.services.sites.errors import site_not_found

SiteStage = Literal["customer", "demo", "said_no"]
SITE_STAGES: tuple[SiteStage, ...] = ("customer", "demo", "said_no")
PUBLIC_STAGE: SiteStage = "customer"


def site_not_public_yet() -> DomainError:
    return DomainError(
        code="SITE_NOT_PUBLIC_YET",
        message="This is a demo site. It can go public once FaberMax makes it a customer site.",
        status_code=409,
    )


def stage_operator_only() -> DomainError:
    return DomainError(code="SITE_STAGE_OPERATOR_ONLY", message="Only FaberMax can change a site's stage", status_code=403)


def may_go_public(db: Session) -> bool:
    """Whether the active site may publish, connect a repository or take a domain."""
    stage = db.execute(select(Site.stage).where(Site.id == active_site_id(db))).scalar_one_or_none()
    return stage in (None, PUBLIC_STAGE)


def ensure_may_go_public(db: Session) -> None:
    if not may_go_public(db):
        raise site_not_public_yet()


def set_site_stage(db: Session, user: AdminUser, slug: str, stage: SiteStage) -> Site:
    if not user.is_platform_operator:
        raise stage_operator_only()
    site = db.execute(select(Site).where(Site.slug == slug.strip().lower())).scalar_one_or_none()
    if site is None:
        raise site_not_found()
    site.stage = stage
    db.commit()
    return site
