"""Old links in the published site: a small page at each old address that sends visitors on.

GitHub Pages serves files only, so each old address of the site's previous
website (services/redirects) becomes a folder with an index.html that moves
the visitor to the page's new address at once: a refresh in the page head,
which search engines treat as a permanent move, and a script for browsers.
A real page at the same address always wins. Any other unknown address gets
404.html, which sends the visitor to the home page.
"""
from __future__ import annotations

import html
import json
from pathlib import Path


def write_redirect_pages(repo_dir: Path, redirects: list[dict[str, str]], *, base_path: str = "/") -> int:
    root = repo_dir.resolve()
    written = 0
    for redirect in redirects:
        from_path = str(redirect.get("from_path") or "").strip("/")
        to_path = str(redirect.get("to_path") or "")
        if not from_path or not to_path.startswith("/"):
            continue
        folder = (root / from_path).resolve()
        target = folder / "index.html"
        if not folder.is_relative_to(root) or folder == root or target.exists() or (root / f"{from_path}.html").exists():
            continue
        folder.mkdir(parents=True, exist_ok=True)
        target.write_text(_moved_page(_with_base(base_path, to_path)), encoding="utf-8")
        written += 1
    return written


def write_home_fallback(repo_dir: Path, *, base_path: str = "/") -> None:
    """404.html: an address the site does not have goes to the home page."""
    (repo_dir / "404.html").write_text(_moved_page(_with_base(base_path, "/"), robots="noindex"), encoding="utf-8")


def _with_base(base_path: str, path: str) -> str:
    base = "/" + base_path.strip("/") if base_path.strip("/") else ""
    return f"{base}{path}" if path != "/" else f"{base}/"


def _moved_page(to: str, *, robots: str = "noindex, follow") -> str:
    href = html.escape(to, quote=True)
    return (
        "<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
        f"<title>This page has moved</title>\n<meta name=\"robots\" content=\"{robots}\">\n"
        f"<link rel=\"canonical\" href=\"{href}\">\n<meta http-equiv=\"refresh\" content=\"0; url={href}\">\n"
        f"<script>location.replace({json.dumps(to)} + location.hash);</script>\n</head>\n"
        f"<body>\n<p>This page has moved: <a href=\"{href}\">continue</a>.</p>\n</body>\n</html>\n"
    )
