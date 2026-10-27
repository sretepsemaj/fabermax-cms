from __future__ import annotations

import secrets
from datetime import timedelta

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import AdminLoginHandoff, AdminUser, Site
from app.services.auth._tokens import hash_session_token
from app.services.errors import DomainError
from app.services.sites.access import site_role
from app.utils.time import utc_now

# Long enough for one redirect, short enough that a code seen in a log or a
# browser history is already useless.
HANDOFF_TTL = timedelta(seconds=60)


def handoff_invalid() -> DomainError:
    return DomainError(
        code="ADMIN_HANDOFF_INVALID",
        message="This sign-in link has expired or was already used. Sign in again.",
        status_code=401,
    )


def _hash(raw_code: str) -> str:
    # Its own prefix, so a handoff code can never match a session token hash.
    return hash_session_token(f"handoff:{raw_code}")


def create_login_handoff(db: Session, user: AdminUser, site: Site, *, login_id: str | None) -> str:
    """A single-use code that logs the user in on the site's own address, as
    part of the sign-in `login_id`.

    The caller has checked that the user may open the site.
    """
    now = utc_now()
    db.execute(delete(AdminLoginHandoff).where(AdminLoginHandoff.expires_at < now))
    raw_code = secrets.token_urlsafe(32)
    db.add(
        AdminLoginHandoff(
            user_id=user.id,
            site_id=site.id,
            code_hash=_hash(raw_code),
            login_id=login_id,
            expires_at=now + HANDOFF_TTL,
        )
    )
    db.commit()
    return raw_code


def redeem_login_handoff(db: Session, raw_code: str, site: Site | None) -> tuple[AdminUser, str | None]:
    """The user a handoff code was made for and their sign-in, once, on the
    site it was made for.

    `site` is the site whose own address the code arrived on, None for any
    other address.

    Any problem gives the same error, so a failed attempt tells nothing about
    which codes or sites exist.
    """
    handoff = db.execute(
        select(AdminLoginHandoff).where(AdminLoginHandoff.code_hash == _hash(raw_code.strip()))
    ).scalar_one_or_none()
    if handoff is None or handoff.used_at is not None or handoff.expires_at <= utc_now():
        raise handoff_invalid()

    # Spent on the first attempt, even a failing one.
    handoff.used_at = utc_now()
    db.commit()

    user = db.get(AdminUser, handoff.user_id)
    if site is None or handoff.site_id != site.id:
        raise handoff_invalid()
    if user is None or not user.is_active or site_role(db, user, site.id) is None:
        raise handoff_invalid()
    return user, handoff.login_id
