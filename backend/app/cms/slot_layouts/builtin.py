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

from app.cms.slot_layouts.html import compile_layout
from app.cms.slot_layouts.template import BuiltinLayout, Variant
from app.cms.slot_layouts.templates.call_to_action import CALL_TO_ACTION
from app.cms.slot_layouts.templates.collection_showcase import COLLECTION_SHOWCASE
from app.cms.slot_layouts.templates.collections import COLLECTIONS
from app.cms.slot_layouts.templates.commissions import COMMISSIONS
from app.cms.slot_layouts.templates.contact_visit import CONTACT_VISIT
from app.cms.slot_layouts.templates.faq import FAQ
from app.cms.slot_layouts.templates.featured_piece import FEATURED_PIECE
from app.cms.slot_layouts.templates.features import FEATURES
from app.cms.slot_layouts.templates.gallery_strip import GALLERY_STRIP
from app.cms.slot_layouts.templates.hero import HERO
from app.cms.slot_layouts.templates.link_list import LINK_LIST
from app.cms.slot_layouts.templates.process import PROCESS
from app.cms.slot_layouts.templates.quote import QUOTE
from app.cms.slot_layouts.templates.story import STORY
from app.cms.slot_layouts.templates.testimonials import TESTIMONIALS
from app.cms.slot_layouts.templates.text import TEXT

__all__ = ["BUILTIN_LAYOUTS", "CUSTOM_LAYOUT", "BuiltinLayout", "Variant", "builtin_layout_list"]

CUSTOM_LAYOUT = "slot_section.custom"

# In the order the editor offers them: roughly the order they appear down a page.
BUILTIN_LAYOUTS: dict[str, BuiltinLayout] = {
    layout.key: layout
    for layout in (
        HERO, STORY, TEXT, FEATURES, COLLECTION_SHOWCASE, GALLERY_STRIP,
        QUOTE, TESTIMONIALS, FAQ, LINK_LIST, CALL_TO_ACTION, CONTACT_VISIT,
        # For makers (templates-plan.md, T3).
        COLLECTIONS, FEATURED_PIECE, PROCESS, COMMISSIONS,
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
         "hints": dict(layout.hints), "examples": dict(layout.examples)}
        for layout in BUILTIN_LAYOUTS.values()
    ]
