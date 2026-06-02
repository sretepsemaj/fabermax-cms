from __future__ import annotations

from typing import Any


# Compatibility catalog for the older whole-step Site Settings flow.
# Card-native Step 02 behavior should use cards/*/contract.py through
# cards/registry.py as the source of truth instead.
SITE_SETTINGS_FIELD_CATALOG: dict[str, dict[str, Any]] = {
    "site_name": {
        "label": "Site name",
        "kind": "text",
        "description": "The public name of the site or business.",
        "editable_after_save": True,
        "examples": ["Anytime Plumbing", "Joyce Robins Gallery"],
    },
    "short_description": {
        "label": "Short description",
        "kind": "text",
        "description": "A short plain-language description of the site identity.",
        "editable_after_save": True,
    },
    "logo_preference": {
        "label": "Logo",
        "kind": "choice",
        "description": "Whether the admin has a logo, has no logo, wants to add one later, or is unsure.",
        "editable_after_save": True,
        "allowed_values": ["has_logo", "no_logo", "later", "unknown"],
        "natural_language": {
            "has_logo": ["I have a logo", "use my logo"],
            "no_logo": ["I do not have a logo", "no logo"],
            "later": ["add logo later", "not ready yet"],
            "unknown": ["not sure"],
        },
    },
    "style_words": {
        "label": "Style words",
        "kind": "list",
        "description": "Words describing the desired feel.",
        "editable_after_save": True,
        "examples": ["clean", "professional", "warm", "playful", "elegant", "sharp"],
    },
    "color_preferences": {
        "label": "Colors",
        "kind": "list",
        "description": "Color words the admin wants considered for the site theme.",
        "editable_after_save": True,
        "examples": ["blue", "red", "cream", "green", "black", "white"],
    },
    "font_preference": {
        "label": "Font",
        "kind": "font",
        "description": "A broad or named font direction.",
        "editable_after_save": True,
        "allowed_values": ["sans-serif", "serif", "script", "named_font", "unknown"],
        "examples": ["sans-serif", "serif", "Montserrat", "Inter", "Georgia"],
    },
    "corner_style": {
        "label": "Corner style",
        "kind": "choice",
        "description": "How rounded buttons, cards, panels, and inputs should feel.",
        "editable_after_save": True,
        "allowed_values": ["square", "soft", "rounded"],
        "default": "soft",
        "natural_language": {
            "square": ["sharp corners", "less round", "not rounded", "flat corners"],
            "soft": ["slightly rounded", "modern", "subtle corners", "less rounded but not sharp"],
            "rounded": ["round", "friendly", "soft corners", "more rounded"],
        },
        "system_mapping": {
            "square": "0px",
            "soft": "6px",
            "rounded": "12px",
        },
    },
    "seo_title": {
        "label": "SEO title",
        "kind": "text",
        "description": "The default search title for the site.",
        "editable_after_save": True,
    },
    "seo_description": {
        "label": "Search description",
        "kind": "text",
        "description": "The short text search engines or link previews may show.",
        "editable_after_save": True,
    },
}


def site_settings_summary_shape() -> dict[str, object]:
    return {
        "site_name": "string",
        "short_description": "string",
        "logo_preference": "has_logo|no_logo|later|unknown",
        "style_words": ["string"],
        "color_preferences": ["string"],
        "font_preference": "sans-serif|serif|script|named font|unknown",
        "corner_style": "square|soft|rounded",
        "seo_title": "string",
        "seo_description": "string",
        "missing_fields": ["string"],
    }


def site_settings_field_purpose() -> dict[str, str]:
    return {
        key: str(config["description"])
        for key, config in SITE_SETTINGS_FIELD_CATALOG.items()
    } | {
        "missing_fields": "Required output_shape fields still unknown after reading the admin message and current_summary.",
    }


def site_settings_catalog_for_model() -> dict[str, dict[str, Any]]:
    return SITE_SETTINGS_FIELD_CATALOG
