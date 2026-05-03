from __future__ import annotations

from typing import Any

from ._types import PageTemplateDefinition, PageTemplateMetadata

TEMPLATE_VALUE = "content"


def get_template_metadata() -> PageTemplateMetadata:
    return {
        "value": "content",
        "label": "Content",
        "description": "Flexible content page with a heading, body, optional image reference, and simple layout variants.",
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
