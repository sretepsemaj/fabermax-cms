from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.errors import ApiException
from app.db import get_db
from app.models import AdminUser
from app.schemas.admin_auth import AdminLoginRequest, AdminSignupRequest
from app.services.auth._config import admin_session_cookie_name
from app.services.auth.admin.commands import (
    authenticate_admin_and_create_session,
    revoke_admin_session_for_cookie,
    signup_admin_and_create_session,
)
from app.services.auth.admin.queries import get_admin_user_for_session_cookie


def get_admin_session_cookie(request: Request) -> str:
    return request.cookies.get(admin_session_cookie_name()) or ""


def perform_admin_login(
    payload: AdminLoginRequest,
    db: Session = Depends(get_db),
) -> tuple[AdminUser, str]:
    try:
        return authenticate_admin_and_create_session(
            db,
            username=payload.username,
            email=payload.email,
            password=payload.password,
        )
    except HTTPException as exc:
        if exc.status_code == status.HTTP_401_UNAUTHORIZED:
            raise ApiException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                resource="admin.auth",
                action="login",
                code="ADMIN_AUTH_UNAUTHORIZED",
                message="Unauthorized",
            )
        raise


def perform_admin_signup(
    payload: AdminSignupRequest,
    db: Session = Depends(get_db),
) -> tuple[AdminUser, str]:
    try:
        return signup_admin_and_create_session(
            db,
            email=payload.email,
            password=payload.password,
            invite_token=payload.invite_token,
        )
    except HTTPException as exc:
        detail = str(exc.detail)
        if (
            exc.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
            and detail == "ADMIN_SIGNUP_INVALID_EMAIL"
        ):
            raise ApiException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                resource="admin.auth",
                action="signup",
                code="ADMIN_SIGNUP_INVALID_EMAIL",
                message="Invalid email",
            )
        if (
            exc.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
            and detail == "ADMIN_SIGNUP_WEAK_PASSWORD"
        ):
            raise ApiException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                resource="admin.auth",
                action="signup",
                code="ADMIN_SIGNUP_WEAK_PASSWORD",
                message="Password does not meet requirements",
            )
        if (
            exc.status_code == status.HTTP_401_UNAUTHORIZED
            and detail == "ADMIN_SIGNUP_INVITE_INVALID"
        ):
            raise ApiException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                resource="admin.auth",
                action="signup",
                code="ADMIN_SIGNUP_INVITE_INVALID",
                message="Invalid invite",
            )
        if (
            exc.status_code == status.HTTP_409_CONFLICT
            and detail == "ADMIN_SIGNUP_ACCOUNT_EXISTS"
        ):
            raise ApiException(
                status_code=status.HTTP_409_CONFLICT,
                resource="admin.auth",
                action="signup",
                code="ADMIN_SIGNUP_ACCOUNT_EXISTS",
                message="Account already exists",
            )
        raise


def perform_admin_logout(
    raw_token: str = Depends(get_admin_session_cookie),
    db: Session = Depends(get_db),
) -> None:
    if raw_token:
        revoke_admin_session_for_cookie(db, raw_token=raw_token)


def get_optional_admin_user(
    raw_token: str = Depends(get_admin_session_cookie),
    db: Session = Depends(get_db),
) -> AdminUser | None:
    return get_admin_user_for_session_cookie(db, raw_token=raw_token)


def require_admin_user(
    user: AdminUser | None = Depends(get_optional_admin_user),
) -> AdminUser:
    if not user:
        raise ApiException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            resource="admin.auth",
            action="get",
            code="ADMIN_AUTH_UNAUTHORIZED",
            message="Unauthorized",
        )
    return user


def require_admin(_: AdminUser = Depends(require_admin_user)):
    return None
