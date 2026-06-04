from __future__ import annotations


def site_config_step() -> dict[str, object]:
    return {
        "step": "02",
        "domain_key": "site_config",
        "page_key": "site_config",
        "title": "Site Identity & Theme",
        "short_description": "Set the site name, logo, typography, colors, components, and SEO basics.",
        "prompt_summary": "Step 02 defines the site identity, visual theme, shared component styling, and default search metadata.",
        "route": "/admin/site",
        "action_label": "Edit Site Identity & Theme",
        "assistant_context": {
            "purpose": "Give the website its public identity and shared visual defaults before header, page, media, and footer editing continue.",
            "owns": [
                "site name shown across the website",
                "logo path and logo display basics",
                "site-name font for brand display",
                "main typography used by most site text",
                "site color theme including background, text, border, and button colors",
                "shared component styling such as page width and corner radius",
                "default SEO title and search description for fallback search/link previews",
            ],
            "why_it_matters": [
                "It makes the site feel branded before page content is edited.",
                "It gives pages, headers, footers, and components consistent visual defaults.",
                "It gives search engines and link previews useful fallback metadata.",
            ],
            "what_admin_can_do": [
                "set basic branding",
                "choose typography",
                "choose a color theme",
                "adjust component styling",
                "fill SEO basics",
                "review the Site Identity & Theme setup before saving",
            ],
            "next_step_after_save": "Header Navigation",
        },
    }
