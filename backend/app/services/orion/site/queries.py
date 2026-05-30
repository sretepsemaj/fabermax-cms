from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteCapabilities, OrionSiteSummary
from app.services.orion.model import run_orion_json_model
from app.services.orion.site.catalog import (
    site_settings_catalog_for_model,
    site_settings_field_purpose,
    site_settings_summary_shape,
)
from app.services.orion.site_profile._utils import (
    compact_site_settings_summary_context,
    sanitize_missing_fields,
    string_list,
    string_value,
)


SITE_SETTINGS_MODEL_SYSTEM_PROMPT = (
    "You are an Orion setup assistant for Step 02 Site Settings. Your job is to "
    "create or update one safe site settings summary JSON object. You do not save "
    "data. You do not design pages. You only fill the requested JSON shape using "
    "the provided task object. Return JSON only. Do not include markdown. Keep "
    "JSON keys and enum values in English."
)

SITE_SETTINGS_SUMMARY_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "site_name",
        "short_description",
        "logo_preference",
        "style_words",
        "color_preferences",
        "font_preference",
        "corner_style",
        "seo_title",
        "seo_description",
        "missing_fields",
    ],
    "properties": {
        "site_name": {"type": "string"},
        "short_description": {"type": "string"},
        "logo_preference": {"type": "string"},
        "style_words": {"type": "array", "items": {"type": "string"}},
        "color_preferences": {"type": "array", "items": {"type": "string"}},
        "font_preference": {"type": "string"},
        "corner_style": {"type": "string", "enum": ["square", "soft", "rounded"]},
        "seo_title": {"type": "string"},
        "seo_description": {"type": "string"},
        "missing_fields": {"type": "array", "items": {"type": "string"}},
    },
}


def get_site_capabilities() -> OrionSiteCapabilities:
    return OrionSiteCapabilities(
        task="site_settings_setup",
        goal=(
            "Prepare global site identity, branding, theme direction, typography, "
            "and SEO basics from the admin message."
        ),
        summary_shape=site_settings_summary_shape(),
        proposal_shape={
            "site_name": "string",
            "site_name_font": "string | null",
            "logo_path": "string | null",
            "primary_font": "string | null",
            "theme": {
                "colors": {
                    "bg": "hex color",
                    "panel": "hex color",
                    "text": "hex color",
                    "text_muted": "hex color",
                    "border": "hex color",
                    "border_soft": "hex color",
                    "button_bg": "hex color",
                    "button_bg_hover": "hex color",
                    "button_text": "hex color",
                    "button_text_hover": "hex color",
                }
            },
            "default_seo_title": "string | null",
            "default_seo_description": "string | null",
            "agent_notes": "string",
            "metadata": {},
        },
        field_catalog=site_settings_catalog_for_model(),
        required_summary_fields=[
            "site_name",
            "short_description",
            "style_words",
            "color_preferences",
            "font_preference",
            "seo_description",
        ],
        model_instruction=(
            "Return a site settings summary JSON object only. Keep JSON keys in "
            "English. Use the admin's language only for human-visible content such "
            "as site_name, short_description, seo_title, and seo_description. Put "
            "unknown required fields in missing_fields instead of guessing."
        ),
    )


