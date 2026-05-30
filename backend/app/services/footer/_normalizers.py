from __future__ import annotations

from pydantic import BaseModel

from typing import Any


DEFAULT_COPYRIGHT_TEXT = "© {year} {site_name}"


def blank_to_none(value: str | None) -> str | None:
    if value is None:
        return None

    stripped = value.strip()
    return stripped or None


def _string(value: Any, default: str = "") -> str:
    if isinstance(value, str):
        return value.strip()
    return default


def _one_of(value: Any, allowed: set[str], default: str) -> str:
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
            "mode": _one_of(
                copyright_data.get("mode"),
                {"generated", "custom", "hidden"},
                "generated",
            ),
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
        "target": _one_of(data.get("target"), {"self", "blank"}, "self"),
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


def to_plain_dict(value: Any) -> dict[str, Any]:
    if isinstance(value, BaseModel):
        return value.model_dump()
    if isinstance(value, dict):
        return value
    return {}
