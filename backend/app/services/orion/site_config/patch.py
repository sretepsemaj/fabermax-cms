from __future__ import annotations

from typing import Any

from app.schemas.orion import (
    OrionSitePatchChange,
    OrionSitePatchProposal,
    OrionSiteSummary,
)
from app.services.orion.model import run_orion_json_model
from app.services.orion.site_config._catalog import SITE_CONFIG_FIELD_CATALOG, site_config_catalog_for_model
from app.services.orion.site_config.proposal import _primary_font_for_summary, _theme_for_summary
from app.services.orion.site_profile._utils import (
    compact_site_config_summary_context,
    string_list,
    string_value,
)


SITE_PATCH_SYSTEM_PROMPT = (
    "You are an Orion patch planner for Step 02 Site Identity & Theme. Your job is to "
    "turn one admin message into a small list of safe Site Identity & Theme field changes. "
    "Do not save data. Do not rewrite unrelated fields. Return JSON only. Keep "
    "JSON keys, field names, and enum values in English."
)

SITE_PATCH_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": ["changes", "agent_notes"],
    "properties": {
        "changes": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["field", "suggested_value", "reason"],
                "properties": {
                    "field": {
                        "type": "string",
                        "enum": [
                            "site_name",
                            "short_description",
                            "logo_preference",
                            "style_words",
                            "color_preferences",
                            "font_preference",
                            "corner_style",
                            "seo_title",
                            "seo_description",
                        ],
                    },
                    "suggested_value": {
                        "type": ["string", "array", "null"],
                        "items": {"type": "string"},
                    },
                    "reason": {"type": "string"},
                },
            },
        },
        "agent_notes": {"type": "string"},
    },
}

PATCH_FIELDS = set(SITE_CONFIG_FIELD_CATALOG.keys())


def _current_summary_data(current_summary: OrionSiteSummary | None) -> dict[str, object]:
    if current_summary is None:
        return {}
    return compact_site_config_summary_context(current_summary.model_dump()) or {}


def _patch_model_input(
    *,
    admin_message: str,
    current_summary: OrionSiteSummary | None,
) -> dict[str, object]:
    return {
        "task": "site_config_patch",
        "goal": "Create a small patch proposal for already-saved Site Identity & Theme.",
        "field_catalog": site_config_catalog_for_model(),
        "current_summary": _current_summary_data(current_summary),
        "rules": {
            "scope": [
                "Only return changes for fields in field_catalog.",
                "Do not change starter pages, asset roles, collections, contact page content, or page content.",
                "Return only fields the admin message clearly asks to change.",
            ],
            "values": [
                "For corner_style, use only square, soft, or rounded.",
                "For vague requests for a different modern font, suggest Montserrat.",
                "For clean or professional font requests, suggest sans-serif unless the admin names a font.",
                "For no logo requests, use logo_preference no_logo.",
                "For colors and style words, return a complete short list of requested values.",
            ],
            "empty": [
                "If the admin asks a question without requesting a setting change, return an empty changes array.",
            ],
        },
        "output_shape": {
            "changes": [
                {
                    "field": "site_name|short_description|logo_preference|style_words|color_preferences|font_preference|corner_style|seo_title|seo_description",
                    "suggested_value": "string|string[]|null",
                    "reason": "string",
                }
            ],
            "agent_notes": "string",
        },
        "admin_message": admin_message,
    }


def _display_value(value: object) -> str | list[str] | None:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return [item for item in value if isinstance(item, str)]
    return None


def _summary_value(summary_data: dict[str, object], field: str) -> str | list[str] | None:
    return _display_value(summary_data.get(field))


def _change_from_output(
    output: dict[str, object],
    current_summary_data: dict[str, object],
) -> OrionSitePatchChange | None:
    field = string_value(output.get("field"))
    if field not in PATCH_FIELDS:
        return None

    catalog_item = SITE_CONFIG_FIELD_CATALOG[field]
    suggested_value = _display_value(output.get("suggested_value"))
    if suggested_value is None:
        return None

    return OrionSitePatchChange(
        field=field,  # type: ignore[arg-type]
        label=str(catalog_item.get("label") or field),
        current_value=_summary_value(current_summary_data, field),
        suggested_value=suggested_value,
        reason=string_value(output.get("reason")),
    )


