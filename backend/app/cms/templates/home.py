from __future__ import annotations

from copy import deepcopy
from typing import Any

from ._types import PageTemplateDefinition, PageTemplateMetadata

TEMPLATE_VALUE = "home"

DEFAULT_CONTENT: dict[str, Any] = {
    "show_page_header": True,
    "page_header": {
        "eyebrow": "",
        "heading": "",
        "intro": "",
    },
    "sections": [
        {
            "type": "hero",
            "layout_variant": "center",
            "show_card_header": True,
            "heading": "",
            "intro": "",
            "image_path": "",
            "primary_label": "View gallery",
            "primary_url": "/gallery",
            "secondary_label": "",
            "secondary_url": "",
        }
    ],
}


def get_template_metadata() -> PageTemplateMetadata:
    return {
        "value": TEMPLATE_VALUE,
        "label": "Home",
        "description": "Homepage template with ordered sections, starting with a hero section.",
        "structured_fields": [],
    }


def get_default_content() -> Any:
    return deepcopy(DEFAULT_CONTENT)


def normalize_content(content: Any) -> Any:
    if content is None:
        return get_default_content()
    if isinstance(content, dict):
        return content
    return get_default_content()


def get_template_definition() -> PageTemplateDefinition:
    return {
        "value": TEMPLATE_VALUE,
        "metadata": get_template_metadata(),
        "get_default_content": get_default_content,
        "normalize_content": normalize_content,
    }
