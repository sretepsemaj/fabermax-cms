from __future__ import annotations

import re
from typing import Any

from sqlalchemy.orm import Session

from app.schemas.orion import (
    OrionSitePatchChange,
    OrionSitePatchProposal,
    OrionSiteSummary,
)
from app.schemas.site_config import (
    SiteBrandPatch,
    SiteConfigPatch,
    SiteConfigRead,
    SiteIdentityPatch,
    SiteSeoDefaultsPatch,
    SiteTheme,
    SiteThemeColors,
    SiteThemePatch,
    SiteThemeRadius,
)
from app.services.orion.model import run_orion_json_model
from app.services.orion.site_profile._utils import (
    compact_site_config_summary_context,
    string_list,
    string_value,
)
from app.services.site_config.commands import patch_site_config


SITE_CONFIG_PATCH_FIELD_CATALOG: dict[str, dict[str, str]] = {
    "site_name": {
        "label": "Site name",
        "description": "The public site or business name.",
    },
    "short_description": {
        "label": "Short description",
        "description": "A short plain-language description of the site.",
    },
    "logo_preference": {
        "label": "Logo",
        "description": "Whether the site has a logo, has no logo, or will add one later.",
    },
    "style_words": {
        "label": "Style words",
        "description": "Short visual style words such as clean, warm, modern, sharp, or elegant.",
    },
    "color_preferences": {
        "label": "Colors",
        "description": "Color preferences for the site theme.",
    },
    "font_preference": {
        "label": "Font",
        "description": "The main typography direction or named font.",
    },
    "corner_style": {
        "label": "Corner style",
        "description": "The general corner style: square, soft, or rounded.",
    },
    "seo_title": {
        "label": "SEO title",
        "description": "The default search title for the site.",
    },
    "seo_description": {
        "label": "Search description",
        "description": "The default search description for the site.",
    },
}

CORNER_STYLE_RADIUS = {
    "square": "0px",
    "soft": "8px",
    "rounded": "16px",
}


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

PATCH_FIELDS = set(SITE_CONFIG_PATCH_FIELD_CATALOG.keys())


def _radius_for_summary(summary: OrionSiteSummary) -> str:
    corner_style = summary.corner_style if summary.corner_style in CORNER_STYLE_RADIUS else "soft"
    return CORNER_STYLE_RADIUS[corner_style]


def _theme_for_summary(summary: OrionSiteSummary) -> SiteTheme:
    words = {word.lower() for word in summary.style_words}
    colors = {color.lower() for color in summary.color_preferences}

    bg = "#ffffff"
    panel = "#f7f7f4"
    text = "#1f2933"
    muted = "#667085"
    border = "#d8d6cf"
    button_bg = "#1f2933"
    button_text = "#ffffff"

    if "cream" in colors:
        bg = "#fbfaf5"
        panel = "#f1eee6"
    if "black" in colors:
        text = "#111111"
        button_bg = "#111111"
    if "gold" in colors:
        border = "#c9a646"
        button_bg = "#8a6a16"
    if "silver" in colors or "gray" in colors or "grey" in colors:
        panel = "#f3f4f6"
        border = "#c7cbd1"
    if "blue" in colors:
        button_bg = "#1d4ed8"
        border = "#93c5fd"
    if "red" in colors:
        button_bg = "#b91c1c"
        border = "#fca5a5"
    if "blue" in colors and "red" in colors:
        button_bg = "#1d4ed8"
        button_text = "#ffffff"
        border = "#b91c1c"
        panel = "#f8fafc"
    if "warm" in words or "elegant" in words:
        panel = "#f6f1ea"
        border = "#d6c7b8"

    return SiteTheme(
        colors=SiteThemeColors(
            bg=bg,
            panel=panel,
            text=text,
            text_muted=muted,
            border=border,
            border_soft=border,
            button_bg=button_bg,
            button_bg_hover=text,
            button_text=button_text,
            button_text_hover=button_text,
        ),
        radius=SiteThemeRadius(
            card=_radius_for_summary(summary),
            button=_radius_for_summary(summary),
            input=_radius_for_summary(summary),
        ),
    )


