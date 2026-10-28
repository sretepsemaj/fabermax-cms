"""The slot section: a layout with named slots, its CSS, and the values in its slots.

On every save the layout is compiled into a tree and its CSS checked and
scoped to the section (app/cms/slot_layouts); the tree, the slot list and
the scoped CSS are worked out here, so whatever a client sends for them is
replaced. The site draws the tree; no stored HTML is ever pasted into a page.
"""
from __future__ import annotations

import re
from typing import Any, Literal

from pydantic import Field, field_validator, model_validator

from app.cms.slot_layouts.css import MAX_CSS, scoped_css
from app.cms.slot_layouts.html import MAX_SOURCE, compile_layout
from app.cms.slot_layouts.values import check_values

from ._common import SectionBase, StrictModel

_SECTION_ID = re.compile(r"[A-Za-z0-9_-]{1,80}")


class SlotSectionContent(StrictModel):
    source: str = Field(..., min_length=1, max_length=MAX_SOURCE)
    css: str = Field("", max_length=MAX_CSS)
    values: dict[str, Any] = Field(default_factory=dict)
    # Worked out from source and css on every save.
    tree: list[dict[str, Any]] = Field(default_factory=list)
    slots: list[dict[str, Any]] = Field(default_factory=list)
    scoped_css: str = ""

    @field_validator("source", "css")
    @classmethod
    def strip_ends(cls, value: str) -> str:
        # A text box drops a leading line break; trimming keeps a saved layout unchanged.
        return value.strip()


class SlotSection(SectionBase):
    type: Literal["slot_section"]
    layout: Literal["slot_section.custom"]
    content: SlotSectionContent

    @model_validator(mode="after")
    def compile_layout(self) -> SlotSection:
        if not _SECTION_ID.fullmatch(self.id):
            raise ValueError("a slot section's id is letters, digits, - and _ only")
        compiled = compile_layout(self.content.source)
        self.content.tree = compiled.tree
        self.content.slots = compiled.slots
        self.content.scoped_css = scoped_css(self.content.css, f'[data-slot-section="{self.id}"]')
        self.content.values = check_values(self.content.values, compiled.slots)
        return self
