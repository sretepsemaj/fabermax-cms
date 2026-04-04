from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class SiteThemeColors(BaseModel):
    bg: str | None = None
    panel: str | None = None
    text: str | None = None
    text_muted: str | None = Field(default=None, alias="textMuted")
    border: str | None = None
    border_soft: str | None = Field(default=None, alias="borderSoft")
    button_bg: str | None = Field(default=None, alias="buttonBg")
    button_bg_hover: str | None = Field(default=None, alias="buttonBgHover")
    button_text: str | None = Field(default=None, alias="buttonText")
    button_text_hover: str | None = Field(default=None, alias="buttonTextHover")

    class Config:
        allow_population_by_field_name = True


class SiteThemeLayout(BaseModel):
    container_width: str | None = Field(default=None, alias="containerWidth")
    content_width: str | None = Field(default=None, alias="contentWidth")

    class Config:
        allow_population_by_field_name = True


class SiteThemeRadius(BaseModel):
    card: str | None = None
    button: str | None = None

    class Config:
        allow_population_by_field_name = True


class SiteTheme(BaseModel):
    colors: SiteThemeColors | None = None
    layout: SiteThemeLayout | None = None
    radius: SiteThemeRadius | None = None

    class Config:
        allow_population_by_field_name = True


class SiteSettingsBase(BaseModel):
    site_name: str
    logo_path: str | None = None
    primary_font: str | None = None
    heading_font: str | None = None
    theme: SiteTheme | None = None
    default_seo_title: str | None = None
    default_seo_description: str | None = None
    footer_text: str | None = None


class SiteSettingsCreate(SiteSettingsBase):
    pass


class SiteSettingsUpdate(SiteSettingsBase):
    pass


class SiteSettingsRead(SiteSettingsBase):
    id: int
    updated_at: datetime
