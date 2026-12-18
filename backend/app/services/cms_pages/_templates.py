"""Template rules for page writes: which template, and what content it stores."""

from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.cms.templates import _registry as template_registry
from app.cms.templates._types import PageTemplateDefinition
from app.schemas.api_response import ApiErrorDetail
from app.schemas.cms_pages import CmsPageCreate, CmsPageUpdate
from app.services.cms_pages.errors import (
    content_invalid,
    template_content_required,
    template_unknown,
)
from app.services.cms_pages.rules import template_change_needs_new_content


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
    """Store the title default without filling unrelated section defaults. @clause DES-TTL-1"""
    if not content:
        content = definition.get_default_content()
        if definition.value in {"content", "contact"}:
            content.setdefault("show_page_header", True)
        return content
    try:
        validated = definition.validate_content(content)
        if definition.value in {"content", "contact"}:
            validated.setdefault("show_page_header", True)
        return validated
    except ValidationError as exc:
        raise content_invalid(_validation_details(exc), plain_problems(exc, content)) from exc


def plain_problems(exc: ValidationError, content: dict[str, Any]) -> str:
    """What to fix, as people read it: "Section 2 (Collections): Link: the link needs an address"."""
    found = content.get("sections")
    sections: list[Any] = found if isinstance(found, list) else []
    lines = []
    for error in exc.errors():
        loc, message = error["loc"], str(error["msg"]).removeprefix("Value error, ")
        if len(loc) > 1 and loc[0] == "sections" and isinstance(loc[1], int) and loc[1] < len(sections):
            lines.append(f"Section {loc[1] + 1} ({_section_name(sections[loc[1]])}): {message}")
        else:
            lines.append(message)
    return "; ".join(dict.fromkeys(lines))


def _section_name(section: Any) -> str:
    if not isinstance(section, dict):
        return "a section"
    layout = BUILTIN_LAYOUTS.get(str(section.get("layout") or ""))
    return layout.label if layout else str(section.get("type") or "section").replace("_", " ")


def prepare_create_fields(payload: CmsPageCreate) -> dict[str, Any]:
    data = payload.model_dump()
    definition = _resolve_template(data["template"])
    data["template"] = definition.value
    data["content"] = prepare_template_content(definition, data.get("content"))
    return data


def content_for_home(content: dict[str, Any]) -> dict[str, Any]:
    """Carry sections, not story-specific page settings. @clause DES-CNT-3"""
    return {k: v for k, v in content.items() if k not in {"show_page_header", "picture_split"}}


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

    if template_change_needs_new_content(current_template, definition.value):
        raise template_content_required(
            template_registry.normalize_template_value(current_template), definition.value
        )

    if definition.value == "home" and current_template in {"content", "contact"} and current_content:
        current_content = content_for_home(current_content)
    data["content"] = prepare_template_content(definition, current_content)
    return data
