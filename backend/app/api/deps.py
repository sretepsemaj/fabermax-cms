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
from app.services.sites.access import SiteContext, site_context, site_role
from app.services.sites.context import bind_site
from app.services.sites.demo_link import DEMO_COOKIE, demo_link_opens
from app.services.sites.errors import site_login_required, site_not_found
from app.services.sites.hosts import resolve_site_for_host
from app.services.sites.queries import get_default_site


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


def request_host(request: Request) -> str:
    """The address the browser used.

    Behind the frontend server or Caddy it arrives as X-Forwarded-Host. A
    client can send any value, which is safe: the address only picks the
    site, and access to it is still checked against the session user.
    """
    return request.headers.get("x-forwarded-host") or request.headers.get("host") or ""


def request_scheme(request: Request) -> str:
    """http or https as the browser used it, which a proxy reports in X-Forwarded-Proto."""
    forwarded = (request.headers.get("x-forwarded-proto") or "").split(",", 1)[0].strip().lower()
    return forwarded if forwarded in ("http", "https") else request.url.scheme


def require_site_context(
    request: Request,
    user: AdminUser = Depends(require_admin_user),
    db: Session = Depends(get_db),
) -> SiteContext:
    """The site this address names, when the user is its member or an operator."""
    site = resolve_site_for_host(db, request_host(request))
    role = site_role(db, user, site.id) if site is not None else None
    if site is None or role is None:
        raise site_not_found()
    return site_context(site, user, role)


# The two bind_* dependencies are async on purpose: they then run in the
# request's own context, which the endpoint inherits even when it runs in a
# worker thread. A sync dependency would set the site in a worker thread's
# copy of the context, and the endpoint would never see it.


async def bind_admin_site(context: SiteContext = Depends(require_site_context)) -> SiteContext:
    bind_site(context.site_id)
    return context


async def require_admin(_: SiteContext = Depends(bind_admin_site)) -> None:
    """Every admin and Orion route: a logged-in user working on a site they may open."""


def member_site_context(
    request: Request,
    user: AdminUser | None = Depends(get_optional_admin_user),
    db: Session = Depends(get_db),
) -> SiteContext | None:
    """The address's site when a logged-in user may open it, otherwise None."""
    if user is None:
        return None
    site = resolve_site_for_host(db, request_host(request))
    role = site_role(db, user, site.id) if site is not None else None
    return site_context(site, user, role) if site is not None and role is not None else None


async def bind_site_for_member(context: SiteContext | None = Depends(member_site_context)) -> SiteContext | None:
    """For routes that also work before login: the member's site, else the default site."""
    if context is not None:
        bind_site(context.site_id)
    return context


def resolve_public_site_context(
    request: Request,
    user: AdminUser | None = Depends(get_optional_admin_user),
    db: Session = Depends(get_db),
) -> SiteContext:
    """The site whose pages this address shows.

    The default site, FaberMax's own landing pages in production, is open to
    everyone. Every other site's pages are only for the people who work on it,
    and for a business opening its demo link (services/sites/demo_link.py);
    visitors see the exported site instead.
    """
    site = resolve_site_for_host(db, request_host(request))
    if site is None:
        raise site_not_found()
    role = site_role(db, user, site.id) if user is not None else None
    if role is None and site.id != get_default_site(db).id and not demo_link_opens(db, request.cookies.get(DEMO_COOKIE), site):
        raise site_login_required() if user is None else site_not_found()
    return site_context(site, user, role)


async def bind_public_site(context: SiteContext = Depends(resolve_public_site_context)) -> SiteContext:
    bind_site(context.site_id)
    return context
