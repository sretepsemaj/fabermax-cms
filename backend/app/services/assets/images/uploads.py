from __future__ import annotations

import json
import uuid
from typing import Any

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.config import IMAGE_THUMB_WIDTH, MAX_UPLOAD_SIZE_MB, MEDIA_URL_PREFIX, ALLOWED_IMAGE_FILE_TYPES
from app.models import Asset
from app.services.assets._paths import ensure_unique_slug_db
from app.services.assets._policies import enforce_featured_limit_db
from app.services.assets._serializers import row_to_asset_item
from app.services.assets._storage import get_asset_media_dirs
from app.services.assets._strings import slugify, split_csv 
from app.services.assets.images._processing import open_uploaded_image, save_webp


FILE_DIR, THUMB_DIR = get_asset_media_dirs("images")


def new_file_base(title: str | None) -> str:
    safe_title = slugify(title or "asset")
    return f"{safe_title}-{uuid.uuid4().hex}"


def normalize_status(value: object) -> str:
    status = str(value or "draft").strip().lower()
    if status not in {"draft", "published", "archived"}:
        raise HTTPException(400, "Invalid asset status")
    return status


def process_upload_db(
    db: Session,
    *,
    content_type: str | None,
    raw: bytes,
    collection: str | None,
    title: str | None,
    description: str | None,
    price: str | None,
    category: str | None,
    tags: str | None,
    materials: str | None,
    status: str = "draft",
    is_featured: bool = False,
    asset_role: str = "gallery_image",
) -> dict[str, Any]:
    if content_type not in ALLOWED_IMAGE_FILE_TYPES:
        raise HTTPException(400, "Only JPEG, PNG, and WEBP images are supported")

    max_upload_bytes = MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(raw) > max_upload_bytes:
        raise HTTPException(400, f"Max upload size is {MAX_UPLOAD_SIZE_MB}MB")

    img = open_uploaded_image(raw)

    file_base = new_file_base(title)

    normalized_collection = slugify(collection or "general")
    normalized_category = slugify(category or "general")

    slug = ensure_unique_slug_db(
        db,
        normalized_collection,
        normalized_category,
        title or file_base,
    )

    file_path = FILE_DIR / f"{file_base}.webp"
    thumb_path = THUMB_DIR / f"{file_base}.webp"

    save_webp(img, file_path)
    save_webp(img, thumb_path, max_w=IMAGE_THUMB_WIDTH)

    normalized_status = normalize_status(status)
    normalized_is_featured = bool(is_featured)

    if normalized_status != "published":
        normalized_is_featured = False

    enforce_featured_limit_db(db, making_featured=normalized_is_featured)

    row = Asset(
        file_key=file_base,
        asset_type="image",
        asset_role=asset_role or "gallery_image",
        status=normalized_status,
        is_featured=normalized_is_featured,
        file_path=f"{MEDIA_URL_PREFIX}/assets/images/webp/{file_path.name}",
        thumb_path=f"{MEDIA_URL_PREFIX}/assets/images/thumbs/{thumb_path.name}",
        collection=normalized_collection,
        category=normalized_category,
        slug=slug,
        title=str(title or ""),
        description=str(description or ""),
        price=None if price is None else str(price).strip() or None,
        tags_json=json.dumps(split_csv(tags), ensure_ascii=False),
        materials_json=json.dumps(split_csv(materials), ensure_ascii=False),
    )

    db.add(row)
    db.commit()
    db.refresh(row)

    return row_to_asset_item(row)
