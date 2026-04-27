from __future__ import annotations

import os
from typing import Any

from fastapi import APIRouter, Depends, Response

from app.api.deps import (
    perform_admin_login,
    perform_admin_logout,
    require_admin_user,
)
from app.models.admin_user import AdminUser
from app.schemas.admin_auth import AdminLoginResponse, AdminMeResponse
from app.services import admin_auth

router = APIRouter()


def _cookie_secure() -> bool:
    raw = os.getenv("ADMIN_SESSION_COOKIE_SECURE", "")
    if raw.strip() == "":
        return os.getenv("ENV", "").lower() in {"prod", "production"}
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _cookie_samesite() -> str:
    raw = os.getenv("ADMIN_SESSION_COOKIE_SAMESITE", "lax").strip().lower()
    if raw not in {"lax", "strict", "none"}:
        return "lax"
    return raw


def _admin_user_response(user: AdminUser) -> dict[str, Any]:
    return {
        "id": user.id,
        "username": user.username,
        "is_active": bool(user.is_active),
        "last_login_at": user.last_login_at.isoformat()
        if user.last_login_at
        else None,
    }


@router.post("/login", response_model=AdminLoginResponse)
def login(
    response: Response,
    result: tuple[AdminUser, str] = Depends(perform_admin_login),
) -> dict[str, Any]:
    user, raw_token = result

    response.set_cookie(
        key=admin_auth.cookie_name(),
        value=raw_token,
        httponly=True,
        samesite=_cookie_samesite(),
        secure=_cookie_secure(),
        max_age=admin_auth.cookie_max_age_seconds(),
        path="/",
    )

    return {"user": _admin_user_response(user)}


@router.post("/logout")
def logout(
    response: Response,
    _: None = Depends(perform_admin_logout),
) -> dict[str, bool]:
    response.delete_cookie(
        key=admin_auth.cookie_name(),
        path="/",
        samesite=_cookie_samesite(),
        secure=_cookie_secure(),
    )
    return {"ok": True}


@router.get("/me", response_model=AdminMeResponse)
def me(user: AdminUser = Depends(require_admin_user)) -> dict[str, Any]:
    return {"user": _admin_user_response(user)}