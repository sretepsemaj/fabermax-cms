from __future__ import annotations

from typing import Literal, TypedDict

from app.cms.templates import registry as template_registry


class PageTemplateFieldOption(TypedDict, total=False):
    value: str
    label: str
    ui: str


class PageTemplateField(TypedDict, total=False):
    name: str
    label: str
    input: Literal["text", "textarea", "email", "select"]
    description: str
    default: str
    placeholder: str
    rows: int
    options: list[PageTemplateFieldOption]
    ui: str


class PageTemplateMetadata(TypedDict):
    value: str
    label: str
    description: str
    structured_fields: list[PageTemplateField]


_CUSTOM_TEMPLATE: PageTemplateMetadata = {
    "value": "custom",
    "label": "Custom",
    "description": "Template for custom pages without structured content fields.",
    "structured_fields": [],
}


PAGE_TEMPLATES: list[PageTemplateMetadata] = [
    *template_registry.list_templates(),
    _CUSTOM_TEMPLATE,
]


def get_template(template: str) -> PageTemplateMetadata | None:
    normalized = str(template or "").strip().lower()
    for metadata in PAGE_TEMPLATES:
        if metadata["value"] == normalized:
            return metadata
    return None


def is_structured_template(template: str) -> bool:
    metadata = get_template(template)
    return bool(metadata and metadata["structured_fields"])


def list_templates() -> list[PageTemplateMetadata]:
    return PAGE_TEMPLATES.copy()