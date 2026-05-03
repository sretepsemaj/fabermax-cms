from __future__ import annotations

from app.cms.templates import _registry as template_registry
from app.cms.templates._types import PageTemplateMetadata


_CUSTOM_TEMPLATE: PageTemplateMetadata = {
    "value": "custom",
    "label": "Custom",
    "description": "Template for custom pages without structured content fields.",
    "structured_fields": [],
}


def _build_page_templates() -> list[PageTemplateMetadata]:
    return [
        *template_registry.list_templates(),
        _CUSTOM_TEMPLATE,
    ]


def get_template(template: str) -> PageTemplateMetadata | None:
    normalized = str(template or "").strip().lower()

    for metadata in _build_page_templates():
        if metadata["value"] == normalized:
            return metadata

    return None


def is_structured_template(template: str) -> bool:
    metadata = get_template(template)
    return bool(metadata and metadata["structured_fields"])


def list_templates() -> list[PageTemplateMetadata]:
    return _build_page_templates()
