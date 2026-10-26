from __future__ import annotations

from typing import Any

# A valid POST /site-profile body that differs from the defaults in every field.
SITE_PROFILE_UPDATE: dict[str, Any] = {
    "profile_key": "electrician_services_site",
    "profile_version": "2",
    "label": "Electrician Services Site",
    "description": "Services site for an electrician serving potential customers.",
    "status": "draft",
    "is_active": False,
    "media_vocabulary": {
        "roles": ["home_image", "content_image", "contact_image", "media_image"],
        "collections": ["projects", "services"],
    },
    "localization": {
        "admin_locale": "de",
        "fallback_locale": "en",
        "enabled_locales": ["en", "de"],
    },
    "template_defaults": {
        "media": {
            "source": {"mode": "all", "media_role": "media_image"},
            "display": {"layout": "list", "show_title": False},
        }
    },
    "setup_questions": [
        {
            "key": "collections",
            "question": "What kinds of projects or services should the site organize?",
            "examples": ["projects", "services"],
        }
    ],
    "agent_notes": "Electrician site; keep copy short.",
    "metadata": {"source": "pytest"},
}

# What the API returns for SITE_PROFILE_UPDATE: the starter-page sync always
# records the paths it manages in metadata (none, without a profile type).
SITE_PROFILE_UPDATE_RESULT: dict[str, Any] = {
    **SITE_PROFILE_UPDATE,
    "metadata": {"source": "pytest", "starter_page_paths": []},
}
