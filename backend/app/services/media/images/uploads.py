from __future__ import annotations

import uuid
from typing import Any

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.config import ALLOWED_IMAGE_FILE_TYPES, MAX_UPLOAD_SIZE_MB
from app.models import Media
from app.schemas.media import MediaUploadFields
from app.services.media._paths import ensure_unique_slug_db
from app.services.media._policies import enforce_featured_limit_db
from app.services.media._serializers import row_to_media_read
from app.services.media._storage import get_image_media_storage_for_role
from app.services.media._strings import slugify, split_csv
from app.services.media.images._processing import open_uploaded_image
from app.services.media.images._staging import stage_webp_image
from app.services.sites.context import active_site, active_site_id


def new_file_base(
    *,
    collection: str | None,
    category: str | None,
    title: str | None,
) -> str:
    parts = [part for part in (collection, category) if part]
    parts.append(slugify(title or "media"))
    return f"{'-'.join(parts)}-{uuid.uuid4().hex}"


def process_upload_db(
    db: Session,
    *,
    request: MediaUploadFields,
    raw: bytes,
    content_type: str | None,
) -> dict[str, Any]:
    """Store a new image. Collection and category stay empty unless given."""
    if content_type not in ALLOWED_IMAGE_FILE_TYPES:
        raise HTTPException(400, "Only JPEG, PNG, and WEBP images are supported")

    max_upload_bytes = MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(raw) > max_upload_bytes:
        raise HTTPException(413, f"Max upload size is {MAX_UPLOAD_SIZE_MB}MB")

    img = open_uploaded_image(raw)

    file_base = new_file_base(
        collection=request.collection,
        category=request.category,
        title=request.title,
    )

    slug = ensure_unique_slug_db(
        db,
        request.collection,
        request.category,
        request.title or file_base,
    )

    # Run every check before writing files, so a rejected upload leaves nothing on disk.
    is_featured = request.is_featured and request.status == "published"
    enforce_featured_limit_db(db, making_featured=is_featured)

    file_dir, thumb_dir, url_base = get_image_media_storage_for_role(active_site(db).public_id, request.media_role)
    file_path = file_dir / f"{file_base}.webp"
    thumb_path = thumb_dir / f"{file_base}-thumb.webp"

    staged = stage_webp_image(img, file_path, thumb_path)

    row = Media(
        site_id=active_site_id(db),
        file_key=file_base,
        media_type=request.media_type,
        media_role=request.media_role,
        status=request.status,
        is_featured=is_featured,
        file_path=f"{url_base}/webp/{file_path.name}",
        thumb_path=f"{url_base}/thumbs/{thumb_path.name}",
        mime_type="image/webp",
        file_size=len(raw),
        width=int(img.width),
        height=int(img.height),
        collection=request.collection,
        category=request.category,
        slug=slug,
        title=request.title,
        description=request.description,
        alt_text=request.alt_text,
        price=request.price,
        size=request.size,
        detail_display_preset=request.detail_display_preset,
        sort_order=request.sort_order,
        tags_json=split_csv(request.tags),
        materials_json=split_csv(request.materials),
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

    return row_to_media_read(row)
