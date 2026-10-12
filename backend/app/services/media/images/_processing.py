from __future__ import annotations

import io
import logging
from pathlib import Path

from fastapi import HTTPException
from PIL import Image, ImageOps

from app.core.config import IMAGE_MAX_WIDTH, IMAGE_WEBP_QUALITY

logger = logging.getLogger(__name__)


def open_uploaded_image(raw: bytes, *, exif_transpose: bool = False) -> Image.Image:
    try:
        img = Image.open(io.BytesIO(raw))
        img.load()
        if exif_transpose:
            img = ImageOps.exif_transpose(img)
        return img.convert("RGB")
    except Exception as exc:
        # Decoder plugins may raise different errors; preserve the upload boundary.
        logger.exception("Uploaded image could not be decoded")
        raise HTTPException(400, "Invalid image") from exc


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