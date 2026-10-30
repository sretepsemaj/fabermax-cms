from __future__ import annotations

from app.schemas.api_response import ApiErrorDetail
from app.services.errors import DomainError


class CmsPageError(DomainError):
    """A page rule was broken: a reserved or taken path, an unknown template or bad content."""


def root_reserved() -> CmsPageError:
    return CmsPageError(
        code="ADMIN_PAGE_ROOT_RESERVED",
        message="The root path / is reserved for the Home template",
    )


def path_reserved(message: str) -> CmsPageError:
    return CmsPageError(code="ADMIN_PAGE_PATH_RESERVED", message=message)


def path_exists() -> CmsPageError:
    return CmsPageError(code="ADMIN_PAGE_PATH_EXISTS", message="Path already exists", status_code=409)


def template_unknown(template: str) -> CmsPageError:
    return CmsPageError(
        code="ADMIN_PAGE_TEMPLATE_UNKNOWN",
        message=f"Unknown page template: {template or 'empty'}",
    )


def content_invalid(details: list[ApiErrorDetail], plain: str = "") -> CmsPageError:
    """The page's content breaks its template's rules; `plain` says what to fix in people's words."""
    summary = plain or "; ".join(
        f"{'.'.join(str(part) for part in detail.loc[1:])}: {detail.msg}" for detail in details
    )
    return CmsPageError(
        code="ADMIN_PAGE_CONTENT_INVALID",
        message=f"The page was not saved. {summary}" if plain else f"Page content does not fit its template: {summary}",
        status_code=422,
        details=details,
    )


def template_content_required(current: str, template: str) -> CmsPageError:
    return CmsPageError(
        code="ADMIN_PAGE_TEMPLATE_CONTENT_REQUIRED",
        message=(
            f"Changing the template from {current} to {template} needs new content: "
            "send content for the new template, or {} for its default"
        ),
    )


def nav_parent_unknown() -> CmsPageError:
    return CmsPageError(
        code="ADMIN_PAGE_NAV_PARENT_UNKNOWN",
        message="The menu parent is not a page of this site",
        status_code=422,
    )


def nav_parent_self() -> CmsPageError:
    return CmsPageError(code="ADMIN_PAGE_NAV_PARENT_SELF", message="A page cannot sit under itself in the menu", status_code=422)


def nav_too_deep() -> CmsPageError:
    return CmsPageError(
        code="ADMIN_PAGE_NAV_TOO_DEEP",
        message="The menu is one level deep: a page under another page cannot have pages under it",
        status_code=422,
    )


def layout_operator_only() -> CmsPageError:
    return CmsPageError(
        code="ADMIN_PAGE_LAYOUT_OPERATOR_ONLY",
        message="Only a FaberMax operator can add a custom layout or change its HTML or CSS; its words and photos are yours to edit",
        status_code=403,
    )


def page_not_found(path: str) -> CmsPageError:
    return CmsPageError(code="ADMIN_PAGE_NOT_FOUND", message=f"No page at {path}", status_code=404)
