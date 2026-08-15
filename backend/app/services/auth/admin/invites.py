from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from typing import NoReturn

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.admin_invite import AdminInvite
from app.services.auth._config import admin_invite_token_pepper


def _now_utc() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _invalid_email() -> NoReturn:
    raise HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        detail="ADMIN_SIGNUP_INVALID_EMAIL",
    )


def _weak_password() -> NoReturn:
    raise HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        detail="ADMIN_SIGNUP_WEAK_PASSWORD",
    )


def _invalid_invite() -> NoReturn:
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="ADMIN_SIGNUP_INVITE_INVALID",
    )


def normalize_email(email: str) -> str:
    normalized = (email or "").strip().lower()
    if not normalized:
        _invalid_email()

    if any(char.isspace() for char in normalized):
        _invalid_email()

    if normalized.count("@") != 1:
        _invalid_email()

    local, domain = normalized.split("@", 1)
    if not local or not domain:
        _invalid_email()

    if len(normalized) > 320 or len(local) > 64 or len(domain) > 255:
        _invalid_email()

    return normalized


def validate_password_for_signup(password: str) -> None:
    if not isinstance(password, str):
        _weak_password()

    if len(password) < 12 or len(password) > 128:
        _weak_password()

    if not password.strip():
        _weak_password()

    has_letter = any(char.isalpha() for char in password)
    has_number_or_symbol = any(
        char.isdigit() or (not char.isalnum() and not char.isspace())
        for char in password
    )
    if not has_letter or not has_number_or_symbol:
        _weak_password()


def hash_invite_token(raw_token: str) -> str:
    token_bytes = raw_token.encode("utf-8")
    return hashlib.sha256(admin_invite_token_pepper() + token_bytes).hexdigest()


def get_valid_invite_for_signup(
    db: Session,
    email: str,
    raw_token: str,
) -> AdminInvite:
    normalized_email = normalize_email(email)
    token_hash = hash_invite_token(raw_token or "")

    stmt = (
        select(AdminInvite)
        .where(AdminInvite.invite_token_hash == token_hash)
        .limit(1)
    )
    invite = db.execute(stmt).scalar_one_or_none()
    if not invite:
        _invalid_invite()

    invite_email = normalize_email(invite.email)
    if invite_email != normalized_email:
        _invalid_invite()

    if invite.accepted_at is not None:
        _invalid_invite()

    if invite.revoked_at is not None:
        _invalid_invite()

    if invite.expires_at <= _now_utc():
        _invalid_invite()

    return invite
