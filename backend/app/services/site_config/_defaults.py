from __future__ import annotations

from typing import Any


def default_site_config() -> dict[str, Any]:
    return {
        "identity": {
            "site_name": "My Site",
            "logo_path": None,
            "logo_alt_text": None,
        },
        "brand": {
            "site_name_font": None,
        },
        "theme": {
            "preset_key": None,
            "primary_font": None,
            "colors": None,
            "layout": None,
            "radius": None,
        },
        "seo_defaults": {
            "title": None,
            "description": None,
        },
    }
