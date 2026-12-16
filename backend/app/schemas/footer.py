from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas._read import StoredChoicesFallback
from app.schemas.site_shell import BorderThickness, ContentWidth, TextDirection

FooterLayoutPreset = Literal[
    "minimal",
    "brand-links-copyright",
    "columns",
    "centered",
    # Opt-in designs: the original presets all rendered the same layout.
    "compact",
    "columns_v2",
    "centered_v2",
    "brand_navigation",
    "picture-first",
]

FooterBrandLayout = Literal[
    "inline",
    "stacked",
]

FooterLogoHeight = Literal[
    "sm",
    "md",
    "lg",
]

FooterLinkLayout = Literal[
    "inline",
    "columns",
    "stacked",
]

FooterLinkTarget = Literal[
    "self",
    "blank",
]

FooterCopyrightMode = Literal[
    "generated",
    "custom",
    "hidden",
]


class _FooterContentValue(BaseModel):
    # Owner-authored content: an unknown or misspelled key is a 422.
    model_config = ConfigDict(extra="forbid")


class FooterCustomLink(_FooterContentValue):
    id: str
    label: str = ""
    href: str = ""
    target: FooterLinkTarget = "self"


class FooterSocialLink(_FooterContentValue):
    id: str
    platform: str
    label: str = ""
    href: str = ""


class FooterCopyright(_FooterContentValue):
    mode: FooterCopyrightMode = "generated"
    text: str = "© {year} {site_name}"


class FooterContent(_FooterContentValue):
    tagline: str = ""
    custom_links: list[FooterCustomLink] = Field(default_factory=list)
    social_links: list[FooterSocialLink] = Field(default_factory=list)
    copyright: FooterCopyright = Field(default_factory=FooterCopyright)


class FooterPresentation(BaseModel):
    """Layout choices only; reusable designs must never carry owner content."""
    enabled: bool = True
    layout_preset: FooterLayoutPreset = "brand-links-copyright"
    content_width: ContentWidth = "site"
    text_direction: TextDirection = "ltr"

    show_logo: bool = False
    show_site_name: bool = True
    brand_layout: FooterBrandLayout = "stacked"
    logo_max_height: FooterLogoHeight = "sm"

    show_page_links: bool = True
    show_custom_links: bool = False
    link_layout: FooterLinkLayout = "inline"

    show_tagline: bool = False
    show_social_links: bool = False
    show_copyright: bool = True

    show_top_border: bool = True
    border_thickness: BorderThickness = "thin"


class FooterBase(FooterPresentation):
    content: FooterContent = Field(default_factory=FooterContent)


class FooterReplace(FooterBase):
    # Request body: an unknown or misspelled field is a 422, never silently dropped.
    model_config = ConfigDict(extra="forbid")


class FooterRead(FooterBase, StoredChoicesFallback):
    id: int
    updated_at: datetime
