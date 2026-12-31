"""Home template sections: slot sections only (DES-ONE-5). Mirrors frontend templates/home/sections/registry.ts."""

from __future__ import annotations

from typing import Literal

from pydantic import Field, StrictBool, field_validator

from ._anchors import check_anchors
from ._common import StrictModel
from .slot_section import SlotSection


class HomePageContent(StrictModel):
    schema_: Literal["page.sections.v1"] = Field(alias="schema")
    sections: list[SlotSection]
    # A words-only Home is drawn as a story page and may hide its title like one (DES-HOM-4);
    # the draw policy refuses it on a picture Home.
    show_page_header: StrictBool = True

    @field_validator("sections")
    @classmethod
    def unique_anchors(cls, sections: list[SlotSection]) -> list[SlotSection]:
        check_anchors(sections)
        return sections


