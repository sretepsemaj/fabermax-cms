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
    # The card (template-library.md, page-builder.md): what it does, the pages it suits, when to
    # use it or another; each field's name, by path; what one item of each list is called.
    job: str = "information"
    page_kinds: list[str] = []
    use_when: str = ""
    avoid_when: str = ""
    labels: dict[str, str] = {}
    item_names: dict[str, str] = {}
    # One of the ten scenes every Style is built from (app/cms/scenes.py): offered first.
    scene: bool = False
