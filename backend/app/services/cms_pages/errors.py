from __future__ import annotations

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


def content_invalid(message: str) -> CmsPageError:
    return CmsPageError(code="ADMIN_PAGE_CONTENT_INVALID", message=message)
