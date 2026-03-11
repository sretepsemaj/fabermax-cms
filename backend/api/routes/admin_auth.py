from __future__ import annotations

import os

from fastapi import APIRouter, Depends, Response

from api.deps import AdminLoginRequest, perform_admin_login, perform_admin_logout, require_admin_user
from api.services import admin_auth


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


@router.post("/admin/auth/login")
def login(
    response: Response,
    result: tuple = Depends(perform_admin_login),
):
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

    return {"ok": True, "user": {"id": user.id, "username": user.username}}


@router.post("/admin/auth/logout")
def logout(
    response: Response,
    _: None = Depends(perform_admin_logout),
):
    response.delete_cookie(
        key=admin_auth.cookie_name(),
        path="/",
        samesite=_cookie_samesite(),
        secure=_cookie_secure(),
    )
    return {"ok": True}


@router.get("/admin/auth/me")
def me(user=Depends(require_admin_user)):
    return {"id": user.id, "username": user.username, "is_active": user.is_active}
