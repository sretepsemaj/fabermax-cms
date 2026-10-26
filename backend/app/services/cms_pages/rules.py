from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from app.cms.templates import _registry as template_registry


def template_change_needs_new_content(current_template: str | None, new_template: str) -> bool:
    """True when a page switching templates cannot keep its content.

    Media content and page.sections.v1 have nothing in common, so a change
    between them needs new content; changes within a family carry it over.
    """
    current = template_registry.get_template(current_template) if current_template else None
    new = template_registry.get_template(new_template)
    if current is None or new is None:
        return False
    return {current.family, new.family} == {"media", "sections"}


def content_fits_template(template: str, content: dict[str, Any] | None) -> bool:
    """True when stored content is valid for the template as it is."""
    definition = template_registry.get_template(template)
    if definition is None or not content:
        return False
    try:
        definition.validate_content(content)
    except ValidationError:
        return False
    return True


def is_untouched_content(template: str, content: dict[str, Any] | None) -> bool:
    """True when a page still holds its template's default or no content at all."""
    definition = template_registry.get_template(template)
    return not content or (definition is not None and content == definition.get_default_content())
