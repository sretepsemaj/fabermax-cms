from __future__ import annotations

import os
from typing import Any, Literal

from fastapi import APIRouter, Depends, Response

from app.api.deps import (
    perform_admin_login,
    perform_admin_logout,
    require_admin_user,
)
from app.models.admin_user import AdminUser
from app.schemas.admin_auth import (
    AdminLoginResponse,
    AdminLogoutResponse,
    AdminMeResponse,
)
from app.schemas.api_response import ApiMeta, ApiResponse
from app.services.auth._config import (
    admin_cookie_max_age_seconds,
    admin_session_cookie_name,
)

router = APIRouter()


def _cookie_secure() -> bool:
    raw = os.getenv("ADMIN_SESSION_COOKIE_SECURE", "")
    if raw.strip() == "":
        return os.getenv("ENV", "").lower() in {"prod", "production"}
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _cookie_samesite() -> Literal["lax", "strict", "none"]:
    raw = os.getenv("ADMIN_SESSION_COOKIE_SAMESITE", "lax").strip().lower()
    if raw == "strict":
        return "strict"
    if raw == "none":
        return "none"
    return "lax"


def _admin_user_response(user: AdminUser) -> dict[str, Any]:
    return {
        "id": user.id,
        "username": user.username,
        "is_active": bool(user.is_active),
        "last_login_at": user.last_login_at.isoformat() if user.last_login_at else None,
    }


@router.post(
    "/login",
    response_model=ApiResponse[AdminLoginResponse],
    summary="Log in to the admin API",
    description=(
        "Authenticates an admin user and sets the admin session cookie. "
        "Returns the authenticated user in data.user using the standard API envelope."
    ),
    response_description="The authenticated admin user wrapped in the standard API envelope.",
)
def login(
    response: Response,
    result: tuple[AdminUser, str] = Depends(perform_admin_login),
) -> ApiResponse[dict[str, Any]]:
    user, raw_token = result

    response.set_cookie(
        key=admin_session_cookie_name(),
        value=raw_token,
        httponly=True,
        samesite=_cookie_samesite(),
        secure=_cookie_secure(),
        max_age=admin_cookie_max_age_seconds(),
        path="/",
    )

    return ApiResponse(
        ok=True,
        data={"user": _admin_user_response(user)},
        meta=ApiMeta(resource="admin.auth", action="login"),
        error=None,
    )


@router.post(
    "/logout",
    response_model=ApiResponse[AdminLogoutResponse],
    summary="Log out of the admin API",
    description=(
        "Revokes the current admin session cookie when one is present and clears it from the response."
    ),
    response_description="A logout confirmation wrapped in the standard API envelope.",
)
def logout(
    response: Response,
    _: None = Depends(perform_admin_logout),
) -> ApiResponse[AdminLogoutResponse]:
    response.delete_cookie(
        key=admin_session_cookie_name(),
        path="/",
        samesite=_cookie_samesite(),
        secure=_cookie_secure(),
    )
    return ApiResponse(
        ok=True,
        data=AdminLogoutResponse(logged_out=True),
        meta=ApiMeta(resource="admin.auth", action="logout"),
        error=None,
    )


@router.get(
    "/me",
    response_model=ApiResponse[AdminMeResponse],
    summary="Get the current admin user",
    description=(
        "Returns the admin user for the current valid session cookie. "
        "If no valid session exists, returns ADMIN_AUTH_UNAUTHORIZED using the standard error envelope."
    ),
    response_description="The current admin user wrapped in the standard API envelope.",
)
def me(user: AdminUser = Depends(require_admin_user)) -> ApiResponse[dict[str, Any]]:
    return ApiResponse(
        ok=True,
        data={"user": _admin_user_response(user)},
        meta=ApiMeta(resource="admin.auth", action="get"),
        error=None,
    )
