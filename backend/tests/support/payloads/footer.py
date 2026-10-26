from __future__ import annotations

from typing import Any

# A valid PUT /footer body that differs from the defaults in every field.
FOOTER_UPDATE: dict[str, Any] = {
    "enabled": True,
    "layout_preset": "columns",
    "content_width": "full",
    "background_color": "#0f172a",
    "text_color": "#f8fafc",
    "text_direction": "ltr",
    "show_logo": True,
    "show_site_name": False,
    "brand_layout": "inline",
    "logo_max_height": "lg",
    "show_page_links": False,
    "show_custom_links": True,
    "link_layout": "stacked",
    "show_tagline": True,
    "show_social_links": True,
    "show_copyright": True,
    "show_top_border": False,
    "border_color": "#38bdf8",
    "border_thickness": "thick",
    "content_json": {
        "tagline": "Handmade work, written and painted.",
        "custom_links": [
            {"id": "support", "label": "Support", "href": "/support", "target": "self"},
            {
                "id": "press-kit",
                "label": "Press Kit",
                "href": "https://example.com/press-kit",
                "target": "blank",
            },
        ],
        "social_links": [
            {
                "id": "github",
                "platform": "github",
                "label": "GitHub",
                "href": "https://github.com/example",
            },
        ],
        "copyright": {"mode": "custom", "text": "© Example Studio"},
    },
}
