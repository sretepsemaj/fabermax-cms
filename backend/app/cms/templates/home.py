from __future__ import annotations

from typing import Any

from ._types import PageTemplateDefinition, PageTemplateMetadata

TEMPLATE_VALUE = "home"


def get_template_metadata() -> PageTemplateMetadata:
    return {
        "value": TEMPLATE_VALUE,
        "label": "Home",
        "description": "Homepage template with a simple hero, intro copy, and primary calls to action.",
        "structured_fields": [
            {
                "name": "eyebrow",
                "label": "Eyebrow",
                "input": "text",
                "placeholder": "Artist portfolio",
            },
            {
                "name": "heading",
                "label": "Heading",
                "input": "text",
                "placeholder": "Joyce Robins",
            },
            {
                "name": "intro",
                "label": "Intro",
                "input": "textarea",
                "placeholder": "Introduce the site and the work visitors should explore first.",
                "rows": 5,
            },
            {
                "name": "text_alignment",
                "label": "Text alignment",
                "input": "select",
                "default": "center",
                "options": [
                    {"value": "left", "label": "Left"},
                    {"value": "center", "label": "Center"},
                    {"value": "right", "label": "Right"},
                ],
            },
            {
                "name": "primary_label",
                "label": "Primary button label",
                "input": "text",
                "placeholder": "View gallery",
                "default": "View gallery",
            },
            {
                "name": "primary_url",
                "label": "Primary button URL",
                "input": "text",
                "placeholder": "/gallery",
                "default": "/gallery",
            },
            {
                "name": "secondary_label",
                "label": "Secondary button label",
                "input": "text",
                "placeholder": "Read the story",
            },
            {
                "name": "secondary_url",
                "label": "Secondary button URL",
                "input": "text",
                "placeholder": "/about",
            },
        ],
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
