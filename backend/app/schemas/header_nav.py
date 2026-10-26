from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

LayoutPreset = Literal[
    "logo-site-inline-split",
    "logo-left-links-below-site-left",
    "logo-site-center-links-below-center",
    "stacked-centered",
]

DEFAULT_LAYOUT_PRESET: LayoutPreset = "logo-site-inline-split"

ContentWidth = Literal[
    "site",
    "wide",
    "full",
]

TextDirection = Literal[
    "ltr",
    "rtl",
]

HeaderHeight = Literal[
    "compact",
    "standard",
    "tall",
    "xtall",
]

BrandFontSize = Literal[
    "sm",
    "md",
    "lg",
    "xl",
]

BrandFontWeight = Literal[
    "normal",
    "medium",
    "semibold",
    "bold",
]

BrandLetterSpacing = Literal[
    "narrow",
    "normal",
    "wide",
]

BrandGap = Literal[
    "tight",
    "normal",
    "wide",
]

BrandLogoHeight = Literal[
    "sm",
    "md",
    "lg",
    "xl",
]

NavFontSize = Literal[
    "sm",
    "md",
    "lg",
]

NavFontWeight = Literal[
    "normal",
    "medium",
    "semibold",
    "bold",
]

NavTextTransform = Literal[
    "none",
    "uppercase",
]

NavLetterSpacing = Literal[
    "narrow",
    "normal",
    "wide",
]

LinkSpacing = Literal[
    "tight",
    "normal",
    "wide",
]

BorderThickness = Literal[
    "none",
    "thin",
    "medium",
    "thick",
]


class HeaderNavBase(BaseModel):
    layout_preset: LayoutPreset = "logo-site-inline-split"
    sticky: bool = True
    header_height: HeaderHeight = "standard"
    background_color: str | None = None
    content_width: ContentWidth = "site"
    text_direction: TextDirection = "ltr"

    show_site_name_with_logo: bool = False
    brand_font_size: BrandFontSize = "md"
    brand_font_weight: BrandFontWeight = "semibold"
    brand_letter_spacing: BrandLetterSpacing = "normal"
    brand_font_color: str | None = None
    brand_gap: BrandGap = "normal"

    brand_max_logo_height: BrandLogoHeight = "md"

    nav_font_family: str | None = None
    nav_font_size: NavFontSize = "md"
    nav_font_weight: NavFontWeight = "normal"
    nav_text_transform: NavTextTransform = "none"
    nav_letter_spacing: NavLetterSpacing = "normal"
    link_spacing: LinkSpacing = "normal"
    nav_font_color: str | None = None
    nav_hover_color: str | None = None

    show_bottom_border: bool = True
    border_color: str | None = None
    border_thickness: BorderThickness = "thin"


class HeaderNavUpdate(HeaderNavBase):
    # Request body: an unknown or misspelled field is a 422, never silently dropped.
    model_config = ConfigDict(extra="forbid")


class HeaderNavRead(HeaderNavBase):
    id: int
    updated_at: datetime

    class Config:
        from_attributes = True


class HeaderNavInherited(BaseModel):
    """Site theme values the header uses wherever its own field is empty."""

    background_color: str | None = None
    brand_font_color: str | None = None
    nav_font_family: str | None = None
    nav_font_color: str | None = None
    nav_hover_color: str | None = None
    border_color: str | None = None


class HeaderNavAdminRead(HeaderNavRead):
    """Admin view: the header's own values, with theme fallbacks kept separate.

    Own fields are null when they inherit, so saving the form back unchanged
    never turns an inherited theme value into a local override.
    """

    inherited: HeaderNavInherited
