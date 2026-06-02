from __future__ import annotations


ADMIN_HOME_TOPIC_HINTS: dict[str, dict[str, object]] = {
    "logo": {
        "belongs_to_step_key": "site_identity",
        "belongs_to_step_title": "Site Identity & Theme",
        "general_answer": "A logo is the image or mark that represents the site or business.",
        "defer_message": "Logo details are handled in Step 02: Site Identity & Theme.",
    },
    "colors": {
        "belongs_to_step_key": "site_identity",
        "belongs_to_step_title": "Site Identity & Theme",
        "general_answer": "Colors control the overall visual theme of the site.",
        "defer_message": "Color choices are handled in Step 02: Site Identity & Theme.",
    },
    "fonts": {
        "belongs_to_step_key": "site_identity",
        "belongs_to_step_title": "Site Identity & Theme",
        "general_answer": "Fonts control how text looks across the site.",
        "defer_message": "Typography is handled in Step 02: Site Identity & Theme.",
    },
    "seo": {
        "belongs_to_step_key": "site_identity",
        "belongs_to_step_title": "Site Identity & Theme",
        "general_answer": "SEO basics help search engines and link previews understand the site.",
        "defer_message": "SEO title and search description defaults are handled in Step 02: Site Identity & Theme.",
    },
    "navigation": {
        "belongs_to_step_key": "header",
        "belongs_to_step_title": "Header",
        "general_answer": "Navigation is the set of links visitors use to move through the site.",
        "defer_message": "Navigation links are handled in Step 03: Header.",
    },
    "menu": {
        "belongs_to_step_key": "header",
        "belongs_to_step_title": "Header",
        "general_answer": "The menu usually appears in the header and helps visitors move between pages.",
        "defer_message": "Menu details are handled in Step 03: Header.",
    },
    "images": {
        "belongs_to_step_key": "assets",
        "belongs_to_step_title": "Assets",
        "general_answer": "Images are uploaded assets that pages and templates can use.",
        "defer_message": "Image uploads and labels are handled in Step 05: Assets.",
    },
    "uploads": {
        "belongs_to_step_key": "assets",
        "belongs_to_step_title": "Assets",
        "general_answer": "Uploads are files or images added to the CMS so the site can use them.",
        "defer_message": "Uploads are handled in Step 05: Assets.",
    },
    "social_links": {
        "belongs_to_step_key": "footer",
        "belongs_to_step_title": "Footer",
        "general_answer": "Social links point visitors to profiles on other platforms.",
        "defer_message": "Social links are usually handled in Step 06: Footer.",
    },
    "publishing": {
        "belongs_to_step_key": None,
        "belongs_to_step_title": "Review & Launch",
        "general_answer": "Publishing means making the site ready for visitors to view.",
        "defer_message": "The Review & Launch checklist helps confirm the setup before sharing the site.",
    },
}


def admin_home_topic_hints_for_model() -> dict[str, dict[str, object]]:
    return ADMIN_HOME_TOPIC_HINTS
