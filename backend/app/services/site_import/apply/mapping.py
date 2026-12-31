"""The link value every Picture First import section uses (DES-ONE-6).

The plain-rules mapping that made pages from a starter's sections is gone;
Picture First imports build their pages in picture_first.py.
"""
from __future__ import annotations

from typing import Any


def link_to(label: str, href: str) -> dict[str, Any]:
    return {"label": label, "target_type": "external_url", "page_id": None, "href": href}
