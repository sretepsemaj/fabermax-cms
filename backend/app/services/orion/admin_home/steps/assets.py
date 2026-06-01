from __future__ import annotations


def assets_step() -> dict[str, object]:
    return {
        "step": "05",
        "card_key": "assets",
        "title": "Assets",
        "short_description": "Upload and organize images and files used by the site.",
        "route": "/admin/assets",
        "action_label": "Manage Assets",
        "assistant_context": {
            "purpose": "This step is for uploading and labeling website media.",
            "controls": [
                "image uploads",
                "asset titles and descriptions",
                "asset roles such as hero, profile, inventory, service, team, or contact images",
                "published or draft asset status",
            ],
            "why_it_matters": [
                "Images and files need useful labels before pages can use them well.",
                "Asset roles help page templates choose the right media.",
                "Asset organization depends on the Site Profile vocabulary.",
            ],
            "what_admin_can_do": [
                "upload images",
                "edit asset metadata",
                "assign asset roles",
                "publish assets when ready",
            ],
            "next_step_after_save": "Footer",
        },
    }
