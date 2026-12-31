"""The scenes: the templates every Style is built from.

Chosen on 2026-11-04 from the scene catalog; since DES-ONE-7 only the ones
Picture First draws remain. Each one is designed for a phone, a tablet and a
laptop together, and moves by the picture-first rule: arriving, the picture
comes first and its words once it has settled; holding, everything is still;
leaving, the words go first and the picture last; one thing moves at a time.
In the order a page tends to use them: showcase, story, questions, next step.
"""
from __future__ import annotations

SCENES: tuple[str, ...] = (
    "slot_section.scroll_collection",  # pieces, or one per category, filling the screen in turn
    "slot_section.feature_split",  # a photo with a few paragraphs
    "slot_section.faq",  # questions and answers, or a CV's lists
    "slot_section.call_to_action",  # an invitation
    "slot_section.contact_visit",  # how to reach and visit
)


# Content scenes: three or four sections scrolled through one by one.
SKIN_SCENES: tuple[str, ...] = (
    "slot_section.picture_scenes",
)


def is_scene(layout_key: str) -> bool:
    return layout_key in SCENES or layout_key in SKIN_SCENES