def _apply_change_to_summary(summary_data: dict[str, object], change: OrionSitePatchChange) -> None:
    if isinstance(change.suggested_value, list):
        summary_data[change.field] = string_list(change.suggested_value)
        return
    summary_data[change.field] = string_value(change.suggested_value)


def _summary_from_patch_data(summary_data: dict[str, object]) -> OrionSiteSummary:
    return OrionSiteSummary(
        site_name=string_value(summary_data.get("site_name")),
        short_description=string_value(summary_data.get("short_description")),
        logo_preference=string_value(summary_data.get("logo_preference")),
        style_words=string_list(summary_data.get("style_words")),
        color_preferences=string_list(summary_data.get("color_preferences")),
        font_preference=string_value(summary_data.get("font_preference")),
        corner_style=string_value(summary_data.get("corner_style")) or "soft",
        seo_title=string_value(summary_data.get("seo_title")),
        seo_description=string_value(summary_data.get("seo_description")),
        missing_fields=[],
    )


def _site_config_patch_payload(
    summary_data: dict[str, object],
    changes: list[OrionSitePatchChange],
) -> dict[str, object | None]:
    summary = _summary_from_patch_data(summary_data)
    patch_fields = {change.field for change in changes}
    payload: dict[str, object | None] = {}

    if "site_name" in patch_fields and summary.site_name:
        payload["site_name"] = summary.site_name
    if "font_preference" in patch_fields:
        primary_font = _primary_font_for_summary(summary)
        if primary_font is not None:
            payload["primary_font"] = primary_font
            payload["site_name_font"] = primary_font
    if "logo_preference" in patch_fields and summary.logo_preference == "no_logo":
        payload["logo_path"] = None
    if patch_fields.intersection({"color_preferences", "style_words", "corner_style"}):
        payload["theme"] = _theme_for_summary(summary).model_dump(exclude_none=True)
    if "seo_title" in patch_fields:
        payload["default_seo_title"] = summary.seo_title
    if "seo_description" in patch_fields or "short_description" in patch_fields:
        payload["default_seo_description"] = summary.seo_description or summary.short_description

    return payload


def propose_site_patch(
    message: str,
    current_summary: OrionSiteSummary | None = None,
) -> OrionSitePatchProposal:
    admin_message = str(message or "").strip()
    current_summary_data = _current_summary_data(current_summary)
    model_input = _patch_model_input(
        admin_message=admin_message,
        current_summary=current_summary,
    )

    model_result = run_orion_json_model(
        model_input=model_input,
        response_name="orion_site_config_patch",
        json_schema=SITE_PATCH_SCHEMA,
        system_prompt=SITE_PATCH_SYSTEM_PROMPT,
    )

    changes: list[OrionSitePatchChange] = []
    agent_notes = ""
    if model_result.status == "completed" and model_result.output is not None:
        raw_changes = model_result.output.get("changes")
        if isinstance(raw_changes, list):
            for raw_change in raw_changes:
                if not isinstance(raw_change, dict):
                    continue
                change = _change_from_output(raw_change, current_summary_data)
                if change is not None:
                    changes.append(change)
        agent_notes = string_value(model_result.output.get("agent_notes"))

    patched_summary_data = dict(current_summary_data)
    for change in changes:
        _apply_change_to_summary(patched_summary_data, change)

    return OrionSitePatchProposal(
        changes=changes,
        agent_notes=agent_notes,
        metadata={
            "admin_message": admin_message,
            "orion_summary": patched_summary_data,
            "site_config_patch": _site_config_patch_payload(patched_summary_data, changes),
            "model_status": model_result.status,
            "model_input": {
                **model_input,
                "model": {
                    "provider": model_result.provider,
                    "name": model_result.model,
                    "usage": model_result.usage,
                },
            },
        },
    )
