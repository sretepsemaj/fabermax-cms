"""The layouts FaberMax ships: picked and filled by anyone, written by FaberMax.

A section using one stores the layout's key (slot_section.feature_split);
its HTML and CSS are filled in from here on every save and every read
(current.py), so a built-in layout cannot be changed from outside, and
improving one here reaches every section that uses it at once. Only "custom" layouts are written
by hand, and only by operators (services/cms_pages/_layouts.py). Each
template is its own module in templates/; see
orion/workflows/templates-plan.md.
"""
from __future__ import annotations

from typing import Any

from app.cms.scenes import is_scene
from app.cms.slot_layouts.html import compile_layout
from app.cms.slot_layouts.template import BuiltinLayout, Variant
from app.cms.slot_layouts.templates.information.faq import FAQ
from app.cms.slot_layouts.templates.information.features import FEATURES
from app.cms.slot_layouts.templates.information.service_overview import SERVICE_OVERVIEW
from app.cms.slot_layouts.templates.information.text import TEXT
from app.cms.slot_layouts.templates.next_step.call_to_action import CALL_TO_ACTION
from app.cms.slot_layouts.templates.next_step.commissions import COMMISSIONS
from app.cms.slot_layouts.templates.next_step.contact_visit import CONTACT_VISIT
from app.cms.slot_layouts.templates.next_step.enquiry_intro import ENQUIRY_INTRO
from app.cms.slot_layouts.templates.opening.hero import HERO
from app.cms.slot_layouts.templates.opening.home_stage import HOME_STAGE
from app.cms.slot_layouts.templates.proof.link_list import LINK_LIST
from app.cms.slot_layouts.templates.proof.quote import QUOTE
from app.cms.slot_layouts.templates.proof.testimonials import TESTIMONIALS
from app.cms.slot_layouts.templates.showcase.collection_showcase import (
    COLLECTION_SHOWCASE,
)
from app.cms.slot_layouts.templates.showcase.collections import COLLECTIONS
from app.cms.slot_layouts.templates.showcase.featured_piece import FEATURED_PIECE
from app.cms.slot_layouts.templates.showcase.gallery_strip import GALLERY_STRIP
from app.cms.slot_layouts.templates.showcase.moving_gallery import MOVING_GALLERY
from app.cms.slot_layouts.templates.showcase.piece_banner import PIECE_BANNER
from app.cms.slot_layouts.templates.showcase.scroll_collection import SCROLL_COLLECTION
from app.cms.slot_layouts.templates.story.picture_scenes import PICTURE_SCENES
from app.cms.slot_layouts.templates.story.process import PROCESS
from app.cms.slot_layouts.templates.story.process_overview import PROCESS_OVERVIEW
from app.cms.slot_layouts.templates.story.scroll_story import SCROLL_STORY
from app.cms.slot_layouts.templates.story.story import STORY

__all__ = ["BUILTIN_LAYOUTS", "CUSTOM_LAYOUT", "BuiltinLayout", "Variant", "builtin_layout_list"]

CUSTOM_LAYOUT = "slot_section.custom"

# In the order the editor offers them: roughly the order they appear down a page.
BUILTIN_LAYOUTS: dict[str, BuiltinLayout] = {
    layout.key: layout
    for layout in (
        HERO, PIECE_BANNER, STORY, SCROLL_STORY, TEXT, FEATURES, COLLECTION_SHOWCASE, MOVING_GALLERY, SCROLL_COLLECTION, GALLERY_STRIP,
        QUOTE, TESTIMONIALS, FAQ, LINK_LIST, CALL_TO_ACTION, CONTACT_VISIT,
        # For makers (templates-plan.md, T3).
        COLLECTIONS, FEATURED_PIECE, PROCESS, COMMISSIONS,
        SERVICE_OVERVIEW, PROCESS_OVERVIEW, ENQUIRY_INTRO,
        # The Picture first skin's own (skins/picture-first/).
        HOME_STAGE, PICTURE_SCENES,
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
