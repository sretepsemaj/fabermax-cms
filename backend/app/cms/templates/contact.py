from __future__ import annotations

from typing import Any

from app.schemas.page_content import PAGE_SECTIONS_SCHEMA, ContactPageContent

from ._types import PageTemplateDefinition, model_schema_for, model_validator_for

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

DEFINITION = PageTemplateDefinition(
    value="contact",
    label="Contact",
    description="Contact page with ordered contact sections.",
    family="sections",
    default_content=DEFAULT_CONTENT,
    validate_content=model_validator_for(ContactPageContent),
    content_schema=model_schema_for(ContactPageContent),
)
