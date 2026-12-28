"""Compose new sample pages, never transform an owner's stored sections. @clause DES-ONE-1"""
from collections.abc import Iterable


def section(key: str, layout: str, values: dict) -> dict:
    return {"id": key, "type": "slot_section", "layout": f"slot_section.{layout}", "content": {"values": values}}


def home_content(photos: list[dict], destination: tuple[str, str]) -> dict:
    label, path = destination
    return {"schema": "page.sections.v1", "sections": [
        section("starter_photos", "gallery_strip", {"photos": [{"photo": photo} for photo in photos[:12]]}),
        section("starter_link", "call_to_action", {"action": {"label": label, "href": path, "target_type": "external_url"}}),
    ]}


def _paragraphs(value) -> Iterable[str]:
    """Keep editorial words from nested recipe slots, not image paths or compiler fields."""
    if isinstance(value, list):
        for item in value:
            yield from _paragraphs(item)
    elif isinstance(value, dict):
        if "path" in value:
            return
        if "href" in value:
            if value.get("label") and isinstance(value['href'], str) and value["href"].startswith("/"):
                # Section anchors belong to the old composition. Keep their words,
                # not a dead jump on the generated Picture First story.
                yield value['label'] if '#' in value['href'] else f'[{value["label"]}]({value["href"]})'
            return
        for key, item in value.items():
            if key not in {"source", "collection", "show", "shape"}:
                yield from _paragraphs(item)
    elif isinstance(value, str) and value.strip():
        yield value.strip()


def story_content(sections: list[dict], photos: dict[str, dict] | None = None) -> dict:
    story = []
    pictured = 0
    for source in sections:
        values = dict(source["content"]["values"])
        title = values.pop("title", None)
        photo = values.get("photo")
        words = "\n\n".join(_paragraphs(values))
        if not words and not title:
            continue
        if photos and pictured < 4 and isinstance(photo, dict) and photo.get("path") in photos and title and words:
            story.append(section(source["id"], "feature_split", {"title": title, "story": words, "photo": photos[photo['path']]}))
            pictured += 1
        else:
            story.append(section(source["id"], "text", {"title": title or "", "body": words or title}))
    return {"schema": "page.sections.v1", "sections": story}
