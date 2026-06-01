from __future__ import annotations


def site_identity_step() -> dict[str, object]:
    return {
        "step": "02",
        "card_key": "site_identity",
        "title": "Site Identity & Theme",
        "short_description": "Set the site name, logo, typography, colors, components, and SEO basics.",
        "route": "/admin/site",
        "action_label": "Edit Site Identity & Theme",
        "assistant_context": {
            "purpose": "This step controls the global identity and visual defaults for the website.",
            "controls": [
                "site name",
                "logo path",
                "site-name font",
                "main typography",
                "site color theme",
                "button and card styling",
                "SEO title and search description defaults",
            ],
            "why_it_matters": [
                "It makes the site feel branded before page content is edited.",
                "It gives pages, headers, footers, and components consistent defaults.",
                "It helps search engines and link previews understand the site.",
            ],
            "what_admin_can_do": [
                "set basic branding",
                "choose typography",
                "choose a color theme",
                "adjust component styling",
                "fill SEO basics",
            ],
            "next_step_after_save": "Header",
        },
    }
