from __future__ import annotations

import re
from datetime import datetime
from urllib.parse import unquote

from pydantic import BaseModel, ConfigDict, field_validator

from app.schemas.cms_pages import CmsPageRead

MAX_HTML_BYTES = 5 * 1024 * 1024


def check_site_path(path: str) -> str:
    """Reject ambiguous addresses, including encoded separators and traversal."""
    decoded = path
    while True:
        if (
            not decoded.startswith("/")
            or decoded.startswith("//")
            or re.search(r"[\x00-\x1f\x7f-\x9f?#\\]", decoded)
            or any(part in {".", ".."} for part in decoded.split("/"))
        ):
            raise ValueError("Expected a safe absolute site path without query or fragment")
        next_value = unquote(decoded)
        if next_value == decoded:
            return path
        decoded = next_value


def check_html(html: str) -> str:
    if len(html.encode("utf-8")) > MAX_HTML_BYTES:
        raise ValueError("HTML must not exceed 5 MB in UTF-8")
    return html


class CopyPath(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    path: str

    _path = field_validator("path")(check_site_path)


class CopyWrite(CopyPath):
    html: str

    _html = field_validator("html")(check_html)


class PictureFirstPagesRead(BaseModel):
    items: list[CmsPageRead]
    unpublished: bool


class CopyRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    html: str
    drawn_at: datetime
