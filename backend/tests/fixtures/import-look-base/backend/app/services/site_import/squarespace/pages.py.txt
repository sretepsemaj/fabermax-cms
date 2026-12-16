"""A Squarespace page (typeName "page" or "gallery") as an ImportPage."""
from __future__ import annotations

from typing import Any

from app.schemas.site_import import ImportBlock, ImportPage, ImportPageKind
from app.services.site_import.html_blocks import find_emails, find_phones, read_blocks


def read_page(data: dict[str, Any], base_url: str, *, path: str) -> ImportPage:
    collection = data.get("collection") or {}
    html = data.get("mainContent") or ""
    blocks, links = read_blocks(html)
    if collection.get("typeName") == "gallery":
        blocks += [
            ImportBlock(type="image", image_url=item["assetUrl"], alt=(item.get("title") or "").strip())
            for item in data.get("items") or []
            if item.get("assetUrl")
        ]
    emails = find_emails(blocks, links)
    phones = find_phones(blocks)
    return ImportPage(
        source_url=f"{base_url}{path}",
        path=path,
        title=(collection.get("title") or "").strip(),
        kind=_kind(path, collection.get("typeName"), html, emails, phones),
        blocks=blocks,
        links=links,
        emails=emails,
        phones=phones,
    )


def _kind(path: str, type_name: str | None, html: str, emails: list[str], phones: list[str]) -> ImportPageKind:
    if path == "/":
        return "home"
    if type_name == "gallery":
        return "gallery"
    # Squarespace marks its form blocks; a page with one, or with contact details
    # under a contact address, is the contact page.
    if "sqs-block-form" in html or ("contact" in path and (emails or phones)):
        return "contact"
    return "text"
