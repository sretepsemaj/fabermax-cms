from __future__ import annotations

from typing import Any


def site_settings_page_context_for_model() -> dict[str, Any]:
    return {
        "page_key": "site_identity_theme",
        "step": "site_settings",
        "title": "Site Identity & Theme",
        "purpose": (
            "Configure the site identity and theme. This page is handled one card at a time "
            "so the admin can make safe, focused choices."
        ),
        "cards": [
            {
                "card_key": "branding",
                "title": "Branding",
                "status": "active_or_previous",
                "controls": [
                    "site name",
                    "optional logo file path",
                    "optional special font for the site name",
                ],
            },
            {
                "card_key": "typography",
                "title": "Typography",
                "status": "next",
                "controls": [
                    "main site font",
                    "general text font direction",
                ],
            },
            {
                "card_key": "theme",
                "title": "Theme",
                "status": "later",
                "controls": [
                    "one main color",
                    "optional accent color",
                    "light or dark theme mode",
                ],
            },
            {
                "card_key": "components",
                "title": "Components",
                "status": "later",
                "controls": [
                    "button style",
                    "corner radius",
                    "layout width",
                ],
            },
        ],
        "rules": [
            "Answer page-level questions using this page_context.",
            "For field changes, only the active_card may update data.",
            "If the admin asks about a later card, explain where it belongs and keep the active card unchanged.",
        ],
    }
