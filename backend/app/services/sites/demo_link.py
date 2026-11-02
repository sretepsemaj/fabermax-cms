"""The demo link: one link that shows a business their new home page.

FaberMax makes it on the Sites list for a Demo site and texts it to the
owner (or shows it at the meeting). It is an invite to that one site, so
the same token later signs them up. Opening it sets a cookie that lets
the visitor read the site's pages without logging in; the frontend shows
them only the home page, and every link on it leads to sign-up.

It works while the invite is open (not used, revoked or past its date)
and the site is still a Demo. Once they sign up they are a member, and
the cookie no longer matters.
"""
from __future__ import annotations

import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AdminInvite, AdminUser, Site
from app.services.auth.admin.invites import hash_invite_token, normalize_email
from app.services.errors import DomainError
from app.services.sites.errors import site_not_found
from app.services.sites.stage import stage_operator_only
from app.utils.time import utc_now

DEMO_COOKIE = "fm_demo"
DEMO_LINK_DAYS = 14
# They play with the demo; FaberMax makes them owner when they buy.
DEMO_ROLE = "editor"


@dataclass(frozen=True)
class DemoInvite:
    site: Site
    email: str
    token: str
    expires_at: datetime


def site_not_a_demo() -> DomainError:
    return DomainError(code="SITE_NOT_A_DEMO", message="Mark the site as Demo first", status_code=409)


def create_demo_invite(db: Session, user: AdminUser, slug: str, email: str) -> DemoInvite:
    """A new demo link for the owner's email; an earlier open one for the same email and site stops working."""
    if not user.is_platform_operator:
        raise stage_operator_only()
    site = db.execute(select(Site).where(Site.slug == slug.strip().lower())).scalar_one_or_none()
    if site is None:
        raise site_not_found()
    if site.stage != "demo":
        raise site_not_a_demo()
    email = normalize_email(email)
    now = utc_now()
    for invite in db.execute(
        select(AdminInvite).where(
            AdminInvite.email == email, AdminInvite.site_id == site.id,
            AdminInvite.accepted_at.is_(None), AdminInvite.revoked_at.is_(None),
        )
    ).scalars():
        invite.revoked_at = now
    token = secrets.token_urlsafe(32)
    expires_at = now + timedelta(days=DEMO_LINK_DAYS)
    db.add(AdminInvite(
        email=email, invite_token_hash=hash_invite_token(token), expires_at=expires_at,
        site_id=site.id, site_role=DEMO_ROLE,
    ))
    db.commit()
    return DemoInvite(site=site, email=email, token=token, expires_at=expires_at)


def demo_link_opens(db: Session, raw_token: str | None, site: Site) -> bool:
    """Whether a demo link's token lets a visitor read this site's pages."""
    if not raw_token or site.stage != "demo":
        return False
    invite = db.execute(
        select(AdminInvite).where(AdminInvite.invite_token_hash == hash_invite_token(raw_token))
    ).scalar_one_or_none()
    return (
        invite is not None
        and invite.site_id == site.id
        and invite.accepted_at is None
        and invite.revoked_at is None
        and invite.expires_at > utc_now()
    )
