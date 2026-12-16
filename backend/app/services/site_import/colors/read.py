"""Reading an old site's colors: its home page and the stylesheets it loads,
over plain HTTP, as a visitor's browser would fetch them. Nothing is run."""
from __future__ import annotations

import re
from collections.abc import Callable
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

from app.services.site_import.colors.roles import colors_by_role
from app.services.site_import.fetch import Fetcher, ImportFetchError

# Stylesheets shared by every site of a builder or font service: never a site's own colors.
_SHARED = re.compile(
    r"assets\.squarespace\.com/universal|definitions\.sqspcdn\.com|fonts\.googleapis\.com|use\.typekit\.net|"
    r"fonts\.bunny\.net|cdnjs\.cloudflare\.com|cdn\.jsdelivr\.net|unpkg\.com|/wp-includes/",
)
_MAX_STYLESHEETS = 4


class _Head(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stylesheets: list[str] = []
        self.styles: list[str] = []
        self.theme_color: str | None = None
        self._in_style = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {name: value or "" for name, value in attrs}
        if tag == "link" and "stylesheet" in values.get("rel", "").lower().split() and values.get("href"):
            self.stylesheets.append(values["href"])
        elif tag == "meta" and values.get("name", "").lower() == "theme-color":
            self.theme_color = values.get("content") or None
        elif tag == "style":
            self._in_style = True
            self.styles.append("")

    def handle_endtag(self, tag: str) -> None:
        if tag == "style":
            self._in_style = False

    def handle_data(self, data: str) -> None:
        if self._in_style:
            self.styles[-1] += data


def read_old_site_colors(base: str, page_fetcher: Fetcher, style_fetcher: Fetcher) -> tuple[dict[str, str], list[str]]:
    """The old site's colors by role, and notes on what could not be read.
    `style_fetcher` may leave the site's own address (its builder's CDN)."""
    _, css, theme_color, notes = read_old_site_styles(base, page_fetcher, style_fetcher, identify_sheets=False)
    return colors_by_role(css, theme_color=theme_color), notes


def read_old_site_styles(base: str, page_fetcher: Fetcher, style_fetcher: Fetcher | Callable[[], Fetcher], *,
                         required: bool = False, identify_sheets: bool = True) -> tuple[str, str, str | None, list[str]]:
    """One bounded acquisition policy shared by colour and look readers."""
    home = page_fetcher.get_text(f"{base}/")
    head = _Head()
    head.feed(home)
    notes: list[str] = []
    css_parts: list[str] = []
    for href in _own_stylesheets(base, head.stylesheets):
        if callable(style_fetcher):
            style_fetcher = style_fetcher()
        try:
            css_parts.append(style_fetcher.get_text(href))
        except ImportFetchError as exc:
            if required:
                raise ImportFetchError(f"Required stylesheet {href} not read: {exc}") from exc
            notes.append(f"Stylesheet {href} not read: {exc}" if identify_sheets else f"Stylesheet not read: {exc}")
    # Styles written into the page come after its stylesheets, so they win.
    css_parts.extend(head.styles)
    return home, "\n".join(css_parts), head.theme_color, notes


def _own_stylesheets(base: str, hrefs: list[str]) -> list[str]:
    urls = []
    for href in hrefs:
        url = urljoin(f"{base}/", href.strip())
        if urlsplit(url).scheme in {"http", "https"} and not _SHARED.search(url) and url not in urls:
            urls.append(url)
    return urls[:_MAX_STYLESHEETS]
