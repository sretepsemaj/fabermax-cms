from __future__ import annotations

from typing import Any


def default_site_config() -> dict[str, Any]:
    return {
        "identity": {
            "site_name": "My Site",
            "logo_path": None,
            "logo_media_key": None,
            "logo_thumb_path": None,
            "logo_alt_text": None,
        },
        "brand": {
            "site_name_font": None,
        },
        "theme": {
            "preset_key": None,
            "fonts": {
                "primary": 'Montserrat, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
                "brand": 'Montserrat, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
                "nav": 'Montserrat, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
            },
            "primary_font": 'Montserrat, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
            "colors": {
                "page": {
                    "bg": "#fffef4",
                    "panel": "#f3f7d9",
                    "text": "#243018",
                    "text_muted": "#556348",
                    "border": "#7a8b4d",
                },
                "header": {
                    "bg": "#f8f3c4",
                    "text": "#243018",
                    "border": "#7a8b4d",
                },
                "footer": {
                    "bg": "#dbe6b0",
                    "text": "#2b381c",
                    "border": "#6e8046",
                },
                "button": {
                    "bg": "#556b2f",
                    "bg_hover": "#445625",
                    "text": "#fffef4",
                    "text_hover": "#fffef4",
                },
                "bg": "#fffef4",
                "panel": "#f3f7d9",
                "text": "#243018",
                "text_muted": "#556348",
                "border": "#7a8b4d",
                "border_soft": "#a8b97a",
                "button_bg": "#556b2f",
                "button_bg_hover": "#445625",
                "button_text": "#fffef4",
                "button_text_hover": "#fffef4",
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
        },
        "seo_defaults": {
            "title": None,
            "description": None,
        },
    }
