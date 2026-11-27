from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.models import Media
from app.services.sites.context import active_site_id

# A valid PUT /site-config body that differs from the defaults in every field.
SITE_CONFIG_UPDATE: dict[str, Any] = {
    "identity": {
        "site_name": "Example Studio",
        "page_design": "picture_first",
        "tagline": "Art for everyone",
        "logo_media_key": None,
        "logo_alt_text": "Example Studio logo",
    },
    "theme": {
        "preset_key": "example-dark",
        "fonts": {
            "primary": "Inter, system-ui, sans-serif",
            "brand": "Georgia, serif",
            "nav": "Space Grotesk, sans-serif",
            "heading": "Georgia, serif",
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
                "accent": "#9bbf2a",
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

LOGO_MEDIA_KEY = "site-logo"
LOGO_FILE_PATH = "/media/images/logo/site-logo.webp"
LOGO_THUMB_PATH = "/media/images/logo/thumbs/site-logo-thumb.webp"


def seed_logo_media(db: Session) -> Media:
    """A media row the site config can name as its logo."""
    media = Media(
            site_id=active_site_id(db),
        file_key=LOGO_MEDIA_KEY,
        slug=LOGO_MEDIA_KEY,
        media_role="site_logo",
        status="published",
        file_path=LOGO_FILE_PATH,
        thumb_path=LOGO_THUMB_PATH,
    )
    db.add(media)
    db.commit()
    return media
