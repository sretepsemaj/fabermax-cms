from __future__ import annotations

from app.services.errors import DomainError


class SectionBuilderError(DomainError):
    """The section builder cannot be asked: not allowed, or something it was given is not the site's."""


def operator_only() -> SectionBuilderError:
    return SectionBuilderError(
        code="ORION_SECTION_BUILDER_OPERATOR_ONLY",
        message="Building sections with Orion is open to FaberMax operators for now",
        status_code=403,
    )


def unknown_image(message: str) -> SectionBuilderError:
    return SectionBuilderError(code="ORION_SECTION_BUILDER_UNKNOWN_IMAGE", message=message, status_code=422)
