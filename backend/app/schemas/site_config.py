from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SiteIdentity(BaseModel):
    site_name: str = "My Site"
    logo_path: str | None = None
    logo_media_key: str | None = None
    logo_thumb_path: str | None = None
    logo_alt_text: str | None = None


class SiteIdentityPatch(BaseModel):
    site_name: str | None = None
    logo_path: str | None = None
    logo_media_key: str | None = None
    logo_thumb_path: str | None = None
    logo_alt_text: str | None = None

    @field_validator("site_name")
    @classmethod
    def reject_null_site_name(cls, value: str | None) -> str:
        # None as a default means "not sent"; an explicit null would be stored
        # and then fail SiteIdentity on every read, so reject it here.
        if value is None:
            raise ValueError("site_name cannot be null; omit it to keep the current name")
        return value


class SiteBrand(BaseModel):
    site_name_font: str | None = Field(
        default=None,
        deprecated=True,
        description="Compatibility-only mirror of theme.fonts.brand. New code should read and write theme.fonts.brand.",
    )


class SiteBrandPatch(BaseModel):
    site_name_font: str | None = Field(
        default=None,
        deprecated=True,
        description="Compatibility-only mirror of theme.fonts.brand. New code should read and write theme.fonts.brand.",
    )


class SiteThemeFonts(BaseModel):
    primary: str | None = None
    brand: str | None = None
    nav: str | None = None


class SiteThemeFontsPatch(SiteThemeFonts):
    pass


class SiteThemePageColors(BaseModel):
    bg: str | None = None
    panel: str | None = None
    text: str | None = None
    text_muted: str | None = None
    border: str | None = None


class SiteThemePageColorsPatch(SiteThemePageColors):
    pass


class SiteThemeHeaderColors(BaseModel):
    bg: str | None = None
    text: str | None = None
    border: str | None = None


class SiteThemeHeaderColorsPatch(SiteThemeHeaderColors):
    pass


class SiteThemeFooterColors(BaseModel):
    bg: str | None = None
    text: str | None = None
    border: str | None = None


class SiteThemeFooterColorsPatch(SiteThemeFooterColors):
    pass


class SiteThemeButtonColors(BaseModel):
    bg: str | None = None
    bg_hover: str | None = None
    text: str | None = None
    text_hover: str | None = None


class SiteThemeButtonColorsPatch(SiteThemeButtonColors):
    pass


class SiteThemeColors(BaseModel):
    page: SiteThemePageColors | None = None
    header: SiteThemeHeaderColors | None = None
    footer: SiteThemeFooterColors | None = None
    button: SiteThemeButtonColors | None = None

    # Compatibility-only flat theme color fields kept during the migration
    # from the old single-surface theme contract to the canonical nested
    # page/header/footer/button token shape above.
    bg: str | None = Field(
        default=None,
        deprecated=True,
        description="Compatibility-only mirror of theme.colors.page.bg.",
    )
    panel: str | None = Field(
        default=None,
        deprecated=True,
        description="Compatibility-only mirror of theme.colors.page.panel.",
    )
    text: str | None = Field(
        default=None,
        deprecated=True,
        description="Compatibility-only mirror of theme.colors.page.text.",
    )
    text_muted: str | None = Field(
        default=None,
        deprecated=True,
        description="Compatibility-only mirror of theme.colors.page.text_muted.",
    )
    border: str | None = Field(
        default=None,
        deprecated=True,
        description="Compatibility-only mirror of theme.colors.page.border.",
    )
    border_soft: str | None = Field(
        default=None,
        deprecated=True,
        description="Compatibility-only fallback derived from header/footer/page borders.",
    )
    button_bg: str | None = Field(
        default=None,
        deprecated=True,
        description="Compatibility-only mirror of theme.colors.button.bg.",
    )
    button_bg_hover: str | None = Field(
        default=None,
        deprecated=True,
        description="Compatibility-only mirror of theme.colors.button.bg_hover.",
    )
    button_text: str | None = Field(
        default=None,
        deprecated=True,
        description="Compatibility-only mirror of theme.colors.button.text.",
    )
    button_text_hover: str | None = Field(
        default=None,
        deprecated=True,
        description="Compatibility-only mirror of theme.colors.button.text_hover.",
    )


class SiteThemeColorsPatch(SiteThemeColors):
    pass


class SiteThemeLayout(BaseModel):
    container_width: str | None = None
    content_width: str | None = None


class SiteThemeLayoutPatch(SiteThemeLayout):
    pass


class SiteThemeRadius(BaseModel):
    card: str | None = None
    button: str | None = None
    input: str | None = None


class SiteThemeRadiusPatch(SiteThemeRadius):
    pass


class SiteTheme(BaseModel):
    preset_key: str | None = None
    fonts: SiteThemeFonts | None = None

    primary_font: str | None = Field(
        default=None,
        deprecated=True,
        description="Compatibility-only mirror of theme.fonts.primary.",
    )
    colors: SiteThemeColors | None = None
    layout: SiteThemeLayout | None = None
    radius: SiteThemeRadius | None = None


class SiteThemePatch(BaseModel):
    preset_key: str | None = None
    fonts: SiteThemeFontsPatch | None = None

    primary_font: str | None = Field(
        default=None,
        deprecated=True,
        description="Compatibility-only mirror of theme.fonts.primary.",
    )
    colors: SiteThemeColorsPatch | None = None
    layout: SiteThemeLayoutPatch | None = None
    radius: SiteThemeRadiusPatch | None = None


class SiteSeoDefaults(BaseModel):
    title: str | None = None
    description: str | None = None


class SiteSeoDefaultsPatch(BaseModel):
    title: str | None = None
    description: str | None = None


class SiteConfigBase(BaseModel):
    identity: SiteIdentity = Field(default_factory=SiteIdentity)
    brand: SiteBrand = Field(default_factory=SiteBrand)
    theme: SiteTheme = Field(default_factory=SiteTheme)
    seo_defaults: SiteSeoDefaults = Field(default_factory=SiteSeoDefaults)


class SiteConfigUpdate(SiteConfigBase):
    # Request body: an unknown or misspelled field is a 422, never silently dropped.
    model_config = ConfigDict(extra="forbid")


class SiteConfigPatch(BaseModel):
    # Request body: an unknown or misspelled field is a 422, never silently dropped.
    model_config = ConfigDict(extra="forbid")

    identity: SiteIdentityPatch | None = None
    brand: SiteBrandPatch | None = None
    theme: SiteThemePatch | None = None
    seo_defaults: SiteSeoDefaultsPatch | None = None


class SiteConfigRead(SiteConfigBase):
    id: int
    updated_at: datetime
