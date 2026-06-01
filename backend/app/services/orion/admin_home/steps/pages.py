from __future__ import annotations


def pages_step() -> dict[str, object]:
    return {
        "step": "04",
        "card_key": "pages",
        "title": "Pages",
        "short_description": "Create, review, and edit the public pages visitors will see.",
        "route": "/admin/pages",
        "action_label": "Manage Pages",
        "assistant_context": {
            "purpose": "This step is for editing the actual website pages.",
            "controls": [
                "page titles",
                "page paths",
                "page templates",
                "page sections and content",
                "published or draft status",
            ],
            "why_it_matters": [
                "Pages are the public structure visitors browse.",
                "The starter pages from Site Profile give the admin a useful first draft.",
                "Page content can use the vocabulary, assets, and theme chosen in earlier steps.",
            ],
            "what_admin_can_do": [
                "open a starter page",
                "create a new page",
                "edit page content",
                "publish or keep pages as drafts",
            ],
            "next_step_after_save": "Assets",
        },
    }
