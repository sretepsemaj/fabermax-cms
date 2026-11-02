from pathlib import Path
from urllib.robotparser import RobotFileParser

import pytest

from app.services.site_import.web import capture
from tests.support.payloads.web_import import ORIGIN, PAGE, MemoryFetcher


def test_sitemap_discovery_does_not_follow_external_indexes() -> None:
    fetcher = MemoryFetcher({ORIGIN + "/sitemap.xml": '<sitemapindex><sitemap><loc>https://other.example/map.xml</loc></sitemap></sitemapindex>'})
    robots = RobotFileParser()
    robots.parse(["User-agent: *", "Allow: /"])
    urls, _ = capture.discover_urls(fetcher, ORIGIN, robots)
    assert urls == [ORIGIN + "/"]
    assert fetcher.calls == [ORIGIN + "/sitemap.xml"]


def test_capture_skips_archives_and_honours_robots(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    fetcher = MemoryFetcher({
        ORIGIN + "/robots.txt": "User-agent: *\nDisallow: /private\n",
        ORIGIN + "/sitemap.xml": f'<urlset><url><loc>{ORIGIN}/private</loc></url><url><loc>{ORIGIN}/category/roofs</loc></url></urlset>',
        ORIGIN + "/": PAGE,
    })
    monkeypatch.setattr(capture, "HttpFetcher", lambda *a, **k: fetcher)
    result = capture.capture_site(ORIGIN, tmp_path)
    assert [r["status"] for r in result["inventory"]] == ["captured", "blocked_by_robots", "archive_inventory_only"]
    assert ORIGIN + "/private" not in fetcher.calls
    assert ORIGIN + "/category/roofs" not in fetcher.calls


def test_failed_requests_still_count_toward_capture_limit(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    fetcher = MemoryFetcher({
        ORIGIN + "/robots.txt": "User-agent: *\nAllow: /\n",
        ORIGIN + "/sitemap.xml": f'<urlset><url><loc>{ORIGIN}/second</loc></url></urlset>',
    })
    monkeypatch.setattr(capture, "HttpFetcher", lambda *a, **k: fetcher)
    result = capture.capture_site(ORIGIN, tmp_path, max_pages=1)
    assert [r["status"] for r in result["inventory"]] == ["failed", "pending_limit"]
    assert ORIGIN + "/second" not in fetcher.calls
