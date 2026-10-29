"""Tidying a product's title from the old site: its size moves out, leftovers of copying go.

Shops often put the size at the end of the title ("Coral, Pewter (Red) -
18 inches"), so it shows on every card. FaberMax keeps the name as the
title and starts the description with the size ("Size: 18 inches"), where
the piece page shows it. Typos in the unit are common ("inces", "inhces");
a number without a unit stays in the title, since guessing would invent.
Squarespace marks a duplicated product " (Copy)"; that goes too.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

_SIZE = re.compile(
    r"\s*(?:[-–—]+\s*)?(?P<number>\d+(?:\.\d+)?)\s*(?P<unit>in(?:ches|ch|ces|hces|\.)?|\"|cm|mm)\s*$",
    re.IGNORECASE,
)
_COPY = re.compile(r"\s*\(copy\)\s*$", re.IGNORECASE)


@dataclass(frozen=True)
class TidyTitle:
    title: str
    size: str | None


def tidy_title(title: str) -> TidyTitle:
    text = _COPY.sub("", title.strip())
    match = _SIZE.search(text)
    if match is None or match.start() == 0:
        return TidyTitle(title=text, size=None)
    name = text[: match.start()].rstrip(" -–—,")
    unit = match.group("unit").lower()
    unit = unit if unit in {"cm", "mm"} else ("inch" if match.group("number") == "1" else "inches")
    return TidyTitle(title=name, size=f"{match.group('number')} {unit}")


def with_size(description: str, size: str | None) -> str:
    """The description, starting with the size when there is one."""
    if not size:
        return description
    return f"Size: {size}\n\n{description}".strip() if description else f"Size: {size}"
