"""A content page under a Style that tells it in scenes (Picture first's About).

The organizer (or the plain rules) makes an About of stories and text: a photo with
paragraphs, a few more paragraphs, a CV, links. A Style whose recipe for that page
opens with Picture scenes tells it as three or four scenes instead, in the order written:

- The scenes are the page's first words, in whole sentences, a few to each scene
  (at most 300 characters, as fits a phone's screen under the image); nothing is
  rewritten. A section's heading heads its first scene; the scenes after it have
  their number only.
- A section's own photo goes with its first scene; scenes without one show the
  collection's pieces, one from each category in turn, so the page shows the work.
- The words after the fourth scene follow as text, as they were written, and so does all
  that is not a story: a CV, questions, lists of links.

A page with too few words for two scenes, or a site without pieces to show, keeps the
organizer's sections.
"""
from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any

from app.cms.starters import SiteStarter
from app.services.site_import.apply.specs import ApplySpec, PageSpec

SCENES = "slot_section.picture_scenes"
MAX_SCENES = 4
# A scene's few lines, at most (the template's limit): a phone's screen under the image.
BODY_LIMIT = 300
# The organizer's sections that tell, by the field holding their paragraphs.
_TELLING = {"slot_section.feature_split": "story", "slot_section.text": "body"}


@dataclass
class _Part:
    """Some sentences of one paragraph of one section; the heading on the section's first part."""
    heading: str
    body: str
    photo: dict[str, Any] | None
    section: int
    paragraph: int


def with_style_pages(spec: ApplySpec, starter: SiteStarter, categories: list[str]) -> None:
    """Each content page whose Style recipe opens with scenes, told as scenes (see the module)."""
    for recipe in starter.pages:
        if not recipe.sections or recipe.sections[0].layout != SCENES:
            continue
        page = next((page for page in spec.pages if page.path == recipe.path and page.template == "content"), None)
        if page is not None:
            _as_scenes(page, spec, recipe.sections[0].variant, categories)


def _sentence_parts(paragraph: str) -> list[str]:
    """A paragraph in parts of whole sentences, each at most BODY_LIMIT characters when it can be."""
    parts: list[str] = []
    for sentence in re.split(r"(?<=[.!?\u201d\"])\s+(?=[\"\u201c(A-Z0-9-])", paragraph):
        if parts and len(parts[-1]) + 1 + len(sentence) <= BODY_LIMIT:
            parts[-1] = f"{parts[-1]} {sentence}"
        else:
            parts.append(sentence)
    return parts


def _as_scenes(page: PageSpec, spec: ApplySpec, variant: str, categories: list[str]) -> None:
    sections = list(page.content.get("sections") or [])
    parts: list[_Part] = []
    kept: list[dict[str, Any]] = []
    for number, section in enumerate(sections):
        field = _TELLING.get(section.get("layout", ""))
        values = (section.get("content") or {}).get("values") or {}
        if field is None:
            kept.append(section)
            continue
        paragraphs = [text.strip() for text in str(values.get(field) or "").split("\n\n") if text.strip()]
        photo = values.get("photo") if isinstance(values.get("photo"), dict) else None
        for at, paragraph in enumerate(paragraphs):
            for piece in _sentence_parts(paragraph):
                first = not any(part.section == number for part in parts)
                parts.append(_Part(str(values.get("title") or "") if first else "", piece,
                                   photo if first else None, number, at))
    pieces = _pieces(spec, categories, _photo_keys(sections))
    count = 0
    while count < min(MAX_SCENES, len(parts)) and len(parts[count].body) <= BODY_LIMIT:
        count += 1
    if count < 2 or pieces is None:
        return
    shown, rest = parts[:count], parts[count:]
    scenes = []
    for number, part in enumerate(shown, start=1):
        scene: dict[str, Any] = {"number": f"{number:02d}", **({"heading": part.heading} if part.heading else {}),
                                 "body": part.body}
        key = None if part.photo else next(pieces, None)
        photo = part.photo or ({"media": key} if key else None)
        if photo:
            scene["image"] = photo
        scenes.append(scene)
    slug = page.path.strip("/").replace("/", "_") or "page"
    made: list[dict[str, Any]] = [{
        "id": f"imp_{slug}_scenes", "type": "slot_section", "layout": SCENES,
        "settings": {"variant": variant, "heading_level": "h1"},
        "content": {"values": {"title": page.title, "sections": scenes}},
    }]
    made.extend(_rest_as_text(rest, slug))
    for section in kept:
        section.get("settings", {}).pop("heading_level", None)
    page.content = {**page.content, "sections": [*made, *kept]}
    spec.notes.append(f"{page.title}: told in {len(scenes)} scenes of whole sentences, the page's first words; "
                      + ("the rest follows as text." if rest else "nothing else to follow."))


def _rest_as_text(rest: list[_Part], slug: str) -> list[dict[str, Any]]:
    """What the scenes leave, as it was written: a text section per section, its paragraphs whole."""
    made = []
    for section in dict.fromkeys(part.section for part in rest):
        mine = [part for part in rest if part.section == section]
        paragraphs = [" ".join(part.body for part in mine if part.paragraph == at)
                      for at in dict.fromkeys(part.paragraph for part in mine)]
        made.append({
            "id": f"imp_{slug}_more_{len(made) + 1}", "type": "slot_section", "layout": "slot_section.text",
            "settings": {"variant": "left"},
            "content": {"values": {"title": mine[0].heading, "body": "\n\n".join(paragraphs)}},
        })
    return made


def _photo_keys(sections: list[dict[str, Any]]) -> set[str]:
    keys = set()
    for section in sections:
        photo = ((section.get("content") or {}).get("values") or {}).get("photo")
        if isinstance(photo, dict) and isinstance(photo.get("media"), str):
            keys.add(photo["media"])
    return keys


def _pieces(spec: ApplySpec, categories: list[str], used: set[str]) -> Iterator[str] | None:
    """The collection's pieces to show, one from each category in turn (the last of each first)."""
    by_category = [[media.key for media in reversed(spec.media)
                    if media.media_role == "media_image" and media.category == category and media.key not in used]
                   for category in categories]
    longest = max((len(row) for row in by_category), default=0)
    order = [row[index] for index in range(longest) for row in by_category if index < len(row)]
    return iter(order) if order else None
