from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class ContentMediaUploadResponse(BaseModel):
    id: int
    file_key: str
    section: str
    asset_type: str | None = None
    title: str
    description: str
    webp_path: str
    thumb_path: str
    slug: str
    canonical_path: str
    is_published: bool


class ContentMediaListItem(BaseModel):
    id: int
    file_key: str
    section: str
    asset_type: str | None = None
    title: str
    description: str
    webp_path: str
    thumb_path: str
    slug: str
    canonical_path: str
    is_published: bool
    created_at: datetime
