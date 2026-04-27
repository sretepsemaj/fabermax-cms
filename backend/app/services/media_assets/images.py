from __future__ import annotations

from pathlib import Path
import io
import re

from fastapi import HTTPException
from PIL import Image, ImageOps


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


def open_uploaded_image(raw: bytes, *, exif_transpose: bool = False) -> Image.Image:
    try:
        img = Image.open(io.BytesIO(raw))
        img.load()
        if exif_transpose:
            img = ImageOps.exif_transpose(img)
        img = img.convert("RGB")
    except Exception:
        raise HTTPException(400, "Invalid image")

    return img


def save_webp(img: Image.Image, out_path: Path, max_w: int, quality: int = 82):
    img = img.convert("RGB")
    w, h = img.size
    if w > max_w:
        new_h = int(h * (max_w / w))
        img = img.resize((max_w, new_h))
    img.save(out_path, format="WEBP", quality=quality, method=6)
