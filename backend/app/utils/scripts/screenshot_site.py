"""Take screenshots of a site as visitors see it, at phone and desktop width.

Usage, from the repository root (development only; the browser is a dev tool):
  make screenshots site=joyce-check [label=before]
  .venv/bin/python backend/app/utils/scripts/screenshot_site.py --site joyce-check

Builds the site's static export, the same files a publish sends to GitHub,
serves them on this machine for a moment, and saves a picture of each page
(its top 3,000 pixels) at each width into
<data>/screenshots/<site>/<date-time>[-label]/.
The data folder is never committed. Item pages (a piece's own page) are
many, so only the first few are taken; --pieces sets how many.

Needs Playwright's browser once: make screenshots-setup.
"""
from __future__ import annotations

import argparse
import functools
import sys
import threading
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

BACKEND_ROOT = Path(__file__).resolve().parents[3]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

if __name__ == "__main__":
    from app.utils.scripts._env import load_local_env

    load_local_env()

from sqlalchemy import select  # noqa: E402

from app.core.config import DATA_DIR  # noqa: E402
from app.db import SessionLocal, init_db  # noqa: E402
from app.models import Site  # noqa: E402
from app.schemas.export import ExportSettings  # noqa: E402
from app.services.export.builder import create_static_build_placeholder_db  # noqa: E402
from app.services.sites.context import use_site  # noqa: E402

SCREENSHOT_ROOT = DATA_DIR / "screenshots"
WIDTHS = (390, 1280)
_HEIGHT = 900
# A gallery of 71 pieces is 30,000 pixels tall at phone width: unreadable as
# one picture. The top of a page is enough to judge its layout and sizes.
MAX_HEIGHT = 3000


def page_paths(repo_dir: Path, *, pieces: int) -> list[str]:
    """The site's pages from its export: every page one level deep, then the first item pages."""
    pages, items = [], []
    for index in sorted(repo_dir.rglob("index.html")):
        parts = index.parent.relative_to(repo_dir).parts
        if parts and parts[0] in {"_astro", "media"}:
            continue
        path = "/" + "/".join(parts) + ("/" if parts else "")
        (pages if len(parts) <= 1 else items).append(path)
    pages.sort(key=lambda path: (path != "/", path))
    return pages + [path for path in items if len(Path(path).parts) > 3][:pieces]


def shot_name(path: str, width: int) -> str:
    """home-390.png, earrings-1280.png, earrings--pieces--onyx-390.png."""
    slug = "--".join(part for part in path.split("/") if part) or "home"
    return f"{slug}-{width}.png"


def screenshot_dir(site_slug: str, label: str = "", now: datetime | None = None) -> Path:
    stamp = (now or datetime.now()).strftime("%Y%m%d-%H%M%S")
    return SCREENSHOT_ROOT / site_slug / (f"{stamp}-{label}" if label else stamp)


def _build(site_slug: str) -> Path:
    init_db()
    with SessionLocal() as db:
        site = db.execute(select(Site).where(Site.slug == site_slug)).scalar_one_or_none()
        if site is None:
            raise SystemExit(f"No site with the slug {site_slug!r}")
        with use_site(site.id):
            # Links are relative to the base path, so the address only feeds canonical tags.
            run = create_static_build_placeholder_db(db, settings=ExportSettings(public_site_url="http://127.0.0.1", base_path="/"))
    if run.status != "repo_shaped" or not run.output_path:
        messages = "; ".join(error.message for error in run.errors) or run.stage
        raise SystemExit(f"The static build failed: {messages}")
    return Path(run.output_path) / "repo"


class _QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        return


# Lazy images below the first screen stay blank until scrolled to: scroll
# through the part that is captured, then wait until each of its images has
# loaded (or failed), at most ten seconds.
_LOAD_IMAGES = """async (maxHeight) => {
    for (let y = 0; y < Math.min(document.documentElement.scrollHeight, maxHeight); y += window.innerHeight / 2) {
        window.scrollTo(0, y);
        await new Promise((done) => setTimeout(done, 50));
    }
    const pending = [...document.images]
        .filter((img) => img.getBoundingClientRect().top + window.scrollY < maxHeight && !img.complete)
        .map((img) => new Promise((done) => { img.onload = img.onerror = done; }));
    await Promise.race([Promise.all(pending), new Promise((done) => setTimeout(done, 10000))]);
    window.scrollTo(0, 0);
}"""


def _load_images(page: Any) -> None:
    page.evaluate(_LOAD_IMAGES, MAX_HEIGHT)
    page.wait_for_load_state("networkidle")


def _shoot(repo_dir: Path, paths: list[str], out: Path, widths: tuple[int, ...]) -> list[Path]:
    from playwright.sync_api import sync_playwright

    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_QuietHandler, directory=str(repo_dir)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    out.mkdir(parents=True, exist_ok=True)
    saved = []
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            for width in widths:
                page = browser.new_page(viewport={"width": width, "height": _HEIGHT})
                for path in paths:
                    page.goto(f"{base}{path}", wait_until="networkidle")
                    _load_images(page)
                    target = out / shot_name(path, width)
                    height = min(page.evaluate("document.documentElement.scrollHeight"), MAX_HEIGHT)
                    page.screenshot(path=str(target), full_page=True, clip={"x": 0, "y": 0, "width": width, "height": height})
                    saved.append(target)
                page.close()
            browser.close()
    finally:
        server.shutdown()
    return saved


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Screenshot a site's pages at phone and desktop width.")
    parser.add_argument("--site", required=True, help="The site's slug, such as joyce-check.")
    parser.add_argument("--label", default="", help="Added to the folder name, such as before or after.")
    parser.add_argument("--pieces", type=int, default=2, help="How many item pages to include (default 2).")
    args = parser.parse_args(argv)

    repo_dir = _build(args.site)
    paths = page_paths(repo_dir, pieces=args.pieces)
    out = screenshot_dir(args.site, args.label)
    saved = _shoot(repo_dir, paths, out, WIDTHS)
    print(f"{len(saved)} screenshots of {len(paths)} pages in {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
