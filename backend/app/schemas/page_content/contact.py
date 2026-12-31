"""Contact template sections: slot sections only (DES-ONE-5). Mirrors frontend templates/contact/sections/registry.ts."""

from __future__ import annotations

from typing import Literal

from pydantic import Field, StrictBool, field_validator

from ._anchors import check_anchors
from ._common import StoryPageSettings
from .slot_section import SlotSection


class ContactPageContent(StoryPageSettings):
    """Contact content and its per-page title choice. @clause DES-TTL-1"""

    show_page_header: StrictBool = True
    schema_: Literal["page.sections.v1"] = Field(alias="schema")
    sections: list[SlotSection]

    @field_validator("sections")
    @classmethod
    def unique_anchors(cls, sections: list[SlotSection]) -> list[SlotSection]:
        check_anchors(sections)
        return sections
