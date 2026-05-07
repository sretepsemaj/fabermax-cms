from __future__ import annotations

from pydantic import BaseModel, Field


class AssetItem(BaseModel):
    id: str | None = None
    file_key: str

    asset_type: str = "image"
    asset_role: str = "gallery_image"
    status: str = "draft"
    is_featured: bool = False

    file_path: str
    thumb_path: str | None = None

    title: str | None = None
    description: str | None = None
    price: str | None = None

    collection: str | None = None
    category: str | None = None
    slug: str | None = None
    sort_order: int | None = None

    tags: list[str] = Field(default_factory=list)
    materials: list[str] = Field(default_factory=list)

    is_deleted: bool = False
    deleted_at: str | None = None
    updated_at: str | None = None


class AssetUpdatePayload(BaseModel):
    title: str | None = None
    description: str | None = None
    price: str | None = None

    collection: str | None = None
    category: str | None = None
    asset_role: str | None = None

    tags: list[str] | str | None = None
    materials: list[str] | str | None = None

    status: str | None = None
    is_featured: bool | str | int | None = None


class AssetDeleteResponse(BaseModel):

    ok: bool = True
    file_key: str
    soft_deleted: bool = True
    asset: AssetItem | None = None


