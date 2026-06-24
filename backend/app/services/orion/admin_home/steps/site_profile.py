from __future__ import annotations

def site_profile_step() -> dict[str, object]:
    collects = [
        "site type, such as portfolio, gallery, services, restaurant, shop, or brochure site",
        "normalized starter setup category based on the business description",
        "business or project type",
        "primary work, products, services, or content the site should focus on",
        "optional audience context for later page wording and SEO help",
        "starter top-navigation pages the site should launch with as the initial structure",
        "starter templates those navigation pages should use",
    ]

    return {
        "step": "01",
        "domain_key": "site_profile",
        "page_key": "site_profile",
        "title": "Site Profile",
        "short_description": "Define what kind of website this is, which starter setup fits best, and which top-navigation pages it should launch with.",
        "prompt_summary": "Step 01 defines the site type, starter setup category, and the first top-navigation pages for the site.",
        "route": "/admin/site-profile",
        "action_label": "Start Step 01",
        "assistant_context": {
            "purpose": "Teach the CMS what kind of website is being built before visual setup or page editing begins.",
            "owns": collects,
            "collects": collects,
            "cards": [
                {
                    "card_key": "site_type",
                    "title": "Site Type",
                    "description": "Collect the site type, business/project type, primary work, optional audience, and the best starter setup category.",
                },
                {
                    "card_key": "starter_pages",
                    "title": "Starter Pages",
                    "description": "Choose the first top-navigation pages and enabled page templates for launch as a starter structure that can be changed later.",
                },
            ],
            "why_it_matters": [
                "It gives later pages the right vocabulary and starter structure.",
                "It lets Orion create useful launch navigation pages automatically.",
                "It keeps the first page and navigation setup flexible so Pages can refine it later.",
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
