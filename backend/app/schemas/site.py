from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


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


class SiteThemeLayout(BaseModel):
    container_width: str | None = None
    content_width: str | None = None


class SiteThemeRadius(BaseModel):
    card: str | None = None
    button: str | None = None
    input: str | None = None


class SiteTheme(BaseModel):
    colors: SiteThemeColors | None = None
    layout: SiteThemeLayout | None = None
    radius: SiteThemeRadius | None = None


class SiteSettingsBase(BaseModel):
    site_name: str
    site_name_font: str | None = None
    logo_path: str | None = None
    primary_font: str | None = None
    theme: SiteTheme | None = None
    default_seo_title: str | None = None
    default_seo_description: str | None = None


class SiteSettingsCreate(SiteSettingsBase):
    pass


class SiteSettingsUpdate(SiteSettingsBase):
    pass


class SiteSettingsPatch(BaseModel):
    site_name: str | None = None
    site_name_font: str | None = None
    logo_path: str | None = None
    primary_font: str | None = None
    theme: SiteTheme | None = None
    default_seo_title: str | None = None
    default_seo_description: str | None = None


class SiteSettingsRead(SiteSettingsBase):
    id: int
    updated_at: datetime
