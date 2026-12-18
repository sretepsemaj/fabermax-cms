"""Building blocks shared by the `page.sections.v1` section models.

Mirrors frontend/src/features/pages/sections/core/types.ts. Every model
forbids unknown keys, so a misspelled field fails instead of being stored.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.experimental.missing_sentinel import MISSING

PAGE_SECTIONS_SCHEMA = "page.sections.v1"

ImageShape = Literal["natural", "square", "wide"]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class StoryPageSettings(StrictModel):
    """Optional in storage, never nullable. @clause DES-CNT-3"""

    picture_split: Literal["picture_larger", "half"] | MISSING = MISSING


class SectionAction(StrictModel):
    """A link or button: an external URL or a CMS page by id."""

    label: str
    target_type: Literal["cms_page", "external_url"]
    page_id: int | None = None
    href: str


class SectionImage(StrictModel):
    source: Literal["path"]
    path: str
    thumb_path: str = ""
    alt: str = ""
    shape: ImageShape = "natural"
    link: SectionAction | None = None


class SectionThumbnail(StrictModel):
    image: SectionImage
    link: SectionAction | None = None


class SectionBase(StrictModel):
    """Fields every section has; subclasses add `type`, `layout` and `content`."""

    id: str
    settings: dict[str, Any] = Field(default_factory=dict)
