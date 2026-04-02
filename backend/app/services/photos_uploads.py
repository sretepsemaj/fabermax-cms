from __future__ import annotations

from pathlib import Path
import os
import io
import json
import re
import time
import uuid

from fastapi import HTTPException
from PIL import Image, ImageOps
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import MediaAsset
from app.schemas.photos_uploads import PhotoUploadResult


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("DATA_DIR", PROJECT_ROOT / "data")).resolve()
MEDIA_DIR = DATA_DIR / "media"
WEBP_DIR = MEDIA_DIR / "webp"
THUMB_DIR = MEDIA_DIR / "thumb"
for d in (WEBP_DIR, THUMB_DIR):
    d.mkdir(parents=True, exist_ok=True)

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = re.sub(r"-+", "-", value).strip("-")
    return value or "image"


def split_csv(value: str | None) -> list[str]:
    if not value:
        return []
    return [part.strip() for part in value.split(",") if part.strip()]


def new_file_base(title: str | None) -> str:
    safe_title = slugify(title or "")
    return f"{safe_title}-{uuid.uuid4().hex}"


def build_canonical_path(section: str, category: str | None, slug: str) -> str:
    s = slugify(section or "photos")
    c = slugify(category or "general")
    return f"/{s}/{c}/{slug}"


def ensure_unique_slug_db(db: Session, section: str, category: str | None, desired: str) -> str:
    base = slugify(desired)
    candidate = base
    n = 2
    sec = slugify(section or "photos")
    cat = slugify(category or "general")
    while True:
        from sqlalchemy import select

        existing = (
            db.execute(
                select(MediaAsset.id)
                .where(
                    MediaAsset.section == sec,
                    func.lower(func.coalesce(MediaAsset.category, "")) == cat,
                    MediaAsset.slug == candidate,
                )
                .limit(1)
            )
            .scalar_one_or_none()
        )
        if existing is None:
            return candidate
        candidate = f"{base}-{n}"
        n += 1


def save_webp(img: Image.Image, out_path: Path, max_w: int, quality: int = 82):
    img = img.convert("RGB")
    w, h = img.size
    if w > max_w:
        new_h = int(h * (max_w / w))
        img = img.resize((max_w, new_h))
    img.save(out_path, format="WEBP", quality=quality, method=6)


def save_webp_square(img: Image.Image, out_path: Path, size: int, quality: int = 80):
    img = img.convert("RGB")
    square = ImageOps.fit(img, (size, size), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
    square.save(out_path, format="WEBP", quality=quality, method=6)


def _featured_count_db(db: Session) -> int:
    from sqlalchemy import func, select

    from app.models import MediaAsset

    stmt = select(func.count(MediaAsset.id)).where(
        MediaAsset.is_published.is_(True),
        MediaAsset.is_featured.is_(True),
        func.lower(func.coalesce(MediaAsset.category, "")) != "portrait",
    )
    return int(db.execute(stmt).scalar_one() or 0)


def _enforce_featured_limit_db(db: Session, *, making_featured: bool):
    if not making_featured:
        return
    if _featured_count_db(db) >= 8:
        raise HTTPException(400, "Max 8 featured items reached. Unfeature another item first.")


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
) -> PhotoUploadResult:
    if content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(400, "Only JPEG/PNG supported")

    try:
        img = Image.open(io.BytesIO(raw))
        img.load()
    except Exception:
        raise HTTPException(400, "Invalid image")

    image_id = str(int(time.time() * 1000))
    file_base = new_file_base(title)
    section = slugify(section or "photos")
    category = slugify(category or "general")
    slug = ensure_unique_slug_db(db, section, category, title or "")
    canonical_path = build_canonical_path(section, category, slug)

    webp_path = WEBP_DIR / f"{file_base}.webp"
    thumb_path = THUMB_DIR / f"{file_base}.webp"

    save_webp(img, webp_path, max_w=2400, quality=84)
    save_webp_square(img, thumb_path, size=500, quality=80)

    is_published = bool(is_published)
    is_featured = bool(is_featured)
    if is_published is not True:
        is_featured = False
    if str(category or "").strip().lower() == "portrait":
        is_featured = False

    _enforce_featured_limit_db(db, making_featured=is_featured)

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

    return PhotoUploadResult.from_upload(
        image_id=image_id,
        file_base=file_base,
        webp_path=row.webp_path,
        thumb_path=row.thumb_path,
        meta=None,
    )
