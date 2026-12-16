from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, StrictBool, field_validator

from app.schemas.page_templates import PageTemplateInput


class CmsPageBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    path: str = Field(..., min_length=1, max_length=255)
    template: PageTemplateInput

    published: bool = False

    show_in_nav: bool = False
    show_children_as_dropdown: StrictBool = True
    nav_label: str | None = Field(None, max_length=255)
    nav_order: int | None = None
    # Another page of the same site this one sits under in the menu; None is top level.
    nav_parent_id: int | None = None

    seo_title: str | None = Field(None, max_length=70)
    seo_description: str | None = Field(None, max_length=180)

    # Template-owned JSON, always an object. Missing or {} means "use the
    # template's default content". The service validates it against the
    # template's content model (app/schemas/page_content).
    content: dict[str, Any] = Field(default_factory=dict)


class CmsPageCreate(CmsPageBase):
    # Request body: an unknown or misspelled field is a 422, never silently dropped.
    model_config = ConfigDict(extra="forbid")


class CmsPageUpdate(BaseModel):
    # Request body: an unknown or misspelled field is a 422, never silently dropped.
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=1, max_length=255)
    path: str | None = Field(default=None, min_length=1, max_length=255)
    template: PageTemplateInput | None = None

    published: bool | None = None

    show_in_nav: bool | None = None
    show_children_as_dropdown: StrictBool = True  # exclude_unset on PATCH preserves omitted values
    nav_label: str | None = Field(default=None, max_length=255)
    nav_order: int | None = None
    # null moves the page back to the top level of the menu; omitted keeps it.
    nav_parent_id: int | None = None

    seo_title: str | None = Field(default=None, max_length=70)
    seo_description: str | None = Field(default=None, max_length=180)
    # Transient acknowledgement, never stored as page content.
    seo_checked: bool = False

    # null or {} resets to the template's default content; omitted keeps it.
    content: dict[str, Any] | None = None

    @field_validator("title", "path", "template", "published", "show_in_nav")
    @classmethod
    def reject_null_required_fields(cls, value: str | bool | None) -> str | bool:
        # None as a default means "not sent"; these columns cannot be cleared,
        # so an explicit null must fail validation instead of reaching the database.
        if value is None:
            raise ValueError("cannot be null; omit the field to keep the current value")
        return value


class CmsPageRead(BaseModel):
    """A stored page as the API returns it.

    Kept separate from CmsPageBase so input limits (title length, SEO title
    length) never reject a row that is already stored; one such row would
    otherwise turn every page list into a 500.
    """

    title: str
    path: str
    template: str

    published: bool

    show_in_nav: bool
    show_children_as_dropdown: bool = True
    nav_label: str | None = None
    nav_order: int | None = None
    nav_parent_id: int | None = None

    seo_title: str | None = None
    seo_description: str | None = None

    content: dict[str, Any] = Field(default_factory=dict)

    id: int
    created_at: datetime
    updated_at: datetime


class CmsPageAdminRead(CmsPageRead):
    """Private list/detail projection; never use for visitor or export content."""

    seo_unchecked: bool = False


class PagePreviewRequest(BaseModel):
    """Content to see a page with, before saving it."""
    model_config = ConfigDict(extra="forbid")

    content: dict[str, Any]
