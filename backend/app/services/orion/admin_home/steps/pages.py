from __future__ import annotations


def pages_step() -> dict[str, object]:
    return {
        "step": "04",
        "domain_key": "pages",
        "page_key": "pages",
        "title": "Pages",
        "short_description": "Create, review, and edit the public pages visitors will see.",
        "prompt_summary": "Step 04 creates and edits public pages, including routes, templates, sections, content, and publish status.",
        "route": "/admin/pages",
        "action_label": "Manage Pages",
        "assistant_context": {
            "purpose": "Build the public website pages visitors read, browse, and interact with.",
            "owns": [
                "page titles",
                "page paths",
                "page templates",
                "page sections and content",
                "page-specific images and media selections",
                "page-specific SEO title and description",
                "published or draft status",
            ],
            "available_templates": [
                "Home template for hero sections, featured work, intro content, and strong first impressions",
                "Content template for flexible service pages, about pages, writing, policies, or general information",
                "Images template for galleries, inventory-style collections, portfolios, products, or visual collections",
                "Contact template for contact details, inquiry copy, location notes, and contact-focused page content",
            ],
            "why_it_matters": [
                "Pages are the public structure visitors browse.",
                "The starter pages from Site Profile give the admin a useful first draft.",
                "Page content can use the vocabulary, media, and theme chosen in earlier steps.",
                "Pages are where the site becomes specific, useful, and ready for visitors.",
            ],
            "what_admin_can_do": [
                "open a starter page",
                "create a new page",
                "edit page content",
                "choose page templates",
                "adjust page paths and publish status",
                "publish or keep pages as drafts",
            ],
            "next_step_after_save": "Media",
        },
    }
