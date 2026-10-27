from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy import or_, select, update
from sqlalchemy.orm import Session

from app.models import AdminSession, AdminUser, Site, SiteMembership
from app.services.auth._passwords import make_password_hash
from app.services.auth.admin.invites import (
    normalize_email,
    validate_password_for_signup,
)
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
    _revoke_sessions(db, user)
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


SITE_ROLES = ("owner", "editor")


def create_admin_user(db: Session, email: str, password: str) -> AdminUser:
    """An account that logs in with its email, following the signup rules."""
    normalized = _checked_email(email)
    _check_password(password)
    if db.execute(
        select(AdminUser.id).where(or_(AdminUser.email == normalized, AdminUser.username == normalized))
    ).first():
        raise AdminAccessError(f"An admin user {normalized!r} already exists")
    user = AdminUser(
        username=normalized,
        email=normalized,
        password_hash=make_password_hash(password),
        is_active=True,
    )
    db.add(user)
    db.commit()
    return user


def set_admin_password(db: Session, login: str, password: str) -> AdminUser:
    """Replace an account's password and end its open sessions."""
    user = find_admin_user(db, login)
    _check_password(password)
    user.password_hash = make_password_hash(password)
    _revoke_sessions(db, user)
    db.commit()
    return user


def add_site_member(db: Session, login: str, site_slug: str, *, role: str = "owner") -> SiteMembership:
    """Give an account a role on a site, or change the role it has."""
    if role not in SITE_ROLES:
        raise AdminAccessError(f"Role must be one of {', '.join(SITE_ROLES)}")
    user = find_admin_user(db, login)
    site = db.execute(select(Site).where(Site.slug == site_slug.strip().lower())).scalar_one_or_none()
    if site is None:
        raise AdminAccessError(f"No site {site_slug!r}")
    membership = db.execute(
        select(SiteMembership).where(SiteMembership.site_id == site.id, SiteMembership.admin_user_id == user.id)
    ).scalar_one_or_none()
    if membership is None:
        membership = SiteMembership(site_id=site.id, admin_user_id=user.id, role=role)
        db.add(membership)
    else:
        membership.role = role
    db.commit()
    return membership


def _checked_email(email: str) -> str:
    try:
        return normalize_email(email)
    except HTTPException as exc:
        raise AdminAccessError(f"Invalid email {email!r}") from exc


def _check_password(password: str) -> None:
    try:
        validate_password_for_signup(password)
    except HTTPException as exc:
        raise AdminAccessError("Password does not meet the signup requirements") from exc


def _revoke_sessions(db: Session, user: AdminUser) -> None:
    db.execute(
        update(AdminSession)
        .where(AdminSession.user_id == user.id, AdminSession.revoked_at.is_(None))
        .values(revoked_at=utc_now())
    )
