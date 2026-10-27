from __future__ import annotations

from typing import Any

from app.schemas.page_content import PAGE_SECTIONS_SCHEMA, HomePageContent

from ._types import PageTemplateDefinition, model_schema_for, model_validator_for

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

DEFINITION = PageTemplateDefinition(
    value="home",
    label="Home",
    description="Homepage template with ordered sections, starting with a hero section.",
    family="sections",
    default_content=DEFAULT_CONTENT,
    validate_content=model_validator_for(HomePageContent),
    content_schema=model_schema_for(HomePageContent),
)