def _site_model_input(
    *,
    capabilities: OrionSiteCapabilities,
    admin_message: str,
    current_summary: dict[str, object] | None,
) -> dict[str, object]:
    compact_current_summary = compact_site_settings_summary_context(current_summary)
    mode = "update_summary" if compact_current_summary else "create_summary"
    model_input: dict[str, object] = {
        "task": capabilities.task,
        "mode": mode,
        "goal": capabilities.goal,
        "output_shape": capabilities.summary_shape,
        "field_catalog": site_settings_catalog_for_model(),
        "field_purpose": site_settings_field_purpose(),
        "rules": {
            "step_boundary": [
                "Step 02 is for global site identity and theme settings.",
                "Do not change site_profile fields such as asset roles, collections, templates, or starter pages.",
                "Do not add contact details, service pages, starter pages, inventory groups, or image roles.",
            ],
            "site_name": [
                "Extract the visible business/site name if the admin provides one.",
                "Do not invent a name if the admin did not provide one.",
            ],
            "short_description": [
                "Create a short plain-language site description from the admin message when possible.",
            ],
            "logo_preference": [
                "Use has_logo, no_logo, later, or unknown.",
                "If the admin says they do not have a logo, return no_logo.",
            ],
            "style_words": [
                "Extract concise style words such as sharp, professional, warm, clean, playful, elegant.",
                "If the admin asks to remove or replace a style word, return the updated complete style_words list.",
            ],
            "color_preferences": [
                "Extract color words only when the admin mentions them.",
                "Do not guess colors from style words.",
                "If the admin asks to remove or replace a color, return the updated complete color_preferences list.",
            ],
            "font_preference": [
                "If the admin names a specific font, return that exact font name.",
                "Use sans-serif for clean, modern, simple, sharp, professional, or readable font requests.",
                "Use serif for classic, editorial, formal, or traditional font requests.",
                "Use script only if the admin explicitly asks for script, handwritten, cursive, or decorative.",
            ],
            "corner_style": [
                "Use only square, soft, or rounded.",
                "Map sharp, less round, not rounded, or flat corners to square.",
                "Map slightly rounded, modern, subtle corners, or less rounded but not sharp to soft.",
                "Map round, friendly, soft corners, or more rounded to rounded.",
                "Do not return px, rem, or raw CSS for corner_style.",
            ],
            "seo": [
                "SEO title can usually match site_name.",
                "SEO description is a concise search description for the business/site.",
                "If the admin asks Orion to fill the search description, generate a reasonable one from the known message.",
            ],
            "revision": [
                "When mode is create_summary, derive the best first summary from admin_message.",
                "When mode is update_summary, use current_summary as the existing draft.",
                "For update_summary, preserve every useful current_summary field unless admin_message clearly changes, removes, or replaces it.",
                "For update_summary, return the complete updated summary JSON object, not only changed fields.",
                "If the admin says they do not want a value anymore, remove that value from the returned field instead of keeping it.",
                "If the admin asks a question or goes off topic, this endpoint should not have been called; still preserve current_summary if present.",
            ],
            "missing_fields": [
                "Only include output_shape field names that are still unknown after reading the admin message and current_summary.",
            ],
        },
        "admin_message": admin_message,
    }
    if compact_current_summary:
        model_input["current_summary"] = compact_current_summary
    return model_input


def _summary_from_model_output(
    *,
    admin_message: str,
    capabilities: OrionSiteCapabilities,
    model_input: dict[str, object],
    output: dict[str, Any],
    model_status: str,
) -> OrionSiteSummary:
    return OrionSiteSummary(
        admin_message=admin_message,
        capabilities=capabilities,
        model_status=model_status,
        model_input=model_input,
        site_name=string_value(output.get("site_name")),
        short_description=string_value(output.get("short_description")),
        logo_preference=string_value(output.get("logo_preference")),
        style_words=string_list(output.get("style_words")),
        color_preferences=string_list(output.get("color_preferences")),
        font_preference=string_value(output.get("font_preference")),
        corner_style=string_value(output.get("corner_style")) or "soft",
        seo_title=string_value(output.get("seo_title")),
        seo_description=string_value(output.get("seo_description")),
        missing_fields=sanitize_missing_fields(output.get("missing_fields")),
    )


def summarize_site_context(
    message: str,
    current_summary: dict[str, object] | None = None,
) -> OrionSiteSummary:
    capabilities = get_site_capabilities()
    admin_message = str(message or "").strip()
    model_input = _site_model_input(
        capabilities=capabilities,
        admin_message=admin_message,
        current_summary=current_summary,
    )

    model_result = run_orion_json_model(
        model_input=model_input,
        response_name="orion_site_settings_summary",
        json_schema=SITE_SETTINGS_SUMMARY_SCHEMA,
        system_prompt=SITE_SETTINGS_MODEL_SYSTEM_PROMPT,
    )

    if model_result.status == "completed" and model_result.output is not None:
        return _summary_from_model_output(
            admin_message=admin_message,
            capabilities=capabilities,
            model_input={
                **model_input,
                "model": {
                    "provider": model_result.provider,
                    "name": model_result.model,
                    "usage": model_result.usage,
                },
            },
            output=model_result.output,
            model_status=model_result.status,
        )

    return OrionSiteSummary(
        admin_message=admin_message,
        capabilities=capabilities,
        model_status=model_result.status,
        model_input=model_input,
        missing_fields=capabilities.required_summary_fields.copy(),
    )
