from __future__ import annotations

from typing import Any

from ._types import PageTemplateDefinition, PageTemplateMetadata

TEMPLATE_VALUE = "images"


def get_template_metadata() -> PageTemplateMetadata:
    return {
        "value": "images",
        "label": "images",
        "description": "Template for the images page without structured content fields.",
        "structured_fields": [],
    }


def get_default_content() -> Any:
    return None


def normalize_content(content: Any) -> Any:
    return content


def get_template_definition() -> PageTemplateDefinition:
    return {
        "value": TEMPLATE_VALUE,
        "metadata": get_template_metadata(),
        "get_default_content": get_default_content,
        "normalize_content": normalize_content,
    }
