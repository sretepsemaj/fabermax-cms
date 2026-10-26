from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.models import AdminInvite, AdminUser
from app.services.auth._passwords import make_password_hash
from app.services.auth.admin.invites import hash_invite_token

AUTH_URL = "/api/admin/v1/auth"
SESSION_COOKIE = "admin_session"

SIGNUP_EMAIL = "signup@example.com"
SIGNUP_PASSWORD = "test-signup-password1"
SIGNUP_INVITE_TOKEN = "test-signup-invite-token"


def _now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def signup_payload(
    *,
    email: str = SIGNUP_EMAIL,
    password: str = SIGNUP_PASSWORD,
    invite_token: str = SIGNUP_INVITE_TOKEN,
) -> dict[str, str]:
    return {"email": email, "password": password, "invite_token": invite_token}


def seed_admin_user(
    db: Session,
    *,
    username: str,
    password: str,
    email: str | None = None,
    is_active: bool = True,
) -> AdminUser:
    """Insert an admin with a cheap password hash, like the conftest admin."""
    user = AdminUser(
        username=username,
        email=email,
        password_hash=make_password_hash(password, iterations=1000),
        is_active=is_active,
    )
    db.add(user)
    db.commit()
    return user


def seed_invite(
    db: Session,
    *,
    email: str = SIGNUP_EMAIL,
    token: str = SIGNUP_INVITE_TOKEN,
    expires_in: timedelta = timedelta(days=14),
    accepted: bool = False,
    revoked: bool = False,
) -> AdminInvite:
    """Insert a signup invite, stored by token hash as the app expects."""
    now = _now()
    invite = AdminInvite(
        email=email,
        invite_token_hash=hash_invite_token(token),
        expires_at=now + expires_in,
        accepted_at=now if accepted else None,
        revoked_at=now if revoked else None,
    )
    db.add(invite)
    db.commit()
    return invite
