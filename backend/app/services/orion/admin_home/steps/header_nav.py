from __future__ import annotations


def header_nav_step() -> dict[str, object]:
    return {
        "step": "03",
        "domain_key": "header_nav",
        "page_key": "header_nav",
        "title": "Header Navigation",
        "short_description": "Set the top of the site and how visitors navigate between pages.",
        "prompt_summary": "Step 03 defines the header layout, brand display, navigation links, and menu behavior.",
        "route": "/admin/headerNav",
        "action_label": "Edit Header Navigation",
        "assistant_context": {
            "purpose": "Control the top navigation area visitors use to understand the site and move between pages.",
            "owns": [
                "header layout and positioning",
                "brand display inside the header",
                "main navigation links",
                "which pages appear in the menu",
                "navigation labels and ordering",
                "basic navigation behavior for desktop and mobile visitors",
            ],
            "why_it_matters": [
                "Visitors use the header to understand where they are.",
                "Navigation should match the starter pages created in Site Profile.",
                "A clear header helps admins preview and move through the site while editing.",
            ],
            "what_admin_can_do": [
                "choose the header layout",
                "choose navigation pages",
                "review navigation labels and order",
                "prepare the site for page editing",
            ],
            "next_step_after_save": "Pages",
        },
    }
