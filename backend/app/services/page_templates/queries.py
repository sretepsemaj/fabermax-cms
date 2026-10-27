from __future__ import annotations

from app.cms.templates import _registry as template_registry
from app.cms.templates._types import PageTemplateDefinition
from app.schemas.page_templates import PageTemplateRead


def _to_read(definition: PageTemplateDefinition) -> PageTemplateRead:
    return PageTemplateRead(
        value=definition.value,
        label=definition.label,
        description=definition.description,
        content_schema=definition.content_schema(),
    )


def list_page_template_reads() -> list[PageTemplateRead]:
    return [_to_read(definition) for definition in template_registry.list_templates()]


def get_page_template_read(template: str) -> PageTemplateRead | None:
    definition = template_registry.get_template(template)
    return _to_read(definition) if definition is not None else None
