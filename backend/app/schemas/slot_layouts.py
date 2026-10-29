from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class SlotLayoutRead(BaseModel):
    """A built-in layout, as the page editor offers it."""
    key: str
    label: str
    description: str
    source: str
    css: str
    # The layout's slots, so the editor shows its fields before the first save.
    slots: list[dict[str, Any]]
    # Its looks, the first being the default.
    variants: list[dict[str, str]]
    tags: list[str]
    business_types: list[str]
    # Per slot, "title" or "cards.title": help and sample text for the form.
    hints: dict[str, str]
    examples: dict[str, str]
