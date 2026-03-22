from __future__ import annotations

import json
import io
import uuid
from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import MediaAsset
from app.services.photos_uploads import (
    ALLOWED_CONTENT_TYPES,
    THUMB_DIR,
    WEBP_DIR,
    build_canonical_path,
    ensure_unique_slug_db,
    save_webp,
    save_webp_square,
    slugify,
    split_csv,
)
from app.utils.time import utc_now


def _is_public_visible(row: MediaAsset) -> bool:
    cat = str(getattr(row, "category", "") or "").strip().lower()
    if cat in {"portrait", "story"}:
        return False
    return bool(getattr(row, "is_published", False))


def _row_to_image_item(row: MediaAsset) -> dict:
    tags: object = []
    materials: object = []
    try:
        tags = json.loads(row.tags_json or "[]")
    except Exception:
        tags = []
    try:
        materials = json.loads(row.materials_json or "[]")
    except Exception:
        materials = []

    return {
        "id": str(row.legacy_id or row.id),
        "file": row.file_key,
        "section": getattr(row, "section", None) or None,
        "slug": row.slug or None,
        "canonicalPath": getattr(row, "canonical_path", None) or None,
        "urlLocked": bool(getattr(row, "url_locked", True)),
        "webp": row.webp_path,
        "thumb": row.thumb_path,
        "updatedAt": row.updated_at.isoformat() if getattr(row, "updated_at", None) else None,
        "title": row.title or None,
        "description": row.description or None,
        "price": row.price,
        "category": row.category,
        "tags": tags if isinstance(tags, list) else [],
        "materials": materials if isinstance(materials, list) else [],
        "isPublished": bool(row.is_published),
        "isFeatured": bool(row.is_featured),
    }


def _list_image_rows_db(db: Session) -> list[MediaAsset]:
    return (
        db.execute(
            select(MediaAsset)
            .where(getattr(MediaAsset, "is_deleted").is_(False))
            .order_by(MediaAsset.id.desc())
        )
        .scalars()
        .all()
    )


def list_images_db(db: Session) -> list[dict]:
    rows = _list_image_rows_db(db)
    return [_row_to_image_item(r) for r in rows]


def list_public_images_db(db: Session) -> list[dict]:
    rows = _list_image_rows_db(db)
    return [_row_to_image_item(r) for r in rows if _is_public_visible(r)]


def list_public_featured_images_db(db: Session, *, limit: int = 12) -> list[dict]:
    try:
        limit_i = int(limit)
    except Exception:
        limit_i = 12

    if limit_i <= 0:
        limit_i = 12
    if limit_i > 50:
        limit_i = 50

    rows = (
        db.execute(
            select(MediaAsset)
            .where(
                getattr(MediaAsset, "is_deleted").is_(False),
                MediaAsset.is_published.is_(True),
                MediaAsset.is_featured.is_(True),
                func.lower(func.coalesce(MediaAsset.category, "")) != "portrait",
                func.lower(func.coalesce(MediaAsset.category, "")) != "story",
            )
            .order_by(MediaAsset.id.desc())
            .limit(limit_i)
        )
        .scalars()
        .all()
    )
    return [_row_to_image_item(r) for r in rows]


def get_image_db(db: Session, file_base: str) -> dict:
    if "/" in file_base or "\\" in file_base:
        raise HTTPException(400, "Invalid file name")

    base = file_base
    if base.endswith(".json") or base.endswith(".webp"):
        base = base.rsplit(".", 1)[0]

    row = db.execute(select(MediaAsset).where(MediaAsset.file_key == base)).scalar_one_or_none()
    if row is None:
        raise HTTPException(404, "Image not found")
    return _row_to_image_item(row)


def get_public_image_by_path_db(db: Session, section: str, category: str, slug: str) -> dict:
    sec = slugify(str(section or "").strip())
    cat = slugify(str(category or "").strip())
    s = str(slug or "").strip().lower()
    if not sec or not cat or not s:
        raise HTTPException(404, "Image not found")
    if "/" in sec or "\\" in sec or "/" in cat or "\\" in cat or "/" in s or "\\" in s:
        raise HTTPException(400, "Invalid path")

    row = (
        db.execute(
            select(MediaAsset).where(
                MediaAsset.section == sec,
                MediaAsset.category == cat,
                func.lower(MediaAsset.slug) == s,
            )
        )
        .scalar_one_or_none()
    )
    if row is None or not _is_public_visible(row):
        raise HTTPException(404, "Image not found")
    return _row_to_image_item(row)


def _featured_count_excluding_db(db: Session, *, exclude_file: str | None = None) -> int:
    stmt = select(func.count(MediaAsset.id)).where(
        MediaAsset.is_published.is_(True),
        MediaAsset.is_featured.is_(True),
        func.lower(func.coalesce(MediaAsset.category, "")) != "portrait",
    )
    if exclude_file:
        stmt = stmt.where(MediaAsset.file_key != exclude_file)
    return int(db.execute(stmt).scalar_one() or 0)


def _enforce_featured_limit_db(db: Session, *, making_featured: bool, exclude_file: str | None = None):
    if not making_featured:
        return
    if _featured_count_excluding_db(db, exclude_file=exclude_file) >= 8:
        raise HTTPException(400, "Max 8 featured items reached. Unfeature another item first.")


