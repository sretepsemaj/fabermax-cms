from __future__ import annotations


def site_profile_step() -> dict[str, object]:
    return {
        "step": "01",
        "card_key": "site_profile",
        "title": "Site Profile",
        "short_description": "Define what kind of website this is and what starter structure it needs.",
        "route": "/admin/site-profile",
        "action_label": "Start Step 01",
        "assistant_context": {
            "purpose": "This step teaches the CMS what kind of website is being built.",
            "collects": [
                "the type of work, business, or project",
                "starter pages the site should begin with",
                "how images, files, and content should be organized",
                "top-level content groups such as services, products, galleries, or categories",
            ],
            "why_it_matters": [
                "It gives later pages the right vocabulary.",
                "It lets Orion create starter pages automatically.",
                "It helps asset upload screens show useful image and file roles.",
                "It helps templates use the right defaults for this site.",
            ],
            "what_admin_can_do": [
                "answer Orion's guided questions",
                "review the summary before saving",
                "change starter pages, content groups, or asset roles before saving",
            ],
            "next_step_after_save": "Site Identity & Theme",
        },
    }
