"""Home template sections. Mirrors frontend templates/home/sections/{registry,types}.ts."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field, StrictBool, field_validator

from ._anchors import check_anchors
from ._common import SectionAction, SectionBase, SectionImage, StrictModel
from .slot_section import SlotSection


class HomeHeroContent(StrictModel):
    eyebrow: str = ""
    headline: str = ""
    body: str = ""
    image: SectionImage | None = None
    primary_action: SectionAction | None = None
    secondary_action: SectionAction | None = None
    # Used by the hero.statement layout.
    quote: str = ""
    attribution: str = ""
    paragraph_one: str = ""
    paragraph_two: str = ""


class HomeHeroSection(SectionBase):
    type: Literal["hero"]
    layout: Literal["hero.centered", "hero.image_right", "hero.link", "hero.statement"]
    content: HomeHeroContent


class HomeImageLinkTextContent(StrictModel):
    heading: str = ""
    body: str = ""
    image: SectionImage | None = None
    action: SectionAction | None = None


class HomeImageLinkTextSection(SectionBase):
    type: Literal["image_link_text"]
    layout: Literal["image_link_text.image_left", "image_link_text.image_right"]
    content: HomeImageLinkTextContent


HomeSection = Annotated[HomeHeroSection | HomeImageLinkTextSection | SlotSection, Field(discriminator="type")]


class HomePageContent(StrictModel):
    schema_: Literal["page.sections.v1"] = Field(alias="schema")
    sections: list[HomeSection]
    # A words-only Home is drawn as a story page and may hide its title like one (DES-HOM-4);
    # the draw policy refuses it on a picture Home.
    show_page_header: StrictBool = True

    @field_validator("sections")
    @classmethod
    def unique_anchors(cls, sections: list[HomeSection]) -> list[HomeSection]:
        check_anchors(sections)
        return sections


