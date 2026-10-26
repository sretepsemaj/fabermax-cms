from __future__ import annotations

from sqlalchemy import or_, select, update
from sqlalchemy.orm import Session

from app.models import AdminSession, AdminUser
from app.utils.time import utc_now


class AdminAccessError(Exception):
    """An account change that was refused; the message says why."""


def find_admin_user(db: Session, login: str) -> AdminUser:
    """An admin user by email or username (case-insensitive)."""
    normalized = login.strip().lower()
    user = db.execute(
        select(AdminUser).where(or_(AdminUser.email == normalized, AdminUser.username == normalized))
    ).scalar_one_or_none()
    if user is None:
        raise AdminAccessError(f"No admin user {login!r}")
    return user


def set_platform_operator(db: Session, login: str, *, enabled: bool = True) -> AdminUser:
    """Grant or remove access to every site without a membership."""
    user = find_admin_user(db, login)
    if not enabled and user.is_platform_operator:
        _require_another_active_operator(db, user)
    user.is_platform_operator = enabled
    db.commit()
    return user


def deactivate_admin_user(db: Session, login: str) -> AdminUser:
    """Block an account from logging in and end its open sessions."""
    user = find_admin_user(db, login)
    _require_another_active_operator(db, user)
    user.is_active = False
    db.execute(
        update(AdminSession)
        .where(AdminSession.user_id == user.id, AdminSession.revoked_at.is_(None))
        .values(revoked_at=utc_now())
    )
    db.commit()
    return user


def _require_another_active_operator(db: Session, user: AdminUser) -> None:
    # Never leave the platform without an operator who can still log in.
    other = db.execute(
        select(AdminUser.id).where(
            AdminUser.id != user.id,
            AdminUser.is_active.is_(True),
            AdminUser.is_platform_operator.is_(True),
        )
    ).first()
    if other is None:
        raise AdminAccessError(
            f"Refused: {user.email or user.username} is the last active platform operator, "
            "or no other active operator exists yet. Make another account an operator first."
        )
