from __future__ import annotations

from pathlib import Path

import pytest

from app.services.site_demos.roofing.review import review_demo
from tests.support.payloads.site_demo import write_demo_review_pages

ORIGIN = "http://127.0.0.1:8787"


def test_review_accepts_complete_local_pages(tmp_path: Path) -> None:
    write_demo_review_pages(tmp_path)
    assert review_demo(tmp_path, ORIGIN)["passed"]


@pytest.mark.parametrize(("old", "new", "error"), [
    ("<h1>", "<h2>", "one page heading"),
    ("noindex, nofollow", "index, follow", "noindex"),
    ("<body>", '<body><form action="/send"></form>', "no live form"),
    ("<body>", '<body><img src="/missing.png">', "image descriptions present"),
    ("<body>", '<body><a href="/missing">Missing</a>', "broken reference"),
    ("<body>", '<body><script src="https://example.com/tracker.js"></script>', "external reference"),
])
def test_review_reports_rendered_problems(tmp_path: Path, old: str, new: str, error: str) -> None:
    write_demo_review_pages(tmp_path)
    file = tmp_path / "index.html"
    file.write_text(file.read_text().replace(old, new))
    report = review_demo(tmp_path, ORIGIN)
    assert not report["passed"]
    assert any(error in message for message in report["errors"])
