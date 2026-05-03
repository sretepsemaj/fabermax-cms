from __future__ import annotations

from pathlib import Path
import io

from fastapi import HTTPException
from PIL import Image, ImageOps

from app.core.config import IMAGE_MAX_WIDTH, IMAGE_WEBP_QUALITY


def open_uploaded_image(raw: bytes, *, exif_transpose: bool = False) -> Image.Image:
    try:
        img = Image.open(io.BytesIO(raw))
        img.load()
        if exif_transpose:
            img = ImageOps.exif_transpose(img)
        return img.convert("RGB")
    except Exception:
        raise HTTPException(400, "Invalid image")


def save_webp(
    img: Image.Image,
    out_path: Path,
    max_w: int = IMAGE_MAX_WIDTH,
    quality: int = IMAGE_WEBP_QUALITY,
) -> None:
    img = img.convert("RGB")
    w, h = img.size

    if w > max_w:
        new_h = int(h * (max_w / w))
        img = img.resize((max_w, new_h))

    img.save(out_path, format="WEBP", quality=quality, method=6)