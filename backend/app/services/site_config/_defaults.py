from __future__ import annotations

from typing import Any


def default_site_config() -> dict[str, Any]:
    """Where every new site starts: plain and neutral, with one blue accent,
    so the customer's own colors, logo and photos make it theirs."""
    return {
        "identity": {
            "site_name": "My Site",
            "page_design": "picture_first",
            "look": "picture_first",
            "tagline": None,
            "logo_media_key": None,
            "logo_alt_text": None,
        },
        "theme": {
            "preset_key": None,
            "fonts": {
                "primary": 'system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
                "brand": 'system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
                "nav": 'system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
            },
            "colors": {
                "page": {
                    "bg": "#fafaf7",
                    "panel": "#f1f0ea",
                    "text": "#16181d",
                    "text_muted": "#5b6170",
                    "border": "#e3e1d9",
                },
                "header": {
                    "bg": "#fafaf7",
                    "text": "#16181d",
                    "border": "#e3e1d9",
                    # The menu line takes the menu's word color.
                    "accent": None,
                },
                "footer": {
                    "bg": "#16181d",
                    "text": "#e9e7e1",
                    "border": "#2a2d35",
                },
                "button": {
                    "bg": "#1e40af",
                    "bg_hover": "#1e3a8a",
                    "text": "#ffffff",
                    "text_hover": "#ffffff",
                },
            },
            "layout": {
                "container_width": "72rem",
                "content_width": "48rem",
            },
            "radius": {
                "card": "1rem",
                "button": "0.5rem",
                "input": "6px",
            },
            "scale": {
                "text_size": "standard",
                "contrast": "balanced",
                "spacing": "comfortable",
                "motion": "subtle",
                "pictures": "whole",
            },
        },
        "seo_defaults": {
            "title": None,
            "description": None,
        },
    }
