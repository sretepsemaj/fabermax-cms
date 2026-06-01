from __future__ import annotations


def footer_step() -> dict[str, object]:
    return {
        "step": "06",
        "card_key": "footer",
        "title": "Footer",
        "short_description": "Set the closing section at the bottom of the website.",
        "route": "/admin/footer",
        "action_label": "Edit Footer",
        "assistant_context": {
            "purpose": "This step controls the bottom area of the website.",
            "controls": [
                "footer brand display",
                "footer navigation links",
                "social links",
                "contact links",
                "copyright text",
                "footer border and visual details",
            ],
            "why_it_matters": [
                "The footer gives visitors one last place to find important links.",
                "It can repeat key navigation without cluttering the header.",
                "It can show social media, contact details, and business information.",
            ],
            "what_admin_can_do": [
                "choose footer links",
                "set social or contact links",
                "review footer display",
            ],
            "next_step_after_save": "Review & Launch",
        },
    }
