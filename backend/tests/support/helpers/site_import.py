from __future__ import annotations

import io
from pathlib import Path

from PIL import Image

from app.schemas.site_import import ImportPlan
from app.services.site_import.fetch import ImportFetchError

SQUARESPACE = Path(__file__).resolve().parents[2] / "fixtures/site_import/squarespace"
BASE = "https://studio.example"
# Each address the made-up Squarespace site answers, and the fixture it sends.
_PAGES = {
    "/sitemap.xml": "sitemap.xml",
    "/?format=json": "home.json",
    "/home-copy?format=json": "home-copy.json",
    "/welcome?format=json": "welcome.json",
    "/about?format=json": "about.json",
    "/contact?format=json": "contact.json",
    "/rings?format=json": "rings.json",
    "/rings/hidden-ring?format=json": "hidden-ring.json",
    "/journal?format=json": "journal.json",
}


def png_bytes() -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (8, 8), "teal").save(buffer, format="PNG")
    return buffer.getvalue()


class FixtureFetcher:
    """The made-up Squarespace site at studio.example, read from tests/fixtures.

    Every image address answers with a small PNG, except those in `missing_images`.
    """

    def __init__(self, overrides: dict[str, str] | None = None, missing_images: set[str] | None = None) -> None:
        self.requested: list[str] = []
        self.files: list[str] = []
        self.overrides = overrides or {}
        self.missing_images = missing_images or set()

    def get_file(self, url: str) -> tuple[bytes, str | None]:
        self.files.append(url)
        if url.split("?", 1)[0] in self.missing_images:
            raise ImportFetchError(f"Could not read {url}: 404")
        return png_bytes(), "image/png"

    def get_text(self, url: str) -> str:
        self.requested.append(url)
        path = url.removeprefix(BASE)
        if path in self.overrides:
            return self.overrides[path]
        if path not in _PAGES:
            raise ImportFetchError(f"Could not read {url}: 404")
        return (SQUARESPACE / _PAGES[path]).read_text(encoding="utf-8")


def with_second_collection(plan: ImportPlan) -> ImportPlan:
    """The made-up shop with a second collection, Bracelets at /bracelets-1, as Squarespace numbers it."""
    rings = plan.collections[0]
    bracelets = rings.model_copy(deep=True, update={"path": "/bracelets-1", "title": "Bracelets", "original_title": None})
    for product in bracelets.products:
        product.path = product.path.replace("/rings/", "/bracelets-1/")
        product.image_urls = [url.replace("images.example/", "images.example/bracelets-") for url in product.image_urls]
    return plan.model_copy(update={"collections": [rings, bracelets]})
