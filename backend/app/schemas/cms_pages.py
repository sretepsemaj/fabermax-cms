from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel


class CmsPageBase(BaseModel):
    title: str
    path: str
    template: str
    published: bool = False
    show_in_nav: bool = False
    nav_label: str | None = None
    nav_order: int | None = None
    seo_title: str | None = None
    seo_description: str | None = None
    content: dict[str, Any] | list[Any] | None = None


class CmsPageCreate(CmsPageBase):
    pass


class CmsPageUpdate(BaseModel):
    title: str | None = None
    path: str | None = None
    template: str | None = None
    published: bool | None = None
    show_in_nav: bool | None = None
    nav_label: str | None = None
    nav_order: int | None = None
    seo_title: str | None = None
    seo_description: str | None = None
    content: dict[str, Any] | list[Any] | None = None


class CmsPageRead(CmsPageBase):
    id: int
    created_at: datetime
    updated_at: datetime
