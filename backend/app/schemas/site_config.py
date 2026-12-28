from __future__ import annotations

from datetime import datetime
from typing import Literal, get_args

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.story_colors import story_color_list


class _SiteConfigValue(BaseModel):
    # Nested request objects: an unknown or misspelled field, such as an old
    # flat theme colour, is a 422 and never silently dropped.
    model_config = ConfigDict(extra="forbid")


class SiteIdentity(_SiteConfigValue):
    """Identity fields a client writes. The logo is chosen by media key only."""

    page_design: Literal["classic", "picture_first"] = "picture_first"
    look: Literal["picture_first", "own"] = "picture_first"
    tagline: str | None = None

    @field_validator("page_design")
    @classmethod
    def canonical_design(cls, value: str) -> str:
        return "picture_first"

    @field_validator("tagline")
    @classmethod
    def normalize_tagline(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if len(value) > 120:
            raise ValueError("tagline must be at most 120 characters")
        return value or None

    site_name: str = "My Site"
    logo_media_key: str | None = None
    logo_alt_text: str | None = None


class SiteIdentityRead(SiteIdentity):
    # Read-only: resolved from logo_media_key on every read, never stored.
    logo_path: str | None = None
    logo_thumb_path: str | None = None


class SiteIdentityUpdate(_SiteConfigValue):
    page_design: Literal["classic", "picture_first"] | None = None
    look: Literal["picture_first", "own"] | None = None

    @field_validator("look")
    @classmethod
    def reject_null_look(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("look cannot be null")
        return value
    tagline: str | None = None

    _normalize_tagline = field_validator("tagline")(SiteIdentity.normalize_tagline.__func__)

    @field_validator("page_design")
    @classmethod
    def reject_null_page_design(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("page_design cannot be null")
        return "picture_first"

    site_name: str | None = None
    logo_media_key: str | None = None
    logo_alt_text: str | None = None

    @field_validator("site_name")
    @classmethod
    def reject_null_site_name(cls, value: str | None) -> str:
        # None as a default means "not sent"; an explicit null would be stored
        # and then fail SiteIdentity on every read, so reject it here.
        if value is None:
            raise ValueError("site_name cannot be null; omit it to keep the current name")
        return value


class SiteThemeFonts(_SiteConfigValue):
    primary: str | None = None
    brand: str | None = None
    nav: str | None = None
    # Headings; without it they use the primary (body) font.
    heading: str | None = None


class SiteThemePageColors(_SiteConfigValue):
    bg: str | None = None
    panel: str | None = None
    text: str | None = None
    text_muted: str | None = None
    border: str | None = None


class SiteThemeHeaderColors(_SiteConfigValue):
    bg: str | None = None
    text: str | None = None
    border: str | None = None
    # The line that slides under the menu tabs; None: the menu's own word color.
    accent: str | None = None


class SiteThemeFooterColors(_SiteConfigValue):
    bg: str | None = None
    text: str | None = None
    border: str | None = None


class SiteThemeButtonColors(_SiteConfigValue):
    bg: str | None = None
    bg_hover: str | None = None
    text: str | None = None
    text_hover: str | None = None


# Where a palette came from. "site_colors" means none is stored: it is read from the
# page, button and footer colors, and sending it clears a stored palette. "old_site"
# means an import read it from the business's old website.
PaletteSource = Literal["site_colors", "human", "ready", "orion", "old_site"]
# The seven named colors, in the order the admin shows them (palette-plan.md).
PALETTE_COLOR_KEYS = ("background", "surface", "text", "soft_text", "brand", "accent", "dark")


class SiteThemePalette(_SiteConfigValue):
    """The site's seven named colors. The backend checks each stored palette for
    readable contrast (services/site_config/palette/)."""
    background: str | None = None
    surface: str | None = None
    text: str | None = None
    soft_text: str | None = None
    brand: str | None = None
    accent: str | None = None
    dark: str | None = None
    source: PaletteSource | None = None
    # The ready palette it started from, when source is "ready".
    ready_key: str | None = None


class SitePaletteWorkedOut(BaseModel):
    """Read-only colors worked out from the seven, never stored or typed by hand."""
    brand_hover: str
    accent_hover: str
    # Words on Brand, Accent and Dark: whichever reads better.
    on_brand: str
    on_accent: str
    on_dark: str
    border: str
    soft_tint: str


class SiteThemePaletteRead(SiteThemePalette):
    # Missing when a color is not a hex code it can be worked out from.
    worked_out: SitePaletteWorkedOut | None = None


class ReadyPaletteRead(BaseModel):
    """A hand-made palette an owner can start from (GET /admin/v1/site-config/palettes)."""
    key: str
    name: str
    mode: Literal["light", "dark"]
    palette: SiteThemePaletteRead


class SiteThemeColors(_SiteConfigValue):
    page: SiteThemePageColors | None = None
    header: SiteThemeHeaderColors | None = None
    footer: SiteThemeFooterColors | None = None
    button: SiteThemeButtonColors | None = None
    palette: SiteThemePalette | None = None


class SiteThemeColorsRead(SiteThemeColors):
    # Always present on a read: the stored palette, or one read from the site's colors.
    palette: SiteThemePaletteRead | None = None


class SiteThemeLayout(_SiteConfigValue):
    container_width: str | None = None
    content_width: str | None = None


class SiteThemeRadius(_SiteConfigValue):
    card: str | None = None
    button: str | None = None
    input: str | None = None


ThemeTextSize = Literal["smaller", "standard", "larger"]
ThemeContrast = Literal["subtle", "balanced", "dramatic"]
ThemeSpacing = Literal["compact", "comfortable", "airy"]
# How much the site moves: nothing, a gentle settle, or a livelier rhythm (design-architecture.md, layer 3).
ThemeMotion = Literal["none", "subtle", "lively"]
# How pieces sit in their frames: "whole" never crops (art), "filled" fills the
# frame and may crop the edges (jewelry, products).
ThemePictures = Literal["whole", "filled"]
# Every choice of each scale field, for reading stored values safely.
THEME_SCALE_CHOICES: dict[str, tuple[str, ...]] = {
    "text_size": get_args(ThemeTextSize),
    "contrast": get_args(ThemeContrast),
    "spacing": get_args(ThemeSpacing),
    "motion": get_args(ThemeMotion),
    "pictures": get_args(ThemePictures),
}


class SiteThemeScale(_SiteConfigValue):
    """Plain choices the site's text sizes, spacing, motion and picture frames are worked out from."""
    # Body text size: the base every other size is measured from.
    text_size: ThemeTextSize | None = None
    # How much bigger each heading level is than the one below it.
    contrast: ThemeContrast | None = None
    # How much room between things.
    spacing: ThemeSpacing | None = None
    # How much things move as visitors scroll and point.
    motion: ThemeMotion | None = None
    # Whether a piece shows whole in its frame or fills it.
    pictures: ThemePictures | None = None


class SiteTheme(_SiteConfigValue):
    story_words_colors: list[str] | None = Field(default=None, exclude_if=lambda value: value is None)
    _check_story_colors = field_validator("story_words_colors", mode="before")(story_color_list)

    preset_key: str | None = None
    fonts: SiteThemeFonts | None = None
    colors: SiteThemeColors | None = None
    layout: SiteThemeLayout | None = None
    radius: SiteThemeRadius | None = None
    scale: SiteThemeScale | None = None


class SiteThemeRead(SiteTheme):
    colors: SiteThemeColorsRead | None = None


class SiteSeoDefaults(_SiteConfigValue):
    title: str | None = None
    description: str | None = None


class SiteConfigReplace(_SiteConfigValue):
    """PUT body: the whole site config. Omitted theme values get the defaults."""

    identity: SiteIdentity = Field(default_factory=SiteIdentity)
    theme: SiteTheme = Field(default_factory=SiteTheme)
    seo_defaults: SiteSeoDefaults = Field(default_factory=SiteSeoDefaults)


class SiteConfigUpdate(_SiteConfigValue):
    """PATCH body: only the fields sent change; nested objects are merged."""

    identity: SiteIdentityUpdate | None = None
    theme: SiteTheme | None = None
    seo_defaults: SiteSeoDefaults | None = None


class SiteConfigRead(BaseModel):
    id: int
    identity: SiteIdentityRead
    theme: SiteThemeRead
    seo_defaults: SiteSeoDefaults
    updated_at: datetime


STYLE_GUIDE_MAX_LENGTH = 2000


class StyleGuideUpdate(BaseModel):
    """Body for PUT /admin/v1/site-config/style-guide."""
    model_config = ConfigDict(extra="forbid")

    style_guide: str = Field(..., max_length=STYLE_GUIDE_MAX_LENGTH)


class StyleGuideRead(BaseModel):
    style_guide: str = ""


class StyleGuideData(BaseModel):
    style_guide: StyleGuideRead
