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


PRESS_PDFS = (BASE + "/s/Southwest-Art-July-2008-86da.pdf", BASE + "/s/Pastel-Journal-2001-kmuh.pdf")


def press_page() -> ImportPage:
    """A Selected Press page: a line, then a link per article to a PDF, as the reader keeps them."""
    titles = ("Southwest Art, July 2008", "The Pastel Journal, 2001")
    pairs = list(zip(titles, PRESS_PDFS, strict=True))
    return ImportPage(
        source_url=f"{BASE}/selected-press", path="/selected-press", title="Selected Press", kind="text",
        blocks=[ImportBlock(type="paragraph", text="click on any publication for full text",
                            html="<p>click on any publication for full text</p>"),
                *(ImportBlock(type="paragraph", text=title, html=f'<p><a href="{url.removeprefix(BASE)}">{title}</a></p>')
                  for title, url in pairs)],
        links=[ImportLink(text=title, href=url.removeprefix(BASE)) for title, url in pairs],
    )
