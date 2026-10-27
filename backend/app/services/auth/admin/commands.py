from __future__ import annotations

import secrets
from datetime import timedelta

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models.admin_session import AdminSession
from app.models.admin_user import AdminUser
from app.models.site_membership import SiteMembership
from app.services.auth._config import admin_session_ttl_days
from app.services.auth._passwords import make_password_hash, verify_password
from app.services.auth._tokens import generate_session_token, hash_session_token
from app.services.auth.admin.invites import (
    get_valid_invite_for_signup,
    normalize_email,
    validate_password_for_signup,
)
from app.services.sites.setup import create_new_site
from app.utils.time import utc_now


def create_admin_session(
    db: Session, user: AdminUser, *, login_id: str | None = None
) -> tuple[str, AdminSession]:
    """A new session; part of the sign-in `login_id`, or the start of a new one."""
    raw_token = generate_session_token()
    token_hash = hash_session_token(raw_token)
    expires_at = utc_now() + timedelta(days=admin_session_ttl_days())

    session = AdminSession(
        user_id=user.id,
        session_token_hash=token_hash,
        login_id=login_id or secrets.token_urlsafe(16),
        expires_at=expires_at,
    )
    db.add(session)
    user.last_login_at = utc_now()
    db.commit()
    db.refresh(session)

    return raw_token, session


def authenticate_admin_and_create_session(
    db: Session,
    password: str,
    username: str | None = None,
    email: str | None = None,
) -> tuple[AdminUser, str]:
    user: AdminUser | None = None

    if email:
        try:
            normalized_email = normalize_email(email)
        except HTTPException:
            raise HTTPException(401, "Unauthorized")
        user = db.execute(
            select(AdminUser).where(AdminUser.email == normalized_email)
        ).scalar_one_or_none()
        if not user:
            user = db.execute(
                select(AdminUser).where(AdminUser.username == normalized_email)
            ).scalar_one_or_none()
    elif username:
        user = db.execute(
            select(AdminUser).where(AdminUser.username == username)
        ).scalar_one_or_none()

    if not user or not user.is_active:
        raise HTTPException(401, "Unauthorized")

    if not verify_password(password=password, stored_hash=user.password_hash):
        raise HTTPException(401, "Unauthorized")

    raw_token, _ = create_admin_session(db, user=user)
    return user, raw_token


def signup_admin_and_create_session(
    db: Session,
    email: str,
    password: str,
    invite_token: str,
) -> tuple[AdminUser, str]:
    normalized_email = normalize_email(email)
    invite = get_valid_invite_for_signup(
        db, email=normalized_email, raw_token=invite_token
    )

    existing = db.execute(
        select(AdminUser).where(
            (AdminUser.email == normalized_email)
            | (AdminUser.username == normalized_email)
        )
    ).scalar_one_or_none()
    if existing:
        raise HTTPException(409, "ADMIN_SIGNUP_ACCOUNT_EXISTS")

    validate_password_for_signup(password)
    now = utc_now()

    user = AdminUser(
        username=normalized_email,
        email=normalized_email,
        password_hash=make_password_hash(password),
        is_active=True,
        signup_completed_at=now,
    )
    db.add(user)
    db.flush()

    invite.accepted_at = now
    invite.accepted_user_id = user.id
    # What the invite gives. A new site commits the account with it; a slug
    # refused by create_site raises before anything is committed.
    if invite.site_name:
        site = create_new_site(db, name=invite.site_name)
        db.add(SiteMembership(site_id=site.id, admin_user_id=user.id, role="owner"))
    elif invite.site_id is not None:
        db.add(SiteMembership(site_id=invite.site_id, admin_user_id=user.id, role=invite.site_role or "editor"))
    db.commit()
    db.refresh(user)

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

    # The whole sign-in: this session and every one it handed off to or came from.
    now = utc_now()
    if session.login_id is None:
        if session.revoked_at is None:
            session.revoked_at = now
    else:
        db.execute(
            update(AdminSession)
            .where(AdminSession.login_id == session.login_id, AdminSession.revoked_at.is_(None))
            .values(revoked_at=now)
        )
    db.commit()

    return True

