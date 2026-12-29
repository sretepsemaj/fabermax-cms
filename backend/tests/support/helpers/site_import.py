from __future__ import annotations

import io
from pathlib import Path

from PIL import Image

from app.schemas.site_import import ImportBlock, ImportLink, ImportPage, ImportPlan
from app.services.site_import.fetch import ImportFetchError

SQUARESPACE = Path(__file__).resolve().parents[2] / "fixtures/site_import/squarespace"
BASE = "https://studio.example"
# Each address the made-up Squarespace site answers, and the fixture it sends.
_PAGES = {
    "/sitemap.xml": "sitemap.xml",
    "/": "home.html",
    "/site.css": "site.css",
    "/?format=json": "home.json",
    "/home-copy?format=json": "home-copy.json",
    "/welcome?format=json": "welcome.json",
    "/about?format=json": "about.json",
    "/contact?format=json": "contact.json",
    "/rings?format=json": "rings.json",
    "/rings/hidden-ring?format=json": "hidden-ring.json",
    "/journal?format=json": "journal.json",
}


# The start of a PDF is all the import checks.
PDF_BYTES = b"%PDF-1.4\n%fake press article\n"


def png_bytes() -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (8, 8), "teal").save(buffer, format="PNG")
    return buffer.getvalue()


class FixtureFetcher:
    """The made-up Squarespace site at studio.example, read from tests/fixtures.

    Every image address answers with a small PNG and every .pdf with a tiny PDF,
    except those in `missing_images`.
    """

    def __init__(self, overrides: dict[str, str] | None = None, missing_images: set[str] | None = None) -> None:
        self.requested: list[str] = []
        self.files: list[str] = []
        self.overrides = overrides or {}
        self.missing_images = missing_images or set()

    def get_file(self, url: str, *, max_bytes: int = 0) -> tuple[bytes, str | None]:
        self.files.append(url)
        if url.split("?", 1)[0] in self.missing_images:
            raise ImportFetchError(f"Could not read {url}: 404")
        if url.endswith(".pdf"):
            return PDF_BYTES, "application/pdf"
        return png_bytes(), "image/png"

    def get_text(self, url: str) -> str:
        self.requested.append(url)
        path = url.removeprefix(BASE)
        if path in self.overrides:
            return self.overrides[path]
        if path not in _PAGES:
            raise ImportFetchError(f"Could not read {url}: 404")
        return (SQUARESPACE / _PAGES[path]).read_text(encoding="utf-8")


def sample_plan() -> ImportPlan:
    """A completed shop acquisition for tests of downstream mapping and persistence."""
    return ImportPlan.model_validate_json((SQUARESPACE.parent / 'sample-plan.json').read_bytes())


def with_second_collection(plan: ImportPlan) -> ImportPlan:
    """The made-up shop with a second collection, Bracelets at /bracelets-1, as Squarespace numbers it."""
    rings = plan.collections[0]
    bracelets = rings.model_copy(deep=True, update={"path": "/bracelets-1", "title": "Bracelets", "original_title": None})
    for product in bracelets.products:
        product.path = product.path.replace("/rings/", "/bracelets-1/")
        product.image_urls = [url.replace("images.example/", "images.example/bracelets-") for url in product.image_urls]
    return plan.model_copy(update={"collections": [rings, bracelets]})


PRESS_PDFS = (BASE + "/s/Southwest-Art-July-2008-86da.pdf", BASE + "/s/Pastel-Journal-2001-kmuh.pdf")


def with_press_page(plan: ImportPlan) -> ImportPlan:
    """The made-up site with a Selected Press page: a line, then a heading per article, each a link to a PDF."""
    titles = ("Southwest Art, July 2008", "The Pastel Journal, 2001")
    press = ImportPage(
        source_url=f"{BASE}/selected-press", path="/selected-press", title="Selected Press", kind="text",
        blocks=[ImportBlock(type="paragraph", text="click on any publication for full text"),
                *(ImportBlock(type="heading", text=title) for title in titles)],
        links=[ImportLink(text=title, href=url.removeprefix(BASE)) for title, url in zip(titles, PRESS_PDFS, strict=True)],
    )
    return plan.model_copy(update={"pages": [*plan.pages, press]})
