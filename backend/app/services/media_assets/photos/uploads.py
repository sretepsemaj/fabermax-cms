from __future__ import annotations

import json
import time
import uuid
from typing import Any

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import MediaAsset
from app.services.media_assets.images import (
    ALLOWED_CONTENT_TYPES,
    open_uploaded_image,
    save_webp,
    slugify,
    split_csv,
)
from app.services.media_assets.paths import build_canonical_path, ensure_unique_slug_db
from app.services.media_assets.storage import get_photos_media_dirs

from .policies import enforce_featured_limit_db
from .serializers import row_to_image_item

WEBP_DIR, THUMB_DIR = get_photos_media_dirs()


def new_file_base(title: str | None) -> str:
    safe_title = slugify(title or "image")
    return f"{safe_title}-{uuid.uuid4().hex}"


def process_upload_db(
    db: Session,
    *,
    content_type: str | None,
    raw: bytes,
    section: str | None,
    title: str | None,
    description: str | None,
    price: str | None,
    category: str | None,
    tags: str | None,
    materials: str | None,
    is_published: bool,
    is_featured: bool,
) -> dict[str, Any]:
    if content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(400, "Only JPEG/PNG supported")

    img = open_uploaded_image(raw)

    image_id = str(int(time.time() * 1000))
    file_base = new_file_base(title)
    section = slugify(section or "photos")
    category = slugify(category or "general")
    slug = ensure_unique_slug_db(db, section, category, title or "")
    canonical_path = build_canonical_path(section, category, slug)

    webp_path = WEBP_DIR / f"{file_base}.webp"
    thumb_path = THUMB_DIR / f"{file_base}.webp"

    save_webp(img, webp_path, max_w=2400, quality=84)
    save_webp(img, thumb_path, max_w=640, quality=76)

    is_published = bool(is_published)
    is_featured = bool(is_featured)

    if not is_published:
        is_featured = False

    if str(category or "").strip().lower() == "portrait":
        is_featured = False

    enforce_featured_limit_db(db, making_featured=is_featured)

    row = MediaAsset(
        legacy_id=image_id,
        file_key=file_base,
        asset_type=None,
        original_path=None,
        webp_path=f"/media/webp/{webp_path.name}",
        thumb_path=f"/media/thumb/{thumb_path.name}",
        section=section,
        slug=slug,
        canonical_path=canonical_path,
        url_locked=True,
        title=str(title or ""),
        description=str(description or ""),
        price=None if price is None else str(price) if str(price).strip() else None,
        category=category,
        tags_json=json.dumps(split_csv(tags), ensure_ascii=False),
        materials_json=json.dumps(split_csv(materials), ensure_ascii=False),
        is_published=is_published,
        is_featured=is_featured,
    )

    db.add(row)
    db.commit()
    db.refresh(row)

    return row_to_image_item(row)