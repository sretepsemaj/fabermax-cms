from __future__ import annotations

from typing import Any

# A valid PUT /site-profile body that differs from the defaults in every field.
SITE_PROFILE_REPLACE: dict[str, Any] = {
    "profile_key": "electrician_services_site",
    "profile_version": "2",
    "label": "Electrician Services Site",
    "description": "Services site for an electrician serving potential customers.",
    "status": "draft",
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

# What the API returns for SITE_PROFILE_REPLACE: the starter-page sync always
# records the paths it manages in metadata (none, without a profile type).
SITE_PROFILE_REPLACE_RESULT: dict[str, Any] = {
    **SITE_PROFILE_REPLACE,
    "metadata": {"source": "pytest", "starter_page_paths": []},
}


def site_profile_update_payload(site_profile: dict[str, Any]) -> dict[str, Any]:
    """A PUT /site-profile body built from a stored profile."""
    return {
        key: site_profile[key]
        for key in (
            "profile_key",
            "profile_version",
            "label",
            "description",
            "status",
            "media_vocabulary",
            "localization",
            "template_defaults",
            "setup_questions",
            "agent_notes",
            "metadata",
        )
    }