def _primary_font_for_summary(summary: OrionSiteSummary) -> str | None:
    font_preference = summary.font_preference.strip()
    font_key = font_preference.lower()
    if font_key == "serif":
        return "Georgia, serif"
    if font_key == "script":
        return "Georgia, serif"
    if font_key == "sans-serif":
        return "Inter, system-ui, sans-serif"
    if font_key in {"unknown", "none", "not sure yet"}:
        return None
    if re.fullmatch(r"[A-Za-z][A-Za-z0-9 ',-]{0,60}", font_preference):
        return f"{font_preference}, system-ui, sans-serif"
    return None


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
        "field_catalog": SITE_CONFIG_PATCH_FIELD_CATALOG,
        "current_summary": _current_summary_data(current_summary),
        "rules": {
            "scope": [
                "Only return changes for fields in field_catalog.",
                "Do not change starter pages, media roles, collections, contact page content, or page content.",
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

    catalog_item = SITE_CONFIG_PATCH_FIELD_CATALOG[field]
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


def patch_site_config_from_proposal(
    db: Session,
    patch: OrionSitePatchProposal,
) -> SiteConfigRead:
    return patch_site_config(db, _site_config_patch_from_orion_patch(patch))


def _site_config_patch_from_orion_patch(patch: OrionSitePatchProposal) -> SiteConfigPatch:
    payload = patch.metadata.get("site_config_patch")
    if not isinstance(payload, dict):
        return SiteConfigPatch()

    if _looks_like_site_config_patch(payload):
        return SiteConfigPatch.model_validate(payload)

    return _legacy_site_patch_to_site_config_patch(payload)


def _looks_like_site_config_patch(payload: dict[str, object]) -> bool:
    grouped_keys = {"identity", "brand", "theme", "seo_defaults"}
    legacy_keys = {
        "site_name",
        "site_name_font",
        "logo_path",
        "primary_font",
        "default_seo_title",
        "default_seo_description",
    }
    return any(key in payload for key in grouped_keys) and not any(
        key in payload for key in legacy_keys
    )


def _legacy_site_patch_to_site_config_patch(payload: dict[str, object]) -> SiteConfigPatch:
    identity: SiteIdentityPatch | None = None
    brand: SiteBrandPatch | None = None
    theme: SiteThemePatch | None = None
    seo_defaults: SiteSeoDefaultsPatch | None = None

    if "site_name" in payload or "logo_path" in payload:
        identity_data: dict[str, object | None] = {}
        if "site_name" in payload:
            site_name = payload.get("site_name")
            identity_data["site_name"] = site_name if isinstance(site_name, str) else None
            identity_data["logo_alt_text"] = site_name if isinstance(site_name, str) else None
        if "logo_path" in payload:
            logo_path = payload.get("logo_path")
            identity_data["logo_path"] = logo_path if isinstance(logo_path, str) else None
        identity = SiteIdentityPatch.model_validate(identity_data)

    if "site_name_font" in payload:
        site_name_font = payload.get("site_name_font")
        brand = SiteBrandPatch(
            site_name_font=site_name_font if isinstance(site_name_font, str) else None,
        )

    if "primary_font" in payload or "theme" in payload:
        theme_payload = payload.get("theme")
        if not isinstance(theme_payload, dict):
            theme_payload = {}
        theme_data = dict(theme_payload)
        primary_font = payload.get("primary_font")
        if isinstance(primary_font, str):
            theme_data["primary_font"] = primary_font
        theme = SiteThemePatch.model_validate(theme_data)

    if "default_seo_title" in payload or "default_seo_description" in payload:
        seo_data: dict[str, object | None] = {}
        if "default_seo_title" in payload:
            seo_title = payload.get("default_seo_title")
            seo_data["title"] = seo_title if isinstance(seo_title, str) else None
        if "default_seo_description" in payload:
            seo_description = payload.get("default_seo_description")
            seo_data["description"] = seo_description if isinstance(seo_description, str) else None
        seo_defaults = SiteSeoDefaultsPatch.model_validate(seo_data)

    patch_data: dict[str, object] = {}
    if identity is not None:
        patch_data["identity"] = identity
    if brand is not None:
        patch_data["brand"] = brand
    if theme is not None:
        patch_data["theme"] = theme
    if seo_defaults is not None:
        patch_data["seo_defaults"] = seo_defaults

    return SiteConfigPatch.model_validate(patch_data)
