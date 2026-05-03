from __future__ import annotations

from typing import Any

from ._types import PageTemplateDefinition, PageTemplateMetadata

TEMPLATE_VALUE = "about"


def get_template_metadata() -> PageTemplateMetadata:
    return {
        "value": "about",
        "label": "About",
        "description": "Structured content fields for the about page.",
        "structured_fields": [
            {
                "name": "heading",
                "label": "Heading",
                "input": "text",
                "placeholder": "About us",
            },
            {
                "name": "body",
                "label": "Body",
                "input": "textarea",
                "placeholder": "Tell the story of this page.",
                "rows": 6,
            },
        ],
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
