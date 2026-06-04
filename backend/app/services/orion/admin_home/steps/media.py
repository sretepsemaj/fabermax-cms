from __future__ import annotations


def media_step() -> dict[str, object]:
    return {
        "step": "05",
        "card_key": "media",
        "title": "Media",
        "short_description": "Upload and organize images and files used by the site.",
        "route": "/admin/media",
        "action_label": "Manage Media",
        "assistant_context": {
            "purpose": "This step is for uploading and labeling website media.",
            "controls": [
                "image uploads",
                "media titles and descriptions",
                "media roles such as hero, profile, inventory, service, team, or contact images",
                "published or draft media status",
            ],
            "why_it_matters": [
                "Images and files need useful labels before pages can use them well.",
                "Media roles help page templates choose the right media.",
                "Media organization depends on the Site Profile vocabulary.",
            ],
            "what_admin_can_do": [
                "upload images",
                "edit media metadata",
                "assign media roles",
                "publish media when ready",
            ],
            "next_step_after_save": "Footer",
        },
    }
