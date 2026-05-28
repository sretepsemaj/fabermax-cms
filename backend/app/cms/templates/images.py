from __future__ import annotations

from copy import deepcopy
from typing import Any

from ._types import PageTemplateDefinition, PageTemplateMetadata

TEMPLATE_VALUE = "images"

SOURCE_MODES = {"all", "filtered"}
LAYOUT_VARIANTS = {"grid"}

DEFAULT_CONTENT: dict[str, Any] = {
    "show_page_header": True,
    "page_header": {
        "eyebrow": "",
        "heading": "Gallery",
        "intro": "",
    },
    "source": {
        "mode": "all",
        "asset_role": "inventory_image",
        "collection": "",
    },
    "display": {
        "layout_variant": "grid",
        "show_title": True,
        "show_description": False,
        "show_price": True,
        "show_collection": False,
        "show_materials": False,
    },
    "links": [],
}


def _as_object(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _as_string(value: Any, default: str = "") -> str:
    if value is None:
        return default
    return str(value).strip()


def _as_bool(value: Any, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value
    if value is None:
        return default
    normalized = str(value).strip().lower()
    if normalized == "true":
        return True
    if normalized == "false":
        return False
    return default


def _choice(value: Any, allowed: set[str], default: str) -> str:
    normalized = _as_string(value)
    return normalized if normalized in allowed else default


def _normalize_page_header(value: Any) -> dict[str, str]:
    raw = _as_object(value)
    defaults = DEFAULT_CONTENT["page_header"]
    return {
        "eyebrow": _as_string(raw.get("eyebrow"), defaults["eyebrow"]),
        "heading": _as_string(raw.get("heading"), defaults["heading"]),
        "intro": _as_string(raw.get("intro"), defaults["intro"]),
    }


def _normalize_link(value: Any) -> dict[str, str] | None:
    raw = _as_object(value)
    label = _as_string(raw.get("label"))
    url = _as_string(raw.get("url"))
    if not label and not url:
        return None
    return {"label": label, "url": url}


def get_template_metadata() -> PageTemplateMetadata:
    return {
        "value": TEMPLATE_VALUE,
        "label": "Images",
        "description": "Gallery page powered by asset role, collection, display settings, and related page links.",
        "structured_fields": [],
    }


def get_default_content() -> Any:
    return deepcopy(DEFAULT_CONTENT)


def normalize_content(content: Any) -> dict[str, Any]:
    raw = _as_object(content)
    defaults = get_default_content()
    source = _as_object(raw.get("source"))
    display = _as_object(raw.get("display"))
    raw_links = raw.get("links")
    links: list[Any] = raw_links if isinstance(raw_links, list) else []

    return {
        "show_page_header": _as_bool(raw.get("show_page_header"), defaults["show_page_header"]),
        "page_header": _normalize_page_header(raw.get("page_header")),
        "source": {
            "mode": _choice(source.get("mode"), SOURCE_MODES, defaults["source"]["mode"]),
            "asset_role": _as_string(source.get("asset_role"), defaults["source"]["asset_role"]) or defaults["source"]["asset_role"],
            "collection": _as_string(source.get("collection")),
        },
        "display": {
            "layout_variant": _choice(display.get("layout_variant"), LAYOUT_VARIANTS, defaults["display"]["layout_variant"]),
            "show_title": _as_bool(display.get("show_title"), defaults["display"]["show_title"]),
            "show_description": _as_bool(display.get("show_description"), defaults["display"]["show_description"]),
            "show_price": _as_bool(display.get("show_price"), defaults["display"]["show_price"]),
            "show_collection": _as_bool(display.get("show_collection"), defaults["display"]["show_collection"]),
            "show_materials": _as_bool(display.get("show_materials"), defaults["display"]["show_materials"]),
        },
        "links": [
            normalized
            for link in links
            if (normalized := _normalize_link(link)) is not None
        ],
    }


def get_template_definition() -> PageTemplateDefinition:
    return {
        "value": TEMPLATE_VALUE,
        "metadata": get_template_metadata(),
        "get_default_content": get_default_content,
        "normalize_content": normalize_content,
    }
