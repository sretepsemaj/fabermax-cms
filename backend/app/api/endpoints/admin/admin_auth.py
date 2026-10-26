from __future__ import annotations

from fastapi import APIRouter, Depends, Response

from app.api.deps import (
    perform_admin_login,
    perform_admin_logout,
    perform_admin_signup,
    require_admin_user,
)
from app.models.admin_user import AdminUser
from app.schemas.admin_auth import (
    AdminLoginResult,
    AdminLogoutResult,
    AdminMeRead,
    AdminSignupResult,
    AdminUserRead,
)
from app.schemas.api_response import ApiMeta, ApiResponse
from app.services.auth._config import (
    admin_cookie_max_age_seconds,
    admin_session_cookie_name,
    admin_session_cookie_samesite,
    admin_session_cookie_secure,
)

router = APIRouter()


def _user_read(user: AdminUser) -> AdminUserRead:
    return AdminUserRead(
        id=user.id,
        username=user.username,
        email=user.email,
        is_active=bool(user.is_active),
        last_login_at=user.last_login_at,
    )


def _set_session_cookie(response: Response, raw_token: str) -> None:
    response.set_cookie(
        key=admin_session_cookie_name(),
        value=raw_token,
        httponly=True,
        samesite=admin_session_cookie_samesite(),
        secure=admin_session_cookie_secure(),
        max_age=admin_cookie_max_age_seconds(),
        path="/",
    )


@router.post(
    "/login",
    response_model=ApiResponse[AdminLoginResult],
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
) -> ApiResponse[AdminLoginResult]:
    user, raw_token = result
    _set_session_cookie(response, raw_token)
    return ApiResponse(
        ok=True,
        data=AdminLoginResult(user=_user_read(user)),
        meta=ApiMeta(resource="admin.auth", action="login"),
        error=None,
    )


@router.post(
    "/signup",
    response_model=ApiResponse[AdminSignupResult],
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
) -> ApiResponse[AdminSignupResult]:
    user, raw_token = result
    _set_session_cookie(response, raw_token)
    return ApiResponse(
        ok=True,
        data=AdminSignupResult(user=_user_read(user)),
        meta=ApiMeta(resource="admin.auth", action="signup"),
        error=None,
    )


@router.post(
    "/logout",
    response_model=ApiResponse[AdminLogoutResult],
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
) -> ApiResponse[AdminLogoutResult]:
    response.delete_cookie(
        key=admin_session_cookie_name(),
        path="/",
        samesite=admin_session_cookie_samesite(),
        secure=admin_session_cookie_secure(),
    )
    return ApiResponse(
        ok=True,
        data=AdminLogoutResult(logged_out=True),
        meta=ApiMeta(resource="admin.auth", action="logout"),
        error=None,
    )


@router.get(
    "/me",
    response_model=ApiResponse[AdminMeRead],
    summary="Get the current admin user",
    description=(
        "Returns the admin user for the current valid session cookie. "
        "If no valid session exists, returns ADMIN_AUTH_UNAUTHORIZED using the standard error envelope."
    ),
    response_description="The current admin user wrapped in the standard API envelope.",
    name="admin.auth:get",
)
def me(user: AdminUser = Depends(require_admin_user)) -> ApiResponse[AdminMeRead]:
    return ApiResponse(
        ok=True,
        data=AdminMeRead(user=_user_read(user)),
        meta=ApiMeta(resource="admin.auth", action="get"),
        error=None,
    )
