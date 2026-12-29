"""Classify pages from their source content and contact details."""
from __future__ import annotations

from app.schemas.site_import import ImportPageKind


def _kind(path: str, type_name: str | None, html: str, emails: list[str], phones: list[str]) -> ImportPageKind:
    if path == "/":
        return "home"
    if type_name == "gallery":
        return "gallery"
    if "sqs-block-form" in html or ("contact" in path and (emails or phones)):
        return "contact"
    return "text"
