"""Facts shared by local fictional and source-based preview checks."""
from html.parser import HTMLParser


class PageFacts(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.title = ""
        self.in_title = False
        self.h1_count = 0
        self.forms = 0
        self.iframes = 0
        self.missing_alt = 0
        self.meta: dict[str, str] = {}
        self.canonical = ""
        self.references: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag == "title":
            self.in_title = True
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "form":
            self.forms += 1
        elif tag == "iframe":
            self.iframes += 1
        elif tag == "meta":
            self.meta[str(values.get("name") or values.get("property") or "")] = values.get("content") or ""
        if tag == "link" and values.get("rel") == "canonical":
            self.canonical = values.get("href") or ""
        if tag == "img" and not values.get("alt"):
            self.missing_alt += 1
        if tag in {"a", "img", "script", "link", "iframe"}:
            ref = values.get("src") or values.get("href")
            if ref:
                self.references.append(ref)

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title += data

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
