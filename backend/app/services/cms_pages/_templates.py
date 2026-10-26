"""Template rules for page writes: which template, and what content it stores."""

from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from app.cms.templates import _registry as template_registry
from app.cms.templates._types import PageTemplateDefinition
from app.schemas.api_response import ApiErrorDetail
from app.schemas.cms_pages import CmsPageCreate, CmsPageUpdate
from app.services.cms_pages.errors import (
    content_invalid,
    template_content_required,
    template_unknown,
)


def _resolve_template(template: object) -> PageTemplateDefinition:
    definition = template_registry.get_template(template)
    if definition is None:
        raise template_unknown(template_registry.normalize_template_value(template))
    return definition


def _validation_details(exc: ValidationError) -> list[ApiErrorDetail]:
    # The submitted values are not echoed back, as for request validation.
    return [
        ApiErrorDetail(
            loc=["body", "content", *error["loc"]],
            msg=error["msg"],
            type=error["type"],
        )
        for error in exc.errors()
    ]


def prepare_template_content(
    definition: PageTemplateDefinition, content: dict[str, Any] | None
) -> dict[str, Any]:
    """The content to store: the template default for None or {}, else validated content."""
    if not content:
        return definition.get_default_content()
    try:
        return definition.validate_content(content)
    except ValidationError as exc:
        raise content_invalid(_validation_details(exc)) from exc


def _needs_new_content(current: PageTemplateDefinition | None, new: PageTemplateDefinition) -> bool:
    # Media content and page.sections.v1 have nothing in common, so a change
    # between them cannot carry the old content over.
    families = {current.family if current else None, new.family}
    return families == {"media", "sections"}


def prepare_create_fields(payload: CmsPageCreate) -> dict[str, Any]:
    data = payload.model_dump()
    definition = _resolve_template(data["template"])
    data["template"] = definition.value
    data["content"] = prepare_template_content(definition, data.get("content"))
    return data


def prepare_update_fields(
    payload: CmsPageUpdate,
    *,
    current_template: str,
    current_content: dict[str, Any] | None,
) -> dict[str, Any]:
    """The fields a PATCH changes, with template and content checked.

    Content that is not sent is left alone, unless the template changes: then
    it is carried over and validated for the new template, except between
    media and a sectioned template, which must send new content.
    """
    data = payload.model_dump(exclude_unset=True)
    if "template" not in data and "content" not in data:
        return data

    current = template_registry.get_template(current_template)
    definition = _resolve_template(data.get("template", current_template))
    data["template"] = definition.value

    if "content" in data:
        data["content"] = prepare_template_content(definition, data["content"])
        return data

    if current is not None and current.value == definition.value:
        # Same template sent again: nothing about the content changes.
        return data

    if _needs_new_content(current, definition):
        raise template_content_required(
            template_registry.normalize_template_value(current_template), definition.value
        )

    data["content"] = prepare_template_content(definition, current_content)
    return data
