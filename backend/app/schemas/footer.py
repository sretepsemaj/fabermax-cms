from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

FooterLayoutPreset = Literal[
    "minimal",
    "brand-links-copyright",
    "columns",
    "centered",
]

FooterContentWidth = Literal[
    "site",
    "wide",
    "full",
]

FooterTextDirection = Literal[
    "ltr",
    "rtl",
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

FooterBorderThickness = Literal[
    "none",
    "thin",
    "medium",
    "thick",
]


class FooterCustomLink(BaseModel):
    id: str
    label: str = ""
    href: str = ""
    target: FooterLinkTarget = "self"


class FooterSocialLink(BaseModel):
    id: str
    platform: str
    label: str = ""
    href: str = ""


class FooterCopyright(BaseModel):
    mode: FooterCopyrightMode = "generated"
    text: str = "© {year} {site_name}"


class FooterContent(BaseModel):
    tagline: str = ""
    custom_links: list[FooterCustomLink] = Field(default_factory=list)
    social_links: list[FooterSocialLink] = Field(default_factory=list)
    copyright: FooterCopyright = Field(default_factory=FooterCopyright)


class FooterBase(BaseModel):
    enabled: bool = True
    layout_preset: FooterLayoutPreset = "brand-links-copyright"
    content_width: FooterContentWidth = "site"
    background_color: str | None = None
    text_color: str | None = None
    text_direction: FooterTextDirection = "ltr"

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
    border_color: str | None = None
    border_thickness: FooterBorderThickness = "thin"

    content_json: FooterContent | dict[str, Any] = Field(default_factory=FooterContent)


class FooterUpdate(FooterBase):
    # Request body: an unknown or misspelled field is a 422, never silently dropped.
    model_config = ConfigDict(extra="forbid")


class FooterRead(FooterBase):
    id: int
    updated_at: datetime

    class Config:
        from_attributes = True
