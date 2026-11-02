"""Page-local anchor uniqueness; section names never become global site IDs."""
from collections.abc import Sequence

from ._common import SectionBase


def check_anchors(sections: Sequence[SectionBase]) -> None:
    seen: set[str] = set()
    for section in sections:
        if getattr(section, "type", None) != "slot_section":
            continue
        anchor = section.settings.get("anchor")
        if isinstance(anchor, str) and anchor:
            if anchor in seen:
                raise ValueError("Section anchors must be unique within a page")
            seen.add(anchor)
