"""The one registry of page templates: only those Picture First draws (DES-ONE-5)."""

from __future__ import annotations

from typing import get_args

from app.schemas.page_templates import PageTemplateValue

from . import contact, content, home, media
from ._types import PageTemplateDefinition

_DEFINITIONS: dict[str, PageTemplateDefinition] = {
    definition.value: definition
    for definition in (
        home.DEFINITION,
        contact.DEFINITION,
        content.DEFINITION,
        media.DEFINITION,
    )
}

# The request schemas type `template` with PageTemplateValue; it must name
# exactly the registered templates.
if set(_DEFINITIONS) != set(get_args(PageTemplateValue)):
    raise RuntimeError("PageTemplateValue does not match the page template registry")


def normalize_template_value(value: object) -> str:
    return str(value or "").strip().lower()


def list_templates() -> list[PageTemplateDefinition]:
    return list(_DEFINITIONS.values())


def get_template(value: object) -> PageTemplateDefinition | None:
    return _DEFINITIONS.get(normalize_template_value(value))
