from __future__ import annotations

from typing import Any

from app.services.site_profile._vocabulary import ALLOWED_SITE_PROFILE_MEDIA_ROLES

DEFAULT_SITE_PROFILE_TEMPLATES = ["home", "content", "media", "contact"]
DEFAULT_SITE_PROFILE_PAGE_TITLES = ["Home", "About", "Contact"]
DEFAULT_SITE_PROFILE_PAGES = [
    {
        "title": "Home",
        "path": "/",
        "template": "home",
    },
    {
        "title": "About",
        "path": "/about",
        "template": "content",
    },
    {
        "title": "Contact",
        "path": "/contact",
        "template": "contact",
    },
]
DEFAULT_SITE_PROFILE_TEMPLATE_DEFAULTS = {
    "media": {
        "source": {
            "mode": "all",
            "media_role": "media_image",
        },
        "display": {
            "layout": "grid",
            "show_title": True,
            "show_price": True,
        },
    },
}


def default_general_website_profile() -> dict[str, Any]:
    return {
        "profile_key": "general_website",
        "profile_version": "1",
        "label": "General Website",
        "description": "General website setup.",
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
        "template_defaults": DEFAULT_SITE_PROFILE_TEMPLATE_DEFAULTS,
        "setup_questions": [],
        "agent_notes": (
            "Use this profile to guide page creation and template defaults. "
            "Business-specific behavior should live in the site profile before template code is changed."
        ),
        "metadata": {},
    }


def get_site_profile_default_profile_context() -> dict[str, Any]:
    data = default_general_website_profile()
    return {
        "profile_key": data["profile_key"],
        "label": data["label"],
        "description": data["description"],
        "enabled_templates": DEFAULT_SITE_PROFILE_TEMPLATES.copy(),
        "default_pages": [dict(page) for page in DEFAULT_SITE_PROFILE_PAGES],
        "template_defaults": dict(data["template_defaults"]),
    }


def get_site_profile_allowed_templates() -> list[str]:
    return DEFAULT_SITE_PROFILE_TEMPLATES.copy()


def get_site_profile_default_page_titles() -> list[str]:
    return DEFAULT_SITE_PROFILE_PAGE_TITLES.copy()
