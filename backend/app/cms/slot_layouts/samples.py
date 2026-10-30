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
# Long samples, for checking a template with more words than it was drawn for:
# about this many characters of text, and two more items in a list.
_LONG_TEXT, _LONG_RICH_TEXT, _MORE_ITEMS = 90, 900, 2


def sample_values(
    layout: BuiltinLayout, photos: Iterator[dict[str, Any]] | None, collection: str, *, long_words: bool = False,
) -> dict[str, Any]:
    """Values for every slot of `layout`; image slots take the next photo, if any.

    With long_words, every text runs to a long title or several paragraphs and lists get
    longer, as an owner with a lot to say would fill it.
    """
    return _Samples(layout, photos, collection, long_words).values(compile_layout(layout.source).slots)


def _longer(text: str, length: int, separator: str) -> str:
    if not text:
        return text
    parts = [text]
    while len(separator.join(parts)) < length:
        parts.append(text)
    return separator.join(parts)


class _Samples:
    def __init__(
        self, layout: BuiltinLayout, photos: Iterator[dict[str, Any]] | None, collection: str, long_words: bool = False,
    ) -> None:
        self.layout, self.photos, self.collection, self.long_words = layout, photos, collection, long_words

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
            if not self.long_words:
                return example
            return _longer(example, _LONG_TEXT, " ")[:300] if kind == "text" else _longer(example, _LONG_RICH_TEXT, "\n\n")
        if kind == "image":
            return next(self.photos, None) if self.photos else None
        if kind == "link":
            return sample_link(example or "Learn more")
        if kind == "collection":
            return {"collection": self.collection, "category": None, "limit": 6} if self.collection else None
        count = _LIST_LENGTH.get(slot["name"], 3) + (_MORE_ITEMS if self.long_words else 0)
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
