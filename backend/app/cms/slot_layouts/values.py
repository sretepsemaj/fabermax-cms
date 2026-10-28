"""What people put in a layout's slots, checked against the slots it has."""
from __future__ import annotations

import re
from typing import Any

from pydantic import ValidationError

from app.cms.slot_layouts.errors import LayoutError
from app.schemas.page_content._common import SectionAction, SectionImage

MAX_TEXT = 300
MAX_RICH_TEXT = 5_000
MAX_ITEMS = 24
MAX_COLLECTION = 48
# A link may go to a page of the site, a part of the page, another site, an
# email or a phone number; never a script (javascript:) or data.
_SAFE_HREF = re.compile(r"(/|#|https?://|mailto:|tel:)", re.IGNORECASE)
_SLUG = re.compile(r"[a-z0-9][a-z0-9-]{0,99}")


def check_values(values: dict[str, Any], slots: list[dict[str, Any]]) -> dict[str, Any]:
    """The values to store: each one checked against its slot; slots left empty are fine."""
    by_name = {slot["name"]: slot for slot in slots}
    unknown = sorted(set(values) - set(by_name))
    if unknown:
        raise LayoutError(f"the layout has no slot called {', '.join(unknown)}")
    return {name: _value(by_name[name], value) for name, value in values.items() if value not in (None, "")}


def _value(slot: dict[str, Any], value: Any) -> Any:
    kind, name = slot["kind"], slot["name"]
    if kind in {"text", "rich_text"}:
        limit = MAX_TEXT if kind == "text" else MAX_RICH_TEXT
        if not isinstance(value, str) or len(value) > limit:
            raise LayoutError(f'"{name}" takes text of at most {limit} characters')
        return value.strip()
    if kind == "image":
        image = _model(SectionImage, value, name)
        if not image["alt"].strip():
            raise LayoutError(f'the image in "{name}" needs a description (alt text) for people who cannot see it')
        if image.get("link"):
            _check_href(image["link"]["href"], name)
        return image
    if kind == "link":
        link = _model(SectionAction, value, name)
        _check_href(link["href"], name)
        return link
    if kind == "list":
        if not isinstance(value, list) or len(value) > MAX_ITEMS:
            raise LayoutError(f'"{name}" takes a list of at most {MAX_ITEMS} items')
        items = []
        for item in value:
            if not isinstance(item, dict):
                raise LayoutError(f'each item in "{name}" is a set of slot values')
            items.append(check_values(item, slot["fields"]))
        return items
    if kind == "collection":
        if not isinstance(value, dict) or set(value) - {"collection", "category", "limit"}:
            raise LayoutError(f'"{name}" takes a collection, an optional category and a limit')
        collection = str(value.get("collection", ""))
        category = value.get("category")
        limit = value.get("limit", 6)
        if not _SLUG.fullmatch(collection) or (category is not None and not _SLUG.fullmatch(str(category))):
            raise LayoutError(f'"{name}" needs a collection name such as earrings')
        if not isinstance(limit, int) or not 1 <= limit <= MAX_COLLECTION:
            raise LayoutError(f'"{name}" shows between 1 and {MAX_COLLECTION} pieces')
        return {"collection": collection, "category": category, "limit": limit}
    raise LayoutError(f'"{name}" has an unknown kind')


def _model(model: type[SectionImage | SectionAction], value: Any, name: str) -> dict[str, Any]:
    try:
        return model.model_validate(value).model_dump()
    except ValidationError as exc:
        raise LayoutError(f'"{name}" is not a valid {"image" if model is SectionImage else "link"}: {exc.errors()[0]["msg"]}') from exc


def _check_href(href: str, name: str) -> None:
    if not _SAFE_HREF.match(href.strip()):
        raise LayoutError(f'the link in "{name}" must go to a page (/about), a site (https://...), an email (mailto:) or a phone (tel:)')
