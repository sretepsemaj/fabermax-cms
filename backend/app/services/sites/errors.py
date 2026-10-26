from __future__ import annotations

from app.services.errors import DomainError


def site_not_found() -> DomainError:
    # Also returned when the site exists but the user may not open it, so an
    # address never tells a stranger whether a site is there.
    return DomainError(code="SITE_NOT_FOUND", message="Site not found", status_code=404)


def site_login_required() -> DomainError:
    return DomainError(code="SITE_LOGIN_REQUIRED", message="Log in to view this site", status_code=401)


def site_slug_reserved(slug: str) -> DomainError:
    return DomainError(code="SITE_SLUG_RESERVED", message=f"The site name {slug!r} is reserved", status_code=422)
