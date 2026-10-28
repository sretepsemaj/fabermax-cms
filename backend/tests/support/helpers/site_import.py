from __future__ import annotations

from pathlib import Path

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


class FixtureFetcher:
    """The made-up Squarespace site at studio.example, read from tests/fixtures."""

    def __init__(self, overrides: dict[str, str] | None = None) -> None:
        self.requested: list[str] = []
        self.overrides = overrides or {}

    def get_text(self, url: str) -> str:
        self.requested.append(url)
        path = url.removeprefix(BASE)
        if path in self.overrides:
            return self.overrides[path]
        if path not in _PAGES:
            raise ImportFetchError(f"Could not read {url}: 404")
        return (SQUARESPACE / _PAGES[path]).read_text(encoding="utf-8")
