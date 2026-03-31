from __future__ import annotations

import re


def normalize_page_path(path: str | None) -> str:
    value = (path or "").strip()
    if not value:
        return "/"

    if not value.startswith("/"):
        value = f"/{value}"

    value = re.sub(r"/+", "/", value)
    if value != "/":
        value = value.rstrip("/")

    return value or "/"
