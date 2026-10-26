from __future__ import annotations

from typing import Any

from app.cms.templates import _registry as template_registry
from app.cms.templates._service import get_template
from app.schemas.cms_pages import CmsPageCreate, CmsPageUpdate
from app.services.cms_pages.errors import content_invalid, template_unknown


def _payload_to_dict(
    payload: CmsPageCreate | CmsPageUpdate,
    *,
    exclude_unset: bool,
) -> dict[str, Any]:
    if hasattr(payload, "model_dump"):
        return payload.model_dump(exclude_unset=exclude_unset)

    return payload.dict(exclude_unset=exclude_unset)


def normalize_template_content(template: str, content: Any) -> dict[str, Any]:
    definition = template_registry.get_template_definition(template)

    if definition:
        normalized = definition["normalize_content"](content)
        if not isinstance(normalized, dict):
            raise content_invalid("Template content must normalize to a JSON object")
        return normalized

    metadata = get_template(template)
    if metadata is None:
        raise template_unknown(str(template or '').strip())

    structured_fields = metadata["structured_fields"]

    if not structured_fields:
        if content is None:
            return {}

        if isinstance(content, dict):
            return content

        raise content_invalid("Page content must be a JSON object")

    if content is None:
        raw_content: dict[str, Any] = {}
    elif isinstance(content, dict):
        raw_content = content
    else:
        raise content_invalid("Structured templates require content to be a JSON object or null")

    normalized: dict[str, Any] = {}

    for field in structured_fields:
        field_name = field["name"]
        field_input = field["input"]
        raw_value = raw_content.get(field_name, "")

        if raw_value is None:
            value = ""
        elif isinstance(raw_value, str):
            value = raw_value if field_input == "textarea" else raw_value.strip()
        else:
            value = str(raw_value)
            if field_input != "textarea":
                value = value.strip()

        normalized[field_name] = value

    return normalized


def normalize_create_page_payload(payload: CmsPageCreate) -> CmsPageCreate:
    data = _payload_to_dict(payload, exclude_unset=False)

    template = str(data.get("template") or "").strip().lower()
    if not get_template(template):
        raise template_unknown(template)

    data["template"] = template
    data["content"] = normalize_template_content(template, data.get("content"))

    return CmsPageCreate(**data)


def normalize_update_page_payload(
    payload: CmsPageUpdate,
    *,
    current_template: str,
    current_content: dict[str, Any] | None,
) -> CmsPageUpdate:
    data = _payload_to_dict(payload, exclude_unset=True)

    if "template" not in data and "content" not in data:
        return payload

    template = str(data.get("template") or current_template or "").strip().lower()
    if not get_template(template):
        raise template_unknown(template)

    content = data.get("content", current_content)

    data["template"] = template
    data["content"] = normalize_template_content(template, content)

    return CmsPageUpdate(**data)

