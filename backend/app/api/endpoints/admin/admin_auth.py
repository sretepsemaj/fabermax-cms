from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Response
from fastapi.responses import JSONResponse

from app.api.deps import (
    perform_admin_login,
    perform_admin_logout,
    perform_admin_signup,
    require_admin_user,
)
from app.models.admin_user import AdminUser
from app.schemas.admin_auth import (
    AdminLoginResponse,
    AdminLogoutResponse,
    AdminMeResponse,
    AdminSignupResponse,
)
from app.schemas.api_response import ApiMeta, ApiResponse
from app.services.auth._config import (
    admin_cookie_max_age_seconds,
    admin_session_cookie_name,
    admin_session_cookie_samesite,
    admin_session_cookie_secure,
)

router = APIRouter()


def _admin_user_response(user: AdminUser) -> dict[str, Any]:
    data = {
        "id": user.id,
        "username": user.username,
        "is_active": bool(user.is_active),
        "last_login_at": user.last_login_at.isoformat() if user.last_login_at else None,
    }
    if user.email is not None:
        data["email"] = user.email
    return data


def _auth_success_response(data: dict[str, Any], action: str) -> JSONResponse:
    return JSONResponse(
        content={
            "ok": True,
            "data": data,
            "meta": {"resource": "admin.auth", "action": action, "count": None},
            "error": None,
        }
    )


@router.post(
    "/login",
    response_model=ApiResponse[AdminLoginResponse],
    response_model_exclude_none=True,
    summary="Log in to the admin API",
    description=(
        "Authenticates an admin user and sets the admin session cookie. "
        "Returns the authenticated user in data.user using the standard API envelope."
    ),
    response_description="The authenticated admin user wrapped in the standard API envelope.",
    name="admin.auth:login",
)
def login(
    response: Response,
    result: tuple[AdminUser, str] = Depends(perform_admin_login),
) -> JSONResponse:
    user, raw_token = result

    auth_response = _auth_success_response(
        {"user": _admin_user_response(user)}, "login"
    )
    auth_response.set_cookie(
        key=admin_session_cookie_name(),
        value=raw_token,
        httponly=True,
        samesite=admin_session_cookie_samesite(),
        secure=admin_session_cookie_secure(),
        max_age=admin_cookie_max_age_seconds(),
        path="/",
    )
    return auth_response


@router.post(
    "/signup",
    response_model=ApiResponse[AdminSignupResponse],
    response_model_exclude_none=True,
    summary="Sign up for the admin API",
    description=(
        "Creates an invited admin user and sets the admin session cookie. "
        "Returns the authenticated user in data.user using the standard API envelope."
    ),
    response_description="The created admin user wrapped in the standard API envelope.",
    name="admin.auth:signup",
)
def signup(
    response: Response,
    result: tuple[AdminUser, str] = Depends(perform_admin_signup),
) -> JSONResponse:
    user, raw_token = result

    auth_response = _auth_success_response(
        {"user": _admin_user_response(user)}, "signup"
    )
    auth_response.set_cookie(
        key=admin_session_cookie_name(),
        value=raw_token,
        httponly=True,
        samesite=admin_session_cookie_samesite(),
        secure=admin_session_cookie_secure(),
        max_age=admin_cookie_max_age_seconds(),
        path="/",
    )
    return auth_response


@router.post(
    "/logout",
    response_model=ApiResponse[AdminLogoutResponse],
    summary="Log out of the admin API",
    description=(
        "Revokes the current admin session cookie when one is present and clears it from the response."
    ),
    response_description="A logout confirmation wrapped in the standard API envelope.",
    name="admin.auth:logout",
)
def logout(
    response: Response,
    _: None = Depends(perform_admin_logout),
) -> ApiResponse[AdminLogoutResponse]:
    response.delete_cookie(
        key=admin_session_cookie_name(),
        path="/",
        samesite=admin_session_cookie_samesite(),
        secure=admin_session_cookie_secure(),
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
    response_model_exclude_none=True,
    summary="Get the current admin user",
    description=(
        "Returns the admin user for the current valid session cookie. "
        "If no valid session exists, returns ADMIN_AUTH_UNAUTHORIZED using the standard error envelope."
    ),
    response_description="The current admin user wrapped in the standard API envelope.",
    name="admin.auth:get",
)
def me(user: AdminUser = Depends(require_admin_user)) -> JSONResponse:
    return _auth_success_response({"user": _admin_user_response(user)}, "get")
