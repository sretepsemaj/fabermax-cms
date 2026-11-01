import io
from pathlib import Path

import pytest
from PIL import Image

from app.services.site_import.web import media
from tests.support.payloads.web_import import ORIGIN, sample_capture


def test_images_are_localized_and_transparency_is_preserved(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "robots.txt").write_text("User-agent: *\nAllow: /\n")
    buffer = io.BytesIO()
    Image.new("RGBA", (20, 20), (20, 30, 40, 0)).save(buffer, format="PNG")

    class ImageFetcher:
        def get_file(self, url: str):
            assert url == ORIGIN + "/roof.png"
            return buffer.getvalue(), "image/png"

    monkeypatch.setattr(media, "HttpFetcher", lambda *a, **k: ImageFetcher())
    result = media.capture_images(sample_capture(), tmp_path)
    item = result[ORIGIN + "/roof.png"]
    assert item["status"] == "local"
    with Image.open(tmp_path / "public" / item["path"].lstrip("/")) as saved:
        assert saved.mode == "RGBA"
        pixel = saved.getpixel((0, 0))
        assert isinstance(pixel, tuple) and pixel[3] == 0
    assert next((tmp_path / "raw/assets").glob("*.original")).read_bytes() == buffer.getvalue()


def test_image_limit_does_not_silently_drop_references(tmp_path: Path) -> None:
    (tmp_path / "robots.txt").write_text("User-agent: *\nAllow: /\n")
    result = media.capture_images(sample_capture(), tmp_path, limit=0)
    assert result[ORIGIN + "/roof.png"]["status"] == "pending_limit"


def test_external_images_are_not_fetched(tmp_path: Path) -> None:
    (tmp_path / "robots.txt").write_text("User-agent: *\nAllow: /\n")
    capture = sample_capture()
    for page in capture["pages"]:
        for block in page["blocks"]:
            if block["type"] == "image":
                block["image_url"] = "https://external.example/image.png"
    result = media.capture_images(capture, tmp_path)
    assert result["https://external.example/image.png"]["status"] == "external_origin_not_fetched"
