from __future__ import annotations

from typing import Any

from app.schemas.page_content import PAGE_SECTIONS_SCHEMA, ContentPageContent

from ._types import PageTemplateDefinition, model_schema_for, model_validator_for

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

DEFINITION = PageTemplateDefinition(
    value="content",
    label="Content",
    description="Flexible content page with ordered page sections.",
    family="sections",
    default_content=DEFAULT_CONTENT,
    validate_content=model_validator_for(ContentPageContent),
    content_schema=model_schema_for(ContentPageContent),
)
