from __future__ import annotations

from copy import deepcopy
from typing import Any

from ._types import PageTemplateDefinition, PageTemplateMetadata

TEMPLATE_VALUE = "contact"
PAGE_SECTIONS_SCHEMA = "page.sections.v1"

DEFAULT_CONTENT: dict[str, Any] = {
    "schema": PAGE_SECTIONS_SCHEMA,
    "sections": [
        {
            "id": "sec_contact_intro",
            "type": "contact_intro",
            "layout": "contact_intro.center",
            "content": {
                "eyebrow": "",
                "heading": "Contact",
                "body": "",
            },
        },
        {
            "id": "sec_contact_details",
            "type": "contact_details",
            "layout": "contact_details.center",
            "content": {
                "email": "",
                "phone": "",
                "location": "",
            },
        },
        {
            "id": "sec_contact_form",
            "type": "contact_form_block",
            "layout": "contact_form_block.center",
            "content": {
                "heading": "Send a message",
                "body": "",
                "submit_label": "Send message",
            },
        },
    ],
}


def get_template_metadata() -> PageTemplateMetadata:
    return {
        "value": TEMPLATE_VALUE,
        "label": "Contact",
        "description": "Contact page with ordered contact sections.",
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
