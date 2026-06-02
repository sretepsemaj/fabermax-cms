from __future__ import annotations

from app.schemas.orion import OrionSiteCapabilities
from app.services.orion.site_config._catalog import (
    site_settings_catalog_for_model,
    site_settings_summary_shape,
)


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
