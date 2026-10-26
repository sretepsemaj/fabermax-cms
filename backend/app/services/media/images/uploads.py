from __future__ import annotations

import json
import uuid
from typing import Any

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.config import ALLOWED_IMAGE_FILE_TYPES, MAX_UPLOAD_SIZE_MB
from app.models import Media
from app.services.media._normalizers import normalize_status
from app.services.media._paths import ensure_unique_slug_db
from app.services.media._policies import enforce_featured_limit_db
from app.services.media._serializers import (
    normalize_detail_display_preset,
    row_to_media_item,
)
from app.services.media._storage import get_image_media_storage_for_role
from app.services.media._strings import slugify, split_csv
from app.services.media.images._processing import open_uploaded_image
from app.services.media.images._staging import stage_webp_image


def new_file_base(
    *,
    collection: str | None,
    category: str | None,
    title: str | None,
) -> str:
    parts = [
        slugify(collection or "general"),
        slugify(category or "general"),
        slugify(title or "media"),
    ]
    return f"{'-'.join(parts)}-{uuid.uuid4().hex}"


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
    media_role: str = "media_image",
    detail_display_preset: str | None = None,
) -> dict[str, Any]:
    if content_type not in ALLOWED_IMAGE_FILE_TYPES:
        raise HTTPException(400, "Only JPEG, PNG, and WEBP images are supported")

    max_upload_bytes = MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(raw) > max_upload_bytes:
        raise HTTPException(400, f"Max upload size is {MAX_UPLOAD_SIZE_MB}MB")

    img = open_uploaded_image(raw)

    normalized_collection = slugify(collection or "general")
    normalized_category = slugify(category or "general")
    file_base = new_file_base(
        collection=normalized_collection,
        category=normalized_category,
        title=title,
    )

    slug = ensure_unique_slug_db(
        db,
        normalized_collection,
        normalized_category,
        title or file_base,
    )

    # Run every check before writing files, so a rejected upload leaves nothing on disk.
    normalized_status = normalize_status(status)
    normalized_is_featured = bool(is_featured)

    if normalized_status != "published":
        normalized_is_featured = False

    enforce_featured_limit_db(db, making_featured=normalized_is_featured)

    file_dir, thumb_dir, url_base = get_image_media_storage_for_role(media_role)
    file_path = file_dir / f"{file_base}.webp"
    thumb_path = thumb_dir / f"{file_base}-thumb.webp"

    staged = stage_webp_image(img, file_path, thumb_path)

    row = Media(
        file_key=file_base,
        media_type="image",
        media_role=media_role or "media_image",
        status=normalized_status,
        is_featured=normalized_is_featured,
        file_path=f"{url_base}/webp/{file_path.name}",
        thumb_path=f"{url_base}/thumbs/{thumb_path.name}",
        mime_type="image/webp",
        file_size=len(raw),
        width=int(img.width),
        height=int(img.height),
        collection=normalized_collection,
        category=normalized_category,
        slug=slug,
        title=str(title or ""),
        description=str(description or ""),
        price=None if price is None else str(price).strip() or None,
        metadata_json=json.dumps({
            "detail_display_preset": normalize_detail_display_preset(detail_display_preset),
        }, ensure_ascii=False),
        tags_json=json.dumps(split_csv(tags), ensure_ascii=False),
        materials_json=json.dumps(split_csv(materials), ensure_ascii=False),
    )

    db.add(row)
    try:
        db.commit()
    except Exception:
        db.rollback()
        staged.discard()
        raise
    staged.finalize()
    db.refresh(row)

    return row_to_media_item(row)
