from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.admin_session import AdminSession
from app.models.admin_user import AdminUser
from app.services.auth._tokens import hash_session_token


def _now_utc() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def get_admin_user_for_session_cookie(
    db: Session,
    raw_token: str,
) -> AdminUser | None:
    if not raw_token:
        return None

    token_hash = hash_session_token(raw_token)
    now = _now_utc()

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

