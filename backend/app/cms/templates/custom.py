"""The custom template: free-form JSON content.

Custom pages have no section editor and no template renderer that defines a
shape; the admin offers no content fields for them. Their content is any
JSON object, so validation only checks that it is an object (the request
schema already does).
"""

from __future__ import annotations

from typing import Any

from ._types import PageTemplateDefinition


def validate_content(content: dict[str, Any]) -> dict[str, Any]:
    return content


def content_schema() -> dict[str, Any]:
    return {"title": "CustomPageContent", "type": "object", "additionalProperties": True}


DEFINITION = PageTemplateDefinition(
    value="custom",
    label="Custom",
    description="Template for custom pages without structured content fields.",
    family="custom",
    default_content={},
    validate_content=validate_content,
    content_schema=content_schema,
)
