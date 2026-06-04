from __future__ import annotations


def site_profile_step() -> dict[str, object]:
    return {
        "step": "01",
        "domain_key": "site_profile",
        "page_key": "site_profile",
        "title": "Site Profile",
        "short_description": "Define what kind of website this is and what starter structure it needs.",
        "prompt_summary": "Step 01 defines the site type, starter pages, and asset organization.",
        "route": "/admin/site-profile",
        "action_label": "Start Step 01",
        "assistant_context": {
            "purpose": "Teach the CMS what kind of website is being built before visual setup or page editing begins.",
            "collects": [
                "site type, such as portfolio, gallery, services, restaurant, shop, or brochure site",
                "business or project type",
                "primary work, products, services, or content the site should focus on",
                "optional audience context for later page wording and SEO help",
                "starter pages the site should begin with",
                "starter templates the site should enable",
                "asset roles and collections for organizing images, files, and reusable content",
            ],
            "why_it_matters": [
                "It gives later pages the right vocabulary and starter structure.",
                "It lets Orion create useful starter pages automatically.",
                "It helps asset upload screens show useful image and file roles.",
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
