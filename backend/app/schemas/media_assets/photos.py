from __future__ import annotations

from pydantic import BaseModel, Field


class PhotoImageItem(BaseModel):
    id: str | None = None
    file: str
    webp: str
    thumb: str | None = None

    title: str | None = None
    description: str | None = None
    price: str | None = None
    category: str | None = None
    section: str | None = None

    tags: list[str] = Field(default_factory=list)
    materials: list[str] = Field(default_factory=list)

    is_published: bool = True
    is_featured: bool = False
    url_locked: bool = True

    slug: str | None = None
    canonical_path: str | None = None
    updated_at: str | None = None


class PhotoImageUpdatePayload(BaseModel):
    title: str | None = None
    description: str | None = None
    price: str | None = None
    category: str | None = None
    section: str | None = None

    tags: list[str] | str | None = None
    materials: list[str] | str | None = None

    is_published: bool | str | int | None = None
    is_featured: bool | str | int | None = None
    url_locked: bool | str | int | None = None


class PhotoImageDeleteResponse(BaseModel):
    file: str
    deleted: list[str]
    soft_deleted: bool = True
    canonical_path: str | None = None
