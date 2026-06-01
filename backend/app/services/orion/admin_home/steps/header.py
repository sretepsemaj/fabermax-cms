from __future__ import annotations


def header_step() -> dict[str, object]:
    return {
        "step": "03",
        "card_key": "header",
        "title": "Header",
        "short_description": "Set the top of the site and how visitors navigate between pages.",
        "route": "/admin/headerNav",
        "action_label": "Edit Header",
        "assistant_context": {
            "purpose": "This step controls the top area of the website.",
            "controls": [
                "brand display in the header",
                "main navigation links",
                "which pages appear in the menu",
                "how visitors move through the site",
            ],
            "why_it_matters": [
                "Visitors use the header to understand where they are.",
                "Navigation should match the starter pages created in Site Profile.",
                "A clear header helps admins preview and move through the site while editing.",
            ],
            "what_admin_can_do": [
                "choose navigation pages",
                "review header links",
                "prepare the site for page editing",
            ],
            "next_step_after_save": "Pages",
        },
    }
