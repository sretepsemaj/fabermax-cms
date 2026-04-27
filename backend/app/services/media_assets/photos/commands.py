from __future__ import annotations

import json
import uuid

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
from app.utils.time import utc_now
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .policies import enforce_featured_limit_db
from .serializers import row_to_image_item

WEBP_DIR, THUMB_DIR = get_photos_media_dirs()


def parse_bool_form(value: object) -> bool:
    if value is None:
        return False
    if isinstance(value, bool):
        return value
    s = str(value).strip().lower()
    return s in {"1", "true", "yes", "on"}


def normalize_file_base(file_base: str) -> str:
    base = str(file_base or "")
    if base.endswith(".json") or base.endswith(".webp"):
        base = base.rsplit(".", 1)[0]
    return base


def csv_or_list(value: object) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        out: list[str] = []
        for v in value:
            s = str(v).strip()
            if s:
                out.append(s)
        return out
    return split_csv(str(value))


def save_image_multipart_db(
    db: Session,
    file_base: str,
    *,
    payload: dict,
    raw: bytes | None,
    content_type: str | None,
) -> dict:
    if "/" in file_base or "\\" in file_base:
        raise HTTPException(400, "Invalid file name")

    base = normalize_file_base(file_base)

    row = db.execute(
        select(MediaAsset).where(MediaAsset.file_key == base)
    ).scalar_one_or_none()
    if row is None:
        raise HTTPException(404, "Image not found")

    patch = dict(payload or {})

    if "is_published" in patch:
        patch["is_published"] = parse_bool_form(patch.get("is_published"))

    if "is_featured" in patch:
        patch["is_featured"] = parse_bool_form(patch.get("is_featured"))

    if "url_locked" in patch:
        patch["url_locked"] = parse_bool_form(patch.get("url_locked"))

    webp_final = WEBP_DIR / f"{base}.webp"
    thumb_final = THUMB_DIR / f"{base}.webp"

    webp_tmp = None
    thumb_tmp = None
    webp_bak = None
    thumb_bak = None

    if raw is not None or content_type is not None:
        if content_type not in ALLOWED_CONTENT_TYPES:
            raise HTTPException(400, "Only JPEG/PNG supported")
        if raw is None or len(raw) == 0:
            raise HTTPException(400, "Missing image")

        max_bytes = 10 * 1024 * 1024
        if len(raw) > max_bytes:
            raise HTTPException(413, "Max upload size is 10MB")

        img = open_uploaded_image(raw)

        suffix = uuid.uuid4().hex
        webp_tmp = WEBP_DIR / f"{base}.{suffix}.tmp.webp"
        thumb_tmp = THUMB_DIR / f"{base}.{suffix}.tmp.webp"

        try:
            save_webp(img, webp_tmp, max_w=2400, quality=84)
            save_webp(img, thumb_tmp, max_w=600, quality=78)
        except HTTPException:
            raise
        except Exception:
            for tmp in (webp_tmp, thumb_tmp):
                try:
                    if tmp.exists():
                        tmp.unlink()
                except Exception:
                    pass
            raise HTTPException(500, "Failed to replace image")

    try:
        current = row_to_image_item(row)

        editable = {
            "title": patch.get("title", current.get("title")),
            "description": patch.get("description", current.get("description")),
            "price": patch.get("price", current.get("price")),
            "category": patch.get("category", current.get("category")),
            "section": patch.get("section", current.get("section")),
            "url_locked": patch.get("url_locked", current.get("url_locked", True)),
            "tags": patch.get("tags", current.get("tags")),
            "materials": patch.get("materials", current.get("materials")),
            "is_published": patch.get("is_published", current.get("is_published", True)),
            "is_featured": patch.get("is_featured", current.get("is_featured", False)),
        }

        title = None if editable["title"] is None else str(editable["title"]).strip() or None
        description = None if editable["description"] is None else str(editable["description"]).strip() or None
        price = None if editable["price"] is None else str(editable["price"]).strip() or None
        category = None if editable["category"] is None else str(editable["category"]).strip() or None
        section = None if editable["section"] is None else str(editable["section"]).strip() or None

        url_locked = bool(editable["url_locked"])
        tags = csv_or_list(editable["tags"])
        materials = csv_or_list(editable["materials"])
        is_published = bool(editable["is_published"])
        is_featured = bool(editable["is_featured"])

        if is_published is not True:
            is_featured = False
        if str(category or "").strip().lower() == "portrait":
            is_featured = False

        enforce_featured_limit_db(db, making_featured=is_featured, exclude_file=base)

        incoming_title = "" if title is None else str(title)
        current_title = str(getattr(row, "title", "") or "")
        title_changed = incoming_title.strip() and incoming_title.strip() != current_title.strip()

        row.url_locked = url_locked
        effective_url_locked = bool(getattr(row, "url_locked", True))

        if not effective_url_locked:
            row.category = slugify(category or "general")
            if section is not None and str(section).strip():
                row.section = slugify(section)

            if title_changed:
                row.slug = ensure_unique_slug_db(
                    db, row.section, row.category, incoming_title
                )
            elif not str(getattr(row, "slug", "") or "").strip():
                seed = incoming_title if incoming_title.strip() else current_title
                row.slug = ensure_unique_slug_db(db, row.section, row.category, seed)

            if str(getattr(row, "slug", "") or "").strip():
                row.canonical_path = build_canonical_path(
                    row.section, row.category, row.slug
                )
        elif (
            not str(getattr(row, "canonical_path", "") or "").strip()
            and str(getattr(row, "slug", "") or "").strip()
        ):
            row.canonical_path = build_canonical_path(
                str(getattr(row, "section", "") or "photos"),
                getattr(row, "category", None),
                str(getattr(row, "slug", "") or ""),
            )

        row.title = "" if title is None else title
        row.description = "" if description is None else description
        row.price = price
        row.tags_json = json.dumps(tags, ensure_ascii=False)
        row.materials_json = json.dumps(materials, ensure_ascii=False)
        row.is_published = is_published
        row.is_featured = is_featured

        try:
            row.updated_at = utc_now()
        except Exception:
            pass

        if webp_tmp is not None and thumb_tmp is not None:
            bak_suffix = uuid.uuid4().hex
            webp_bak = WEBP_DIR / f"{base}.{bak_suffix}.bak.webp"
            thumb_bak = THUMB_DIR / f"{base}.{bak_suffix}.bak.webp"

            webp_had_final = webp_final.exists()
            thumb_had_final = thumb_final.exists()

            if webp_had_final:
                webp_final.replace(webp_bak)
            if thumb_had_final:
                thumb_final.replace(thumb_bak)

            try:
                webp_tmp.replace(webp_final)
                thumb_tmp.replace(thumb_final)
            except Exception:
                try:
                    if webp_final.exists() and webp_bak is not None and webp_bak.exists():
                        webp_final.unlink()
                        webp_bak.replace(webp_final)
                except Exception:
                    pass
                try:
                    if thumb_final.exists() and thumb_bak is not None and thumb_bak.exists():
                        thumb_final.unlink()
                        thumb_bak.replace(thumb_final)
                except Exception:
                    pass
                raise HTTPException(500, "Failed to replace image")

        db.commit()
        db.refresh(row)

        for bak in (webp_bak, thumb_bak):
            try:
                if bak is not None and bak.exists():
                    bak.unlink()
            except Exception:
                pass

        return row_to_image_item(row)

    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise
    finally:
        for tmp in (webp_tmp, thumb_tmp):
            try:
                if tmp is not None and tmp.exists():
                    tmp.unlink()
            except Exception:
                pass


def delete_image_db(db: Session, file_base: str) -> dict:
    if "/" in file_base or "\\" in file_base:
        raise HTTPException(400, "Invalid file name")

    base = normalize_file_base(file_base)

    row = db.execute(
        select(MediaAsset).where(MediaAsset.file_key == base)
    ).scalar_one_or_none()
    if row is None:
        raise HTTPException(404, "Image not found")

    webp_path = WEBP_DIR / f"{base}.webp"
    thumb_path = THUMB_DIR / f"{base}.webp"

    deleted: list[str] = []
    for p in (webp_path, thumb_path):
        try:
            if p.exists():
                p.unlink()
                deleted.append(str(p))
        except Exception:
            raise HTTPException(500, f"Failed to delete {p.name}")

    row.webp_path = ""
    row.thumb_path = ""
    row.is_published = False
    row.is_featured = False
    row.is_deleted = True
    row.deleted_at = utc_now()

    db.commit()
    db.refresh(row)

    return {
        "file": base,
        "deleted": deleted,
        "soft_deleted": True,
        "canonical_path": getattr(row, "canonical_path", None) or None,
    }