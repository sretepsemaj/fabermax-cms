from __future__ import annotations

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import (
    get_admin_session_cookie,
    perform_admin_login,
    perform_admin_logout,
    perform_admin_signup,
    request_host,
    request_scheme,
    require_admin_user,
)
from app.db import get_db
from app.models import Site
from app.models.admin_user import AdminUser
from app.schemas.admin_auth import (
    AdminHandoffCreate,
    AdminHandoffData,
    AdminHandoffRedeem,
    AdminLoginResult,
    AdminLogoutResult,
    AdminMeRead,
    AdminSignupResult,
    AdminSiteRead,
    AdminUserRead,
)
from app.schemas.api_response import ApiListData, ApiMeta, ApiResponse
from app.services.auth._config import (
    admin_cookie_max_age_seconds,
    admin_session_cookie_name,
    admin_session_cookie_samesite,
    admin_session_cookie_secure,
)
from app.services.auth.admin.commands import create_admin_session
from app.services.auth.admin.handoff import (
    create_login_handoff,
    redeem_login_handoff,
)
from app.services.auth.admin.queries import get_admin_session_for_cookie
from app.services.sites.access import site_role, sites_for_user
from app.services.sites.certificates import wait_for_certificate
from app.services.sites.errors import site_not_found
from app.services.sites.hosts import is_own_address, resolve_site_for_host, site_address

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


@router.get(
    "/sites",
    response_model=ApiResponse[ApiListData[AdminSiteRead]],
    summary="List the sites the current user may open",
    name="admin.auth:list",
)
def list_my_sites(
    request: Request,
    user: AdminUser = Depends(require_admin_user),
    db: Session = Depends(get_db),
) -> ApiResponse[ApiListData[AdminSiteRead]]:
    host, scheme = request_host(request), request_scheme(request)
    items = []
    for site, role in sites_for_user(db, user):
        address = site_address(host, site.slug)
        items.append(
            AdminSiteRead(
                slug=site.slug,
                name=site.name,
                role=role,
                address=address,
                admin_url=f"{scheme}://{address}/admin",
                current=is_own_address(db, site, host),
                stage=site.stage,
            )
        )
    return ApiResponse(
        ok=True,
        data=ApiListData(items=items),
        meta=ApiMeta(resource="admin.auth", action="list", count=len(items)),
        error=None,
    )


@router.post(
    "/handoff",
    response_model=ApiResponse[AdminHandoffData],
    summary="Start a login on one site's own address",
    description=(
        "For a logged-in user who may open the site: returns an address on the site's own "
        "domain carrying a single-use code that logs them in there."
    ),
    name="admin.auth:create",
)
def create_handoff(
    payload: AdminHandoffCreate,
    request: Request,
    user: AdminUser = Depends(require_admin_user),
    raw_token: str = Depends(get_admin_session_cookie),
    db: Session = Depends(get_db),
) -> ApiResponse[AdminHandoffData]:
    site = db.execute(select(Site).where(Site.slug == payload.site_slug.strip().lower())).scalar_one_or_none()
    if site is None or site_role(db, user, site.id) is None:
        raise site_not_found()
    address = site_address(request_host(request), site.slug)
    scheme = request_scheme(request)
    if scheme == "https":
        # Before the code is made, so the wait does not eat into its minute.
        wait_for_certificate(address)
    session = get_admin_session_for_cookie(db, raw_token)
    code = create_login_handoff(db, user, site, login_id=session.login_id if session else None)
    return ApiResponse(
        ok=True,
        data=AdminHandoffData(
            redirect_url=f"{scheme}://{address}/admin/action/auth/handoff?code={code}"
        ),
        meta=ApiMeta(resource="admin.auth", action="create"),
        error=None,
    )


@router.post(
    "/handoff/redeem",
    response_model=ApiResponse[AdminLoginResult],
    summary="Finish a login on a site's own address",
    description="Exchanges a handoff code for a session cookie on the address it was made for.",
    name="admin.auth:login",
)
def redeem_handoff(
    payload: AdminHandoffRedeem,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> ApiResponse[AdminLoginResult]:
    host = request_host(request)
    site = resolve_site_for_host(db, host)
    own_site = site if site is not None and is_own_address(db, site, host) else None
    user, login_id = redeem_login_handoff(db, payload.code, own_site)
    raw_token, _ = create_admin_session(db, user, login_id=login_id)
    _set_session_cookie(response, raw_token)
    return ApiResponse(
        ok=True,
        data=AdminLoginResult(user=_user_read(user)),
        meta=ApiMeta(resource="admin.auth", action="login"),
        error=None,
    )

