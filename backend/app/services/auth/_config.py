from __future__ import annotations

import os
from typing import Literal

from fastapi import HTTPException


def admin_session_ttl_days() -> int:
    raw = os.getenv("ADMIN_SESSION_TTL_DAYS", "1").strip()
    try:
        days = int(raw)
    except ValueError:
        raise HTTPException(500, "Invalid ADMIN_SESSION_TTL_DAYS")

    if days <= 0:
        raise HTTPException(500, "Invalid ADMIN_SESSION_TTL_DAYS")

    return days


def admin_session_cookie_name() -> str:
    return (
        os.getenv("ADMIN_SESSION_COOKIE_NAME", "admin_session").strip()
        or "admin_session"
    )


def admin_session_cookie_secure() -> bool:
    raw = os.getenv("ADMIN_SESSION_COOKIE_SECURE", "")
    if raw.strip() == "":
        return os.getenv("ENV", "").lower() in {"prod", "production"}
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def admin_session_cookie_samesite() -> Literal["lax", "strict", "none"]:
    raw = os.getenv("ADMIN_SESSION_COOKIE_SAMESITE", "lax").strip().lower()
    if raw == "strict":
        return "strict"
    if raw == "none":
        return "none"
    return "lax"


def admin_session_token_pepper() -> bytes:
    pepper = os.getenv("ADMIN_SESSION_PEPPER", "")
    return pepper.encode("utf-8")


def admin_invite_token_pepper() -> bytes:
    pepper = os.getenv("ADMIN_INVITE_PEPPER", "")
    if not pepper:
        pepper = os.getenv("ADMIN_SESSION_PEPPER", "")
    return pepper.encode("utf-8")


def admin_cookie_max_age_seconds() -> int:
    return admin_session_ttl_days() * 24 * 60 * 60
