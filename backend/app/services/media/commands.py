from __future__ import annotations

from typing import Any

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import ALLOWED_IMAGE_FILE_TYPES, MAX_UPLOAD_SIZE_MB
from app.models import Media
from app.schemas.media import MediaUpdate
from app.services.media._paths import ensure_unique_slug_db, normalize_file_key
from app.services.media._policies import enforce_featured_limit_db
from app.services.media._serializers import row_to_media_read
from app.services.media._storage import (
    delete_media_file,
    get_image_media_storage_for_role,
)
from app.services.media._strings import split_csv
from app.services.media.images._processing import open_uploaded_image
from app.services.media.images._staging import StagedImage, stage_webp_image
from app.services.media.images.sizes import delete_sizes
from app.services.sites.context import active_site, active_site_id
from app.utils.time import utc_now

# Fields copied as sent. Nullable ones are cleared by an empty form value.
_TEXT_FIELDS = ("title", "description", "alt_text", "detail_display_preset", "media_role")
_NULLABLE_FIELDS = ("price", "size", "collection", "category")


def save_admin_media_db(
    db: Session,
    file_key: str,
    *,
    update: MediaUpdate,
    raw: bytes | None,
    content_type: str | None,
) -> dict[str, Any]:
    """Apply the fields present in `update`; fields left out keep their value."""
    key = normalize_file_key(file_key)

    row = db.execute(select(Media).where(Media.site_id == active_site_id(db), Media.file_key == key)).scalar_one_or_none()
    # Deleted media has no files on disk; treat it as missing, like get and delete do.
    if row is None or row.is_deleted:
        raise HTTPException(404, "Media not found")

    changes = update.model_dump(exclude_unset=True, exclude={"file"})

    replacing_file = raw is not None or content_type is not None

    # --- IMAGE REPLACEMENT: validate now; files are written only after every check ---
    img = None
    if replacing_file:
        if content_type not in ALLOWED_IMAGE_FILE_TYPES:
            raise HTTPException(400, "Only JPEG, PNG, WEBP supported")

        if raw is None or len(raw) == 0:
            raise HTTPException(400, "Missing image")

        max_bytes = MAX_UPLOAD_SIZE_MB * 1024 * 1024
        if len(raw) > max_bytes:
            raise HTTPException(413, f"Max upload size is {MAX_UPLOAD_SIZE_MB}MB")

        img = open_uploaded_image(raw)

    status = changes.get("status") or row.status
    is_featured = row.is_featured if changes.get("is_featured") is None else changes["is_featured"]
    if status != "published":
        is_featured = False

    enforce_featured_limit_db(db, making_featured=is_featured, exclude_file_key=key)

    # --- APPLY ---
    old_slug_inputs = (row.title, row.collection, row.category)

    row.status = status
    row.is_featured = is_featured
    for field in _TEXT_FIELDS:
        if changes.get(field) is not None:
            setattr(row, field, changes[field])
    for field in _NULLABLE_FIELDS:
        if field in changes:
            setattr(row, field, changes[field])
    if changes.get("sort_order") is not None:
        row.sort_order = changes["sort_order"]
    if changes.get("tags") is not None:
        row.tags_json = split_csv(changes["tags"])
    if changes.get("materials") is not None:
        row.materials_json = split_csv(changes["materials"])

    # The slug is part of the public URL, so only rebuild it when its inputs change.
    if row.title and (row.title, row.collection, row.category) != old_slug_inputs:
        row.slug = ensure_unique_slug_db(
            db, row.collection, row.category, row.title, exclude_id=row.id
        )

    staged: StagedImage | None = None
    previous_file_path = row.file_path
    previous_thumb_path = row.thumb_path
    if img is not None and raw is not None:
        file_dir, thumb_dir, url_base = get_image_media_storage_for_role(active_site(db).public_id, row.media_role)
        staged = stage_webp_image(img, file_dir / f"{key}.webp", thumb_dir / f"{key}-thumb.webp")

        row.file_path = f"{url_base}/webp/{key}.webp"
        row.thumb_path = f"{url_base}/thumbs/{key}-thumb.webp"
        row.mime_type = "image/webp"
        row.file_size = len(raw)
        row.width = int(img.width)
        row.height = int(img.height)

    row.updated_at = utc_now()

    try:
        db.commit()
    except Exception:
        db.rollback()
        if staged is not None:
            staged.discard()
        raise

    if staged is not None:
        staged.finalize()
        if previous_file_path and previous_file_path != row.file_path:
            delete_media_file(previous_file_path)
            delete_sizes(previous_file_path)
        if previous_thumb_path and previous_thumb_path != row.thumb_path:
            delete_media_file(previous_thumb_path)

    db.refresh(row)

    return row_to_media_read(row)


def delete_admin_media_db(db: Session, file_key: str) -> dict:
    key = normalize_file_key(file_key)

    row = db.execute(select(Media).where(Media.site_id == active_site_id(db), Media.file_key == key)).scalar_one_or_none()

    if row is None or row.is_deleted:
        raise HTTPException(status_code=404, detail="Media not found")

    delete_media_file(row.file_path)
    delete_media_file(row.thumb_path)
    delete_sizes(row.file_path)

    # Soft delete only: the editorial status and featured flag stay as they
    # were, so a restore would bring the item back unchanged. Every public and
    # admin query already excludes deleted items.
    row.is_deleted = True
    row.deleted_at = utc_now()
    row.updated_at = utc_now()

    db.commit()

    return {
        "file_key": key,
        "deleted": True,
        "soft_deleted": True,
        "media": row_to_media_read(row),
    }
