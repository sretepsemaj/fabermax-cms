from __future__ import annotations


def footer_step() -> dict[str, object]:
    return {
        "step": "06",
        "domain_key": "footer",
        "page_key": "footer",
        "title": "Footer",
        "short_description": "Set the closing section at the bottom of the website.",
        "prompt_summary": "Step 06 defines the footer layout, footer links, contact/social links, copyright, and closing site details.",
        "route": "/admin/footer",
        "action_label": "Edit Footer",
        "assistant_context": {
            "purpose": "Control the closing section visitors see at the bottom of most public pages.",
            "owns": [
                "footer layout and display style",
                "footer brand display",
                "footer navigation links",
                "social links",
                "contact links",
                "copyright text",
                "footer border and visual details",
            ],
            "boundary_note": "Footer can repeat important links and contact details, but page content belongs to Pages and top navigation belongs to Header Navigation.",
            "why_it_matters": [
                "The footer gives visitors one last place to find important links.",
                "It can repeat key navigation without cluttering the header.",
                "It can show social media, contact details, and business information.",
                "It helps the site feel complete and trustworthy on every public page.",
            ],
            "what_admin_can_do": [
                "choose the footer layout",
                "choose footer links",
                "set social or contact links",
                "set copyright text",
                "review footer display",
            ],
            "next_step_after_save": "Review & Launch",
        },
    }
