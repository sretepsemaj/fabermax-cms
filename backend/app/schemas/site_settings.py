from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel


class SiteSettingsBase(BaseModel):
    site_name: str
    logo_path: str | None = None
    primary_font: str | None = None
    heading_font: str | None = None
    theme: dict[str, Any] | list[Any] | None = None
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
