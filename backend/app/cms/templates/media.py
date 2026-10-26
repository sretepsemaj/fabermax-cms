from __future__ import annotations

from typing import Any

from app.schemas.page_content import MediaPageContent

from ._types import PageTemplateDefinition, model_schema_for

DEFAULT_CONTENT: dict[str, Any] = MediaPageContent().model_dump(mode="json")


def validate_content(content: dict[str, Any]) -> dict[str, Any]:
    """Validate media page content and fill missing keys with the defaults.

    Media pages have always been stored complete, so unlike sectioned
    templates the defaults are filled in. Links with neither a label nor a
    target are empty editor rows and are dropped, as before.
    """
    validated = MediaPageContent.model_validate(content).model_dump(mode="json")
    validated["links"] = [
        link for link in validated["links"] if link["label"] or link["href"] or link["page_id"]
    ]
    return validated


DEFINITION = PageTemplateDefinition(
    value="media",
    label="Media",
    description="Media page powered by media role, collection, display settings, and related page links.",
    family="media",
    default_content=DEFAULT_CONTENT,
    validate_content=validate_content,
    content_schema=model_schema_for(MediaPageContent),
)
