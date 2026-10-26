from __future__ import annotations

import io
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient
from httpx import Response
from PIL import Image

UPLOAD_URL = "/api/admin/v1/media/upload"

FIXTURE_IMAGES_DIR = Path(__file__).resolve().parents[2] / "fixtures" / "media" / "images"
FIXTURE_PNG = FIXTURE_IMAGES_DIR / "test_image.png"
FIXTURE_JPG = FIXTURE_IMAGES_DIR / "test_image.jpg"
FIXTURE_PDF = FIXTURE_IMAGES_DIR / "test_image.pdf"

# Form fields for POST /media/upload, as the old upload script sent them.
MEDIA_UPLOAD_FORM: dict[str, str] = {
    "title": "Agent Test Media Upload",
    "description": "Agent test media upload body",
    "collection": "agent-tests",
    "category": "contract",
    "tags": "agent,contract",
    "materials": "png,test",
    "status": "draft",
    "is_featured": "false",
    "media_role": "gallery_image",
}

# Form fields for POST /media/{file_key}/save that publish and feature an item.
MEDIA_SAVE_FORM: dict[str, str] = {
    "title": "Agent Test Media Published",
    "description": "Agent test media published and featured for public verification.",
    "price": "42",
    "category": "contract-updated",
    "collection": "agent-tests",
    "tags": "agent,contract,updated",
    "materials": "png,test,updated",
    "status": "published",
    "is_featured": "true",
    "media_role": "gallery_image",
}

# The media fields MEDIA_SAVE_FORM is expected to produce.
MEDIA_SAVE_EXPECTED: dict[str, Any] = {
    "title": "Agent Test Media Published",
    "description": "Agent test media published and featured for public verification.",
    "price": "42",
    "category": "contract-updated",
    "collection": "agent-tests",
    "tags": ["agent", "contract", "updated"],
    "materials": ["png", "test", "updated"],
    "status": "published",
    "is_featured": True,
    "media_role": "gallery_image",
}


def small_image_bytes(width: int = 32, height: int = 24, image_format: str = "PNG") -> bytes:
    """A tiny valid image, so most tests skip encoding the large fixtures."""
    buffer = io.BytesIO()
    Image.new("RGB", (width, height), (200, 80, 40)).save(buffer, format=image_format)
    return buffer.getvalue()


def upload_media(
    client: TestClient,
    *,
    content: bytes | None = None,
    filename: str = "small.png",
    content_type: str = "image/png",
    **form: str,
) -> Response:
    """POST one file to the admin upload route with the given form fields."""
    raw = small_image_bytes() if content is None else content
    return client.post(
        UPLOAD_URL,
        files={"file": (filename, raw, content_type)},
        data=form,
    )


def upload_media_item(
    client: TestClient, image: bytes | None = None, /, **form: str
) -> dict[str, Any]:
    """Upload an image (a small PNG by default) and return the created item."""
    res = upload_media(client, content=image, **form)
    assert res.status_code == 200, res.text
    media = res.json()["data"]["media"]
    assert isinstance(media, dict)
    return media
