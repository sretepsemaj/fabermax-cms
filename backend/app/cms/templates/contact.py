from __future__ import annotations

from typing import Any

from ._types import PageTemplateDefinition, PageTemplateMetadata

TEMPLATE_VALUE = "contact"


def get_template_metadata() -> PageTemplateMetadata:
    return {
        "value": "contact",
        "label": "Contact",
        "description": "Structured content fields for the contact page.",
        "structured_fields": [
            {
                "name": "heading",
                "label": "Heading",
                "input": "text",
                "placeholder": "Contact us",
            },
            {
                "name": "body",
                "label": "Body",
                "input": "textarea",
                "placeholder": "Share contact details or intro text.",
                "rows": 6,
            },
            {
                "name": "email",
                "label": "Email",
                "input": "email",
                "placeholder": "hello@example.com",
            },
            {
                "name": "phone",
                "label": "Phone",
                "input": "text",
                "placeholder": "(555) 555-5555",
            },
            {
                "name": "address",
                "label": "Address",
                "input": "textarea",
                "placeholder": "123 Main St\nAustin, TX",
                "rows": 4,
            },
            {
                "name": "layout_variant",
                "label": "Layout",
                "input": "select",
                "default": "stacked",
                "options": [
                    {"value": "stacked", "label": "Stacked"},
                    {"value": "split", "label": "Split"},
                ],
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
