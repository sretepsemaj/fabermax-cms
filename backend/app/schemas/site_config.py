from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class SiteIdentity(BaseModel):
    site_name: str = "My Site"
    logo_path: str | None = None
    logo_alt_text: str | None = None


class SiteIdentityPatch(BaseModel):
    site_name: str | None = None
    logo_path: str | None = None
    logo_alt_text: str | None = None


class SiteBrand(BaseModel):
    site_name_font: str | None = None


class SiteBrandPatch(BaseModel):
    site_name_font: str | None = None


class SiteThemeColors(BaseModel):
    bg: str | None = None
    panel: str | None = None
    text: str | None = None
    text_muted: str | None = None
    border: str | None = None
    border_soft: str | None = None
    button_bg: str | None = None
    button_bg_hover: str | None = None
    button_text: str | None = None
    button_text_hover: str | None = None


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
    primary_font: str | None = None
    colors: SiteThemeColors | None = None
    layout: SiteThemeLayout | None = None
    radius: SiteThemeRadius | None = None


class SiteThemePatch(BaseModel):
    preset_key: str | None = None
    primary_font: str | None = None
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
    pass


class SiteConfigPatch(BaseModel):
    identity: SiteIdentityPatch | None = None
    brand: SiteBrandPatch | None = None
    theme: SiteThemePatch | None = None
    seo_defaults: SiteSeoDefaultsPatch | None = None


class SiteConfigRead(SiteConfigBase):
    id: int
    updated_at: datetime
