from fastapi import Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session

from api.db import get_db
from api.models.admin_user import AdminUser
from api.services import admin_auth


class AdminLoginRequest(BaseModel):
    username: str
    password: str


def get_admin_session_cookie(request: Request) -> str:
    return request.cookies.get(admin_auth.cookie_name()) or ""


def perform_admin_login(
    payload: AdminLoginRequest,
    db: Session = Depends(get_db),
) -> tuple[AdminUser, str]:
    return admin_auth.authenticate_and_create_session(
        db, username=payload.username, password=payload.password
    )


def perform_admin_logout(
    raw_token: str = Depends(get_admin_session_cookie),
    db: Session = Depends(get_db),
) -> None:
    if raw_token:
        admin_auth.revoke_session_for_cookie(db, raw_token=raw_token)


def get_optional_admin_user(
    raw_token: str = Depends(get_admin_session_cookie),
    db: Session = Depends(get_db),
) -> AdminUser | None:
    return admin_auth.get_user_for_session_cookie(db, raw_token=raw_token)


def require_admin_user(user: AdminUser | None = Depends(get_optional_admin_user)) -> AdminUser:
    if not user:
        raise HTTPException(401, "Unauthorized")
    return user


def require_admin(_: AdminUser = Depends(require_admin_user)):
    return None
