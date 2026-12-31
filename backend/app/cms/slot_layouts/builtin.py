"""The layouts FaberMax ships: picked and filled by anyone, written by FaberMax.

A section using one stores the layout's key (slot_section.feature_split);
its HTML and CSS are filled in from here on every save and every read
(current.py), so a layout cannot be changed from outside, and improving one
here reaches every section that uses it at once. The library holds only the
layouts Picture First draws; there are no hand-written layouts. Each
template is its own module in templates/.
"""
from __future__ import annotations

from typing import Any

from app.cms.scenes import is_scene
from app.cms.slot_layouts.html import compile_layout
from app.cms.slot_layouts.template import BuiltinLayout, Variant
from app.cms.slot_layouts.templates.information.faq import FAQ
from app.cms.slot_layouts.templates.information.text import TEXT
from app.cms.slot_layouts.templates.next_step.call_to_action import CALL_TO_ACTION
from app.cms.slot_layouts.templates.next_step.contact_visit import CONTACT_VISIT
from app.cms.slot_layouts.templates.proof.link_list import LINK_LIST
from app.cms.slot_layouts.templates.showcase.doorways import DOORWAYS
from app.cms.slot_layouts.templates.showcase.gallery_strip import GALLERY_STRIP
from app.cms.slot_layouts.templates.showcase.scroll_collection import SCROLL_COLLECTION
from app.cms.slot_layouts.templates.story.picture_scenes import PICTURE_SCENES
from app.cms.slot_layouts.templates.story.story import STORY

__all__ = ["BUILTIN_LAYOUTS", "BuiltinLayout", "Variant", "builtin_layout_list"]

# The layouts Picture First draws (draws.json), in the order the editor offers
# them: roughly the order they appear down a page. @clause DES-ONE-7
BUILTIN_LAYOUTS: dict[str, BuiltinLayout] = {
    layout.key: layout
    for layout in (
        STORY, TEXT, SCROLL_COLLECTION, GALLERY_STRIP, FAQ, LINK_LIST, CALL_TO_ACTION, CONTACT_VISIT,
        PICTURE_SCENES, DOORWAYS,
    )
}


def builtin_layout_list() -> list[dict[str, Any]]:
    """The built-in layouts with their slots, in the order the editor offers them."""
    return [
        {"key": layout.key, "label": layout.label, "description": layout.description,
         "source": layout.source, "css": layout.css, "slots": compile_layout(layout.source).slots,
         "variants": [{"key": variant.key, "label": variant.label, "mood": variant.mood} for variant in layout.variants],
         "tags": list(layout.tags), "business_types": list(layout.business_types),
         "job": layout.job, "page_kinds": list(layout.page_kinds),
         "use_when": layout.use_when, "avoid_when": layout.avoid_when,
         "labels": _labels(layout), "item_names": dict(layout.item_names),
         "hints": dict(layout.hints), "examples": dict(layout.examples),
         "scene": is_scene(layout.key)}
        for layout in BUILTIN_LAYOUTS.values()
    ]


def _labels(layout: BuiltinLayout) -> dict[str, str]:
    """Every field's name as people read it, by its path ("title", "cards.link")."""
    def paths(slots: list[dict[str, Any]], prefix: str = "") -> list[str]:
        found = []
        for slot in slots:
            found.append(f"{prefix}{slot['name']}")
            found += paths(slot.get("fields") or [], f"{prefix}{slot['name']}.")
        return found
    return {path: layout.field_label(path) for path in paths(compile_layout(layout.source).slots)}
