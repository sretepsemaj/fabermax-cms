from __future__ import annotations

import base64
import hashlib
import hmac
import os
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.admin_session import AdminSession
from app.models.admin_user import AdminUser


def _now_utc() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _session_ttl_days() -> int:
    raw = os.getenv("ADMIN_SESSION_TTL_DAYS", "1").strip()
    try:
        days = int(raw)
    except ValueError:
        raise HTTPException(500, "Invalid ADMIN_SESSION_TTL_DAYS")
    if days <= 0:
        raise HTTPException(500, "Invalid ADMIN_SESSION_TTL_DAYS")
    return days


def _session_cookie_name() -> str:
    return (
        os.getenv("ADMIN_SESSION_COOKIE_NAME", "admin_session").strip()
        or "admin_session"
    )


def _session_token_pepper() -> bytes:
    pepper = os.getenv("ADMIN_SESSION_PEPPER", "")
    return pepper.encode("utf-8")


def generate_session_token() -> str:
    return secrets.token_urlsafe(48)


def hash_session_token(raw_token: str) -> str:
    token_bytes = raw_token.encode("utf-8")
    digest = hashlib.sha256(_session_token_pepper() + token_bytes).hexdigest()
    return digest


def _constant_time_equals(a: str, b: str) -> bool:
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))


def _pbkdf2_sha256_hash(password: str, salt: bytes, iterations: int) -> str:
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return base64.urlsafe_b64encode(dk).decode("utf-8").rstrip("=")


def verify_password(password: str, stored_hash: str) -> bool:
    stored_hash = (stored_hash or "").strip()
    if not stored_hash:
        return False

    if stored_hash.startswith("pbkdf2_sha256$"):
        parts = stored_hash.split("$")
        if len(parts) != 4:
            return False
        _, iter_s, salt_b64, hash_b64 = parts
        try:
            iterations = int(iter_s)
        except ValueError:
            return False
        try:
            salt = base64.urlsafe_b64decode(salt_b64 + "==")
        except Exception:
            return False
        calc = _pbkdf2_sha256_hash(password, salt=salt, iterations=iterations)
        return _constant_time_equals(calc, hash_b64)

    if stored_hash.startswith("sha256$"):
        expected = stored_hash.split("$", 1)[1]
        calc = hashlib.sha256(password.encode("utf-8")).hexdigest()
        return _constant_time_equals(calc, expected)

    if len(stored_hash) == 64 and all(
        c in "0123456789abcdef" for c in stored_hash.lower()
    ):
        calc = hashlib.sha256(password.encode("utf-8")).hexdigest()
        return _constant_time_equals(calc, stored_hash)

    return False


def create_session(db: Session, user: AdminUser) -> tuple[str, AdminSession]:
    raw_token = generate_session_token()
    token_hash = hash_session_token(raw_token)
    expires_at = _now_utc() + timedelta(days=_session_ttl_days())

    session = AdminSession(
        user_id=user.id, session_token_hash=token_hash, expires_at=expires_at
    )
    db.add(session)
    user.last_login_at = _now_utc()
    db.commit()
    db.refresh(session)

    return raw_token, session


def authenticate_and_create_session(
    db: Session, username: str, password: str
) -> tuple[AdminUser, str]:
    stmt = select(AdminUser).where(AdminUser.username == username)
    user = db.execute(stmt).scalar_one_or_none()
    if not user or not user.is_active:
        raise HTTPException(401, "Unauthorized")

    if not verify_password(password=password, stored_hash=user.password_hash):
        raise HTTPException(401, "Unauthorized")

    raw_token, _ = create_session(db, user=user)
    return user, raw_token


def get_user_for_session_cookie(db: Session, raw_token: str) -> AdminUser | None:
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


def revoke_session_for_cookie(db: Session, raw_token: str) -> bool:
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


def cookie_name() -> str:
    return _session_cookie_name()


def cookie_max_age_seconds() -> int:
    return _session_ttl_days() * 24 * 60 * 60
