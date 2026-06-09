from __future__ import annotations

from typing import Any

from app.services.site_profile._defaults import default_artist_portfolio_profile


SITE_PROFILE_TEMPLATES = ["home", "content", "images", "contact"]
DEFAULT_SITE_PROFILE_PAGE_TITLES = ["Home", "Gallery", "About"]


def get_site_profile_allowed_templates() -> list[str]:
    return SITE_PROFILE_TEMPLATES.copy()


def get_site_profile_default_profile_context() -> dict[str, Any]:
    defaults = default_artist_portfolio_profile()
    media_vocabulary = defaults.get("media_vocabulary")
    if not isinstance(media_vocabulary, dict):
        media_vocabulary = {}

    enabled_templates = defaults.get("enabled_templates", SITE_PROFILE_TEMPLATES)
    default_pages = defaults.get("default_pages", [])

    return {
        "profile_key": defaults.get("profile_key", "artist_portfolio"),
        "label": defaults.get("label", "Artist Portfolio"),
        "description": defaults.get("description", ""),
        "enabled_templates": enabled_templates,
        "default_pages": default_pages,
        "media_vocabulary": {
            "roles": media_vocabulary.get("roles", []),
            "collections": media_vocabulary.get("collections", []),
        },
        "template_defaults": defaults.get("template_defaults", {}),
        "setup_questions": defaults.get("setup_questions", []),
    }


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


def site_profile_step() -> dict[str, object]:
    collects = [
        "site type, such as portfolio, gallery, services, restaurant, shop, or brochure site",
        "business or project type",
        "primary work, products, services, or content the site should focus on",
        "optional audience context for later page wording and SEO help",
        "starter top-navigation pages the site should launch with",
        "starter templates those navigation pages should use",
    ]

    return {
        "step": "01",
        "domain_key": "site_profile",
        "page_key": "site_profile",
        "title": "Site Profile",
        "short_description": "Define what kind of website this is and which top-navigation pages it should launch with.",
        "prompt_summary": "Step 01 defines the site type and the first top-navigation pages for the site.",
        "route": "/admin/site-profile",
        "action_label": "Start Step 01",
        "assistant_context": {
            "purpose": "Teach the CMS what kind of website is being built before visual setup or page editing begins.",
            "owns": collects,
            "collects": collects,
            "allowed_templates": get_site_profile_allowed_templates(),
            "default_profile": get_site_profile_default_profile_context(),
            "cards": [
                {
                    "card_key": "site_type",
                    "title": "Site Type",
                    "description": "Collect the site type, business/project type, primary work, and optional audience.",
                },
                {
                    "card_key": "starter_pages",
                    "title": "Starter Pages",
                    "description": "Choose the first top-navigation pages and enabled page templates for launch.",
                },
            ],
            "why_it_matters": [
                "It gives later pages the right vocabulary and starter structure.",
                "It lets Orion create useful launch navigation pages automatically.",
                "It helps templates use defaults that fit this specific site.",
            ],
            "what_admin_can_do": [
                "describe what kind of site they are building",
                "choose or revise the first top-navigation pages",
                "review the Site Profile before saving",
            ],
            "next_step_after_save": "Site Identity & Theme",
        },
    }
