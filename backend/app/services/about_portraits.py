from __future__ import annotations

from pathlib import Path
import io
import os
import re

from fastapi import HTTPException
from PIL import Image, ImageOps


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("DATA_DIR", PROJECT_ROOT / "data")).resolve()
MEDIA_DIR = DATA_DIR / "media"
PORTRAIT_DIR = MEDIA_DIR / "about" / "portraits"
PORTRAIT_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}


def _safe_person_id(person_id: str) -> str:
    safe = re.sub(r"[^a-zA-Z0-9_-]+", "-", (person_id or "").strip())
    safe = re.sub(r"-+", "-", safe).strip("-")
    if not safe:
        raise HTTPException(400, "Missing personId")
    return safe


def store_about_portrait(*, person_id: str, content_type: str | None, raw: bytes) -> str:
    if content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(400, "Only JPEG/PNG/WEBP supported")

    safe_id = _safe_person_id(person_id)
    out_path = PORTRAIT_DIR / f"{safe_id}.webp"

    try:
        img = Image.open(io.BytesIO(raw))
    except Exception:
        raise HTTPException(400, "Invalid image")

    img = ImageOps.exif_transpose(img)
    img = img.convert("RGB")

    max_w = 960
    w, h = img.size
    if w > max_w:
        new_h = int(h * (max_w / w))
        img = img.resize((max_w, new_h), Image.Resampling.LANCZOS)

    # Overwrite-in-place for predictable URLs.
    img.save(out_path, format="WEBP", quality=82, method=6)

    # Public URL via FastAPI StaticFiles mount (/media -> MEDIA_DIR)
    return f"/media/about/portraits/{safe_id}.webp"


def delete_about_portrait_file(*, person_id: str) -> None:
    safe_id = _safe_person_id(person_id)

    # Current behavior stores as WEBP, but historically there may be older files
    # with different extensions. Delete all variants for this person.
    for path in PORTRAIT_DIR.glob(f"{safe_id}.*"):
        try:
            path.unlink(missing_ok=True)
        except TypeError:
            # Python < 3.8 compatibility
            if path.exists():
                path.unlink()
