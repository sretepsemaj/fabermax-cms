from __future__ import annotations

from pydantic import BaseModel, Field


class MediaRead(BaseModel):
    id: str | None = None
    file_key: str

    media_type: str = "image"
    media_role: str = "media_image"
    status: str = "draft"
    is_featured: bool = False

    file_path: str
    thumb_path: str | None = None
    mime_type: str | None = None
    file_size: int | None = None
    width: int | None = None
    height: int | None = None

    title: str | None = None
    description: str | None = None
    price: str | None = None
    detail_display_preset: str = "square"

    collection: str | None = None
    category: str | None = None
    slug: str | None = None
    sort_order: int | None = None

    tags: list[str] = Field(default_factory=list)
    materials: list[str] = Field(default_factory=list)

    is_deleted: bool = False
    deleted_at: str | None = None
    updated_at: str | None = None


class MediaLabelRead(BaseModel):
    value: str
    label: str
    count: int
    collection: str | None = None


class MediaLabelsRead(BaseModel):
    roles: list[MediaLabelRead] = Field(default_factory=list)
    collections: list[MediaLabelRead] = Field(default_factory=list)
    categories: list[MediaLabelRead] = Field(default_factory=list)
