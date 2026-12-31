from __future__ import annotations

from typing import Any

from app.schemas.page_content import PAGE_SECTIONS_SCHEMA, ContentPageContent

from ._types import PageTemplateDefinition, model_schema_for, model_validator_for

# A new page starts with no sections, as draws.json defaultSections says (DES-ONE-5).
DEFAULT_CONTENT: dict[str, Any] = {"schema": PAGE_SECTIONS_SCHEMA, "sections": []}

DEFINITION = PageTemplateDefinition(
    value="content",
    label="Content",
    description="Flexible content page with ordered page sections.",
    family="sections",
    default_content=DEFAULT_CONTENT,
    validate_content=model_validator_for(ContentPageContent),
    content_schema=model_schema_for(ContentPageContent),
)
