"""A bounded, robots-aware inventory and source capture; no database writes."""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from collections.abc import Callable
from pathlib import Path
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

from app.services.site_import.fetch import USER_AGENT, Fetcher, HttpFetcher
from app.services.site_import.web.reader import read_page
from app.services.site_import.web.urls import guarded_opener, same_site_url, site_origin


def discover_urls(fetcher: Fetcher, origin: str, robots: RobotFileParser) -> tuple[list[str], list[str]]:
    pending = [origin + "/sitemap.xml"]
    visited: set[str] = set()
    urls: list[str] = []
    notes: list[str] = []
    while pending and len(visited) < 12:
        url = pending.pop(0)
        if url in visited:
            continue
        visited.add(url)
        if not robots.can_fetch(USER_AGENT, url):
            notes.append(f"Sitemap blocked by robots: {url}")
            continue
        root = ET.fromstring(fetcher.get_text(url))
        if root.tag.rsplit("}", 1)[-1] == "sitemapindex":
            candidates = [same_site_url(origin, loc.text or "") for loc in root.findall("{*}sitemap/{*}loc")]
            pending.extend(sorted((u for u in candidates if u), key=lambda u: ("page-sitemap" not in u, "category" in u, u)))
        else:
            for loc in root.findall("{*}url/{*}loc"):
                found = same_site_url(origin, loc.text or "")
                if found and not urlsplit(found).query:
                    urls.append(found)
    if pending:
        notes.append("Sitemap traversal limit reached; remaining sitemap files were not read.")
    return list(dict.fromkeys([origin + "/", *urls])), notes


def capture_site(
    source_url: str, workspace: Path, *, max_pages: int = 100,
    progress: Callable[[str], None] | None = None,
) -> dict:
    if not 1 <= max_pages <= 200:
        raise ValueError("Capture between 1 and 200 pages per experiment")
    origin = site_origin(source_url)
    fetcher = HttpFetcher(workspace / "raw", opener=guarded_opener(origin))
    robots_text = fetcher.get_text(origin + "/robots.txt")
    robots = RobotFileParser(origin + "/robots.txt")
    robots.parse(robots_text.splitlines())
    urls, notes = discover_urls(fetcher, origin, robots)
    pages, inventory = [], []
    attempts = 0
    for url in urls:
        record = {"url": url, "path": urlsplit(url).path.rstrip("/") or "/"}
        if urlsplit(url).path.startswith(("/category/", "/tag/", "/author/")):
            inventory.append({**record, "status": "archive_inventory_only"})
            continue
        if attempts >= max_pages:
            inventory.append({**record, "status": "pending_limit"})
            continue
        if not robots.can_fetch(USER_AGENT, url):
            inventory.append({**record, "status": "blocked_by_robots"})
            continue
        attempts += 1
        if progress:
            progress(f"Reading {attempts}/{min(len(urls), max_pages)}: {url}")
        try:
            page = read_page(fetcher.get_text(url), url)
            pages.append(page)
            status = "captured" if page["main_found"] else "needs_main_content_adapter"
            inventory.append({**record, "status": status})
        except (OSError, ValueError, RuntimeError) as exc:
            inventory.append({**record, "status": "failed", "error": str(exc)})
    result = {"source_url": origin, "pages": pages, "inventory": inventory, "notes": notes}
    workspace.mkdir(parents=True, exist_ok=True)
    (workspace / "capture.json").write_text(json.dumps(result, indent=2, ensure_ascii=False))
    (workspace / "robots.txt").write_text(robots_text)
    return result
