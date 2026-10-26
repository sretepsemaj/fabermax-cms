from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator


class CmsPageBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    path: str = Field(..., min_length=1, max_length=255)
    template: str = Field(..., min_length=1, max_length=100)

    published: bool = False

    show_in_nav: bool = False
    nav_label: str | None = Field(None, max_length=255)
    nav_order: int | None = None

    seo_title: str | None = Field(None, max_length=70)
    seo_description: str | None = Field(None, max_length=180)

    # Template-owned JSON.
    # Always an object at the top level.
    content: dict[str, Any] = Field(default_factory=dict)


class CmsPageCreate(CmsPageBase):
    pass


class CmsPageUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    path: str | None = Field(default=None, min_length=1, max_length=255)
    template: str | None = Field(default=None, min_length=1, max_length=100)

    published: bool | None = None

    show_in_nav: bool | None = None
    nav_label: str | None = Field(default=None, max_length=255)
    nav_order: int | None = None

    seo_title: str | None = Field(default=None, max_length=70)
    seo_description: str | None = Field(default=None, max_length=180)

    content: dict[str, Any] | None = None

    @field_validator("title", "path", "template", "published", "show_in_nav")
    @classmethod
    def reject_null_required_fields(cls, value: str | bool | None) -> str | bool:
        # None as a default means "not sent"; these columns cannot be cleared,
        # so an explicit null must fail validation instead of reaching the database.
        if value is None:
            raise ValueError("cannot be null; omit the field to keep the current value")
        return value


class CmsPageRead(CmsPageBase):
    id: int
    created_at: datetime
    updated_at: datetime