def _parse_bool_form(value: object) -> bool:
    if value is None:
        return False
    if isinstance(value, bool):
        return value
    s = str(value).strip().lower()
    return s in {"1", "true", "yes", "on"}


def _normalize_file_base(file_base: str) -> str:
    base = str(file_base or "")
    if base.endswith(".json") or base.endswith(".webp"):
        base = base.rsplit(".", 1)[0]
    return base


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

    base = _normalize_file_base(file_base)

    row = db.execute(select(MediaAsset).where(MediaAsset.file_key == base)).scalar_one_or_none()
    if row is None:
        raise HTTPException(404, "Image not found")

    patch = dict(payload or {})
    patch["isPublished"] = _parse_bool_form(patch.get("isPublished"))
    patch["isFeatured"] = _parse_bool_form(patch.get("isFeatured"))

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

        try:
            from PIL import Image

            img = Image.open(io.BytesIO(raw))
            img.load()
        except Exception:
            raise HTTPException(400, "Invalid image")

        suffix = uuid.uuid4().hex
        webp_tmp = WEBP_DIR / f"{base}.{suffix}.tmp.webp"
        thumb_tmp = THUMB_DIR / f"{base}.{suffix}.tmp.webp"

        try:
            save_webp(img, webp_tmp, max_w=2400, quality=84)
            save_webp_square(img, thumb_tmp, size=500, quality=80)
        except HTTPException:
            raise
        except Exception:
            try:
                if webp_tmp.exists():
                    webp_tmp.unlink()
            except Exception:
                pass
            try:
                if thumb_tmp.exists():
                    thumb_tmp.unlink()
            except Exception:
                pass
            raise HTTPException(500, "Failed to replace image")

    try:
        current = _row_to_image_item(row)

        editable = {
            "title": patch.get("title", current.get("title")),
            "description": patch.get("description", current.get("description")),
            "price": patch.get("price", current.get("price")),
            "category": patch.get("category", current.get("category")),
            "section": patch.get("section", current.get("section")),
            "urlLocked": patch.get("urlLocked", current.get("urlLocked", True)),
            "tags": patch.get("tags", current.get("tags")),
            "materials": patch.get("materials", current.get("materials")),
            "isPublished": patch.get("isPublished", current.get("isPublished", True)),
            "isFeatured": patch.get("isFeatured", current.get("isFeatured", False)),
        }

        title = None if editable["title"] is None else str(editable["title"]) if str(editable["title"]).strip() else None
        description = (
            None
            if editable["description"] is None
            else str(editable["description"]) if str(editable["description"]).strip() else None
        )
        price = None if editable["price"] is None else str(editable["price"]) if str(editable["price"]).strip() else None
        category = None if editable["category"] is None else str(editable["category"]) if str(editable["category"]).strip() else None
        section = None if editable["section"] is None else str(editable["section"]) if str(editable["section"]).strip() else None
        url_locked = bool(editable["urlLocked"])

        def _csv_or_list(value) -> list[str]:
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

        tags = _csv_or_list(editable["tags"])
        materials = _csv_or_list(editable["materials"])
        is_published = bool(editable["isPublished"])
        is_featured = bool(editable["isFeatured"])

        if is_published is not True:
            is_featured = False
        if str(category or "").strip().lower() == "portrait":
            is_featured = False

        _enforce_featured_limit_db(db, making_featured=is_featured, exclude_file=base)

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
                row.slug = ensure_unique_slug_db(db, row.section, row.category, incoming_title)
            elif not str(getattr(row, "slug", "") or "").strip():
                seed = incoming_title if incoming_title.strip() else current_title
                row.slug = ensure_unique_slug_db(db, row.section, row.category, seed)

            if str(getattr(row, "slug", "") or "").strip():
                row.canonical_path = build_canonical_path(row.section, row.category, row.slug)
        elif not str(getattr(row, "canonical_path", "") or "").strip() and str(getattr(row, "slug", "") or "").strip():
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

        if webp_bak is not None:
            try:
                if webp_bak.exists():
                    webp_bak.unlink()
            except Exception:
                pass
        if thumb_bak is not None:
            try:
                if thumb_bak.exists():
                    thumb_bak.unlink()
            except Exception:
                pass

        return _row_to_image_item(row)
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise
    finally:
        try:
            if webp_tmp is not None and webp_tmp.exists():
                webp_tmp.unlink()
        except Exception:
            pass
        try:
            if thumb_tmp is not None and thumb_tmp.exists():
                thumb_tmp.unlink()
        except Exception:
            pass


def delete_image_db(db: Session, file_base: str) -> dict:
    if "/" in file_base or "\\" in file_base:
        raise HTTPException(400, "Invalid file name")

    base = file_base
    if base.endswith(".json") or base.endswith(".webp"):
        base = base.rsplit(".", 1)[0]

    row = db.execute(select(MediaAsset).where(MediaAsset.file_key == base)).scalar_one_or_none()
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
        "softDeleted": True,
        "canonicalPath": getattr(row, "canonical_path", None) or None,
    }


