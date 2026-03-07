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

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("DATA_DIR", PROJECT_ROOT / "data")).resolve()
MEDIA_DIR = DATA_DIR / "media"
WEBP_DIR = MEDIA_DIR / "webp"
THUMB_DIR = MEDIA_DIR / "thumb"
META_DIR = MEDIA_DIR / "meta"

for d in (WEBP_DIR, THUMB_DIR, META_DIR):
    d.mkdir(parents=True, exist_ok=True)

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png"}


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


def list_images_meta() -> list[dict]:
    META_DIR.mkdir(parents=True, exist_ok=True)

    items: list[dict] = []
    for path in META_DIR.glob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                items.append(data)
        except Exception:
            continue

    def sort_key(item: dict):
        try:
            return int(item.get("id") or 0)
        except Exception:
            return 0

    items.sort(key=sort_key, reverse=True)
    return items


def _featured_count_excluding(*, exclude_file: str | None = None) -> int:
    items = list_images_meta()
    count = 0
    for it in items:
        try:
            if exclude_file and str(it.get("file") or "") == exclude_file:
                continue
            if str(it.get("category") or "").strip().lower() == "portrait":
                continue
            if bool(it.get("isPublished", True)) is not True:
                continue
            if bool(it.get("isFeatured", False)) is not True:
                continue
            count += 1
        except Exception:
            continue
    return count


def _enforce_featured_limit(*, making_featured: bool, exclude_file: str | None = None):
    if not making_featured:
        return
    if _featured_count_excluding(exclude_file=exclude_file) >= 8:
        raise HTTPException(400, "Max 8 featured items reached. Unfeature another item first.")


def delete_image_files(file_base: str) -> dict:
    if "/" in file_base or "\\" in file_base:
        raise HTTPException(400, "Invalid file name")

    base = file_base
    if base.endswith(".json") or base.endswith(".webp"):
        base = base.rsplit(".", 1)[0]

    META_DIR.mkdir(parents=True, exist_ok=True)
    meta_path = META_DIR / f"{base}.json"
    webp_path = WEBP_DIR / f"{base}.webp"
    thumb_path = THUMB_DIR / f"{base}.webp"

    if not meta_path.exists() and not webp_path.exists() and not thumb_path.exists():
        raise HTTPException(404, "Image not found")

    deleted: list[str] = []
    for p in (meta_path, webp_path, thumb_path):
        try:
            if p.exists():
                p.unlink()
                deleted.append(str(p))
        except Exception:
            raise HTTPException(500, f"Failed to delete {p.name}")

    return {"file": base, "deleted": deleted}


def get_image_meta(file_base: str) -> dict:
    if "/" in file_base or "\\" in file_base:
        raise HTTPException(400, "Invalid file name")

    base = file_base
    if base.endswith(".json") or base.endswith(".webp"):
        base = base.rsplit(".", 1)[0]

    META_DIR.mkdir(parents=True, exist_ok=True)
    meta_path = META_DIR / f"{base}.json"
    if not meta_path.exists():
        raise HTTPException(404, "Image not found")

    try:
        data = json.loads(meta_path.read_text(encoding="utf-8"))
    except Exception:
        raise HTTPException(500, "Failed to read metadata")
    if not isinstance(data, dict):
        raise HTTPException(500, "Invalid metadata")

    if "isFeatured" not in data:
        data["isFeatured"] = False
    if "isPublished" not in data:
        data["isPublished"] = True
    return data


def update_image_meta(file_base: str, patch: dict) -> dict:
    if not isinstance(patch, dict):
        raise HTTPException(400, "Invalid payload")

    current = get_image_meta(file_base)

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

    current["title"] = None if editable["title"] is None else str(editable["title"]) if str(editable["title"]).strip() else None
    current["description"] = None if editable["description"] is None else str(editable["description"]) if str(editable["description"]).strip() else None
    current["price"] = None if editable["price"] is None else str(editable["price"]) if str(editable["price"]).strip() else None
    current["category"] = None if editable["category"] is None else str(editable["category"]) if str(editable["category"]).strip() else None
    current["tags"] = _csv_or_list(editable["tags"])
    current["materials"] = _csv_or_list(editable["materials"])
    current["isPublished"] = bool(editable["isPublished"])
    current["isFeatured"] = bool(editable["isFeatured"])

    if current["isPublished"] is not True:
        current["isFeatured"] = False

    if str(current.get("category") or "").strip().lower() == "portrait":
        current["isFeatured"] = False

    _enforce_featured_limit(making_featured=current["isFeatured"], exclude_file=str(current.get("file") or file_base))

    base = str(current.get("file") or file_base)
    if "/" in base or "\\" in base:
        raise HTTPException(400, "Invalid file name")

    meta_path = META_DIR / f"{base}.json"
    meta_path.write_text(json.dumps(current, ensure_ascii=False, indent=2), encoding="utf-8")
    return current


def process_upload(
    *,
    content_type: str | None,
    raw: bytes,
    title: str | None,
    description: str | None,
    price: str | None,
    category: str | None,
    tags: str | None,
    materials: str | None,
    is_published: bool,
    is_featured: bool,
) -> dict:
    if content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(400, "Only JPEG/PNG supported")

    try:
        img = Image.open(io.BytesIO(raw))
        img.load()
    except Exception:
        raise HTTPException(400, "Invalid image")

    image_id = str(int(time.time() * 1000))
    file_base = new_file_base(title)

    webp_path = WEBP_DIR / f"{file_base}.webp"
    thumb_path = THUMB_DIR / f"{file_base}.webp"
    meta_path = META_DIR / f"{file_base}.json"

    save_webp(img, webp_path, max_w=2400, quality=84)
    save_webp_square(img, thumb_path, size=500, quality=80)

    is_published = bool(is_published)
    is_featured = bool(is_featured)
    if is_published is not True:
        is_featured = False
    if str(category or "").strip().lower() == "portrait":
        is_featured = False
    _enforce_featured_limit(making_featured=is_featured)

    meta = {
        "id": image_id,
        "file": file_base,
        "webp": f"/media/webp/{webp_path.name}",
        "thumb": f"/media/thumb/{thumb_path.name}",
        "title": title,
        "description": description,
        "price": price,
        "category": category,
        "tags": split_csv(tags),
        "materials": split_csv(materials),
        "isPublished": is_published,
        "isFeatured": is_featured,
    }
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "id": image_id,
        "file": file_base,
        "webp": meta["webp"],
        "thumb": meta["thumb"],
        "meta": f"/media/meta/{meta_path.name}",
    }
