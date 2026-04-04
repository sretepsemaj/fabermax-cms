from __future__ import annotations

from pathlib import Path
import os
import io
import re
import uuid

from fastapi import HTTPException
from PIL import Image, ImageOps
from sqlalchemy.orm import Session

from app.models import MediaAsset


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("DATA_DIR", PROJECT_ROOT / "data")).resolve()
MEDIA_DIR = DATA_DIR / "media" / "content"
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


def _file_key_from_title(title: str | None) -> str:
    safe_title = slugify(title or "")
    return f"content-{safe_title}-{uuid.uuid4().hex}"


def _slug_from_title_or_filename(title: str | None, filename: str | None) -> str:
    if title and title.strip():
        return slugify(title)
    stem = ""
    if filename:
        stem = Path(filename).stem
    return slugify(stem or "image")


def process_content_media_upload_db(
    db: Session,
    *,
    content_type: str | None,
    filename: str | None,
    raw: bytes,
    title: str | None,
    description: str | None,
    alt_text: str | None = None,
) -> MediaAsset:
    if content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(400, "Only JPEG/PNG supported")

    try:
        img = Image.open(io.BytesIO(raw))
        img.load()
    except Exception:
        raise HTTPException(400, "Invalid image")

    file_key = _file_key_from_title(title)
    slug = _slug_from_title_or_filename(title, filename)

    webp_path = WEBP_DIR / f"{file_key}.webp"
    thumb_path = THUMB_DIR / f"{file_key}.webp"

    save_webp(img, webp_path, max_w=2400, quality=84)
    save_webp_square(img, thumb_path, size=500, quality=80)

    row = MediaAsset(
        legacy_id=None,
        file_key=file_key,
        asset_type="content_image",
        original_path=None,
        webp_path=f"/media/content/webp/{webp_path.name}",
        thumb_path=f"/media/content/thumb/{thumb_path.name}",
        section="content",
        slug=slug,
        canonical_path="",
        url_locked=True,
        title=str(title or slug or "Image"),
        description=str(description or ""),
        price=None,
        category=None,
        tags_json="[]",
        materials_json="[]",
        is_published=True,
        is_featured=False,
        is_deleted=False,
    )

    db.add(row)
    db.commit()
    db.refresh(row)

    return row


def list_content_media_db(
    db: Session,
    *,
    limit: int = 24,
    offset: int = 0,
    q: str | None = None,
) -> list[MediaAsset]:
    from sqlalchemy import desc, or_, select

    safe_limit = max(1, min(int(limit or 24), 100))
    safe_offset = max(0, int(offset or 0))

    stmt = (
        select(MediaAsset)
        .where(MediaAsset.section == "content", MediaAsset.is_deleted.is_(False))
        .order_by(desc(MediaAsset.created_at), desc(MediaAsset.id))
        .limit(safe_limit)
        .offset(safe_offset)
    )

    query = (q or "").strip()
    if query:
        like = f"%{query}%"
        stmt = stmt.where(or_(MediaAsset.title.ilike(like), MediaAsset.slug.ilike(like)))

    return list(db.execute(stmt).scalars().all())
