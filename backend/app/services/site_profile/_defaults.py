from __future__ import annotations

from typing import Any

from app.services.site_profile._vocabulary import ALLOWED_SITE_PROFILE_MEDIA_ROLES


def default_artist_portfolio_profile() -> dict[str, Any]:
    return {
        "profile_key": "artist_portfolio",
        "profile_version": "1",
        "label": "Artist Portfolio",
        "description": "Portfolio site for an artist, maker, or studio.",
        "status": "active",
        "is_active": True,
        "media_vocabulary": {
            "roles": ALLOWED_SITE_PROFILE_MEDIA_ROLES,
            "collections": ["paintings", "jewelry", "sculpture"],
        },
        "localization": {
            "admin_locale": "en",
            "fallback_locale": "en",
            "enabled_locales": ["en", "de"],
        },
        "enabled_templates": ["home", "content", "images", "contact"],
        "default_pages": [
            {
                "title": "Home",
                "path": "/",
                "template": "home",
            },
            {
                "title": "Gallery",
                "path": "/gallery",
                "template": "images",
            },
            {
                "title": "About",
                "path": "/about",
                "template": "content",
            },
        ],
        "template_defaults": {
            "images": {
                "source": {
                    "mode": "all",
                    "media_role": "inventory_image",
                },
                "display": {
                    "layout": "grid",
                    "show_title": True,
                    "show_price": True,
                },
            },
        },
        "setup_questions": [],
        "agent_notes": (
            "Use this profile to guide page creation and template defaults. "
            "Business-specific behavior should live in the site profile before template code is changed."
        ),
        "metadata": {},
    }
