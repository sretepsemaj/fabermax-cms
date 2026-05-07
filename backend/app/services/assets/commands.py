from __future__ import annotations

import json

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import (
    ALLOWED_IMAGE_FILE_TYPES,
    IMAGE_THUMB_WIDTH,
    MAX_UPLOAD_SIZE_MB,
    MEDIA_URL_PREFIX,
)
from app.models import Asset
from app.services.assets._paths import ensure_unique_slug_db
from app.services.assets._policies import enforce_featured_limit_db
from app.services.assets._serializers import row_to_asset_item
from app.services.assets._storage import get_asset_media_dirs
from app.services.assets._strings import slugify, split_csv
from app.services.assets.images._processing import open_uploaded_image, save_webp
from app.utils.time import utc_now


FILE_DIR, THUMB_DIR = get_asset_media_dirs("images")


def parse_bool_form(value: object) -> bool:
    if value is None:
        return False
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "on"}


def normalize_file_key(file_key: str) -> str:
    key = str(file_key or "").strip()

    if key.endswith(".json") or key.endswith(".webp"):
        key = key.rsplit(".", 1)[0]

    if "/" in key or "\\" in key:
        raise HTTPException(400, "Invalid file key")

    return key


def csv_or_list(value: object) -> list[str]:
    if value is None:
        return []

    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]

    return split_csv(str(value))


def normalize_status(value: object) -> str:
    status = str(value or "draft").strip().lower()

    if status not in {"draft", "published", "archived"}:
        raise HTTPException(400, "Invalid asset status")

    return status


def patch_string(
    patch: dict,
    key: str,
    current_value: object,
    *,
    strip: bool = True,
) -> str | None:
    """
    True patch behavior:
    - missing key keeps current value
    - explicit None keeps current value
    - empty string clears nullable field
    """
    if key not in patch or patch.get(key) is None:
        if current_value is None:
            return None
        value = str(current_value)
    else:
        value = str(patch.get(key))

    return value.strip() if strip else value


def patch_slug_string(patch: dict, key: str, current_value: object) -> str | None:
    value = patch_string(patch, key, current_value)

    if value is None:
        return None

    normalized = slugify(value)
    return normalized or None


def save_asset_db(
    db: Session,
    file_key: str,
    *,
    payload: dict,
    raw: bytes | None,
    content_type: str | None,
) -> dict:
    key = normalize_file_key(file_key)

    row = db.execute(select(Asset).where(Asset.file_key == key)).scalar_one_or_none()
    if row is None:
        raise HTTPException(404, "Asset not found")

    patch = dict(payload or {})

    replacing_file = raw is not None or content_type is not None

    # --- IMAGE REPLACEMENT ---
    if replacing_file:
        if content_type not in ALLOWED_IMAGE_FILE_TYPES:
            raise HTTPException(400, "Only JPEG, PNG, WEBP supported")

        if raw is None or len(raw) == 0:
            raise HTTPException(400, "Missing image")

        max_bytes = MAX_UPLOAD_SIZE_MB * 1024 * 1024
        if len(raw) > max_bytes:
            raise HTTPException(413, f"Max upload size is {MAX_UPLOAD_SIZE_MB}MB")

        img = open_uploaded_image(raw)

        file_path = FILE_DIR / f"{key}.webp"
        thumb_path = THUMB_DIR / f"{key}.webp"

        save_webp(img, file_path)
        save_webp(img, thumb_path, max_w=IMAGE_THUMB_WIDTH)

        row.file_path = f"{MEDIA_URL_PREFIX}/assets/images/webp/{key}.webp"
        row.thumb_path = f"{MEDIA_URL_PREFIX}/assets/images/thumbs/{key}.webp"

    # --- PATCH VALUES ---
    current = row_to_asset_item(row)

    title = patch_string(patch, "title", current.get("title")) or ""
    description = patch_string(patch, "description", current.get("description")) or ""
    
    collection = patch_slug_string(patch, "collection", current.get("collection"))
    category = patch_slug_string(patch, "category", current.get("category"))

    asset_role = (
        patch_string(patch, "asset_role", current.get("asset_role"))
        or "gallery_image"
    )

    price = patch_string(patch, "price", current.get("price"))
    if price == "":
        price = None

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

    # --- APPLY ---
    row.asset_role = asset_role
    row.status = status
    row.is_featured = is_featured

    row.title = title
    row.description = description

    row.collection = collection
    row.category = category

    if title:
        row.slug = ensure_unique_slug_db(db, collection or "", category or "", title)

    row.price = price
    row.tags_json = json.dumps(tags, ensure_ascii=False)
    row.materials_json = json.dumps(materials, ensure_ascii=False)

    row.updated_at = utc_now()

    db.commit()
    db.refresh(row)

    return row_to_asset_item(row)


def delete_asset_db(db: Session, file_key: str) -> dict:
    key = normalize_file_key(file_key)

    row = db.execute(select(Asset).where(Asset.file_key == key)).scalar_one_or_none()

    if row is None or row.is_deleted:
        raise HTTPException(status_code=404, detail="Asset not found")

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
        "asset": row_to_asset_item(row),
    }
