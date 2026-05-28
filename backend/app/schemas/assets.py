from __future__ import annotations

from pydantic import BaseModel, Field


class AssetItem(BaseModel):
    id: str | None = None
    file_key: str

    asset_type: str = "image"
    asset_role: str = "inventory_image"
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


class AssetLabelItem(BaseModel):
    value: str
    label: str
    count: int
    collection: str | None = None


class AssetLabels(BaseModel):
    roles: list[AssetLabelItem] = Field(default_factory=list)
    collections: list[AssetLabelItem] = Field(default_factory=list)
    categories: list[AssetLabelItem] = Field(default_factory=list)
