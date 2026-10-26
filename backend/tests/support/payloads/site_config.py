from __future__ import annotations

from typing import Any

# A valid PUT /site-config body that differs from the defaults in every field.
SITE_CONFIG_UPDATE: dict[str, Any] = {
    "identity": {
        "site_name": "Example Studio",
        "logo_path": "/media/example-logo.webp",
        "logo_media_key": None,
        "logo_thumb_path": "/media/example-logo-thumb.webp",
        "logo_alt_text": "Example Studio logo",
    },
    "brand": {
        "site_name_font": "Georgia, serif",
    },
    "theme": {
        "preset_key": "example-dark",
        "fonts": {
            "primary": "Inter, system-ui, sans-serif",
            "brand": "Georgia, serif",
            "nav": "Space Grotesk, sans-serif",
        },
        "colors": {
            "page": {
                "bg": "#f8fafc",
                "panel": "#ffffff",
                "text": "#0f172a",
                "text_muted": "#475569",
                "border": "#cbd5e1",
            },
            "header": {
                "bg": "#111827",
                "text": "#f9fafb",
                "border": "#374151",
            },
            "footer": {
                "bg": "#e2e8f0",
                "text": "#1e293b",
                "border": "#94a3b8",
            },
            "button": {
                "bg": "#1d4ed8",
                "bg_hover": "#1e40af",
                "text": "#ffffff",
                "text_hover": "#f1f5f9",
            },
        },
        "layout": {
            "container_width": "1120px",
            "content_width": "720px",
        },
        "radius": {
            "card": "10px",
            "button": "8px",
            "input": "4px",
        },
    },
    "seo_defaults": {
        "title": "Example Studio",
        "description": "Handmade work, written and painted.",
    },
}
