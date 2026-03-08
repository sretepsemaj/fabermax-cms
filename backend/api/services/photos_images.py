from __future__ import annotations

import json

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from api.models import MediaAsset
from api.services.photos_uploads import META_DIR, THUMB_DIR, WEBP_DIR, split_csv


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
        "webp": row.webp_path,
        "thumb": row.thumb_path,
        "title": row.title or None,
        "description": row.description or None,
        "price": row.price,
        "category": row.category,
        "tags": tags if isinstance(tags, list) else [],
        "materials": materials if isinstance(materials, list) else [],
        "isPublished": bool(row.is_published),
        "isFeatured": bool(row.is_featured),
    }


def _seed_media_assets_from_meta_dir(db: Session) -> None:
    existing = db.execute(select(func.count(MediaAsset.id))).scalar_one()
    if existing:
        return

    META_DIR.mkdir(parents=True, exist_ok=True)
    for path in META_DIR.glob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(data, dict):
            continue

        file_key = str(data.get("file") or "").strip()
        if not file_key:
            continue

        tags = data.get("tags")
        materials = data.get("materials")

        row = MediaAsset(
            legacy_id=None if data.get("id") is None else str(data.get("id")),
            file_key=file_key,
            asset_type=None,
            original_path=None,
            webp_path=str(data.get("webp") or f"/media/webp/{file_key}.webp"),
            thumb_path=str(data.get("thumb") or f"/media/thumb/{file_key}.webp"),
            title=str(data.get("title") or ""),
            description=str(data.get("description") or ""),
            price=None if data.get("price") is None else str(data.get("price")),
            category=None if data.get("category") is None else str(data.get("category")),
            tags_json=json.dumps(
                tags if isinstance(tags, list) else split_csv(str(tags) if tags is not None else ""),
                ensure_ascii=False,
            ),
            materials_json=json.dumps(
                materials
                if isinstance(materials, list)
                else split_csv(str(materials) if materials is not None else ""),
                ensure_ascii=False,
            ),
            is_published=bool(data.get("isPublished", True)),
            is_featured=bool(data.get("isFeatured", False)),
        )
        db.add(row)

    db.commit()


def list_images_db(db: Session) -> list[dict]:
    _seed_media_assets_from_meta_dir(db)
    rows = db.execute(select(MediaAsset).order_by(MediaAsset.id.desc())).scalars().all()
    return [_row_to_image_item(r) for r in rows]


def get_image_db(db: Session, file_base: str) -> dict:
    if "/" in file_base or "\\" in file_base:
        raise HTTPException(400, "Invalid file name")

    base = file_base
    if base.endswith(".json") or base.endswith(".webp"):
        base = base.rsplit(".", 1)[0]

    _seed_media_assets_from_meta_dir(db)
    row = db.execute(select(MediaAsset).where(MediaAsset.file_key == base)).scalar_one_or_none()
    if row is None:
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


def update_image_db(db: Session, file_base: str, patch: dict) -> dict:
    if not isinstance(patch, dict):
        raise HTTPException(400, "Invalid payload")

    current = get_image_db(db, file_base)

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

    editable = {
        "title": patch.get("title", current.get("title")),
        "description": patch.get("description", current.get("description")),
        "price": patch.get("price", current.get("price")),
        "category": patch.get("category", current.get("category")),
        "tags": patch.get("tags", current.get("tags")),
        "materials": patch.get("materials", current.get("materials")),
        "isPublished": patch.get("isPublished", current.get("isPublished", True)),
        "isFeatured": patch.get("isFeatured", current.get("isFeatured", False)),
    }

    title = None if editable["title"] is None else str(editable["title"]) if str(editable["title"]).strip() else None
    description = None if editable["description"] is None else str(editable["description"]) if str(editable["description"]).strip() else None
    price = None if editable["price"] is None else str(editable["price"]) if str(editable["price"]).strip() else None
    category = None if editable["category"] is None else str(editable["category"]) if str(editable["category"]).strip() else None
    tags = _csv_or_list(editable["tags"])
    materials = _csv_or_list(editable["materials"])
    is_published = bool(editable["isPublished"])
    is_featured = bool(editable["isFeatured"])

    if is_published is not True:
        is_featured = False
    if str(category or "").strip().lower() == "portrait":
        is_featured = False

    base = str(current.get("file") or file_base)
    if "/" in base or "\\" in base:
        raise HTTPException(400, "Invalid file name")

    _enforce_featured_limit_db(db, making_featured=is_featured, exclude_file=base)

    row = db.execute(select(MediaAsset).where(MediaAsset.file_key == base)).scalar_one_or_none()
    if row is None:
        raise HTTPException(404, "Image not found")

    row.title = "" if title is None else title
    row.description = "" if description is None else description
    row.price = price
    row.category = category
    row.tags_json = json.dumps(tags, ensure_ascii=False)
    row.materials_json = json.dumps(materials, ensure_ascii=False)
    row.is_published = is_published
    row.is_featured = is_featured
    db.commit()
    db.refresh(row)
    return _row_to_image_item(row)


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

    db.delete(row)
    db.commit()

    return {"file": base, "deleted": deleted}
