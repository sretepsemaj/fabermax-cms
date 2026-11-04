"""The ten scenes: the templates every Style is built from.

Chosen on 2026-11-04 from the scene catalog (scene_sheet.py --catalog).
Each one is designed for a phone, a tablet and a laptop together, and moves
by the picture-first rule: arriving, the picture comes first and its words
once it has settled; holding, everything is still; leaving, the words go
first and the picture last; one thing moves at a time.

The other templates stay, for the pages that use them and under "More" in
the editor, but new Styles are built from these. In the order a page tends
to use them: opening and showcase, story, proof, next step.
"""
from __future__ import annotations

SCENES: tuple[str, ...] = (
    "slot_section.scroll_collection",  # pieces, or one per category, filling the screen in turn
    "slot_section.piece_banner",  # pieces drifting across the page
    "slot_section.collections",  # the collections or categories, as doors
    "slot_section.featured_piece",  # one piece with its words
    "slot_section.scroll_story",  # a story scrolled into, photo by photo
    "slot_section.feature_split",  # a photo with a few paragraphs
    "slot_section.quote",  # words people said
    "slot_section.faq",  # questions and answers, or a CV's lists
    "slot_section.call_to_action",  # an invitation
    "slot_section.contact_visit",  # how to reach and visit
)


# The Picture first skin's own scenes (skins/picture-first/): its Home, on a clock, and its
# Content, three or four sections scrolled through one by one.
SKIN_SCENES: tuple[str, ...] = (
    "slot_section.home_stage",
    "slot_section.picture_scenes",
)


def is_scene(layout_key: str) -> bool:
    return layout_key in SCENES or layout_key in SKIN_SCENES
