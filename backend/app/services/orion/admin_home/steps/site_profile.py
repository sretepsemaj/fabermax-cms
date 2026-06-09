from __future__ import annotations

from typing import Any

SITE_PROFILE_TEMPLATES = ["home", "content", "images", "contact"]
DEFAULT_SITE_PROFILE_PAGE_TITLES = ["Home", "About", "Contact"]


def get_site_profile_allowed_templates() -> list[str]:
    return SITE_PROFILE_TEMPLATES.copy()


def get_site_profile_default_profile_context() -> dict[str, Any]:
    return {
        "profile_key": "general_website",
        "label": "General Website",
        "description": "General website setup.",
        "enabled_templates": SITE_PROFILE_TEMPLATES.copy(),
        "default_pages": [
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
        ],
        "template_defaults": {},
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
