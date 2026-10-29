"""Sample values for a template's slots: its example words, and photos and a collection given by the caller.

Used where a template is shown before anyone has filled it: the templates
page, and the pages a site starter creates.
"""
from __future__ import annotations

import re
from collections.abc import Iterator
from typing import Any

from app.cms.slot_layouts.html import compile_layout
from app.cms.slot_layouts.template import BuiltinLayout

# How many items a sample list gets, by list name; three otherwise.
_LIST_LENGTH = {"photos": 6, "questions": 4, "collections": 4, "steps": 3}


def sample_values(layout: BuiltinLayout, photos: Iterator[dict[str, Any]] | None, collection: str) -> dict[str, Any]:
    """Values for every slot of `layout`; image slots take the next photo, if any."""
    return _Samples(layout, photos, collection).values(compile_layout(layout.source).slots)


class _Samples:
    def __init__(self, layout: BuiltinLayout, photos: Iterator[dict[str, Any]] | None, collection: str) -> None:
        self.layout, self.photos, self.collection = layout, photos, collection

    def values(self, slots: list[dict[str, Any]], prefix: str = "") -> dict[str, Any]:
        values = {}
        for slot in slots:
            value = self.value(slot, f"{prefix}{slot['name']}")
            if value not in (None, "", []):
                values[slot["name"]] = value
        return values

    def value(self, slot: dict[str, Any], path: str) -> Any:
        example = self.layout.examples.get(path, "")
        kind = slot["kind"]
        if kind in {"text", "rich_text"}:
            return example
        if kind == "image":
            return next(self.photos, None) if self.photos else None
        if kind == "link":
            return sample_link(example or "Learn more")
        if kind == "collection":
            return {"collection": self.collection, "category": None, "limit": 6} if self.collection else None
        count = _LIST_LENGTH.get(slot["name"], 3)
        return [self.values(slot["fields"], f"{path}.") for _ in range(count)]


def sample_link(label: str) -> dict[str, Any]:
    """A link with this label: to an email or phone when it looks like one, otherwise nowhere yet (#)."""
    if "@" in label:
        href = f"mailto:{label}"
    elif re.fullmatch(r"[\d ()+.-]{7,}", label):
        href = "tel:" + re.sub(r"[^\d+]", "", label)
    else:
        href = "#"
    return {"label": label, "target_type": "external_url", "page_id": None, "href": href}
