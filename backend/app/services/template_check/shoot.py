"""Taking the screenshot check's pictures: a site built as it is published, in a real browser.

Motion is off (the browser asks for reduced motion, as some visitors do), so
a picture never catches a section halfway into view, and every photo has
loaded before a picture is taken. A templates page gives one picture per
section, named for its template and look; a real site's page gives one
picture of its top.
"""
from __future__ import annotations

import functools
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from app.schemas.export import ExportSettings
from app.services.export.builder import create_static_build_placeholder_db

WIDTHS = (390, 1280)
_HEIGHT = 900
# The top of a real page is enough to judge it; galleries run to 30,000 pixels.
PAGE_HEIGHT = 3000

# Lazy photos load only when scrolled to: scroll through the page, then wait for every one.
_LOAD_IMAGES = """async () => {
    for (let y = 0; y < document.documentElement.scrollHeight; y += window.innerHeight / 2) {
        window.scrollTo(0, y);
        await new Promise((done) => setTimeout(done, 30));
    }
    const pending = [...document.images].filter((img) => !img.complete)
        .map((img) => new Promise((done) => { img.onload = img.onerror = done; }));
    await Promise.race([Promise.all(pending), new Promise((done) => setTimeout(done, 15000))]);
    window.scrollTo(0, 0);
}"""


def build_site_db(db: Session) -> Path:
    """The active site built as its export is, ready to serve; the folder with its pages."""
    run = create_static_build_placeholder_db(db, settings=ExportSettings(public_site_url="http://127.0.0.1", base_path="/"))
    if run.status != "repo_shaped" or not run.output_path:
        raise RuntimeError("The static build failed: " + ("; ".join(error.message for error in run.errors) or run.stage))
    return Path(run.output_path) / "repo"


@contextmanager
def _served(folder: Path) -> Iterator[str]:
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:
            return

    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(folder)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()


@contextmanager
def _browser() -> Iterator[Any]:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            yield browser
        finally:
            browser.close()


# A section's picture is the section alone: the sticky site header and the skip link
# would otherwise sit over any section the browser scrolls to.
_SECTIONS_ONLY = ".header-nav-root, .public-skip-link { display: none !important; }"


_ONLY_SECTION = """(id) => {
    for (const section of document.querySelectorAll('[data-slot-section]')) {
        section.style.display = section.getAttribute('data-slot-section') === id ? '' : 'none';
    }
    window.scrollTo(0, 0);
}"""


def shoot_sections(folder: Path, pages: dict[str, str], out: Path) -> list[Path]:
    """One picture per section of each page, as out/<width>/<name>/<section>.png; pages maps a path to a name."""
    saved = []
    with _served(folder) as base, _browser() as browser:
        for width in WIDTHS:
            page = browser.new_page(viewport={"width": width, "height": _HEIGHT}, reduced_motion="reduce")
            for path, name in pages.items():
                page.goto(f"{base}{path}", wait_until="networkidle")
                page.add_style_tag(content=_SECTIONS_ONLY)
                page.evaluate(_LOAD_IMAGES)
                ids = [item.get_attribute("data-slot-section") or "" for item in page.locator("[data-slot-section]").all()]
                for section_id in ids:
                    # The section alone at the top of the page: where it would sit after the sections
                    # above it, a fraction of a pixel lower when one of them grows, changes how its
                    # text is drawn, and a change to one template would show in all below it.
                    page.evaluate(_ONLY_SECTION, section_id)
                    target = out / str(width) / name / f"{section_id.removeprefix('tpl_')}.png"
                    target.parent.mkdir(parents=True, exist_ok=True)
                    page.locator(f'[data-slot-section="{section_id}"]').screenshot(path=str(target), animations="disabled")
                    saved.append(target)
            page.close()
    return saved


def shoot_page_tops(folder: Path, paths: dict[str, str], out: Path) -> list[Path]:
    """The top of each page, as out/<name>-<width>.png; paths maps a path to a name."""
    saved = []
    with _served(folder) as base, _browser() as browser:
        for width in WIDTHS:
            page = browser.new_page(viewport={"width": width, "height": _HEIGHT}, reduced_motion="reduce")
            for path, name in paths.items():
                page.goto(f"{base}{path}", wait_until="networkidle")
                page.evaluate(_LOAD_IMAGES)
                height = min(page.evaluate("document.documentElement.scrollHeight"), PAGE_HEIGHT)
                target = out / f"{name}-{width}.png"
                target.parent.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(target), full_page=True, animations="disabled",
                                clip={"x": 0, "y": 0, "width": width, "height": height})
                saved.append(target)
            page.close()
    return saved
