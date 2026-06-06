from __future__ import annotations

from typing import Any

from app.services.site_profile._defaults import default_artist_portfolio_profile
from app.services.site_profile._vocabulary import ALLOWED_SITE_PROFILE_MEDIA_ROLES


SITE_PROFILE_TEMPLATES = ["home", "content", "images", "contact"]


def _default_profile_context() -> dict[str, Any]:
    defaults = default_artist_portfolio_profile()
    media_vocabulary = defaults.get("media_vocabulary")
    if not isinstance(media_vocabulary, dict):
        media_vocabulary = {}

    return {
        "profile_key": defaults.get("profile_key", "artist_portfolio"),
        "label": defaults.get("label", "Artist Portfolio"),
        "description": defaults.get("description", ""),
        "enabled_templates": defaults.get("enabled_templates", SITE_PROFILE_TEMPLATES),
        "default_pages": defaults.get("default_pages", []),
        "media_vocabulary": {
            "roles": media_vocabulary.get("roles", ALLOWED_SITE_PROFILE_MEDIA_ROLES),
            "collections": media_vocabulary.get("collections", []),
        },
        "template_defaults": defaults.get("template_defaults", {}),
        "setup_questions": defaults.get("setup_questions", []),
    }


def site_profile_step() -> dict[str, object]:
    collects = [
        "site type, such as portfolio, gallery, services, restaurant, shop, or brochure site",
        "business or project type",
        "primary work, products, services, or content the site should focus on",
        "optional audience context for later page wording and SEO help",
        "starter pages the site should begin with",
        "starter templates the site should enable",
        "media roles and collections for organizing images, files, and reusable content",
    ]

    return {
        "step": "01",
        "domain_key": "site_profile",
        "page_key": "site_profile",
        "title": "Site Profile",
        "short_description": "Define what kind of website this is and what starter structure it needs.",
        "prompt_summary": "Step 01 defines the site type, starter pages, and media organization.",
        "route": "/admin/site-profile",
        "action_label": "Start Step 01",
        "assistant_context": {
            "purpose": "Teach the CMS what kind of website is being built before visual setup or page editing begins.",
            "owns": collects,
            "collects": collects,
            "allowed_templates": SITE_PROFILE_TEMPLATES,
            "allowed_media_roles": ALLOWED_SITE_PROFILE_MEDIA_ROLES,
            "default_profile": _default_profile_context(),
            "cards": [
                {
                    "card_key": "site_type",
                    "title": "Site Type",
                    "summary": "Collect the site type, business/project type, primary work, and optional audience.",
                },
                {
                    "card_key": "starter_pages",
                    "title": "Starter Pages",
                    "summary": "Choose the starter page list and enabled page templates.",
                },
                {
                    "card_key": "media",
                    "title": "Media",
                    "summary": "Choose media roles and business-specific collections for images, files, and reusable content.",
                },
            ],
            "why_it_matters": [
                "It gives later pages the right vocabulary and starter structure.",
                "It lets Orion create useful starter pages automatically.",
                "It helps media upload screens show useful image and file roles.",
                "It helps templates use defaults that fit this specific site.",
            ],
            "what_admin_can_do": [
                "describe what kind of site they are building",
                "choose or revise starter pages",
                "choose how images, files, and content should be organized",
                "review the Site Profile before saving",
            ],
            "next_step_after_save": "Site Identity & Theme",
        },
    }
