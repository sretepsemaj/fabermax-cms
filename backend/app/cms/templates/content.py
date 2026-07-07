from __future__ import annotations

from copy import deepcopy
from typing import Any

from ._types import PageTemplateDefinition, PageTemplateMetadata

TEMPLATE_VALUE = "content"
PAGE_SECTIONS_SCHEMA = "page.sections.v1"

DEFAULT_CONTENT: dict[str, Any] = {
    "schema": PAGE_SECTIONS_SCHEMA,
    "sections": [
        {
            "id": "sec_content_hero",
            "type": "content_hero",
            "layout": "content_hero.centered",
            "content": {
                "eyebrow": "",
                "headline": "Page heading",
                "body": "",
                "image": {
                    "source": "path",
                    "path": "",
                    "alt": "",
                    "link": {
                        "label": "",
                        "target_type": "external_url",
                        "page_id": None,
                        "href": "",
                    },
                },
                "primary_action": {
                    "label": "",
                    "target_type": "external_url",
                    "page_id": None,
                    "href": "",
                },
            },
        },
        {
            "id": "sec_content_rich_text",
            "type": "rich_text",
            "layout": "rich_text.default",
            "content": {
                "heading": "",
                "body": "",
            },
        },
    ],
}


def get_template_metadata() -> PageTemplateMetadata:
    return {
        "value": TEMPLATE_VALUE,
        "label": "Content",
        "description": "Flexible content page with ordered page sections.",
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
