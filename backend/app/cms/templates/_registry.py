from __future__ import annotations

from . import about, contact, content, home, images, story
from ._types import PageTemplateDefinition, PageTemplateMetadata


def list_template_definitions() -> list[PageTemplateDefinition]:
    return [
        home.get_template_definition(),
        about.get_template_definition(),
        contact.get_template_definition(),
        story.get_template_definition(),
        content.get_template_definition(),
        images.get_template_definition(),
    ]


def get_template_definition(value: str) -> PageTemplateDefinition | None:
    normalized = str(value or "").strip().lower()
    for definition in list_template_definitions():
        if definition["value"] == normalized:
            return definition
    return None


def list_templates() -> list[PageTemplateMetadata]:
    return [definition["metadata"] for definition in list_template_definitions()]


def get_template(value: str) -> PageTemplateMetadata | None:
    definition = get_template_definition(value)
    if definition is None:
        return None
    return definition["metadata"]
