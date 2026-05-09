from __future__ import annotations

from typing import Any

from ._types import PageTemplateDefinition, PageTemplateMetadata

TEMPLATE_VALUE = "images"

SOURCE_MODES = {"all", "collection", "category", "featured"}
LAYOUT_VARIANTS = {"grid", "masonry", "list", "featured-grid"}
COLUMN_VALUES = {2, 3, 4}
SORT_VALUES = {"sort_order", "newest", "title"}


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
    return str(value).strip().lower() in {"1", "true", "yes", "on"}


def _as_int(value: Any, default: int, *, minimum: int, maximum: int) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        parsed = default

    return max(minimum, min(maximum, parsed))


def _choice(value: Any, allowed: set[Any], default: Any) -> Any:
    return value if value in allowed else default


def get_template_metadata() -> PageTemplateMetadata:
    return {
        "value": "images",
        "label": "Images",
        "description": "Gallery page powered by asset labels such as role, collection, category, and featured status.",
        "structured_fields": [],
    }


def get_default_content() -> Any:
    return {
        "heading": "",
        "intro": "",
        "source": {
            "mode": "all",
            "asset_role": "gallery_image",
            "collection": "",
            "category": "",
            "featured": False,
        },
        "display": {
            "layout": "grid",
            "columns": 3,
            "show_filters": True,
            "show_title": True,
            "show_description": False,
            "show_price": False,
        },
        "sort": "sort_order",
        "limit": 24,
    }


def normalize_content(content: Any) -> dict[str, Any]:
    raw = _as_object(content)
    defaults = get_default_content()

    source = _as_object(raw.get("source"))
    display = _as_object(raw.get("display"))

    source_mode = _choice(_as_string(source.get("mode")), SOURCE_MODES, "all")
    layout = _choice(_as_string(display.get("layout")), LAYOUT_VARIANTS, "grid")
    columns = _choice(_as_int(display.get("columns"), 3, minimum=2, maximum=4), COLUMN_VALUES, 3)
    sort = _choice(_as_string(raw.get("sort")), SORT_VALUES, "sort_order")

    return {
        "heading": _as_string(raw.get("heading")),
        "intro": _as_string(raw.get("intro")),
        "source": {
            "mode": source_mode,
            "asset_role": _as_string(source.get("asset_role"), defaults["source"]["asset_role"]) or defaults["source"]["asset_role"],
            "collection": _as_string(source.get("collection")),
            "category": _as_string(source.get("category")),
            "featured": _as_bool(source.get("featured"), defaults["source"]["featured"]),
        },
        "display": {
            "layout": layout,
            "columns": columns,
            "show_filters": _as_bool(display.get("show_filters"), defaults["display"]["show_filters"]),
            "show_title": _as_bool(display.get("show_title"), defaults["display"]["show_title"]),
            "show_description": _as_bool(display.get("show_description"), defaults["display"]["show_description"]),
            "show_price": _as_bool(display.get("show_price"), defaults["display"]["show_price"]),
        },
        "sort": sort,
        "limit": _as_int(raw.get("limit"), defaults["limit"], minimum=1, maximum=100),
    }


def get_template_definition() -> PageTemplateDefinition:
    return {
        "value": TEMPLATE_VALUE,
        "metadata": get_template_metadata(),
        "get_default_content": get_default_content,
        "normalize_content": normalize_content,
    }
