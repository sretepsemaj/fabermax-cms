from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.admin_session import AdminSession
from app.models.admin_user import AdminUser
from app.services.auth._tokens import hash_session_token
from app.utils.time import utc_now


def get_admin_user_for_session_cookie(
    db: Session,
    raw_token: str,
) -> AdminUser | None:
    if not raw_token:
        return None

    token_hash = hash_session_token(raw_token)
    now = utc_now()

    stmt = (
        select(AdminSession)
        .options(joinedload(AdminSession.user))
        .where(
            AdminSession.session_token_hash == token_hash,
            AdminSession.revoked_at.is_(None),
            AdminSession.expires_at > now,
        )
        .limit(1)
    )
    session = db.execute(stmt).scalar_one_or_none()
    if not session:
        return None

    user = session.user
    if not user or not user.is_active:
        return None

    return user



def get_admin_session_for_cookie(db: Session, raw_token: str) -> AdminSession | None:
    """The live session behind a cookie, or None."""
    if not raw_token:
        return None
    return db.execute(
        select(AdminSession).where(
            AdminSession.session_token_hash == hash_session_token(raw_token),
            AdminSession.revoked_at.is_(None),
            AdminSession.expires_at > utc_now(),
        )
    ).scalar_one_or_none()
