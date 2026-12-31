"""Compose a new site's starting Home, never transform an owner's stored sections. @clause DES-ONE-1"""


def section(key: str, layout: str, values: dict) -> dict:
    return {"id": key, "type": "slot_section", "layout": f"slot_section.{layout}", "content": {"values": values}}


def home_content(photos: list[dict], destination: tuple[str, str]) -> dict:
    label, path = destination
    return {"schema": "page.sections.v1", "sections": [
        section("starter_photos", "gallery_strip", {"photos": [{"photo": photo} for photo in photos[:12]]}),
        section("starter_link", "call_to_action", {"action": {"label": label, "href": path, "target_type": "external_url"}}),
    ]}
