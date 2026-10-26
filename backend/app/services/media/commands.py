from __future__ import annotations

import json

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import ALLOWED_IMAGE_FILE_TYPES, MAX_UPLOAD_SIZE_MB
from app.models import Media
from app.services.media._normalizers import (
    normalize_status,
    parse_bool_form,
    patch_slug_string,
    patch_string,
)
from app.services.media._paths import ensure_unique_slug_db, normalize_file_key
from app.services.media._policies import enforce_featured_limit_db
from app.services.media._serializers import (
    normalize_detail_display_preset,
    row_to_media_item,
)
from app.services.media._storage import (
    delete_media_file,
    get_image_media_storage_for_role,
)
from app.services.media._strings import csv_or_list
from app.services.media.images._processing import open_uploaded_image
from app.services.media.images._staging import StagedImage, stage_webp_image
from app.utils.time import utc_now


def save_admin_media_db(
    db: Session,
    file_key: str,
    *,
    payload: dict,
    raw: bytes | None,
    content_type: str | None,
) -> dict:
    key = normalize_file_key(file_key)

    row = db.execute(select(Media).where(Media.file_key == key)).scalar_one_or_none()
    # Deleted media has no files on disk; treat it as missing, like get and delete do.
    if row is None or row.is_deleted:
        raise HTTPException(404, "Media not found")

    patch = dict(payload or {})
    target_media_role = (
        patch_string(patch, "media_role", row.media_role)
        or row.media_role
        or "media_image"
    )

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

    # --- PATCH VALUES ---
    current = row_to_media_item(row)

    title = patch_string(patch, "title", current.get("title")) or ""
    description = patch_string(patch, "description", current.get("description")) or ""
    
    collection = patch_slug_string(patch, "collection", current.get("collection"))
    category = patch_slug_string(patch, "category", current.get("category"))

    media_role = (
        patch_string(patch, "media_role", current.get("media_role"))
        or "media_image"
    )

    price = patch_string(patch, "price", current.get("price"))
    if price == "":
        price = None

    metadata = {}
    try:
        parsed_metadata = json.loads(row.metadata_json or "{}")
        if isinstance(parsed_metadata, dict):
            metadata = parsed_metadata
    except (TypeError, json.JSONDecodeError):
        metadata = {}
    metadata["detail_display_preset"] = normalize_detail_display_preset(
        patch.get("detail_display_preset", current.get("detail_display_preset"))
    )

    status = normalize_status(
        patch.get("status")
        if patch.get("status") is not None
        else current.get("status") or "draft"
    )

    if "is_featured" in patch and patch.get("is_featured") is not None:
        is_featured = parse_bool_form(patch.get("is_featured"))
    else:
        is_featured = bool(current.get("is_featured", False))

    if status != "published":
        is_featured = False

    enforce_featured_limit_db(db, making_featured=is_featured, exclude_file_key=key)

    if "tags" in patch and patch.get("tags") is not None:
        tags = csv_or_list(patch.get("tags"))
    else:
        tags = csv_or_list(current.get("tags"))

    if "materials" in patch and patch.get("materials") is not None:
        materials = csv_or_list(patch.get("materials"))
    else:
        materials = csv_or_list(current.get("materials"))

    # The slug is part of the public URL, so only rebuild it when its inputs change.
    slug_inputs_changed = (title, collection, category) != (row.title, row.collection, row.category)

    # --- APPLY ---
    row.media_role = media_role
    row.status = status
    row.is_featured = is_featured

    row.title = title
    row.description = description

    row.collection = collection
    row.category = category

    if title and slug_inputs_changed:
        row.slug = ensure_unique_slug_db(
            db, collection or "", category or "", title, exclude_id=row.id
        )

    row.price = price
    row.metadata_json = json.dumps(metadata, ensure_ascii=False)
    row.tags_json = json.dumps(tags, ensure_ascii=False)
    row.materials_json = json.dumps(materials, ensure_ascii=False)

    staged: StagedImage | None = None
    previous_file_path = row.file_path
    previous_thumb_path = row.thumb_path
    if img is not None and raw is not None:
        file_dir, thumb_dir, url_base = get_image_media_storage_for_role(target_media_role)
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
        if previous_thumb_path and previous_thumb_path != row.thumb_path:
            delete_media_file(previous_thumb_path)

    db.refresh(row)

    return row_to_media_item(row)


def delete_admin_media_db(db: Session, file_key: str) -> dict:
    key = normalize_file_key(file_key)

    row = db.execute(select(Media).where(Media.file_key == key)).scalar_one_or_none()

    if row is None or row.is_deleted:
        raise HTTPException(status_code=404, detail="Media not found")

    delete_media_file(row.file_path)
    delete_media_file(row.thumb_path)

    row.status = "archived"
    row.is_featured = False
    row.is_deleted = True
    row.deleted_at = utc_now()
    row.updated_at = utc_now()

    db.commit()

    return {
        "file_key": key,
        "deleted": True,
        "soft_deleted": True,
        "media": row_to_media_item(row),
    }
