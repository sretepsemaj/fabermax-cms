"""What people put in a layout's slots, checked against the slots it has."""
from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any

from pydantic import ValidationError

from app.cms.slot_layouts.errors import LayoutError
from app.cms.slot_layouts.template import field_name
from app.schemas.page_content._common import SectionAction, SectionImage

MAX_TEXT = 300
MAX_RICH_TEXT = 5_000
MAX_ITEMS = 24
MAX_COLLECTION = 48
COLLECTION_SHOWS = ("pieces", "categories")
# A link may go to a page of the site, a part of the page, another site, an
# email or a phone number; never a script (javascript:) or data.
_SAFE_HREF = re.compile(r"(/|#|https?://|mailto:|tel:)", re.IGNORECASE)
_SLUG = re.compile(r"[a-z0-9][a-z0-9-]{0,99}")


def check_values(
    values: dict[str, Any], slots: list[dict[str, Any]], label: Callable[[str], str] | None = None, prefix: str = "",
) -> dict[str, Any]:
    """The values to store, each checked against its slot. `label` names a field by its path
    ("cards.link") in messages, as its template's card does; by its slot's name otherwise."""
    """The values to store: each one checked against its slot; slots left empty are fine."""
    by_name = {slot["name"]: slot for slot in slots}
    unknown = sorted(set(values) - set(by_name))
    if unknown:
        raise LayoutError(f"the layout has no slot called {', '.join(unknown)}")
    named = label or (lambda path: field_name(path.rsplit(".", 1)[-1]))
    return {name: _value(by_name[name], value, named, f"{prefix}{name}") for name, value in values.items() if value not in (None, "")}


def _value(slot: dict[str, Any], value: Any, label: Callable[[str], str], path: str) -> Any:
    kind, name = slot["kind"], label(path)
    if kind in {"text", "rich_text"}:
        limit = MAX_TEXT if kind == "text" else MAX_RICH_TEXT
        if not isinstance(value, str) or len(value) > limit:
            raise LayoutError(f"{name}: at most {limit} characters")
        return value.strip()
    if kind == "image":
        image = _model(SectionImage, value, name)
        if not image["alt"].strip():
            raise LayoutError(f"{name}: the photo needs a description (alt text) for people who cannot see it")
        if image.get("link"):
            _check_href(image["link"]["href"], name)
        return image
    if kind == "link":
        link = _model(SectionAction, value, name)
        if not link["label"].strip():
            raise LayoutError(f"{name}: the button or link needs its words")
        _check_href(link["href"], name)
        return link
    if kind == "list":
        if not isinstance(value, list) or len(value) > MAX_ITEMS:
            raise LayoutError(f"{name}: at most {MAX_ITEMS} items")
        items = []
        for item in value:
            if not isinstance(item, dict):
                raise LayoutError(f"{name}: each item is a set of fields")
            items.append(check_values(item, slot["fields"], label, f"{path}."))
        return items
    if kind == "collection":
        if not isinstance(value, dict) or set(value) - {"collection", "category", "limit", "offset", "show"}:
            raise LayoutError(f"{name}: a collection, an optional category and how many to show")
        collection = str(value.get("collection", ""))
        category = value.get("category")
        limit = value.get("limit", 6)
        if not _SLUG.fullmatch(collection) or (category is not None and not _SLUG.fullmatch(str(category))):
            raise LayoutError(f"{name}: choose one of the site's collections")
        if not isinstance(limit, int) or not 1 <= limit <= MAX_COLLECTION:
            raise LayoutError(f"{name}: shows between 1 and {MAX_COLLECTION} pieces")
        # Pieces to skip first, so a second row can show the pieces after the first row's.
        offset = value.get("offset", 0)
        if not isinstance(offset, int) or not 0 <= offset <= 500:
            raise LayoutError(f"{name}: skips between 0 and 500 pieces")
        # What each item is: one piece (the default), or one category with its first piece's photo.
        show = value.get("show", "pieces")
        if show not in COLLECTION_SHOWS:
            raise LayoutError(f"{name}: shows pieces or categories")
        return {"collection": collection, "category": category, "limit": limit, **({"offset": offset} if offset else {}),
                **({"show": show} if show != "pieces" else {})}
    raise LayoutError(f'"{name}" has an unknown kind')


def _model(model: type[SectionImage | SectionAction], value: Any, name: str) -> dict[str, Any]:
    try:
        return model.model_validate(value).model_dump()
    except ValidationError as exc:
        error = exc.errors()[0]
        field = '.'.join(str(part) for part in error['loc'])
        detail = f'{field}: {error["msg"]}' if field else error['msg']
        raise LayoutError(f'{name}: not a valid {"photo" if model is SectionImage else "link"} ({detail})') from exc


def _check_href(href: str, name: str) -> None:
    if not href.strip():
        raise LayoutError(f"{name}: the link needs an address: a page of the site, a website, an email or a phone")
    if not _SAFE_HREF.match(href.strip()):
        raise LayoutError(f"{name}: the link must go to a page of the site (/about), a website (https://...), "
                          "an email (mailto:...) or a phone (tel:...)")
