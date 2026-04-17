from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel


LayoutPreset = Literal[
    "logo-left-links-right",
    "logo-left-cta-right",
    "logo-centered-links",
]

NavFontSize = Literal["sm", "md", "lg", "xlg"]
NavFontWeight = Literal["normal", "medium", "semibold"]
HeaderHeight = Literal["compact", "standard", "tall"]
LinkSpacing = Literal["tight", "normal", "wide"]


class HeaderNavBase(BaseModel):
    layout_preset: LayoutPreset = "logo-left-links-right"
    sticky: bool = False

    background_color: str | None = None
    text_color: str | None = None
    border_color: str | None = None

    use_site_name_fallback: bool = True

    nav_font_family: str | None = None
    nav_font_size: NavFontSize = "md"
    nav_font_weight: NavFontWeight = "normal"

    brand_font_size: NavFontSize | None = None

    header_height: HeaderHeight = "standard"
    link_spacing: LinkSpacing = "normal"

    cta_enabled: bool = False
    cta_label: str | None = None
    cta_href: str | None = None
    cta_background_color: str | None = None
    cta_text_color: str | None = None


class HeaderNavUpdate(HeaderNavBase):
    pass


class HeaderNavRead(HeaderNavBase):
    id: int
    updated_at: datetime