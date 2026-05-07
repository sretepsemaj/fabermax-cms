from fastapi import Depends, HTTPException, Request, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.errors import ApiException
from app.db import get_db
from app.models import AdminUser
from app.services.auth._config import admin_session_cookie_name
from app.services.auth.admin.commands import (
    authenticate_admin_and_create_session,
    revoke_admin_session_for_cookie,
)
from app.services.auth.admin.queries import get_admin_user_for_session_cookie


class AdminLoginRequest(BaseModel):
    username: str
    password: str


def get_admin_session_cookie(request: Request) -> str:
    return request.cookies.get(admin_session_cookie_name()) or ""


def perform_admin_login(
    payload: AdminLoginRequest,
    db: Session = Depends(get_db),
) -> tuple[AdminUser, str]:
    try:
        return authenticate_admin_and_create_session(
            db, username=payload.username, password=payload.password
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
