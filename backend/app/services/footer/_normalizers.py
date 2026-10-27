from __future__ import annotations

from typing import Any, get_args

from app.schemas.footer import FooterCopyright, FooterCopyrightMode, FooterLinkTarget

# Rows saved before footer content was validated may hold any shape; reading
# them through this normalizer keeps every stored footer renderable.

DEFAULT_COPYRIGHT_TEXT = FooterCopyright().text
COPYRIGHT_MODES: frozenset[str] = frozenset(get_args(FooterCopyrightMode))
LINK_TARGETS: frozenset[str] = frozenset(get_args(FooterLinkTarget))


def _string(value: Any, default: str = "") -> str:
    if isinstance(value, str):
        return value.strip()
    return default


def _one_of(value: Any, allowed: frozenset[str], default: str) -> str:
    candidate = _string(value)
    if candidate in allowed:
        return candidate
    return default


def _list(value: Any) -> list[Any]:
    if isinstance(value, list):
        return value
    return []


def _object(value: Any) -> dict[str, Any]:
    if isinstance(value, dict):
        return value
    return {}


def normalize_footer_content(value: Any) -> dict[str, Any]:
    data = _object(value)
    copyright_data = _object(data.get("copyright"))

    return {
        "tagline": _string(data.get("tagline")),
        "custom_links": [
            _normalize_custom_link(item, index)
            for index, item in enumerate(_list(data.get("custom_links")), start=1)
        ],
        "social_links": [
            _normalize_social_link(item, index)
            for index, item in enumerate(_list(data.get("social_links")), start=1)
        ],
        "copyright": {
            "mode": _one_of(copyright_data.get("mode"), COPYRIGHT_MODES, FooterCopyright().mode),
            "text": _string(copyright_data.get("text"), DEFAULT_COPYRIGHT_TEXT)
            or DEFAULT_COPYRIGHT_TEXT,
        },
    }


def _normalize_custom_link(value: Any, index: int) -> dict[str, str]:
    data = _object(value)
    return {
        "id": _string(data.get("id")) or f"link-{index}",
        "label": _string(data.get("label")),
        "href": _string(data.get("href")),
        "target": _one_of(data.get("target"), LINK_TARGETS, "self"),
    }


def _normalize_social_link(value: Any, index: int) -> dict[str, str]:
    data = _object(value)
    platform = _string(data.get("platform"))
    return {
        "id": _string(data.get("id")) or platform or f"social-{index}",
        "platform": platform,
        "label": _string(data.get("label")) or platform.title(),
        "href": _string(data.get("href")),
    }
