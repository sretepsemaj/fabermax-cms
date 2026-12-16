from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

from app.schemas._read import StoredChoicesFallback
from app.schemas.site_shell import BorderThickness, ContentWidth, TextDirection

LayoutPreset = Literal[
    "logo-site-inline-split",
    "logo-left-links-below-site-left",
    "logo-site-center-links-below-center",
    "stacked-centered",
    "theme_inline_split",
    "brand_action",
    "picture-first",
]

DEFAULT_LAYOUT_PRESET: LayoutPreset = "logo-site-inline-split"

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


class HeaderNavBase(BaseModel):
    layout_preset: LayoutPreset = "logo-site-inline-split"
    sticky: bool = True
    header_height: HeaderHeight = "standard"
    content_width: ContentWidth = "site"
    text_direction: TextDirection = "ltr"

    show_site_name_with_logo: bool = False
    brand_font_size: BrandFontSize = "md"
    brand_font_weight: BrandFontWeight = "semibold"
    brand_letter_spacing: BrandLetterSpacing = "normal"
    brand_gap: BrandGap = "normal"

    brand_max_logo_height: BrandLogoHeight = "md"

    nav_font_size: NavFontSize = "md"
    nav_font_weight: NavFontWeight = "normal"
    nav_text_transform: NavTextTransform = "none"
    nav_letter_spacing: NavLetterSpacing = "normal"
    link_spacing: LinkSpacing = "normal"

    show_bottom_border: bool = True
    border_thickness: BorderThickness = "thin"


class HeaderNavReplace(HeaderNavBase):
    # Request body: an unknown or misspelled field is a 422, never silently dropped.
    model_config = ConfigDict(extra="forbid")


class HeaderNavRead(HeaderNavBase, StoredChoicesFallback):
    id: int
    updated_at: datetime
