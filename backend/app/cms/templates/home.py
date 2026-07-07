from __future__ import annotations

from copy import deepcopy
from typing import Any

from ._types import PageTemplateDefinition, PageTemplateMetadata

TEMPLATE_VALUE = "home"
PAGE_SECTIONS_SCHEMA = "page.sections.v1"

DEFAULT_CONTENT: dict[str, Any] = {
    "schema": PAGE_SECTIONS_SCHEMA,
    "sections": [
        {
            "id": "sec_home_hero",
            "type": "hero",
            "layout": "hero.centered",
            "content": {
                "eyebrow": "",
                "headline": "Welcome",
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
                    "label": "View gallery",
                    "target_type": "external_url",
                    "page_id": None,
                    "href": "/gallery",
                },
                "secondary_action": {
                    "label": "",
                    "target_type": "external_url",
                    "page_id": None,
                    "href": "",
                },
            },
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
