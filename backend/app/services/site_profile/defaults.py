from __future__ import annotations

from typing import Any

from app.services.site_profile._defaults import default_general_website_profile


DEFAULT_SITE_PROFILE_PAGE_TITLES = ["Home", "About", "Contact"]


def get_site_profile_default_profile_context() -> dict[str, Any]:
    data = default_general_website_profile()
    return {
        "profile_key": data["profile_key"],
        "label": data["label"],
        "description": data["description"],
        "enabled_templates": list(data["enabled_templates"]),
        "default_pages": list(data["default_pages"]),
        "template_defaults": dict(data["template_defaults"]),
    }


def get_site_profile_allowed_templates() -> list[str]:
    default_profile = get_site_profile_default_profile_context()
    value = default_profile.get("enabled_templates")
    return [str(item) for item in value] if isinstance(value, list) else ["home", "content", "images", "contact"]


def get_site_profile_default_page_titles() -> list[str]:
    default_profile = get_site_profile_default_profile_context()
    default_pages = default_profile.get("default_pages")
    if isinstance(default_pages, list):
        titles = [
            str(page.get("title", "")).strip()
            for page in default_pages
            if isinstance(page, dict) and str(page.get("title", "")).strip()
        ]
        if titles:
            return titles
    return DEFAULT_SITE_PROFILE_PAGE_TITLES.copy()
