"""Original sample values for the fictional Roofline Studio demonstration."""
from dataclasses import dataclass
from typing import Any

SITE_NAME = "Roofline Studio"
GUIDE_PATH = "/guides/planning-a-roofing-enquiry"
ASSET_ALTS = {
    "roofline": "Original architectural illustration of a pale house with a slate roof and courtyard; not a completed project.",
    "detail": "Original illustration of a terracotta roof and a small skylight; a concept, not a repair photograph.",
    "materials": "Original illustration of layered roof forms in slate and warm clay; not a construction specification.",
}


@dataclass(frozen=True)
class DemoPage:
    seo_title: str
    seo_description: str
    sections: tuple[dict[str, Any], ...]


def image(key: str) -> dict[str, str]:
    return {"source": "path", "path": f"/demo-assets/{key}.png", "alt": ASSET_ALTS[key]}


def link(label: str, href: str) -> dict[str, Any]:
    return {"label": label, "target_type": "external_url", "page_id": None, "href": href}


def invitation() -> dict[str, Any]:
    return {
        "title": "Start with a clear picture.",
        "text": "Not sure what to ask a roofer? Our planning guide helps you put the right questions together.",
        "action": link("Read the planning guide", GUIDE_PATH),
        "second_action": link("About this demonstration", "/contact"),
    }


def service_cards() -> dict[str, Any]:
    return {
        "title": "One roof. Different needs.",
        "intro": "A useful roofing website helps you find the right conversation, not just another sales pitch.",
        "cards": [
            {"photo": image("detail"), "title": "Repair", "text": "Understand the concern before deciding what to do next.",
             "link": link("Explore roof repair", "/services/roof-repair")},
            {"photo": image("roofline"), "title": "Renew", "text": "Bring together the questions that matter when considering a replacement.",
             "link": link("Plan your enquiry", GUIDE_PATH)},
            {"photo": image("materials"), "title": "Plan ahead", "text": "Keep observations, previous work and questions in one place.",
             "link": link("Prepare your brief", GUIDE_PATH)},
        ],
    }
