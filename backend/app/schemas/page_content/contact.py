"""Contact template sections. Mirrors frontend templates/contact/sections/registry.ts."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field, StrictBool, field_validator

from ._anchors import check_anchors
from ._common import SectionBase, StoryPageSettings, StrictModel
from .slot_section import SlotSection


class ContactIntroContent(StrictModel):
    eyebrow: str = ""
    heading: str = ""
    body: str = ""


class ContactIntroSection(SectionBase):
    type: Literal["contact_intro"]
    layout: Literal["contact_intro.left", "contact_intro.center", "contact_intro.right"]
    content: ContactIntroContent


class ContactDetailsContent(StrictModel):
    email: str = ""
    phone: str = ""
    location: str = ""


class ContactDetailsSection(SectionBase):
    type: Literal["contact_details"]
    layout: Literal["contact_details.left", "contact_details.center", "contact_details.right"]
    content: ContactDetailsContent


class ContactFormBlockContent(StrictModel):
    heading: str = ""
    body: str = ""
    submit_label: str = ""


class ContactFormBlockSection(SectionBase):
    type: Literal["contact_form_block"]
    layout: Literal[
        "contact_form_block.left", "contact_form_block.center", "contact_form_block.right"
    ]
    content: ContactFormBlockContent


ContactSection = Annotated[
    ContactIntroSection | ContactDetailsSection | ContactFormBlockSection | SlotSection,
    Field(discriminator="type"),
]


class ContactPageContent(StoryPageSettings):
    """Contact content and its per-page title choice. @clause DES-TTL-1"""

    show_page_header: StrictBool = True
    schema_: Literal["page.sections.v1"] = Field(alias="schema")
    sections: list[ContactSection]

    @field_validator("sections")
    @classmethod
    def unique_anchors(cls, sections: list[ContactSection]) -> list[ContactSection]:
        check_anchors(sections)
        return sections
