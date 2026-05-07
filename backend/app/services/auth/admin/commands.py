from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.admin_session import AdminSession
from app.models.admin_user import AdminUser
from app.services.auth._config import admin_session_ttl_days
from app.services.auth._passwords import verify_password
from app.services.auth._tokens import generate_session_token, hash_session_token


def _now_utc() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def create_admin_session(db: Session, user: AdminUser) -> tuple[str, AdminSession]:
    raw_token = generate_session_token()
    token_hash = hash_session_token(raw_token)
    expires_at = _now_utc() + timedelta(days=admin_session_ttl_days())

    session = AdminSession(
        user_id=user.id,
        session_token_hash=token_hash,
        expires_at=expires_at,
    )
    db.add(session)
    user.last_login_at = _now_utc()
    db.commit()
    db.refresh(session)

    return raw_token, session


def authenticate_admin_and_create_session(
    db: Session,
    username: str,
    password: str,
) -> tuple[AdminUser, str]:
    stmt = select(AdminUser).where(AdminUser.username == username)
    user = db.execute(stmt).scalar_one_or_none()
    if not user or not user.is_active:
        raise HTTPException(401, "Unauthorized")

    if not verify_password(password=password, stored_hash=user.password_hash):
        raise HTTPException(401, "Unauthorized")

    raw_token, _ = create_admin_session(db, user=user)
    return user, raw_token


def revoke_admin_session_for_cookie(db: Session, raw_token: str) -> bool:
    if not raw_token:
        return False

    token_hash = hash_session_token(raw_token)
    stmt = (
        select(AdminSession)
        .where(AdminSession.session_token_hash == token_hash)
        .limit(1)
    )
    session = db.execute(stmt).scalar_one_or_none()
    if not session:
        return False

    if session.revoked_at is None:
        session.revoked_at = _now_utc()
        db.commit()

    return True

