"""Content template sections. Mirrors frontend templates/content/sections/{registry,defaults}.ts."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field, StrictBool, field_validator

from ._anchors import check_anchors
from ._common import (
    ImageShape,
    SectionAction,
    SectionBase,
    SectionImage,
    SectionThumbnail,
    StoryPageSettings,
    StrictModel,
)
from .slot_section import SlotSection

MAX_THUMBNAILS = 10


class ContentHeroContent(StrictModel):
    eyebrow: str = ""
    headline: str = ""
    body: str = ""
    image: SectionImage | None = None
    primary_action: SectionAction | None = None


class ContentHeroSection(SectionBase):
    type: Literal["content_hero"]
    layout: Literal["content_hero.centered", "content_hero.image_right"]
    content: ContentHeroContent


class RichTextContent(StrictModel):
    heading: str = ""
    body: str = ""


class RichTextSection(SectionBase):
    type: Literal["rich_text"]
    layout: Literal["rich_text.default"]
    content: RichTextContent


class ContentImageLinkTextContent(StrictModel):
    heading: str = ""
    body: str = ""
    image: SectionImage | None = None


class ContentImageLinkTextSection(SectionBase):
    type: Literal["image_link_text"]
    layout: Literal["image_link_text.image_left", "image_link_text.image_right"]
    content: ContentImageLinkTextContent


class ThumbnailGridContent(StrictModel):
    heading: str = ""
    body: str = ""
    thumbnail_shape: ImageShape = "square"
    thumbnails: list[SectionThumbnail] = Field(default_factory=list, max_length=MAX_THUMBNAILS)


class ThumbnailGridSection(SectionBase):
    type: Literal["thumbnail_grid"]
    layout: Literal["thumbnail_grid.grid"]
    content: ThumbnailGridContent


ContentSection = Annotated[
    ContentHeroSection | RichTextSection | ContentImageLinkTextSection | ThumbnailGridSection | SlotSection,
    Field(discriminator="type"),
]


class ContentPageContent(StoryPageSettings):
    """Section content and its per-page title choice. @clause DES-TTL-1"""

    show_page_header: StrictBool = True
    schema_: Literal["page.sections.v1"] = Field(alias="schema")
    sections: list[ContentSection]

    @field_validator("sections")
    @classmethod
    def unique_anchors(cls, sections: list[ContentSection]) -> list[ContentSection]:
        check_anchors(sections)
        return sections
