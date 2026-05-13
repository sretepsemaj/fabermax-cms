from __future__ import annotations

from typing import Any

from ._types import PageTemplateDefinition, PageTemplateMetadata

TEMPLATE_VALUE = "home"


def get_template_metadata() -> PageTemplateMetadata:
    return {
        "value": TEMPLATE_VALUE,
        "label": "Home",
        "description": "Homepage template with ordered sections, starting with a hero section.",
        "structured_fields": [],
    }


def get_default_content() -> Any:
    return None


def normalize_content(content: Any) -> Any:
    if content is None:
        return {}
    if isinstance(content, dict):
        return content
    return {}


def get_template_definition() -> PageTemplateDefinition:
    return {
        "value": TEMPLATE_VALUE,
        "metadata": get_template_metadata(),
        "get_default_content": get_default_content,
        "normalize_content": normalize_content,
    }
