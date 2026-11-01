"""Synthetic website responses; tests never fetch a real customer website."""
from __future__ import annotations

from app.services.site_import.fetch import ImportFetchError
from app.services.site_import.web.reader import read_page

ORIGIN = "https://example.com"
PAGE = '''<html><head><title>Original title</title><meta name="description" content="Original description"></head>
<body><nav>Navigation noise</nav><div role="main"><h1>Roof services</h1>
<p>Original service paragraph, kept in full for review.</p><p>GET QUOTE</p>
<img src="/roof.png" alt="A roof"><form action="/send"><input name="email">Private form fields</form>
<iframe src="https://video.example/embed"></iframe><script>untrusted()</script>
<a href="/about/">About</a></div><footer>Footer noise</footer></body></html>'''


class MemoryFetcher:
    def __init__(self, responses: dict[str, str]) -> None:
        self.responses = responses
        self.calls: list[str] = []

    def get_text(self, url: str) -> str:
        self.calls.append(url)
        if url not in self.responses:
            raise ImportFetchError("Synthetic missing response")
        return self.responses[url]

    def get_file(self, url: str, *, max_bytes: int = 10 * 1024 * 1024) -> tuple[bytes, str | None]:
        raise AssertionError("This synthetic fixture does not download images")


def sample_capture() -> dict:
    return {"source_url": ORIGIN, "pages": [read_page(PAGE, ORIGIN + "/"), read_page(PAGE, ORIGIN + "/about/")],
            "inventory": [{"url": ORIGIN + "/", "status": "captured"}], "notes": []}
